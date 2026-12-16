import asyncio
from dataclasses import asdict, dataclass, replace
from datetime import date
from decimal import Decimal
from typing import Any

from app.domain.entities.bank_compare_session import BankCompareSession
from app.domain.entities.bank_rank import BankRankRequest, BankRankResult, RankedBank
from app.domain.ports.bank_compare_extractor import BankCompareExtractor
from app.domain.ports.bank_ranker import BankRankError, BankRanker
from app.domain.ports.prompt_catalog import PromptCatalog, PromptName

METHOD_TEXT = {
    "annuity": "trả đều gốc + lãi hằng tháng (niên kim)",
    "reducing_balance": "gốc trả đều, lãi tính trên dư nợ giảm dần",
}
ASSUMPTION_LABELS = {
    "floating_rate": "lãi sau ưu đãi giả định",
}


PREPAY_FIELDS = ("prepay_fee", "prepay_fee_known", "prepay_fee_is_upper_bound")


def comparison_facts(session: BankCompareSession, result: BankRankResult) -> dict[str, Any]:
    """Dữ liệu đưa cho mô hình diễn giải.

    Khách chưa nói sẽ trả trước thì backend trả phí 0; bỏ các trường này để mô hình không viết
    "phí trả trước 0 đồng", câu dễ bị hiểu là ngân hàng miễn phí trả trước.
    """
    facts = {"scenario": asdict(session), "result": asdict(result)}
    if session.prepay_month is None:
        del facts["scenario"]["prepay_month"]
        for bank in facts["result"]["ranked"]:
            for name in PREPAY_FIELDS:
                del bank[name]
    return facts


@dataclass(frozen=True, slots=True)
class BankCompareTurn:
    answer: str
    session: BankCompareSession
    handled: bool = True
    result: BankRankResult | None = None


class CompareBanksUseCase:
    """Collect a bank comparison scenario and render only backend ranking values."""

    def __init__(self, extractor: BankCompareExtractor, ranker: BankRanker, prompts: PromptCatalog) -> None:
        self._extractor = extractor
        self._ranker = ranker
        self._prompts = prompts

    async def execute(
        self,
        text: str,
        session: BankCompareSession,
        *,
        last_assistant_message: str | None = None,
    ) -> BankCompareTurn:
        extraction = await self._extractor.extract(
            text, session, last_assistant_message=last_assistant_message,
        )
        if extraction.action == "unrelated":
            return BankCompareTurn("", session, handled=False)
        if extraction.action == "cancel":
            return BankCompareTurn(self._prompts.get(PromptName.BANK_COMPARE_CANCELLED), BankCompareSession())

        updated = session.updated(extraction.updates)
        if updated.missing_fields:
            assumed_rate_missing = "assumed_floating_rate" in updated.missing_fields
            fields = ", ".join(
                self._field_label(name)
                for name in updated.missing_fields
                if name != "assumed_floating_rate"
            )
            return BankCompareTurn(self._prompts.get(PromptName.BANK_COMPARE_QUESTIONS).format(
                fields_question=(
                    f"Để có thể so sánh và xếp hạng các gói vay phù hợp với kịch bản của bạn, "
                    f"mình cần bổ sung một số thông tin sau: **{fields}**."
                    if fields else ""
                ),
                assumed_rate_question=(
                    "Các ngân hàng chưa công bố lãi sau ưu đãi. Bạn muốn giả định lãi sau ưu đãi "
                    "bao nhiêu %/năm để so sánh (ví dụ 10)?"
                    if assumed_rate_missing else ""
                ),
            ).strip(), updated)
        assert updated.amount is not None and updated.years is not None
        request = BankRankRequest(
            amount=updated.amount,
            years=updated.years,
            method=updated.method or "annuity",
            grace_period_months=updated.grace_period_months,
            prepay_month=updated.prepay_month,
            property_value=updated.property_value,
            base_rate=updated.base_rate,
            assumed_floating_rate=updated.assumed_floating_rate,
        )
        try:
            async with asyncio.timeout(10):
                result = await self._ranker.rank(request)
        except TimeoutError as exc:
            raise BankRankError("BANK_RANK_TIMEOUT") from exc
        completed = replace(updated, status="completed")
        return BankCompareTurn(self._render_result(updated, result), completed, result=result)

    @staticmethod
    def _field_label(name: str) -> str:
        return {
            "amount": "số tiền muốn vay (VND)",
            "years": "thời hạn vay (nguyên năm, 1–35)",
            "assumed_floating_rate": "lãi sau ưu đãi giả định (%/năm)",
        }[name]

    def _render_result(self, session: BankCompareSession, result: BankRankResult) -> str:
        assert session.amount is not None
        ranked_text = "\n".join(
            self._ranked_line(index, bank, with_fee=session.prepay_month is not None)
            for index, bank in enumerate(result.ranked, start=1)
        ) or "Không có gói vay nào phù hợp với các điều kiện đầu vào."
        excluded_text = "\n".join(
            f"Không xếp hạng {bank.short_name}: {bank.reason}"
            for bank in result.excluded
        )
        return self._prompts.get(PromptName.BANK_COMPARE_RESULT).format(
            amount=format_vnd(session.amount),
            years=session.years,
            method_text=METHOD_TEXT[session.method],
            prepay_text=(f", trả trước hạn sau {session.prepay_month} tháng" if session.prepay_month else ""),
            grace_text=(f", ân hạn gốc {session.grace_period_months} tháng" if session.grace_period_months else ""),
            property_text=(f", giá trị nhà {format_vnd(session.property_value)} VND"
                           if session.property_value else ""),
            ranked_text=ranked_text,
            excluded_text=excluded_text,
            assumptions_text=self._assumptions_text(result),
            updated_at=format_date(result.updated_at),
            sample_note=(" Dữ liệu hiện là dữ liệu mẫu." if result.is_sample else ""),
            cost_note=(
                "Tổng chi phí = tiền lãi + phí trả trước. Nếu phí trả trước chưa rõ, tổng chi phí cũng chưa "
                "xác định; mức phí trần được ghi rõ là mức tối đa."
                if session.prepay_month is not None else
                "Tổng chi phí ở đây là tiền lãi nếu bạn trả đúng lịch đến hết kỳ hạn. Nếu định trả trước, bạn cho "
                "mình biết trả sau bao nhiêu tháng để tính thêm phí trả trước của từng ngân hàng."
            ),
        )

    @staticmethod
    def _assumptions_text(result: BankRankResult) -> str:
        if not result.assumptions:
            return "Các gói được xếp hạng không cần dùng lãi thả nổi giả định. "
        return "Giả định dùng trong kết quả: " + ", ".join(
            f"{ASSUMPTION_LABELS.get(name, name)} {format_rate(value)}%/năm"
            for name, value in result.assumptions.items()
        ) + ". "

    @staticmethod
    def _ranked_line(index: int, bank: RankedBank, *, with_fee: bool = True) -> str:
        total_cost = "chưa xác định do chưa rõ phí trả trước" if bank.total_cost is None \
            else f"{format_vnd(bank.total_cost)} VND"
        if not with_fee:
            fee = ""
        elif bank.prepay_fee is None:
            fee = "phí trả trước chưa rõ; "
        elif bank.prepay_fee_is_upper_bound:
            fee = f"phí trả trước tối đa {format_vnd(bank.prepay_fee)} VND; "
        else:
            fee = f"phí trả trước {format_vnd(bank.prepay_fee)} VND; "
        assumed = f"; ngân hàng này giả định sử dụng lãi thả nổi {format_rate(bank.floating_rate)}%/năm" \
            if bank.floating_rate_assumed and bank.floating_rate is not None else ""
        return (
            f"{index}. {bank.short_name} — {bank.package_name}: tổng chi phí {total_cost}; "
            f"tiền lãi {format_vnd(bank.total_interest)} VND; {fee}"
            f"khoản trả tháng đầu {format_vnd(bank.first_payment)} VND{assumed}"
        )


def format_vnd(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def format_rate(value: Decimal | int | float | None) -> str:
    if value is None:
        return "chưa rõ"
    return format(Decimal(str(value)).normalize(), "f").replace(".", ",")


def format_date(value: str) -> str:
    try:
        return date.fromisoformat(value).strftime("%d/%m/%Y")
    except ValueError:
        return value
