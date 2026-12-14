"""Issue #114: "nếu… thì sao" nối vào luồng chat tư vấn (sau #112).

Fixture `advice_*.json` là kết quả assess() thật của backend cho hồ sơ ví dụ chuẩn (3 tỷ, 20 năm, thu nhập 40 tr).
"""

import json
from decimal import Decimal
from pathlib import Path
from uuid import uuid4

import pytest
from intent_stubs import StubIntentClassifier

from app.application.use_cases.advise_loan import AdviseUseCase
from app.application.use_cases.stream_chat import StreamChatUseCase
from app.domain.entities.advice_profile import AdviceExtraction
from app.domain.entities.chat_orchestration import ChatIntent
from app.domain.entities.chat_request import ChatRequest
from app.domain.entities.loan_advice import LoanAdviceResult
from app.domain.ports.advice_extractor import AdviceExtractionError
from app.domain.ports.prompt_catalog import PromptName
from app.infrastructure.llm.openai_advice_extractor import OpenAIAdviceExtractor
from app.infrastructure.prompts.loader import get_prompt_catalog
from test_advice_chat import FakeAdviceExtractor, FakeAdviceRetrieval, FakeBankRanker, StatefulAdviceRepository
from test_chat_grounding import FakeCompletion, FakeRetrieval

FIXTURES = Path(__file__).parent / "fixtures"
FULL_PROFILE = {
    "amount": 3_000_000_000, "years": 20, "monthly_income": 40_000_000, "monthly_expenses": 12_000_000,
    "dependents": 1, "property_value": 4_500_000_000, "own_capital": 1_500_000_000, "age": 35,
    "income_type": "luong_on_dinh", "emergency_savings": 300_000_000,
}


def _fixture(name: str) -> dict:
    return json.loads((FIXTURES / f"{name}.json").read_text(encoding="utf-8"))


class FixtureLoanAdvisor:
    """Trả kết quả backend thật theo hồ sơ gửi lên: 25 năm, thu nhập 60 tr, hoặc hồ sơ gốc."""

    def __init__(self) -> None:
        self.calls = []

    async def advise(self, request) -> LoanAdviceResult:
        self.calls.append(request)
        if request.years == 25:
            payload = _fixture("advice_after_25_nam")
        elif request.monthly_income == 60_000_000:
            payload = _fixture("advice_after_them_thu_nhap")
        else:
            payload = _fixture("advice_before")
        return LoanAdviceResult(
            payload=payload, rating=payload["rating"], reasons=tuple(payload["reasons"]),
            missing_fields=tuple(payload["missing_fields"]), updated_at=payload["updated_at"],
        )


def _use_case(*extractions: AdviceExtraction):
    prompts = get_prompt_catalog()
    repository = StatefulAdviceRepository()
    advisor = FixtureLoanAdvisor()
    ranker = FakeBankRanker()
    use_case = StreamChatUseCase(
        FakeCompletion(answer="Mức đánh giá rủi ro cao, tháng đầu 28.950.649 đ."),
        repository,
        prompts=prompts,
        classifier=StubIntentClassifier(ChatIntent.ADVICE),
        retrieval=FakeRetrieval(),
        advice=AdviseUseCase(
            FakeAdviceExtractor(*extractions), advisor, ranker, FakeAdviceRetrieval(), prompts,
        ),
    )
    return use_case, repository, advisor, ranker


async def _ask(use_case, cid, text):
    events = [event async for event in use_case.execute(ChatRequest(cid, uuid4(), text, None))]
    assert events[-1].event == "done", events[-1]
    return events[-1].data


async def test_what_if_compares_before_after_keeps_profile_then_accept_saves_it():
    use_case, repository, advisor, ranker = _use_case(
        AdviceExtraction("update", dict(FULL_PROFILE)),
        AdviceExtraction("what_if", {"years": 25}),
        AdviceExtraction("accept_what_if", {}),
    )
    cid = uuid4()
    await _ask(use_case, cid, "Tư vấn giúp mình khoản vay 3 tỷ 20 năm, thu nhập 40 triệu")
    assert repository.advice_profile.status == "advised" and repository.advice_profile.years == 20

    advisor.calls.clear()
    done = await _ask(use_case, cid, "Nếu vay 25 năm thì sao?")
    reply = done["reply"]
    # Đầu ra của issue: trước 28.950.729 đ / DTI 72,38% → sau 27.261.130 đ / DTI 68,15%.
    for text in ("28.950.729 đ", "72,38%", "27.261.130 đ", "68,15%", "20 năm", "25 năm", "lấy phương án này"):
        assert text in reply
    assert sorted(call.years for call in advisor.calls) == [20, 25]
    assert ranker.calls[-1].years == 25
    assert done["advice"]["profile"]["years"] == 25
    assert done["advice"]["what_if"]["changes"] == {"years": 25}
    assert done["advice"]["what_if"]["before_profile"]["years"] == 20
    # Hồ sơ đã lưu chưa đổi, chỉ ghi nhớ phương án đang chờ.
    assert repository.advice_profile.years == 20
    assert repository.advice_profile.pending_what_if == {"years": 25}

    done = await _ask(use_case, cid, "Lấy phương án này")
    assert repository.advice_profile.years == 25
    assert repository.advice_profile.pending_what_if is None
    assert repository.advice_profile.monthly_income == 40_000_000
    assert advisor.calls[-1].years == 25
    assert done["advice"]["input"]["years"] == 25


async def test_second_what_if_on_another_field_says_it_is_separate_and_how_to_combine():
    """#143 HS-06: hỏi "nếu… thì sao" lần hai về trường khác thì nói rõ đang tính riêng, mời "kết hợp cả hai"."""
    prompts = get_prompt_catalog()
    note = prompts.get(PromptName.ADVICE_WHAT_IF_SEPARATE).strip()
    use_case, repository, advisor, _ = _use_case(
        AdviceExtraction("update", dict(FULL_PROFILE)),
        AdviceExtraction("what_if", {"years": 25}),
        AdviceExtraction("what_if", {"years_delta": 5}),
        AdviceExtraction("what_if", {"monthly_income_delta": 20_000_000}),
        AdviceExtraction("what_if", {"years": 25, "monthly_income_delta": 20_000_000}),
    )
    cid = uuid4()
    await _ask(use_case, cid, "Tư vấn khoản vay của mình")
    first = await _ask(use_case, cid, "Nếu vay 25 năm thì sao?")
    assert note not in first["reply"]  # chưa có phương án trước
    same_field = await _ask(use_case, cid, "Thêm 5 năm thì sao?")
    assert note not in same_field["reply"]  # cùng trường thời hạn, không cần hỏi
    other = await _ask(use_case, cid, "Còn nếu vợ tôi cùng trả, thêm 20 triệu thì sao?")
    assert other["reply"].startswith(note) and "kết hợp cả hai" in other["reply"]
    assert repository.advice_profile.pending_what_if == {"monthly_income_delta": 20_000_000}
    assert repository.advice_profile.earlier_what_if == {"years_delta": 5}
    combined = await _ask(use_case, cid, "Kết hợp cả hai")
    assert note not in combined["reply"]
    assert combined["advice"]["what_if"]["changes"] == {"years": 25, "monthly_income_delta": 20_000_000}
    assert repository.advice_profile.earlier_what_if is None
    assert repository.advice_profile.years == 20


async def test_income_delta_is_added_by_code_on_copy_only():
    use_case, repository, advisor, _ = _use_case(
        AdviceExtraction("update", dict(FULL_PROFILE)),
        AdviceExtraction("what_if", {"monthly_income_delta": 20_000_000}),
    )
    cid = uuid4()
    await _ask(use_case, cid, "Tư vấn khoản vay của mình")
    advisor.calls.clear()

    done = await _ask(use_case, cid, "Nếu vợ tôi cùng trả, thêm 20 triệu thì sao?")
    assert sorted(call.monthly_income for call in advisor.calls) == [40_000_000, 60_000_000]
    assert done["advice"]["profile"]["monthly_income"] == 60_000_000
    assert "Cần cân nhắc" in done["reply"] or "cần cân nhắc" in done["reply"]
    assert repository.advice_profile.monthly_income == 40_000_000


async def test_accept_without_pending_what_if_explains_and_keeps_profile():
    use_case, repository, advisor, _ = _use_case(
        AdviceExtraction("update", dict(FULL_PROFILE)),
        AdviceExtraction("accept_what_if", {}),
    )
    cid = uuid4()
    await _ask(use_case, cid, "Tư vấn khoản vay của mình")
    before = repository.advice_profile
    advisor.calls.clear()

    done = await _ask(use_case, cid, "Lấy phương án này")
    assert done["reply"] == get_prompt_catalog().get(PromptName.ADVICE_WHAT_IF_NONE)
    assert repository.advice_profile == before
    assert advisor.calls == []


async def test_invalid_what_if_does_not_call_backend_or_change_profile():
    use_case, repository, advisor, _ = _use_case(
        AdviceExtraction("update", dict(FULL_PROFILE)),
        AdviceExtraction("what_if", {"years_delta": 20}),  # 20 + 20 = 40 năm, ngoài 1–35
    )
    cid = uuid4()
    await _ask(use_case, cid, "Tư vấn khoản vay của mình")
    before = repository.advice_profile
    advisor.calls.clear()

    done = await _ask(use_case, cid, "Nếu vay thêm 20 năm nữa thì sao?")
    assert done["reply"] == get_prompt_catalog().get(PromptName.ADVICE_WHAT_IF_INVALID)
    assert repository.advice_profile == before
    assert advisor.calls == []


async def test_what_if_before_any_advice_is_treated_as_profile_information():
    use_case, repository, advisor, _ = _use_case(AdviceExtraction("what_if", {"amount": 3_000_000_000, "years": 25}))
    done = await _ask(use_case, uuid4(), "Nếu vay 3 tỷ trong 25 năm thì sao?")
    assert repository.advice_profile.years == 25 and repository.advice_profile.pending_what_if is None
    assert advisor.calls[-1].years == 25
    assert "what_if" not in done["advice"]


def test_extractor_parses_what_if_deltas_as_integers_and_rejects_unknown_keys():
    parsed = OpenAIAdviceExtractor._parse(
        '{"action":"what_if","updates":{"monthly_income_delta":20000000,"own_capital_delta":5E8,"rate":9.5}}'
    )
    assert parsed.action == "what_if"
    assert parsed.updates == {"monthly_income_delta": 20_000_000, "own_capital_delta": 500_000_000, "rate": Decimal("9.5")}
    assert type(parsed.updates["own_capital_delta"]) is int
    assert OpenAIAdviceExtractor._parse('{"action":"accept_what_if","updates":{}}').action == "accept_what_if"
    for bad in (
        '{"action":"what_if","updates":{}}',
        '{"action":"what_if","updates":{"luong_vo":20000000}}',
        '{"action":"what_if","updates":{"years_delta":2.5}}',
        '{"action":"accept_what_if","updates":{"years":25}}',
    ):
        with pytest.raises(AdviceExtractionError):
            OpenAIAdviceExtractor._parse(bad)


async def test_requested_scenarios_in_same_message_are_computed_by_backend_and_given_to_llm():
    """Issue #118: "tư vấn giúp, tính thêm trường hợp 25 năm" → kịch bản tính bằng /api/advise, không để LLM tự tính."""
    use_case, repository, advisor, _ = _use_case(
        AdviceExtraction("update", dict(FULL_PROFILE), scenarios=({"years": 25}, {"years_delta": 30})),
    )
    done = await _ask(use_case, uuid4(), "Vay 3 tỷ 20 năm, thu nhập 40 triệu có ổn không? Tính thêm trường hợp 25 năm")
    # Hồ sơ gốc + một kịch bản hợp lệ (20 + 30 = 50 năm vượt giới hạn nên bị bỏ qua).
    assert sorted(call.years for call in advisor.calls) == [20, 25]
    assert repository.advice_profile.years == 20
    assert "kich_ban_khach_hoi" not in done["advice"]
    assert "kich_ban_khach_hoi" in use_case._completion.knowledge_context


async def test_requested_scenario_numbers_pass_the_number_guard():
    from app.application.use_cases.advice_numbers import advice_numbers_match
    from app.domain.entities.advice_profile import AdviceProfile

    use_case, _, _, _ = _use_case(AdviceExtraction("update", dict(FULL_PROFILE), scenarios=({"years": 25},)))
    turn = await use_case._advice.execute("tư vấn", AdviceProfile())
    requested = turn.facts["kich_ban_khach_hoi"]
    assert requested[0]["thay_doi"] == {"years": 25}
    assert requested[0]["input"]["years"] == 25
    expected = _fixture("advice_after_25_nam")["rate_scenarios"][0]
    assert requested[0]["first_payment"] == expected["first_payment"]
    assert requested[0]["dti_percent"] == expected["dti_percent"]
    assert {alt["code"] for alt in requested[0]["phuong_an_thay_the"]} <= {"tra_goc_deu", "keo_dai_thoi_han"}
    assert requested[0]["phuong_an_thay_the"]
    assert advice_numbers_match("Nếu vay 25 năm, tháng đầu trả 27.261.022 đ.", turn.facts)
    assert not advice_numbers_match("Nếu vay 25 năm, tháng đầu trả 21.123.456 đ.", turn.facts)


def test_extractor_parses_requested_scenarios_and_skips_invalid_ones():
    parsed = OpenAIAdviceExtractor._parse(
        '{"action":"update","updates":{"amount":1200000000,"years":20},'
        '"scenarios":[{"rate":12},{"amount_delta":"abc"},{"years":35},{"luong_vo":1},'
        '{"method":"reducing_balance","rate":12}]}'
    )
    assert parsed.updates == {"amount": 1_200_000_000, "years": 20}
    assert parsed.scenarios == ({"rate": Decimal("12")}, {"years": 35}, {"method": "reducing_balance", "rate": Decimal("12")})
    assert OpenAIAdviceExtractor._parse('{"action":"update","updates":{}}').scenarios == ()


def test_user_range_numbers_take_the_unit_of_the_second_number():
    from app.application.use_cases.advice_numbers import user_numbers

    numbers = user_numbers("Nếu thu nhập giảm từ 35 xuống 20 triệu thì sao?")
    assert Decimal(35_000_000) in numbers and Decimal(20_000_000) in numbers


async def test_amount_is_derived_by_code_from_price_minus_own_capital_when_not_stated():
    profile = {key: value for key, value in FULL_PROFILE.items() if key != "amount"}
    use_case, repository, advisor, _ = _use_case(AdviceExtraction("update", profile))
    await _ask(use_case, uuid4(), "Mua nhà 4,5 tỷ, có sẵn 1,5 tỷ, vay phần còn lại 20 năm, thu nhập 40 triệu")
    assert advisor.calls[0].amount == 3_000_000_000
    assert "so_tien_vay_suy_ra" in use_case._completion.knowledge_context


async def test_money_extracted_with_wrong_magnitude_is_fixed_to_the_stated_number():
    profile = dict(FULL_PROFILE, monthly_expenses=120_000)
    use_case, repository, advisor, _ = _use_case(AdviceExtraction("update", profile))
    await _ask(use_case, uuid4(), "Vay 3 tỷ 20 năm, thu nhập 40 triệu, chi tiêu 12 triệu, có ổn không?")
    assert repository.advice_profile.monthly_expenses == 12_000_000
    assert advisor.calls[0].monthly_expenses == 12_000_000
