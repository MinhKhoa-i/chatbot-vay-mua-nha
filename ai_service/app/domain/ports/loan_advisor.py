from typing import Protocol

from app.domain.entities.loan_advice import LoanAdviceInput, LoanAdviceResult
from app.domain.errors import ChatError


class LoanAdviceError(ChatError):
    """Sanitized failure while requesting loan advice from backend /api/advise."""

    def __init__(self, code: str = "LOAN_ADVICE_UNAVAILABLE", *, retryable: bool = True) -> None:
        super().__init__(code, stage="advice", retryable=retryable)


class LoanAdvisor(Protocol):
    async def advise(self, request: LoanAdviceInput) -> LoanAdviceResult: ...
