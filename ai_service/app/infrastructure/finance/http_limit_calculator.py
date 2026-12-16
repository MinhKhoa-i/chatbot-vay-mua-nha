import math
from decimal import Decimal
from typing import Any

import httpx

from app.domain.ports.limit_calculator import LimitCalculationError


class HttpLimitCalculator:
    """Gọi POST /api/limit và /api/interest của backend (docs/api.md mục 3.7, 3.8)."""

    def __init__(self, base_url: str, timeout_seconds: float = 10.0,
                 transport: httpx.AsyncBaseTransport | None = None) -> None:
        if not isinstance(base_url, str) or not base_url.strip():
            raise ValueError("base_url must be a non-empty string")
        if isinstance(timeout_seconds, bool) or not isinstance(timeout_seconds, (int, float)) \
                or not math.isfinite(timeout_seconds) or timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be finite and positive")
        self._base_url = base_url.rstrip("/")
        self._timeout_seconds = float(timeout_seconds)
        self._transport = transport

    async def limit(self, values: dict[str, Any]) -> dict[str, Any]:
        payload = await self._post("/api/limit", values)
        if not isinstance(payload.get("offers"), list) or "desired_ltv_percent" not in payload:
            raise LimitCalculationError("LIMIT_INVALID_RESPONSE", retryable=False)
        return payload

    async def interest(self, values: dict[str, Any]) -> dict[str, Any]:
        payload = await self._post("/api/interest", values)
        amount = payload.get("interest")
        if type(amount) is not int or amount < 0 or payload.get("balance") != values.get("balance"):
            raise LimitCalculationError("LIMIT_INVALID_RESPONSE", retryable=False)
        return payload

    async def _post(self, path: str, values: dict[str, Any]) -> dict[str, Any]:
        try:
            async with httpx.AsyncClient(timeout=self._timeout_seconds, transport=self._transport) as client:
                response = await client.post(self._base_url + path, json=_json(values))
                if response.status_code == 422:
                    raise LimitCalculationError("LIMIT_INVALID_INPUT", retryable=False, invalid_input=True)
                response.raise_for_status()
                payload = response.json()
        except LimitCalculationError:
            raise
        except httpx.TimeoutException as exc:
            raise LimitCalculationError("LIMIT_TIMEOUT") from exc
        except httpx.HTTPStatusError as exc:
            raise LimitCalculationError("LIMIT_HTTP_ERROR", retryable=exc.response.status_code >= 500) from exc
        except httpx.RequestError as exc:
            raise LimitCalculationError("LIMIT_UNAVAILABLE") from exc
        except ValueError as exc:
            raise LimitCalculationError("LIMIT_INVALID_RESPONSE", retryable=False) from exc
        if not isinstance(payload, dict):
            raise LimitCalculationError("LIMIT_INVALID_RESPONSE", retryable=False)
        return payload


def _json(value: Any) -> Any:
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, dict):
        return {key: _json(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json(item) for item in value]
    return value
