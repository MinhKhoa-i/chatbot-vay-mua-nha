"""Kiểm tra hợp đồng API trong docs/api.md."""
import json
from uuid import UUID

import httpx
import pytest
from fastapi.testclient import TestClient

import app.main as main_module
from app.main import SAMPLE_REPLY, app
from finance.calculator import ltv, max_loan, monthly_payment, prepay_fee, schedule, total_interest
from finance.ranking import rank_banks

client = TestClient(app)


def test_health():
    assert client.get("/api/health").json() == {"status": "ok"}


def test_chat_contract():
    body = client.post("/api/chat", json={"message": "quy trình vay", "session_id": "1"}).json()
    assert set(body) == {"reply", "updated_at", "estimate", "advice"}
    assert client.post("/api/chat", json={"message": ""}).status_code == 422


def test_estimate_dung_calculator():
    body = client.post("/api/estimate", json={"amount": 1_500_000_000, "years": 20}).json()
    assert body["method"] == "annuity" and body["rate"] == 8.5
    assert body["monthly_payment"] == monthly_payment(1_500_000_000, 240, 8.5)
    assert body["total_interest"] == total_interest(1_500_000_000, 240, 8.5)
    # Các trường ai_service (HttpLoanCalculator) bắt buộc phải có
    for key in ("amount", "years", "rate", "method", "monthly_payment", "total_interest", "updated_at"):
        assert key in body


def test_estimate_goc_deu_va_uu_dai():
    body = client.post("/api/estimate", json={
        "amount": 1_000_000_000, "years": 20, "rate": 10, "method": "reducing_balance",
        "promo_rate": 7, "promo_duration_months": 12,
    }).json()
    assert body["monthly_payment"] == monthly_payment(1_000_000_000, 240, 10, "reducing_balance", 7, 12)


@pytest.mark.parametrize("payload", [
    {"amount": 0, "years": 20},
    {"amount": 1e9, "years": 36},
    {"amount": 1e9, "years": 20, "method": "equal_principal"},
    {"amount": 1e9, "years": 20, "promo_rate": 7},            # thiếu số tháng ưu đãi
    {"amount": 1e9, "years": 1, "promo_rate": 7, "promo_duration_months": 24},
])
def test_estimate_dau_vao_sai(payload):
    assert client.post("/api/estimate", json=payload).status_code == 422


def test_estimate_uu_dai_thieu_so_thang_bao_cau_tieng_viet():
    """API-07: chỉ gửi promo_rate, thiếu promo_duration_months."""
    res = client.post("/api/estimate", json={"amount": 1_500_000_000, "years": 20, "promo_rate": 5.2})
    assert res.status_code == 422
    assert res.json()["detail"] == "Có lãi suất ưu đãi thì số tháng ưu đãi phải lớn hơn 0"


@pytest.mark.parametrize("origin", [
    "http://localhost:5173", "http://127.0.0.1:5173",
    "http://localhost:5174", "http://127.0.0.1:5174",
])
def test_cors_cho_phep_frontend(origin):
    """API-10: frontend ở cổng 5173, 5174 gọi được backend."""
    res = client.options("/api/estimate", headers={
        "Origin": origin, "Access-Control-Request-Method": "POST",
    })
    assert res.status_code == 200
    assert res.headers["access-control-allow-origin"] == origin


def test_cors_chan_origin_khac():
    """API-10: origin khác (ví dụ cổng 3000) bị chặn."""
    res = client.options("/api/estimate", headers={
        "Origin": "http://localhost:3000", "Access-Control-Request-Method": "POST",
    })
    assert res.status_code == 400
    assert "access-control-allow-origin" not in res.headers


def test_banks_theo_schema():
    body = client.get("/api/banks").json()
    assert body["is_sample"] is True and body["updated_at"]
    assert len(body["banks"]) >= 2
    for bank in body["banks"]:
        assert {"promo_rate", "promo_duration_months", "floating_margin"} <= set(bank["interest_rate"])
        assert {"max_ltv_percent", "max_loan_term_years"} <= set(bank["loan_limit"])
        assert set(bank["repayment_methods"]) <= {"annuity", "reducing_balance"}


# --- Hạn mức vay tối đa (STT 17 tuần 2) ---
def test_estimate_khong_gui_gia_tri_nha_thi_max_loan_null():
    body = client.post("/api/estimate", json={"amount": 1_500_000_000, "years": 20}).json()
    assert body["max_loan"] is None


def test_estimate_tra_han_muc_vay_toi_da_dung_calculator():
    body = client.post("/api/estimate", json={
        "amount": 1_500_000_000, "years": 20, "rate": 9.2,
        "promo_rate": 5.2, "promo_duration_months": 12,
        "property_value": 3_000_000_000, "monthly_income": 40_000_000,
        "existing_monthly_debt": 2_000_000, "max_ltv_percent": 70,
    }).json()
    expected = max_loan(3_000_000_000, 40_000_000, 240, 9.2, "annuity", 5.2, 12,
                        existing_monthly_debt=2_000_000, max_ltv=70, max_dti=0.5)
    limit = body["max_loan"]
    assert {k: limit[k] for k in expected} == expected
    assert limit["max_ltv_percent"] == 70 and limit["max_dti_percent"] == 50
    assert limit["max_loan"] == min(limit["by_ltv"], limit["by_dti"])
    assert limit["by_ltv"] == 2_100_000_000  # 70% giá trị nhà


def test_estimate_han_muc_bi_gioi_han_boi_thu_nhap():
    limit = client.post("/api/estimate", json={
        "amount": 1_000_000_000, "years": 20,
        "property_value": 10_000_000_000, "monthly_income": 20_000_000,
    }).json()["max_loan"]
    assert limit["limited_by"] == "dti" and limit["max_loan"] == limit["by_dti"]


@pytest.mark.parametrize("payload", [
    {"monthly_income": 40_000_000},                          # thiếu giá trị nhà
    {"property_value": 3e9, "monthly_income": 4e7, "max_ltv_percent": 0},
    {"property_value": 3e9, "monthly_income": 4e7, "max_ltv_percent": 0.5},   # LTV theo %, tối thiểu 1
    {"property_value": 3e9, "monthly_income": 4e7, "max_dti_percent": 120},
    {"property_value": 3e9, "monthly_income": 4e7, "existing_monthly_debt": -1},
])
def test_estimate_han_muc_dau_vao_sai(payload):
    res = client.post("/api/estimate", json={"amount": 1_000_000_000, "years": 20, **payload})
    assert res.status_code == 422


def test_estimate_thieu_mot_trong_hai_thi_bao_cau_tieng_viet():
    res = client.post("/api/estimate", json={"amount": 1e9, "years": 20, "monthly_income": 40_000_000})
    assert isinstance(res.json()["detail"], str)


# ---------------------------------------------------------------------------
# /api/estimate trả thêm LTV và phí trả trước hạn (việc 16 tuần 3)
# ---------------------------------------------------------------------------
def post_estimate(**extra):
    return client.post("/api/estimate", json={"amount": 1_500_000_000, "years": 20, **extra})


def test_estimate_co_gia_tri_nha_thi_tra_ltv():
    body = post_estimate(property_value=3_000_000_000).json()
    assert body["ltv_percent"] == 50
    assert body["max_loan"] is None  # không gửi thu nhập thì chưa tính hạn mức


def test_estimate_ltv_dung_ham_cua_calculator():
    body = post_estimate(property_value=2_000_000_000, monthly_income=40_000_000).json()
    assert body["ltv_percent"] == round(ltv(1_500_000_000, 2_000_000_000) * 100, 2) == 75
    assert body["max_loan"] is not None


def test_estimate_tra_phi_tra_truoc():
    body = post_estimate(prepay_amount=200_000_000, prepay_fee_percent=1).json()
    assert body["prepay"] == {"amount": 200_000_000, "fee_percent": 1, "fee": 2_000_000}
    assert body["prepay"]["fee"] == prepay_fee(200_000_000, 1)


@pytest.mark.parametrize("extra", [{"prepay_amount": 200_000_000}, {"prepay_fee_percent": 1}])
def test_estimate_thieu_mot_truong_phi_thi_422_tieng_viet(extra):
    res = post_estimate(**extra)
    assert res.status_code == 422
    assert res.json()["detail"] == "Cần nhập cả số tiền trả trước và tỷ lệ phí trả trước hạn"


def test_estimate_tra_truoc_lon_hon_khoan_vay_thi_422():
    res = post_estimate(prepay_amount=1_500_000_001, prepay_fee_percent=1)
    assert res.status_code == 422
    assert res.json()["detail"] == "Số tiền trả trước không được lớn hơn số tiền vay"


def test_estimate_request_cu_van_nhu_truoc():
    body = post_estimate().json()
    assert body["ltv_percent"] is None and body["prepay"] is None
    assert {"amount", "years", "rate", "method", "promo_rate", "promo_duration_months",
            "monthly_payment", "total_interest", "max_loan", "updated_at"} <= set(body)


@pytest.mark.parametrize("extra", [
    {"prepay_amount": 0, "prepay_fee_percent": 1},
    {"prepay_amount": 200_000_000, "prepay_fee_percent": -1},
    {"prepay_amount": 200_000_000, "prepay_fee_percent": 101},
])
def test_estimate_phi_tra_truoc_ngoai_khoang_thi_422(extra):
    assert post_estimate(**extra).status_code == 422


# Góp ý PR #60: true bị đổi thành 1, NaN/Infinity làm server lỗi 500
@pytest.mark.parametrize("extra", [
    {"amount": True}, {"years": True}, {"promo_duration_months": True},
    {"property_value": True}, {"rate": True}, {"prepay_amount": True, "prepay_fee_percent": 1},
])
def test_estimate_khong_nhan_true_false(extra):
    assert post_estimate(**extra).status_code == 422


@pytest.mark.parametrize("field", ["rate", "promo_rate", "max_ltv_percent", "max_dti_percent",
                                   "prepay_fee_percent"])
@pytest.mark.parametrize("value", ["NaN", "Infinity"])
def test_estimate_khong_nhan_nan_vo_cuc(field, value):
    body = '{"amount": 1500000000, "years": 20, "promo_duration_months": 12, ' \
           '"property_value": 3000000000, "monthly_income": 40000000, "prepay_amount": 1, ' \
           f'"prepay_fee_percent": 1, "{field}": {value}}}'
    res = client.post("/api/estimate", content=body, headers={"Content-Type": "application/json"})
    assert res.status_code == 422


# ---------------------------------------------------------------------------
# Bug #81 (FORM-15): trả thêm tháng trả cao nhất, vì có ưu đãi thì tháng đầu chưa chắc cao nhất
# ---------------------------------------------------------------------------
def test_estimate_goc_deu_co_uu_dai_thang_cao_nhat_la_thang_13():
    body = client.post("/api/estimate", json={
        "amount": 2_000_000_000, "years": 20, "rate": 10, "method": "reducing_balance",
        "promo_rate": 9, "promo_duration_months": 12,
    }).json()
    assert body["monthly_payment"] == 23_333_333          # tháng 1, vẫn giữ như cũ
    assert body["max_monthly_payment"] == 24_166_667      # tháng 13, hết ưu đãi
    assert body["max_payment_month"] == 13


def test_estimate_tra_deu_co_uu_dai_thang_cao_nhat_sau_uu_dai():
    body = client.post("/api/estimate", json={
        "amount": 2_000_000_000, "years": 20, "rate": 10, "promo_rate": 9, "promo_duration_months": 12,
    }).json()
    assert body["max_monthly_payment"] == 19_257_656 > body["monthly_payment"]
    assert body["max_payment_month"] == 13


@pytest.mark.parametrize("payload", [
    {"amount": 1_500_000_000, "years": 20},                                   # không ưu đãi
    {"amount": 1_000_000_000, "years": 20, "method": "reducing_balance"},     # gốc đều không ưu đãi
    {"amount": 2_000_000_000, "years": 20, "rate": 10, "promo_rate": 12, "promo_duration_months": 12},
])
def test_estimate_khong_uu_dai_hoac_uu_dai_cao_hon_thi_thang_dau_cao_nhat(payload):
    body = client.post("/api/estimate", json=payload).json()
    assert body["max_payment_month"] == 1
    assert body["max_monthly_payment"] == body["monthly_payment"]


def test_estimate_max_monthly_payment_dung_schedule():
    rows = schedule(2_000_000_000, 240, 10, "reducing_balance", 9, 12)
    body = client.post("/api/estimate", json={
        "amount": 2_000_000_000, "years": 20, "rate": 10, "method": "reducing_balance",
        "promo_rate": 9, "promo_duration_months": 12,
    }).json()
    assert body["max_monthly_payment"] == max(r["payment"] for r in rows)


# ---------------------------------------------------------------------------
# Issue #87 (EVAL-47): ân hạn nợ gốc, các tháng đầu chỉ trả lãi
# ---------------------------------------------------------------------------
EVAL_47 = {"amount": 1_200_000_000, "years": 20, "rate": 9, "method": "reducing_balance",
           "grace_period_months": 12}


def test_estimate_an_han_goc_dung_dap_an_eval_47():
    body = client.post("/api/estimate", json=EVAL_47).json()
    assert body["grace_period_months"] == 12
    assert body["grace_monthly_payment"] == 9_000_000             # chỉ trả lãi 1,2 tỷ × 9% / 12
    assert body["after_grace_monthly_payment"] == 14_263_158      # 1,2 tỷ / 228 tháng + lãi 9 triệu
    assert body["monthly_payment"] == 9_000_000
    assert body["max_monthly_payment"] == 14_263_158 and body["max_payment_month"] == 13


def test_estimate_an_han_goc_dung_schedule():
    rows = schedule(1_200_000_000, 240, 9, "reducing_balance", grace_period_months=12)
    body = client.post("/api/estimate", json=EVAL_47).json()
    assert body["total_interest"] == sum(r["interest"] for r in rows)
    assert body["after_grace_monthly_payment"] == rows[12]["payment"]


def test_estimate_an_han_goc_tra_deu():
    body = client.post("/api/estimate", json={**EVAL_47, "method": "annuity"}).json()
    rows = schedule(1_200_000_000, 240, 9, "annuity", grace_period_months=12)
    assert body["grace_monthly_payment"] == 9_000_000
    assert body["after_grace_monthly_payment"] == rows[12]["payment"]


def test_estimate_khong_an_han_thi_null():
    body = client.post("/api/estimate", json={"amount": 1_500_000_000, "years": 20}).json()
    assert body["grace_period_months"] == 0
    assert body["grace_monthly_payment"] is None and body["after_grace_monthly_payment"] is None


def test_estimate_an_han_tinh_ca_han_muc_vay():
    payload = {**EVAL_47, "property_value": 3_000_000_000, "monthly_income": 40_000_000}
    limit = client.post("/api/estimate", json=payload).json()["max_loan"]
    expected = max_loan(3_000_000_000, 40_000_000, 240, 9, "reducing_balance", grace_period_months=12)
    assert limit["by_dti"] == expected["by_dti"]


@pytest.mark.parametrize("months, detail", [
    (240, "Số tháng ân hạn gốc phải nhỏ hơn số tháng vay"),
    (300, "Số tháng ân hạn gốc phải nhỏ hơn số tháng vay"),
])
def test_estimate_an_han_bang_hoac_qua_ky_han_thi_422(months, detail):
    res = client.post("/api/estimate", json={**EVAL_47, "grace_period_months": months})
    assert res.status_code == 422 and res.json()["detail"] == detail


@pytest.mark.parametrize("value", [-1, 1.5, True])
def test_estimate_an_han_sai_kieu_thi_422(value):
    assert client.post("/api/estimate", json={**EVAL_47, "grace_period_months": value}).status_code == 422


# ---------------------------------------------------------------------------
# /api/chat nối ai_service (STT 16, docs/api.md mục 5)
# Không gọi ai_service thật: thay transport của httpx bằng MockTransport.
# ---------------------------------------------------------------------------
AI_URL = "http://ai.test"
SESSION = "2dd4d22a-993d-4a2e-b544-91409ebfb17b"


def sse(*events):
    """Ghép các event thành nội dung text/event-stream."""
    return "".join(f"event: {name}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"
                   for name, data in events)


def done(reply="Xin chào bạn", estimate=None, **extra):
    return ("done", {"conversation_id": SESSION, "client_request_id": "x",
                     "conversation_version": 1, "reply": reply, "estimate": estimate, **extra})


@pytest.fixture
def ai(monkeypatch):
    """Giả lập ai_service. Gán `ai.responses` là danh sách câu trả lời theo thứ tự;
    mỗi phần tử là chuỗi SSE, số mã HTTP, hoặc một exception của httpx."""
    class Fake:
        responses: list = []
        requests: list = []
        sleeps: list = []

    def handler(request: httpx.Request):
        Fake.requests.append(request)
        item = Fake.responses.pop(0)
        if isinstance(item, Exception):
            raise item
        if isinstance(item, int):
            return httpx.Response(item, json={"detail": "loi"})
        return httpx.Response(200, text=item, headers={"content-type": "text/event-stream"})

    Fake.responses, Fake.requests, Fake.sleeps = [], [], []
    monkeypatch.setenv("AI_SERVICE_URL", AI_URL + "/")
    monkeypatch.setattr(main_module, "_transport", httpx.MockTransport(handler))
    monkeypatch.setattr(main_module, "_sleep", Fake.sleeps.append)
    return Fake


def ask_chat(message="Hồ sơ vay gồm gì?", session_id=SESSION):
    return client.post("/api/chat", json={"message": message, "session_id": session_id})


def test_chua_dat_ai_service_url_thi_tra_cau_mau(monkeypatch):
    monkeypatch.delenv("AI_SERVICE_URL", raising=False)
    body = ask_chat().json()
    assert body["reply"] == SAMPLE_REPLY and body["estimate"] is None


def test_doc_sse_lay_reply_trong_done(ai):
    ai.responses = [sse(("delta", {"text": "Xin"}), ("delta", {"text": " chào"}), done("Xin chào bạn"))]
    res = ask_chat()
    assert res.status_code == 200
    assert res.json()["reply"] == "Xin chào bạn"
    assert set(res.json()) == {"reply", "updated_at", "estimate", "advice"}

    req = ai.requests[0]
    assert req.url == f"{AI_URL}/api/v1/conversations/{SESSION}/messages"
    payload = json.loads(req.content)
    assert payload["text"] == "Hồ sơ vay gồm gì?"
    assert UUID(payload["client_request_id"]).version == 4


def test_loi_retryable_thi_thu_lai_cung_client_request_id(ai):
    ai.responses = [sse(("error", {"code": "CONVERSATION_BUSY", "retryable": True, "retry_after": 1})),
                    sse(done("Đã xong"))]
    assert ask_chat().json()["reply"] == "Đã xong"
    ids = [json.loads(r.content)["client_request_id"] for r in ai.requests]
    assert len(ids) == 2 and ids[0] == ids[1]
    assert ai.sleeps == [1.0]


def test_loi_mang_va_5xx_cung_duoc_thu_lai(ai):
    ai.responses = [httpx.ConnectError("mat ket noi"), 503, sse(done("Ổn rồi"))]
    assert ask_chat().json()["reply"] == "Ổn rồi"
    assert len(ai.requests) == 3


def test_loi_khong_retryable_thi_bao_502_ngay(ai):
    ai.responses = [sse(("error", {"code": "MODEL_NOT_CONFIGURED", "retryable": False}))]
    res = ask_chat()
    assert res.status_code == 502 and isinstance(res.json()["detail"], str)
    assert len(ai.requests) == 1


def test_thu_lai_het_so_lan_thi_bao_502(ai):
    ai.responses = [sse(("error", {"code": "MODEL_TIMEOUT", "retryable": True}))] * main_module.AI_MAX_ATTEMPTS
    assert ask_chat().status_code == 502
    assert len(ai.requests) == main_module.AI_MAX_ATTEMPTS


def test_luong_ket_thuc_khong_co_done_thi_thu_lai(ai):
    ai.responses = [sse(("delta", {"text": "dang tra loi"})), sse(done("Hoàn tất"))]
    assert ask_chat().json()["reply"] == "Hoàn tất"


def test_session_id_khong_phai_uuid_van_giu_ngu_canh(ai):
    ai.responses = [sse(done()), sse(done())]
    ask_chat(session_id="phien-1")
    ask_chat(session_id="phien-1")
    paths = [r.url.path for r in ai.requests]
    assert paths[0] == paths[1]
    UUID(paths[0].split("/")[4])  # là UUID hợp lệ


# ---------------------------------------------------------------------------
# DELETE /api/chat/{session_id}: xóa cuộc trò chuyện (Issue #56)
# ---------------------------------------------------------------------------
def delete_chat(session_id=SESSION):
    return client.delete(f"/api/chat/{session_id}")


def test_xoa_chua_dat_ai_service_url_thi_204(monkeypatch):
    monkeypatch.delenv("AI_SERVICE_URL", raising=False)
    res = delete_chat()
    assert res.status_code == 204 and res.content == b""


@pytest.mark.parametrize("status", [204, 404])
def test_xoa_thanh_cong_hoac_khong_co_thi_204(ai, status):
    ai.responses = [status]
    assert delete_chat().status_code == 204
    req = ai.requests[0]
    assert req.method == "DELETE"
    assert req.url == f"{AI_URL}/api/v1/conversations/{SESSION}"


def test_xoa_loi_tam_thoi_thi_thu_lai(ai):
    ai.responses = [503, httpx.ConnectError("mat ket noi"), 204]
    assert delete_chat().status_code == 204
    assert len(ai.requests) == 3


@pytest.mark.parametrize("error", [503, httpx.ReadTimeout("het gio"), httpx.ConnectError("mat ket noi")])
def test_xoa_loi_het_so_lan_thi_502_cau_tieng_viet(ai, error):
    ai.responses = [error] * main_module.AI_MAX_ATTEMPTS
    res = delete_chat()
    assert res.status_code == 502
    assert res.json()["detail"] == main_module.DELETE_ERROR_DETAIL
    assert len(ai.requests) == main_module.AI_MAX_ATTEMPTS


def test_xoa_session_id_khong_phai_uuid_doi_giong_post_chat(ai):
    ai.responses = [sse(done()), 204]
    ask_chat(session_id="phien-1")
    delete_chat("phien-1")
    chat_path, delete_path = (r.url.path for r in ai.requests)
    assert delete_path == chat_path.removesuffix("/messages")

# ---------------------------------------------------------------------------
# /api/chat trả estimate lấy từ event done (STT 18)
# ---------------------------------------------------------------------------
ESTIMATE = {"amount": 1_000_000_000, "years": 20, "rate": 9.5, "method": "annuity",
            "promo_rate": None, "promo_duration_months": 0,
            "monthly_payment": 9_321_347, "total_interest": 1_237_123_280, "updated_at": "2026-11-11"}


def test_chat_tra_estimate_lay_tu_event_done(ai):
    ai.responses = [sse(done("Khoản vay 1 tỷ...", ESTIMATE))]
    body = ask_chat("Tôi muốn vay 1 tỷ trong 20 năm").json()
    assert body["estimate"] == ESTIMATE
    assert body["updated_at"] == "2026-11-11"


def test_chat_estimate_null_khi_khong_tinh(ai):
    ai.responses = [sse(done("Hồ sơ gồm...", None))]
    body = ask_chat().json()
    assert body["estimate"] is None and body["updated_at"]


def test_chat_estimate_thieu_so_tien_tra_thi_backend_tu_tinh(ai):
    partial = {"amount": 1_000_000_000, "years": 20, "rate": 9.5}
    ai.responses = [sse(done("Khoản vay 1 tỷ...", partial))]
    est = ask_chat().json()["estimate"]
    assert est["monthly_payment"] == monthly_payment(1_000_000_000, 240, 9.5)
    assert est["total_interest"] == total_interest(1_000_000_000, 240, 9.5)
    assert est["method"] == "annuity"
    assert "max_loan" not in est  # chỉ trả trường có trong hợp đồng


@pytest.mark.parametrize("bad", ["chuoi", {"years": 20}, {"amount": -5, "years": 20, "rate": 9}])
def test_chat_estimate_sai_thi_bo_qua_van_tra_loi(ai, bad):
    ai.responses = [sse(done("Vẫn trả lời", bad))]
    body = ask_chat().json()
    assert body["reply"] == "Vẫn trả lời" and body["estimate"] is None


def test_chat_estimate_bo_truong_la_khong_co_trong_hop_dong(ai):
    ai.responses = [sse(done("Khoản vay 1 tỷ...", {**ESTIMATE, "cccd": "0123"}))]
    est = ask_chat().json()["estimate"]
    assert "cccd" not in est
    assert est == ESTIMATE


@pytest.mark.parametrize("bad_numbers", [
    {"monthly_payment": -1},                                   # số âm
    {"total_interest": -1_000},
    {"monthly_payment": 9_321_347.5},                          # không phải số nguyên
    {"monthly_payment": "9321347"},                            # chuỗi
    {"total_interest": True},                                  # bool
])
def test_chat_estimate_so_tien_sai_thi_backend_tinh_lai(ai, bad_numbers):
    """Việc 14: monthly_payment, total_interest phải là số nguyên ≥ 0."""
    ai.responses = [sse(done("Khoản vay 1 tỷ...", {**ESTIMATE, **bad_numbers}))]
    body = ask_chat().json()
    est = body["estimate"]
    assert body["reply"] == "Khoản vay 1 tỷ..."
    assert est["monthly_payment"] == monthly_payment(1_000_000_000, 240, 9.5)
    assert est["total_interest"] == total_interest(1_000_000_000, 240, 9.5)


def test_chat_estimate_so_tien_bang_0_van_hop_le(ai):
    """Lãi suất 0% thì tổng lãi bằng 0, vẫn là số hợp lệ."""
    zero = {**ESTIMATE, "rate": 0, "monthly_payment": 4_166_667, "total_interest": 0}
    ai.responses = [sse(done("Lãi 0%", zero))]
    assert ask_chat().json()["estimate"] == zero


@pytest.mark.parametrize("bad_date", [123, "", None])
def test_chat_estimate_updated_at_khong_phai_chuoi_thi_dung_ngay_backend(ai, bad_date):
    ai.responses = [sse(done("Khoản vay 1 tỷ...", {**ESTIMATE, "updated_at": bad_date}))]
    body = ask_chat().json()
    assert body["estimate"]["updated_at"] == main_module.DATA_UPDATED
    assert body["updated_at"] == main_module.DATA_UPDATED


def test_chat_estimate_co_an_han_goc_thi_giu_an_han(ai):
    # Issue #87: ai_service gửi kèm grace_period_months thì thẻ ước tính giữ ân hạn
    raw = {"amount": 1_200_000_000, "years": 20, "rate": 9, "method": "reducing_balance",
           "grace_period_months": 12}
    ai.responses = [sse(done("Ân hạn 12 tháng...", raw))]
    est = ask_chat().json()["estimate"]
    rows = schedule(1_200_000_000, 240, 9, "reducing_balance", grace_period_months=12)
    assert est["grace_period_months"] == 12
    assert est["grace_monthly_payment"] == 9_000_000            # 12 tháng đầu chỉ trả lãi
    assert est["after_grace_monthly_payment"] == rows[12]["payment"]
    assert est["monthly_payment"] == rows[0]["payment"]
    assert est["total_interest"] == sum(r["interest"] for r in rows)


def test_chat_estimate_an_han_bang_0_thi_the_nhu_cu(ai):
    ai.responses = [sse(done("Khoản vay 1 tỷ...", {**ESTIMATE, "grace_period_months": 0}))]
    assert ask_chat().json()["estimate"] == ESTIMATE


@pytest.mark.parametrize("bad_grace", [-1, 240, 300, True, 1.5, "abc"])
def test_chat_estimate_an_han_sai_thi_bo_qua_van_tra_loi(ai, bad_grace):
    ai.responses = [sse(done("Vẫn trả lời", {**ESTIMATE, "grace_period_months": bad_grace}))]
    body = ask_chat().json()
    assert body["reply"] == "Vẫn trả lời" and body["estimate"] is None


# ---------------------------------------------------------------------------
# /api/banks/rank: xếp hạng ngân hàng (việc 15)
# ---------------------------------------------------------------------------
BANKS = main_module._load_banks()["banks"]


def rank(**payload):
    return client.post("/api/banks/rank", json={"amount": 1_500_000_000, "years": 20, **payload})


def test_rank_dung_rank_banks():
    body = rank(assumed_floating_rate=10).json()
    assert set(body) == {"ranked", "excluded", "assumptions", "updated_at", "is_sample"}
    expected = rank_banks(BANKS, 1_500_000_000, 240, assumed_floating_rate=10)
    assert body["ranked"] == expected["ranked"] and body["excluded"] == expected["excluded"]
    assert body["assumptions"] == {"floating_rate": 10}
    assert body["is_sample"] is True and body["updated_at"]


def test_rank_xep_tu_re_den_dat():
    costs = [b["total_cost"] for b in rank(assumed_floating_rate=10).json()["ranked"]
             if b["total_cost"] is not None]
    assert costs and costs == sorted(costs)


def test_rank_thieu_lai_tha_noi_thi_bi_loai_kem_ly_do():
    body = rank().json()
    for bank in body["excluded"]:
        assert {"id", "short_name", "reason"} <= set(bank) and bank["reason"]
    assert len(body["ranked"]) + len(body["excluded"]) == len(BANKS)


def test_rank_du_tham_so_giong_goi_truc_tiep():
    params = {"method": "reducing_balance", "grace_period_months": 6, "prepay_month": 36,
              "property_value": 2_000_000_000, "assumed_floating_rate": 10.5}
    body = rank(**params).json()
    expected = rank_banks(BANKS, 1_500_000_000, 240, "reducing_balance", grace_period_months=6,
                          prepay_month=36, property_value=2_000_000_000, assumed_floating_rate=10.5)
    assert body["ranked"] == expected["ranked"] and body["excluded"] == expected["excluded"]


@pytest.mark.parametrize("payload", [
    {"amount": 0},
    {"years": 36},
    {"method": "equal_principal"},
    {"grace_period_months": -1},
    {"prepay_month": 0},
    {"property_value": 0},
    {"assumed_floating_rate": -1},
])
def test_rank_dau_vao_sai(payload):
    assert rank(**payload).status_code == 422


@pytest.mark.parametrize("payload", [
    {"prepay_month": 240},            # phải nhỏ hơn số tháng vay
    {"grace_period_months": 240},     # ân hạn phải nhỏ hơn số tháng vay
])
def test_rank_ranking_tu_choi_thi_bao_cau_tieng_viet(payload):
    res = rank(**payload)
    assert res.status_code == 422 and isinstance(res.json()["detail"], str)


# ---------------------------------------------------------------------------
# /api/advise và advice trong /api/chat (Issue #107, docs/api.md mục 3.6)
# ---------------------------------------------------------------------------
ADVISE_BODY = {"amount": 3_000_000_000, "years": 20, "monthly_income": 40_000_000,
               "monthly_expenses": 12_000_000, "dependents": 1, "property_value": 4_500_000_000,
               "own_capital": 1_500_000_000, "age": 35, "income_type": "luong_on_dinh"}


def advise(**payload):
    return client.post("/api/advise", json=payload)


def test_advise_vi_du_chuan():
    body = advise(**ADVISE_BODY).json()
    assert body["rating"] == "rui_ro_cao"
    assert body["rate_scenarios"][0]["first_payment"] == 28_950_649
    assert body["input"]["rate"] == 10.0  # lãi giả định


def test_advise_khop_api_estimate():
    body = advise(**ADVISE_BODY).json()
    est = client.post("/api/estimate", json={"amount": 3_000_000_000, "years": 20,
                                             "rate": body["input"]["rate"]}).json()
    assert body["rate_scenarios"][0]["first_payment"] == est["monthly_payment"]


def test_advise_chi_co_amount_years():
    res = advise(amount=3_000_000_000, years=20)
    assert res.status_code == 200
    assert res.json()["rating"] == "chua_du_thong_tin"


def test_advise_goi_assess_voi_input_va_reference(monkeypatch):
    seen = {}

    def fake_assess(**kwargs):
        seen.update(kwargs)
        return {"rating": "an_toan"}
    monkeypatch.setattr(main_module, "assess", fake_assess)
    assert advise(**ADVISE_BODY).json() == {"rating": "an_toan"}
    assert seen["amount"] == 3_000_000_000 and seen["rate"] is None and seen["method"] == "annuity"
    assert set(seen["reference"]) == {"nguong_tham_khao", "chi_phi_mua_nha", "banks_sample"}


def test_advise_assess_bao_loi_thi_422(monkeypatch):
    def fake_assess(**kwargs):
        raise ValueError("Số tháng ưu đãi phải nhỏ hơn số tháng vay")
    monkeypatch.setattr(main_module, "assess", fake_assess)
    res = advise(**ADVISE_BODY)
    assert res.status_code == 422
    assert res.json()["detail"] == "Số tháng ưu đãi phải nhỏ hơn số tháng vay"


@pytest.mark.parametrize("bad", [
    {"amount": None},                     # thiếu amount
    {"years": 40},
    {"years": 0},
    {"monthly_income": True},
    {"amount": 3e9},                      # số nguyên không nhận số thực
    {"rate": float("nan")},
    {"dependents": 21},
    {"age": 17},
    {"income_type": "khac"},
    {"promo_rate": 6},                    # ưu đãi phải đi cùng số tháng
    {"promo_duration_months": 12},
    {"emergency_savings": -1},
    {"existing_debt_months": 0},
    {"existing_debt_months": 421},
])
def test_advise_sai_dau_vao_thi_422(bad):
    body = {k: v for k, v in {**ADVISE_BODY, **bad}.items() if v is not None}
    res = client.post("/api/advise", content=json.dumps(body), headers={"Content-Type": "application/json"})
    assert res.status_code == 422


def test_advise_du_phong_va_no_hien_co():
    """#143: tiền dự phòng còn lại (HS-01) và số tháng còn lại của nợ hiện có (HS-08)."""
    body = advise(**ADVISE_BODY, emergency_savings=100_000_000, existing_monthly_debt=4_000_000,
                  existing_debt_months=18).json()
    assert body["input"]["emergency_savings"] == 100_000_000
    assert body["emergency_fund"]["current"] == 100_000_000
    assert body["emergency_fund"]["shortfall"] == body["emergency_fund"]["amount"] - 100_000_000
    assert "DU_PHONG_DUOI_KHUYEN_NGHI" in body["reasons"]
    assert body["existing_debt_end"]["months"] == 18
    assert body["existing_debt_end"]["residual_monthly"] == body["residual_monthly"] + 4_000_000
    assert advise(**ADVISE_BODY).json()["existing_debt_end"] is None


def test_advise_ngan_hang_khong_co_thi_422():
    res = advise(**ADVISE_BODY, preferred_bank="abc")
    assert res.status_code == 422
    assert "abc" in res.json()["detail"]


ADVICE = {"input": {"amount": 3_000_000_000, "years": 20, "rate": 10.0}, "rating": "rui_ro_cao",
          "reasons": ["DTI_VUOT_NGUONG"], "rate_scenarios": [{"code": "co_so", "first_payment": 28_950_649}],
          "profile": {"monthly_income": 40_000_000}, "ranked_banks": [], "updated_at": "2026-11-26"}


def test_chat_chuyen_tiep_advice_nguyen_ven(ai):
    ai.responses = [sse(done("Khoản vay rủi ro cao...", advice=ADVICE))]
    body = ask_chat().json()
    assert body["advice"] == ADVICE and body["estimate"] is None


def test_chat_chuyen_tiep_advice_what_if_nguyen_ven(ai):
    # Issue #114: phương án "nếu… thì sao" có thêm advice.what_if, backend trả nguyên vẹn.
    advice = {**ADVICE, "what_if": {"changes": {"years": 25},
                                    "before_profile": {"years": 20, "monthly_income": 40_000_000}}}
    ai.responses = [sse(done("So sánh phương án...", advice=advice))]
    assert ask_chat().json()["advice"] == advice


def test_chat_khong_co_advice_thi_null(ai):
    ai.responses = [sse(done("Hồ sơ gồm..."))]
    assert ask_chat().json()["advice"] is None


@pytest.mark.parametrize("bad", [
    {k: v for k, v in ADVICE.items() if k != "rating"},          # thiếu rating
    {k: v for k, v in ADVICE.items() if k != "input"},
    {k: v for k, v in ADVICE.items() if k != "rate_scenarios"},
    {**ADVICE, "rating": "tot"},                                  # rating lạ
    "chuoi",
])
def test_chat_advice_sai_thi_null_van_tra_loi(ai, bad):
    ai.responses = [sse(done("Vẫn trả lời", advice=bad))]
    body = ask_chat().json()
    assert body["reply"] == "Vẫn trả lời" and body["advice"] is None



def test_chat_chi_co_advice_thi_updated_at_lay_theo_advice(ai):
    # Góp ý PR #124: không có estimate thì updated_at lấy advice["updated_at"], không rơi về DATA_UPDATED
    ai.responses = [sse(done("Khoản vay rủi ro cao...", advice=ADVICE))]
    assert ask_chat().json()["updated_at"] == "2026-11-26"


def test_chat_co_ca_estimate_va_advice_thi_updated_at_lay_theo_estimate(ai):
    ai.responses = [sse(done("...", ESTIMATE, advice={**ADVICE, "updated_at": "2026-12-01"}))]
    assert ask_chat().json()["updated_at"] == ESTIMATE["updated_at"]


# ---------------------------------------------------------------------------
# Giới hạn thời gian, mã yêu cầu gửi lại và che số căn cước (docs/api.md mục 3.2, 5)
# ---------------------------------------------------------------------------
def test_tong_thoi_gian_thu_lai_nho_hon_gioi_han_cua_giao_dien(ai, monkeypatch):
    """Lần thử đầu đã tốn gần hết ngân sách thì báo 502 ngay, không thử tiếp."""
    clock = iter([0.0, 0.0, 108.0, 108.0, 108.0])
    monkeypatch.setattr(main_module, "_now", lambda: next(clock))
    ai.responses = [503, sse(done("Không tới lượt"))]
    assert ask_chat().status_code == 502
    assert len(ai.requests) == 1 and ai.sleeps == []
    assert main_module.AI_TOTAL_BUDGET < 120  # CHAT_TIMEOUT_MS trong frontend/src/config.js


def test_luong_sse_qua_lau_thi_coi_la_het_gio(ai, monkeypatch):
    clock = iter([0.0, 0.0, 111.0, 111.0, 111.0])
    monkeypatch.setattr(main_module, "_now", lambda: next(clock))
    ai.responses = [sse(("delta", {"text": "Xin"}), done("Quá muộn"))]
    assert ask_chat().status_code == 502


def test_gui_lai_cung_client_request_id_cua_giao_dien(ai):
    key = "1b4e28ba-2fa1-4d2b-883f-0016d3cca427"
    ai.responses = [sse(done("Đã trả lời"))]
    res = client.post("/api/chat", json={"message": "Xin chào", "session_id": SESSION, "client_request_id": key})
    assert res.status_code == 200
    assert json.loads(ai.requests[0].content)["client_request_id"] == key
    assert client.post("/api/chat", json={"message": "x", "client_request_id": "abc"}).status_code == 422


@pytest.mark.parametrize("text,sent", [
    ("CCCD của tôi là 079201001234 nhé", "CCCD của tôi là [đã ẩn số căn cước] nhé"),
    ("số 079 201 001 234, vay 1.500.000.000 đồng", "số [đã ẩn số căn cước], vay 1.500.000.000 đồng"),
    ("gọi tôi 0901234567", "gọi tôi 0901234567"),
    ("vay 120000000000 đồng trong 20 năm", "vay 120000000000 đồng trong 20 năm"),
])
def test_che_so_can_cuoc_truoc_khi_gui_ai_service(ai, text, sent):
    ai.responses = [sse(done("ok"))]
    assert ask_chat(text).status_code == 200
    assert json.loads(ai.requests[0].content)["text"] == sent


# ---------------------------------------------------------------------------
# /api/limit và /api/interest (docs/api.md mục 3.7, 3.8)
# ---------------------------------------------------------------------------
def cap(value, percent, basis="appraised_value"):
    return {"basis": basis, "value": value, "percent": percent}


def test_han_muc_theo_tai_san_va_phan_vuot():
    """EVAL-43, EVAL-60: định giá 2,5 tỷ × 80% = 2 tỷ; muốn vay 2,2 tỷ, giá mua 3 tỷ, có 800 triệu."""
    body = client.post("/api/limit", json={
        "offers": [{"caps": [cap(2_500_000_000, 80)]}], "desired_amount": 2_200_000_000,
        "purchase_price": 3_000_000_000, "own_capital": 800_000_000}).json()
    offer = body["offers"][0]
    assert offer["by_asset"] == offer["max_loan"] == 2_000_000_000
    assert offer["over_desired"] == 200_000_000
    assert (offer["cash_needed"], offer["cash_shortfall"]) == (1_000_000_000, 200_000_000)
    assert body["desired_ltv_percent"] == 73.33 and body["best"] is None


def test_so_sanh_hai_de_nghi_lay_gioi_han_nho_nhat():
    """EVAL-45: A = min(2 tỷ, 2,4 tỷ × 70%) = 1,68 tỷ; B = 2,4 tỷ × 80% = 1,92 tỷ."""
    body = client.post("/api/limit", json={"offers": [
        {"name": "A", "caps": [cap(2_000_000_000, 100, "purchase_price"), cap(2_400_000_000, 70)]},
        {"name": "B", "caps": [cap(2_400_000_000, 80)]}]}).json()
    assert [o["max_loan"] for o in body["offers"]] == [1_680_000_000, 1_920_000_000]
    assert body["best"] == {"name": "B", "difference": 240_000_000}


def test_han_muc_theo_thu_nhap_o_nhieu_muc_lai():
    """EVAL-55: thu nhập 40 triệu, nợ 5 triệu, trả nợ tối đa 50%, tài sản 3 tỷ × 80%, 20 năm."""
    body = client.post("/api/limit", json={
        "offers": [{"caps": [cap(3_000_000_000, 80)]}], "monthly_income": 40_000_000,
        "existing_monthly_debt": 5_000_000, "max_dti_percent": 50, "years": 20, "rates": [10, 12]}).json()
    assert body["payment_capacity"] == 15_000_000
    rows = body["offers"][0]["by_rate"]
    assert [(r["rate"], r["max_loan"], r["limited_by"]) for r in rows] == [
        (10, 1_554_369_280, "income"), (12, 1_362_291_245, "income")]
    assert body["offers"][0]["max_loan"] == 1_362_291_245


def test_chi_co_thu_nhap_van_tinh_duoc_han_muc():
    body = client.post("/api/limit", json={"monthly_income": 35_000_000, "existing_monthly_debt": 4_000_000,
                                           "max_dti_percent": 40, "years": 20, "rates": [9.5]}).json()
    assert body["offers"][0]["max_loan"] == 1_072_810_365 and body["offers"][0]["by_asset"] is None


def test_han_muc_chi_tinh_ltv():
    body = client.post("/api/limit", json={"desired_amount": 1_500_000_000, "purchase_price": 2_500_000_000}).json()
    assert body["desired_ltv_percent"] == 60 and body["offers"] == []


@pytest.mark.parametrize("payload", [
    {}, {"monthly_income": 25_000_000}, {"offers": [{"caps": []}]},
    {"offers": [{"caps": [cap(1_000_000_000, 120)]}]}, {"offers": [{"caps": [cap(True, 80)]}]},
    {"monthly_income": 1, "max_dti_percent": 50, "years": 36, "rates": [10]},
])
def test_han_muc_thieu_hoac_sai_thi_422(payload):
    assert client.post("/api/limit", json=payload).status_code == 422


def test_lai_mot_ky_theo_so_ngay():
    """EVAL-16: 1,2 tỷ × 9% × 30 / 365 = 8.876.712 đồng."""
    body = client.post("/api/interest", json={"balance": 1_200_000_000, "rate": 9, "days": 30}).json()
    assert body["interest"] == 8_876_712 and body["day_basis"] == 365
    other = client.post("/api/interest", json={"balance": 1_200_000_000, "rate": 9, "days": 30, "day_basis": 360})
    assert other.json()["interest"] == 9_000_000


@pytest.mark.parametrize("change", [{"balance": 0}, {"rate": -1}, {"days": 0}, {"days": 400}, {"day_basis": 366}])
def test_lai_mot_ky_sai_dau_vao_thi_422(change):
    assert client.post("/api/interest", json={"balance": 1, "rate": 9, "days": 30, **change}).status_code == 422


def test_chat_cho_luot_dang_xu_ly_khong_tinh_la_lan_thu(ai):
    """Lượt trước còn chạy ở ai_service: chờ rồi hỏi lại bằng cùng mã, quá 3 lần vẫn không báo lỗi."""
    busy = sse(("error", {"code": "MESSAGE_PROCESSING", "retryable": True, "retry_after": 1}))
    ai.responses = [busy] * 5 + [sse(done("Xong rồi"))]

    assert ask_chat().json()["reply"] == "Xong rồi"
    assert len(ai.requests) == 6
    assert ai.sleeps == [1.0] * 5
