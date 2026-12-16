"""Hạn mức vay theo các giới hạn khách đưa ra và tiền lãi của một kỳ theo số ngày (docs/api.md mục 3.7, 3.8).

Mọi tỷ lệ (% giá trị tài sản, % thu nhập) lấy từ câu hỏi của khách. Module này không tự thêm ngưỡng nào,
nên kết quả chỉ đúng theo giả định khách nêu, không phải hạn mức ngân hàng duyệt.
"""

from .calculator import ANNUITY, max_loan


def period_interest(balance, annual_rate, days, day_basis=365):
    """Tiền lãi một kỳ = dư nợ × lãi năm (%) / 100 × số ngày / số ngày của năm, làm tròn đồng."""
    if balance <= 0:
        raise ValueError("Dư nợ phải lớn hơn 0")
    if annual_rate < 0:
        raise ValueError("Lãi suất không được âm")
    if not 1 <= days <= 366:
        raise ValueError("Số ngày của kỳ phải từ 1 đến 366")
    if day_basis not in (360, 365):
        raise ValueError("Số ngày của năm phải là 360 hoặc 365")
    return round(balance * annual_rate / 100 * days / day_basis)


def _asset_limit(caps):
    """Áp từng giới hạn (giá trị × %), hạn mức theo tài sản là mức nhỏ nhất."""
    rows = [{**cap, "amount": round(cap["value"] * cap["percent"] / 100)} for cap in caps]
    return rows, min((row["amount"] for row in rows), default=None)


def loan_limits(offers=(), desired_amount=None, purchase_price=None, own_capital=None,
                monthly_income=None, existing_monthly_debt=0, max_dti_percent=None,
                years=None, method=ANNUITY, rates=()):
    """Tính hạn mức theo tài sản của từng đề nghị và hạn mức theo thu nhập ở từng mức lãi.

    offers: danh sách {"name", "caps": [{"basis", "value", "percent"}]}.
    Phần theo thu nhập chỉ tính khi có đủ thu nhập, tỷ lệ trả nợ tối đa, thời hạn và ít nhất một mức lãi.
    """
    income_rows, capacity = [], None
    if monthly_income is not None and max_dti_percent is not None:
        capacity = max(round(monthly_income * max_dti_percent / 100) - existing_monthly_debt, 0)
        if years is not None:
            for rate in rates:
                # Giá trị tài sản rất lớn để chỉ còn giới hạn theo thu nhập.
                limit = max_loan(10 ** 18, monthly_income, years * 12, rate, method,
                                 existing_monthly_debt=existing_monthly_debt,
                                 max_dti=max_dti_percent / 100)
                income_rows.append({"rate": rate, "amount": limit["by_dti"]})

    results = []
    for offer in offers or ([{"name": None, "caps": []}] if income_rows else []):
        caps, by_asset = _asset_limit(offer["caps"])
        by_rate = [{"rate": row["rate"], "by_income": row["amount"],
                    "max_loan": row["amount"] if by_asset is None else min(by_asset, row["amount"]),
                    "limited_by": "income" if by_asset is None or row["amount"] < by_asset else "asset"}
                   for row in income_rows]
        # Nhiều mức lãi thì lấy mức thấp nhất (thận trọng) để so với nhu cầu vay và giá mua.
        limit = min([row["max_loan"] for row in by_rate] or [by_asset])
        available = limit if desired_amount is None else min(limit, desired_amount)
        cash_needed = None if purchase_price is None else max(purchase_price - available, 0)
        results.append({
            "name": offer["name"], "caps": caps, "by_asset": by_asset, "by_rate": by_rate,
            "max_loan": limit,
            "over_desired": None if desired_amount is None else max(desired_amount - limit, 0),
            "cash_needed": cash_needed,
            "cash_shortfall": None if None in (cash_needed, own_capital) else max(cash_needed - own_capital, 0),
        })

    best = None
    if len(results) > 1:
        ordered = sorted(results, key=lambda row: row["max_loan"], reverse=True)
        if ordered[0]["max_loan"] > ordered[1]["max_loan"]:
            best = {"name": ordered[0]["name"],
                    "difference": ordered[0]["max_loan"] - ordered[1]["max_loan"]}
    ltv = None
    if desired_amount is not None and purchase_price:
        ltv = round(desired_amount / purchase_price * 100, 2)
    return {"offers": results, "best": best, "payment_capacity": capacity, "desired_ltv_percent": ltv}
