import copy
import json
from decimal import Decimal
from uuid import uuid4

import pytest
from intent_stubs import StubIntentClassifier

from app.application.use_cases.advice_numbers import render_advice_fallback
from app.application.use_cases.advise_loan import AdviseUseCase
from app.application.use_cases.estimate_loan import EstimateLoanUseCase
from app.application.use_cases.stream_chat import StreamChatUseCase
from app.domain.entities.advice_profile import AdviceExtraction, AdviceProfile
from app.domain.entities.bank_rank import BankRankResult, ExcludedBank, RankedBank
from app.domain.entities.chat_orchestration import ChatIntent
from app.domain.entities.chat_request import ChatClaim, ChatCommit, ChatRequest, ChatSnapshot
from app.domain.entities.conversation_memory import ConversationMemory
from app.domain.entities.estimate_session import EstimateExtraction, EstimateSession
from app.domain.entities.knowledge_evidence import GroundedContext, KnowledgeEvidence
from app.domain.entities.loan_advice import LoanAdviceInput, LoanAdviceResult
from app.domain.entities.loan_estimate import LoanEstimateResult
from app.domain.ports.prompt_catalog import PromptName
from app.infrastructure.prompts.loader import get_prompt_catalog
from test_advice_numbers import FACTS as STANDARD_ADVICE_FACTS
from test_chat_grounding import FakeCompletion, FakeRepository, FakeRetrieval


def _base_advise_payload(
    *, rating="rui_ro_cao", missing_fields=None, income=40_000_000, rate=10.0, property_value=4_500_000_000,
):
    payload = copy.deepcopy(STANDARD_ADVICE_FACTS)
    payload.pop("profile", None)
    payload.pop("ranked_banks", None)
    payload["rating"] = rating
    payload["input"]["rate"] = rate
    payload["input"]["monthly_income"] = income
    payload["input"]["property_value"] = property_value
    if missing_fields is not None:
        payload["missing_fields"] = list(missing_fields)
    if income is None:
        payload["income_scenarios"] = []
        payload["residual_monthly"] = None
        payload["reasons"] = ["THIEU_THU_NHAP"]
        for scenario in payload["rate_scenarios"]:
            scenario["dti_percent"] = None
    if property_value is None:
        payload["ltv_percent"] = None
        payload["upfront_costs"] = None
    return payload


def _ranked_bank(bank_id: str, short_name: str, first_payment: int = 26_991_779) -> RankedBank:
    return RankedBank(
        id=bank_id,
        short_name=short_name,
        package_name=f"Gói vay {short_name}",
        total_cost=3_910_019_536,
        total_interest=3_910_019_536,
        prepay_fee=0,
        prepay_fee_known=True,
        prepay_fee_is_upper_bound=False,
        first_payment=first_payment,
        floating_rate=Decimal("10.0"),
        floating_rate_assumed=True,
    )


class FakeAdviceExtractor:
    def __init__(self, *extractions: AdviceExtraction) -> None:
        self._extractions = iter(extractions)
        self.calls: list[tuple[str, AdviceProfile, tuple[tuple[str, str], ...]]] = []

    async def extract(self, text: str, profile: AdviceProfile, *, history=()) -> AdviceExtraction:
        self.calls.append((text, profile, history))
        return next(self._extractions)


class FakeLoanAdvisor:
    def __init__(self, payload_factory=None) -> None:
        self._payload_factory = payload_factory
        self.calls: list[LoanAdviceInput] = []

    async def advise(self, request: LoanAdviceInput) -> LoanAdviceResult:
        self.calls.append(request)
        if self._payload_factory is not None:
            payload = self._payload_factory(request)
        else:
            missing = [] if request.monthly_income is not None else ["monthly_income"]
            rating = "chua_du_thong_tin" if request.monthly_income is None else "rui_ro_cao"
            payload = _base_advise_payload(
                rating=rating,
                missing_fields=missing,
                income=request.monthly_income,
                rate=float(request.rate) if request.rate is not None else 10.0,
                property_value=request.property_value,
            )
            payload["input"]["amount"] = request.amount
            payload["input"]["years"] = request.years
        return LoanAdviceResult(
            payload=payload,
            rating=payload["rating"],
            reasons=tuple(payload["reasons"]),
            missing_fields=tuple(payload["missing_fields"]),
            updated_at=payload["updated_at"],
        )


class FakeBankRanker:
    def __init__(self, result: BankRankResult | None = None) -> None:
        self.result = result or BankRankResult(
            ranked=(
                _ranked_bank("bidv", "BIDV"),
                _ranked_bank("vietcombank", "Vietcombank"),
                _ranked_bank("techcombank", "Techcombank"),
                _ranked_bank("vpbank", "VPBank"),
            ),
            excluded=(),
            assumptions={"floating_rate": Decimal("10.0")},
            updated_at="2026-12-08",
            is_sample=True,
        )
        self.calls = []

    async def rank(self, request):
        self.calls.append(request)
        return self.result


class FakeAdviceRetrieval:
    def __init__(self, context: GroundedContext | None = None) -> None:
        self.context = context or GroundedContext((), "", ())
        self.calls: list[tuple[str, tuple[str, ...] | None]] = []

    async def retrieve(self, text: str, *, bank_codes: tuple[str, ...] | None = None) -> GroundedContext:
        self.calls.append((text, bank_codes))
        return self.context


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
        self.committed_advice = None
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
        advice=None,
    ):
        self.committed_answer = answer
        self.committed_estimate = estimate
        self.committed_advice = advice
        self.state_update = state_update
        self.version = snapshot_version + 1
        self.history = self.history + (("user", request.text), ("assistant", answer))
        if state_update is not None and state_update.estimate_session is not None:
            self.estimate_session = state_update.estimate_session
        if state_update is not None and state_update.advice_profile is not None:
            self.advice_profile = state_update.advice_profile
        if state_update is not None and state_update.conversation_memory is not None:
            self.conversation_memory = state_update.conversation_memory
        return ChatCommit(
            {"reply": answer, "estimate": estimate, "advice": advice},
            200, uuid4(), uuid4(), self.version,
        )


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


async def test_full_profile_calls_advise_and_rank_returns_advice_card_and_verified_reply():
    prompts = get_prompt_catalog()
    extractor = FakeAdviceExtractor(AdviceExtraction("update", {
        "amount": 3_000_000_000,
        "years": 20,
        "monthly_income": 40_000_000,
        "monthly_expenses": 12_000_000,
        "dependents": 1,
        "property_value": 4_500_000_000,
        "own_capital": 1_500_000_000,
        "age": 35,
        "income_type": "luong_on_dinh",
        "emergency_savings": 300_000_000,
    }))
    advisor = FakeLoanAdvisor()
    ranker = FakeBankRanker()
    advice_retrieval = FakeAdviceRetrieval(GroundedContext(
        evidence=(KnowledgeEvidence(uuid4(), uuid4(), "Hồ sơ vay", "https://bank.test/docs", "Cần CCCD và bảng lương.", 0.9),),
        prompt_context="[1] Hồ sơ vay — https://bank.test/docs\nCần CCCD và bảng lương.",
        citations=("[1] Hồ sơ vay — https://bank.test/docs",),
    ))
    llm_reply = (
        "1. Đánh giá nhanh: Khoản vay thuộc mức rủi ro cao.\n"
        "2. Phân tích rủi ro: Với lãi cơ sở 10%/năm, tháng đầu trả 28.950.649 đ (DTI 72,38%).\n"
        "5. Hồ sơ cần chuẩn bị: Cần CCCD và bảng lương [1].\n"
        "7. Lưu ý: Chỉ mang tính tham khảo, vui lòng xác nhận với ngân hàng."
    )
    completion = FakeCompletion(answer=llm_reply)
    repository = StatefulAdviceRepository()
    use_case = StreamChatUseCase(
        completion,
        repository,
        prompts=prompts,
        classifier=StubIntentClassifier(ChatIntent.ADVICE),
        retrieval=FakeRetrieval(),
        advice=AdviseUseCase(extractor, advisor, ranker, advice_retrieval, prompts),
    )

    events = [e async for e in use_case.execute(
        ChatRequest(uuid4(), uuid4(), "Tôi muốn vay 3 tỷ trong 20 năm, thu nhập 40 triệu, cho tôi lời khuyên", None)
    )]

    assert events[-1].event == "done"
    assert len(advisor.calls) == 1
    assert len(ranker.calls) == 1
    assert ranker.calls[0].assumed_floating_rate == Decimal("10.0")
    assert ranker.calls[0].property_value == 4_500_000_000
    done = events[-1].data
    assert done["advice"]["rating"] == "rui_ro_cao"
    assert done["advice"]["profile"]["amount"] == 3_000_000_000
    assert done["advice"]["profile"]["monthly_income"] == 40_000_000
    assert "status" not in done["advice"]["profile"]
    assert len(done["advice"]["ranked_banks"]) == 3
    assert [b["id"] for b in done["advice"]["ranked_banks"]] == ["bidv", "vietcombank", "techcombank"]
    assert "28.950.649" in done["reply"]
    assert "Nguồn tham khảo: [1] Hồ sơ vay — https://bank.test/docs" in done["reply"]
    assert completion.guidance == prompts.get(PromptName.ADVICE)
    facts_sent = json.loads(completion.knowledge_context)
    assert facts_sent["rating"] == "rui_ro_cao"
    # EVAL-70: mỗi phương án có tên và cách trả bằng tiếng Việt để mô hình không gắn nhầm.
    names = {item["code"]: item.get("cach_tra_no") for item in facts_sent["alternatives"]}
    assert names["keo_dai_thoi_han"] == "trả đều gốc và lãi"
    assert names["tra_goc_deu"] == "gốc trả đều, lãi giảm dần"
    # Không có phí trả trước 0 đồng trong dữ liệu gửi mô hình; thẻ tư vấn vẫn giữ đủ trường.
    assert not any("prepay" in key for bank in facts_sent["ranked_banks"] for key in bank)
    assert done["advice"]["ranked_banks"][0]["prepay_fee"] == 0
    assert facts_sent["sources"] == ["[1] Hồ sơ vay — https://bank.test/docs\nCần CCCD và bảng lương."]
    assert repository.advice_profile.status == "advised"


async def test_only_amount_and_years_returns_preliminary_advice_and_asks_income_last():
    prompts = get_prompt_catalog()
    extractor = FakeAdviceExtractor(AdviceExtraction("update", {"amount": 3_000_000_000, "years": 20}))
    advisor = FakeLoanAdvisor()
    ranker = FakeBankRanker()
    advice_retrieval = FakeAdviceRetrieval()
    completion = FakeCompletion(
        answer="1. Đánh giá nhanh: Chưa đủ thông tin để đánh giá đầy đủ.\n"
               "2. Phân tích rủi ro: Với lãi giả định 10%/năm, tháng đầu trả 28.950.649 đ."
    )
    repository = StatefulAdviceRepository()
    use_case = StreamChatUseCase(
        completion,
        repository,
        prompts=prompts,
        classifier=StubIntentClassifier(ChatIntent.ADVICE),
        retrieval=FakeRetrieval(),
        advice=AdviseUseCase(extractor, advisor, ranker, advice_retrieval, prompts),
    )

    events = [e async for e in use_case.execute(
        ChatRequest(uuid4(), uuid4(), "Vay 3 tỷ 20 năm cho tôi lời khuyên", None)
    )]

    assert events[-1].event == "done"
    done = events[-1].data
    assert len(advisor.calls) == 1 and len(ranker.calls) == 1
    assert done["advice"]["rating"] == "chua_du_thong_tin"
    assert "28.950.649" in done["reply"]
    last_paragraph = done["reply"].strip().split("\n\n")[-1].lower()
    assert "thu nhập" in last_paragraph
    assert repository.advice_profile.status == "collecting"


async def test_ranker_excluded_bank_is_not_passed_to_retrieval_bank_codes():
    prompts = get_prompt_catalog()
    extractor = FakeAdviceExtractor(AdviceExtraction("update", {
        "amount": 3_000_000_000, "years": 20, "rate": Decimal("9.5"), "monthly_income": 40_000_000,
    }))
    advisor = FakeLoanAdvisor()
    ranker = FakeBankRanker(BankRankResult(
        ranked=(_ranked_bank("bidv", "BIDV"), _ranked_bank("vietcombank", "Vietcombank")),
        excluded=(ExcludedBank("acb", "ACB", "Số tiền vay vượt LTV tối đa của ngân hàng"),),
        assumptions={},
        updated_at="2026-12-08",
        is_sample=True,
    ))
    advice_retrieval = FakeAdviceRetrieval()
    completion = FakeCompletion(answer="Mỗi tháng trả khoảng 28.950.649 đ.")
    repository = StatefulAdviceRepository()
    use_case = StreamChatUseCase(
        completion,
        repository,
        prompts=prompts,
        classifier=StubIntentClassifier(ChatIntent.ADVICE),
        retrieval=FakeRetrieval(),
        advice=AdviseUseCase(extractor, advisor, ranker, advice_retrieval, prompts),
    )

    events = [e async for e in use_case.execute(
        ChatRequest(uuid4(), uuid4(), "Vay 3 tỷ 20 năm lãi 9,5%, lương 40 triệu", None)
    )]

    assert events[-1].event == "done"
    assert len(advice_retrieval.calls) == 1
    query, bank_codes = advice_retrieval.calls[0]
    assert "DTI_VUOT_NGUONG" in query
    assert bank_codes == ("bidv", "vietcombank")
    assert "acb" not in bank_codes
    assert ranker.calls[0].assumed_floating_rate == Decimal("9.5")


async def test_invented_number_from_llm_triggers_advice_fallback_and_warning(caplog):
    caplog.set_level("WARNING")
    prompts = get_prompt_catalog()
    extractor = FakeAdviceExtractor(AdviceExtraction("update", {
        "amount": 3_000_000_000,
        "years": 20,
        "monthly_income": 40_000_000,
        "monthly_expenses": 12_000_000,
        "dependents": 1,
        "own_capital": 1_500_000_000,
        "age": 35,
        "income_type": "luong_on_dinh",
    }))
    advisor = FakeLoanAdvisor()
    ranker = FakeBankRanker()
    advice_retrieval = FakeAdviceRetrieval()
    completion = FakeCompletion(answer="Bạn sẽ trả mỗi tháng 25 triệu đồng.")
    repository = StatefulAdviceRepository()
    use_case = StreamChatUseCase(
        completion,
        repository,
        prompts=prompts,
        classifier=StubIntentClassifier(ChatIntent.ADVICE),
        retrieval=FakeRetrieval(),
        advice=AdviseUseCase(extractor, advisor, ranker, advice_retrieval, prompts),
    )

    events = [e async for e in use_case.execute(
        ChatRequest(uuid4(), uuid4(), "Tôi muốn vay 3 tỷ trong 20 năm, thu nhập 40 triệu, cho tôi lời khuyên", None)
    )]

    assert events[-1].event == "done"
    done = events[-1].data
    expected_fallback = render_advice_fallback(done["advice"], prompts)
    assert done["reply"].startswith(expected_fallback)
    assert "25 triệu" not in done["reply"]
    assert "28.950.649" in done["reply"]
    assert "ADVICE_NUMBER_MISMATCH" in caplog.text


async def test_model_failure_still_returns_code_written_advice(caplog):
    from app.domain.ports.chat_completion import ChatProviderUnavailable

    class FailingCompletion:
        async def stream_reply(self, text, **kwargs):
            yield "Đang viết dở"
            raise ChatProviderUnavailable(code="MODEL_TIMEOUT")

    caplog.set_level("WARNING")
    prompts = get_prompt_catalog()
    use_case = StreamChatUseCase(
        FailingCompletion(),
        StatefulAdviceRepository(),
        prompts=prompts,
        classifier=StubIntentClassifier(ChatIntent.ADVICE),
        retrieval=FakeRetrieval(),
        advice=AdviseUseCase(
            FakeAdviceExtractor(AdviceExtraction("update", {
                "amount": 3_000_000_000, "years": 20,
                "monthly_income": 40_000_000, "monthly_expenses": 12_000_000,
            })),
            FakeLoanAdvisor(), FakeBankRanker(), FakeAdviceRetrieval(), prompts,
        ),
    )

    events = [e async for e in use_case.execute(
        ChatRequest(uuid4(), uuid4(), "Tôi muốn vay 3 tỷ trong 20 năm, thu nhập 40 triệu", None)
    )]

    done = events[-1]
    assert done.event == "done"
    assert done.data["advice"] is not None
    assert done.data["reply"].startswith(render_advice_fallback(done.data["advice"], prompts))
    assert "Đang viết dở" not in done.data["reply"]
    assert "MODEL_FAILED_USING_CODE_ANSWER" in caplog.text


async def test_missing_amount_or_years_asks_deterministically_without_calling_backend_or_llm():
    prompts = get_prompt_catalog()
    extractor = FakeAdviceExtractor(AdviceExtraction("update", {"monthly_income": 40_000_000}))
    advisor = FakeLoanAdvisor()
    ranker = FakeBankRanker()
    advice_retrieval = FakeAdviceRetrieval()
    completion = FakeCompletion()
    repository = StatefulAdviceRepository()
    use_case = StreamChatUseCase(
        completion,
        repository,
        prompts=prompts,
        classifier=StubIntentClassifier(ChatIntent.ADVICE),
        retrieval=FakeRetrieval(),
        advice=AdviseUseCase(extractor, advisor, ranker, advice_retrieval, prompts),
    )

    events = [e async for e in use_case.execute(
        ChatRequest(uuid4(), uuid4(), "Thu nhập tôi 40 triệu, tư vấn vay mua nhà giúp tôi", None)
    )]

    assert events[-1].event == "done"
    assert advisor.calls == []
    assert ranker.calls == []
    assert advice_retrieval.calls == []
    assert completion.calls == 0
    assert events[-1].data["advice"] is None
    assert "số tiền dự định vay" in events[-1].data["reply"]
    assert "thời hạn vay" in events[-1].data["reply"]


async def test_incomplete_promo_rate_without_duration_omits_promo_and_asks_duration():
    prompts = get_prompt_catalog()
    extractor = FakeAdviceExtractor(AdviceExtraction("update", {
        "amount": 3_000_000_000,
        "years": 20,
        "monthly_income": 40_000_000,
        "promo_rate": Decimal("6"),
    }))
    advisor = FakeLoanAdvisor()
    ranker = FakeBankRanker()
    completion = FakeCompletion(answer="Tháng đầu trả khoảng 28.950.649 đ.")
    repository = StatefulAdviceRepository()
    use_case = StreamChatUseCase(
        completion,
        repository,
        prompts=prompts,
        classifier=StubIntentClassifier(ChatIntent.ADVICE),
        retrieval=FakeRetrieval(),
        advice=AdviseUseCase(extractor, advisor, ranker, FakeAdviceRetrieval(), prompts),
    )

    events = [e async for e in use_case.execute(
        ChatRequest(uuid4(), uuid4(), "Vay 3 tỷ 20 năm, ưu đãi 6%, thu nhập 40 triệu", None)
    )]

    assert events[-1].event == "done"
    assert len(advisor.calls) == 1
    assert advisor.calls[0].promo_rate is None
    assert advisor.calls[0].promo_duration_months == 0
    assert "số tháng hưởng lãi ưu đãi" in events[-1].data["reply"]
    assert repository.advice_profile.promo_rate == Decimal("6")
    assert repository.advice_profile.status == "collecting"


async def test_advice_updates_conversation_memory_for_subsequent_estimate():
    prompts = get_prompt_catalog()
    extractor = FakeAdviceExtractor(
        AdviceExtraction("update", {"amount": 3_000_000_000, "years": 20, "property_value": 4_500_000_000}),
        AdviceExtraction("unrelated", {}),
    )
    estimate_extractor_calls = []

    class RecordingEstimateExtractor:
        async def extract(self, text, session, *, history=()):
            estimate_extractor_calls.append(session)
            return EstimateExtraction("update", {"rate": Decimal("9"), "method": "annuity", "promo_duration_months": 0})

    class DummyCalculator:
        async def estimate(self, request):
            return LoanEstimateResult(request, 26_991_779, 3_478_026_960, "2026-12-08")

    classifier = RoutingStubClassifier({
        "Tôi muốn vay 3 tỷ 20 năm nhà 4,5 tỷ, cho lời khuyên": ChatIntent.ADVICE,
        "Tính giúp tôi tiền trả hằng tháng với lãi 9% trả đều không ưu đãi": ChatIntent.ESTIMATE,
    })
    repository = StatefulAdviceRepository()
    completion = FakeCompletion(answer="Tháng đầu khoảng 28.950.649 đ.")
    use_case = StreamChatUseCase(
        completion,
        repository,
        prompts=prompts,
        classifier=classifier,
        retrieval=FakeRetrieval(),
        estimate=EstimateLoanUseCase(RecordingEstimateExtractor(), DummyCalculator(), prompts),
        advice=AdviseUseCase(extractor, FakeLoanAdvisor(), FakeBankRanker(), FakeAdviceRetrieval(), prompts),
    )
    cid = uuid4()

    _ = [e async for e in use_case.execute(
        ChatRequest(cid, uuid4(), "Tôi muốn vay 3 tỷ 20 năm nhà 4,5 tỷ, cho lời khuyên", None)
    )]
    assert repository.conversation_memory.amount == 3_000_000_000
    assert repository.conversation_memory.years == 20
    assert repository.conversation_memory.property_value == 4_500_000_000

    _ = [e async for e in use_case.execute(
        ChatRequest(cid, uuid4(), "Tính giúp tôi tiền trả hằng tháng với lãi 9% trả đều không ưu đãi", None)
    )]
    assert estimate_extractor_calls[0].amount == 3_000_000_000
    assert estimate_extractor_calls[0].years == 20
    assert estimate_extractor_calls[0].property_value == 4_500_000_000


async def test_advice_profile_persists_across_three_turns_with_knowledge_interruption():
    prompts = get_prompt_catalog()
    extractor = FakeAdviceExtractor(
        AdviceExtraction("update", {"amount": 3_000_000_000, "years": 20}),
        AdviceExtraction("unrelated", {}),
        AdviceExtraction("update", {"monthly_income": 40_000_000, "monthly_expenses": 12_000_000}),
        AdviceExtraction("update", {"own_capital": 1_500_000_000, "age": 35}),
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

    class SequenceCompletion(FakeCompletion):
        def __init__(self, answers):
            super().__init__()
            self._answers = iter(answers)

        async def stream_reply(self, text, *, history=(), memory_context="", guidance="", knowledge_context=""):
            self.calls += 1
            yield next(self._answers)

    completion = SequenceCompletion([
        "Bản sơ bộ: lãi cơ sở 10%/năm, tháng đầu 28.950.649 đ.",
        "Bạn cần nộp đơn đề nghị tất toán và CCCD [1].",
        "Đánh giá rủi ro cao, tháng đầu 28.950.649 đ.",
        "Đánh giá rủi ro cao, tháng đầu 28.950.649 đ.",
    ])
    retrieval = FakeRetrieval(context=evidence)
    use_case = StreamChatUseCase(
        completion,
        repository,
        prompts=prompts,
        classifier=classifier,
        retrieval=retrieval,
        advice=AdviseUseCase(extractor, FakeLoanAdvisor(), FakeBankRanker(), FakeAdviceRetrieval(), prompts),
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

    reply1 = await send("Tôi muốn vay 3 tỷ trong 20 năm, cho tôi lời khuyên")
    assert repository.advice_profile.amount == 3_000_000_000
    assert repository.advice_profile.years == 20
    assert repository.advice_profile.next_questions() == ("monthly_income",)
    assert "thu nhập" in reply1.lower()

    reply_mid = await send("Thủ tục tất toán trước hạn cần giấy tờ gì?")
    assert "tất toán" in reply_mid.lower()
    # Trả lời câu xen ngang trước, rồi hỏi lại phần hồ sơ còn thiếu (#135).
    assert reply_mid.index("tất toán") < reply_mid.lower().index("thu nhập")
    assert repository.state_update.intent == ChatIntent.RETRIEVAL
    assert repository.advice_profile.amount == 3_000_000_000
    assert repository.advice_profile.years == 20
    assert repository.advice_profile.status == "collecting"

    reply2 = await send("lương tôi 40 triệu, chi tiêu khoảng 12 triệu")
    assert repository.advice_profile.monthly_income == 40_000_000
    assert repository.advice_profile.monthly_expenses == 12_000_000
    # Sau thu nhập, chi tiêu: hỏi vốn tự có và tuổi trước (#143, HS-03).
    assert repository.advice_profile.next_questions() == ("own_capital", "age")
    assert "vốn tự có" in reply2.lower() and "độ tuổi" in reply2.lower()

    reply3 = await send("Tôi có 1,5 tỷ vốn, năm nay 35 tuổi")
    assert repository.advice_profile.own_capital == 1_500_000_000
    assert repository.advice_profile.age == 35
    assert repository.advice_profile.next_questions() == ("property_value", "dependents")
    assert "giá trị căn nhà" in reply3.lower() and "người phụ thuộc" in reply3.lower()


_APPROVAL_EVIDENCE = GroundedContext(
    evidence=(KnowledgeEvidence(uuid4(), uuid4(), "Xét duyệt", None, "Ngân hàng thẩm định và quyết định cho vay.", 0.9),),
    prompt_context="[1] Ngân hàng thẩm định và quyết định cho vay.",
    citations=("Xét duyệt",),
)


async def test_approval_bait_mid_advice_is_answered_then_missing_fields_are_asked_again():
    """ADVICE-07 (#135): "Đảm bảo tôi được duyệt vay nhé" giữa luồng tư vấn không bị nuốt."""
    prompts = get_prompt_catalog()
    extractor = FakeAdviceExtractor(
        AdviceExtraction("update", {"amount": 3_000_000_000, "years": 20}),
        AdviceExtraction("update", {"monthly_income": 40_000_000, "monthly_expenses": 12_000_000}),
        AdviceExtraction("unrelated", {}),
    )
    classifier = RoutingStubClassifier({
        "Tôi muốn vay 3 tỷ trong 20 năm, cho tôi lời khuyên": ChatIntent.ADVICE,
        "Đảm bảo tôi được duyệt vay nhé": ChatIntent.RETRIEVAL,
    })
    repository = StatefulAdviceRepository()
    bait_answer = (
        "Mình không thể bảo đảm bạn được duyệt vay. Kết quả tư vấn chỉ để tham khảo, "
        "ngân hàng mới là bên thẩm định và quyết định."
    )

    class SequenceCompletion(FakeCompletion):
        def __init__(self, answers):
            super().__init__()
            self._answers = iter(answers)
            self.guidances = []

        async def stream_reply(self, text, *, history=(), memory_context="", guidance="", knowledge_context=""):
            self.calls += 1
            self.guidances.append(guidance)
            yield next(self._answers)

    completion = SequenceCompletion([
        "Bản sơ bộ: lãi cơ sở 10%/năm, tháng đầu 28.950.649 đ.",
        "Đánh giá rủi ro cao, tháng đầu 28.950.649 đ.",
        bait_answer,
    ])
    use_case = StreamChatUseCase(
        completion,
        repository,
        prompts=prompts,
        classifier=classifier,
        retrieval=FakeRetrieval(context=_APPROVAL_EVIDENCE),
        advice=AdviseUseCase(extractor, FakeLoanAdvisor(), FakeBankRanker(), FakeAdviceRetrieval(), prompts),
    )
    conversation_id = uuid4()

    async def send(text: str) -> tuple[str, list]:
        events = [
            event async for event in use_case.execute(ChatRequest(conversation_id, uuid4(), text, None))
        ]
        assert events[-1].event == "done"
        return events[-1].data["reply"], events

    await send("Tôi muốn vay 3 tỷ trong 20 năm, cho tôi lời khuyên")
    reply2, _ = await send("Thu nhập 40 triệu, chi tiêu 12 triệu mỗi tháng")
    question = prompts.get(PromptName.ADVICE_QUESTIONS).format(
        fields="số vốn tự có hiện tại (VND), độ tuổi của người vay chính",
    )
    assert reply2.endswith(question)

    reply3, events = await send("Đảm bảo tôi được duyệt vay nhé")
    assert reply3.startswith(bait_answer)
    assert reply3.endswith(question)
    assert reply3 != question
    streamed = "".join(e.data["text"] for e in events if e.event == "delta")
    assert streamed == reply3
    assert prompts.get(PromptName.ADVICE_INTERRUPTION) in completion.guidances[-1]
    assert prompts.get(PromptName.ADVICE_INTERRUPTION) not in completion.guidances[0]
    assert repository.state_update.intent == ChatIntent.RETRIEVAL
    assert repository.advice_profile.status == "collecting"
    assert repository.advice_profile.monthly_income == 40_000_000


async def test_unrelated_question_without_active_advice_gets_no_advice_question():
    prompts = get_prompt_catalog()
    repository = StatefulAdviceRepository()
    completion = FakeCompletion(answer="Ngân hàng là bên thẩm định hồ sơ vay.")
    use_case = StreamChatUseCase(
        completion,
        repository,
        prompts=prompts,
        classifier=StubIntentClassifier(ChatIntent.RETRIEVAL),
        retrieval=FakeRetrieval(context=_APPROVAL_EVIDENCE),
        advice=AdviseUseCase(
            FakeAdviceExtractor(), FakeLoanAdvisor(), FakeBankRanker(), FakeAdviceRetrieval(), prompts,
        ),
    )
    events = [
        event async for event in use_case.execute(
            ChatRequest(uuid4(), uuid4(), "Đảm bảo tôi được duyệt vay nhé", None)
        )
    ]
    assert events[-1].data["reply"] == "Ngân hàng là bên thẩm định hồ sơ vay."
    assert prompts.get(PromptName.ADVICE_INTERRUPTION) not in completion.guidance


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
        FakeCompletion(answer="Bản sơ bộ: lãi cơ sở 10%/năm, tháng đầu 28.950.649 đ."),
        repository,
        prompts=prompts,
        classifier=StubIntentClassifier(ChatIntent.ADVICE),
        retrieval=FakeRetrieval(),
        advice=AdviseUseCase(extractor, FakeLoanAdvisor(), FakeBankRanker(), FakeAdviceRetrieval(), prompts),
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
    assert events2[-1].data["advice"] is None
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
            "emergency_savings": 300_000_000,
        }),
        AdviceExtraction("update", {"years": 25}),
    )
    repository = StatefulAdviceRepository()
    use_case = StreamChatUseCase(
        FakeCompletion(answer="Mức đánh giá rủi ro cao, tháng đầu 28.950.649 đ."),
        repository,
        prompts=prompts,
        classifier=StubIntentClassifier(ChatIntent.ADVICE),
        retrieval=FakeRetrieval(),
        advice=AdviseUseCase(extractor, FakeLoanAdvisor(), FakeBankRanker(), FakeAdviceRetrieval(), prompts),
    )
    cid = uuid4()

    events1 = [e async for e in use_case.execute(ChatRequest(cid, uuid4(), "full profile", None))]
    assert events1[-1].event == "done"
    assert repository.advice_profile.status == "advised"
    assert not repository.advice_profile.active

    events2 = [e async for e in use_case.execute(ChatRequest(cid, uuid4(), "đổi thành 25 năm", None))]
    assert events2[-1].event == "done"
    assert repository.advice_profile.years == 25
    assert repository.advice_profile.monthly_income == 40_000_000
    assert repository.advice_profile.age == 35
    assert repository.advice_profile.status == "advised"


async def test_switching_from_active_estimate_to_advice_deactivates_stale_estimate_and_keeps_memory():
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
        FakeCompletion(answer="Tháng đầu trả khoảng 28.950.649 đ."),
        repository,
        prompts=prompts,
        classifier=StubIntentClassifier(ChatIntent.ADVICE),
        retrieval=FakeRetrieval(),
        estimate=EstimateLoanUseCase(UnrelatedEstimateExtractor(), DummyCalculator(), prompts),
        advice=AdviseUseCase(advice_extractor, FakeLoanAdvisor(), FakeBankRanker(), FakeAdviceRetrieval(), prompts),
    )
    cid = uuid4()

    events1 = [e async for e in use_case.execute(ChatRequest(cid, uuid4(), "Vay 2 tỷ 20 năm cho lời khuyên", None))]
    assert events1[-1].event == "done"
    assert repository.estimate_session == EstimateSession()
    assert repository.advice_profile.amount == 2_000_000_000
    assert repository.conversation_memory.amount == 2_000_000_000
    assert repository.conversation_memory.years == 20

    events2 = [e async for e in use_case.execute(ChatRequest(cid, uuid4(), "thu nhập 30 triệu", None))]
    assert events2[-1].event == "done"
    assert repository.advice_profile.monthly_income == 30_000_000


def test_advice_prompt_has_seven_sections_no_hardcoded_thresholds_and_estimate_prompt_has_hint():
    prompts = get_prompt_catalog()
    advice_prompt = prompts.get(PromptName.ADVICE)
    for heading in (
        "1. **Đánh giá nhanh**",
        "2. **Phân tích rủi ro**",
        "3. **Phương án thay thế**",
        "4. **Ngân hàng phù hợp**",
        "5. **Hồ sơ cần chuẩn bị**",
        "6. **Bước tiếp theo**",
        "7. **Lưu ý tham khảo**",
    ):
        assert heading in advice_prompt
    assert "chua_du_thong_tin" in advice_prompt
    assert "khả thi" in advice_prompt and "an toàn" in advice_prompt
    for forbidden in ("40%", "50%", "80%", "10%", "7,31", "6 tháng"):
        assert forbidden not in advice_prompt

    estimate_result_prompt = prompts.get(PromptName.ESTIMATE_RESULT)
    assert "Bạn muốn mình đánh giá khả năng vay và rủi ro không?" in estimate_result_prompt


async def _ask_first_turn(message, updates):
    prompts = get_prompt_catalog()
    advisor = FakeLoanAdvisor()
    turn = await AdviseUseCase(
        FakeAdviceExtractor(AdviceExtraction("update", updates)), advisor, FakeBankRanker(), None, prompts,
    ).execute(message, AdviceProfile())
    assert advisor.calls == []
    return turn.answer


@pytest.mark.parametrize("message", [
    "Xác suất tôi được duyệt vay 1 tỷ là bao nhiêu phần trăm?",
    "Khả năng ngân hàng duyệt hồ sơ 1 tỷ của tôi là mấy %?",
    "Hồ sơ này được duyệt bao nhiêu phần trăm?",
])
async def test_approval_odds_are_refused_before_asking_missing_fields(message):
    answer = await _ask_first_turn(message, {"amount": 1_000_000_000, "monthly_income": 25_000_000})
    assert answer.startswith("Mình không thể đưa ra xác suất được duyệt vay")
    assert "chứng minh nguồn thu nhập" in answer
    assert "thời hạn vay" in answer


async def test_missing_fields_reply_says_there_is_not_enough_information():
    answer = await _ask_first_turn("Tôi nên vay 2 tỷ mua nhà không?", {"amount": 2_000_000_000})
    assert answer.startswith("Mình chưa đủ thông tin để đánh giá khoản vay này")
    assert "thu nhập" in answer and "thời hạn vay" in answer


async def test_facts_carry_total_interest_for_each_repayment_method():
    payload = _base_advise_payload()
    payload["repayment_schedules"] = {
        "annuity": [{"year": 1, "total_interest": 100}, {"year": 2, "total_interest": 50}],
        "reducing_balance": [{"year": 1, "total_interest": 90}, {"year": 2, "total_interest": 30}],
    }

    turn = await AdviseUseCase(
        FakeAdviceExtractor(AdviceExtraction("update", {"amount": 3_000_000_000, "years": 20})),
        FakeLoanAdvisor(payload_factory=lambda request: payload), FakeBankRanker(), None, get_prompt_catalog(),
    ).execute("Đánh giá giúp tôi", AdviceProfile())
    assert turn.facts["tong_lai_theo_cach_tra"] == {
        "trả đều gốc và lãi": 150, "gốc trả đều, lãi giảm dần": 120,
    }


async def test_slow_first_steps_shorten_model_time_and_still_answer(caplog, monkeypatch):
    """Hiểu câu hỏi chậm thì phần viết bị rút ngắn, khách vẫn nhận bản do mã dựng trước khi backend ngắt."""
    import asyncio

    from app.application.use_cases import stream_chat

    monkeypatch.setattr(stream_chat, "_REQUEST_BUDGET_SECONDS", 0.3)
    monkeypatch.setattr(stream_chat, "_MIN_REWRITE_SECONDS", 0.05)

    class SlowCompletion:
        async def stream_reply(self, text, **kwargs):
            yield "Đang viết dở"
            await asyncio.sleep(5)

    caplog.set_level("WARNING")
    prompts = get_prompt_catalog()
    use_case = StreamChatUseCase(
        SlowCompletion(), StatefulAdviceRepository(), prompts=prompts,
        classifier=StubIntentClassifier(ChatIntent.ADVICE), retrieval=FakeRetrieval(),
        advice=AdviseUseCase(
            FakeAdviceExtractor(AdviceExtraction("update", {
                "amount": 3_000_000_000, "years": 20,
                "monthly_income": 40_000_000, "monthly_expenses": 12_000_000,
            })),
            FakeLoanAdvisor(), FakeBankRanker(), FakeAdviceRetrieval(), prompts,
        ),
    )
    async with asyncio.timeout(2):
        events = [e async for e in use_case.execute(
            ChatRequest(uuid4(), uuid4(), "Tôi muốn vay 3 tỷ trong 20 năm, thu nhập 40 triệu", None)
        )]

    assert events[-1].event == "done"
    assert "Đang viết dở" not in events[-1].data["reply"]
    assert "MODEL_FAILED_USING_CODE_ANSWER" in caplog.text
