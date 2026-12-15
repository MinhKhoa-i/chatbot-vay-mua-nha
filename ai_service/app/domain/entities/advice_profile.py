import re
from dataclasses import dataclass, replace
from decimal import Decimal
from typing import Literal

from app.domain.entities.estimate_session import _check_rate, _is_int
from app.domain.entities.loan_estimate import REPAYMENT_METHODS

AdviceAction = Literal["update", "cancel", "unrelated", "what_if", "accept_what_if"]
AdviceStatus = Literal["idle", "collecting", "advised"]
INCOME_TYPES = frozenset({"luong_on_dinh", "kinh_doanh", "khong_deu"})
ADVICE_FIELDS = frozenset({
    "amount", "years", "method", "rate", "promo_rate", "promo_duration_months",
    "monthly_income", "monthly_expenses", "property_value", "own_capital",
    "existing_monthly_debt", "dependents", "age", "income_type", "preferred_bank",
    "emergency_savings", "existing_debt_months",
})
# Phương án "nếu… thì sao" (#114): khóa *_delta -> trường được cộng thêm (số âm là giảm); code cộng, LLM chỉ trích.
WHAT_IF_DELTA_FIELDS = {
    "amount_delta": "amount",
    "years_delta": "years",
    "monthly_income_delta": "monthly_income",
    "monthly_expenses_delta": "monthly_expenses",
    "existing_monthly_debt_delta": "existing_monthly_debt",
    "own_capital_delta": "own_capital",
}
WHAT_IF_KEYS = ADVICE_FIELDS | frozenset(WHAT_IF_DELTA_FIELDS)
MAX_VND_AMOUNT = 10**15
MAX_REQUESTED_SCENARIOS = 3
MAX_RATE_PERCENT = Decimal("100")
MAX_PROMO_MONTHS = 420
MAX_DEBT_MONTHS = 420
_BANK_ID_PATTERN = re.compile(r"^[a-z0-9_-]{1,32}$")
# Sau thu nhập: chi tiêu, rồi vốn tự có và tuổi (#143, HS-03), cuối cùng là tiền dự phòng còn lại (HS-01).
_PROFILE_QUESTION_ORDER = (
    "monthly_expenses", "own_capital", "age", "property_value", "dependents", "income_type",
    "emergency_savings",
)


def _check_int(value, name: str, *, min_value: int, max_value: int | None = None) -> None:
    if value is None:
        return
    if not _is_int(value) or value < min_value or (max_value is not None and value > max_value):
        bound = f"from {min_value} through {max_value}" if max_value is not None else f">= {min_value}"
        raise ValueError(f"{name} must be an integer {bound}")


def _check_what_if_changes(changes) -> None:
    if not isinstance(changes, dict) or not changes:
        raise ValueError("What-if changes must be a non-empty object")
    if not set(changes) <= WHAT_IF_KEYS:
        raise ValueError("Unknown what-if field")
    if any(value is None for value in changes.values()):
        raise ValueError("What-if changes must contain explicit values")
    for key in WHAT_IF_DELTA_FIELDS:
        if key in changes and (not _is_int(changes[key]) or abs(changes[key]) > MAX_VND_AMOUNT):
            raise ValueError(f"{key} must be an integer")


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
    # Tiền dự phòng còn lại sau khi mua nhà và số tháng còn lại của nợ đang trả (#143, HS-01, HS-08).
    emergency_savings: int | None = None
    existing_debt_months: int | None = None
    # Thay đổi của phương án what-if gần nhất, chờ khách nói "lấy phương án này" (#114). Không gửi backend.
    # Chỉ có khi hồ sơ đã được đánh giá (đủ số tiền, thời hạn và không ở trạng thái idle).
    pending_what_if: dict | None = None
    # Phương án what-if hỏi ngay trước `pending_what_if` mà đổi trường khác, để khách nói "kết hợp cả hai" (#143, HS-06).
    earlier_what_if: dict | None = None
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
        _check_int(self.emergency_savings, "emergency_savings", min_value=0, max_value=MAX_VND_AMOUNT)
        _check_int(self.existing_debt_months, "existing_debt_months", min_value=1, max_value=MAX_DEBT_MONTHS)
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
        if self.pending_what_if is not None:
            _check_what_if_changes(self.pending_what_if)
            if self.status == "idle" or not self.ready:
                raise ValueError("pending_what_if requires an assessed profile")
        if self.earlier_what_if is not None:
            _check_what_if_changes(self.earlier_what_if)
            if self.pending_what_if is None:
                raise ValueError("earlier_what_if requires pending_what_if")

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
        return replace(self, **values, pending_what_if=None, earlier_what_if=None, status="collecting")

    def assessment_values(self) -> dict:
        """Các trường hồ sơ gửi /api/advise (bỏ trạng thái và phương án what-if đang chờ)."""
        return {name: getattr(self, name) for name in sorted(ADVICE_FIELDS)}

    def next_questions(self) -> tuple[str, ...]:
        if not self.ready:
            # Hỏi luôn thu nhập cùng số tiền/thời hạn còn thiếu để không phải hỏi thêm một lượt (#143, HS-03).
            return tuple(
                name for name in ("amount", "years", "monthly_income") if getattr(self, name) is None
            )
        if self.monthly_income is None:
            return ("monthly_income",)
        order = list(_PROFILE_QUESTION_ORDER)
        if self.existing_monthly_debt and self.existing_debt_months is None:
            # Đang có nợ khác: hỏi còn bao lâu thì trả xong ngay sau chi tiêu (#143, HS-08).
            order.insert(1, "existing_debt_months")
        return tuple(name for name in order if getattr(self, name) is None)[:2]


@dataclass(frozen=True, slots=True)
class AdviceExtraction:
    action: AdviceAction
    updates: dict
    # Kịch bản khách nhờ thử ngay trong câu tư vấn ("tính thêm lãi 12%", "nếu chỉ vay 1,2 tỷ"), cùng dạng
    # thay đổi với what_if; chỉ đi kèm action update (#118).
    scenarios: tuple = ()

    def __post_init__(self) -> None:
        if self.action not in {"update", "cancel", "unrelated", "what_if", "accept_what_if"}:
            raise ValueError("Unknown advice extraction action")
        if not isinstance(self.scenarios, tuple) or len(self.scenarios) > MAX_REQUESTED_SCENARIOS:
            raise ValueError("Too many requested scenarios")
        if self.scenarios and self.action != "update":
            raise ValueError("Only update actions may carry requested scenarios")
        for changes in self.scenarios:
            _check_what_if_changes(changes)
        if self.action == "what_if":
            _check_what_if_changes(self.updates)
            return
        if self.action != "update" and self.updates:
            raise ValueError("Only update and what_if actions may carry changes")
        if any(value is None for value in self.updates.values()):
            raise ValueError("Advice updates must contain explicit values")
        AdviceProfile().updated(self.updates)
