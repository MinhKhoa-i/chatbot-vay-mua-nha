import copy
from decimal import Decimal

import pytest

from app.application.use_cases.advice_numbers import (
    advice_numbers_match,
    allowed_advice_numbers,
    render_advice_fallback,
)
from app.infrastructure.prompts.loader import MarkdownPromptCatalog

# Ví dụ chuẩn của docs/api.md mục 3.6 (issue #104), kèm profile/ranked_banks như mục 3.2.
FACTS = {
    "input": {"amount": 3000000000, "years": 20, "method": "annuity", "rate": 10.0, "promo_rate": None,
              "promo_duration_months": 0, "monthly_income": 40000000, "existing_monthly_debt": 0,
              "monthly_expenses": 12000000, "dependents": 1, "property_value": 4500000000,
              "own_capital": 1500000000, "age": 35, "income_type": "luong_on_dinh", "preferred_bank": None},
    "rating": "rui_ro_cao",
    "reasons": ["DTI_VUOT_NGUONG", "DTI_VUOT_NGUONG_KHI_LAI_TANG_2", "DTI_VUOT_NGUONG_KHI_LAI_TANG_4",
                "DTI_VUOT_NGUONG_KHI_THU_NHAP_GIAM_20", "DTI_VUOT_NGUONG_KHI_THU_NHAP_GIAM_30", "TIEN_CON_LAI_AM"],
    "rate_scenarios": [
        {"code": "co_so", "rate": 10.0, "first_payment": 28950649, "max_payment": 28950729,
         "max_payment_month": 240, "total_interest": 3948155840, "dti_percent": 72.38},
        {"code": "lai_tang_2", "rate": 12.0, "first_payment": 33032584, "max_payment": 33032584,
         "max_payment_month": 1, "total_interest": 4927820160, "dti_percent": 82.58},
        {"code": "lai_tang_4", "rate": 14.0, "first_payment": 37305624, "max_payment": 37305704,
         "max_payment_month": 240, "total_interest": 5953349840, "dti_percent": 93.26},
    ],
    "income_scenarios": [
        {"code": "thu_nhap_giam_20", "monthly_income": 32000000, "dti_percent": 90.47, "residual": -8950729},
        {"code": "thu_nhap_giam_30", "monthly_income": 28000000, "dti_percent": 103.4, "residual": -12950729},
    ],
    "residual_monthly": -950729,
    "min_residual": None,
    "ltv_percent": 66.67,
    "age_at_maturity": 55,
    "banks_age_exceeded": [],
    "emergency_fund": {"months": 6, "amount": 245704374},
    "required": {"min_monthly_income": 72376823, "min_property_value": 3750000000, "min_own_capital": 1350000000},
    "upfront_costs": {"total_known": 25450000, "items": [
        {"code": "registration_fee", "amount": 22500000},
        {"code": "notary_fee_contract", "amount": 2950000},
        {"code": "valuation_fee", "amount": None},
    ]},
    "alternatives": [
        {"code": "keo_dai_thoi_han", "amount": 3000000000, "years": 25, "method": "annuity",
         "monthly_payment": 27261130, "dti_percent": 68.15},
        {"code": "tra_goc_deu", "amount": 3000000000, "years": 20, "method": "reducing_balance",
         "monthly_payment": 37500000, "dti_percent": 93.75},
        {"code": "giam_khoan_vay", "amount": 1657993899, "years": 20, "method": "annuity",
         "monthly_payment": 16000002, "dti_percent": 40.0},
        {"code": "them_nguoi_cung_tra", "extra_monthly_income": 32376823},
    ],
    "missing_fields": [],
    "assumptions": [
        {"code": "lai_gia_dinh", "value": 10.0, "source": "data/nguong_tham_khao.json", "as_of": "2026-11-26"},
        {"code": "nguong_dti_an_toan", "value": 40.0, "source": "data/nguong_tham_khao.json", "as_of": "2026-11-26"},
        {"code": "nguong_dti_toi_da", "value": 50.0, "source": "data/nguong_tham_khao.json", "as_of": "2026-11-26"},
    ],
    "updated_at": "2026-11-26",
    "profile": {"monthly_income": 40000000},
    "ranked_banks": [],
}


@pytest.mark.parametrize("answer", [
    "Mỗi tháng khoảng 28.950.649 đ, chiếm 72,38% thu nhập.",
    "Mỗi tháng khoảng 29 triệu.",
    "Tiền trả cao nhất khoảng 28,95 triệu, DTI khoảng 72,4%.",
    "Nếu lãi tăng 2% lên 12%/năm, bạn trả 33.032.584 đ (82,58% thu nhập).",
    "Giảm khoản vay xuống khoảng 1,66 tỷ thì DTI về 40%.",
    "Mỗi tháng bạn đang thiếu 950.729 đ sau chi tiêu.",
    "Nên để dành quỹ dự phòng 6 tháng, khoảng 245.704.374 đ.",
    "Kéo dài lên 25 năm thì trả 27.261.130 đ/tháng.",
    "Lệ phí trước bạ khoảng 22,5 triệu, công chứng 2.950.000 đ.",
    "Bước 2: chuẩn bị hồ sơ thu nhập.",
    "Trong năm đầu (12 tháng) lãi được giữ cố định.",
    "Xem mục 3 và nguồn [1].",
    "Khoản vay này rủi ro cao, bạn nên cân nhắc.",
])
def test_answer_with_only_backend_numbers_passes(answer):
    assert advice_numbers_match(answer, FACTS) is True


@pytest.mark.parametrize("answer", [
    "Tổng phải trả khoảng 6,9 tỷ.",          # LLM tự cộng gốc + lãi
    "Ngân hàng có thể cho lãi 11%.",
    "Mỗi tháng khoảng 30 triệu.",
    "Thu nhập cần thêm khoảng 35.000.000 đ.",
    "Bạn nên vay 32 năm.",
    "DTI khoảng 73%.",                         # 72,38 không làm tròn thành 73
])
def test_answer_with_invented_number_fails(answer):
    assert advice_numbers_match(answer, FACTS) is False


def test_numbers_stated_by_user_are_allowed_but_others_still_fail():
    answer = "Kịch bản kéo dài lên 35 năm hoặc vay 1,2 tỷ chưa được tính trong lượt này."
    user_text = "Nhờ bạn thử thời hạn 35 năm và phương án chỉ vay 1,2 tỷ."
    assert not advice_numbers_match(answer, FACTS)
    assert advice_numbers_match(answer, FACTS, user_text)
    assert not advice_numbers_match(answer + " Khi đó mỗi tháng trả 11,58 triệu.", FACTS, user_text)


def test_iso_dates_in_facts_do_not_allow_their_parts():
    # as_of/updated_at "2026-11-26" không được biến 11 thành số hợp lệ.
    allowed = allowed_advice_numbers(FACTS)
    assert Decimal(11) not in allowed
    assert advice_numbers_match("Lãi 26%/năm.", FACTS) is False


def test_source_snippets_extend_allowed_numbers():
    facts = {**FACTS, "sources": ("BIDV: lãi ưu đãi 6,5%/năm trong 12 tháng.",)}
    assert advice_numbers_match("BIDV đang ưu đãi 6,5%/năm.", FACTS) is False
    assert advice_numbers_match("BIDV đang ưu đãi 6,5%/năm.", facts) is True


def test_boolean_and_none_values_are_ignored():
    assert allowed_advice_numbers({"flag": True, "missing": None}) == set()


def test_fallback_has_rating_payments_dti_residual_and_disclaimer():
    text = render_advice_fallback(FACTS, MarkdownPromptCatalog())

    assert "**Đánh giá sơ bộ: rủi ro cao**" in text
    assert "Lãi cơ sở 10%/năm: tháng đầu 28.950.649 đ, tháng cao nhất 28.950.729 đ, chiếm 72,38% thu nhập" in text
    assert "Nếu lãi tăng lên 12%/năm: khoảng 33.032.584 đ/tháng, chiếm 82,58% thu nhập" in text
    assert "Nếu lãi tăng lên 14%/năm" in text
    assert "còn thiếu khoảng 950.729 đ" in text
    assert "lãi giả định 10%/năm" in text
    assert "Dữ liệu cập nhật ngày 26/11/2026" in text
    assert "chỉ để tham khảo" in text and "xác nhận trực tiếp với ngân hàng" in text
    assert "\n\n\n" not in text
    # Đoạn tiền còn lại tách khỏi danh sách, không dính vào gạch đầu dòng cuối.
    assert "thu nhập\n\nSau khi trả nợ" in text


def test_every_number_in_fallback_passes_the_guard():
    text = render_advice_fallback(FACTS, MarkdownPromptCatalog())
    assert advice_numbers_match(text, FACTS) is True


def test_fallback_answers_requested_scenarios_and_compares_methods():
    """Mô hình hết giờ thì bản dự phòng vẫn phải có kịch bản khách nhờ tính (EVAL-54, 56, 68, 70)."""
    facts = {**FACTS, "kich_ban_khach_hoi": [{
        "thay_doi": {"amount": 1200000000},
        "input": {"amount": 1200000000, "years": 20, "method": "annuity", "rate": 10.0},
        "rating": "an_toan", "first_payment": 11580260, "max_payment": 11580260, "max_payment_month": 1,
        "total_interest": 1579262333, "dti_percent": 28.95, "residual_monthly": 16419740,
        "phuong_an_thay_the": [
            {"code": "tra_goc_deu", "amount": 1200000000, "years": 20, "method": "reducing_balance",
             "monthly_payment": 15000000, "total_interest": 1205000000, "dti_percent": 37.5},
        ],
    }]}
    text = render_advice_fallback(facts, MarkdownPromptCatalog())

    assert ("- Vay 1.200.000.000 đ, 20 năm, lãi 10%/năm, trả đều gốc và lãi: trả 11.580.260 đ/tháng, "
            "chiếm 28,95% thu nhập, tổng lãi 1.579.262.333 đ, mỗi tháng còn lại 16.419.740 đ") in text
    assert ("- Vay 1.200.000.000 đ, 20 năm, lãi 10%/năm, gốc trả đều, lãi giảm dần: trả cao nhất 15.000.000 đ/tháng, "
            "chiếm 37,5% thu nhập, tổng lãi 1.205.000.000 đ") in text
    assert "- Vay 3.000.000.000 đ, 25 năm, trả đều gốc và lãi: trả cao nhất 27.261.130 đ/tháng" in text
    assert "cần thêm khoảng 32.376.823 đ thu nhập mỗi tháng" in text
    assert "Nếu thu nhập chỉ còn 32.000.000 đ/tháng" in text and "còn thiếu 8.950.729 đ" in text
    assert "Hồ sơ thường gồm" in text
    assert advice_numbers_match(text, facts) is True


def test_fallback_names_changed_income_in_requested_scenario():
    """Kịch bản tháng thu nhập thấp nhất (HS-04) phải nói rõ đang tính theo thu nhập nào."""
    facts = {**FACTS, "kich_ban_khach_hoi": [{
        "thay_doi": {"monthly_income": 20000000},
        "input": {"amount": 2000000000, "years": 25, "method": "annuity", "rate": 10.0, "monthly_income": 20000000},
        "first_payment": 18174015, "max_payment": 18174015, "total_interest": 3452204472,
        "dti_percent": 90.87, "residual_monthly": -13174015,
    }]}
    text = render_advice_fallback(facts, MarkdownPromptCatalog())

    assert "trả đều gốc và lãi (khi thu nhập 20.000.000 đ/tháng): trả 18.174.015 đ/tháng, chiếm 90,87% thu nhập" in text
    assert "mỗi tháng còn thiếu 13.174.015 đ" in text
    assert advice_numbers_match(text, facts) is True


def test_fallback_keeps_expert_advice():
    """Góp ý chuyên môn (#143) vẫn có khi mô hình hết giờ: HS-02, HS-05, HS-07, HS-08."""
    facts = {**FACTS, "age_at_maturity": 75, "missing_fields": ["property_value"],
             "input": {**FACTS["input"], "age": 50, "promo_duration_months": 24,
                       "existing_monthly_debt": 8000000, "existing_debt_months": None}}
    text = render_advice_fallback(facts, MarkdownPromptCatalog())

    assert "chưa nên chốt mua" in text and "chọn căn nhà giá thấp hơn" in text and "tích lũy thêm vốn" in text
    assert "bạn 75 tuổi" in text and "nghỉ hưu" in text
    assert "để riêng phần chênh lệch" in text
    assert "bạn cho mình biết thêm: khoản nợ đang trả còn bao nhiêu tháng nữa" in text
    assert "khoản nợ đang trả" not in render_advice_fallback({**facts, "missing_fields": []}, MarkdownPromptCatalog())
    assert advice_numbers_match(text, facts) is True


def test_fallback_for_safe_profile_has_no_guidance():
    facts = {**FACTS, "rating": "an_toan", "alternatives": []}
    assert "Gợi ý cho bạn" not in render_advice_fallback(facts, MarkdownPromptCatalog())


def test_fallback_without_requested_scenarios_has_no_empty_heading():
    text = render_advice_fallback({**FACTS, "alternatives": []}, MarkdownPromptCatalog())
    assert "nhờ tính thêm" not in text and "Phương án để so sánh" not in text
    assert "\n\n\n" not in text


def test_fallback_without_income_lists_missing_fields_and_still_passes_guard():
    facts = copy.deepcopy(FACTS)
    facts["rating"] = "chua_du_thong_tin"
    facts["residual_monthly"] = None
    facts["missing_fields"] = ["monthly_income", "monthly_expenses"]
    for scenario in facts["rate_scenarios"]:
        scenario["dti_percent"] = None
    # Chưa có thu nhập thì backend không trả DTI của phương án và không có kịch bản giảm thu nhập.
    facts["income_scenarios"] = []
    facts["alternatives"] = [
        {**item, "dti_percent": None} for item in facts["alternatives"] if item["code"] in ("keo_dai_thoi_han", "tra_goc_deu")
    ]

    text = render_advice_fallback(facts, MarkdownPromptCatalog())

    assert "chưa đủ thông tin để đánh giá" in text
    assert "thu nhập ròng hằng tháng" in text and "chi tiêu sinh hoạt hằng tháng" in text
    assert "chiếm" not in text and "còn thiếu" not in text
    assert advice_numbers_match(text, facts) is True


def test_fallback_with_positive_residual_and_min_residual():
    facts = {**FACTS, "rating": "an_toan", "residual_monthly": 8_000_000, "min_residual": 7_310_000}
    text = render_advice_fallback(facts, MarkdownPromptCatalog())

    assert "còn lại khoảng 8.000.000 đ" in text
    assert "tối thiểu tham khảo cho hộ của bạn là 7.310.000 đ" in text
    assert advice_numbers_match(text, facts) is True
