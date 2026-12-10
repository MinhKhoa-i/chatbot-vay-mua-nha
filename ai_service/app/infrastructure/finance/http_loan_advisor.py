import math
from dataclasses import fields
from decimal import Decimal
from typing import Any

import httpx

from app.domain.entities.loan_advice import ADVICE_RATINGS, LoanAdviceInput, LoanAdviceResult
from app.domain.ports.loan_advisor import LoanAdviceError


class HttpLoanAdvisor:
    """Gọi POST {base_url}/api/advise của backend (docs/api.md mục 3.6), chép mẫu HttpLoanCalculator."""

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

    async def advise(self, request: LoanAdviceInput) -> LoanAdviceResult:
        if not isinstance(request, LoanAdviceInput):
            raise TypeError("request must be a LoanAdviceInput")
        url = f"{self._base_url}/api/advise"
        try:
            async with httpx.AsyncClient(timeout=self._timeout_seconds, transport=self._transport) as client:
                response = await client.post(url, json=self._body(request))
                response.raise_for_status()
                payload = response.json()
            return self._parse_response(payload, request)
        except httpx.TimeoutException as exc:
            raise LoanAdviceError("LOAN_ADVICE_TIMEOUT") from exc
        except httpx.HTTPStatusError as exc:
            raise LoanAdviceError("LOAN_ADVICE_HTTP_ERROR", retryable=False) from exc
        except httpx.RequestError as exc:
            raise LoanAdviceError("LOAN_ADVICE_UNAVAILABLE") from exc
        except (ValueError, TypeError, ArithmeticError, OverflowError) as exc:
            raise LoanAdviceError("LOAN_ADVICE_INVALID_RESPONSE", retryable=False) from exc

    @staticmethod
    def _body(request: LoanAdviceInput) -> dict[str, Any]:
        """Chỉ gửi trường có giá trị (bỏ None); Decimal đổi sang float cho JSON."""
        body = {}
        for field in fields(request):
            value = getattr(request, field.name)
            if value is None:
                continue
            body[field.name] = float(value) if isinstance(value, Decimal) else value
        return body

    @staticmethod
    def _parse_response(payload: Any, request: LoanAdviceInput) -> LoanAdviceResult:
        if not isinstance(payload, dict):
            raise ValueError("response must be an object")
        echoed = payload.get("input")
        if not isinstance(echoed, dict):
            raise ValueError("response input must be an object")
        for name in ("amount", "years"):
            value = echoed.get(name)
            if isinstance(value, bool) or value != getattr(request, name):
                raise ValueError("response does not match request")
        rating = payload.get("rating")
        if rating not in ADVICE_RATINGS:
            raise ValueError("unexpected rating")
        if not isinstance(payload.get("rate_scenarios"), list):
            raise ValueError("rate_scenarios must be a list")
        reasons = payload.get("reasons", [])
        missing = payload.get("missing_fields", [])
        if not isinstance(reasons, list) or not isinstance(missing, list):
            raise ValueError("reasons and missing_fields must be lists")
        return LoanAdviceResult(
            payload=payload,
            rating=rating,
            reasons=tuple(reasons),
            missing_fields=tuple(missing),
            updated_at=payload.get("updated_at"),
        )
