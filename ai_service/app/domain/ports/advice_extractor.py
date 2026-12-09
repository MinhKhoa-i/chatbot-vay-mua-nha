from typing import Protocol

from app.domain.entities.advice_profile import AdviceExtraction, AdviceProfile
from app.domain.errors import ChatError


class AdviceExtractionError(ChatError):
    def __init__(self, code: str = "ADVICE_EXTRACTION_UNAVAILABLE", *, retryable: bool = True) -> None:
        super().__init__(code, stage="advice_extraction", retryable=retryable)


class AdviceExtractor(Protocol):
    async def extract(
        self,
        text: str,
        profile: AdviceProfile,
        *,
        history: tuple[tuple[str, str], ...] = (),
    ) -> AdviceExtraction: ...
