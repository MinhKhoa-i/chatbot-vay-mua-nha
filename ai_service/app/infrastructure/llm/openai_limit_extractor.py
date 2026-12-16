import json
from decimal import Decimal
from time import perf_counter
from typing import Any

from openai import APIError, AsyncOpenAI

from app.domain.entities.loan_limit import CAP_BASES, LimitExtraction
from app.domain.ports.limit_extractor import LimitExtractionError
from app.domain.ports.prompt_catalog import PromptCatalog, PromptName
from app.infrastructure.llm.provider_errors import translate_provider_error
from app.infrastructure.llm.usage_logging import log_usage

LIMIT_MAX_TOKENS = 800
_MONEY = ("desired_amount", "purchase_price", "own_capital", "monthly_income", "existing_monthly_debt", "balance")


class OpenAILimitExtractor:
    """Trích dữ kiện cho phép tính hạn mức hoặc lãi theo ngày; không giữ trạng thái giữa các lượt."""

    def __init__(
        self, *, base_url: str, api_key: str, model: str, prompts: PromptCatalog,
        timeout_seconds: float = 10.0,
    ) -> None:
        self._base_url = base_url
        self._api_key = api_key
        self._model = model
        self._prompts = prompts
        self._timeout = timeout_seconds

    async def extract(
        self, text: str, *, history: tuple[tuple[str, str], ...] = (),
    ) -> LimitExtraction:
        if not self._base_url or not self._api_key or not self._model:
            raise LimitExtractionError("LIMIT_EXTRACTION_NOT_CONFIGURED", retryable=False)
        instruction = self._prompts.get(PromptName.LIMIT_EXTRACTION)
        payload = {
            "history": [{"role": role, "content": content[:1_000]} for role, content in history[-6:]],
            "message": text,
        }
        started_at = perf_counter()
        response = None
        try:
            async with AsyncOpenAI(
                base_url=self._base_url, api_key=self._api_key, timeout=self._timeout, max_retries=0,
            ) as client:
                response = await client.chat.completions.create(
                    model=self._model, stream=False, response_format={"type": "json_object"},
                    messages=[
                        {"role": "system", "content": instruction},
                        {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
                    ],
                    max_tokens=LIMIT_MAX_TOKENS,
                )
        except APIError as exc:
            error = translate_provider_error(exc)
            raise LimitExtractionError(error.code, retryable=error.retryable) from exc
        finally:
            usage = response.usage if response is not None else None
            log_usage(
                task="limit_extraction", model=self._model, started_at=started_at, usage=usage,
                status="success" if usage is not None else "error_or_unknown_usage",
            )
        if response is None or not response.choices or response.choices[0].finish_reason != "stop":
            raise LimitExtractionError("LIMIT_EXTRACTION_INVALID_RESPONSE")
        return self._parse(response.choices[0].message.content)

    @classmethod
    def _parse(cls, content: str | None) -> LimitExtraction:
        try:
            payload = json.loads(content, parse_float=Decimal) if content else None
            if not isinstance(payload, dict) or set(payload) != {"kind", "values"}:
                raise ValueError("Invalid extraction object")
            if not isinstance(payload["values"], dict):
                raise ValueError("Invalid values")
            values = {key: value for key, value in payload["values"].items() if value is not None}
            if payload["kind"] == "unrelated":
                values = {}
            for name in _MONEY:
                if name in values:
                    values[name] = _integer(values[name], 0 if name in ("own_capital", "existing_monthly_debt") else 1)
            if "years" in values:
                values["years"] = _integer(values["years"], 1, 35)
            if "days" in values:
                values["days"] = _integer(values["days"], 1, 366)
            if "day_basis" in values and values["day_basis"] not in (360, 365):
                raise ValueError("Invalid day_basis")
            if "method" in values and values["method"] not in ("annuity", "reducing_balance"):
                raise ValueError("Invalid method")
            for name in ("max_dti_percent", "rate"):
                if name in values:
                    values[name] = _percent(values[name])
            if "rates" in values:
                values["rates"] = [_percent(rate) for rate in _items(values["rates"], 4)]
            if "offers" in values:
                values["offers"] = [cls._offer(offer) for offer in _items(values["offers"], 5)]
            return LimitExtraction(payload["kind"], values)
        except (ValueError, TypeError, KeyError, ArithmeticError) as exc:
            raise LimitExtractionError("LIMIT_EXTRACTION_INVALID_RESPONSE") from exc

    @staticmethod
    def _offer(offer: Any) -> dict[str, Any]:
        name = offer.get("name")
        if name is not None and (not isinstance(name, str) or len(name) > 60):
            raise ValueError("Invalid offer name")
        caps = []
        for cap in _items(offer["caps"], 4):
            if cap["basis"] not in CAP_BASES:
                raise ValueError("Invalid cap basis")
            caps.append({"basis": cap["basis"], "value": _integer(cap["value"], 1),
                         "percent": _percent(cap["percent"])})
        if not caps:
            raise ValueError("Offer needs a cap")
        return {"name": name, "caps": caps}


def _items(value: Any, maximum: int) -> list:
    if not isinstance(value, list) or len(value) > maximum:
        raise ValueError("Invalid list")
    return value


def _number(value: Any) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (int, Decimal)):
        raise ValueError("Value must be numeric")
    return Decimal(value)


def _integer(value: Any, minimum: int, maximum: int | None = None) -> int:
    number = _number(value)
    if number != number.to_integral_value() or number < minimum or (maximum is not None and number > maximum):
        raise ValueError("Integer out of range")
    return int(number)


def _percent(value: Any) -> Decimal:
    number = _number(value)
    if not 0 <= number <= 100:
        raise ValueError("Percent out of range")
    return number
