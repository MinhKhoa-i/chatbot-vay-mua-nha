from typing import Protocol

from app.domain.entities.loan_limit import LimitExtraction
from app.domain.errors import ChatError


class LimitExtractionError(ChatError):
    def __init__(self, code: str = "LIMIT_EXTRACTION_UNAVAILABLE", *, retryable: bool = True) -> None:
        super().__init__(code, stage="limit", retryable=retryable)


class LimitExtractor(Protocol):
    async def extract(
        self, text: str, *, history: tuple[tuple[str, str], ...] = (),
    ) -> LimitExtraction: ...
