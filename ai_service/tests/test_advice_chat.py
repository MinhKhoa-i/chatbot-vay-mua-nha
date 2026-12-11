from uuid import uuid4

import pytest
from intent_stubs import StubIntentClassifier

from app.application.use_cases.advise_loan import CollectAdviceProfileUseCase
from app.application.use_cases.estimate_loan import EstimateLoanUseCase
from app.application.use_cases.stream_chat import StreamChatUseCase
from app.domain.entities.advice_profile import AdviceExtraction, AdviceProfile
from app.domain.entities.chat_orchestration import ChatIntent
from app.domain.entities.chat_request import ChatClaim, ChatCommit, ChatRequest, ChatSnapshot
from app.domain.entities.conversation_memory import ConversationMemory
from app.domain.entities.estimate_session import EstimateExtraction, EstimateSession
from app.domain.entities.knowledge_evidence import GroundedContext, KnowledgeEvidence
from app.infrastructure.prompts.loader import get_prompt_catalog
from test_chat_grounding import FakeCompletion, FakeRepository, FakeRetrieval


class FakeAdviceExtractor:
    def __init__(self, *extractions: AdviceExtraction) -> None:
        self._extractions = iter(extractions)
        self.calls: list[tuple[str, AdviceProfile, tuple[tuple[str, str], ...]]] = []

    async def extract(self, text: str, profile: AdviceProfile, *, history=()) -> AdviceExtraction:
        self.calls.append((text, profile, history))
        return next(self._extractions)


class StatefulAdviceRepository(FakeRepository):
    def __init__(
        self,
        *,
        memory: ConversationMemory | None = None,
        estimate_session: EstimateSession | None = None,
    ) -> None:
        super().__init__()
        self.advice_profile = AdviceProfile()
        self.estimate_session = estimate_session or EstimateSession()
        self.conversation_memory = memory or ConversationMemory()
        self.version = 0

    async def claim(self, request, request_hash):
        return ChatClaim(
            "claimed",
            ChatSnapshot(
                self.version,
                self.history,
                uuid4(),
                uuid4(),
                estimate_session=self.estimate_session,
                advice_profile=self.advice_profile,
                conversation_memory=self.conversation_memory,
            ),
        )

    async def commit(
        self,
        request,
        *,
        request_id,
        lease_token,
        snapshot_version,
        answer,
        state_update=None,
        estimate=None,
    ):
        self.committed_answer = answer
        self.state_update = state_update
        self.version = snapshot_version + 1
        self.history = self.history + (("user", request.text), ("assistant", answer))
        if state_update is not None and state_update.estimate_session is not None:
            self.estimate_session = state_update.estimate_session
        if state_update is not None and state_update.advice_profile is not None:
            self.advice_profile = state_update.advice_profile
        return ChatCommit({"reply": answer, "estimate": estimate}, 200, uuid4(), uuid4(), self.version)


class RoutingStubClassifier(StubIntentClassifier):
    def __init__(self, mapping: dict[str, ChatIntent]) -> None:
        super().__init__(ChatIntent.RETRIEVAL)
        self._mapping = mapping

    async def classify(self, text: str, *, history=(), memory_context="") -> ChatIntent:
        self.calls.append((text, history))
        self.memory_contexts.append(memory_context)
        return self._mapping.get(text, ChatIntent.RETRIEVAL)


@pytest.mark.parametrize("message,expected", [
    ("cho tôi lời khuyên", ChatIntent.ADVICE),
    ("có nên vay không", ChatIntent.ADVICE),
    ("tôi vay được không", ChatIntent.ADVICE),
    ("vay vậy có rủi ro gì", ChatIntent.ADVICE),
    ("thu nhập 30 triệu vay 2 tỷ có ổn không", ChatIntent.ADVICE),
    ("vay 2 tỷ 20 năm trả bao nhiêu", ChatIntent.ESTIMATE),
    ("ngân hàng nào lợi nhất", ChatIntent.BANK_COMPARE),
])
async def test_intent_examples_and_prompt_cover_advice_boundaries(message, expected):
    prompt = get_prompt_catalog().get("intent_classification")
    for snippet in (
        "cho tôi lời khuyên",
        "có nên vay không",
        "tôi vay được không",
        "vay vậy có rủi ro gì",
        "thu nhập 30 triệu vay 2 tỷ có ổn không",
        "vay 2 tỷ 20 năm trả bao nhiêu",
        "ngân hàng nào lợi nhất",
    ):
        assert snippet in prompt.lower()

    classifier = RoutingStubClassifier({message: expected})
    assert await classifier.classify(message) == expected


async def test_advice_profile_persists_across_three_turns_with_knowledge_interruption():
    prompts = get_prompt_catalog()
    extractor = FakeAdviceExtractor(
        AdviceExtraction("update", {"amount": 3_000_000_000, "years": 20}),
        AdviceExtraction("unrelated", {}),
        AdviceExtraction("update", {"monthly_income": 40_000_000, "monthly_expenses": 12_000_000}),
        AdviceExtraction("update", {"dependents": 1, "property_value": 4_500_000_000}),
    )
    classifier = RoutingStubClassifier({
        "Tôi muốn vay 3 tỷ trong 20 năm, cho tôi lời khuyên": ChatIntent.ADVICE,
        "Thủ tục tất toán trước hạn cần giấy tờ gì?": ChatIntent.RETRIEVAL,
    })
    evidence = GroundedContext(
        evidence=(KnowledgeEvidence(uuid4(), uuid4(), "Tất toán", None, "Cần đơn đề nghị tất toán và CCCD.", 0.9),),
        prompt_context="[1] Cần đơn đề nghị tất toán và CCCD.",
        citations=("Tất toán",),
    )
    repository = StatefulAdviceRepository()
    completion = FakeCompletion(answer="Bạn cần nộp đơn đề nghị tất toán và CCCD [1].")
    retrieval = FakeRetrieval(context=evidence)
    use_case = StreamChatUseCase(
        completion,
        repository,
        prompts=prompts,
        classifier=classifier,
        retrieval=retrieval,
        advice=CollectAdviceProfileUseCase(extractor, prompts),
    )
    conversation_id = uuid4()

    async def send(text: str) -> str:
        events = [
            event async for event in use_case.execute(
                ChatRequest(conversation_id, uuid4(), text, None)
            )
        ]
        assert events[-1].event == "done"
        return events[-1].data["reply"]

    # Lượt 1: tách amount/years, hỏi thu nhập trước
    reply1 = await send("Tôi muốn vay 3 tỷ trong 20 năm, cho tôi lời khuyên")
    assert repository.advice_profile.amount == 3_000_000_000
    assert repository.advice_profile.years == 20
    assert repository.advice_profile.next_questions() == ("monthly_income",)
    assert "thu nhập" in reply1.lower()
    assert completion.calls == 0

    # Câu hỏi kiến thức chen giữa: trả lời bằng retrieval, KHÔNG làm mất hồ sơ
    reply_mid = await send("Thủ tục tất toán trước hạn cần giấy tờ gì?")
    assert "tất toán" in reply_mid.lower()
    assert repository.state_update.intent == ChatIntent.RETRIEVAL
    assert repository.advice_profile.amount == 3_000_000_000
    assert repository.advice_profile.years == 20
    assert repository.advice_profile.status == "collecting"

    # Lượt 2: bổ sung thu nhập & chi tiêu → hỏi dependents và property_value
    reply2 = await send("lương tôi 40 triệu, chi tiêu khoảng 12 triệu")
    assert repository.advice_profile.monthly_income == 40_000_000
    assert repository.advice_profile.monthly_expenses == 12_000_000
    assert repository.advice_profile.next_questions() == ("dependents", "property_value")
    assert "người phụ thuộc" in reply2.lower() and "giá trị căn nhà" in reply2.lower()

    # Lượt 3: bổ sung tiếp → vẫn giữ đủ các trường từ lượt 1 và lượt 2
    reply3 = await send("1 người phụ thuộc, nhà giá 4,5 tỷ")
    assert repository.advice_profile.amount == 3_000_000_000
    assert repository.advice_profile.years == 20
    assert repository.advice_profile.monthly_income == 40_000_000
    assert repository.advice_profile.monthly_expenses == 12_000_000
    assert repository.advice_profile.dependents == 1
    assert repository.advice_profile.property_value == 4_500_000_000
    assert repository.advice_profile.next_questions() == ("own_capital", "age")
    assert "vốn tự có" in reply3.lower() and "độ tuổi" in reply3.lower()


async def test_advice_seeds_from_conversation_memory_and_handles_cancel():
    prompts = get_prompt_catalog()
    extractor = FakeAdviceExtractor(
        AdviceExtraction("update", {}),
        AdviceExtraction("cancel", {}),
    )
    memory = ConversationMemory(
        amount=2_500_000_000,
        years=15,
        property_value=4_000_000_000,
        source_seq=1,
    )
    repository = StatefulAdviceRepository(memory=memory)
    use_case = StreamChatUseCase(
        FakeCompletion(),
        repository,
        prompts=prompts,
        classifier=StubIntentClassifier(ChatIntent.ADVICE),
        retrieval=FakeRetrieval(),
        advice=CollectAdviceProfileUseCase(extractor, prompts),
    )
    conversation_id = uuid4()

    events1 = [
        event async for event in use_case.execute(
            ChatRequest(conversation_id, uuid4(), "Cho tôi lời khuyên nhé", None)
        )
    ]
    assert events1[-1].event == "done"
    assert repository.advice_profile.amount == 2_500_000_000
    assert repository.advice_profile.years == 15
    assert repository.advice_profile.property_value == 4_000_000_000
    assert "thu nhập" in events1[-1].data["reply"].lower()

    events2 = [
        event async for event in use_case.execute(
            ChatRequest(conversation_id, uuid4(), "Thôi hủy tư vấn", None)
        )
    ]
    assert events2[-1].event == "done"
    assert repository.advice_profile == AdviceProfile()
    assert "hủy" in events2[-1].data["reply"].lower()


async def test_completed_advice_transitions_to_advised_and_preserves_fields_on_followup():
    prompts = get_prompt_catalog()
    extractor = FakeAdviceExtractor(
        AdviceExtraction("update", {
            "amount": 3_000_000_000,
            "years": 20,
            "monthly_income": 40_000_000,
            "monthly_expenses": 12_000_000,
            "dependents": 1,
            "property_value": 4_500_000_000,
            "own_capital": 1_500_000_000,
            "age": 35,
            "income_type": "luong_on_dinh",
        }),
        AdviceExtraction("update", {"years": 25}),
    )
    repository = StatefulAdviceRepository()
    use_case = StreamChatUseCase(
        FakeCompletion(),
        repository,
        prompts=prompts,
        classifier=StubIntentClassifier(ChatIntent.ADVICE),
        retrieval=FakeRetrieval(),
        advice=CollectAdviceProfileUseCase(extractor, prompts),
    )
    cid = uuid4()

    events1 = [e async for e in use_case.execute(ChatRequest(cid, uuid4(), "full profile", None))]
    assert events1[-1].event == "done"
    assert repository.advice_profile.status == "advised"
    assert not repository.advice_profile.active

    # Follow-up advice turn must reuse persisted advised profile, not wipe it from ConversationMemory
    events2 = [e async for e in use_case.execute(ChatRequest(cid, uuid4(), "đổi thành 25 năm", None))]
    assert events2[-1].event == "done"
    assert repository.advice_profile.years == 25
    assert repository.advice_profile.monthly_income == 40_000_000
    assert repository.advice_profile.age == 35
    assert repository.advice_profile.status == "advised"


async def test_switching_from_active_estimate_to_advice_deactivates_stale_estimate():
    prompts = get_prompt_catalog()

    class UnrelatedEstimateExtractor:
        async def extract(self, text, session, *, history=()):
            return EstimateExtraction("unrelated", {})

    class DummyCalculator:
        async def estimate(self, request):
            raise AssertionError("calculator should not be called")

    advice_extractor = FakeAdviceExtractor(
        AdviceExtraction("update", {"amount": 2_000_000_000, "years": 20}),
        AdviceExtraction("update", {"monthly_income": 30_000_000}),
    )
    repository = StatefulAdviceRepository(
        estimate_session=EstimateSession(amount=1_000_000_000, status="collecting"),
    )
    use_case = StreamChatUseCase(
        FakeCompletion(),
        repository,
        prompts=prompts,
        classifier=StubIntentClassifier(ChatIntent.ADVICE),
        retrieval=FakeRetrieval(),
        estimate=EstimateLoanUseCase(UnrelatedEstimateExtractor(), DummyCalculator(), prompts),
        advice=CollectAdviceProfileUseCase(advice_extractor, prompts),
    )
    cid = uuid4()

    events1 = [e async for e in use_case.execute(ChatRequest(cid, uuid4(), "Vay 2 tỷ 20 năm cho lời khuyên", None))]
    assert events1[-1].event == "done"
    assert repository.estimate_session == EstimateSession()
    assert repository.advice_profile.amount == 2_000_000_000

    events2 = [e async for e in use_case.execute(ChatRequest(cid, uuid4(), "thu nhập 30 triệu", None))]
    assert events2[-1].event == "done"
    assert repository.advice_profile.monthly_income == 30_000_000
