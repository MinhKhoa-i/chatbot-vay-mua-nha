from typing import Protocol

from app.domain.entities.knowledge_evidence import GroundedContext


class KnowledgeRetriever(Protocol):
    """Read-only knowledge search, independent of storage and embedding providers."""

    async def retrieve(
        self, text: str, *, bank_codes: tuple[str, ...] | None = None,
    ) -> GroundedContext:
        """bank_codes=None giữ hành vi cũ; có giá trị thì chỉ trích tài liệu của các ngân hàng đó
        và tài liệu không gắn ngân hàng."""
        ...
