"""Đánh giá hồ sơ vay mua nhà theo mục 3.6 của docs/api.md."""

import json
import math
from functools import lru_cache, wraps
from pathlib import Path

from .calculator import ANNUITY, REDUCING_BALANCE, dti, ltv, max_loan, schedule


DATA_DIR = Path(__file__).resolve().parents[2] / "data"
MAX_YEARS = 35
ROUND_LOAN_TO = 1_000_000
PROFILE_FIELDS = ("monthly_income", "monthly_expenses", "dependents", "property_value",
                  "own_capital", "age", "income_type")


def load_reference(data_dir):
    """Nạp một bộ dữ liệu để dùng chung cho nhiều lần gọi assess(reference=...)."""
    result = {}
    for name in ("nguong_tham_khao", "chi_phi_mua_nha", "banks_sample"):
        with (Path(data_dir) / f"{name}.json").open(encoding="utf-8") as source:
            result[name] = json.load(source)
    return result


@lru_cache(maxsize=1)
def _default_reference():
    return load_reference(DATA_DIR)


def _integer(value, label, minimum, maximum=None):
    if type(value) is not int:
        raise ValueError(f"{label} phải là số nguyên")
    if value < minimum or (maximum is not None and value > maximum):
        raise ValueError(f"{label} nằm ngoài khoảng cho phép")


def _validate(p, bank_ids):
    _integer(p["amount"], "Số tiền vay", 1)
    _integer(p["years"], "Kỳ hạn vay", 1, MAX_YEARS)
    _integer(p["promo_duration_months"], "Số tháng ưu đãi", 0)
    _integer(p["existing_monthly_debt"], "Nợ hiện tại", 0)
    for key, label, low, high in (
        ("monthly_income", "Thu nhập", 1, None),
        ("monthly_expenses", "Chi tiêu", 0, None),
        ("dependents", "Số người phụ thuộc", 0, 20),
        ("property_value", "Giá nhà", 1, None),
        ("own_capital", "Vốn tự có", 0, None),
        ("age", "Tuổi người vay", 18, 80),
        ("emergency_savings", "Tiền dự phòng", 0, None),
        ("existing_debt_months", "Số tháng còn lại của nợ hiện tại", 1, MAX_YEARS * 12),
    ):
        if p[key] is not None:
            _integer(p[key], label, low, high)
    for key in ("rate", "promo_rate"):
        value = p[key]
        if value is not None and (type(value) not in (int, float)
                                  or not math.isfinite(value) or value < 0):
            raise ValueError("Lãi suất phải là số hữu hạn không âm")
    if p["income_type"] not in (None, "luong_on_dinh", "kinh_doanh", "khong_deu"):
        raise ValueError("Loại thu nhập không hợp lệ")
    if p["preferred_bank"] is not None and p["preferred_bank"] not in bank_ids:
        raise ValueError("Mã ngân hàng không hợp lệ")


def _dti_percent(debt, income):
    return round(dti(debt, income) * 100, 2) if income else None


def _upfront(value, costs):
    if value is None:
        return None
    items = []
    for group in costs["cost_groups"]:
        for item in group["items"]:
            code = item["code"]
            if code not in ("registration_fee", "notary_fee_contract", "valuation_fee"):
                continue
            amount = None
            if "rate_percent" in item:
                amount = round(value * item["rate_percent"] / 100)
            elif item.get("brackets"):
                for band in item["brackets"]:
                    if band["up_to"] is None or value <= band["up_to"]:
                        fee = band["fixed"] + (value - band["over"]) * band["percent"] / 100
                        amount = round(min(fee, item.get("max_fee", fee)))
                        break
            items.append({"code": code, "amount": amount})
    return {"items": items, "total_known": sum(i["amount"] or 0 for i in items)}


def _rate_case(code, p, rate):
    rows = schedule(p["amount"], p["years"] * 12, rate, p["method"],
                    p["promo_rate"], p["promo_duration_months"])
    peak = max(rows, key=lambda row: row["payment"])
    return {
        "code": code, "rate": rate, "first_payment": rows[0]["payment"],
        "max_payment": peak["payment"], "max_payment_month": peak["month"],
        "total_interest": sum(row["interest"] for row in rows),
        "dti_percent": _dti_percent(peak["payment"] + p["existing_monthly_debt"],
                                    p["monthly_income"]),
    }


def _yearly_schedules(p):
    """Lịch trả nợ gộp theo năm của cả hai phương thức ở lãi cơ sở (#143, HS-10)."""
    result = {}
    for method in (ANNUITY, REDUCING_BALANCE):
        rows = schedule(p["amount"], p["years"] * 12, p["rate"], method,
                        p["promo_rate"], p["promo_duration_months"])
        result[method] = [
            {"year": start // 12 + 1, "first_payment": chunk[0]["payment"],
             "total_paid": sum(row["payment"] for row in chunk),
             "total_interest": sum(row["interest"] for row in chunk),
             "balance": chunk[-1]["balance"]}
            for start in range(0, len(rows), 12)
            for chunk in [rows[start:start + 12]]
        ]
    return result


def _alternatives(p, safe, max_ltv, required_income, age_limit):
    amount, years, method = p["amount"], p["years"], p["method"]
    income, debt = p["monthly_income"], p["existing_monthly_debt"]
    options = []

    def add(code, principal, term, repayment):
        peak = interest = 0
        if principal:
            rows = schedule(principal, term * 12, p["rate"], repayment,
                            p["promo_rate"], p["promo_duration_months"])
            peak = max(row["payment"] for row in rows)
            interest = sum(row["interest"] for row in rows)
        options.append({"code": code, "amount": principal, "years": term,
                        "method": repayment, "monthly_payment": peak, "total_interest": interest,
                        "dti_percent": _dti_percent(peak + debt, income)})

    longer = min(years + 5, MAX_YEARS)
    if age_limit is not None:
        # Không đề xuất kéo dài quá tuổi tối đa khi đáo hạn mà ngân hàng cho phép (#143, HS-05).
        longer = min(longer, age_limit - p["age"])
    if longer > years:
        add("keo_dai_thoi_han", amount, longer, method)
    if method == ANNUITY:
        add("tra_goc_deu", amount, years, REDUCING_BALANCE)
    if income is not None and income < required_income:
        limit = max_loan(p["property_value"] or 10**18, income, years * 12, p["rate"],
                         method, p["promo_rate"], p["promo_duration_months"],
                         existing_monthly_debt=debt, max_ltv=max_ltv, max_dti=safe / 100)
        # Làm tròn xuống triệu đồng: dễ dùng, và phần làm tròn dồn vào tháng cuối của lịch trả nợ
        # không đẩy khoản trả cao nhất vượt mốc an toàn vài đồng.
        smaller = limit["by_dti"] // ROUND_LOAN_TO * ROUND_LOAN_TO
        if smaller < amount:
            add("giam_khoan_vay", smaller, years, method)
        options.append({"code": "them_nguoi_cung_tra",
                        "extra_monthly_income": required_income - income})
    return options


def _rating(p, rates, drops, residual, minimum, exceeded, required, safe, ceiling, max_ltv, fund):
    income = p["monthly_income"]
    reasons = []
    if income is None:
        reasons.append("THIEU_THU_NHAP")
    if p["monthly_expenses"] is None:
        reasons.append("THIEU_CHI_TIEU")

    debt = p["existing_monthly_debt"]
    base = rates[0]["max_payment"] + debt
    high = income is not None and base * 100 > ceiling * income
    caution = income is not None and base * 100 > safe * income
    if high:
        reasons.append("DTI_VUOT_NGUONG")
    elif caution:
        reasons.append("DTI_VUOT_NGUONG_AN_TOAN")
    if income is not None:
        for i, case in enumerate(rates[1:]):
            if (case["max_payment"] + debt) * 100 > ceiling * income:
                reasons.append("DTI_VUOT_NGUONG_KHI_" + case["code"].upper())
                caution |= i == 0
        for i, case in enumerate(drops):
            if base * 100 > ceiling * case["monthly_income"]:
                reasons.append("DTI_VUOT_NGUONG_KHI_" + case["code"].upper())
                caution |= i == 0
    if residual is not None:
        if residual < 0:
            reasons.append("TIEN_CON_LAI_AM")
            high = True
        elif minimum is not None and residual < minimum:
            reasons.append("TIEN_CON_LAI_DUOI_TOI_THIEU")
            caution = True
    value = p["property_value"]
    if value is not None and p["amount"] * 100 > max_ltv * value:
        reasons.append("LTV_VUOT_NGUONG")
    if (required["min_own_capital"] is not None and p["own_capital"] is not None
            and p["own_capital"] < required["min_own_capital"]):
        reasons.append("VON_TU_CO_DUOI_KHUYEN_NGHI")
    if exceeded:
        reasons.append("TUOI_VUOT_KHI_DAO_HAN")
        high |= p["preferred_bank"] is not None
    if p["income_type"] == "khong_deu":
        reasons.append("THU_NHAP_KHONG_DEU")
    if fund["shortfall"]:
        reasons.append("DU_PHONG_DUOI_KHUYEN_NGHI")
    if income is None:
        return "chua_du_thong_tin", reasons
    if high:
        return "rui_ro_cao", reasons
    return ("can_can_nhac" if caution else "an_toan"), reasons


def _numeric_errors_as_value_error(fn):
    """Giữ cùng kiểu lỗi khi số nhập vượt khả năng tính của calculator."""
    @wraps(fn)
    def wrapped(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except (OverflowError, ZeroDivisionError) as exc:
            raise ValueError("Số liệu vượt phạm vi tính toán của lịch trả nợ") from exc
    return wrapped


@_numeric_errors_as_value_error
def assess(*, amount: int, years: int, method: str = "annuity", rate: float | None = None,
           promo_rate: float | None = None, promo_duration_months: int = 0,
           monthly_income: int | None = None, existing_monthly_debt: int = 0,
           monthly_expenses: int | None = None, dependents: int | None = None,
           property_value: int | None = None, own_capital: int | None = None,
           age: int | None = None, income_type: str | None = None,
           preferred_bank: str | None = None, emergency_savings: int | None = None,
           existing_debt_months: int | None = None, reference: dict | None = None) -> dict:
    """Trả về số và mã tư vấn từ lịch trả nợ cùng bộ dữ liệu tham khảo."""
    p = locals().copy()
    del p["reference"]
    ref = _default_reference() if reference is None else reference
    bank_data = ref["banks_sample"]
    banks = bank_data["banks"]
    _validate(p, [b["id"] for b in banks])
    limits = ref["nguong_tham_khao"]
    thresholds = limits["thresholds"]
    assumptions = []

    def record(code, value, group):
        assumptions.append({"code": code, "value": value,
                            "source": "data/nguong_tham_khao.json",
                            "as_of": thresholds[group]["as_of"]})
        return value

    if rate is None:
        rate = record("lai_gia_dinh", thresholds["assumed_rate_after_promo"]["rate_percent"],
                      "assumed_rate_after_promo")
        p["rate"] = rate
    safe = record("nguong_dti_an_toan", thresholds["dti"]["safe_range"]["max_percent"], "dti")
    ceiling = record("nguong_dti_toi_da", thresholds["dti"]["acceptable_range"]["max_percent"], "dti")
    max_ltv = record("nguong_ltv_toi_da", thresholds["ltv"]["standard_secured"]["max_percent"], "ltv")
    rates = [_rate_case("co_so", p, rate)]
    for case in thresholds["stress_test"]["scenarios"]:
        step = case["rate_increase_percent"]
        code = f"lai_tang_{step:g}"
        record(code, step, "stress_test")
        rates.append(_rate_case(code, p, rate + step))

    debt = rates[0]["max_payment"] + existing_monthly_debt
    outflow = None if monthly_expenses is None else debt + monthly_expenses
    residual = monthly_income - outflow if None not in (monthly_income, outflow) else None
    drops = []
    if monthly_income is not None:
        for case in thresholds["income_drop"]["scenarios"]:
            drop = record(case["code"], case["drop_percent"], "income_drop")
            income = round(monthly_income * (100 - drop) / 100)
            drops.append({"code": case["code"], "monthly_income": income,
                          "dti_percent": _dti_percent(debt, income),
                          "residual": income - outflow if outflow is not None else None})

    minimum = None
    floor = thresholds.get("min_residual_income") or {}
    if ((dependents is not None or residual is not None)
            and None not in (floor.get("first_person"), floor.get("each_additional_person"))):
        # Chưa biết số người phụ thuộc thì dùng mức cho một người: mức thấp nhất có thể, nên tiền còn lại
        # dưới mức này là thiếu với mọi hộ.
        minimum = floor["first_person"] + (dependents or 0) * floor["each_additional_person"]
        record("tien_con_lai_toi_thieu", minimum, "min_residual_income")
    maturity = None if age is None else age + years
    exceeded = []
    age_limits = []
    if maturity is not None:
        for bank in banks:
            if preferred_bank is not None and bank["id"] != preferred_bank:
                continue
            limit = bank["eligibility"].get("max_age_at_loan_end")
            if limit is not None:
                age_limits.append(limit)
                if maturity > limit:
                    exceeded.append(bank["id"])
    # Kéo dài thời hạn chỉ tới tuổi cao nhất mà còn ít nhất một ngân hàng (hoặc ngân hàng khách chọn) chấp nhận.
    age_limit = max(age_limits) if age_limits else None

    months = record("so_thang_du_phong", thresholds["emergency_fund"]["recommended_months"],
                    "emergency_fund")
    fund_amount = None if outflow is None else months * outflow
    fund = {"months": months, "amount": fund_amount, "current": emergency_savings,
            "shortfall": None if None in (fund_amount, emergency_savings)
            else max(fund_amount - emergency_savings, 0)}
    debt_end = None
    if existing_debt_months is not None and existing_monthly_debt > 0:
        # Sau khi trả xong nợ hiện có, chỉ còn khoản vay mua nhà (#143, HS-08).
        debt_end = {"months": existing_debt_months,
                    "dti_percent": _dti_percent(rates[0]["max_payment"], monthly_income),
                    "residual_monthly": None if residual is None else residual + existing_monthly_debt}
    capital = None
    if property_value is not None:
        equity = record("von_tu_co_khuyen_nghi", thresholds["equity_ratio"]["recommended_min_percent"],
                        "equity_ratio")
        capital = math.ceil(property_value * equity / 100)
    required = {"min_monthly_income": math.ceil(debt * 100 / safe),
                "min_property_value": math.ceil(amount * 100 / max_ltv),
                "min_own_capital": capital}
    rating, reasons = _rating(p, rates, drops, residual, minimum, exceeded, required,
                              safe, ceiling, max_ltv, fund)
    dates = [limits["updated_at"]]
    if property_value is not None:
        dates.append(ref["chi_phi_mua_nha"]["updated_at"])
    if age is not None or preferred_bank is not None:
        dates.append(bank_data["updated_at"])
    return {
        "input": p, "rating": rating, "reasons": reasons,
        "rate_scenarios": rates, "income_scenarios": drops,
        "residual_monthly": residual, "min_residual": minimum,
        "ltv_percent": round(ltv(amount, property_value) * 100, 2) if property_value else None,
        "age_at_maturity": maturity, "banks_age_exceeded": exceeded,
        "emergency_fund": fund, "existing_debt_end": debt_end,
        "required": required, "upfront_costs": _upfront(property_value, ref["chi_phi_mua_nha"]),
        "alternatives": _alternatives(p, safe, max_ltv, required["min_monthly_income"], age_limit),
        "repayment_schedules": _yearly_schedules(p),
        "missing_fields": [field for field in PROFILE_FIELDS if p[field] is None],
        "assumptions": assumptions, "updated_at": max(dates),
    }
