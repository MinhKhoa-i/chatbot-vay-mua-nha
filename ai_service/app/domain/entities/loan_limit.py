from dataclasses import dataclass, field
from typing import Any

LIMIT_KINDS = frozenset({"limit", "interest", "unrelated"})
CAP_BASES = frozenset({"purchase_price", "appraised_value"})
LIMIT_FIELDS = frozenset({
    "offers", "desired_amount", "purchase_price", "own_capital", "monthly_income",
    "existing_monthly_debt", "max_dti_percent", "years", "method", "rates",
})
INTEREST_FIELDS = frozenset({"balance", "rate", "days", "day_basis"})


@dataclass(frozen=True, slots=True)
class LimitExtraction:
    """Dữ kiện khách nêu cho phép tính hạn mức (limit) hoặc tiền lãi một kỳ theo số ngày (interest)."""

    kind: str
    values: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.kind not in LIMIT_KINDS:
            raise ValueError("Unknown limit kind")
        allowed = {"limit": LIMIT_FIELDS, "interest": INTEREST_FIELDS}.get(self.kind, frozenset())
        if not set(self.values) <= allowed:
            raise ValueError("Unknown limit field")
