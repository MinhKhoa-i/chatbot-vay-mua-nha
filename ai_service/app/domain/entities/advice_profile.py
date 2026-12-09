import re
from dataclasses import dataclass, replace
from decimal import Decimal
from typing import Literal

from app.domain.entities.estimate_session import _check_rate, _is_int
from app.domain.entities.loan_estimate import REPAYMENT_METHODS

AdviceAction = Literal["update", "cancel", "unrelated"]
AdviceStatus = Literal["idle", "collecting", "advised"]
INCOME_TYPES = frozenset({"luong_on_dinh", "kinh_doanh", "khong_deu"})
ADVICE_FIELDS = frozenset({
    "amount", "years", "method", "rate", "promo_rate", "promo_duration_months",
    "monthly_income", "monthly_expenses", "property_value", "own_capital",
    "existing_monthly_debt", "dependents", "age", "income_type", "preferred_bank",
})
MAX_VND_AMOUNT = 10**15
MAX_RATE_PERCENT = Decimal("100")
MAX_PROMO_MONTHS = 420
_BANK_ID_PATTERN = re.compile(r"^[a-z0-9_-]{1,32}$")
_PROFILE_QUESTION_ORDER = (
    "monthly_expenses", "dependents", "property_value", "own_capital", "age", "income_type",
)


def _check_int(value, name: str, *, min_value: int, max_value: int | None = None) -> None:
    if value is None:
        return
    if not _is_int(value) or value < min_value or (max_value is not None and value > max_value):
        bound = f"from {min_value} through {max_value}" if max_value is not None else f">= {min_value}"
        raise ValueError(f"{name} must be an integer {bound}")


def _check_bounded_rate(value, name: str) -> None:
    _check_rate(value, name)
    if value is not None:
        number = value if isinstance(value, Decimal) else Decimal(str(value))
        if number > MAX_RATE_PERCENT:
            raise ValueError(f"{name} must be <= {MAX_RATE_PERCENT}")


@dataclass(frozen=True, slots=True)
class AdviceProfile:
    """Loan advice profile collected across chat turns."""

    amount: int | None = None
    years: int | None = None
    method: str | None = None
    rate: Decimal | None = None
    promo_rate: Decimal | None = None
    promo_duration_months: int | None = None
    monthly_income: int | None = None
    monthly_expenses: int | None = None
    property_value: int | None = None
    own_capital: int | None = None
    existing_monthly_debt: int | None = None
    dependents: int | None = None
    age: int | None = None
    income_type: str | None = None
    preferred_bank: str | None = None
    status: AdviceStatus = "idle"

    def __post_init__(self) -> None:
        _check_int(self.amount, "amount", min_value=1, max_value=MAX_VND_AMOUNT)
        _check_int(self.years, "years", min_value=1, max_value=35)
        if self.method is not None and self.method not in REPAYMENT_METHODS:
            raise ValueError("method must be annuity or reducing_balance")
        _check_bounded_rate(self.rate, "rate")
        _check_bounded_rate(self.promo_rate, "promo_rate")
        _check_int(self.promo_duration_months, "promo_duration_months", min_value=0, max_value=MAX_PROMO_MONTHS)
        if self.promo_duration_months == 0 and self.promo_rate is not None:
            raise ValueError("promo_rate requires promo_duration_months")
        if self.years is not None and self.promo_duration_months is not None and (
            self.promo_duration_months > self.years * 12
        ):
            raise ValueError("promo_duration_months must not exceed the loan term")
        _check_int(self.monthly_income, "monthly_income", min_value=1, max_value=MAX_VND_AMOUNT)
        _check_int(self.monthly_expenses, "monthly_expenses", min_value=0, max_value=MAX_VND_AMOUNT)
        _check_int(self.property_value, "property_value", min_value=1, max_value=MAX_VND_AMOUNT)
        _check_int(self.own_capital, "own_capital", min_value=0, max_value=MAX_VND_AMOUNT)
        _check_int(self.existing_monthly_debt, "existing_monthly_debt", min_value=0, max_value=MAX_VND_AMOUNT)
        _check_int(self.dependents, "dependents", min_value=0, max_value=20)
        _check_int(self.age, "age", min_value=18, max_value=80)
        if self.income_type is not None and self.income_type not in INCOME_TYPES:
            raise ValueError("income_type must be luong_on_dinh, kinh_doanh, or khong_deu")
        if self.preferred_bank is not None and (
            not isinstance(self.preferred_bank, str) or not _BANK_ID_PATTERN.fullmatch(self.preferred_bank)
        ):
            raise ValueError("preferred_bank must be a lowercase bank id slug")
        if self.status not in {"idle", "collecting", "advised"}:
            raise ValueError("Invalid advice status")
        if self.status == "advised" and not self.ready:
            raise ValueError("Advice profile requires amount and years when advised")

    @property
    def active(self) -> bool:
        return self.status == "collecting"

    @property
    def ready(self) -> bool:
        return self.amount is not None and self.years is not None

    def updated(self, updates: dict) -> "AdviceProfile":
        if not set(updates) <= ADVICE_FIELDS:
            raise ValueError("Unknown advice field")
        values = dict(updates)
        if values.get("promo_duration_months") == 0 and "promo_rate" not in values:
            values["promo_rate"] = None
        elif (
            "promo_rate" in values
            and "promo_duration_months" not in values
            and self.promo_duration_months == 0
        ):
            values["promo_duration_months"] = None
        return replace(self, **values, status="collecting")

    def next_questions(self) -> tuple[str, ...]:
        if not self.ready:
            return tuple(name for name in ("amount", "years") if getattr(self, name) is None)
        if self.monthly_income is None:
            return ("monthly_income",)
        return tuple(
            name for name in _PROFILE_QUESTION_ORDER if getattr(self, name) is None
        )[:2]


@dataclass(frozen=True, slots=True)
class AdviceExtraction:
    action: AdviceAction
    updates: dict

    def __post_init__(self) -> None:
        if self.action not in {"update", "cancel", "unrelated"}:
            raise ValueError("Unknown advice extraction action")
        if self.action != "update" and self.updates:
            raise ValueError("Only update actions may modify advice fields")
        if any(value is None for value in self.updates.values()):
            raise ValueError("Advice updates must contain explicit values")
        AdviceProfile().updated(self.updates)
