"""Chặn số lạ trong câu trả lời tư vấn (issue #113).

`facts` là kết quả `POST /api/advise` (docs/api.md mục 3.6), có thể kèm `profile`, `ranked_banks`
(mục 3.2) và `sources` (danh sách trích đoạn nguồn đã đưa cho LLM). Câu trả lời chỉ được dùng số có
trong `facts` hoặc dạng làm tròn quen dùng của chúng; có số khác thì luồng tư vấn thay bằng
`render_advice_fallback()`, bản ngắn do code điền số.
"""

import re
from collections.abc import Iterator
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from app.application.use_cases.advise_loan import ADVICE_FIELD_LABELS
from app.application.use_cases.bank_compare_numbers import _numbers, unit_numbers
from app.application.use_cases.compare_banks import format_date
from app.application.use_cases.estimate_loan import format_rate, format_vnd
from app.domain.ports.prompt_catalog import PromptCatalog, PromptName

_ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}(?:[T ].*)?")
_MILLION = Decimal(1_000_000)
_BILLION = Decimal(1_000_000_000)

RATING_TEXT = {
    "an_toan": "an toàn",
    "can_can_nhac": "cần cân nhắc",
    "rui_ro_cao": "rủi ro cao",
    "chua_du_thong_tin": "chưa đủ thông tin để đánh giá (cần thu nhập hằng tháng)",
}
SCENARIO_TEXT = {
    "co_so": "Lãi cơ sở",
    "lai_tang_2": "Nếu lãi tăng lên",
    "lai_tang_4": "Nếu lãi tăng lên",
}


def _walk(value) -> Iterator[Decimal]:
    """Mọi số trong facts: số trực tiếp và số nằm trong chuỗi (trừ ngày ISO)."""
    if isinstance(value, bool) or value is None:
        return
    if isinstance(value, (int, float, Decimal)):
        try:
            number = Decimal(str(value))
        except InvalidOperation:
            return
        if number.is_finite():
            yield number
    elif isinstance(value, str):
        # Ngày như "2026-11-26" không được góp 11, 26 vào danh sách số hợp lệ.
        if not _ISO_DATE.fullmatch(value.strip()):
            yield from (number for number in _numbers(value) if number.is_finite())
    elif isinstance(value, dict):
        for item in value.values():
            yield from _walk(item)
    elif isinstance(value, (list, tuple, set, frozenset)):
        for item in value:
            yield from _walk(item)


def _rounded(number: Decimal, unit: Decimal, places: int) -> Decimal:
    return (number / unit).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP) * unit


def allowed_advice_numbers(facts: dict) -> set[Decimal]:
    """Số trong facts kèm các dạng viết tròn: triệu, tỷ (0–2 chữ số thập phân) và phần trăm 1 chữ số.

    Số âm (tiền còn lại thiếu) được thêm cả giá trị tuyệt đối, vì câu văn thường viết "thiếu 950.729 đ".
    """
    allowed: set[Decimal] = set()
    for raw in _walk(facts):
        for number in {raw, abs(raw)}:
            allowed.add(number)
            magnitude = abs(number)
            if magnitude >= _MILLION:
                allowed.update(_rounded(number, _MILLION, places) for places in range(3))
            if magnitude >= _BILLION:
                allowed.update(_rounded(number, _BILLION, places) for places in range(3))
            if magnitude < 1_000 and number != number.to_integral_value():
                allowed.add(_rounded(number, Decimal(1), 1))
            if 1_000 <= magnitude < _MILLION and number == number.to_integral_value():
                # _numbers() đọc "950.729 đ" (một nhóm nghìn) thành 950,729: chấp nhận cả dạng đó.
                allowed.add(number / 1_000)
    return allowed


_RANGE_WITH_TRAILING_UNIT = re.compile(
    r"\btừ\s+(\d+(?:[.,]\d+)?)\s+(?:xuống|lên|đến|tới|sang|thành)(?:\s+(?:còn|mức))?\s+"
    r"\d+(?:[.,]\d+)?\s*(tỷ|tỉ|triệu|nghìn|ngàn|năm|tháng|%)",
    re.IGNORECASE,
)


def user_numbers(user_text: str) -> set[Decimal]:
    """Unit numbers the user stated, plus 'từ 35 xuống 20 triệu' where the unit sits only on the second number."""
    numbers = unit_numbers(user_text)
    for first, unit in _RANGE_WITH_TRAILING_UNIT.findall(user_text):
        numbers |= unit_numbers(f"{first} {unit}")
    return numbers


def advice_numbers_match(answer: str, facts: dict, user_text: str = "") -> bool:
    """Mọi số có đơn vị tiền, %, tháng, năm (hoặc số tiền có dấu phân cách) phải nằm trong facts.

    shortcut: chỉ kiểm tra giá trị số, không kiểm tra số đó gắn đúng trường; số thứ tự như
    "Bước 2" và "năm đầu (12 tháng)" được bỏ qua như retrieval_numbers_match.
    """
    checked = unit_numbers(answer)
    # Số người dùng tự nêu trong câu hỏi (ví dụ kịch bản "35 năm" chưa được tính) không phải số bịa.
    return not checked or checked <= allowed_advice_numbers(facts) | user_numbers(user_text)


def _payment_line(scenario: dict) -> str:
    rate = scenario.get("rate")
    label = SCENARIO_TEXT.get(scenario.get("code"), "Kịch bản")
    line = f"- {label} {format_rate(rate)}%/năm:" if rate is not None else f"- {label}:"
    first, peak = scenario.get("first_payment"), scenario.get("max_payment")
    if first is not None and (peak is None or peak == first):
        line += f" khoảng {format_vnd(first)} đ/tháng"
    elif first is not None:
        line += f" tháng đầu {format_vnd(first)} đ, tháng cao nhất {format_vnd(peak)} đ"
    elif peak is not None:
        line += f" tháng cao nhất {format_vnd(peak)} đ"
    if scenario.get("dti_percent") is not None:
        line += f", chiếm {format_rate(scenario['dti_percent'])}% thu nhập"
    return line


def render_advice_fallback(facts: dict, prompts: PromptCatalog) -> str:
    """Bản tư vấn ngắn, mọi số do code điền từ facts (kết quả /api/advise)."""
    scenarios = [item for item in facts.get("rate_scenarios") or () if isinstance(item, dict)]
    payment_lines = "\n".join(_payment_line(item) for item in scenarios) or "- Chưa có số liệu."

    residual_line = ""
    residual = facts.get("residual_monthly")
    if residual is not None:
        if residual < 0:
            residual_line = (f"Sau khi trả nợ và chi tiêu, mỗi tháng còn thiếu khoảng "
                             f"{format_vnd(abs(residual))} đ.")
        else:
            residual_line = (f"Sau khi trả nợ và chi tiêu, mỗi tháng còn lại khoảng "
                             f"{format_vnd(residual)} đ.")
        if facts.get("min_residual") is not None:
            residual_line += (f" Mức còn lại tối thiểu tham khảo cho hộ của bạn là "
                              f"{format_vnd(facts['min_residual'])} đ.")

    missing = [ADVICE_FIELD_LABELS.get(name, name) for name in facts.get("missing_fields") or ()]
    missing_line = f"Để đánh giá sát hơn, bạn cho mình biết thêm: {', '.join(missing)}." if missing else ""

    assumption_line = ""
    for item in facts.get("assumptions") or ():
        if isinstance(item, dict) and item.get("code") == "lai_gia_dinh" and item.get("value") is not None:
            assumption_line = (f"Bạn chưa nêu lãi sau ưu đãi nên mình dùng lãi giả định "
                               f"{format_rate(item['value'])}%/năm.")
            break

    text = prompts.get(PromptName.ADVICE_FALLBACK).format(
        rating_text=RATING_TEXT.get(facts.get("rating"), "chưa xác định"),
        payment_lines=payment_lines,
        residual_line=residual_line,
        missing_line=missing_line,
        assumption_line=assumption_line,
        updated_at=format_date(facts["updated_at"]) if facts.get("updated_at") else "chưa rõ",
    )
    # Dòng trống do các phần không có dữ liệu.
    return re.sub(r"\n{3,}", "\n\n", re.sub(r"\n(?:[ \t]*\n)+(?=[^\n])", "\n\n", text)).strip()
