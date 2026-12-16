import asyncio
from collections.abc import AsyncIterator
from decimal import Decimal
from uuid import uuid4

import pytest

from intent_stubs import StubIntentClassifier

from app.application.use_cases.stream_chat import StreamChatUseCase
from app.domain.entities.chat_orchestration import ChatIntent
from app.domain.entities.chat_request import ChatClaim, ChatCommit, ChatRequest, ChatSnapshot
from app.domain.entities.conversation_memory import ConversationMemory
from app.domain.entities.knowledge_evidence import GroundedContext, KnowledgeEvidence
from app.domain.errors import RetrievalError
from app.domain.ports.chat_completion import ChatCompletionPort
from app.domain.ports.chat_turn_repository import ChatTurnRepository
from app.infrastructure.prompts.loader import get_prompt_catalog


class FakeRepository(ChatTurnRepository):
    def __init__(self, *, history=()):
        self.committed_answer = None
        self.committed_estimate = None
        self.state_update = None
        self.history = history
        self.conversation_memory = ConversationMemory()

    async def claim(self, request, request_hash):
        return ChatClaim("claimed", ChatSnapshot(
            0, self.history, uuid4(), uuid4(), conversation_memory=self.conversation_memory,
        ))

    async def commit(
        self, request, *, request_id, lease_token, snapshot_version, answer,
        state_update=None, estimate=None, advice=None,
    ):
        self.committed_answer = answer
        self.committed_estimate = estimate
        self.committed_advice = advice
        self.state_update = state_update
        return ChatCommit(
            {"reply": answer, "estimate": estimate, "advice": advice},
            200, uuid4(), uuid4(), snapshot_version + 1,
        )

    async def fail(self, request, *, request_id, lease_token, error_code, response_status, retryable):
        return True


class FakeCompletion(ChatCompletionPort):
    def __init__(self, answer="The rate is 70–85%."):
        self.answer = answer
        self.calls = 0
        self.knowledge_context = ""
        self.memory_context = ""
        self.history = ()
        self.guidance = ""

    async def stream_reply(self, text, *, history=(), memory_context="", guidance="", knowledge_context="") -> AsyncIterator[str]:
        self.calls += 1
        self.knowledge_context = knowledge_context
        self.memory_context = memory_context
        self.history = history
        self.guidance = guidance
        yield self.answer


class FakeRetrieval:
    def __init__(self, context=None, error=None):
        self.context = context or GroundedContext((), "", ())
        self.error = error
        self.queries = []

    async def retrieve(self, text):
        self.queries.append(text)
        if self.error is not None:
            raise self.error
        return self.context


@pytest.fixture
def grounded_context():
    item = KnowledgeEvidence(
        chunk_id=uuid4(), document_id=uuid4(), title="Lãi suất chính thức",
        source_url="https://bank.example/rates", body="Tài liệu nêu mức 8%.", score=0.9,
    )
    return GroundedContext(
        (item,), "[1] Lãi suất chính thức\nTài liệu nêu mức 8%.",
        ("[1] Lãi suất chính thức — https://bank.example/rates",),
    )


def execute(completion, retrieval, text, repository=None, *, intent=ChatIntent.RETRIEVAL, memory=None):
    repository = repository or FakeRepository()
    if memory is not None:
        repository.conversation_memory = memory
    request = ChatRequest(uuid4(), uuid4(), text, None)
    events = asyncio.run(collect(StreamChatUseCase(
        completion, repository, prompts=get_prompt_catalog(), retrieval=retrieval,
        classifier=StubIntentClassifier(intent),
    ).execute(request)))
    return events, repository


async def collect(events):
    return [event async for event in events]


def test_general_uses_model_history_and_memory_without_retrieval():
    history = (("user", "So sánh ngân hàng cho khoản vay 1 tỷ trong 20 năm."),
               ("assistant", "Bạn đã nói khoản vay 1 tỷ đồng trong 20 năm."))
    memory = ConversationMemory(amount=1_000_000_000, years=20)
    repository = FakeRepository(history=history)
    repository.conversation_memory = memory
    completion = FakeCompletion("Mình biết vì bạn đã cung cấp thông tin đó trước đó.")
    retrieval = FakeRetrieval(error=AssertionError("general must not retrieve"))
    events, repository = execute(
        completion, retrieval, "Sao bạn biết?", repository, intent=ChatIntent.GENERAL,
    )

    assert retrieval.queries == []
    assert completion.calls == 1
    assert completion.history == history
    assert completion.memory_context == memory.to_prompt_context()
    assert completion.knowledge_context == ""
    assert completion.guidance == get_prompt_catalog().get("general_guidance")
    assert "ngoài phạm vi" in completion.guidance
    assert repository.committed_answer == completion.answer
    assert [event.event for event in events] == ["delta", "done"]
    assert repository.state_update.intent == "general"
    assert repository.committed_estimate is None
    assert events[-1].data["estimate"] is None


@pytest.mark.parametrize("text", [
    "Lãi suất vay mua nhà bao nhiêu?", "Tôi muốn vay 10 tỷ", "Còn ngân hàng đó thì sao?",
])
def test_missing_evidence_never_calls_model_or_starts_slot_collection(text):
    completion = FakeCompletion()
    retrieval = FakeRetrieval()
    events, repository = execute(completion, retrieval, text)
    assert "chưa tìm thấy tài liệu đã được duyệt" in repository.committed_answer
    assert "70–85%" not in repository.committed_answer
    assert "thời hạn vay" not in repository.committed_answer
    assert completion.calls == 0
    assert retrieval.queries == [text]
    assert [event.event for event in events] == ["delta", "done"]
    assert repository.state_update.intent == "retrieval"
    assert repository.committed_estimate is None
    assert events[-1].data["estimate"] is None


@pytest.mark.parametrize("retrieval, code", [
    (None, "RETRIEVAL_NOT_CONFIGURED"),
    (FakeRetrieval(error=RuntimeError("private details")), "RETRIEVAL_UNAVAILABLE"),
    (FakeRetrieval(error=TimeoutError()), "RETRIEVAL_TIMEOUT"),
])
def test_unavailable_retrieval_fails_closed(retrieval, code):
    completion = FakeCompletion()
    repository = FakeRepository()
    with pytest.raises(RetrievalError) as caught:
        execute(completion, retrieval, "Hồ sơ cần gì?", repository)
    assert caught.value.code == code
    assert completion.calls == 0
    assert repository.committed_answer is None
    assert "private details" not in str(caught.value)


def test_grounded_response_places_model_disclaimer_before_system_source_footer(grounded_context):
    model_answer = (
        "Tài liệu đã duyệt nêu mức 8%. [1]\n\n"
        "Lưu ý: Thông tin chỉ mang tính tham khảo; bạn nên xác nhận điều kiện áp dụng trực tiếp với ngân hàng."
    )
    completion = FakeCompletion(model_answer)
    retrieval = FakeRetrieval(grounded_context)
    events, repository = execute(completion, retrieval, "Chào bạn, lãi suất bao nhiêu?")

    assert completion.calls == 1
    assert len(retrieval.queries) == 1
    assert "Tài liệu nêu mức 8%." in completion.knowledge_context
    assert repository.committed_answer == (
        model_answer + "\n\nNguồn tham khảo: [1] Lãi suất chính thức — https://bank.example/rates"
    )
    assert any(event.event == "delta" and "Nguồn tham khảo" in event.data.get("text", "") for event in events)
    assert "".join(event.data["text"] for event in events if event.event == "delta") == repository.committed_answer


def test_retrieval_guidance_requires_model_generated_disclaimer_before_footer():
    from app.domain.ports.prompt_catalog import PromptName

    guidance = get_prompt_catalog().get(PromptName.RETRIEVAL_GUIDANCE)
    assert "một câu disclaimer ngắn" in guidance
    assert "Lưu ý:" in guidance
    assert "trước phần nguồn tham khảo do ứng dụng nối thêm" in guidance
    assert "không tự tạo danh mục nguồn" in guidance


def test_general_model_answer_does_not_receive_retrieval_disclaimer_or_source_footer():
    answer = "Xin chào! Mình có thể hỗ trợ thông tin vay mua nhà."
    completion = FakeCompletion(answer)
    events, repository = execute(
        completion, FakeRetrieval(), "Xin chào", intent=ChatIntent.GENERAL,
    )

    assert repository.committed_answer == answer
    assert "Lưu ý:" not in repository.committed_answer
    assert "Nguồn tham khảo:" not in repository.committed_answer
    assert completion.calls == 1
    assert completion.knowledge_context == ""
    assert [event.event for event in events] == ["delta", "done"]


def test_no_evidence_reply_does_not_receive_model_disclaimer_or_footer():
    completion = FakeCompletion()
    events, repository = execute(completion, FakeRetrieval(), "Hồ sơ vay cần gì?")

    assert "chưa tìm thấy tài liệu đã được duyệt" in repository.committed_answer
    assert "Lưu ý:" not in repository.committed_answer
    assert "Nguồn tham khảo:" not in repository.committed_answer
    assert completion.calls == 0
    assert [event.event for event in events] == ["delta", "done"]


def test_deterministic_estimate_reply_does_not_receive_retrieval_disclaimer_or_footer(grounded_context):
    class EstimateStub:
        async def execute(self, text, session, *, history=()):
            from types import SimpleNamespace
            return SimpleNamespace(handled=True, answer="Ước tính trả góp: 10 triệu đồng.", session=session, result=None)

    repository = FakeRepository()
    request = ChatRequest(uuid4(), uuid4(), "Tính khoản vay", None)
    events = asyncio.run(collect(StreamChatUseCase(
        FakeCompletion(), repository, prompts=get_prompt_catalog(),
        retrieval=FakeRetrieval(grounded_context), classifier=StubIntentClassifier(ChatIntent.ESTIMATE),
        estimate=EstimateStub(),
    ).execute(request)))

    assert repository.committed_answer == "Ước tính trả góp: 10 triệu đồng."
    assert "Lưu ý:" not in repository.committed_answer
    assert "Nguồn tham khảo:" not in repository.committed_answer
    assert [event.event for event in events] == ["delta", "done"]
    assert events[-1].data["reply"] == repository.committed_answer


def test_disclaimerless_model_answer_is_not_rewritten_by_the_application(grounded_context):
    model_answer = "Tài liệu đã duyệt nêu mức 8%. [1]"
    _, repository = execute(FakeCompletion(model_answer), FakeRetrieval(grounded_context), "Lãi suất?")

    # The app owns citation metadata/footer only; disclaimer generation is best-effort prompt behavior.
    assert repository.committed_answer.startswith(model_answer)
    assert "Nguồn tham khảo:" in repository.committed_answer
    assert "Lưu ý:" not in repository.committed_answer


def test_grounded_response_omits_uncited_sources_from_footer(grounded_context):
    second = KnowledgeEvidence(
        chunk_id=uuid4(), document_id=uuid4(), title="Điều kiện vay",
        source_url="https://bank.example/eligibility", body="Có điều kiện thu nhập.", score=0.8,
    )
    context = GroundedContext(
        (*grounded_context.evidence, second), grounded_context.prompt_context,
        (*grounded_context.citations, "[2] Điều kiện vay — https://bank.example/eligibility"),
    )
    completion = FakeCompletion("Mức lãi suất là 8%. [1]")
    _, repository = execute(completion, FakeRetrieval(context), "Lãi suất bao nhiêu?")
    assert "Nguồn tham khảo: [1] Lãi suất chính thức — https://bank.example/rates" in repository.committed_answer
    assert "Điều kiện vay" not in repository.committed_answer


def test_grounded_response_omits_footer_for_unknown_only_citation(grounded_context):
    completion = FakeCompletion("Mức lãi suất là 8%. [9]")
    _, repository = execute(completion, FakeRetrieval(grounded_context), "Lãi suất bao nhiêu?")
    assert "Nguồn tham khảo:" not in repository.committed_answer
    assert "[9]" in repository.committed_answer


def test_grounded_response_keeps_multiple_valid_citations_once(grounded_context):
    second = KnowledgeEvidence(
        chunk_id=uuid4(), document_id=uuid4(), title="Điều kiện vay",
        source_url=None, body="Có điều kiện thu nhập.", score=0.8,
    )
    context = GroundedContext(
        (*grounded_context.evidence, second), grounded_context.prompt_context,
        (*grounded_context.citations, "[2] Điều kiện vay"),
    )
    completion = FakeCompletion("Điều kiện được nêu. [2] Lãi suất là 8%. [1] [2]")
    _, repository = execute(completion, FakeRetrieval(context), "Thông tin vay?")
    assert repository.committed_answer.endswith(
        "Nguồn tham khảo: [1] Lãi suất chính thức — https://bank.example/rates; [2] Điều kiện vay"
    )


def test_followups_use_history_without_workflow_state(grounded_context):
    history = (("user", "Lãi suất vay mua nhà ngân hàng A?"), ("assistant", "Câu trả lời cũ"))
    repository = FakeRepository(history=history)
    completion = FakeCompletion("Theo tài liệu...")
    retrieval = FakeRetrieval(grounded_context)
    execute(completion, retrieval, "Còn ngân hàng đó thì sao?", repository)
    assert "Lãi suất vay mua nhà ngân hàng A?" in retrieval.queries[0]
    assert "Câu trả lời cũ" not in retrieval.queries[0]
    assert completion.history == history
    assert repository.state_update.intent == "retrieval"


def test_structured_memory_reaches_classifier_retrieval_and_completion(grounded_context):
    memory = ConversationMemory(amount=1_000_000_000, years=20, user_provided_rate=Decimal("8.5"))
    classifier = StubIntentClassifier(ChatIntent.RETRIEVAL)
    completion = FakeCompletion("Theo tài liệu...")
    retrieval = FakeRetrieval(grounded_context)
    repository = FakeRepository()
    repository.conversation_memory = memory

    events = asyncio.run(collect(StreamChatUseCase(
        completion, repository, prompts=get_prompt_catalog(), retrieval=retrieval,
        classifier=classifier,
    ).execute(ChatRequest(uuid4(), uuid4(), "Còn lãi suất thì sao?", None))))

    assert events[-1].event == "done"
    assert classifier.memory_contexts == [memory.to_prompt_context()]
    assert memory.to_prompt_context() in retrieval.queries[0]
    assert completion.memory_context == memory.to_prompt_context()


def test_blank_prompt_context_is_not_usable_evidence(grounded_context):
    completion = FakeCompletion()
    execute(completion, FakeRetrieval(GroundedContext(grounded_context.evidence, " ", ())), "Hồ sơ vay?")
    assert completion.calls == 0


def test_eval35_retrieval_rejects_ungrounded_calculation_like_150_months(grounded_context, caplog):
    draft = (
        "Không thể khẳng định. Con số 12 triệu/tháng chỉ là phép chia tiền gốc 1,8 tỷ cho 150 tháng. [1]"
    )
    completed = False

    class FragmentedCompletion(ChatCompletionPort):
        async def stream_reply(self, text, **kwargs):
            nonlocal completed
            yield draft[:35]
            yield draft[35:]
            completed = True

    repository = FakeRepository()
    request = ChatRequest(
        uuid4(), uuid4(), "Vay 1,8 tỷ trong 25 năm thì chắc chắn mỗi tháng trả đúng 12 triệu?", None,
    )

    async def run():
        out = []
        async for event in StreamChatUseCase(
            FragmentedCompletion(), repository, prompts=get_prompt_catalog(),
            retrieval=FakeRetrieval(grounded_context), classifier=StubIntentClassifier(ChatIntent.RETRIEVAL),
        ).execute(request):
            assert completed, "Do not emit unvalidated retrieval fragments"
            out.append(event)
        return out

    events = asyncio.run(run())
    assert [event.event for event in events] == ["delta", "done"]
    assert "150 tháng" not in repository.committed_answer
    assert "150" not in repository.committed_answer
    assert not any(char.isdigit() for char in repository.committed_answer)
    assert "Nguồn tham khảo:" not in repository.committed_answer
    assert "RETRIEVAL_NUMBER_MISMATCH" in caplog.text
    assert "150 tháng" not in caplog.text


def test_retrieval_allows_numbers_from_question_user_history_sources_lists_and_ranges():
    item = KnowledgeEvidence(
        chunk_id=uuid4(), document_id=uuid4(), title="Quy định Thông tư 39/2016/TT-NHNN",
        source_url="https://bank.example/tt39",
        body="Độ tuổi 15-18 tuổi theo Điều 7, cập nhật 2026-11-16, lãi suất 8%.", score=0.9,
    )
    context = GroundedContext(
        (item,),
        "[1] Quy định Thông tư 39/2016/TT-NHNN\nĐộ tuổi 15-18 tuổi theo Điều 7, cập nhật 2026-11-16, lãi suất 8%.",
        ("[1] Quy định Thông tư 39/2016/TT-NHNN — https://bank.example/tt39",),
    )
    answer = (
        "1. Với nhà 3 tỷ và khoản vay 1,8 tỷ trong 25 năm, bạn cần xem Điều 7 Thông tư 39/2016/TT-NHNN. [1]\n"
        "2. Tài liệu ngày 16/11/2026 nêu nhóm từ 15 đến 18 tuổi và mức 8%."
    )
    repository = FakeRepository(history=(("user", "Nhà giá 3 tỷ"), ("assistant", "Đã ghi nhận.")))
    _, repository = execute(
        FakeCompletion(answer), FakeRetrieval(context),
        "Vay 1,8 tỷ trong 25 năm có được không?", repository,
    )
    assert repository.committed_answer.startswith(answer)
    assert "Nguồn tham khảo:" in repository.committed_answer


def test_retrieval_does_not_trust_numbers_from_prior_assistant_turns(grounded_context):
    repository = FakeRepository(history=(
        ("user", "Lãi suất thế nào?"),
        ("assistant", "Khoảng 150 tháng và 6 triệu mỗi tháng."),
    ))
    _, repository = execute(
        FakeCompletion("Mỗi tháng trả khoảng 6 triệu trong 150 tháng. [1]"),
        FakeRetrieval(grounded_context),
        "Nhắc lại giúp mình.",
        repository,
    )
    assert "150" not in repository.committed_answer
    assert "6 triệu" not in repository.committed_answer


@pytest.mark.parametrize("answer, expected", [
    ("Bước 2: nộp hồ sơ.", True),
    ("Giai đoạn 3: thẩm định tài sản bảo đảm.", True),
    ("Lượt 1: chuẩn bị giấy tờ.", True),
    ("Khoảng 2 tuần là có kết quả.", True),
    ("Trong năm đầu tiên (12 tháng), phí áp dụng theo hợp đồng.", True),
    ("Ưu đãi năm đầu (12 tháng) theo chính sách.", True),
    ("Thời hạn vay tối đa 35 năm, phí 1-3% trong 5 năm đầu.", True),
    ("Thời hạn tối đa 35 năm, tức 420 tháng.", False),
    ("Phép chia tiền gốc cho 150 tháng.", False),
    ("Mỗi tháng trả khoảng 8.876.712 đồng.", False),
    ("Phí trả trước là 2.000.000 đ.", False),
    ("Lãi suất cố định 6%/năm.", False),
])
def test_retrieval_number_guard_skips_ordinals_and_blocks_computed_terms(answer, expected):
    from app.application.use_cases.bank_compare_numbers import retrieval_numbers_match

    sources = ("Thời hạn vay tối đa 35 năm. Phí trả nợ trước hạn 1-3% trong 5 năm đầu.",)
    assert retrieval_numbers_match(answer, sources=sources) is expected


def _run_retrieval(grounded_context, answers):
    class SequencedCompletion(ChatCompletionPort):
        def __init__(self):
            self.answers, self.guidances = list(answers), []

        async def stream_reply(self, text, *, guidance="", **kwargs):
            self.guidances.append(guidance)
            answer = self.answers.pop(0)
            if isinstance(answer, Exception):
                raise answer
            yield answer

    completion, repository = SequencedCompletion(), FakeRepository()

    async def run():
        return [event async for event in StreamChatUseCase(
            completion, repository, prompts=get_prompt_catalog(),
            retrieval=FakeRetrieval(grounded_context), classifier=StubIntentClassifier(ChatIntent.RETRIEVAL),
        ).execute(ChatRequest(uuid4(), uuid4(), "Phí trả trước tính thế nào?", None))]

    events = asyncio.run(run())
    assert events[-1].event == "done"
    return completion, repository


def test_retrieval_rewrites_once_when_the_first_draft_invents_a_number(grounded_context):
    completion, repository = _run_retrieval(grounded_context, [
        "Ví dụ trả trước 123 triệu thì phí 7 triệu.", "Phí tính trên phần gốc trả trước, theo hợp đồng."])
    assert repository.committed_answer.startswith("Phí tính trên phần gốc trả trước")
    assert len(completion.guidances) == 2
    assert "Chỉ nêu con số có nguyên văn" in completion.guidances[1]
    assert "Chỉ nêu con số có nguyên văn" not in completion.guidances[0]


def test_retrieval_falls_back_when_the_rewrite_also_fails(grounded_context):
    from app.domain.ports.chat_completion import ChatProviderUnavailable

    for second in ("Phí 9 triệu.", "", ChatProviderUnavailable(code="MODEL_UNAVAILABLE")):
        _, repository = _run_retrieval(grounded_context, ["Phí 7 triệu.", second])
        assert "không đưa số phỏng đoán" in repository.committed_answer
