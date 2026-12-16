import asyncio
import json
import logging
import re
from collections.abc import AsyncIterator

from app.application.services.chat_response_policy import ChatResponsePolicy
from app.application.services.request_fingerprint import chat_request_fingerprint
from app.application.services.retrieval_query import RetrievalQueryBuilder
from app.application.use_cases.advice_numbers import (
    advice_numbers_match,
    allowed_advice_numbers,
    render_advice_fallback,
    user_numbers,
)
from app.application.use_cases.advise_loan import AdviseUseCase, pending_advice_question
from app.application.use_cases.bank_compare_numbers import (
    bank_compare_numbers_match,
    retrieval_extra_numbers,
    retrieval_numbers_match,
    unit_numbers,
)
from app.application.use_cases.calculate_limit import CalculateLimitUseCase
from app.application.use_cases.compare_banks import CompareBanksUseCase, comparison_facts
from app.application.use_cases.estimate_loan import EstimateLoanUseCase
from app.domain.ports.loan_calculator import LoanCalculationError
from app.domain.entities.bank_compare_session import BankCompareSession
from app.domain.entities.chat_orchestration import ChatIntent
from app.domain.entities.conversation_memory import ConversationMemory
from app.domain.entities.estimate_session import EstimateSession
from app.domain.entities.knowledge_evidence import GroundedContext
from app.domain.entities.chat_request import ChatEvent, ChatRequest, ChatSnapshot, ChatSnapshotUpdate, ChatTurnError
from app.domain.errors import ChatError, RetrievalError, UnexpectedChatError
from app.domain.ports.chat_completion import ChatCompletionPort, ChatProviderUnavailable
from app.domain.ports.chat_intent_classifier import ChatIntentClassifier, IntentClassificationError
from app.domain.ports.chat_turn_repository import ChatTurnRepository
from app.domain.ports.knowledge_retrieval import KnowledgeRetriever
from app.domain.ports.prompt_catalog import PromptCatalog, PromptName

logger = logging.getLogger(__name__)
_CITATION_LABEL_PATTERN = re.compile(r"\[(\d+)\]")
# Backend chờ 60 giây mỗi lần gọi. Tính từ lúc nhận câu hỏi, mọi bước (hiểu câu hỏi, gọi backend, viết, viết lại)
# phải xong trước mốc này; nếu không backend ngắt kết nối và khách không nhận được gì.
_REQUEST_BUDGET_SECONDS = 55.0
_MODEL_TIMEOUT_SECONDS = 45.0
_MIN_REWRITE_SECONDS = 5.0


def _cited_sources(answer: str, citations: tuple[str, ...]) -> tuple[str, ...]:
    """Return retrieved citations whose exact numeric labels appear in the answer."""
    cited_labels = set(_CITATION_LABEL_PATTERN.findall(answer))
    return tuple(
        citation for index, citation in enumerate(citations, start=1)
        if str(index) in cited_labels
    )


class StreamChatUseCase:
    """Coordinates turns; technical failures propagate to the presentation boundary."""

    def __init__(
        self,
        completion: ChatCompletionPort,
        repository: ChatTurnRepository,
        *,
        prompts: PromptCatalog,
        classifier: ChatIntentClassifier,
        retrieval: KnowledgeRetriever | None = None,
        response_policy: ChatResponsePolicy | None = None,
        estimate: EstimateLoanUseCase | None = None,
        bank_compare: CompareBanksUseCase | None = None,
        advice: AdviseUseCase | None = None,
        limit: CalculateLimitUseCase | None = None,
    ) -> None:
        self._prompts = prompts
        self._limit = limit
        self._estimate = estimate
        self._bank_compare = bank_compare
        self._advice = advice
        self._completion = completion
        self._repository = repository
        self._classifier = classifier
        self._query_builder = RetrievalQueryBuilder(prompts)
        self._retrieval = retrieval
        self._response_policy = response_policy or ChatResponsePolicy(prompts)

    async def execute(self, request: ChatRequest) -> AsyncIterator[ChatEvent]:
        snapshot = None
        stage = "claim"
        deadline = asyncio.get_running_loop().time() + _REQUEST_BUDGET_SECONDS
        try:
            request_hash = chat_request_fingerprint(
                request.conversation_id, request.text, request.expected_version
            )
            claim = await self._repository.claim(request, request_hash)
            if claim.kind == "replay":
                body = claim.response_body or {}
                if claim.response_status and claim.response_status < 300:
                    body.setdefault("estimate", None)
                    yield ChatEvent("replay", body)
                else:
                    yield ChatEvent("error", body)
                return
            if claim.kind != "claimed" or claim.snapshot is None:
                data = {"code": claim.error_code or "STATE_UNAVAILABLE", "retryable": claim.kind in {"processing", "busy", "retry"}}
                if claim.retry_after is not None:
                    data["retry_after"] = claim.retry_after
                yield ChatEvent("error", data)
                return

            snapshot = claim.snapshot
            memory_context = snapshot.conversation_memory.to_prompt_context()
            last_assistant_message = next(
                (content for role, content in reversed(snapshot.history) if role == "assistant"),
                None,
            )
            estimate_turn = None
            bank_compare_turn = None
            advice_turn = None
            if snapshot.estimate_session.active and self._estimate is not None:
                stage = "estimate"
                estimate_turn = await self._estimate.execute(
                    request.text, snapshot.estimate_session, history=snapshot.history,
                )
            if (estimate_turn is None or not estimate_turn.handled) and (
                snapshot.bank_compare_session.active and self._bank_compare is not None
            ):
                stage = "bank_compare"
                bank_compare_turn = await self._bank_compare.execute(
                    request.text, snapshot.bank_compare_session,
                    last_assistant_message=last_assistant_message,
                )
            if (
                (estimate_turn is None or not estimate_turn.handled)
                and (bank_compare_turn is None or not bank_compare_turn.handled)
                and snapshot.advice_profile.active
                and self._advice is not None
            ):
                stage = "advice"
                advice_turn = await self._advice.execute(
                    request.text, snapshot.advice_profile, history=snapshot.history,
                )
            stage = "classification"
            try:
                if estimate_turn is not None and estimate_turn.handled:
                    intent = ChatIntent.ESTIMATE
                elif bank_compare_turn is not None and bank_compare_turn.handled:
                    intent = ChatIntent.BANK_COMPARE
                elif advice_turn is not None and advice_turn.handled:
                    intent = ChatIntent.ADVICE
                else:
                    async with asyncio.timeout(10):
                        intent = await self._classifier.classify(
                            request.text, history=snapshot.history, memory_context=memory_context,
                        )
            except TimeoutError as exc:
                raise IntentClassificationError("CLASSIFICATION_TIMEOUT") from exc
            estimate_state = None
            estimate_result = None
            bank_compare_state = None
            advice_state = None
            advice_result = None
            if intent == ChatIntent.ESTIMATE:
                stage = "estimate"
                if self._estimate is None:
                    raise LoanCalculationError("ESTIMATE_NOT_CONFIGURED", retryable=False)
                if estimate_turn is None:
                    session = snapshot.estimate_session if snapshot.estimate_session.active else (
                        snapshot.conversation_memory.to_estimate_session()
                    )
                    estimate_turn = await self._estimate.execute(
                        request.text, session, history=snapshot.history,
                    )
                if not estimate_turn.handled:
                    # An unrelated message must never authorize a calculator call.
                    intent = ChatIntent.RETRIEVAL
                else:
                    estimate_state = estimate_turn.session
                    estimate_result = estimate_turn.result
            if intent == ChatIntent.BANK_COMPARE:
                stage = "bank_compare"
                if self._bank_compare is None:
                    raise ChatError("BANK_COMPARE_NOT_CONFIGURED", stage="bank_compare", retryable=False)
                if bank_compare_turn is None:
                    session = snapshot.bank_compare_session if snapshot.bank_compare_session.active else (
                        snapshot.conversation_memory.to_bank_compare_session()
                    )
                    bank_compare_turn = await self._bank_compare.execute(
                        request.text, session, last_assistant_message=last_assistant_message,
                    )
                if not bank_compare_turn.handled:
                    intent = ChatIntent.RETRIEVAL
                else:
                    bank_compare_state = bank_compare_turn.session
            if intent == ChatIntent.ADVICE:
                stage = "advice"
                if self._advice is None:
                    raise ChatError("ADVICE_NOT_CONFIGURED", stage="advice", retryable=False)
                if advice_turn is None:
                    profile = snapshot.advice_profile if snapshot.advice_profile.status != "idle" else (
                        snapshot.conversation_memory.to_advice_profile()
                    )
                    advice_turn = await self._advice.execute(
                        request.text, profile, history=snapshot.history,
                    )
                if not advice_turn.handled:
                    intent = ChatIntent.RETRIEVAL
                else:
                    advice_state = advice_turn.profile
                    advice_result = advice_turn.advice
                    if advice_state.status != "idle":
                        if snapshot.estimate_session.active:
                            estimate_state = EstimateSession()
                        if snapshot.bank_compare_session.active:
                            bank_compare_state = BankCompareSession()
            limit_turn = None
            if intent == ChatIntent.LIMIT:
                stage = "limit"
                if self._limit is None:
                    raise ChatError("LIMIT_NOT_CONFIGURED", stage="limit", retryable=False)
                limit_turn = await self._limit.execute(request.text, history=snapshot.history)
                if not limit_turn.handled:
                    intent = ChatIntent.RETRIEVAL
            # Khách hỏi xen ngang khi luồng tư vấn còn đang hỏi hồ sơ (#135): trả lời câu đó rồi hỏi tiếp.
            advice_interrupted = (
                intent in {ChatIntent.RETRIEVAL, ChatIntent.GENERAL, ChatIntent.LIMIT}
                and snapshot.advice_profile.active
                and advice_turn is not None and not advice_turn.handled
            )
            if intent == ChatIntent.ESTIMATE:
                grounded = GroundedContext((), "", ())
                deterministic = estimate_turn.answer
            elif intent == ChatIntent.LIMIT:
                grounded = GroundedContext((), "", ())
                deterministic = limit_turn.answer
            elif intent == ChatIntent.ADVICE:
                if advice_turn.facts is not None:
                    context = json.dumps(advice_turn.facts, ensure_ascii=False, default=str)
                    grounded = GroundedContext(
                        advice_turn.grounded.evidence, context, advice_turn.grounded.citations,
                    )
                    deterministic = None
                else:
                    grounded = GroundedContext((), "", ())
                    deterministic = advice_turn.answer
            elif intent == ChatIntent.BANK_COMPARE:
                if bank_compare_turn.result is not None:
                    context = json.dumps(
                        comparison_facts(bank_compare_turn.session, bank_compare_turn.result),
                        ensure_ascii=False, default=str,
                    )
                    grounded = GroundedContext((), context, ())
                    deterministic = None
                else:
                    grounded = GroundedContext((), "", ())
                    deterministic = bank_compare_turn.answer
            else:
                stage = "retrieval"
                grounded = await self._retrieve(
                    intent, request.text, snapshot.history, memory_context,
                )
                stage = "prompt"
                deterministic = self._response_policy.deterministic_reply(intent, request.text, grounded)
            answer_parts: list[str] = []
            model_failed = False
            if deterministic is not None:
                answer_parts.append(deterministic)
                yield ChatEvent("delta", {"text": deterministic})
            else:
                if intent == ChatIntent.ADVICE:
                    guidance = self._prompts.get(PromptName.ADVICE)
                elif intent == ChatIntent.BANK_COMPARE:
                    guidance = self._prompts.get(PromptName.BANK_COMPARE_GUIDANCE)
                else:
                    guidance = (
                        self._response_policy.general_guidance
                        if intent == ChatIntent.GENERAL
                        else self._response_policy.retrieval_guidance
                    )
                    if advice_interrupted:
                        guidance = f"{guidance}\n\n{self._prompts.get(PromptName.ADVICE_INTERRUPTION)}"
                stage = "model"
                model_seconds = min(
                    _MODEL_TIMEOUT_SECONDS,
                    max(deadline - asyncio.get_running_loop().time(), _MIN_REWRITE_SECONDS),
                )
                # Tư vấn và so sánh đã có số từ backend: mô hình lỗi thì vẫn trả bản do mã dựng.
                has_code_answer = intent in {ChatIntent.ADVICE, ChatIntent.BANK_COMPARE}
                try:
                    async with asyncio.timeout(model_seconds):
                        async for fragment in self._completion.stream_reply(
                            request.text,
                            history=snapshot.history,
                            memory_context=memory_context,
                            guidance=guidance,
                            knowledge_context=grounded.prompt_context,
                        ):
                            answer_parts.append(fragment)
                            if intent not in {ChatIntent.BANK_COMPARE, ChatIntent.RETRIEVAL, ChatIntent.ADVICE}:
                                yield ChatEvent("delta", {"text": fragment})
                except (TimeoutError, ChatProviderUnavailable) as exc:
                    error = exc if isinstance(exc, ChatProviderUnavailable) else (
                        ChatProviderUnavailable(code="MODEL_TIMEOUT")
                    )
                    if not has_code_answer:
                        raise error from exc
                    logger.warning("MODEL_FAILED_USING_CODE_ANSWER intent=%s code=%s", intent.value, error.code)
                    model_failed = True
            answer = "".join(answer_parts)
            if intent == ChatIntent.ADVICE and deterministic is None:
                used_fallback = False
                if model_failed:
                    answer = render_advice_fallback(advice_turn.facts, self._prompts)
                    used_fallback = True
                elif not advice_numbers_match(answer, advice_turn.facts, request.text):
                    extra = sorted(
                        unit_numbers(answer) - allowed_advice_numbers(advice_turn.facts) - user_numbers(request.text)
                    )
                    logger.warning("ADVICE_NUMBER_MISMATCH extra=%s", [str(n) for n in extra[:10]])
                    answer = render_advice_fallback(advice_turn.facts, self._prompts)
                    used_fallback = True
                else:
                    cited_sources = _cited_sources(answer, grounded.citations)
                    if cited_sources:
                        answer += "\n\nNguồn tham khảo: " + "; ".join(cited_sources)
                if advice_turn.follow_up_question and (
                    not used_fallback or not advice_turn.facts.get("missing_fields")
                ):
                    answer = f"{answer.rstrip()}\n\n{advice_turn.follow_up_question}"
                yield ChatEvent("delta", {"text": answer})
            elif intent == ChatIntent.BANK_COMPARE and deterministic is None:
                if model_failed:
                    answer = bank_compare_turn.answer
                elif not bank_compare_numbers_match(answer, bank_compare_turn.session, bank_compare_turn.result):
                    logger.warning("BANK_COMPARE_NUMBER_MISMATCH")
                    answer = bank_compare_turn.answer
                yield ChatEvent("delta", {"text": answer})
            elif intent == ChatIntent.RETRIEVAL and deterministic is None:
                sources = (
                    request.text,
                    *(content for role, content in snapshot.history if role == "user"),
                    memory_context,
                    grounded.prompt_context,
                    *grounded.citations,
                )
                if not retrieval_numbers_match(answer, sources=sources):
                    logger.warning(
                        "RETRIEVAL_NUMBER_MISMATCH extra=%s",
                        [str(n) for n in sorted(retrieval_extra_numbers(answer, sources=sources))[:10]],
                    )
                    remaining = deadline - asyncio.get_running_loop().time()
                    rewritten = await self._rewrite_without_new_numbers(
                        request.text, snapshot.history, memory_context, guidance, grounded.prompt_context, remaining,
                    )
                    if rewritten and retrieval_numbers_match(rewritten, sources=sources):
                        answer = rewritten
                    else:
                        logger.warning("RETRIEVAL_REWRITE_FAILED")
                        answer = self._prompts.get(PromptName.RETRIEVAL_FALLBACK)
                    yield ChatEvent("delta", {"text": answer})
                else:
                    for fragment in answer_parts:
                        yield ChatEvent("delta", {"text": fragment})
            if intent != ChatIntent.ADVICE:
                cited_sources = _cited_sources(answer, grounded.citations)
                if cited_sources and deterministic is None:
                    citation_footer = "\n\nNguồn tham khảo: " + "; ".join(cited_sources)
                    answer += citation_footer
                    yield ChatEvent("delta", {"text": citation_footer})
            if advice_interrupted:
                reminder = pending_advice_question(snapshot.advice_profile, self._prompts)
                if reminder:
                    answer = f"{answer.rstrip()}\n\n{reminder}"
                    yield ChatEvent("delta", {"text": f"\n\n{reminder}"})
            stage = "commit"
            commit = await self._repository.commit(
                request, request_id=snapshot.request_id, lease_token=snapshot.lease_token,
                snapshot_version=snapshot.conversation_version, answer=answer,
                state_update=ChatSnapshotUpdate(
                    intent=intent,
                    estimate_session=estimate_state,
                    bank_compare_session=bank_compare_state,
                    advice_profile=advice_state,
                    conversation_memory=self._updated_memory(
                        snapshot, estimate_state, bank_compare_state, advice_state, len(snapshot.history) + 1,
                    ),
                ),
                estimate=estimate_result,
                advice=advice_result,
            )
            if commit.response_status >= 400:
                yield ChatEvent("error", {"code": commit.error_code or "REQUEST_FAILED", "retryable": commit.retryable})
            else:
                yield ChatEvent("done", commit.response_body)
        except ChatTurnError:
            # Lease/conflict decisions belong to the repository; never overwrite them.
            raise
        except ChatError as exc:
            if snapshot is not None:
                await self._record_failure(request, snapshot, exc)
            raise
        except Exception as exc:
            error = UnexpectedChatError(stage=stage)
            if snapshot is not None:
                await self._record_failure(request, snapshot, error)
            raise error from exc

    async def _rewrite_without_new_numbers(
        self, text: str, history, memory_context: str, guidance: str, knowledge_context: str, seconds: float,
    ) -> str | None:
        """Nhờ mô hình viết lại một lần khi bản đầu có số ngoài nguồn; lỗi hoặc hết giờ thì trả None."""
        if seconds < _MIN_REWRITE_SECONDS:
            return None
        parts: list[str] = []
        try:
            async with asyncio.timeout(seconds):
                async for fragment in self._completion.stream_reply(
                    text, history=history, memory_context=memory_context,
                    guidance=f"{guidance}\n\n{self._prompts.get(PromptName.RETRIEVAL_REWRITE)}",
                    knowledge_context=knowledge_context,
                ):
                    parts.append(fragment)
        except (TimeoutError, ChatProviderUnavailable):
            return None
        return "".join(parts).strip() or None

    @staticmethod
    def _updated_memory(
        snapshot: ChatSnapshot,
        estimate_state,
        bank_compare_state,
        advice_state,
        source_seq: int,
    ) -> ConversationMemory | None:
        if advice_state is not None and advice_state.status != "idle":
            return snapshot.conversation_memory.merge_advice(
                amount=advice_state.amount,
                years=advice_state.years,
                user_provided_rate=advice_state.rate,
                promo_rate=advice_state.promo_rate,
                promo_duration_months=advice_state.promo_duration_months,
                repayment_method=advice_state.method,
                property_value=advice_state.property_value,
                source_seq=source_seq,
            )
        if estimate_state is not None:
            if estimate_state.status == "idle":
                return ConversationMemory(
                    verified_rate=snapshot.conversation_memory.verified_rate,
                    source_seq=source_seq,
                )
            return snapshot.conversation_memory.merge_estimate(
                amount=estimate_state.amount,
                years=estimate_state.years,
                user_provided_rate=estimate_state.rate,
                promo_rate=estimate_state.promo_rate,
                promo_duration_months=estimate_state.promo_duration_months,
                repayment_method=estimate_state.method,
                property_value=estimate_state.property_value,
                grace_period_months=estimate_state.grace_period_months,
                source_seq=source_seq,
            )
        if bank_compare_state is not None and bank_compare_state.status != "idle":
            return snapshot.conversation_memory.merge_bank_comparison(
                amount=bank_compare_state.amount,
                years=bank_compare_state.years,
                repayment_method=(bank_compare_state.method if bank_compare_state.method_explicit else None),
                source_seq=source_seq,
                property_value=bank_compare_state.property_value,
                prepay_month=bank_compare_state.prepay_month,
                grace_period_months=bank_compare_state.grace_period_months,
                base_rate=bank_compare_state.base_rate,
                assumed_floating_rate=bank_compare_state.assumed_floating_rate,
            )
        return None

    async def _record_failure(self, request: ChatRequest, snapshot: ChatSnapshot, error: ChatError) -> None:
        try:
            await self._repository.fail(
                request, request_id=snapshot.request_id, lease_token=snapshot.lease_token,
                error_code=error.code, response_status=error.status_code, retryable=error.retryable,
            )
        except Exception:
            # A secondary persistence error must not replace the original failure.
            logger.exception("Failed to record chat failure (original_code=%s)", error.code)

    async def _retrieve(
        self,
        intent: ChatIntent,
        text: str,
        history: tuple[tuple[str, str], ...],
        memory_context: str = "",
    ) -> GroundedContext:
        if intent == ChatIntent.GENERAL:
            return GroundedContext((), "", ())
        if self._retrieval is None:
            raise RetrievalError("RETRIEVAL_NOT_CONFIGURED", retryable=False)
        # Prompt errors must not be mislabeled as a search failure.
        query = self._query_builder.build(text, history, memory_context)
        try:
            async with asyncio.timeout(15):
                return await self._retrieval.retrieve(query)
        except ChatError:
            raise
        except TimeoutError as exc:
            raise RetrievalError("RETRIEVAL_TIMEOUT") from exc
        except Exception as exc:
            raise RetrievalError() from exc
