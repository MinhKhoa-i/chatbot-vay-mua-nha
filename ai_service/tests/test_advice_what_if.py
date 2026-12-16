"""Issue #114: phương án "nếu… thì sao". Fixture sinh bằng assess() thật của backend (#130)."""

import json
import re
from decimal import Decimal
from pathlib import Path

import pytest

from app.application.use_cases.advice_what_if import (
    apply_what_if,
    needs_rank,
    render_what_if,
    what_if_numbers_match,
)
from app.domain.entities.advice_profile import AdviceProfile
from app.infrastructure.prompts.loader import MarkdownPromptCatalog

FIXTURES = Path(__file__).parent / "fixtures"


def load(name: str) -> dict:
    return json.loads((FIXTURES / f"{name}.json").read_text(encoding="utf-8"))


BEFORE = load("advice_before")
AFTER_25 = load("advice_after_25_nam")
AFTER_INCOME = load("advice_after_them_thu_nhap")
AFTER_CAPITAL = load("advice_after_them_von")

PROFILE = AdviceProfile(
    amount=3_000_000_000, years=20, monthly_income=40_000_000, monthly_expenses=12_000_000,
    dependents=1, property_value=4_500_000_000, own_capital=1_500_000_000, age=35,
    income_type="luong_on_dinh", status="advised",
)


def test_what_if_returns_copy_and_keeps_original_profile():
    after = apply_what_if(PROFILE, {"years": 25})

    assert after.years == 25 and after.status == "advised"
    assert PROFILE.years == 20  # hồ sơ gốc không đổi cho tới khi khách chốt


def test_income_delta_is_added_by_code():
    after = apply_what_if(PROFILE, {"monthly_income_delta": 20_000_000})
    assert after.monthly_income == 60_000_000
    assert PROFILE.monthly_income == 40_000_000


def test_extra_capital_lowers_loan_amount():
    after = apply_what_if(PROFILE, {"own_capital_delta": 500_000_000})
    assert after.own_capital == 2_000_000_000 and after.amount == 2_500_000_000


def test_extra_capital_with_explicit_amount_keeps_that_amount():
    after = apply_what_if(PROFILE, {"own_capital_delta": 500_000_000, "amount": 2_800_000_000})
    assert after.own_capital == 2_000_000_000 and after.amount == 2_800_000_000


def test_extra_capital_without_known_capital_only_lowers_loan_amount():
    profile = AdviceProfile(amount=3_000_000_000, years=20, monthly_income=40_000_000, status="advised")
    after = apply_what_if(profile, {"own_capital_delta": 500_000_000})
    assert after.amount == 2_500_000_000 and after.own_capital is None


def test_debt_delta_starts_from_zero_when_unknown():
    after = apply_what_if(PROFILE, {"existing_monthly_debt_delta": 3_000_000})
    assert after.existing_monthly_debt == 3_000_000


def test_absolute_values_keep_decimal_rate():
    after = apply_what_if(PROFILE, {"rate": Decimal("8.5")})
    assert after.rate == Decimal("8.5") and after.years == 20


@pytest.mark.parametrize("changes", [
    {},
    {"bank": "bidv"},                                        # khóa lạ
    {"years": 25, "years_delta": 5},                         # vừa đặt vừa cộng
    {"years": None},
    {"monthly_income_delta": 1.5},
    {"monthly_income_delta": True},
    {"years_delta": 20},                                     # 40 năm, quá 35
    {"amount_delta": -3_000_000_000},                        # vay 0 đồng
    {"own_capital_delta": 3_000_000_000},                    # vốn thêm lớn hơn khoản vay
])
def test_invalid_changes_raise(changes):
    with pytest.raises(ValueError):
        apply_what_if(PROFILE, changes)


def test_delta_without_base_value_raises():
    with pytest.raises(ValueError):
        apply_what_if(AdviceProfile(amount=3_000_000_000, years=20), {"monthly_income_delta": 20_000_000})


def test_rank_needed_only_when_amount_or_years_change():
    assert needs_rank(PROFILE, apply_what_if(PROFILE, {"years": 25}))
    assert needs_rank(PROFILE, apply_what_if(PROFILE, {"own_capital_delta": 500_000_000}))
    assert not needs_rank(PROFILE, apply_what_if(PROFILE, {"monthly_income_delta": 20_000_000}))


def test_25_year_table_matches_issue_numbers():
    text = render_what_if(BEFORE, AFTER_25, MarkdownPromptCatalog())

    assert "| Thời hạn vay | 20 năm | 25 năm |" in text
    assert "| Tiền trả cao nhất mỗi tháng | 28.950.729 đ | 27.261.130 đ |" in text
    assert "| Tỷ lệ trả nợ trên thu nhập (DTI) | 72,38% | 68,15% |" in text
    assert "| Tổng lãi cả kỳ | " in text
    assert "| Tiền còn lại mỗi tháng | thiếu 950.729 đ | 738.870 đ |" in text
    assert "| Đánh giá | rủi ro cao | rủi ro cao |" in text
    assert "Số tiền vay" not in text  # dòng không đổi thì không hiện
    assert "lấy phương án này" in text and "chỉ để tham khảo" in text
    # Ngày hiện dạng dd/mm/yyyy như các câu trả lời khác, không phải 2026-12-08 (#116, ADVICE-09).
    assert re.search(r"Dữ liệu cập nhật ngày \d{2}/\d{2}/\d{4}\.", text)
    assert not re.search(r"\d{4}-\d{2}-\d{2}", text)


def test_income_table_shows_new_income_and_rating():
    text = render_what_if(BEFORE, AFTER_INCOME, MarkdownPromptCatalog())

    assert "| Thu nhập hằng tháng | 40.000.000 đ | 60.000.000 đ |" in text
    assert "| Đánh giá | rủi ro cao | cần cân nhắc |" in text


@pytest.mark.parametrize("after, changes", [
    (AFTER_25, {"years": 25}),
    (AFTER_INCOME, {"monthly_income_delta": 20_000_000}),
    (AFTER_CAPITAL, {"own_capital_delta": 500_000_000}),
])
def test_every_number_in_table_passes_guard_with_both_results(after, changes):
    text = render_what_if(BEFORE, after, MarkdownPromptCatalog())
    assert what_if_numbers_match(text, BEFORE, after, changes)


def test_guard_accepts_numbers_from_either_result_and_the_change():
    changes = {"monthly_income_delta": 20_000_000}
    answer = "Thêm 20 triệu thu nhập thì DTI giảm từ 72,38% xuống 48,25%."
    assert what_if_numbers_match(answer, BEFORE, AFTER_INCOME, changes)


def test_guard_rejects_invented_comparison_number():
    # LLM tự tính chênh lệch 28.950.729 - 27.261.130 thì bị chặn.
    answer = "Vay 25 năm giúp bạn bớt 1.689.599 đ mỗi tháng."
    assert not what_if_numbers_match(answer, BEFORE, AFTER_25, {"years": 25})
