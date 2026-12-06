import json
from dataclasses import replace
from decimal import Decimal
from unittest.mock import patch
from uuid import uuid4

import httpx
import pytest
from intent_stubs import StubIntentClassifier
from openai import AsyncOpenAI

from app.application.use_cases.estimate_loan import EstimateLoanUseCase
from app.application.use_cases.stream_chat import StreamChatUseCase
from app.domain.entities.chat_orchestration import ChatIntent
from app.domain.entities.chat_request import ChatClaim, ChatRequest, ChatSnapshot
from app.domain.entities.conversation_memory import ConversationMemory
from app.domain.entities.estimate_session import EstimateExtraction, EstimateSession
from app.domain.entities.loan_estimate import LoanEstimateInput, LoanEstimateResult
from app.domain.ports.estimate_extractor import EstimateExtractionError
from app.domain.ports.loan_calculator import LoanCalculationError
from app.domain.ports.prompt_catalog import PromptName
from app.infrastructure.db.conversation_repository import PostgresConversationRepository
from app.infrastructure.db.estimate_state_codec import decode_estimate_session, encode_estimate_session
from app.infrastructure.llm.openai_estimate_extractor import OpenAIEstimateExtractor
from app.infrastructure.prompts.loader import get_prompt_catalog
from app.infrastructure.security.payload_cipher import PayloadCipherError
from test_chat_grounding import FakeCompletion, FakeRepository, FakeRetrieval
from test_llm_intent_classifier import completion_response


class Extractor:
    def __init__(self, *extractions):
        self.extractions = iter(extractions)
        self.calls = []
        self.histories = []

    async def extract(self, text, session, *, history=()):
        self.calls.append((text, session))
        self.histories.append(history)
        return next(self.extractions)


class Calculator:
    def __init__(self, error=None):
        self.calls = []
        self.error = error

    async def estimate(self, request):
        self.calls.append(request)
        if self.error:
            raise self.error
        # Deliberately arbitrary values: presentation must use backend values, never recompute.
        return LoanEstimateResult(request, 1234567, 9876543, "2026-10-31")


async def test_collect_confirm_update_and_render_only_backend_numbers():
    extractor = Extractor(
        EstimateExtraction("update", {"amount": 1_000_000_000}),
        EstimateExtraction("update", {"years": 20, "rate": Decimal("9")}),
        EstimateExtraction("update", {"method": "annuity", "promo_duration_months": 0}),
        EstimateExtraction("update", {"years": 25}),
        EstimateExtraction("confirm", {}),
    )
    calculator = Calculator()
    case = EstimateLoanUseCase(extractor, calculator, get_prompt_catalog())
    first = await case.execute("Vay 1 tỷ", EstimateSession())
    assert first.session.status == "collecting"
    assert first.session.amount == 1_000_000_000
    assert "thời hạn" in first.answer and "lãi suất" in first.answer
    asked = await case.execute("20 năm, 9%", first.session)
    assert asked.session.status == "collecting"
    assert "phương thức trả nợ" in asked.answer and "ưu đãi" in asked.answer
    second = await case.execute("Trả đều, không có ưu đãi", asked.session)
    assert second.session.status == "awaiting_confirmation"
    assert "9%/năm cố định toàn kỳ" in second.answer and "trả đều gốc + lãi" in second.answer
    assert calculator.calls == []
    third = await case.execute("Đổi thành 25 năm", second.session)
    assert third.session.status == "awaiting_confirmation"
    assert calculator.calls == []
    fourth = await case.execute("Xác nhận tính", third.session)
    assert fourth.session.status == "completed"
    assert len(calculator.calls) == 1 and calculator.calls[0].years == 25
    assert "1.234.567" in fourth.answer and "9.876.543" in fourth.answer
    assert "không phải đánh giá khả năng chi trả" in fourth.answer
    assert fourth.result == LoanEstimateResult(calculator.calls[0], 1234567, 9876543, "2026-10-31")


@pytest.mark.parametrize("action", ["unsupported", "cancel", "unrelated", "confirm"])
async def test_non_ready_or_unrelated_actions_never_call_backend(action):
    calculator = Calculator()
    case = EstimateLoanUseCase(Extractor(EstimateExtraction(action, {})), calculator, get_prompt_catalog())
    turn = await case.execute("message", EstimateSession())
    assert calculator.calls == []
    # Phiên trống: "unsupported" cũng nhường cho luồng tra cứu như "unrelated" (issue #29).
    assert turn.handled is (action not in {"unrelated", "unsupported"})


async def test_unsupported_during_active_estimate_explains_limits_and_resets():
    state = EstimateSession(1_000_000_000, None, Decimal("0"), "collecting")
    case = EstimateLoanUseCase(
        Extractor(EstimateExtraction("unsupported", {})), Calculator(), get_prompt_catalog(),
    )
    turn = await case.execute("Cho tôi ân hạn nợ gốc 12 tháng", state)
    assert turn.handled is True
    assert turn.answer == get_prompt_catalog().get(PromptName.ESTIMATE_UNSUPPORTED)
    assert turn.session == EstimateSession()


async def test_general_question_misclassified_as_estimate_falls_back_to_retrieval():
    repository = EstimateRepository()
    calculator = Calculator()
    retrieval = FakeRetrieval()
    question = "Tôi muốn tìm hiểu vay mua nhà"
    case = StreamChatUseCase(
        FakeCompletion(), repository, prompts=get_prompt_catalog(),
        classifier=StubIntentClassifier(ChatIntent.ESTIMATE), retrieval=retrieval,
        estimate=EstimateLoanUseCase(
            Extractor(EstimateExtraction("unsupported", {})), calculator, get_prompt_catalog(),
        ),
    )
    events = [event async for event in case.execute(ChatRequest(uuid4(), uuid4(), question, None))]
    assert events[-1].event == "done"
    assert retrieval.queries == [question]
    assert calculator.calls == []
    assert events[-1].data["estimate"] is None
    reply = "".join(e.data.get("text", "") for e in events if isinstance(e.data, dict))
    assert "Công cụ hiện tại tính được" not in reply


async def test_backend_error_is_not_rendered_as_success():
    case = EstimateLoanUseCase(
        Extractor(EstimateExtraction("confirm", {})), Calculator(LoanCalculationError()), get_prompt_catalog(),
    )
    with pytest.raises(LoanCalculationError):
        await case.execute("Xác nhận", EstimateSession(
            1_000_000_000, 20, Decimal("9"), "awaiting_confirmation", method="annuity", promo_duration_months=0,
        ))


class EstimateRepository(FakeRepository):
    def __init__(self, state=EstimateSession(), memory=None, history=()):
        super().__init__()
        self.estimate_session = state
        self.history = tuple(history)
        if memory is not None:
            self.conversation_memory = memory

    async def claim(self, request, fingerprint):
        return ChatClaim("claimed", ChatSnapshot(
            0, self.history, uuid4(), uuid4(), self.estimate_session, conversation_memory=self.conversation_memory,
        ))

    async def commit(self, request, *args, **kwargs):
        self.committed_estimate = kwargs.get("estimate")
        result = await super().commit(request, *args, **kwargs)
        self.history = (*self.history, ("user", request.text), ("assistant", kwargs["answer"]))
        if self.state_update.estimate_session is not None:
            self.estimate_session = self.state_update.estimate_session
        if self.state_update.conversation_memory is not None:
            self.conversation_memory = self.state_update.conversation_memory
        return result


async def test_stream_estimate_multiturn_bypasses_rag_and_generation_and_classifies_once():
    classifier = StubIntentClassifier(ChatIntent.ESTIMATE)
    calculator = Calculator()
    completion = FakeCompletion()
    retrieval = FakeRetrieval(error=AssertionError("must not retrieve"))
    repository = EstimateRepository()
    case = StreamChatUseCase(
        completion, repository, prompts=get_prompt_catalog(), classifier=classifier, retrieval=retrieval,
        estimate=EstimateLoanUseCase(Extractor(
            EstimateExtraction("update", {"amount": 1_000_000_000}),
            EstimateExtraction("update", {
                "years": 20, "rate": Decimal("9"), "method": "annuity", "promo_duration_months": 0,
            }),
            EstimateExtraction("confirm", {}),
        ), calculator, get_prompt_catalog()),
    )
    for message in ["Vay 1 tỷ", "20 năm 9%", "Xác nhận tính"]:
        events = [event async for event in case.execute(ChatRequest(uuid4(), uuid4(), message, None))]
        assert events[-1].event == "done"
    assert len(classifier.calls) == 1
    assert completion.calls == 0 and retrieval.queries == []
    assert len(calculator.calls) == 1
    assert repository.estimate_session.status == "completed"
    assert repository.committed_estimate == LoanEstimateResult(
        calculator.calls[0], 1234567, 9876543, "2026-10-31",
    )
    assert events[-1].data["estimate"] is repository.committed_estimate


async def test_estimate_inherits_saved_facts_and_updates_memory_after_completion():
    memory = ConversationMemory(amount=1_000_000_000, years=20, repayment_method="annuity")
    repository = EstimateRepository(memory=memory)
    extractor = Extractor(EstimateExtraction("update", {
        "rate": Decimal("9"), "promo_duration_months": 0,
    }))
    calculator = Calculator()
    case = StreamChatUseCase(
        FakeCompletion(), repository, prompts=get_prompt_catalog(),
        classifier=StubIntentClassifier(ChatIntent.ESTIMATE), retrieval=FakeRetrieval(),
        estimate=EstimateLoanUseCase(extractor, calculator, get_prompt_catalog()),
    )

    events = [event async for event in case.execute(ChatRequest(uuid4(), uuid4(), "Lãi suất 9%, không ưu đãi", None))]

    assert events[-1].event == "done"
    assert len(calculator.calls) == 0
    assert extractor.calls[0][1].amount == 1_000_000_000
    assert extractor.calls[0][1].years == 20
    assert extractor.calls[0][1].method == "annuity"
    assert extractor.calls[0][1].rate is None
    assert repository.conversation_memory.amount == 1_000_000_000
    assert repository.conversation_memory.years == 20
    assert repository.conversation_memory.user_provided_rate == Decimal("9")


async def test_side_question_keeps_pending_estimate_without_running_calculator():
    state = EstimateSession(
        1_000_000_000, 20, Decimal("9"), "awaiting_confirmation", method="annuity", promo_duration_months=0,
    )
    repository = EstimateRepository(state)
    calculator = Calculator()
    classifier = StubIntentClassifier(ChatIntent.RETRIEVAL)
    retrieval = FakeRetrieval()
    question = "Hồ sơ cần gì?"
    case = StreamChatUseCase(
        FakeCompletion(), repository, prompts=get_prompt_catalog(), classifier=classifier,
        retrieval=retrieval, estimate=EstimateLoanUseCase(
            Extractor(EstimateExtraction("unrelated", {})), calculator, get_prompt_catalog(),
        ),
    )
    events = [event async for event in case.execute(ChatRequest(uuid4(), uuid4(), question, None))]
    assert events[-1].event == "done"
    assert retrieval.queries == [question]
    assert repository.estimate_session == state and calculator.calls == []
    assert repository.state_update.estimate_session is None
    assert repository.committed_estimate is None
    assert events[-1].data["estimate"] is None


async def test_general_message_during_pending_estimate_keeps_general_intent():
    state = EstimateSession(
        1_000_000_000, 20, Decimal("9"), "awaiting_confirmation", method="annuity", promo_duration_months=0,
    )
    repository = EstimateRepository(state)
    calculator = Calculator()
    completion = FakeCompletion()
    retrieval = FakeRetrieval(error=AssertionError("general must not retrieve"))
    question = "Cảm ơn"
    case = StreamChatUseCase(
        completion, repository, prompts=get_prompt_catalog(),
        classifier=StubIntentClassifier(ChatIntent.GENERAL), retrieval=retrieval,
        estimate=EstimateLoanUseCase(
            Extractor(EstimateExtraction("unrelated", {})), calculator, get_prompt_catalog(),
        ),
    )

    events = [event async for event in case.execute(ChatRequest(uuid4(), uuid4(), question, None))]

    assert events[-1].event == "done"
    assert completion.calls == 1
    assert retrieval.queries == []
    assert calculator.calls == []
    assert repository.estimate_session == state
    assert repository.state_update.intent == "general"
    assert repository.state_update.estimate_session is None


async def test_prepayment_knowledge_question_does_not_reset_pending_estimate():
    state = EstimateSession(
        1_000_000_000, 20, Decimal("9"), "awaiting_confirmation", method="annuity", promo_duration_months=0,
    )
    repository = EstimateRepository(state)
    calculator = Calculator()
    retrieval = FakeRetrieval()
    question = "Có được trả một phần hoặc toàn bộ khoản vay mua nhà sớm hơn lịch trả nợ không?"
    case = StreamChatUseCase(
        FakeCompletion(), repository, prompts=get_prompt_catalog(),
        classifier=StubIntentClassifier(ChatIntent.RETRIEVAL), retrieval=retrieval,
        estimate=EstimateLoanUseCase(
            Extractor(EstimateExtraction("unrelated", {})), calculator, get_prompt_catalog(),
        ),
    )
    events = [event async for event in case.execute(ChatRequest(uuid4(), uuid4(), question, None))]
    assert events[-1].event == "done"
    assert retrieval.queries == [question]
    assert repository.estimate_session == state and calculator.calls == []
    assert repository.state_update.estimate_session is None
    assert repository.committed_estimate is None


@pytest.mark.parametrize("state", [
    EstimateSession(), EstimateSession(1_000_000_000, None, Decimal("0"), "collecting"),
    EstimateSession(
        1_000_000_000, 20, Decimal("8.5"), "awaiting_confirmation", method="annuity", promo_duration_months=0,
    ),
    EstimateSession(1_000_000_000, 20, Decimal("10"), "awaiting_confirmation", "reducing_balance",
                    Decimal("6.5"), 12),
    EstimateSession(None, None, None, "collecting", None, Decimal("6.5"), None),
])
def test_encrypted_profile_codec_roundtrips_and_supports_old_profiles(state):
    assert decode_estimate_session({}) == EstimateSession()
    assert decode_estimate_session({"estimate_session": encode_estimate_session(state)}) == state


@pytest.mark.parametrize("value", [[], {}, {"amount": -1, "years": 20, "rate": "9", "status": "collecting"}])
def test_corrupt_persisted_estimate_is_rejected(value):
    with pytest.raises(PayloadCipherError):
        decode_estimate_session({"estimate_session": value})


@pytest.mark.parametrize("content", [
    '[]', '{"action":"update","updates":{"years":20.5}}',
    '{"action":"update","updates":{"rate":"NaN"}}',
    '{"action":"confirm","updates":{"amount":1}}',
    '{"action":"update","updates":{"amount":true}}',
    '{"action":"update","updates":{"amount":null}}',
    '{"action":"update","updates":{"years":null}}',
    '{"action":"update","updates":{"unknown":1}}',
    '{"action":"update","updates":{"unknown":null}}',
    '{"action":"update","updates":[],"extra":true}',
])
def test_extractor_rejects_invalid_structured_data(content):
    with pytest.raises(EstimateExtractionError):
        OpenAIEstimateExtractor._parse(content)


def test_extractor_marks_null_that_would_hide_existing_value_unsupported():
    session = EstimateSession(
        1_500_000_000, 20, Decimal("9"), "collecting", method="annuity", promo_duration_months=0,
    )
    result = OpenAIEstimateExtractor._parse(
        '{"action":"update","updates":{"rate":null}}', session=session,
    )
    assert result == EstimateExtraction("unsupported", {})


async def test_existing_value_null_resets_estimate_without_calculating():
    session = EstimateSession(
        1_500_000_000, 20, Decimal("9"), "collecting", method="annuity", promo_duration_months=0,
    )
    calculator = Calculator()
    async with httpx.AsyncClient(transport=httpx.MockTransport(lambda request: httpx.Response(
        200, json=completion_response('{"action":"update","updates":{"rate":null}}'),
    ))) as client:
        extractor = OpenAIEstimateExtractor(
            base_url="http://provider.test/v1", api_key="test", model="test", prompts=get_prompt_catalog(),
        )
        case = EstimateLoanUseCase(extractor, calculator, get_prompt_catalog())
        with patch("app.infrastructure.llm.openai_estimate_extractor.AsyncOpenAI", side_effect=lambda **kwargs:
                   AsyncOpenAI(**kwargs, http_client=client)):
            turn = await case.execute("Tôi chưa chốt lãi suất", session)
    assert turn.session == EstimateSession()
    assert calculator.calls == []


async def test_extractor_drops_null_fields_not_yet_collected():
    async def handler(request):
        return httpx.Response(200, json=completion_response(
            '{"action":"update","updates":{"amount":1500000000,"years":20,"rate":null,"method":null}}',
        ))

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        adapter = OpenAIEstimateExtractor(
            base_url="http://provider.test/v1", api_key="test", model="test", prompts=get_prompt_catalog(),
        )
        with patch("app.infrastructure.llm.openai_estimate_extractor.AsyncOpenAI", side_effect=lambda **kwargs:
                   AsyncOpenAI(**kwargs, http_client=client)):
            result = await adapter.extract("Vay 1,5 tỷ trong 20 năm", EstimateSession())

    assert result == EstimateExtraction("update", {"amount": 1_500_000_000, "years": 20})


async def test_eval18_null_fields_result_in_follow_up_not_calculation():
    async def handler(request):
        return httpx.Response(200, json=completion_response(
            '{"action":"update","updates":{"amount":1500000000,"years":20,"rate":null,"method":null}}',
        ))

    calculator = Calculator()
    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        extractor = OpenAIEstimateExtractor(
            base_url="http://provider.test/v1", api_key="test", model="test", prompts=get_prompt_catalog(),
        )
        case = EstimateLoanUseCase(extractor, calculator, get_prompt_catalog())
        with patch("app.infrastructure.llm.openai_estimate_extractor.AsyncOpenAI", side_effect=lambda **kwargs:
                   AsyncOpenAI(**kwargs, http_client=client)):
            turn = await case.execute(
                "Tôi định vay 1,5 tỷ trong 20 năm; hãy cho biết tiền trả mỗi tháng, "
                "nhưng tôi chưa chọn lãi suất và cách trả nợ.",
                EstimateSession(),
            )

    assert turn.session.amount == 1_500_000_000 and turn.session.years == 20
    assert {"rate", "method", "promo"} <= set(turn.session.missing_fields)
    assert "lãi suất" in turn.answer and "phương thức trả nợ" in turn.answer
    assert calculator.calls == []


async def test_extractor_calls_provider_with_separate_prompt_and_structured_session(caplog):
    caplog.set_level("INFO")
    bodies = []

    async def handler(request):
        bodies.append(json.loads(request.content))
        payload = completion_response('{"action":"update","updates":{"rate":9.5}}')
        payload["usage"] = {"prompt_tokens": 100, "completion_tokens": 18, "total_tokens": 118, "cost": 0.0004}
        return httpx.Response(200, json=payload)

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        adapter = OpenAIEstimateExtractor(
            base_url="http://provider.test/v1", api_key="test", model="test", prompts=get_prompt_catalog(),
        )
        with patch("app.infrastructure.llm.openai_estimate_extractor.AsyncOpenAI", side_effect=lambda **kwargs:
                   AsyncOpenAI(**kwargs, http_client=client)):
            result = await adapter.extract("9,5%", EstimateSession(1_000_000_000, 20, None, "collecting"))
    assert result.updates == {"rate": Decimal("9.5")}
    assert bodies[0]["messages"][0]["content"] == get_prompt_catalog().get("estimate_extraction")
    payload = json.loads(bodies[0]["messages"][1]["content"])
    assert payload["message"] == "9,5%" and payload["session"]["years"] == 20
    assert bodies[0]["response_format"] == {"type": "json_object"}
    assert bodies[0]["max_tokens"] == 512
    assert "task=estimate_extraction" in caplog.text
    assert "prompt_tokens=100" in caplog.text and "completion_tokens=18" in caplog.text
    assert "total_tokens=118" in caplog.text and "cost=0.0004" in caplog.text
    assert "duration_ms=" in caplog.text and "status=success" in caplog.text


async def test_asks_method_and_promo_then_sends_them_to_backend():
    extractor = Extractor(
        EstimateExtraction("update", {"amount": 2_000_000_000, "years": 25}),
        EstimateExtraction("update", {"method": "reducing_balance", "promo_rate": Decimal("6.5")}),
        EstimateExtraction("update", {"promo_duration_months": 12}),
        EstimateExtraction("update", {"rate": Decimal("10")}),
        EstimateExtraction("confirm", {}),
    )
    calculator = Calculator()
    case = EstimateLoanUseCase(extractor, calculator, get_prompt_catalog())
    turn = await case.execute("Vay 2 tỷ 25 năm", EstimateSession())
    assert "phương thức trả nợ" in turn.answer and "ưu đãi" in turn.answer
    turn = await case.execute("Gốc đều, ưu đãi 6,5%", turn.session)
    assert turn.session.missing_fields == ("promo_duration_months", "rate")
    assert "số tháng hưởng lãi ưu đãi" in turn.answer
    turn = await case.execute("12 tháng", turn.session)
    assert "lãi suất sau ưu đãi" in turn.answer
    turn = await case.execute("sau đó 10%", turn.session)
    assert turn.session.status == "awaiting_confirmation" and calculator.calls == []
    assert "ưu đãi 6,5%/năm trong 12 tháng đầu, sau đó 10%/năm" in turn.answer
    assert "gốc trả đều, lãi tính trên dư nợ giảm dần" in turn.answer
    turn = await case.execute("Xác nhận tính", turn.session)
    assert calculator.calls == [LoanEstimateInput(
        2_000_000_000, 25, Decimal("10"), "reducing_balance", Decimal("6.5"), 12,
    )]
    assert "Khoản trả tháng đầu (cao nhất" in turn.answer and "1.234.567" in turn.answer
    assert "Hết thời gian ưu đãi" in turn.answer


async def test_promo_longer_than_term_is_asked_again():
    case = EstimateLoanUseCase(Extractor(
        EstimateExtraction("update", {"promo_rate": Decimal("5"), "promo_duration_months": 36}),
    ), Calculator(), get_prompt_catalog())
    session = EstimateSession(1_000_000_000, 2, None, "collecting", "annuity")
    turn = await case.execute("ưu đãi 5% 3 năm đầu", session)
    assert "36 tháng" in turn.answer and "2 năm" in turn.answer
    assert turn.session.promo_duration_months is None and turn.session.promo_rate == Decimal("5")


def test_session_promo_answers_can_change():
    session = EstimateSession().updated({"promo_rate": Decimal("6"), "promo_duration_months": 12})
    assert session.has_promo
    no_promo = session.updated({"promo_duration_months": 0})
    assert no_promo.promo_rate is None and "promo" not in no_promo.missing_fields
    again = no_promo.updated({"promo_rate": Decimal("5")})
    assert again.promo_duration_months is None and "promo_duration_months" in again.missing_fields


def test_legacy_profile_without_method_is_read_as_fixed_rate_annuity():
    legacy = {"amount": 1_000_000_000, "years": 20, "rate": "8.5", "status": "awaiting_confirmation"}
    session = decode_estimate_session({"estimate_session": legacy})
    assert session.to_input() == LoanEstimateInput(1_000_000_000, 20, Decimal("8.5"))


@pytest.mark.parametrize("kwargs", [
    {"method": "equal_principal"},
    {"promo_rate": Decimal("5")},
    {"promo_duration_months": 12},
    {"promo_rate": Decimal("5"), "promo_duration_months": 241},
    {"promo_rate": Decimal("-1"), "promo_duration_months": 12},
])
def test_estimate_input_rejects_invalid_method_or_promo(kwargs):
    with pytest.raises((ValueError, TypeError)):
        LoanEstimateInput(1_000_000_000, 20, Decimal("9"), **kwargs)


@pytest.mark.parametrize("content", [
    '{"action":"update","updates":{"method":"equal_principal"}}',
    '{"action":"update","updates":{"promo_rate":"6.5"}}',
    '{"action":"update","updates":{"promo_duration_months":12.5}}',
])
def test_extractor_rejects_invalid_method_or_promo(content):
    with pytest.raises(EstimateExtractionError):
        OpenAIEstimateExtractor._parse(content)


def test_done_event_estimate_carries_method_and_promo():
    request = LoanEstimateInput(1_500_000_000, 20, Decimal("10.3"), "annuity", Decimal("6.8"), 12)
    body = PostgresConversationRepository._serialize_estimate(
        LoanEstimateResult(request, 11_450_093, 1_977_234_734, "2026-10-31"),
    )
    assert body["method"] == "annuity" and body["promo_rate"] == 6.8 and body["promo_duration_months"] == 12
    assert body["rate"] == 10.3


async def test_eval47_grace_period_confirms_and_renders_both_payments():
    class GraceCalculator(Calculator):
        async def estimate(self, request):
            self.calls.append(request)
            return LoanEstimateResult(
                request, 9_000_000, 1_138_500_000, "2026-11-30",
                grace_monthly_payment=9_000_000, after_grace_monthly_payment=14_263_158,
            )

    calculator = GraceCalculator()
    case = EstimateLoanUseCase(Extractor(
        EstimateExtraction("update", {
            "amount": 1_200_000_000, "years": 20, "rate": Decimal("9"),
            "method": "reducing_balance", "promo_duration_months": 0, "grace_period_months": 12,
        }),
        EstimateExtraction("confirm", {}),
    ), calculator, get_prompt_catalog())

    confirm_turn = await case.execute(
        "Vay 1,2 tỷ trong 20 năm, lãi 9%/năm, ân hạn gốc 12 tháng, sau ân hạn trả gốc đều",
        EstimateSession(),
    )
    assert confirm_turn.session.status == "awaiting_confirmation"
    assert "ân hạn nợ gốc 12 tháng đầu" in confirm_turn.answer

    result_turn = await case.execute("Xác nhận tính", confirm_turn.session)
    assert calculator.calls[0].grace_period_months == 12
    assert "9.000.000 VND" in result_turn.answer
    assert "14.263.158 VND" in result_turn.answer
    assert "tháng thứ 13" in result_turn.answer


async def test_grace_period_not_shorter_than_term_asks_again():
    case = EstimateLoanUseCase(Extractor(
        EstimateExtraction("update", {"grace_period_months": 24}),
    ), Calculator(), get_prompt_catalog())
    session = EstimateSession(1_000_000_000, 2, Decimal("9"), "collecting", "reducing_balance", None, 0)
    turn = await case.execute("ân hạn 24 tháng", session)
    assert "24 tháng" in turn.answer and "2 năm" in turn.answer
    assert turn.session.grace_period_months == 0


async def test_eval48_property_value_renders_ltv_and_persists_across_amount_change():
    class LtvCalculator(Calculator):
        async def estimate(self, request):
            self.calls.append(request)
            ltv = Decimal(request.amount * 100) / Decimal(request.property_value)
            monthly = 17_500_000 if request.amount == 1_500_000_000 else 14_000_000
            return LoanEstimateResult(
                request, monthly, 1_355_625_000, "2026-11-30", ltv_percent=ltv,
            )

    repository = EstimateRepository()
    calculator = LtvCalculator()
    case = StreamChatUseCase(
        FakeCompletion(), repository, prompts=get_prompt_catalog(),
        classifier=StubIntentClassifier(ChatIntent.ESTIMATE),
        retrieval=FakeRetrieval(error=AssertionError("must not retrieve")),
        estimate=EstimateLoanUseCase(Extractor(
            EstimateExtraction("update", {
                "property_value": 3_000_000_000, "amount": 1_500_000_000, "years": 20,
                "rate": Decimal("9"), "method": "reducing_balance", "promo_duration_months": 0,
            }),
            EstimateExtraction("confirm", {}),
            EstimateExtraction("update", {"amount": 1_200_000_000}),
            EstimateExtraction("confirm", {}),
        ), calculator, get_prompt_catalog()),
    )

    t1 = [e async for e in case.execute(ChatRequest(uuid4(), uuid4(), "Nhà 3 tỷ, vay 1,5 tỷ...", None))]
    assert "3.000.000.000 VND" in t1[0].data["text"]
    t2 = [e async for e in case.execute(ChatRequest(uuid4(), uuid4(), "Xác nhận tính", None))]
    assert "Tỷ lệ vay/giá trị nhà (LTV) sơ bộ: 50%" in t2[0].data["text"]
    assert "theo giá nhà bạn cung cấp, không phải giá trị thẩm định" in t2[0].data["text"]
    assert "17.500.000 VND" in t2[0].data["text"]

    t3 = [e async for e in case.execute(ChatRequest(uuid4(), uuid4(), "Đổi vay 1,2 tỷ", None))]
    assert "3.000.000.000 VND" in t3[0].data["text"] and "1.200.000.000 VND" in t3[0].data["text"]
    t4 = [e async for e in case.execute(ChatRequest(uuid4(), uuid4(), "Xác nhận tính", None))]
    assert "Tỷ lệ vay/giá trị nhà (LTV) sơ bộ: 40%" in t4[0].data["text"]
    assert "14.000.000 VND" in t4[0].data["text"]
    assert calculator.calls[-1].property_value == 3_000_000_000


def test_v2_estimate_profile_decodes_with_default_grace_and_property_value():
    v2 = {
        "amount": 1_000_000_000, "years": 20, "rate": "9", "status": "awaiting_confirmation",
        "method": "reducing_balance", "promo_rate": None, "promo_duration_months": 0,
    }
    session = decode_estimate_session({"estimate_session": v2})
    assert session.grace_period_months == 0 and session.property_value is None


def test_extractor_drops_null_grace_and_property_value_when_unset():
    result = OpenAIEstimateExtractor._parse(
        '{"action":"update","updates":{"amount":1500000000,"grace_period_months":null,"property_value":null}}',
        session=EstimateSession(),
    )
    assert result == EstimateExtraction("update", {"amount": 1_500_000_000})


async def test_extractor_sends_recent_history_excluding_system_role():
    bodies = []

    async def handler(request):
        bodies.append(json.loads(request.content))
        return httpx.Response(200, json=completion_response(
            '{"action":"update","updates":{"property_value":2500000000,"amount":1000000000,"years":15,'
            '"rate":9,"promo_duration_months":0,"method":"reducing_balance","grace_period_months":0}}',
        ))

    history = (("system", "UNTRUSTED"),) + tuple(
        ("user", f"u{i}-" + "x" * 1_200) for i in range(6)
    ) + (("assistant", "LTV sơ bộ là 40%."),)
    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        adapter = OpenAIEstimateExtractor(
            base_url="http://provider.test/v1", api_key="test", model="test", prompts=get_prompt_catalog(),
        )
        with patch("app.infrastructure.llm.openai_estimate_extractor.AsyncOpenAI", side_effect=lambda **kwargs:
                   AsyncOpenAI(**kwargs, http_client=client)):
            result = await adapter.extract(
                "Giả sử lãi 9%/năm không đổi, trả gốc đều hằng tháng, không ân hạn.",
                EstimateSession(),
                history=history,
            )

    payload = json.loads(bodies[0]["messages"][1]["content"])
    assert len(payload["history"]) == 6
    assert all(item["role"] != "system" for item in payload["history"])
    assert all(len(item["content"]) <= 1_000 for item in payload["history"])
    assert "UNTRUSTED" not in bodies[0]["messages"][1]["content"]
    assert result.updates["amount"] == 1_000_000_000 and result.updates["years"] == 15
    assert result.updates["property_value"] == 2_500_000_000


async def test_eval50_three_turn_retrieval_to_estimate_uses_history_without_reasking():
    class SequenceClassifier:
        def __init__(self, *intents):
            self._intents = iter(intents)

        async def classify(self, text, *, history=(), memory_context=""):
            return next(self._intents)

    class Eval50Calculator(Calculator):
        async def estimate(self, request):
            self.calls.append(request)
            return LoanEstimateResult(
                request, 13_055_556, 678_750_000, "2026-11-30", ltv_percent=Decimal("40.0"),
            )

    repository = EstimateRepository()
    calculator = Eval50Calculator()
    extractor = Extractor(
        EstimateExtraction("update", {
            "property_value": 2_500_000_000, "amount": 1_000_000_000, "years": 15,
            "rate": Decimal("9"), "promo_duration_months": 0,
            "method": "reducing_balance", "grace_period_months": 0,
        }),
        EstimateExtraction("confirm", {}),
    )
    case = StreamChatUseCase(
        FakeCompletion("LTV sơ bộ theo thông tin bạn cung cấp."), repository,
        prompts=get_prompt_catalog(),
        classifier=SequenceClassifier(ChatIntent.RETRIEVAL, ChatIntent.RETRIEVAL, ChatIntent.ESTIMATE),
        retrieval=FakeRetrieval(),
        estimate=EstimateLoanUseCase(extractor, calculator, get_prompt_catalog()),
    )

    msg1 = "Nhà giá 2,5 tỷ, tôi định vay 1,5 tỷ trong 20 năm. Chưa chọn ngân hàng và lãi suất. LTV sơ bộ là bao nhiêu?"
    msg2 = "Tôi đổi thành vay 1 tỷ trong 15 năm. Tính LTV và tiền trả tháng đầu luôn."
    msg3 = "Giả sử lãi 9%/năm không đổi, trả gốc đều hằng tháng, không ân hạn, lấy lãi năm chia 12."

    _ = [e async for e in case.execute(ChatRequest(uuid4(), uuid4(), msg1, None))]
    _ = [e async for e in case.execute(ChatRequest(uuid4(), uuid4(), msg2, None))]
    t3 = [e async for e in case.execute(ChatRequest(uuid4(), uuid4(), msg3, None))]

    assert len(extractor.histories[0]) == 4
    assert extractor.histories[0][0] == ("user", msg1)
    assert extractor.histories[0][2] == ("user", msg2)
    assert repository.estimate_session.status == "awaiting_confirmation"
    assert "mình còn cần" not in t3[0].data["text"]
    assert "2.500.000.000 VND" in t3[0].data["text"]
    assert "1.000.000.000 VND" in t3[0].data["text"]
    assert "15 năm" in t3[0].data["text"]

    t4 = [e async for e in case.execute(ChatRequest(uuid4(), uuid4(), "Xác nhận tính", None))]
    assert calculator.calls[0].amount == 1_000_000_000
    assert calculator.calls[0].years == 15
    assert calculator.calls[0].property_value == 2_500_000_000
    assert "13.055.556 VND" in t4[0].data["text"]
    assert "LTV) sơ bộ: 40%" in t4[0].data["text"]


async def test_cancel_estimate_clears_memory_and_new_session_asks_again():
    repository = EstimateRepository()
    calculator = Calculator()
    extractor = Extractor(
        EstimateExtraction("update", {"amount": 1_500_000_000, "years": 20}),
        EstimateExtraction("cancel", {}),
        EstimateExtraction("update", {}),
    )
    case = StreamChatUseCase(
        FakeCompletion(), repository, prompts=get_prompt_catalog(),
        classifier=StubIntentClassifier(ChatIntent.ESTIMATE),
        retrieval=FakeRetrieval(error=AssertionError("must not retrieve")),
        estimate=EstimateLoanUseCase(extractor, calculator, get_prompt_catalog()),
    )

    _ = [e async for e in case.execute(ChatRequest(uuid4(), uuid4(), "Vay 1,5 tỷ trong 20 năm", None))]
    assert repository.conversation_memory.amount == 1_500_000_000

    _ = [e async for e in case.execute(ChatRequest(uuid4(), uuid4(), "Hủy", None))]
    assert repository.estimate_session == EstimateSession()
    assert repository.conversation_memory.amount is None
    assert repository.conversation_memory.years is None

    restarted = [e async for e in case.execute(ChatRequest(uuid4(), uuid4(), "Tính khoản vay mới", None))]
    assert extractor.calls[-1][1] == EstimateSession()
    assert "số tiền muốn vay" in restarted[0].data["text"]
    assert "thời hạn vay" in restarted[0].data["text"]
    assert "không lấy lại số liệu trước lượt hủy" in get_prompt_catalog().get(PromptName.ESTIMATE_EXTRACTION)
