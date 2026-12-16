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


# Cùng mốc với prompt advice.md (mục "Tuổi và nghỉ hưu").
_RETIREMENT_REMINDER_AGE = 50
_METHOD_TEXT = {"annuity": "trả đều gốc và lãi", "reducing_balance": "gốc trả đều, lãi giảm dần"}

_CHANGE_TEXT = (
    ("monthly_income", "thu nhập", "/tháng"),
    ("monthly_expenses", "chi tiêu", "/tháng"),
    ("existing_monthly_debt", "trả nợ khác", "/tháng"),
    ("property_value", "giá nhà", ""),
    ("own_capital", "vốn tự có", ""),
)


def _option_line(label: str, first, peak, dti, interest) -> str:
    """Một dòng phương án: tiền trả, DTI, tổng lãi; phần nào backend không trả thì bỏ qua."""
    parts = []
    if first is not None and peak is not None and peak > first:
        parts.append(f"tháng đầu {format_vnd(first)} đ, tháng cao nhất {format_vnd(peak)} đ")
    elif first is not None:
        parts.append(f"trả {format_vnd(first)} đ/tháng")
    elif peak is not None:
        parts.append(f"trả cao nhất {format_vnd(peak)} đ/tháng")
    if dti is not None:
        parts.append(f"chiếm {format_rate(dti)}% thu nhập")
    if interest is not None:
        parts.append(f"tổng lãi {format_vnd(interest)} đ")
    return f"- {label}: {', '.join(parts)}" if parts else ""


def _change_label(changes: dict) -> str:
    """Phần khách đổi ngoài khoản vay (thu nhập, chi tiêu…), để dòng kịch bản nói rõ đang tính theo gì."""
    parts = [f"{text} {format_vnd(changes[name])} đ{unit}" for name, text, unit in _CHANGE_TEXT
             if changes.get(name) is not None]
    return f" (khi {', '.join(parts)})" if parts else ""


def _loan_label(loan: dict) -> str:
    parts = [f"Vay {format_vnd(loan['amount'])} đ"] if loan.get("amount") is not None else []
    if loan.get("years") is not None:
        parts.append(f"{loan['years']} năm")
    if loan.get("rate") is not None:
        parts.append(f"lãi {format_rate(loan['rate'])}%/năm")
    if loan.get("method") in _METHOD_TEXT:
        parts.append(_METHOD_TEXT[loan["method"]])
    return ", ".join(parts)


def _requested_lines(facts: dict) -> str:
    """Các kịch bản khách nhờ thử trong câu hỏi, kèm cách trả gốc đều ở đúng kịch bản đó."""
    lines = []
    for item in facts.get("kich_ban_khach_hoi") or ():
        loan = item.get("input") or {}
        change = _change_label(item.get("thay_doi") or {})
        line = _option_line(_loan_label(loan) + change, item.get("first_payment"), item.get("max_payment"),
                            item.get("dti_percent"), item.get("total_interest"))
        if not line:
            continue
        residual = item.get("residual_monthly")
        if residual is not None:
            line += f", mỗi tháng {'còn thiếu' if residual < 0 else 'còn lại'} {format_vnd(abs(residual))} đ"
        lines.append(line)
        for option in item.get("phuong_an_thay_the") or ():
            if option.get("code") == "tra_goc_deu":
                lines.append(_option_line(_loan_label({**option, "rate": loan.get("rate")}) + change,
                                          None, option.get("monthly_payment"), option.get("dti_percent"),
                                          option.get("total_interest")))
    return "\n".join(["Các trường hợp bạn nhờ tính thêm:", *lines]) if lines else ""


def _alternative_lines(facts: dict) -> str:
    lines = []
    for item in facts.get("alternatives") or ():
        if not isinstance(item, dict):
            continue
        if item.get("code") == "them_nguoi_cung_tra":
            if item.get("extra_monthly_income") is not None:
                lines.append("- Thêm người cùng trả nợ: cần thêm khoảng "
                             f"{format_vnd(item['extra_monthly_income'])} đ thu nhập mỗi tháng")
            continue
        line = _option_line(_loan_label(item), None, item.get("monthly_payment"),
                            item.get("dti_percent"), item.get("total_interest"))
        if line and item.get("code") == "tra_goc_deu":
            line += " (giảm tổng lãi nhưng tháng đầu nặng hơn, sau đó giảm dần)"
        if line:
            lines.append(line)
    if not lines:
        return ""
    base = (facts.get("rate_scenarios") or [{}])[0]
    heading = "Phương án để so sánh"
    if base.get("total_interest") is not None:
        heading += f" (khoản vay hiện tại có tổng lãi {format_vnd(base['total_interest'])} đ)"
    return "\n".join([f"{heading}:", *lines])


def _risk_line(facts: dict) -> str:
    text = "Hai rủi ro cần tính trước là lãi tăng và thu nhập giảm."
    for item in facts.get("income_scenarios") or ():
        income, residual = item.get("monthly_income"), item.get("residual")
        if income is not None and residual is not None:
            state = "còn thiếu" if residual < 0 else "còn lại"
            text += (f" Nếu thu nhập chỉ còn {format_vnd(income)} đ/tháng, sau trả nợ và chi tiêu bạn "
                     f"{state} {format_vnd(abs(residual))} đ.")
            break
    fund = facts.get("emergency_fund") or {}
    if fund.get("amount") is not None:
        text += f" Quỹ dự phòng tham khảo khoảng {format_vnd(fund['amount'])} đ ({fund['months']} tháng)."
    return text


def _guidance_lines(facts: dict) -> str:
    """Lời khuyên theo góp ý chuyên môn (#143): HS-02, HS-09, HS-05, HS-07."""
    profile = facts.get("input") or {}
    reduced = next((item.get("amount") for item in facts.get("alternatives") or ()
                    if isinstance(item, dict) and item.get("code") == "giam_khoan_vay"), None)
    lines = []
    if facts.get("rating") == "rui_ro_cao" or reduced is not None:
        prefix = "Bạn chưa nên chốt mua ở phương án hiện tại. " if facts.get("rating") == "rui_ro_cao" else ""
        target = f" để khoản vay về gần {format_vnd(reduced)} đ" if reduced is not None else ""
        lines.append(f"- {prefix}Hai hướng thực tế là chọn căn nhà giá thấp hơn{target}, hoặc hoãn mua để "
                     "tích lũy thêm vốn tự có và quỹ dự phòng.")
    if (profile.get("age") or 0) >= _RETIREMENT_REMINDER_AGE and facts.get("age_at_maturity") is not None:
        lines.append(f"- Khi trả xong khoản vay bạn {facts['age_at_maturity']} tuổi, nên cần tính trước nguồn trả nợ "
                     "sau khi nghỉ hưu.")
    if profile.get("promo_duration_months"):
        lines.append("- Trong thời gian ưu đãi, mỗi tháng nên để riêng phần chênh lệch giữa khoản trả sau ưu đãi và "
                     "khoản trả trong ưu đãi làm dự phòng.")
    return "\n".join(["Gợi ý cho bạn:", *lines]) if lines else ""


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

    missing_fields = list(facts.get("missing_fields") or ())
    profile = facts.get("input") or {}
    if missing_fields and profile.get("existing_monthly_debt") and profile.get("existing_debt_months") is None:
        # Góp ý HS-08 (#143). Không còn trường thiếu thì luồng chat đã tự nối câu hỏi này.
        missing_fields.insert(0, "existing_debt_months")
    missing = [ADVICE_FIELD_LABELS.get(name, name) for name in missing_fields]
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
        requested_lines=_requested_lines(facts),
        risk_line=_risk_line(facts),
        alternative_lines=_alternative_lines(facts),
        guidance_lines=_guidance_lines(facts),
        missing_line=missing_line,
        assumption_line=assumption_line,
        updated_at=format_date(facts["updated_at"]) if facts.get("updated_at") else "chưa rõ",
    )
    # Dòng trống do các phần không có dữ liệu.
    return re.sub(r"\n{3,}", "\n\n", re.sub(r"\n(?:[ \t]*\n)+(?=[^\n])", "\n\n", text)).strip()
