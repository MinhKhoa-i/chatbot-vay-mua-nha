from typing import Any, Protocol

from app.domain.errors import ChatError


class LimitCalculationError(ChatError):
    """Lỗi khi nhờ backend tính hạn mức hoặc lãi theo ngày; `invalid_input` là backend từ chối dữ kiện."""

    def __init__(self, code: str = "LIMIT_UNAVAILABLE", *, retryable: bool = True,
                 invalid_input: bool = False) -> None:
        super().__init__(code, stage="limit", retryable=retryable)
        self.invalid_input = invalid_input


class LimitCalculator(Protocol):
    async def limit(self, values: dict[str, Any]) -> dict[str, Any]: ...

    async def interest(self, values: dict[str, Any]) -> dict[str, Any]: ...
