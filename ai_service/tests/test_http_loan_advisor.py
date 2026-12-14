import json
from dataclasses import fields
from decimal import Decimal

import httpx
import pytest

from app.domain.entities.advice_profile import AdviceProfile
from app.domain.entities.loan_advice import LoanAdviceInput, LoanAdviceResult
from app.domain.ports.loan_advisor import LoanAdviceError
from app.infrastructure.finance.http_loan_advisor import HttpLoanAdvisor

# Ví dụ chuẩn docs/api.md mục 3.6
REQUEST = LoanAdviceInput(
    amount=3_000_000_000, years=20, monthly_income=40_000_000, monthly_expenses=12_000_000,
    dependents=1, property_value=4_500_000_000, own_capital=1_500_000_000, age=35,
    income_type="luong_on_dinh",
)


def response_payload(**overrides):
    return {
        "input": {
            "amount": 3_000_000_000, "years": 20, "method": "annuity", "rate": 10.0,
            "promo_rate": None, "promo_duration_months": 0, "monthly_income": 40_000_000,
            "existing_monthly_debt": 0, "monthly_expenses": 12_000_000, "dependents": 1,
            "property_value": 4_500_000_000, "own_capital": 1_500_000_000, "age": 35,
            "income_type": "luong_on_dinh", "preferred_bank": None,
        },
        "rating": "rui_ro_cao",
        "reasons": ["DTI_VUOT_NGUONG", "DTI_VUOT_NGUONG_KHI_LAI_TANG_2", "TIEN_CON_LAI_AM"],
        "rate_scenarios": [
            {"code": "co_so", "rate": 10.0, "first_payment": 28_950_649, "max_payment": 28_950_729,
             "max_payment_month": 240, "total_interest": 3_948_155_840, "dti_percent": 72.38},
        ],
        "missing_fields": [],
        "updated_at": "2026-11-26",
        **overrides,
    }


def advisor_returning(payload=None, status=200):
    body = response_payload() if payload is None else payload
    return HttpLoanAdvisor("http://backend.test", transport=httpx.MockTransport(
        lambda request: httpx.Response(status, json=body),
    ))


async def test_posts_advise_without_none_fields_and_parses_example():
    def handler(request):
        assert request.method == "POST"
        assert str(request.url) == "http://backend.test/api/advise"
        body = json.loads(request.content)
        assert None not in body.values()  # không gửi trường None
        assert body == {
            "amount": 3_000_000_000, "years": 20, "method": "annuity", "promo_duration_months": 0,
            "monthly_income": 40_000_000, "existing_monthly_debt": 0, "monthly_expenses": 12_000_000,
            "dependents": 1, "property_value": 4_500_000_000, "own_capital": 1_500_000_000, "age": 35,
            "income_type": "luong_on_dinh",
        }
        return httpx.Response(200, json=response_payload())

    advisor = HttpLoanAdvisor("http://backend.test/", transport=httpx.MockTransport(handler))
    result = await advisor.advise(REQUEST)
    assert isinstance(result, LoanAdviceResult)
    assert result.rating == "rui_ro_cao"
    assert result.reasons[0] == "DTI_VUOT_NGUONG"
    assert result.missing_fields == ()
    assert result.updated_at == "2026-11-26"
    assert result.payload["rate_scenarios"][0]["first_payment"] == 28_950_649


async def test_posts_rate_and_promo_as_numbers():
    req = LoanAdviceInput(1_500_000_000, 20, "reducing_balance", Decimal("10.3"), Decimal("6.8"), 12)

    def handler(request):
        body = json.loads(request.content)
        assert body["rate"] == 10.3 and body["promo_rate"] == 6.8 and body["promo_duration_months"] == 12
        payload = response_payload()
        payload["input"] = {**payload["input"], "amount": 1_500_000_000}
        return httpx.Response(200, json=payload)

    advisor = HttpLoanAdvisor("http://backend.test", transport=httpx.MockTransport(handler))
    assert (await advisor.advise(req)).rating == "rui_ro_cao"


@pytest.mark.parametrize("status", [400, 422, 500])
async def test_http_errors_are_not_retryable_and_hide_backend_details(status):
    advisor = HttpLoanAdvisor("http://backend.test", transport=httpx.MockTransport(
        lambda request: httpx.Response(status, text="private backend details"),
    ))
    with pytest.raises(LoanAdviceError) as caught:
        await advisor.advise(REQUEST)
    assert caught.value.code == "LOAN_ADVICE_HTTP_ERROR"
    assert caught.value.retryable is False
    assert caught.value.stage == "advice"
    assert "private backend details" not in str(caught.value)


@pytest.mark.parametrize("error, code", [
    (httpx.ReadTimeout, "LOAN_ADVICE_TIMEOUT"),
    (httpx.ConnectError, "LOAN_ADVICE_UNAVAILABLE"),
])
async def test_transport_failures_use_safe_domain_errors(error, code):
    def handler(request):
        raise error("private transport details", request=request)

    advisor = HttpLoanAdvisor("http://backend.test", transport=httpx.MockTransport(handler))
    with pytest.raises(LoanAdviceError) as caught:
        await advisor.advise(REQUEST)
    assert caught.value.code == code
    assert caught.value.retryable is True


@pytest.mark.parametrize("payload", [
    response_payload(input={**response_payload()["input"], "amount": 1}),       # input.amount khác request
    response_payload(input={**response_payload()["input"], "years": 25}),
    response_payload(input={**response_payload()["input"], "years": True}),
    response_payload(input=None),
    response_payload(rating="tot"),                                             # rating lạ
    response_payload(rating=None),
    response_payload(rate_scenarios=None),
    response_payload(reasons="DTI"),
    response_payload(missing_fields=[1]),
    response_payload(updated_at=""),
    [],
])
async def test_rejects_mismatched_or_invalid_backend_results(payload):
    with pytest.raises(LoanAdviceError) as caught:
        await advisor_returning(payload).advise(REQUEST)
    assert caught.value.code == "LOAN_ADVICE_INVALID_RESPONSE"
    assert caught.value.retryable is False


async def test_invalid_json_is_not_a_successful_advice():
    advisor = HttpLoanAdvisor("http://backend.test", transport=httpx.MockTransport(
        lambda request: httpx.Response(200, text="not json"),
    ))
    with pytest.raises(LoanAdviceError) as caught:
        await advisor.advise(REQUEST)
    assert caught.value.code == "LOAN_ADVICE_INVALID_RESPONSE"


@pytest.mark.parametrize("kwargs", [
    {"amount": 0}, {"amount": True}, {"years": 36}, {"method": "equal_principal"},
    {"rate": Decimal("-1")}, {"rate": float("nan")}, {"promo_rate": Decimal("6")},
    {"promo_duration_months": 12}, {"monthly_income": 0}, {"monthly_income": True},
    {"dependents": 21}, {"age": 17}, {"income_type": "khac"}, {"preferred_bank": " "},
    {"preferred_bank": "BIDV"}, {"existing_monthly_debt": -1},
    {"emergency_savings": -1}, {"existing_debt_months": 0}, {"existing_debt_months": 421},
])
def test_loan_advice_input_rejects_invalid_values(kwargs):
    with pytest.raises((ValueError, TypeError)):
        LoanAdviceInput(**{"amount": 3_000_000_000, "years": 20, **kwargs})


def test_constructor_validates_base_url_and_timeout():
    with pytest.raises(ValueError):
        HttpLoanAdvisor(" ")
    with pytest.raises(ValueError):
        HttpLoanAdvisor("http://backend.test", timeout_seconds=0)


def fields_of(profile: AdviceProfile) -> dict:
    return {f.name: getattr(profile, f.name) for f in fields(profile) if f.name not in {"status", "pending_what_if", "earlier_what_if"}}


def test_loan_advice_input_accepts_advice_profile_fields_directly():
    # Góp ý PR #128: Hoàn (#112) truyền thẳng hồ sơ AdviceProfile, không phải tự đổi None
    profile = AdviceProfile(amount=3_000_000_000, years=20, status="collecting")
    request = LoanAdviceInput(**fields_of(profile))
    assert request.method == "annuity"
    assert request.promo_duration_months == 0
    assert request.existing_monthly_debt == 0


def test_none_defaults_are_left_out_of_body_as_backend_defaults():
    request = LoanAdviceInput(3_000_000_000, 20, method=None, promo_duration_months=None,
                              existing_monthly_debt=None)
    assert HttpLoanAdvisor._body(request) == {
        "amount": 3_000_000_000, "years": 20, "method": "annuity",
        "promo_duration_months": 0, "existing_monthly_debt": 0,
    }


def test_new_profile_fields_are_sent_to_backend():
    """#143: tiền dự phòng còn lại (HS-01) và số tháng còn lại của nợ hiện có (HS-08)."""
    request = LoanAdviceInput(3_000_000_000, 20, existing_monthly_debt=8_000_000,
                              emergency_savings=200_000_000, existing_debt_months=18)
    body = HttpLoanAdvisor._body(request)
    assert body["emergency_savings"] == 200_000_000
    assert body["existing_debt_months"] == 18
