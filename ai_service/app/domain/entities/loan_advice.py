from dataclasses import dataclass
from decimal import Decimal
from typing import Any

from app.domain.entities.advice_profile import _BANK_ID_PATTERN, INCOME_TYPES, _check_int
from app.domain.entities.loan_estimate import ANNUITY, REPAYMENT_METHODS, _finite_decimal, _is_int

ADVICE_RATINGS = ("an_toan", "can_can_nhac", "rui_ro_cao", "chua_du_thong_tin")


@dataclass(frozen=True, slots=True)
class LoanAdviceInput:
    """Request for backend POST /api/advise (docs/api.md mục 3.6).

    `rate` là lãi sau ưu đãi; None thì backend dùng lãi giả định trong nguong_tham_khao.json.
    """

    amount: int
    years: int
    method: str | None = ANNUITY
    rate: Decimal | None = None
    promo_rate: Decimal | None = None
    promo_duration_months: int | None = 0
    monthly_income: int | None = None
    existing_monthly_debt: int | None = 0
    monthly_expenses: int | None = None
    dependents: int | None = None
    property_value: int | None = None
    own_capital: int | None = None
    age: int | None = None
    income_type: str | None = None
    preferred_bank: str | None = None
    emergency_savings: int | None = None
    existing_debt_months: int | None = None

    def __post_init__(self) -> None:
        # AdviceProfile (#111) để 3 trường này là None khi khách chưa nói: đổi về mặc định của mục 3.6
        if self.method is None:
            object.__setattr__(self, "method", ANNUITY)
        if self.promo_duration_months is None:
            object.__setattr__(self, "promo_duration_months", 0)
        if self.existing_monthly_debt is None:
            object.__setattr__(self, "existing_monthly_debt", 0)
        if not _is_int(self.amount) or self.amount <= 0:
            raise ValueError("amount must be a positive integer")
        if not _is_int(self.years) or not 1 <= self.years <= 35:
            raise ValueError("years must be an integer from 1 through 35")
        if self.method not in REPAYMENT_METHODS:
            raise ValueError("method must be annuity or reducing_balance")
        if self.rate is not None:
            rate = _finite_decimal(self.rate, "rate")
            if rate < 0:
                raise ValueError("rate must be non-negative")
            object.__setattr__(self, "rate", rate)
        if not _is_int(self.promo_duration_months) or not 0 <= self.promo_duration_months <= self.years * 12:
            raise ValueError("promo_duration_months must be an integer from 0 through the loan term")
        if self.promo_rate is None:
            if self.promo_duration_months:
                raise ValueError("promo_duration_months requires promo_rate")
        else:
            promo_rate = _finite_decimal(self.promo_rate, "promo_rate")
            if promo_rate < 0:
                raise ValueError("promo_rate must be non-negative")
            if not self.promo_duration_months:
                raise ValueError("promo_rate requires promo_duration_months")
            object.__setattr__(self, "promo_rate", promo_rate)
        # Cùng quy tắc với AdviceProfile (advice_profile.py)
        _check_int(self.monthly_income, "monthly_income", min_value=1)
        if not _is_int(self.existing_monthly_debt) or self.existing_monthly_debt < 0:
            raise ValueError("existing_monthly_debt must be a non-negative integer")
        _check_int(self.monthly_expenses, "monthly_expenses", min_value=0)
        _check_int(self.dependents, "dependents", min_value=0, max_value=20)
        _check_int(self.property_value, "property_value", min_value=1)
        _check_int(self.own_capital, "own_capital", min_value=0)
        _check_int(self.age, "age", min_value=18, max_value=80)
        _check_int(self.emergency_savings, "emergency_savings", min_value=0)
        _check_int(self.existing_debt_months, "existing_debt_months", min_value=1, max_value=420)
        if self.income_type is not None and self.income_type not in INCOME_TYPES:
            raise ValueError("income_type must be luong_on_dinh, kinh_doanh or khong_deu")
        bank = self.preferred_bank
        if bank is not None and (not isinstance(bank, str) or not _BANK_ID_PATTERN.fullmatch(bank)):
            raise ValueError("preferred_bank must be a lowercase bank id slug")

@dataclass(frozen=True, slots=True)
class LoanAdviceResult:
    """Response of POST /api/advise: nguyên `payload` + vài trường hay dùng."""

    payload: dict[str, Any]
    rating: str
    reasons: tuple[str, ...]
    missing_fields: tuple[str, ...]
    updated_at: str

    def __post_init__(self) -> None:
        if not isinstance(self.payload, dict):
            raise TypeError("payload must be a dict")
        if self.rating not in ADVICE_RATINGS:
            raise ValueError("rating must be one of " + ", ".join(ADVICE_RATINGS))
        for name in ("reasons", "missing_fields"):
            value = getattr(self, name)
            if not isinstance(value, tuple) or not all(isinstance(item, str) for item in value):
                raise ValueError(f"{name} must be a tuple of strings")
        if not isinstance(self.updated_at, str) or not self.updated_at.strip():
            raise ValueError("updated_at must be a non-empty string")
