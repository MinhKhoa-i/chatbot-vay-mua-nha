import json
from dataclasses import asdict
from decimal import Decimal
from time import perf_counter

from openai import APIError, AsyncOpenAI

from app.domain.entities.advice_profile import (
    ADVICE_FIELDS,
    MAX_REQUESTED_SCENARIOS,
    MAX_VND_AMOUNT,
    WHAT_IF_DELTA_FIELDS,
    WHAT_IF_KEYS,
    AdviceExtraction,
    AdviceProfile,
)
from app.domain.ports.advice_extractor import AdviceExtractionError
from app.domain.ports.prompt_catalog import PromptCatalog, PromptName
from app.infrastructure.llm.provider_errors import translate_provider_error
from app.infrastructure.llm.usage_logging import log_usage

ADVICE_MAX_TOKENS = 512
_INT_FIELDS = frozenset({
    "amount", "years", "promo_duration_months", "monthly_income", "monthly_expenses",
    "property_value", "own_capital", "existing_monthly_debt", "dependents", "age",
})


def _normalize_changes(item) -> dict:
    """Một kịch bản khách nhờ thử: cùng khóa và kiểu như what_if (số nguyên VND/năm, lãi là Decimal)."""
    if not isinstance(item, dict) or not item or not set(item) <= WHAT_IF_KEYS:
        raise ValueError("Invalid requested scenario")
    changes = {}
    for name, value in item.items():
        if value is None or isinstance(value, bool):
            raise ValueError("Invalid requested scenario value")
        if name in _INT_FIELDS or name in WHAT_IF_DELTA_FIELDS:
            number = Decimal(str(value))
            if not number.is_finite() or abs(number) > MAX_VND_AMOUNT or number != number.to_integral_value():
                raise ValueError(f"Invalid integer field: {name}")
            value = int(number)
        elif name in ("rate", "promo_rate"):
            if isinstance(value, str):
                raise ValueError(f"Invalid {name}")
            value = Decimal(str(value))
        changes[name] = value
    return changes


class OpenAIAdviceExtractor:
    def __init__(
        self,
        *,
        base_url: str,
        api_key: str,
        model: str,
        prompts: PromptCatalog,
        timeout_seconds: float = 10.0,
    ) -> None:
        self._base_url = base_url
        self._api_key = api_key
        self._model = model
        self._prompts = prompts
        self._timeout = timeout_seconds

    async def extract(
        self,
        text: str,
        profile: AdviceProfile,
        *,
        history: tuple[tuple[str, str], ...] = (),
    ) -> AdviceExtraction:
        if not self._base_url or not self._api_key or not self._model:
            raise AdviceExtractionError("ADVICE_EXTRACTION_NOT_CONFIGURED", retryable=False)
        instruction = self._prompts.get(PromptName.ADVICE_EXTRACTION)
        started_at = perf_counter()
        response = None
        stored = asdict(profile)
        pending = stored.pop("pending_what_if", None)
        earlier = stored.pop("earlier_what_if", None)
        # Hai phương án gần nhất đổi các trường khác nhau, nên gộp lại không trùng khóa.
        previous_what_if = {**(earlier or {}), **(pending or {})}
        user_payload: dict = {"profile": stored, "message": text}
        if previous_what_if:
            # Để khách nói "kết hợp cả hai" thì gộp được với phương án vừa hỏi (#143, HS-06).
            user_payload["previous_what_if"] = previous_what_if
        recent_history = [
            {"role": role, "content": content[:1_000]}
            for role, content in history[-6:]
            if role in {"user", "assistant"}
        ]
        if recent_history:
            user_payload["history"] = recent_history
        try:
            async with AsyncOpenAI(
                base_url=self._base_url,
                api_key=self._api_key,
                timeout=self._timeout,
                max_retries=0,
            ) as client:
                response = await client.chat.completions.create(
                    model=self._model,
                    stream=False,
                    response_format={"type": "json_object"},
                    messages=[
                        {"role": "system", "content": instruction},
                        {
                            "role": "user",
                            "content": json.dumps(user_payload, default=str, ensure_ascii=False),
                        },
                    ],
                    max_tokens=ADVICE_MAX_TOKENS,
                )
        except APIError as exc:
            error = translate_provider_error(exc)
            raise AdviceExtractionError(error.code, retryable=error.retryable) from exc
        finally:
            usage = response.usage if response is not None else None
            log_usage(
                task="advice_extraction",
                model=self._model,
                started_at=started_at,
                usage=usage,
                status="success" if usage is not None else "error_or_unknown_usage",
            )
        if not response.choices or response.choices[0].finish_reason != "stop":
            raise AdviceExtractionError("ADVICE_EXTRACTION_INVALID_RESPONSE")
        return self._parse(response.choices[0].message.content, profile=profile)

    @staticmethod
    def _parse(
        content: str | None, *, profile: AdviceProfile | None = None,
    ) -> AdviceExtraction:
        try:
            payload = json.loads(content, parse_float=Decimal) if content else None
            if not isinstance(payload, dict) or set(payload) - {"scenarios"} != {"action", "updates"}:
                raise ValueError("Invalid advice extraction object")
            raw_scenarios = payload.get("scenarios") or []
            if not isinstance(raw_scenarios, list):
                raise ValueError("Invalid requested scenarios")
            if not isinstance(payload["updates"], dict):
                raise ValueError("Invalid advice updates")
            updates = dict(payload["updates"])
            action = payload["action"]
            if action == "what_if":
                if not set(updates) <= WHAT_IF_KEYS or any(value is None for value in updates.values()):
                    raise ValueError("Invalid what-if changes")
            elif action == "update":
                for name, value in tuple(updates.items()):
                    if name not in ADVICE_FIELDS:
                        raise ValueError("Unknown advice field")
                    if value is None:
                        if profile is not None and getattr(profile, name) is None:
                            del updates[name]
                        else:
                            raise ValueError("Null update is not allowed")
            else:
                updates = {name: value for name, value in updates.items() if value is not None}
            for name in _INT_FIELDS | WHAT_IF_DELTA_FIELDS.keys():
                if name in updates and isinstance(updates[name], Decimal):
                    value = updates[name]
                    if not value.is_finite() or abs(value) > MAX_VND_AMOUNT or value != value.to_integral_value():
                        raise ValueError(f"Invalid integer field: {name}")
                    updates[name] = int(value)
            for name in ("rate", "promo_rate"):
                if name in updates:
                    if isinstance(updates[name], (bool, str)) or updates[name] is None:
                        raise ValueError(f"Invalid {name}")
                    updates[name] = Decimal(str(updates[name]))
            if "preferred_bank" in updates and isinstance(updates["preferred_bank"], str):
                updates["preferred_bank"] = updates["preferred_bank"].strip().lower()
            scenarios = []
            for item in raw_scenarios if action == "update" else ():
                try:  # kịch bản phụ sai dạng thì bỏ, không làm hỏng cả lượt tư vấn
                    changes = _normalize_changes(item)
                    AdviceExtraction("what_if", changes)  # cùng luật kiểm tra với "nếu… thì sao"
                    scenarios.append(changes)
                except (ValueError, ArithmeticError):
                    continue
            scenarios = tuple(scenarios[:MAX_REQUESTED_SCENARIOS])
            extraction = AdviceExtraction(action, updates, scenarios)
            if profile is not None and extraction.action == "update":
                profile.updated(updates)
            return extraction
        except (ValueError, TypeError, ArithmeticError) as exc:
            raise AdviceExtractionError("ADVICE_EXTRACTION_INVALID_RESPONSE") from exc
