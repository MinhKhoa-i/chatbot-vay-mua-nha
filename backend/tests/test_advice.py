from pathlib import Path

import pytest

from finance.advice import assess, load_reference
from finance.calculator import schedule


DATA = Path(__file__).resolve().parents[2] / "data"
PROFILE = dict(amount=3_000_000_000, years=20, monthly_income=40_000_000,
               monthly_expenses=12_000_000, dependents=1, property_value=4_500_000_000,
               own_capital=1_500_000_000, age=35, income_type="luong_on_dinh")
KEYS = set("""input rating reasons rate_scenarios income_scenarios residual_monthly
              min_residual ltv_percent age_at_maturity banks_age_exceeded emergency_fund existing_debt_end
              required upfront_costs alternatives repayment_schedules missing_fields assumptions
              updated_at""".split())


def test_documented_example():
    result = assess(**PROFILE)
    assert set(result) == KEYS
    assert result["input"] == {**PROFILE, "method": "annuity", "rate": 10.0, "promo_rate": None,
                               "promo_duration_months": 0, "existing_monthly_debt": 0,
                               "preferred_bank": None, "emergency_savings": None,
                               "existing_debt_months": None}
    cols = ("code", "rate", "first_payment", "max_payment", "max_payment_month",
            "total_interest", "dti_percent")
    assert [tuple(row[k] for k in cols) for row in result["rate_scenarios"]] == [
        ("co_so", 10, 28_950_649, 28_950_729, 240, 3_948_155_840, 72.38),
        ("lai_tang_2", 12, 33_032_584, 33_032_584, 1, 4_927_820_160, 82.58),
        ("lai_tang_4", 14, 37_305_624, 37_305_704, 240, 5_953_349_840, 93.26),
    ]
    assert result["income_scenarios"] == [
        dict(code="thu_nhap_giam_20", monthly_income=32_000_000, dti_percent=90.47, residual=-8_950_729),
        dict(code="thu_nhap_giam_30", monthly_income=28_000_000, dti_percent=103.4, residual=-12_950_729),
    ]
    assert result["rating"] == "rui_ro_cao"
    assert result["reasons"] == [
        "DTI_VUOT_NGUONG", "DTI_VUOT_NGUONG_KHI_LAI_TANG_2", "DTI_VUOT_NGUONG_KHI_LAI_TANG_4",
        "DTI_VUOT_NGUONG_KHI_THU_NHAP_GIAM_20", "DTI_VUOT_NGUONG_KHI_THU_NHAP_GIAM_30",
        "TIEN_CON_LAI_AM",
    ]
    assert result["residual_monthly"] == -950_729
    assert result["min_residual"] == 7_310_000
    assert result["ltv_percent"] == 66.67
    assert result["age_at_maturity"] == 55
    assert result["banks_age_exceeded"] == result["missing_fields"] == []
    assert result["emergency_fund"] == dict(months=6, amount=245_704_374, current=None, shortfall=None)
    assert result["existing_debt_end"] is None
    assert result["required"] == dict(min_monthly_income=72_376_823, min_property_value=3_750_000_000,
                                      min_own_capital=1_350_000_000)
    assert result["upfront_costs"] == dict(total_known=25_450_000, items=[
        dict(code="registration_fee", amount=22_500_000), dict(code="notary_fee_contract", amount=2_950_000),
        dict(code="valuation_fee", amount=None),
    ])
    longer, reducing, smaller, joint = result["alternatives"]
    assert (longer["code"], longer["years"], longer["monthly_payment"]) == ("keo_dai_thoi_han", 25, 27_261_130)
    assert (reducing["code"], reducing["monthly_payment"]) == ("tra_goc_deu", 37_500_000)
    assert (smaller["code"], smaller["amount"], smaller["monthly_payment"]) == (
        "giam_khoan_vay", 1_657_000_000, 15_990_409)
    assert joint == dict(code="them_nguoi_cung_tra", extra_monthly_income=32_376_823)
    assert result["assumptions"][0] == dict(code="lai_gia_dinh", value=10,
                                            source="data/nguong_tham_khao.json", as_of="2026-12-08")


@pytest.mark.parametrize("years,rate,method,first,peak", [
    (20, 10, "annuity", 193_004_329, 193_004_329),
    (20, 12, "annuity", 220_217_227, 220_217_227),
    (35, 10, "annuity", 171_934_485, 171_934_539),
    (20, 10, "reducing_balance", 250_000_000, 250_000_000),
])
def test_large_loan(years, rate, method, first, peak):
    row = assess(amount=20_000_000_000, years=years, rate=rate, method=method)["rate_scenarios"][0]
    assert (row["first_payment"], row["max_payment"]) == (first, peak)


def test_missing_income():
    r = assess(amount=120_000_000, years=1)
    assert r["rating"] == "chua_du_thong_tin"
    assert r["missing_fields"] == ["monthly_income", "monthly_expenses", "dependents",
                                   "property_value", "own_capital", "age", "income_type"]
    assert "THIEU_THU_NHAP" in r["reasons"]
    assert r["income_scenarios"] == []
    assert r["upfront_costs"] is r["min_residual"] is r["ltv_percent"] is r["age_at_maturity"] is None
    assert [a["code"] for a in r["alternatives"]] == ["keo_dai_thoi_han", "tra_goc_deu"]
    assert all(s["dti_percent"] is None for s in r["rate_scenarios"] + r["alternatives"])


def test_missing_expenses():
    r = assess(**{**PROFILE, "monthly_expenses": None})
    assert "THIEU_CHI_TIEU" in r["reasons"]
    assert r["residual_monthly"] is r["emergency_fund"]["amount"] is None
    assert all(s["residual"] is None for s in r["income_scenarios"])


def _reference_with_age_limit(bank_id, limit):
    """Dữ liệu thật, đặt lại tuổi tối đa khi đáo hạn của một ngân hàng (None = chưa công bố)."""
    ref = load_reference(DATA)
    bank = next(b for b in ref["banks_sample"]["banks"] if b["id"] == bank_id)
    bank["eligibility"]["max_age_at_loan_end"] = limit
    return ref


@pytest.mark.parametrize("bank,rating", [("agribank", "rui_ro_cao"), (None, "an_toan"),
                                         ("vietcombank", "an_toan")])
def test_age_at_maturity(bank, rating):
    r = assess(amount=100_000_000, years=25, age=50, monthly_income=90_000_000, preferred_bank=bank,
               reference=_reference_with_age_limit("agribank", 65))
    assert r["age_at_maturity"] == 75
    assert r["rating"] == rating
    assert ("TUOI_VUOT_KHI_DAO_HAN" in r["reasons"]) == bool(r["banks_age_exceeded"])
    if bank == "agribank":
        assert r["banks_age_exceeded"] == ["agribank"]


@pytest.mark.parametrize("age,years,longer", [
    (None, 20, 25), (35, 20, 25), (50, 22, 25), (50, 25, None), (60, 10, 15), (70, 5, None),
])
def test_extend_term_stays_within_bank_age_limit(age, years, longer):
    """#143 HS-05: không đề xuất kéo dài thời hạn quá tuổi tối đa khi đáo hạn (cao nhất 75 trong dữ liệu mẫu)."""
    r = assess(amount=2_500_000_000, years=years, age=age, monthly_income=50_000_000)
    found = [a["years"] for a in r["alternatives"] if a["code"] == "keo_dai_thoi_han"]
    assert found == ([] if longer is None else [longer])


def test_bank_without_published_age_limit_is_not_reported_as_exceeded():
    r = assess(amount=100_000_000, years=25, age=55, monthly_income=90_000_000, preferred_bank="agribank",
               reference=_reference_with_age_limit("agribank", None))
    assert r["age_at_maturity"] == 80 and r["banks_age_exceeded"] == []
    assert "TUOI_VUOT_KHI_DAO_HAN" not in r["reasons"]


def test_extend_term_uses_preferred_bank_age_limit():
    ref = _reference_with_age_limit("agribank", 65)
    r = assess(amount=2_500_000_000, years=10, age=50, monthly_income=50_000_000, preferred_bank="agribank",
               reference=ref)
    assert [a["years"] for a in r["alternatives"] if a["code"] == "keo_dai_thoi_han"] == [15]
    r = assess(amount=2_500_000_000, years=15, age=50, monthly_income=50_000_000, preferred_bank="agribank",
               reference=ref)
    assert "keo_dai_thoi_han" not in [a["code"] for a in r["alternatives"]]


@pytest.mark.parametrize("savings,shortfall", [(100_000_000, 145_704_374), (245_704_374, 0),
                                               (400_000_000, 0)])
def test_emergency_savings_shortfall(savings, shortfall):
    """#143 HS-01: so tiền dự phòng còn lại sau mua nhà với mức khuyến nghị; không đổi mức đánh giá."""
    r = assess(**PROFILE, emergency_savings=savings)
    assert r["emergency_fund"] == dict(months=6, amount=245_704_374, current=savings, shortfall=shortfall)
    assert ("DU_PHONG_DUOI_KHUYEN_NGHI" in r["reasons"]) == (shortfall > 0)
    assert r["rating"] == assess(**PROFILE)["rating"]


def test_emergency_savings_without_expenses():
    r = assess(amount=1_000_000_000, years=20, monthly_income=40_000_000, emergency_savings=50_000_000)
    assert r["emergency_fund"] == dict(months=6, amount=None, current=50_000_000, shortfall=None)
    assert "DU_PHONG_DUOI_KHUYEN_NGHI" not in r["reasons"]


def test_existing_debt_end():
    """#143 HS-08: DTI và tiền còn lại sau khi trả xong khoản nợ hiện có."""
    args = dict(amount=1_500_000_000, years=20, monthly_income=35_000_000, monthly_expenses=12_000_000,
                existing_monthly_debt=8_000_000)
    r = assess(**args, existing_debt_months=18)
    payment = r["rate_scenarios"][0]["max_payment"]
    assert r["existing_debt_end"] == dict(months=18, dti_percent=round(payment / 35_000_000 * 100, 2),
                                          residual_monthly=35_000_000 - payment - 12_000_000)
    assert r["rating"] == assess(**args)["rating"]
    assert assess(**args)["existing_debt_end"] is None
    assert assess(**{**args, "existing_monthly_debt": 0}, existing_debt_months=18)["existing_debt_end"] is None


@pytest.mark.parametrize("promo", [{}, {"promo_rate": 7, "promo_duration_months": 24}])
def test_repayment_schedules_by_year(promo):
    """#143 HS-10: lịch trả nợ theo năm của cả hai phương thức, cộng đúng từ schedule()."""
    r = assess(amount=1_200_000_000, years=15, rate=9, monthly_income=30_000_000, **promo)
    assert set(r["repayment_schedules"]) == {"annuity", "reducing_balance"}
    for method, years in r["repayment_schedules"].items():
        rows = schedule(1_200_000_000, 180, 9, method, promo.get("promo_rate"),
                        promo.get("promo_duration_months", 0))
        assert [y["year"] for y in years] == list(range(1, 16))
        assert sum(y["total_paid"] for y in years) == sum(row["payment"] for row in rows)
        assert sum(y["total_interest"] for y in years) == sum(row["interest"] for row in rows)
        assert years[0]["first_payment"] == rows[0]["payment"]
        assert years[2]["first_payment"] == rows[24]["payment"]
        assert years[0]["balance"] == rows[11]["balance"] and years[-1]["balance"] == 0
    annuity = r["repayment_schedules"]["annuity"]
    assert annuity[0]["first_payment"] == r["rate_scenarios"][0]["first_payment"]


def test_promo_and_existing_debt():
    r = assess(**PROFILE, promo_rate=0, promo_duration_months=12, existing_monthly_debt=4_000_000)
    for s in r["rate_scenarios"]:
        rows = schedule(PROFILE["amount"], 240, s["rate"], promo_rate=0, promo_duration_months=12)
        peak = max(row["payment"] for row in rows)
        assert s["first_payment"] == 12_500_000
        assert s["max_payment"] == peak
        assert s["dti_percent"] == round((peak + 4_000_000) / 40_000_000 * 100, 2)
    base_debt = r["rate_scenarios"][0]["max_payment"] + 4_000_000
    assert r["residual_monthly"] == 28_000_000 - base_debt
    assert r["emergency_fund"]["amount"] == 6 * (base_debt + 12_000_000)


def test_explicit_zero_rate():
    r = assess(amount=120_000_000, years=1, rate=0)
    assert r["rate_scenarios"][0]["max_payment"] == 10_000_000
    assert r["rate_scenarios"][0]["total_interest"] == 0
    assert "lai_gia_dinh" not in [a["code"] for a in r["assumptions"]]


@pytest.mark.parametrize("income,rating", [(25_000_000, "an_toan"), (24_999_999, "can_can_nhac"),
                                            (20_000_000, "can_can_nhac"), (19_999_999, "rui_ro_cao")])
def test_rating_boundaries(income, rating):
    r = assess(amount=120_000_000, years=1, rate=0, monthly_income=income)
    assert r["rating"] == rating


def test_residual_floor_and_optional_reasons():
    r = assess(amount=120_000_000, years=1, rate=0, monthly_income=60_000_000,
               monthly_expenses=49_000_000, dependents=0, income_type="khong_deu",
               property_value=130_000_000, own_capital=0)
    assert r["rating"] == "can_can_nhac"
    assert r["reasons"] == ["TIEN_CON_LAI_DUOI_TOI_THIEU", "LTV_VUOT_NGUONG",
                            "VON_TU_CO_DUOI_KHUYEN_NGHI", "THU_NHAP_KHONG_DEU"]


def test_reference_injection():
    ref = load_reference(DATA)
    t = ref["nguong_tham_khao"]["thresholds"]
    t["assumed_rate_after_promo"]["rate_percent"] = 8
    t["stress_test"]["scenarios"][0]["rate_increase_percent"] = 3
    t["emergency_fund"]["recommended_months"] = 9
    del t["min_residual_income"]
    ref["chi_phi_mua_nha"]["updated_at"] = "2030-01-01"
    r = assess(**PROFILE, reference=ref)
    assert [s["rate"] for s in r["rate_scenarios"]] == [8, 11, 12]
    assert r["min_residual"] is None
    assert r["emergency_fund"]["months"] == 9
    assert r["updated_at"] == "2030-01-01"


def test_no_remaining_borrowing_capacity():
    r = assess(**PROFILE, existing_monthly_debt=20_000_000)
    smaller = next(a for a in r["alternatives"] if a["code"] == "giam_khoan_vay")
    assert smaller["amount"] == smaller["monthly_payment"] == 0
    assert smaller["dti_percent"] == 50


@pytest.mark.parametrize("value,fee", [(40_000_000, 50_000), (100_000_000, 100_000),
                                       (1_000_000_000, 1_000_000), (10**12, 70_000_000)])
def test_notary_brackets_and_cap(value, fee):
    r = assess(amount=1_000_000, years=1, property_value=value)
    assert r["upfront_costs"]["items"][1] == dict(code="notary_fee_contract", amount=fee)


@pytest.mark.parametrize("args,msg", [
    ({"amount": True}, "Số tiền vay"), ({"amount": -1}, "Số tiền vay"),
    ({"years": 1.5}, "Kỳ hạn"), ({"years": 36}, "Kỳ hạn"),
    ({"rate": float("nan")}, "Lãi suất"), ({"rate": float("inf")}, "Lãi suất"),
    ({"rate": "10"}, "Lãi suất"), ({"rate": -1}, "Lãi suất"), ({"rate": False}, "Lãi suất"),
    ({"monthly_income": 0}, "Thu nhập"), ({"existing_monthly_debt": None}, "Nợ hiện tại"),
    ({"monthly_expenses": -1}, "Chi tiêu"), ({"dependents": 21}, "Số người phụ thuộc"),
    ({"property_value": 0}, "Giá nhà"), ({"own_capital": False}, "Vốn tự có"),
    ({"age": 17}, "Tuổi"), ({"income_type": []}, "Loại thu nhập"),
    ({"preferred_bank": "khac"}, "Mã ngân hàng"), ({"method": "khac"}, "Phương thức"),
    ({"promo_rate": 7}, "ưu đãi"), ({"promo_duration_months": 1}, "ưu đãi"),
    ({"promo_rate": 7, "promo_duration_months": 13}, "ưu đãi"),
    ({"emergency_savings": -1}, "Tiền dự phòng"), ({"existing_debt_months": 0}, "Số tháng còn lại"),
    ({"existing_debt_months": 421}, "Số tháng còn lại"),
])
def test_invalid_input(args, msg):
    with pytest.raises(ValueError, match=msg):
        assess(**{"amount": 120_000_000, "years": 1, **args})


def test_large_numeric_input_returns_vietnamese_error():
    with pytest.raises(ValueError, match="vượt phạm vi tính toán"):
        assess(amount=120_000_000, years=1, rate=1e308)


def test_only_first_stress_scenario_changes_rating():
    # DTI cơ sở 40%, giảm thu nhập lần đầu chạm đúng 50%, lần sau vượt trần.
    r = assess(amount=120_000_000, years=1, rate=0, monthly_income=25_000_000)
    assert r["rating"] == "an_toan"
    assert "DTI_VUOT_NGUONG_KHI_THU_NHAP_GIAM_30" in r["reasons"]
    ref = load_reference(DATA)
    ref["nguong_tham_khao"]["thresholds"]["income_drop"]["scenarios"][0]["drop_percent"] = 21
    r = assess(amount=120_000_000, years=1, rate=0, monthly_income=25_000_000, reference=ref)
    assert r["rating"] == "can_can_nhac"


def test_reference_files_open_only_once(monkeypatch):
    from finance import advice

    opened = []
    original = Path.open

    def track(path, *args, **kwargs):
        opened.append(path.name)
        return original(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", track)
    advice._default_reference.cache_clear()
    try:
        assess(**PROFILE)
        assess(**PROFILE)
        assert opened == ["nguong_tham_khao.json", "chi_phi_mua_nha.json", "banks_sample.json"]
    finally:
        advice._default_reference.cache_clear()


def test_phuong_an_thay_the_kem_tong_lai_dung_cach_tra():
    """Tổng lãi nằm cùng phương án để lời tư vấn không gắn tổng lãi của gốc đều cho trả đều (EVAL-76)."""
    r = assess(amount=1_500_000_000, years=15, rate=10, monthly_income=35_000_000, monthly_expenses=13_000_000)
    options = {item["code"]: item for item in r["alternatives"]}
    assert options["tra_goc_deu"]["total_interest"] == 1_131_250_000
    assert options["keo_dai_thoi_han"]["total_interest"] > r["rate_scenarios"][0]["total_interest"]


def test_tien_con_lai_mong_bi_canh_bao_khi_chua_biet_nguoi_phu_thuoc():
    """Còn 1,35 triệu mỗi tháng là thiếu với mọi hộ, kể cả khi khách chưa nói số người phụ thuộc (EVAL-83)."""
    profile = dict(amount=1_000_000_000, years=20, rate=10, monthly_income=30_000_000)
    thin = assess(**profile, monthly_expenses=19_000_000)
    assert thin["min_residual"] == 5_310_000
    assert thin["rating"] == "can_can_nhac" and "TIEN_CON_LAI_DUOI_TOI_THIEU" in thin["reasons"]
    assert assess(**profile, monthly_expenses=14_000_000)["rating"] == "an_toan"
    assert assess(**profile)["min_residual"] is None  # chưa biết chi tiêu thì chưa có tiền còn lại để so
