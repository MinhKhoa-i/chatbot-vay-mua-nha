import json
import logging
import math
import os
import re
import time
from functools import lru_cache
from pathlib import Path
from typing import Annotated, Literal, Optional
from uuid import NAMESPACE_URL, UUID, uuid4, uuid5

import httpx
from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import UUID4, BaseModel, Field, field_validator, model_validator

from finance.advice import assess, load_reference
from finance.calculator import ANNUITY, ltv, max_loan, prepay_fee, schedule
from finance.limits import loan_limits, period_interest
from finance.ranking import rank_banks

logger = logging.getLogger(__name__)

# Hợp đồng API: xem docs/api.md
DATA_UPDATED = "2026-10-31"
DATA_DIR = Path(__file__).resolve().parents[2] / "data"
BANKS_FILE = DATA_DIR / "banks_sample.json"

app = FastAPI(title="Chatbot vay mua nhà API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173", "http://127.0.0.1:5173",
        "http://localhost:5174", "http://127.0.0.1:5174",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)


def _json_safe(value):
    """Đổi NaN/Infinity thành chuỗi để trả được JSON (JSON không có NaN)."""
    if isinstance(value, float) and not math.isfinite(value):
        return str(value)
    if isinstance(value, list):
        return [_json_safe(v) for v in value]
    if isinstance(value, dict):
        return {k: _json_safe(v) for k, v in value.items()}
    return value


@app.exception_handler(RequestValidationError)
async def validation_error(request, exc: RequestValidationError):
    """Lỗi 422 như mặc định của FastAPI, nhưng gửi NaN/Infinity không làm server lỗi 500 (góp ý PR #60)."""
    return JSONResponse(status_code=422, content={"detail": _json_safe(jsonable_encoder(exc.errors()))})


@app.get("/api/health")
def health():
    return {"status": "ok"}


# /api/chat
class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=1000)
    session_id: Optional[str] = None
    # Giao diện gửi lại cùng mã khi bấm "Thử lại" sau lỗi mạng/hết giờ để không ghi trùng tin nhắn
    client_request_id: Optional[UUID4] = None


# Số căn cước công dân: 12 chữ số, bắt đầu bằng 0 (mã tỉnh 001-096). Che trước khi gửi ai_service để số này
# không vào kho hội thoại và không gửi tới mô hình. Số tiền không viết bắt đầu bằng 0 nên không bị che nhầm.
_CITIZEN_ID = re.compile(r"(?<![\d.,])0\d{2}(?:[ .-]?\d{3}){3}(?![\d])")
MASKED_ID = "[đã ẩn số căn cước]"


def mask_citizen_id(text: str) -> str:
    return _CITIZEN_ID.sub(MASKED_ID, text)


# ---------------------------------------------------------------------------
# Nối /api/chat với ai_service (docs/api.md mục 5)
#   Backend gửi POST {AI_SERVICE_URL}/api/v1/conversations/{conversation_id}/messages
#   rồi đọc SSE (delta, done, error) tới event `done` và lấy `reply`.
#   - Lỗi `retryable`, lỗi mạng, hết giờ, HTTP 5xx: thử lại với CÙNG client_request_id.
#   - Chưa đặt AI_SERVICE_URL: giữ câu trả lời mẫu.
# ---------------------------------------------------------------------------
AI_DEFAULT_TIMEOUT = 60.0     # giây chờ ai_service trả lời (LLM có thể chậm)
AI_MAX_ATTEMPTS = 3           # tổng số lần gửi, kể cả lần đầu
# Tổng thời gian cho mọi lần thử, phải nhỏ hơn CHAT_TIMEOUT_MS (120 giây) của giao diện để khách
# nhận được lỗi 502 có lời giải thích thay vì giao diện tự ngắt khi backend vẫn đang thử lại.
AI_TOTAL_BUDGET = 110.0
AI_MIN_ATTEMPT = 5.0          # còn ít hơn mức này thì không thử lại nữa
# Lượt trước còn đang chạy ở ai_service: chờ rồi hỏi lại, không tính là một lần thử thất bại
AI_WAIT_CODES = {"MESSAGE_PROCESSING", "CONVERSATION_BUSY"}
AI_MAX_WAITS = 60
SESSION_NAMESPACE = uuid5(NAMESPACE_URL, "chatbot-vay-mua-nha/session")

# Cho phép test thay thế (không phải chờ thật, không gọi mạng thật)
_sleep = time.sleep
_now = time.monotonic
_transport: httpx.BaseTransport | None = None


class AIServiceError(Exception):
    def __init__(self, code: str, retryable: bool = False):
        super().__init__(code)
        self.code = code
        self.retryable = retryable


def conversation_id(session_id: str | None) -> str:
    """ai_service cần UUID trong đường dẫn.

    session_id đã là UUID (frontend dùng crypto.randomUUID) thì giữ nguyên;
    chuỗi khác thì đổi thành UUID cố định theo chuỗi đó để vẫn giữ được ngữ cảnh;
    không có session_id thì tạo cuộc trò chuyện mới.
    """
    if not session_id:
        return str(uuid4())
    try:
        return str(UUID(session_id))
    except ValueError:
        return str(uuid5(SESSION_NAMESPACE, session_id))


def _iter_events(response: httpx.Response):
    """Tách luồng SSE thành các cặp (tên event, dữ liệu JSON)."""
    event, data = None, []
    for line in response.iter_lines():
        if line == "":
            if event and data:
                yield event, json.loads("\n".join(data))
            event, data = None, []
        elif line.startswith("event:"):
            event = line[len("event:"):].strip()
        elif line.startswith("data:"):
            data.append(line[len("data:"):].strip())
    if event and data:  # luồng kết thúc mà không có dòng trống cuối
        yield event, json.loads("\n".join(data))


def _send_once(client: httpx.Client, url: str, payload: dict, deadline: float = math.inf) -> dict:
    """Gửi một lần, trả về dữ liệu event `done`. Quá `deadline` (theo `_now()`) thì coi là hết giờ."""
    try:
        with client.stream("POST", url, json=payload,
                           headers={"Accept": "text/event-stream"}) as response:
            if response.status_code >= 500:
                raise AIServiceError(f"HTTP_{response.status_code}", retryable=True)
            if response.status_code >= 400:
                raise AIServiceError(f"HTTP_{response.status_code}", retryable=False)
            for event, data in _iter_events(response):
                if event == "done":
                    return data
                if event == "error":
                    error = AIServiceError(str(data.get("code", "UNKNOWN")),
                                           retryable=bool(data.get("retryable")))
                    error.retry_after = data.get("retry_after")
                    raise error
                # `delta` là chữ tạm thời, chỉ dùng `reply` trong `done`
                if _now() > deadline:  # timeout của httpx tính theo từng lần đọc, không tính cả luồng
                    raise AIServiceError("AI_SERVICE_TIMEOUT", retryable=True)
    except httpx.TimeoutException as exc:
        raise AIServiceError("AI_SERVICE_TIMEOUT", retryable=True) from exc
    except httpx.RequestError as exc:
        raise AIServiceError("AI_SERVICE_UNAVAILABLE", retryable=True) from exc
    except (json.JSONDecodeError, AttributeError) as exc:
        raise AIServiceError("AI_SERVICE_INVALID_RESPONSE", retryable=False) from exc
    raise AIServiceError("AI_SERVICE_NO_DONE", retryable=True)


def ask_ai_service(message: str, session_id: str | None, base_url: str,
        timeout: float | None = None, max_attempts: int = AI_MAX_ATTEMPTS,
        client_request_id: str | None = None, budget: float = AI_TOTAL_BUDGET) -> dict:
    """Hỏi ai_service, trả về dữ liệu event `done` (có `reply`, `estimate`...).

    `client_request_id` do giao diện gửi (bấm "Thử lại" dùng lại mã cũ) thì ai_service trả lại câu trả lời
    đã lưu nếu lượt trước thật ra đã xong, không ghi trùng tin nhắn.
    """
    if timeout is None:
        timeout = float(os.getenv("AI_SERVICE_TIMEOUT", AI_DEFAULT_TIMEOUT))
    url = f"{base_url}/api/v1/conversations/{conversation_id(session_id)}/messages"
    payload = {"client_request_id": client_request_id or str(uuid4()), "text": message}  # giữ nguyên khi thử lại
    deadline = _now() + budget

    with httpx.Client(transport=_transport) as client:
        attempt, waits = 1, 0
        while True:
            client.timeout = httpx.Timeout(min(timeout, max(deadline - _now(), 1.0)), connect=5.0)
            try:
                done = _send_once(client, url, payload, deadline)
            except AIServiceError as exc:
                waiting = exc.code in AI_WAIT_CODES and waits < AI_MAX_WAITS
                if not exc.retryable or (attempt == max_attempts and not waiting):
                    raise
                retry_after = getattr(exc, "retry_after", None)
                wait = float(retry_after) if isinstance(retry_after, (int, float)) else attempt
                if _now() + wait + AI_MIN_ATTEMPT > deadline:
                    raise  # hết ngân sách thời gian: báo lỗi ngay, không để giao diện tự ngắt
                _sleep(wait)
                if waiting:
                    waits += 1
                else:
                    attempt += 1
                continue
            if not isinstance(done.get("reply"), str):
                raise AIServiceError("AI_SERVICE_INVALID_RESPONSE")
            return done


def ai_service_url() -> Optional[str]:
    """Đọc AI_SERVICE_URL mỗi lần gọi; để trống nghĩa là chưa nối ai_service."""
    url = os.getenv("AI_SERVICE_URL", "").strip()
    return url.rstrip("/") or None


SAMPLE_REPLY = ("Quy trình vay mua nhà gồm 5 giai đoạn: chuẩn bị hồ sơ, thẩm định, "
                "phê duyệt, ký hợp đồng và giải ngân, trả nợ. (dữ liệu mẫu)")
AI_ERROR_DETAIL = "Trợ lý AI đang bận hoặc chưa sẵn sàng, bạn vui lòng thử lại sau ít phút."


@app.post("/api/chat")
def chat(req: ChatRequest):
    base_url = ai_service_url()
    if base_url is None:
        # Chưa đặt AI_SERVICE_URL: giữ câu trả lời mẫu (docs/api.md mục 5)
        return {"reply": SAMPLE_REPLY, "updated_at": DATA_UPDATED, "estimate": None, "advice": None}
    try:
        done = ask_ai_service(mask_citizen_id(req.message), req.session_id, base_url,
                              client_request_id=str(req.client_request_id) if req.client_request_id else None)
    except AIServiceError as exc:
        logger.warning("ai_service lỗi: %s (retryable=%s)", exc.code, exc.retryable)
        raise HTTPException(status_code=502, detail=AI_ERROR_DETAIL) from exc
    estimate_card = _estimate_from_done(done.get("estimate"))
    advice_card = _advice_from_done(done.get("advice"))  # Issue #107: thẻ tư vấn
    # Có estimate thì lấy ngày của estimate; chỉ có advice thì lấy ngày của advice (góp ý PR #124)
    advice_date = (advice_card or {}).get("updated_at")
    updated_at = ((estimate_card or {}).get("updated_at")
                  or (advice_date if isinstance(advice_date, str) and advice_date else None)
                  or DATA_UPDATED)
    return {"reply": done["reply"], "updated_at": updated_at, "estimate": estimate_card,
            "advice": advice_card}



# ---------------------------------------------------------------------------
# DELETE /api/chat/{session_id}: xóa cuộc trò chuyện trên ai_service (Issue #56)
#   Gọi DELETE {AI_SERVICE_URL}/api/v1/conversations/{conversation_id}.
#   204 hoặc 404 (không có / đã xóa) -> 204. 503, lỗi mạng, hết giờ: thử lại tối đa 3 lần
#   rồi trả 502. Không ghi nội dung hội thoại vào log, chỉ ghi mã lỗi.
# ---------------------------------------------------------------------------
DELETE_ERROR_DETAIL = "Chưa xóa được dữ liệu trên máy chủ, bạn vui lòng thử lại sau."


def _delete_once(client: httpx.Client, url: str) -> None:
    """Gửi DELETE một lần; xóa xong (204) hoặc không tìm thấy (404) thì coi là thành công."""
    try:
        response = client.delete(url)
    except httpx.TimeoutException as exc:
        raise AIServiceError("AI_SERVICE_TIMEOUT", retryable=True) from exc
    except httpx.RequestError as exc:
        raise AIServiceError("AI_SERVICE_UNAVAILABLE", retryable=True) from exc
    if response.status_code in (200, 204, 404):
        return
    raise AIServiceError(f"HTTP_{response.status_code}", retryable=response.status_code >= 500)


def delete_conversation(session_id: str, base_url: str, timeout: float | None = None,
                        max_attempts: int = AI_MAX_ATTEMPTS) -> None:
    """Xóa cuộc trò chuyện của `session_id` trên ai_service, thử lại như ask_ai_service."""
    if timeout is None:
        timeout = float(os.getenv("AI_SERVICE_TIMEOUT", AI_DEFAULT_TIMEOUT))
    url = f"{base_url}/api/v1/conversations/{conversation_id(session_id)}"
    with httpx.Client(timeout=httpx.Timeout(timeout, connect=5.0), transport=_transport) as client:
        for attempt in range(1, max_attempts + 1):
            try:
                return _delete_once(client, url)
            except AIServiceError as exc:
                if not exc.retryable or attempt == max_attempts:
                    raise
                _sleep(attempt)


@app.delete("/api/chat/{session_id}", status_code=204)
def delete_chat(session_id: str):
    base_url = ai_service_url()
    if base_url is not None:  # chưa đặt AI_SERVICE_URL: chế độ câu trả lời mẫu không lưu gì
        try:
            delete_conversation(session_id, base_url)
        except AIServiceError as exc:
            logger.warning("Xóa cuộc trò chuyện lỗi: %s (retryable=%s)", exc.code, exc.retryable)
            raise HTTPException(status_code=502, detail=DELETE_ERROR_DETAIL) from exc
    return Response(status_code=204)

# /api/estimate: dùng chung backend/finance/calculator.py, không tự tính lại
class EstimateRequest(BaseModel):
    amount: int = Field(gt=0, description="Số tiền vay (VND, số nguyên)")
    years: int = Field(gt=0, le=35)
    rate: float = Field(8.5, ge=0, allow_inf_nan=False, description="Lãi suất %/năm (sau ưu đãi nếu có ưu đãi)")
    method: Literal["annuity", "reducing_balance"] = ANNUITY
    promo_rate: Optional[float] = Field(None, ge=0, allow_inf_nan=False, description="Lãi ưu đãi %/năm")
    promo_duration_months: int = Field(0, ge=0, description="Số tháng ưu đãi")
    grace_period_months: int = Field(0, ge=0, description="Số tháng đầu chỉ trả lãi (ân hạn nợ gốc), nhỏ hơn years * 12")
    # Có giá trị nhà thì trả thêm LTV; gửi đủ giá trị nhà và thu nhập thì tính thêm hạn mức vay tối đa
    property_value: Optional[int] = Field(None, gt=0, description="Giá trị nhà / tài sản bảo đảm (VND)")
    monthly_income: Optional[int] = Field(None, gt=0, description="Thu nhập ròng hằng tháng (VND)")
    existing_monthly_debt: int = Field(0, ge=0, description="Nợ khác phải trả hằng tháng (VND)")
    max_ltv_percent: float = Field(80, ge=1, le=100, allow_inf_nan=False,
                                   description="Tỷ lệ cho vay tối đa / giá trị nhà (%)")
    max_dti_percent: float = Field(50, gt=0, le=100, allow_inf_nan=False,
                                   description="Tỷ lệ trả nợ tối đa / thu nhập (%)")
    # Phí trả nợ trước hạn (việc 16 tuần 3): gửi cả hai thì tính bằng prepay_fee() của calculator.py
    prepay_amount: Optional[int] = Field(None, gt=0, description="Số gốc định trả trước (VND), không lớn hơn amount")
    prepay_fee_percent: Optional[float] = Field(None, ge=0, le=100, allow_inf_nan=False,
                                                description="Tỷ lệ phí trả trước hạn theo hợp đồng (%)")

    @field_validator("*", mode="before")
    @classmethod
    def _khong_nhan_true_false(cls, value):
        """Không cho true/false thay số (Pydantic tự đổi true thành 1)."""
        if isinstance(value, bool):
            raise ValueError("Phải là số, không nhận true/false")
        return value


def _max_loan(req: EstimateRequest) -> Optional[dict]:
    """Gọi max_loan() của calculator.py; không gửi thu nhập thì trả None."""
    if req.monthly_income is None:
        return None  # chỉ có giá trị nhà: vẫn trả ltv_percent, max_loan = null
    if req.property_value is None:
        raise ValueError("Cần nhập cả giá trị nhà và thu nhập hằng tháng để tính hạn mức vay tối đa")
    result = max_loan(req.property_value, req.monthly_income, req.years * 12, req.rate,
                      req.method, req.promo_rate, req.promo_duration_months, req.grace_period_months,
                      existing_monthly_debt=req.existing_monthly_debt,
                      max_ltv=req.max_ltv_percent, max_dti=req.max_dti_percent / 100)
    return {**result, "max_ltv_percent": float(req.max_ltv_percent),
            "max_dti_percent": float(req.max_dti_percent)}


def _ltv_percent(req: EstimateRequest) -> Optional[float]:
    """LTV (%) = ltv() của calculator.py × 100 (ltv() trả tỷ lệ, 0.5 = 50%). Không có giá trị nhà thì None."""
    if req.property_value is None:
        return None
    return round(ltv(req.amount, req.property_value) * 100, 2)


def _prepay(req: EstimateRequest) -> Optional[dict]:
    """Phí trả nợ trước hạn bằng prepay_fee() của calculator.py. Không gửi cả hai trường thì None."""
    if req.prepay_amount is None and req.prepay_fee_percent is None:
        return None
    if req.prepay_amount is None or req.prepay_fee_percent is None:
        raise ValueError("Cần nhập cả số tiền trả trước và tỷ lệ phí trả trước hạn")
    if req.prepay_amount > req.amount:
        raise ValueError("Số tiền trả trước không được lớn hơn số tiền vay")
    return {"amount": req.prepay_amount, "fee_percent": float(req.prepay_fee_percent),
            "fee": prepay_fee(req.prepay_amount, req.prepay_fee_percent)}


# estimate trong event `done` của ai_service (STT 18): frontend dùng để hiện thẻ ước tính
ESTIMATE_INPUTS = ("amount", "years", "rate", "method", "promo_rate", "promo_duration_months")
ESTIMATE_OUTPUTS = ("monthly_payment", "total_interest")
# Issue #87: chỉ thêm vào thẻ khi có ân hạn nợ gốc
GRACE_FIELDS = ("grace_period_months", "grace_monthly_payment", "after_grace_monthly_payment")


def _is_money(value) -> bool:
    """Số tiền VND hợp lệ: số nguyên, không âm (bool không tính là số)."""
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _estimate_from_done(raw) -> Optional[dict]:
    """Lấy `estimate` trong event `done`, cùng cấu trúc với response /api/estimate.

    - Không có estimate (null) thì trả None.
    - Kiểm tra đầu vào bằng EstimateRequest (cùng quy tắc với /api/estimate).
    - `monthly_payment`, `total_interest` phải là số nguyên ≥ 0 (VND); thiếu hoặc sai
      thì backend tự tính bằng calculator.py.
    - Dữ liệu sai thì bỏ qua (trả None) để câu trả lời chat vẫn hiện được.
    - Issue #87: có ân hạn nợ gốc (`grace_period_months` > 0) thì thẻ có thêm
      `grace_period_months`, `grace_monthly_payment`, `after_grace_monthly_payment`
      (backend tính bằng calculator.py). Không có ân hạn thì thẻ giữ nguyên như cũ.
    """
    if raw is None:
        return None
    try:
        params = {key: raw.get(key) for key in ESTIMATE_INPUTS}
        params["method"] = params["method"] or ANNUITY
        params["promo_duration_months"] = params["promo_duration_months"] or 0
        params["grace_period_months"] = raw.get("grace_period_months") or 0
        req = EstimateRequest(**params)
        source = raw
        grace_card = {}
        if req.grace_period_months:
            # Ân hạn: backend tự tính các số theo tháng ân hạn (ân hạn sai thì estimate() báo lỗi -> bỏ qua)
            full = estimate(req)
            grace_card = {key: full[key] for key in GRACE_FIELDS}
        if not all(_is_money(raw.get(key)) for key in ESTIMATE_OUTPUTS):
            # Thiếu số, hoặc số sai (âm, số lẻ, chuỗi...): backend tự tính bằng calculator.py
            if any(raw.get(key) is not None for key in ESTIMATE_OUTPUTS):
                logger.warning("Số tiền trong estimate của ai_service không hợp lệ, tính lại: %r", raw)
            source = estimate(req)
        updated = source.get("updated_at")
        # Chỉ trả các trường có trong hợp đồng (docs/api.md), bỏ trường lạ
        return {**req.model_dump(include=set(ESTIMATE_INPUTS)),
                **{key: source[key] for key in ESTIMATE_OUTPUTS},
                **grace_card,
                "updated_at": updated if isinstance(updated, str) and updated else DATA_UPDATED}
    except (AttributeError, TypeError, ValueError, HTTPException) as exc:
        logger.warning("Bỏ qua estimate không hợp lệ từ ai_service: %r (%s)", raw, exc)
        return None


@app.post("/api/estimate")
def estimate(req: EstimateRequest):
    try:
        rows = schedule(req.amount, req.years * 12, req.rate, req.method,
                        req.promo_rate, req.promo_duration_months, req.grace_period_months)
        limit = _max_loan(req)
        prepay = _prepay(req)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    highest = max(rows, key=lambda r: r["payment"])  # tháng trả cao nhất, bằng nhau thì lấy tháng sớm nhất
    grace = req.grace_period_months  # Issue #87: tháng ân hạn chỉ trả lãi, tháng grace + 1 bắt đầu trả gốc
    return {
        "amount": req.amount,
        "years": req.years,
        "rate": req.rate,
        "method": req.method,
        "promo_rate": req.promo_rate,
        "promo_duration_months": req.promo_duration_months,
        "grace_period_months": grace,
        "monthly_payment": rows[0]["payment"],  # tháng đầu tiên
        # Bug #81: có ưu đãi thì tháng đầu chưa chắc cao nhất; form dùng số này cho tỷ lệ trả nợ / thu nhập
        "max_monthly_payment": highest["payment"],
        "max_payment_month": highest["month"],
        "grace_monthly_payment": rows[0]["payment"] if grace else None,
        "after_grace_monthly_payment": rows[grace]["payment"] if grace else None,
        "total_interest": sum(r["interest"] for r in rows),
        "max_loan": limit,
        "ltv_percent": _ltv_percent(req),
        "prepay": prepay,
        "updated_at": DATA_UPDATED,
    }


# /api/banks: đọc dữ liệu mẫu do nhóm Dữ liệu nhập tay (docs/schema.md)
@lru_cache(maxsize=1)
def _load_banks() -> dict:
    with BANKS_FILE.open(encoding="utf-8") as f:
        return json.load(f)


@app.get("/api/banks")
def banks():
    data = _load_banks()
    return {
        "banks": data["banks"],
        "updated_at": data.get("updated_at", DATA_UPDATED),
        "is_sample": True,
    }


# /api/banks/rank: xếp hạng ngân hàng theo tổng chi phí vay, dùng rank_banks() của finance/ranking.py
class RankRequest(BaseModel):
    amount: int = Field(gt=0, description="Số tiền vay (VND, số nguyên)")
    years: int = Field(gt=0, le=35)
    method: Literal["annuity", "reducing_balance"] = ANNUITY
    grace_period_months: int = Field(0, ge=0, description="Số tháng ân hạn nợ gốc (chỉ trả lãi)")
    prepay_month: Optional[int] = Field(None, ge=1, description="Trả hết nợ sau bấy nhiêu tháng; null = giữ đến hết kỳ hạn")
    property_value: Optional[int] = Field(None, gt=0, description="Giá trị nhà, có thì loại ngân hàng có LTV tối đa thấp hơn mức cần vay")
    base_rate: Optional[float] = Field(None, ge=0, description="Lãi cơ sở %/năm, cộng floating_margin của ngân hàng")
    assumed_floating_rate: Optional[float] = Field(None, ge=0, description="Lãi thả nổi GIẢ ĐỊNH %/năm cho ngân hàng không công bố")


@app.post("/api/banks/rank")
def rank(req: RankRequest):
    data = _load_banks()
    try:
        result = rank_banks(data["banks"], req.amount, req.years * 12, req.method,
                            grace_period_months=req.grace_period_months,
                            prepay_month=req.prepay_month, property_value=req.property_value,
                            base_rate=req.base_rate, assumed_floating_rate=req.assumed_floating_rate)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {
        "ranked": result["ranked"],
        "excluded": result["excluded"],
        "assumptions": result["assumptions"],
        "updated_at": data.get("updated_at", DATA_UPDATED),
        "is_sample": True,
    }


# ---------------------------------------------------------------------------
# POST /api/advise: đánh giá khoản vay bằng assess() của finance/advice.py (Issue #107, docs/api.md mục 3.6)
#   Backend chỉ trả số và mã, không trả câu văn. Mọi ngưỡng đọc từ data/, không viết cứng.
# ---------------------------------------------------------------------------
class AdviseRequest(BaseModel):
    amount: int = Field(gt=0, strict=True, description="Số tiền vay (VND)")
    years: int = Field(ge=1, le=35, strict=True)
    method: Literal["annuity", "reducing_balance"] = ANNUITY
    rate: Optional[float] = Field(None, ge=0, allow_inf_nan=False,
                                  description="Lãi sau ưu đãi %/năm; null thì dùng lãi giả định trong nguong_tham_khao.json")
    promo_rate: Optional[float] = Field(None, ge=0, allow_inf_nan=False, description="Lãi ưu đãi %/năm")
    promo_duration_months: int = Field(0, ge=0, strict=True, description="Số tháng ưu đãi")
    monthly_income: Optional[int] = Field(None, gt=0, strict=True, description="Thu nhập ròng hằng tháng của hộ (VND)")
    existing_monthly_debt: int = Field(0, ge=0, strict=True, description="Nợ khác đang trả hằng tháng (VND)")
    monthly_expenses: Optional[int] = Field(None, ge=0, strict=True, description="Chi tiêu sinh hoạt hằng tháng (VND)")
    dependents: Optional[int] = Field(None, ge=0, le=20, strict=True, description="Số người phụ thuộc")
    property_value: Optional[int] = Field(None, gt=0, strict=True, description="Giá nhà (VND)")
    own_capital: Optional[int] = Field(None, ge=0, strict=True, description="Vốn tự có (VND)")
    age: Optional[int] = Field(None, ge=18, le=80, strict=True, description="Tuổi người vay chính")
    income_type: Optional[Literal["luong_on_dinh", "kinh_doanh", "khong_deu"]] = None
    preferred_bank: Optional[str] = Field(None, description="id ngân hàng trong data/banks_sample.json")
    emergency_savings: Optional[int] = Field(None, ge=0, strict=True,
                                             description="Tiền dự phòng còn lại sau khi mua nhà (VND)")
    existing_debt_months: Optional[int] = Field(None, ge=1, le=420, strict=True,
                                                description="Số tháng còn lại của khoản nợ đang trả")

    @field_validator("*", mode="before")
    @classmethod
    def _khong_nhan_true_false(cls, value):
        """Không cho true/false thay số (giống EstimateRequest)."""
        if isinstance(value, bool):
            raise ValueError("Phải là số, không nhận true/false")
        return value

    @model_validator(mode="after")
    def _uu_dai_di_cung_nhau(self):
        """promo_rate và promo_duration_months phải đi cùng nhau."""
        if (self.promo_rate is None) != (self.promo_duration_months == 0):
            raise ValueError("Lãi ưu đãi và số tháng ưu đãi phải nhập cùng nhau")
        return self


@lru_cache(maxsize=1)
def _reference() -> dict:
    """Dữ liệu tham chiếu cho assess(), đọc một lần bằng load_reference() của finance/advice.py."""
    return load_reference(DATA_DIR)


@app.post("/api/advise")
def advise(req: AdviseRequest):
    if req.preferred_bank is not None:
        bank_ids = {bank["id"] for bank in _load_banks()["banks"]}
        if req.preferred_bank not in bank_ids:
            raise HTTPException(status_code=422,
                                detail=f"Không có ngân hàng '{req.preferred_bank}' trong dữ liệu")
    try:
        return assess(**req.model_dump(), reference=_reference())
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


# ---------------------------------------------------------------------------
# POST /api/limit (docs/api.md mục 3.7) và POST /api/interest (mục 3.8): ai_service gọi khi khách hỏi
# hạn mức theo giới hạn tự nêu hoặc tiền lãi của một kỳ theo số ngày. Không tự thêm ngưỡng nào.
# ---------------------------------------------------------------------------
class _StrictNumbers(BaseModel):
    @field_validator("*", mode="before")
    @classmethod
    def _khong_nhan_true_false(cls, value):
        """Không cho true/false thay số (giống EstimateRequest)."""
        if isinstance(value, bool):
            raise ValueError("Phải là số, không nhận true/false")
        return value


class LimitCap(_StrictNumbers):
    basis: Literal["purchase_price", "appraised_value"]
    value: int = Field(gt=0, strict=True, description="Giá hợp đồng hoặc giá trị tài sản định giá (VND)")
    percent: float = Field(gt=0, le=100, allow_inf_nan=False, description="Tỷ lệ cho vay tối đa (%)")


class LimitOffer(_StrictNumbers):
    name: Optional[str] = Field(None, max_length=60)
    caps: list[LimitCap] = Field(min_length=1, max_length=4)


class LimitRequest(_StrictNumbers):
    offers: list[LimitOffer] = Field(default_factory=list, max_length=5)
    desired_amount: Optional[int] = Field(None, gt=0, strict=True, description="Số tiền khách muốn vay (VND)")
    purchase_price: Optional[int] = Field(None, gt=0, strict=True, description="Giá mua nhà (VND)")
    own_capital: Optional[int] = Field(None, ge=0, strict=True, description="Vốn tự có (VND)")
    monthly_income: Optional[int] = Field(None, gt=0, strict=True)
    existing_monthly_debt: int = Field(0, ge=0, strict=True)
    max_dti_percent: Optional[float] = Field(None, gt=0, le=100, allow_inf_nan=False,
                                             description="Tỷ lệ trả nợ tối đa trên thu nhập do khách nêu (%)")
    years: Optional[int] = Field(None, ge=1, le=35, strict=True)
    method: Literal["annuity", "reducing_balance"] = ANNUITY
    rates: list[Annotated[float, Field(ge=0, le=100, allow_inf_nan=False)]] = Field(default_factory=list, max_length=4)


@app.post("/api/limit")
def limit(req: LimitRequest):
    try:
        result = loan_limits(**req.model_dump())
    except (ValueError, OverflowError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    if not result["offers"] and result["desired_ltv_percent"] is None:
        raise HTTPException(status_code=422, detail=(
            "Cần giá trị tài sản kèm tỷ lệ cho vay, hoặc thu nhập kèm tỷ lệ trả nợ, thời hạn và lãi suất để tính hạn mức"))
    return {"input": req.model_dump(), **result, "updated_at": DATA_UPDATED}


class InterestRequest(_StrictNumbers):
    balance: int = Field(gt=0, strict=True, description="Dư nợ gốc (VND)")
    rate: float = Field(ge=0, le=100, allow_inf_nan=False, description="Lãi suất %/năm")
    days: int = Field(ge=1, le=366, strict=True, description="Số ngày của kỳ tính lãi")
    day_basis: Literal[360, 365] = 365


@app.post("/api/interest")
def interest(req: InterestRequest):
    return {**req.model_dump(), "interest": period_interest(req.balance, req.rate, req.days, req.day_basis),
            "updated_at": DATA_UPDATED}


# advice trong event `done` của ai_service (Issue #107, docs/api.md mục 3.2 và 5)
ADVICE_REQUIRED = ("input", "rating", "rate_scenarios")
ADVICE_RATINGS = ("an_toan", "can_can_nhac", "rui_ro_cao", "chua_du_thong_tin")


def _advice_from_done(raw) -> Optional[dict]:
    """Lấy `advice` trong event `done`. Giống _estimate_from_done() nhưng không tính lại.

    - Không có advice (null) thì trả None.
    - Thiếu `input`, `rating`, `rate_scenarios`, hoặc `rating` không thuộc 4 giá trị: ghi cảnh báo, trả None
      (câu trả lời chat vẫn hiện).
    - Hợp lệ thì trả nguyên vẹn.
    """
    if raw is None:
        return None
    if not isinstance(raw, dict) or any(key not in raw for key in ADVICE_REQUIRED) \
            or raw.get("rating") not in ADVICE_RATINGS:
        logger.warning("Bỏ qua advice không hợp lệ từ ai_service")
        return None
    return raw

