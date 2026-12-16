"""So từng số của frontend/src/lib/loan.js với finance/calculator.py (bản JS chỉ dùng ở chế độ dữ liệu mẫu).

Cần Node.js; máy không có Node thì bỏ qua. CI luôn có Node nên luôn chạy.
"""

import itertools
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from finance.calculator import ltv, max_loan, prepay_fee, schedule

LOAN_JS = Path(__file__).resolve().parents[2] / "frontend" / "src" / "lib" / "loan.js"
NODE = shutil.which("node")

SCRIPT = """
import { readFileSync } from "node:fs";
const { schedule, maxLoan, prepayFee, ltv } = await import(process.argv[1]);
const run = (fn, args) => { try { return { ok: fn(...args) }; } catch (e) { return { error: e.message }; } };
const fns = { schedule, maxLoan, prepayFee, ltv };
const cases = JSON.parse(readFileSync(0, "utf8"));
process.stdout.write(JSON.stringify(cases.map(([name, args]) => run(fns[name], args))));
"""


def _schedule_cases():
    amounts, months = (1, 999_999_999, 1_500_000_000, 20_000_000_000), (1, 12, 180, 240, 420)
    rates = (0, 5.5, 8.25, 10, 14)
    promos = ((None, 0, 0), (6.5, 12, 0), (0, 6, 3), (None, 0, 12))
    for amount, term, rate, method, (promo, promo_months, grace) in itertools.product(
            amounts, months, rates, ("annuity", "reducing_balance"), promos):
        yield "schedule", [amount, term, rate, method, promo, promo_months, grace]


def _other_cases():
    for value, income, rate, debt in itertools.product(
            (500_000_000, 3_000_000_000), (15_000_000, 40_000_000), (0, 8.5, 12), (0, 5_000_000, 50_000_000)):
        for method in ("annuity", "reducing_balance"):
            yield "maxLoan", [value, income, 240, rate, method, None, 0, 0, debt, 80, 0.5]
    for amount, percent in ((200_000_000, 1.5), (333_333_333, 0.75), (1, 50), (3, 50), (5, 50), (10, 120)):
        yield "prepayFee", [amount, percent]
    yield "ltv", [1_500_000_000, 2_500_000_000]


def _python(name, args):
    functions = {"schedule": schedule, "prepayFee": prepay_fee, "ltv": ltv}
    try:
        if name == "maxLoan":
            value, income, months, rate, method, promo, promo_months, grace, debt, max_ltv, max_dti = args
            return {"ok": max_loan(value, income, months, rate, method, promo, promo_months, grace,
                                   existing_monthly_debt=debt, max_ltv=max_ltv, max_dti=max_dti)}
        return {"ok": functions[name](*args)}
    except ValueError as exc:
        return {"error": str(exc)}


@pytest.mark.skipif(NODE is None, reason="Chưa cài Node.js")
def test_loan_js_giong_calculator_py():
    cases = [*_schedule_cases(), *_other_cases()]
    done = subprocess.run([NODE, "--input-type=module", "-e", SCRIPT, LOAN_JS.as_uri()],
                          input=json.dumps(cases), capture_output=True, text=True, encoding="utf-8", timeout=120)
    assert done.returncode == 0, done.stderr
    results = json.loads(done.stdout)
    assert len(results) == len(cases)
    for case, actual in zip(cases, results):
        expected = _python(*case)
        if case[0] == "maxLoan" and "ok" in expected:
            # JS đặt tên theo kiểu camelCase ở hàm nhưng giữ nguyên tên trường như Python
            assert {key: actual["ok"][key] for key in expected["ok"]} == expected["ok"], case
        else:
            assert actual == expected, case
