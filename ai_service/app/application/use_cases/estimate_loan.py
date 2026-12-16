import asyncio
import logging
from dataclasses import dataclass, replace
from decimal import Decimal

from app.domain.entities.estimate_session import EstimateSession
from app.domain.entities.loan_estimate import ANNUITY, LoanEstimateInput, LoanEstimateResult
from app.domain.ports.estimate_extractor import EstimateExtractionError, EstimateExtractor
from app.domain.ports.limit_calculator import LimitCalculationError, LimitCalculator
from app.domain.ports.loan_calculator import LoanCalculationError, LoanCalculator
from app.domain.ports.prompt_catalog import PromptCatalog, PromptName

logger = logging.getLogger(__name__)

METHOD_TEXT = {
    "annuity": "trả đều gốc + lãi hằng tháng (niên kim)",
    "reducing_balance": "gốc trả đều, lãi tính trên dư nợ giảm dần",
}


def format_vnd(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def format_rate(value: Decimal | int | float) -> str:
    return format(Decimal(str(value)).normalize(), "f").replace(".", ",")


def describe_rate(request: LoanEstimateInput | EstimateSession) -> str:
    if request.promo_duration_months:
        return (f"ưu đãi {format_rate(request.promo_rate)}%/năm "
                f"trong {request.promo_duration_months} tháng đầu, "
                f"sau đó {format_rate(request.rate)}%/năm (giả định giữ nguyên đến hết kỳ)")
    return f"{format_rate(request.rate)}%/năm cố định toàn kỳ"


@dataclass(frozen=True, slots=True)
class EstimateTurn:
    answer: str
    session: EstimateSession
    handled: bool = True
    result: LoanEstimateResult | None = None


class EstimateLoanUseCase:
    """Collect and confirm a loan scenario (method, optional promo) before invoking backend."""

    def __init__(
        self, extractor: EstimateExtractor, calculator: LoanCalculator, prompts: PromptCatalog,
        limits: LimitCalculator | None = None,
    ) -> None:
        self._limits = limits
        self._extractor = extractor
        self._calculator = calculator
        self._prompts = prompts

    async def execute(
        self,
        text: str,
        session: EstimateSession,
        *,
        history: tuple[tuple[str, str], ...] = (),
    ) -> EstimateTurn:
        try:
            async with asyncio.timeout(10):
                extraction = await self._extractor.extract(text, session, history=history)
        except TimeoutError as exc:
            raise EstimateExtractionError("ESTIMATE_EXTRACTION_TIMEOUT") from exc
        if extraction.action == "unrelated":
            return EstimateTurn("", session, handled=False)
        if extraction.action == "cancel":
            return EstimateTurn(self._prompts.get(PromptName.ESTIMATE_CANCELLED), EstimateSession())
        if extraction.action == "unsupported":
            if not session.active:
                # Chưa có thông tin khoản vay nào: coi là câu hỏi kiến thức, chuyển sang tra cứu tài liệu
                # thay vì trả câu mẫu của luồng tính khoản vay (issue #29).
                return EstimateTurn("", session, handled=False)
            return EstimateTurn(self._prompts.get(PromptName.ESTIMATE_UNSUPPORTED), EstimateSession())
        if extraction.action == "confirm" and session.status == "awaiting_confirmation":
            try:
                async with asyncio.timeout(10):
                    result = await self._calculator.estimate(session.to_input())
            except TimeoutError as exc:
                raise LoanCalculationError("LOAN_CALCULATION_TIMEOUT") from exc
            return EstimateTurn(self._render_result(result), replace(session, status="completed"), result=result)
        updated = session.updated(extraction.updates)
        if updated.promo_exceeds_term:
            answer = self._prompts.get(PromptName.ESTIMATE_PROMO_TOO_LONG).format(
                promo_duration_months=updated.promo_duration_months, years=updated.years,
            )
            return EstimateTurn(answer, replace(updated, promo_duration_months=None))
        if updated.grace_exceeds_term:
            answer = (
                f"Thời gian ân hạn nợ gốc {updated.grace_period_months} tháng phải nhỏ hơn "
                f"thời hạn vay {updated.years} năm ({updated.years * 12} tháng). "
                "Bạn cho mình biết lại số tháng ân hạn nhé."
            )
            return EstimateTurn(answer, replace(updated, grace_period_months=0))
        if updated.missing_fields:
            return EstimateTurn(self._prompts.get(PromptName.ESTIMATE_QUESTIONS).format(
                ltv_line=await self._early_ltv_line(updated),
                fields=", ".join(self._field_label(name, updated) for name in updated.missing_fields),
            ), updated)
        updated = replace(updated, status="awaiting_confirmation")
        property_line = (
            f"- Giá trị nhà: {format_vnd(updated.property_value)} VND.\n" if updated.property_value else ""
        )
        grace_text = (
            f", ân hạn nợ gốc {updated.grace_period_months} tháng đầu (chỉ trả lãi)"
            if updated.grace_period_months else ""
        )
        return EstimateTurn(self._prompts.get(PromptName.ESTIMATE_CONFIRMATION).format(
            property_line=property_line, amount=format_vnd(updated.amount), years=updated.years,
            rate_text=describe_rate(updated), method_text=METHOD_TEXT[updated.method],
            grace_text=grace_text,
        ), updated)

    async def _early_ltv_line(self, session: EstimateSession) -> str:
        """LTV chỉ cần giá nhà và số tiền vay, nên trả ngay trong lúc còn hỏi lãi suất (EVAL-50)."""
        if self._limits is None or session.amount is None or session.property_value is None:
            return ""
        try:
            async with asyncio.timeout(5):
                result = await self._limits.limit(
                    {"desired_amount": session.amount, "purchase_price": session.property_value})
        except (LimitCalculationError, TimeoutError):
            logger.warning("ESTIMATE_LTV_UNAVAILABLE")
            return ""
        return (f"Tỷ lệ vay/giá nhà (LTV) sơ bộ: {format_rate(result['desired_ltv_percent'])}% "
                f"({format_vnd(session.amount)} / {format_vnd(session.property_value)} VND, theo giá nhà bạn cung cấp, "
                "không phải giá trị thẩm định).\n\n")

    @staticmethod
    def _field_label(name: str, session: EstimateSession) -> str:
        if name == "rate":
            return ("lãi suất sau ưu đãi (%/năm, giả định giữ nguyên đến hết kỳ)" if session.has_promo
                    else "lãi suất (%/năm)")
        return {
            "amount": "số tiền muốn vay (VND)",
            "years": "thời hạn vay (nguyên năm, 1–35)",
            "method": "phương thức trả nợ (trả đều gốc + lãi hằng tháng, hay gốc trả đều và lãi giảm dần)",
            "promo": ("khoản vay có lãi suất ưu đãi giai đoạn đầu không "
                      "(nếu có: mức %/năm và số tháng ưu đãi)"),
            "promo_rate": "lãi suất ưu đãi (%/năm)",
            "promo_duration_months": "số tháng hưởng lãi ưu đãi",
        }[name]

    def _render_result(self, result: LoanEstimateResult) -> str:
        request = result.request
        if request.method != ANNUITY:
            payment_label = "Khoản trả tháng đầu (cao nhất, sau đó giảm dần)"
        elif request.promo_duration_months:
            payment_label = "Khoản trả hàng tháng trong thời gian ưu đãi"
        else:
            payment_label = "Khoản trả hàng tháng"
        payment_note = (" Hết thời gian ưu đãi, khoản trả hàng tháng sẽ thay đổi theo lãi sau ưu đãi."
                        if request.promo_duration_months else "")
        property_line = (
            f"- Giá trị nhà: {format_vnd(request.property_value)} VND.\n" if request.property_value else ""
        )
        grace_text = (
            f", ân hạn nợ gốc {request.grace_period_months} tháng đầu (chỉ trả lãi)"
            if request.grace_period_months else ""
        )
        ltv_line = (
            f"- Tỷ lệ vay/giá trị nhà (LTV) sơ bộ: {format_rate(result.ltv_percent)}% "
            "(theo giá nhà bạn cung cấp, không phải giá trị thẩm định).\n"
            if result.ltv_percent is not None else ""
        )
        if request.grace_period_months and result.grace_monthly_payment is not None \
                and result.after_grace_monthly_payment is not None:
            payment_lines = (
                f"- Khoản trả hằng tháng trong {request.grace_period_months} tháng ân hạn (chỉ trả lãi): "
                f"khoảng {format_vnd(result.grace_monthly_payment)} VND.\n"
                f"- Khoản trả tháng đầu sau ân hạn (tháng thứ {request.grace_period_months + 1}): "
                f"khoảng {format_vnd(result.after_grace_monthly_payment)} VND."
            )
        else:
            payment_lines = f"- {payment_label}: khoảng {format_vnd(result.monthly_payment)} VND."
        return self._prompts.get(PromptName.ESTIMATE_RESULT).format(
            property_line=property_line, amount=format_vnd(request.amount), years=request.years,
            rate_text=describe_rate(request), method_text=METHOD_TEXT[request.method],
            grace_text=grace_text, ltv_line=ltv_line, payment_lines=payment_lines,
            total_interest=format_vnd(result.total_interest), payment_note=payment_note,
        )
