from enum import StrEnum
from typing import Protocol


class PromptName(StrEnum):
    ESTIMATE_EXTRACTION = "estimate_extraction"
    ESTIMATE_QUESTIONS = "estimate_questions"
    ESTIMATE_CONFIRMATION = "estimate_confirmation"
    ESTIMATE_RESULT = "estimate_result"
    ESTIMATE_CANCELLED = "estimate_cancelled"
    ESTIMATE_UNSUPPORTED = "estimate_unsupported"
    ESTIMATE_PROMO_TOO_LONG = "estimate_promo_too_long"
    BANK_COMPARE_EXTRACTION = "bank_compare_extraction"
    BANK_COMPARE_QUESTIONS = "bank_compare_questions"
    BANK_COMPARE_RESULT = "bank_compare_result"
    BANK_COMPARE_GUIDANCE = "bank_compare_guidance"
    BANK_COMPARE_CANCELLED = "bank_compare_cancelled"
    ADVICE = "advice"
    ADVICE_EXTRACTION = "advice_extraction"
    ADVICE_QUESTIONS = "advice_questions"
    ADVICE_CANCELLED = "advice_cancelled"
    ADVICE_FALLBACK = "advice_fallback"
    ADVICE_WHAT_IF = "advice_what_if"
    ADVICE_WHAT_IF_NONE = "advice_what_if_none"
    ADVICE_WHAT_IF_INVALID = "advice_what_if_invalid"
    ADVICE_WHAT_IF_SEPARATE = "advice_what_if_separate"
    ADVICE_NOT_READY = "advice_not_ready"
    ADVICE_APPROVAL_ODDS = "advice_approval_odds"
    ADVICE_INTERRUPTION = "advice_interruption"
    LIMIT_EXTRACTION = "limit_extraction"
    LIMIT_RESULT = "limit_result"
    LIMIT_MISSING = "limit_missing"
    LIMIT_INTEREST_QUESTIONS = "limit_interest_questions"
    LIMIT_INTEREST_RESULT = "limit_interest_result"
    RETRIEVAL_REWRITE = "retrieval_rewrite"
    RETRIEVAL_FALLBACK = "retrieval_fallback"
    INTENT_CLASSIFICATION = "intent_classification"
    CHAT_SYSTEM = "chat_system"
    TURN_GUIDANCE = "turn_guidance"
    GROUNDING = "grounding"
    RETRIEVAL_GUIDANCE = "retrieval_guidance"
    GENERAL_GUIDANCE = "general_guidance"
    RETRIEVAL_QUERY = "retrieval_query"
    NO_EVIDENCE = "no_evidence"


class PromptCatalog(Protocol):
    """Application-owned text resources; implementations decide how to load them."""

    def get(self, name: PromptName) -> str: ...
