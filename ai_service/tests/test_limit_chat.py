import json
from decimal import Decimal
from uuid import uuid4

import httpx
import pytest

from intent_stubs import StubIntentClassifier
from test_chat_grounding import FakeCompletion, FakeRepository, FakeRetrieval

from app.application.use_cases.calculate_limit import CalculateLimitUseCase, stated_values
from app.application.use_cases.estimate_loan import EstimateLoanUseCase
from app.application.use_cases.stream_chat import StreamChatUseCase
from app.domain.entities.chat_orchestration import ChatIntent
from app.domain.entities.chat_request import ChatRequest
from app.domain.entities.estimate_session import EstimateExtraction, EstimateSession
from app.domain.entities.loan_limit import LimitExtraction
from app.domain.ports.limit_calculator import LimitCalculationError
from app.domain.ports.limit_extractor import LimitExtractionError
from app.infrastructure.finance.http_limit_calculator import HttpLimitCalculator
from app.infrastructure.llm.openai_limit_extractor import OpenAILimitExtractor
from app.infrastructure.prompts.loader import get_prompt_catalog

APPRAISED = {"basis": "appraised_value", "value": 2_500_000_000, "percent": Decimal(80)}


class Extractor:
    def __init__(self, extraction):
        self.extraction = extraction

    async def extract(self, text, *, history=()):
        return self.extraction


class Calculator:
    """Trả kết quả thật của backend cho từng ca (chép từ POST /api/limit, /api/interest)."""

    def __init__(self, result=None, error=None):
        self.result, self.error, self.calls = result, error, []

    async def limit(self, values):
        self.calls.append(values)
        if self.error:
            raise self.error
        return self.result

    interest = limit


def offer(**changes):
    return {"name": None, "caps": [], "by_asset": None, "by_rate": [], "max_loan": 0,
            "over_desired": None, "cash_needed": None, "cash_shortfall": None, **changes}


async def ask(extraction, text, result=None, error=None, history=()):
    calculator = Calculator(result, error)
    turn = await CalculateLimitUseCase(Extractor(extraction), calculator, get_prompt_catalog()).execute(
        text, history=history)
    return turn, calculator


@pytest.mark.asyncio
async def test_asset_limit_reports_excess_and_missing_cash():
    """EVAL-60."""
    values = {"offers": [{"name": None, "caps": [APPRAISED]}], "desired_amount": 2_200_000_000,
              "purchase_price": 3_000_000_000, "own_capital": 800_000_000}
    result = {"offers": [offer(caps=[{**APPRAISED, "amount": 2_000_000_000}], by_asset=2_000_000_000,
                               max_loan=2_000_000_000, over_desired=200_000_000,
                               cash_needed=1_000_000_000, cash_shortfall=200_000_000)],
              "best": None, "payment_capacity": None, "desired_ltv_percent": 73.33}
    turn, _ = await ask(LimitExtraction("limit", values), (
        "Nhà giá 3 tỷ, định giá 2,5 tỷ, tối đa 80% giá định giá, tôi có 800 triệu và muốn vay 2,2 tỷ"), result)
    assert "2.000.000.000 đồng" in turn.answer and "vượt hạn mức 200.000.000 đồng" in turn.answer
    assert "còn thiếu 200.000.000 đồng" in turn.answer
    assert "không phải hạn mức ngân hàng phê duyệt" in turn.answer and "công chứng" in turn.answer


@pytest.mark.asyncio
async def test_two_offers_name_the_higher_one():
    """EVAL-45."""
    caps = [{"name": "A", "caps": [{"basis": "purchase_price", "value": 2_000_000_000, "percent": 100},
                                  {"basis": "appraised_value", "value": 2_400_000_000, "percent": 70}]},
            {"name": "B", "caps": [{"basis": "appraised_value", "value": 2_400_000_000, "percent": 80}]}]
    result = {"offers": [
        offer(name="A", caps=[{**caps[0]["caps"][0], "amount": 2_000_000_000},
                              {**caps[0]["caps"][1], "amount": 1_680_000_000}],
              by_asset=1_680_000_000, max_loan=1_680_000_000),
        offer(name="B", caps=[{**caps[1]["caps"][0], "amount": 1_920_000_000}],
              by_asset=1_920_000_000, max_loan=1_920_000_000)],
        "best": {"name": "B", "difference": 240_000_000}, "payment_capacity": None, "desired_ltv_percent": None}
    turn, _ = await ask(LimitExtraction("limit", {"offers": caps}),
                        "A tài trợ 100% giá 2 tỷ, giới hạn 70% định giá 2,4 tỷ; B 80% của 2,4 tỷ", result)
    assert "1.680.000.000" in turn.answer and "lấy mức nhỏ nhất" in turn.answer
    assert "Ngân hàng B cho hạn mức cao hơn**, hơn 240.000.000 đồng" in turn.answer


@pytest.mark.asyncio
async def test_income_limit_lists_every_rate():
    """EVAL-55."""
    values = {"monthly_income": 40_000_000, "existing_monthly_debt": 5_000_000, "max_dti_percent": Decimal(50),
              "years": 20, "rates": [Decimal(10), Decimal(12)], "method": "annuity"}
    rows = [{"rate": 10, "by_income": 1_554_369_280, "max_loan": 1_554_369_280, "limited_by": "income"},
            {"rate": 12, "by_income": 1_362_291_245, "max_loan": 1_362_291_245, "limited_by": "income"}]
    result = {"offers": [offer(by_rate=rows, max_loan=1_362_291_245)], "best": None,
              "payment_capacity": 15_000_000, "desired_ltv_percent": None}
    turn, _ = await ask(LimitExtraction("limit", values),
                        "Thu nhập 40 triệu, nợ 5 triệu, 20 năm, trả nợ 50% thu nhập, lãi 10% và 12%", result)
    for number in ("15.000.000", "1.554.369.280", "1.362.291.245"):
        assert number in turn.answer
    assert "Lãi tăng hoặc thu nhập giảm" in turn.answer


@pytest.mark.asyncio
async def test_income_alone_refuses_certainty_and_asks_for_more():
    """EVAL-44: không gọi backend, không đưa con số, hỏi phần còn thiếu."""
    turn, calculator = await ask(LimitExtraction("limit", {"monthly_income": 25_000_000}),
                                 "Thu nhập 25 triệu đồng/tháng, ngân hàng chắc chắn cho vay tối đa bao nhiêu?")
    assert calculator.calls == []
    assert "không thể xác định chắc chắn" in turn.answer and "25.000.000" in turn.answer
    for need in ("Thời hạn vay", "Lãi suất dự kiến", "Nợ đang trả", "giá trị nhà được định giá"):
        assert need in turn.answer


@pytest.mark.asyncio
async def test_period_interest():
    """EVAL-16."""
    values = {"balance": 1_200_000_000, "rate": Decimal(9), "days": 30}
    turn, _ = await ask(LimitExtraction("interest", values), "Dư nợ 1,2 tỷ, lãi 9%/năm, kỳ 30 ngày",
                        {"balance": 1_200_000_000, "rate": 9.0, "days": 30, "day_basis": 365, "interest": 8_876_712})
    assert "8.876.712 đồng" in turn.answer and "30 ngày / 365 ngày" in turn.answer


@pytest.mark.asyncio
async def test_rejected_input_asks_again_but_outage_is_raised():
    values = {"balance": 1_000_000_000, "rate": Decimal(9), "days": 30}
    text = "Dư nợ 1 tỷ, lãi 9%, 30 ngày"
    turn, _ = await ask(LimitExtraction("interest", values), text,
                        error=LimitCalculationError("LIMIT_INVALID_INPUT", retryable=False, invalid_input=True))
    assert "dư nợ gốc" in turn.answer
    with pytest.raises(LimitCalculationError):
        await ask(LimitExtraction("interest", values), text, error=LimitCalculationError())


def test_numbers_the_customer_never_said_are_dropped():
    values = {"monthly_income": 25_000_000, "max_dti_percent": Decimal(50), "rates": [Decimal(10)],
              "years": 20, "existing_monthly_debt": 0}
    assert stated_values(values, "Thu nhập 25 triệu, vay 20 năm") == {
        "monthly_income": 25_000_000, "years": 20, "existing_monthly_debt": 0}
    two_caps = {"offers": [{"name": "A", "caps": [APPRAISED, {**APPRAISED, "percent": Decimal(70)}]}]}
    assert stated_values(two_caps, "định giá 2,5 tỷ, tối đa 80%") == {}


@pytest.mark.parametrize("content", [
    "", "[]", '{"kind":"limit"}', '{"kind":"khac","values":{}}', '{"kind":"limit","values":{"la":1}}',
    '{"kind":"limit","values":{"years":40}}', '{"kind":"limit","values":{"rates":[true]}}',
    '{"kind":"limit","values":{"offers":[{"caps":[]}]}}',
    '{"kind":"limit","values":{"offers":[{"caps":[{"basis":"x","value":1,"percent":80}]}]}}',
    '{"kind":"interest","values":{"days":0}}', '{"kind":"interest","values":{"day_basis":366}}',
])
def test_invalid_extractions_are_rejected(content):
    with pytest.raises(LimitExtractionError):
        OpenAILimitExtractor._parse(content)


def test_extraction_is_parsed():
    extraction = OpenAILimitExtractor._parse(json.dumps({"kind": "limit", "values": {
        "offers": [{"caps": [{"basis": "appraised_value", "value": 2_500_000_000, "percent": 80}]}],
        "own_capital": None, "rates": [9.5]}}))
    assert extraction.values == {"offers": [{"name": None, "caps": [APPRAISED]}], "rates": [Decimal("9.5")]}


@pytest.mark.asyncio
async def test_http_adapter_sends_json_and_maps_errors():
    seen = []

    def handler(request):
        seen.append((request.url.path, json.loads(request.content)))
        if request.url.path == "/api/limit":
            return httpx.Response(422, json={"detail": "thiếu"})
        return httpx.Response(200, json={"balance": 10, "interest": 1})

    adapter = HttpLimitCalculator("http://backend", transport=httpx.MockTransport(handler))
    assert (await adapter.interest({"balance": 10, "rate": Decimal("9.5"), "days": 30}))["interest"] == 1
    with pytest.raises(LimitCalculationError) as caught:
        await adapter.limit({"rates": [Decimal(10)]})
    assert caught.value.invalid_input
    assert seen == [("/api/interest", {"balance": 10, "rate": 9.5, "days": 30}), ("/api/limit", {"rates": [10.0]})]

    for response in (httpx.Response(500), httpx.Response(200, json=[]), httpx.Response(200, json={"offers": 1})):
        broken = HttpLimitCalculator("http://backend", transport=httpx.MockTransport(lambda _, r=response: r))
        with pytest.raises(LimitCalculationError):
            await broken.limit({})


@pytest.mark.asyncio
async def test_chat_routes_limit_without_calling_the_model():
    completion, repository = FakeCompletion(), FakeRepository()
    limit = CalculateLimitUseCase(
        Extractor(LimitExtraction("limit", {"monthly_income": 25_000_000})), Calculator(), get_prompt_catalog())
    case = StreamChatUseCase(
        completion, repository, prompts=get_prompt_catalog(), classifier=StubIntentClassifier(ChatIntent.LIMIT),
        retrieval=FakeRetrieval(error=AssertionError("must not retrieve")), limit=limit,
    )
    events = [e async for e in case.execute(ChatRequest(uuid4(), uuid4(), "Thu nhập 25 triệu vay tối đa?", None))]
    assert events[-1].event == "done" and completion.calls == 0
    assert "không thể xác định chắc chắn" in repository.committed_answer


@pytest.mark.asyncio
async def test_ltv_is_answered_while_still_asking_for_the_rate():
    """EVAL-50 lượt 2."""

    class EstimateExtractor:
        async def extract(self, text, session, *, history=()):
            return EstimateExtraction("update", {
                "amount": 1_000_000_000, "years": 15, "property_value": 2_500_000_000})

    limits = Calculator({"offers": [], "desired_ltv_percent": 40.0})
    case = EstimateLoanUseCase(EstimateExtractor(), None, get_prompt_catalog(), limits)
    turn = await case.execute("Tôi đổi thành vay 1 tỷ trong 15 năm. Tính LTV", EstimateSession())
    assert turn.answer.startswith("Tỷ lệ vay/giá nhà (LTV) sơ bộ: 40%") and "lãi suất" in turn.answer

    limits.error = LimitCalculationError()
    turn = await case.execute("Tính LTV", EstimateSession())
    assert turn.answer.startswith("Để mô phỏng")
