from dataclasses import dataclass
from datetime import date
from uuid import UUID


@dataclass(frozen=True, slots=True)
class KnowledgeEvidence:
    """A chunk from an approved, currently effective source."""

    chunk_id: UUID
    document_id: UUID
    title: str
    source_url: str | None
    body: str
    score: float
    bank_code: str | None = None
    product_type: str | None = None
    effective_from: date | None = None
    effective_to: date | None = None


@dataclass(frozen=True, slots=True)
class KnowledgeSearchQuery:
    text: str
    embedding: tuple[float, ...]
    limit: int = 5
    min_score: float = 0.15
    # None: không lọc. Có giá trị: chỉ lấy tài liệu của các ngân hàng này và tài liệu chung
    # (bank_code IS NULL như FAQ, quy trình vay, chi phí). Tuple rỗng: chỉ tài liệu chung.
    bank_codes: tuple[str, ...] | None = None

    def __post_init__(self) -> None:
        if self.bank_codes is not None and (
            not isinstance(self.bank_codes, tuple)
            or not all(isinstance(code, str) and code.strip() for code in self.bank_codes)
        ):
            raise ValueError("bank_codes must be a tuple of non-empty strings or None")


@dataclass(frozen=True, slots=True)
class GroundedContext:
    evidence: tuple[KnowledgeEvidence, ...]
    prompt_context: str
    citations: tuple[str, ...]
