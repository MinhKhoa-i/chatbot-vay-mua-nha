from functools import lru_cache
from pathlib import Path

from app.domain.errors import ChatError
from app.domain.ports.prompt_catalog import PromptName


class PromptLoadError(ChatError):
    """A required prompt resource is unavailable or invalid."""

    def __init__(self, message: str) -> None:
        super().__init__("PROMPT_UNAVAILABLE", stage="prompt")
        self.args = (message,)


class MarkdownPromptCatalog:
    """Load named UTF-8 Markdown resources once per catalog instance."""

    def __init__(self, directory: Path | None = None) -> None:
        self._directory = (directory if directory is not None else Path(__file__).parent).resolve()
        self._cache: dict[PromptName, str] = {}

    def get(self, name: PromptName) -> str:
        name = PromptName(name)
        if name not in self._cache:
            path = self._directory / f"{name.value}.md"
            try:
                content = path.read_text(encoding="utf-8-sig").strip()
            except (OSError, UnicodeError) as exc:
                raise PromptLoadError(f"Cannot load prompt: {name.value}") from exc
            if not content:
                raise PromptLoadError(f"Prompt is empty: {name.value}")
            template_values = {
                PromptName.TURN_GUIDANCE: {"guidance": ""},
                PromptName.GROUNDING: {"knowledge_context": ""},
                PromptName.RETRIEVAL_QUERY: {"previous_questions": "", "text": ""},
                PromptName.GENERAL_GUIDANCE: {},
                PromptName.ESTIMATE_QUESTIONS: {"ltv_line": "", "fields": ""},
                PromptName.ESTIMATE_CONFIRMATION: {
                    "property_line": "", "amount": "", "years": "", "rate_text": "",
                    "method_text": "", "grace_text": "",
                },
                PromptName.ESTIMATE_RESULT: {
                    "property_line": "", "amount": "", "years": "", "rate_text": "",
                    "method_text": "", "grace_text": "", "ltv_line": "", "payment_lines": "",
                    "total_interest": "", "payment_note": "",
                },
                PromptName.ESTIMATE_PROMO_TOO_LONG: {"promo_duration_months": "", "years": ""},
                PromptName.BANK_COMPARE_QUESTIONS: {"fields_question": "", "assumed_rate_question": ""},
                PromptName.ADVICE_QUESTIONS: {"fields": ""},
                PromptName.LIMIT_RESULT: {"lines": "", "advice": ""},
                PromptName.LIMIT_MISSING: {"known": "", "needs": ""},
                PromptName.LIMIT_INTEREST_RESULT: {
                    "interest": "", "balance": "", "rate": "", "days": "", "day_basis": "",
                },
                PromptName.ADVICE_WHAT_IF: {"table": "", "updated_at": ""},
                PromptName.ADVICE_FALLBACK: {
                    "rating_text": "", "payment_lines": "", "residual_line": "", "missing_line": "",
                    "assumption_line": "", "updated_at": "", "requested_lines": "", "risk_line": "", "alternative_lines": "",
                    "guidance_lines": "",
                },
                PromptName.BANK_COMPARE_RESULT: {
                    "amount": "", "years": "", "method_text": "", "prepay_text": "", "grace_text": "",
                    "property_text": "",
                    "ranked_text": "", "excluded_text": "", "assumptions_text": "", "updated_at": "",
                    "sample_note": "", "cost_note": "",
                },
            }
            if name in template_values:
                try:
                    content.format(**template_values[name])
                except (KeyError, IndexError, ValueError, AttributeError, TypeError) as exc:
                    raise PromptLoadError(f"Invalid prompt template: {name.value}") from exc
            self._cache[name] = content
        return self._cache[name]


@lru_cache(maxsize=1)
def get_prompt_catalog() -> MarkdownPromptCatalog:
    catalog = MarkdownPromptCatalog()
    # Validate all required resources before accepting chat traffic.
    for name in PromptName:
        catalog.get(name)
    return catalog
