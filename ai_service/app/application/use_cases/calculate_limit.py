"""Luồng LIMIT: hạn mức vay theo giới hạn khách tự nêu và tiền lãi một kỳ theo số ngày.

Mô hình chỉ trích dữ kiện. Backend tính, code điền số vào câu trả lời, nên không có số nào do mô hình viết.
"""

import asyncio
import logging
from dataclasses import dataclass
from decimal import Decimal
from typing import Any

from app.application.use_cases.bank_compare_numbers import _numbers
from app.application.use_cases.estimate_loan import METHOD_TEXT, format_rate, format_vnd
from app.domain.ports.limit_calculator import LimitCalculationError, LimitCalculator
from app.domain.ports.limit_extractor import LimitExtractionError, LimitExtractor
from app.domain.ports.prompt_catalog import PromptCatalog, PromptName

logger = logging.getLogger(__name__)

BASIS_TEXT = {"purchase_price": "giá mua", "appraised_value": "giá trị định giá"}
_INCOME_NEEDS = (
    ("monthly_income", "thu nhập hằng tháng sau thuế"),
    ("max_dti_percent", "tỷ lệ thu nhập tối đa bạn muốn (hoặc ngân hàng cho phép) dùng để trả nợ"),
    ("years", "thời hạn vay"),
    ("rates", "lãi suất dự kiến"),
)


@dataclass(frozen=True, slots=True)
class LimitTurn:
    answer: str
    handled: bool = True


class CalculateLimitUseCase:
    def __init__(self, extractor: LimitExtractor, calculator: LimitCalculator, prompts: PromptCatalog) -> None:
        self._extractor = extractor
        self._calculator = calculator
        self._prompts = prompts

    async def execute(self, text: str, *, history: tuple[tuple[str, str], ...] = ()) -> LimitTurn:
        try:
            async with asyncio.timeout(10):
                extraction = await self._extractor.extract(text, history=history)
        except TimeoutError as exc:
            raise LimitExtractionError("LIMIT_EXTRACTION_TIMEOUT") from exc
        if extraction.kind == "unrelated":
            return LimitTurn("", handled=False)
        user_text = "\n".join((*(content for role, content in history if role == "user"), text))
        values = stated_values(extraction.values, user_text)
        if extraction.kind == "interest":
            return LimitTurn(await self._interest(values))
        return LimitTurn(await self._limit(values))

    async def _interest(self, values: dict[str, Any]) -> str:
        if not {"balance", "rate", "days"} <= set(values):
            return self._prompts.get(PromptName.LIMIT_INTEREST_QUESTIONS)
        result = await self._call(self._calculator.interest(values))
        if result is None:
            return self._prompts.get(PromptName.LIMIT_INTEREST_QUESTIONS)
        return self._prompts.get(PromptName.LIMIT_INTEREST_RESULT).format(
            balance=format_vnd(result["balance"]), rate=format_rate(result["rate"]),
            days=result["days"], day_basis=result["day_basis"], interest=format_vnd(result["interest"]),
        )

    async def _limit(self, values: dict[str, Any]) -> str:
        result = None
        has_income_part = all(values.get(name) for name, _ in _INCOME_NEEDS)
        if values.get("offers") or has_income_part:
            result = await self._call(self._calculator.limit(values))
        if result is None or not result["offers"]:
            return self._missing(values)
        lines = [line for offer in result["offers"] for line in offer_lines(offer, values, result)]
        if result.get("best"):
            best = result["best"]
            lines.append(f"- **{offer_name(best['name'])} cho hạn mức cao hơn**, "
                         f"hơn {format_vnd(best['difference'])} đồng.")
        return self._prompts.get(PromptName.LIMIT_RESULT).format(
            lines="\n".join(lines), advice=limit_advice(values, result, has_income_part),
        )

    def _missing(self, values: dict[str, Any]) -> str:
        known = []
        if values.get("monthly_income"):
            known.append(f"thu nhập {format_vnd(values['monthly_income'])} đồng/tháng")
        if values.get("desired_amount"):
            known.append(f"số tiền muốn vay {format_vnd(values['desired_amount'])} đồng")
        if values.get("purchase_price"):
            known.append(f"giá mua {format_vnd(values['purchase_price'])} đồng")
        needs = [label for name, label in _INCOME_NEEDS if not values.get(name)]
        return self._prompts.get(PromptName.LIMIT_MISSING).format(
            known=f"Mình mới biết {', '.join(known)}. " if known else "",
            needs="\n".join(f"- {need[0].upper()}{need[1:]}" for need in needs),
        )

    @staticmethod
    async def _call(request) -> dict[str, Any] | None:
        """Backend từ chối dữ kiện (422) thì hỏi lại khách, lỗi khác thì báo lên như các luồng khác."""
        try:
            async with asyncio.timeout(10):
                return await request
        except TimeoutError as exc:
            raise LimitCalculationError("LIMIT_TIMEOUT") from exc
        except LimitCalculationError as exc:
            if exc.invalid_input:
                logger.info("LIMIT_INPUT_REJECTED")
                return None
            raise


def stated_values(values: dict[str, Any], user_text: str) -> dict[str, Any]:
    """Bỏ mọi số mô hình trích ra mà khách không hề nêu, để không tính trên dữ kiện bịa."""
    stated = _numbers(user_text)

    def said(value: Any) -> bool:
        return Decimal(str(value)) in stated

    kept: dict[str, Any] = {}
    for name, value in values.items():
        if name == "offers":
            offers = [{**offer, "caps": [cap for cap in offer["caps"]
                                         if said(cap["value"]) and said(cap["percent"])]} for offer in value]
            # Thiếu một giới hạn của một bên thì kết quả so sánh sai, nên chỉ giữ khi còn đủ giới hạn.
            if offers and all(len(new["caps"]) == len(old["caps"]) for new, old in zip(offers, value)):
                kept[name] = offers
        elif name == "rates":
            if rates := [rate for rate in value if said(rate)]:
                kept[name] = rates
        elif name in ("method", "day_basis"):
            kept[name] = value
        elif value == 0 and name in ("own_capital", "existing_monthly_debt"):
            kept[name] = value
        elif name == "years" and (said(value) or said(value * 12)):
            kept[name] = value
        elif said(value):
            kept[name] = value
    if dropped := sorted(set(values) - set(kept)):
        logger.warning("LIMIT_VALUE_NOT_STATED fields=%s", dropped)
    return kept


def offer_name(name: str | None) -> str:
    if not name:
        return "Phương án này"
    return name if name.lower().startswith("ngân hàng") or len(name) > 3 else f"Ngân hàng {name}"


def offer_lines(offer: dict[str, Any], values: dict[str, Any], result: dict[str, Any]) -> list[str]:
    prefix = f"{offer_name(offer['name'])}: " if offer["name"] else ""
    caps = [f"{BASIS_TEXT[cap['basis']]} {format_vnd(cap['value'])} đồng × {format_rate(cap['percent'])}% = "
            f"{format_vnd(cap['amount'])} đồng" for cap in offer["caps"]]
    lines = []
    if caps:
        smallest = "; lấy mức nhỏ nhất" if len(caps) > 1 else ""
        lines.append(f"- {prefix}Hạn mức theo tài sản: {'; '.join(caps)}{smallest}"
                     f"{f' là **{format_vnd(offer["by_asset"])} đồng**' if smallest else ''}.")
    if offer["by_rate"]:
        debt = values.get("existing_monthly_debt") or 0
        debt_text = f", trừ {format_vnd(debt)} đồng nợ đang trả" if debt else ""
        lines.append(
            f"- {prefix}Ngân sách trả nợ: {format_rate(values['max_dti_percent'])}% của "
            f"{format_vnd(values['monthly_income'])} đồng thu nhập{debt_text}, còn "
            f"{format_vnd(result['payment_capacity'])} đồng/tháng cho khoản vay mới "
            f"({values['years']} năm, {METHOD_TEXT[values.get('method', 'annuity')]}).")
        for row in offer["by_rate"]:
            reason = ("bị giới hạn bởi thu nhập" if row["limited_by"] == "income"
                      else "bị giới hạn bởi giá trị tài sản")
            compare = reason if offer["by_asset"] is not None else "tính theo thu nhập"
            lines.append(f"- {prefix}Ở lãi {format_rate(row['rate'])}%/năm: vay tối đa khoảng "
                         f"**{format_vnd(row['max_loan'])} đồng** ({compare}).")
    if offer["over_desired"]:
        lines.append(f"- {prefix}Bạn muốn vay {format_vnd(values['desired_amount'])} đồng, "
                     f"**vượt hạn mức {format_vnd(offer['over_desired'])} đồng**.")
    elif offer["over_desired"] == 0:
        lines.append(f"- {prefix}Số tiền muốn vay {format_vnd(values['desired_amount'])} đồng nằm trong hạn mức này.")
    if offer["cash_needed"] is not None:
        lines.append(f"- {prefix}Giá mua {format_vnd(values['purchase_price'])} đồng, nên phần tự trả "
                     f"ngoài khoản vay là {format_vnd(offer['cash_needed'])} đồng.")
    if offer["cash_shortfall"]:
        lines.append(f"- {prefix}Bạn có {format_vnd(values['own_capital'])} đồng, "
                     f"**còn thiếu {format_vnd(offer['cash_shortfall'])} đồng** để đủ giá mua.")
    elif offer["cash_shortfall"] == 0:
        lines.append(f"- {prefix}Vốn {format_vnd(values['own_capital'])} đồng của bạn đủ phần tự trả theo giá mua.")
    return lines


def limit_advice(values: dict[str, Any], result: dict[str, Any], has_income_part: bool) -> str:
    """Gợi ý đi kèm, không chứa số mới."""
    notes = []
    if any(offer["over_desired"] or offer["cash_shortfall"] for offer in result["offers"]):
        notes.append("- Bạn có thể bổ sung vốn, chọn nhà giá thấp hơn, hoặc hỏi ngân hàng về tài sản bảo đảm bổ sung.")
    if any(offer["cash_needed"] is not None for offer in result["offers"]):
        notes.append("- Nhớ để riêng tiền cho lệ phí, công chứng, thẩm định và quỹ dự phòng: "
                     "các khoản này chưa nằm trong phép tính trên.")
    if has_income_part:
        notes.append("- Lãi tăng hoặc thu nhập giảm thì mức vay vừa sức cũng giảm. Nên vay thấp hơn mức tối đa "
                     "và xét thêm chi tiêu, số người phụ thuộc, quỹ dự phòng.")
    else:
        needs = ", ".join(label for name, label in _INCOME_NEEDS if not values.get(name))
        notes.append("- Đây mới là giới hạn theo tài sản. Ngân hàng còn xét khả năng trả nợ; muốn ước tính phần này, "
                     f"bạn cho mình biết thêm {needs} và nợ đang trả hằng tháng.")
    return "\n".join(notes)
