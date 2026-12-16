import asyncio
import logging
import re
from dataclasses import asdict, dataclass, replace
from decimal import Decimal
from typing import Any

from app.application.use_cases.compare_banks import PREPAY_FIELDS
from app.domain.entities.advice_profile import WHAT_IF_DELTA_FIELDS, AdviceProfile
from app.domain.entities.bank_rank import BankRankRequest, BankRankResult, RankedBank
from app.domain.entities.knowledge_evidence import GroundedContext
from app.domain.entities.loan_advice import LoanAdviceInput, LoanAdviceResult
from app.domain.entities.loan_estimate import ANNUITY
from app.domain.errors import RetrievalError
from app.domain.ports.advice_extractor import AdviceExtractionError, AdviceExtractor
from app.domain.ports.bank_ranker import BankRankError, BankRanker
from app.domain.ports.knowledge_retrieval import KnowledgeRetriever
from app.domain.ports.loan_advisor import LoanAdviceError, LoanAdvisor
from app.domain.ports.prompt_catalog import PromptCatalog, PromptName

logger = logging.getLogger(__name__)
_TOP_RANKED_BANKS = 3
_ADVICE_RETRIEVAL_TERMS = "hồ sơ quy trình vay mua nhà rủi ro lời khuyên"
_MONEY_FIELDS = (
    "amount", "monthly_income", "monthly_expenses", "property_value", "own_capital", "existing_monthly_debt",
)
# Khách hỏi xác suất/khả năng được duyệt: phải từ chối nêu con số, kể cả khi hồ sơ còn thiếu thông tin.
_APPROVAL_ODDS = re.compile(
    r"(xác suất|tỷ lệ|tỉ lệ|khả năng|cơ hội|(bao nhiêu|mấy) (phần trăm|%))[^.?!\n]{0,40}duyệt"
    r"|duyệt[^.?!\n]{0,40}((bao nhiêu|mấy) (phần trăm|%)|xác suất)",
    re.IGNORECASE,
)
_MAGNITUDE_SLIPS = tuple(Decimal(10) ** k for k in (1, 2, 3, -1, -2, -3))


def _fix_magnitude_slips(updates: dict, text: str, history: tuple[tuple[str, str], ...]) -> dict:
    """Sửa số tiền LLM trích lệch bậc (\"15 triệu\" → 150.000) khi đúng số khách nêu lệch 10/100/1000 lần.

    Chỉ sửa khi số trích ra không có trong lời khách mà số nhân/chia 10^k thì có; số khác giữ nguyên.
    """
    from app.application.use_cases.advice_numbers import user_numbers

    stated = user_numbers(text)
    for role, content in history:
        if role == "user":
            stated |= user_numbers(content)
    fixed = dict(updates)
    for field in _MONEY_FIELDS:
        value = fixed.get(field)
        if not value or Decimal(value) in stated:
            continue
        for factor in _MAGNITUDE_SLIPS:
            candidate = Decimal(value) * factor
            if candidate in stated and candidate == candidate.to_integral_value():
                logger.warning("ADVICE_MONEY_MAGNITUDE_FIXED field=%s", field)
                fixed[field] = int(candidate)
                break
    return fixed

_METHOD_NAMES = {"annuity": "trả đều gốc và lãi", "reducing_balance": "gốc trả đều, lãi giảm dần"}
_ALTERNATIVE_NAMES = {
    "keo_dai_thoi_han": "Kéo dài thời hạn",
    "tra_goc_deu": "Chuyển sang gốc trả đều (giảm tổng lãi, tháng đầu cao hơn)",
    "giam_khoan_vay": "Giảm khoản vay",
    "them_nguoi_cung_tra": "Thêm người cùng trả nợ",
}


def _named_alternatives(alternatives: Any) -> list[dict[str, Any]]:
    """Gắn tên phương án và phương thức trả bằng tiếng Việt để mô hình không gắn nhầm (EVAL-70)."""
    return [
        {"ten_phuong_an": _ALTERNATIVE_NAMES.get(item.get("code"), ""),
         **({"cach_tra_no": _METHOD_NAMES[item["method"]]} if item.get("method") in _METHOD_NAMES else {}),
         **item}
        for item in alternatives or [] if isinstance(item, dict)
    ]


def _banks_without_prepay(banks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Luồng tư vấn không hỏi trả trước nên phí trả trước luôn là 0; bỏ đi để không bị hiểu là miễn phí."""
    return [{key: value for key, value in bank.items() if key not in PREPAY_FIELDS} for bank in banks]


ADVICE_FIELD_LABELS = {
    "amount": "số tiền dự định vay (VND)",
    "years": "thời hạn vay mong muốn (số năm, từ 1 đến 35)",
    "monthly_income": "thu nhập ròng hằng tháng của bạn/gia đình (VND)",
    "monthly_expenses": "chi tiêu sinh hoạt hằng tháng chưa gồm tiền trả nợ (VND)",
    "dependents": "số người phụ thuộc",
    "property_value": "giá trị căn nhà dự định mua (VND)",
    "own_capital": "số vốn tự có hiện tại (VND)",
    "age": "độ tuổi của người vay chính",
    "income_type": "loại thu nhập (lương ổn định, kinh doanh, hay thu nhập không đều)",
    "promo_rate": "lãi suất ưu đãi (%/năm)",
    "promo_duration_months": "số tháng hưởng lãi ưu đãi",
    "emergency_savings": "số tiền dự phòng còn lại sau khi mua nhà (VND)",
    "existing_debt_months": "khoản nợ đang trả còn bao nhiêu tháng nữa thì trả xong",
}


def render_advice_questions(fields_to_ask: tuple[str, ...], prompts: PromptCatalog) -> str:
    if not fields_to_ask:
        return ""
    labels = ", ".join(ADVICE_FIELD_LABELS[name] for name in fields_to_ask)
    return prompts.get(PromptName.ADVICE_QUESTIONS).format(fields=labels)


def _total_interest_by_method(schedules: Any) -> dict[str, int]:
    """Tổng lãi của từng cách trả ở lãi cơ sở, để mô hình không gắn tổng lãi của cách này cho cách kia."""
    return {
        _METHOD_NAMES[method]: sum(year["total_interest"] for year in years)
        for method, years in (schedules or {}).items() if method in _METHOD_NAMES and years
    }


def serialize_advice_profile(profile: AdviceProfile) -> dict[str, Any]:
    return {
        name: float(v) if isinstance(v, Decimal) else v
        for name, v in profile.assessment_values().items()
        if v is not None
    }


def serialize_ranked_bank(bank: RankedBank) -> dict[str, Any]:
    data = asdict(bank)
    if data["floating_rate"] is not None:
        data["floating_rate"] = float(data["floating_rate"])
    return data


def _what_if_fields(changes: dict | None) -> set[str]:
    """Trường hồ sơ mà một phương án what-if thay đổi (khóa *_delta quy về trường gốc)."""
    return {WHAT_IF_DELTA_FIELDS.get(key, key) for key in changes or {}}


def _follow_up_fields(profile: AdviceProfile) -> tuple[str, ...]:
    promo_missing: list[str] = []
    if profile.promo_rate is not None and not profile.promo_duration_months:
        promo_missing.append("promo_duration_months")
    elif profile.promo_rate is None and profile.promo_duration_months:
        promo_missing.append("promo_rate")
    base = profile.next_questions()
    if not promo_missing:
        return base
    if "monthly_income" in base:
        return ("monthly_income", promo_missing[0])
    return tuple((*promo_missing, *base))[:2]


def pending_advice_question(profile: AdviceProfile, prompts: PromptCatalog) -> str:
    """Câu hỏi tiếp của luồng tư vấn còn dang dở, để nhắc lại sau khi đã trả lời câu xen ngang (#135)."""
    if not profile.active:
        return ""
    return render_advice_questions(_follow_up_fields(profile), prompts)


@dataclass(frozen=True, slots=True)
class AdviceTurn:
    answer: str
    profile: AdviceProfile
    handled: bool = True
    advice: dict[str, Any] | None = None
    facts: dict[str, Any] | None = None
    grounded: GroundedContext = GroundedContext((), "", ())
    follow_up_question: str = ""


class AdviseUseCase:
    """Coordinate profile updates, backend advice/ranking, and grounded retrieval for ADVICE turns."""

    def __init__(
        self,
        extractor: AdviceExtractor,
        advisor: LoanAdvisor,
        ranker: BankRanker,
        retrieval: KnowledgeRetriever | None,
        prompts: PromptCatalog,
    ) -> None:
        self._extractor = extractor
        self._advisor = advisor
        self._ranker = ranker
        self._retrieval = retrieval
        self._prompts = prompts

    async def execute(
        self, text: str, profile: AdviceProfile, *, history: tuple[tuple[str, str], ...] = (),
    ) -> AdviceTurn:
        # Nhập trễ: advice_what_if -> advice_numbers -> advise_loan (ADVICE_FIELD_LABELS) tạo vòng nhập.
        from app.application.use_cases.advice_what_if import apply_what_if
        try:
            async with asyncio.timeout(10):
                extraction = await self._extractor.extract(text, profile, history=history)
        except TimeoutError as exc:
            raise AdviceExtractionError("ADVICE_EXTRACTION_TIMEOUT") from exc
        if extraction.action == "unrelated":
            return AdviceTurn("", profile, handled=False)
        if extraction.action == "cancel":
            return AdviceTurn(self._prompts.get(PromptName.ADVICE_CANCELLED), AdviceProfile())
        if extraction.action == "accept_what_if":
            if profile.pending_what_if is None:
                return AdviceTurn(self._prompts.get(PromptName.ADVICE_WHAT_IF_NONE), profile)
            # Khách chốt phương án: hồ sơ gốc nhận các thay đổi đang chờ, rồi tư vấn lại đầy đủ.
            updated = replace(apply_what_if(profile, profile.pending_what_if), status="collecting")
        elif extraction.action == "what_if":
            if profile.ready and profile.status != "idle":
                return await self._what_if(profile, extraction.updates)
            # Chưa tư vấn lần nào: "nếu vay 25 năm" chỉ là thông tin hồ sơ.
            try:
                updated = replace(apply_what_if(profile, extraction.updates), status="collecting")
            except ValueError:
                updated = replace(profile, status="collecting")
        else:
            updated = profile.updated(_fix_magnitude_slips(extraction.updates, text, history))
        derived_amount = (
            updated.amount is None and updated.property_value is not None and updated.own_capital is not None
            and updated.property_value > updated.own_capital
        )
        if derived_amount:
            # Khách nói "vay phần còn lại": code lấy giá nhà trừ vốn tự có, không để LLM tự trừ.
            updated = replace(updated, amount=updated.property_value - updated.own_capital)
        if not updated.ready:
            questions = render_advice_questions(updated.next_questions(), self._prompts)
            opening = PromptName.ADVICE_APPROVAL_ODDS if _APPROVAL_ODDS.search(text) else PromptName.ADVICE_NOT_READY
            return AdviceTurn(f"{self._prompts.get(opening).strip()}\n\n{questions}", updated)

        advice_result, rank_result = await self._advise_and_rank(updated)
        requested = await self._requested_scenarios(updated, extraction.scenarios)

        bank_codes = tuple(bank.id for bank in rank_result.ranked) if rank_result is not None else ()
        grounded = await self._retrieve(text, advice_result.reasons, bank_codes)
        top_ranked = (
            [serialize_ranked_bank(b) for b in rank_result.ranked[:_TOP_RANKED_BANKS]]
            if rank_result is not None else []
        )
        advice_payload: dict[str, Any] = {
            **advice_result.payload,
            "profile": serialize_advice_profile(updated),
            "ranked_banks": top_ranked,
        }
        facts: dict[str, Any] = dict(advice_payload)
        facts["alternatives"] = _named_alternatives(advice_payload.get("alternatives"))
        interest_by_method = _total_interest_by_method(advice_payload.get("repayment_schedules"))
        if interest_by_method:
            facts["tong_lai_theo_cach_tra"] = interest_by_method
        facts["ranked_banks"] = _banks_without_prepay(top_ranked)
        if rank_result is not None:
            facts["banks_updated_at"] = rank_result.updated_at
            facts["banks_is_sample"] = rank_result.is_sample
        if requested:
            facts["kich_ban_khach_hoi"] = requested
        if derived_amount:
            facts["so_tien_vay_suy_ra"] = "giá nhà trừ vốn tự có (khách chưa nêu số tiền vay)"
        if grounded.prompt_context:
            facts["sources"] = [block for block in grounded.prompt_context.split("\n\n") if block.strip()]

        follow_up_fields = _follow_up_fields(updated)
        follow_up_question = render_advice_questions(follow_up_fields, self._prompts)
        next_profile = updated if follow_up_fields else replace(updated, status="advised")
        return AdviceTurn(
            "", next_profile, advice=advice_payload, facts=facts,
            grounded=grounded, follow_up_question=follow_up_question,
        )

    async def _advise_and_rank(self, profile: AdviceProfile) -> tuple[LoanAdviceResult, BankRankResult | None]:
        advice_input = self._build_advice_input(profile)
        if profile.rate is not None:
            return await asyncio.gather(
                self._call_advise(advice_input),
                self._call_rank(self._build_rank_request(profile, profile.rate)),
            )
        advice_result = await self._call_advise(advice_input)
        echoed_rate = advice_result.payload.get("input", {}).get("rate")
        assumed_rate = None if echoed_rate is None else Decimal(str(echoed_rate))
        return advice_result, await self._call_rank(self._build_rank_request(profile, assumed_rate))

    async def _requested_scenarios(self, profile: AdviceProfile, scenarios: tuple) -> list[dict[str, Any]]:
        """Tính các kịch bản khách nhờ thử trong cùng câu ("lãi 12%", "35 năm", "chỉ vay 1,2 tỷ") bằng /api/advise.

        Kịch bản làm hồ sơ không hợp lệ hoặc backend lỗi thì bỏ qua; LLM chỉ được dùng số trong kết quả này.
        """
        from app.application.use_cases.advice_what_if import apply_what_if

        candidates = []
        for changes in scenarios:
            try:
                candidates.append((changes, apply_what_if(profile, changes)))
            except ValueError:
                logger.info("ADVICE_SCENARIO_INVALID")
        if not candidates:
            return []
        results = await asyncio.gather(
            *(self._call_advise(self._build_advice_input(candidate)) for _, candidate in candidates),
            return_exceptions=True,
        )
        summaries = []
        for (changes, candidate), result in zip(candidates, results):
            if isinstance(result, BaseException):
                logger.warning("ADVICE_SCENARIO_UNAVAILABLE")
                continue
            payload = result.payload
            base = (payload.get("rate_scenarios") or [{}])[0]
            summaries.append({
                "thay_doi": {k: float(v) if isinstance(v, Decimal) else v for k, v in changes.items()},
                "input": {key: payload.get("input", {}).get(key) for key in (
                    "amount", "years", "method", "rate", "promo_rate", "promo_duration_months",
                    "monthly_income", "existing_monthly_debt",
                )},
                "rating": payload.get("rating"),
                "first_payment": base.get("first_payment"),
                "max_payment": base.get("max_payment"),
                "max_payment_month": base.get("max_payment_month"),
                "total_interest": base.get("total_interest"),
                "dti_percent": base.get("dti_percent"),
                "residual_monthly": payload.get("residual_monthly"),
                "ltv_percent": payload.get("ltv_percent"),
                # Phương án thay thế tính ở đúng kịch bản này, ví dụ trả gốc đều ở lãi 12%.
                "phuong_an_thay_the": [
                    alt for alt in _named_alternatives(payload.get("alternatives"))
                    if alt.get("code") in ("tra_goc_deu", "keo_dai_thoi_han")
                ],
            })
        return summaries

    async def _what_if(self, profile: AdviceProfile, changes: dict) -> AdviceTurn:
        """So sánh trước / sau trên bản sao hồ sơ; hồ sơ gốc chỉ ghi nhớ thay đổi đang chờ chốt."""
        from app.application.use_cases.advice_what_if import apply_what_if, render_what_if

        try:
            candidate = apply_what_if(profile, changes)
        except ValueError:
            logger.info("ADVICE_WHAT_IF_INVALID")
            return AdviceTurn(self._prompts.get(PromptName.ADVICE_WHAT_IF_INVALID), profile)
        before, (after, rank_result) = await asyncio.gather(
            self._call_advise(self._build_advice_input(profile)),
            self._advise_and_rank(candidate),
        )
        top_ranked = (
            [serialize_ranked_bank(b) for b in rank_result.ranked[:_TOP_RANKED_BANKS]]
            if rank_result is not None else []
        )
        advice_payload: dict[str, Any] = {
            **after.payload,
            "profile": serialize_advice_profile(candidate),
            "ranked_banks": top_ranked,
            "what_if": {
                "changes": {k: float(v) if isinstance(v, Decimal) else v for k, v in changes.items()},
                "before_profile": serialize_advice_profile(profile),
            },
        }
        # Mọi số trong bảng do code điền từ hai kết quả /api/advise, nên không qua LLM.
        answer = render_what_if(before.payload, after.payload, self._prompts)
        separate = bool(_what_if_fields(profile.pending_what_if) - _what_if_fields(changes))
        if separate:
            # Phương án trước đổi trường khác: nói rõ là tính riêng và cách gộp (#143, HS-06).
            answer = f"{self._prompts.get(PromptName.ADVICE_WHAT_IF_SEPARATE).strip()}\n\n{answer}"
        remembered = replace(
            profile, pending_what_if=dict(changes),
            earlier_what_if=profile.pending_what_if if separate else None,
        )
        return AdviceTurn(answer, remembered, advice=advice_payload)

    @staticmethod
    def _build_advice_input(profile: AdviceProfile) -> LoanAdviceInput:
        values = profile.assessment_values()
        if not (profile.promo_rate is not None and bool(profile.promo_duration_months)):
            values["promo_rate"], values["promo_duration_months"] = None, 0
        return LoanAdviceInput(**values)

    @staticmethod
    def _build_rank_request(profile: AdviceProfile, assumed_rate: Decimal | None) -> BankRankRequest:
        assert profile.amount is not None and profile.years is not None
        return BankRankRequest(
            amount=profile.amount, years=profile.years, method=profile.method or ANNUITY,
            property_value=profile.property_value, assumed_floating_rate=assumed_rate,
        )

    async def _call_advise(self, request: LoanAdviceInput) -> LoanAdviceResult:
        try:
            async with asyncio.timeout(10):
                return await self._advisor.advise(request)
        except TimeoutError as exc:
            raise LoanAdviceError("LOAN_ADVICE_TIMEOUT") from exc

    async def _call_rank(self, request: BankRankRequest) -> BankRankResult | None:
        try:
            async with asyncio.timeout(10):
                return await self._ranker.rank(request)
        except (BankRankError, TimeoutError):
            logger.warning("ADVICE_BANK_RANK_UNAVAILABLE", exc_info=True)
            return None

    async def _retrieve(
        self, text: str, reasons: tuple[str, ...], bank_codes: tuple[str, ...],
    ) -> GroundedContext:
        if self._retrieval is None:
            return GroundedContext((), "", ())
        query = " ".join(p for p in (text.strip(), " ".join(reasons), _ADVICE_RETRIEVAL_TERMS) if p)
        try:
            async with asyncio.timeout(15):
                return await self._retrieval.retrieve(query, bank_codes=bank_codes)
        except (RetrievalError, TimeoutError):
            logger.warning("ADVICE_RETRIEVAL_UNAVAILABLE", exc_info=True)
            return GroundedContext((), "", ())
