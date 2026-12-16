"""Phương án "nếu… thì sao" cho luồng tư vấn (issue #114).

Khách hỏi "nếu vay 25 năm", "nếu vợ tôi cùng trả thêm 20 triệu", "nếu có thêm 500 triệu vốn": code áp
thay đổi lên **bản sao** `AdviceProfile`, luồng tư vấn gọi lại `/api/advise` cho bản sao, rồi trả bảng
trước / sau. Hồ sơ gốc chỉ đổi khi khách chốt phương án (`accept_what_if`, nối trong `AdviseUseCase`).

Số tương đối ("thêm 20 triệu") do code cộng, LLM chỉ trích `{"monthly_income_delta": 20000000}`.
"""

import re
from dataclasses import replace

from app.application.use_cases.advice_numbers import RATING_TEXT, advice_numbers_match
from app.application.use_cases.compare_banks import format_date
from app.application.use_cases.estimate_loan import format_rate, format_vnd
from app.domain.entities.advice_profile import (
    ADVICE_FIELDS,
    WHAT_IF_DELTA_FIELDS as DELTA_FIELDS,
    WHAT_IF_KEYS,
    AdviceProfile,
)
from app.domain.ports.prompt_catalog import PromptCatalog, PromptName

_ZERO_DEFAULT_FIELDS = frozenset({"existing_monthly_debt"})


def apply_what_if(profile: AdviceProfile, changes: dict) -> AdviceProfile:
    """Trả bản sao hồ sơ đã áp thay đổi; `profile` không đổi.

    - Khóa trùng tên trường hồ sơ (`years`, `monthly_income`...) là giá trị mới.
    - Khóa `*_delta` cộng vào giá trị hiện có. Hồ sơ chưa có giá trị gốc thì báo lỗi, vì "thêm 20 triệu"
      không có nghĩa khi chưa biết thu nhập; riêng nợ khác coi như 0.
    - `own_capital_delta` (thêm vốn tự có) giảm số tiền vay đúng bằng phần vốn thêm, trừ khi khách nêu luôn
      số tiền vay mới: thêm vốn mà vẫn vay như cũ thì tiền trả mỗi tháng không đổi. Hồ sơ chưa có vốn tự có
      thì chỉ giảm số tiền vay, vốn tự có vẫn để trống.
    """
    if not changes:
        raise ValueError("Phương án cần ít nhất một thay đổi")
    unknown = set(changes) - WHAT_IF_KEYS
    if unknown:
        raise ValueError(f"Không hỗ trợ thay đổi: {', '.join(sorted(unknown))}")
    for key, field in DELTA_FIELDS.items():
        if key in changes and field in changes:
            raise ValueError(f"Không được vừa đặt {field} vừa cộng thêm {key}")
    if any(value is None for value in changes.values()):
        raise ValueError("Thay đổi phải có giá trị cụ thể")

    values = {key: value for key, value in changes.items() if key in ADVICE_FIELDS}
    for key, field in DELTA_FIELDS.items():
        if key not in changes:
            continue
        delta = changes[key]
        if isinstance(delta, bool) or not isinstance(delta, int):
            raise ValueError(f"{key} phải là số nguyên")
        current = getattr(profile, field)
        if current is None and key == "own_capital_delta":
            pass  # Chưa biết vốn tự có: "thêm 500 triệu vốn" vẫn có nghĩa là vay ít đi 500 triệu (xử lý dưới).
        elif current is None and field not in _ZERO_DEFAULT_FIELDS:
            raise ValueError(f"Chưa có {field} gốc để cộng thêm")
        else:
            values[field] = (current or 0) + delta
        if key == "own_capital_delta" and "amount" not in changes and "amount_delta" not in changes:
            if profile.amount is None:
                raise ValueError("Chưa có số tiền vay gốc để trừ phần vốn thêm")
            values["amount"] = profile.amount - delta
    # replace() chạy lại __post_init__ nên giá trị ngoài khoảng (vay ≤ 0, quá 35 năm...) báo ValueError.
    return replace(profile, **values, pending_what_if=None, earlier_what_if=None)


def needs_rank(before: AdviceProfile, after: AdviceProfile) -> bool:
    """Đổi số tiền hoặc thời hạn thì xếp hạng ngân hàng phải tính lại."""
    return before.amount != after.amount or before.years != after.years


def what_if_facts(before: dict, after: dict, changes: dict) -> dict:
    """Facts cho bộ chặn số: cả hai kết quả /api/advise và chính các thay đổi khách nêu."""
    return {"truoc": before, "sau": after, "thay_doi": changes}


def what_if_numbers_match(answer: str, before: dict, after: dict, changes: dict) -> bool:
    return advice_numbers_match(answer, what_if_facts(before, after, changes))


def _base(result: dict) -> dict:
    scenarios = result.get("rate_scenarios") or ()
    return scenarios[0] if scenarios and isinstance(scenarios[0], dict) else {}


def _money(value) -> str:
    if value is None:
        return "chưa đủ thông tin"
    return f"thiếu {format_vnd(abs(value))} đ" if value < 0 else f"{format_vnd(value)} đ"


def _percent(value) -> str:
    return "chưa đủ thông tin" if value is None else f"{format_rate(value)}%"


def _rows(before: dict, after: dict) -> list[tuple[str, str, str]]:
    old_in, new_in = before.get("input") or {}, after.get("input") or {}
    rows = []
    for field, label, fmt in (
        ("amount", "Số tiền vay", lambda v: f"{format_vnd(v)} đ"),
        ("years", "Thời hạn vay", lambda v: f"{v} năm"),
        ("monthly_income", "Thu nhập hằng tháng", lambda v: f"{format_vnd(v)} đ"),
        ("monthly_expenses", "Chi tiêu hằng tháng", lambda v: f"{format_vnd(v)} đ"),
        ("existing_monthly_debt", "Nợ khác hằng tháng", lambda v: f"{format_vnd(v)} đ"),
        ("own_capital", "Vốn tự có", lambda v: f"{format_vnd(v)} đ"),
    ):
        old, new = old_in.get(field), new_in.get(field)
        if old != new:
            rows.append((label, "chưa có" if old is None else fmt(old), "chưa có" if new is None else fmt(new)))
    old_base, new_base = _base(before), _base(after)
    rows += [
        ("Tiền trả cao nhất mỗi tháng", _money(old_base.get("max_payment")), _money(new_base.get("max_payment"))),
        ("Tỷ lệ trả nợ trên thu nhập (DTI)", _percent(old_base.get("dti_percent")),
         _percent(new_base.get("dti_percent"))),
        ("Tổng lãi cả kỳ", _money(old_base.get("total_interest")), _money(new_base.get("total_interest"))),
        ("Tiền còn lại mỗi tháng", _money(before.get("residual_monthly")), _money(after.get("residual_monthly"))),
        ("Đánh giá", RATING_TEXT.get(before.get("rating"), "chưa xác định"),
         RATING_TEXT.get(after.get("rating"), "chưa xác định")),
    ]
    return rows


def render_what_if(before: dict, after: dict, prompts: PromptCatalog) -> str:
    """Bảng trước / sau, mọi số do code điền từ hai kết quả /api/advise."""
    table = "\n".join(
        ["| | Hiện tại | Phương án mới |", "|---|---|---|",
         *(f"| {label} | {old} | {new} |" for label, old, new in _rows(before, after))]
    )
    dates = [value for value in (before.get("updated_at"), after.get("updated_at")) if value]
    text = prompts.get(PromptName.ADVICE_WHAT_IF).format(
        table=table, updated_at=format_date(max(dates)) if dates else "chưa rõ",
    )
    return re.sub(r"\n{3,}", "\n\n", text).strip()
