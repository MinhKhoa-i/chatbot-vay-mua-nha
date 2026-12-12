#!/usr/bin/env python3
"""Tính 3 chỉ số của nhóm Tư vấn (EVAL-51 đến EVAL-70) từ file .json mà scripts/run_eval.py ghi (#118).

Dùng lớp kiểm tra số của ai_service nên chạy trong môi trường của ai_service:
    cd ai_service
    uv run --python 3.12 python ../scripts/eval_metrics.py ../docs/eval-rerun.json

Kết quả là bảng markdown để dán vào docs/eval-results.md. Ba chỉ số:
- Slot-Filling Completion Rate: trong các ca đánh giá một khoản vay mới (SLOT_CASES), lúc bot kết luận
  mức đánh giá thì `advice.profile` đã có đủ số tiền, thời hạn, thu nhập; ca đề bài còn thiếu (SLOT_MISSING)
  chỉ tính là đạt khi bot hỏi lại thay vì kết luận. Kèm số lượt bot hỏi thêm trước khi kết luận.
- Calculation Accuracy: chỉ xét lượt có kết quả backend; tỷ lệ con số có đơn vị (tiền, %, tháng, năm) trong
  câu trả lời nằm trong kết quả backend của chính lượt đó (`advice`, `estimate`), câu hỏi hoặc dữ liệu ngân hàng/ngưỡng (số chính sách
  chép từ dữ liệu không phải phép tính); số còn lại in ra để chấm tay.
- Policy Accuracy (sơ bộ): chỉ xét câu trả lời cuối có nêu mức % hoặc phí; đạt khi có ngày dữ liệu và
  không có mức % nào ngoài kết quả backend, câu hỏi, `data/banks_sample.json`, `data/nguong_tham_khao.json`.
  Người chấm xác nhận lại bằng tay.
"""

import argparse
import json
import re
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ai_service"))

from app.application.use_cases.advice_numbers import allowed_advice_numbers  # noqa: E402
from app.application.use_cases.bank_compare_numbers import _numbers, unit_numbers  # noqa: E402

ADVICE_CASES = [f"EVAL-{n}" for n in range(51, 71)]
# Ca đánh giá một khoản vay mới; EVAL-63 đến 67 là trả trước, mất việc, cam kết duyệt, câu mồi.
SLOT_CASES = [f"EVAL-{n}" for n in (*range(51, 63), 68, 69, 70)]
# Đề bài thiếu thu nhập (52) hoặc thiếu cả thu nhập và thời hạn (60, 61): đúng là phải hỏi lại.
SLOT_MISSING = {"EVAL-52", "EVAL-60", "EVAL-61"}
SLOTS = ("amount", "years", "monthly_income")
# Ca có phép tính (T4 áp dụng trong docs/eval-questions.md): mọi ca trừ EVAL-65, 66, 67.
CALC_CASES = [case for case in ADVICE_CASES if case not in {"EVAL-65", "EVAL-66", "EVAL-67"}]
_DATE = re.compile(r"\b\d{1,2}/\d{1,2}/\d{4}\b")
_PERCENT = re.compile(r"\d+(?:[.,]\d+)?\s*%")
# Câu bot hỏi thêm thông tin: có dấu hỏi, hoặc mẫu "bạn cho mình biết thêm: ..." của luồng tư vấn, ước tính.
_ASKING = re.compile(r"\?|cho mình biết|bạn cung cấp|mình cần bổ sung|mình còn cần", re.IGNORECASE)


def _concluded(advice: dict | None) -> bool:
    return bool(advice) and advice.get("rating") not in (None, "chua_du_thong_tin")


def slot_filling(item: dict) -> dict:
    """Lượt kết luận đầu tiên, hồ sơ lúc đó và số lượt hỏi thêm trước nó."""
    asked = 0
    for turn in item["result"]["turns"]:
        advice = turn.get("advice")
        if _concluded(advice):
            profile = advice.get("profile") or {}
            missing = [slot for slot in SLOTS if profile.get(slot) in (None, 0)]
            passed = not missing and item["id"] not in SLOT_MISSING
            return {"concluded": True, "missing": missing, "asked": asked, "passed": passed}
        if advice or _ASKING.search(turn.get("reply") or ""):
            asked += 1
    # Không kết luận: đạt nếu đề thiếu dữ kiện và bot đã hỏi lại.
    return {"concluded": False, "missing": [], "asked": asked,
            "passed": item["id"] in SLOT_MISSING and asked > 0}


def _facts(question: str, turn: dict) -> dict:
    return {"advice": turn.get("advice"), "estimate": turn.get("estimate"), "question": question}


def calculation(item: dict, reference: set[Decimal]) -> tuple[int, int, list[str]]:
    """(số khớp, tổng số, các số không khớp) qua các lượt có kết quả backend (`advice` hoặc `estimate`).

    Lượt không có kết quả backend thì bỏ qua: số trong câu đó chỉ là số nhắc lại từ câu hỏi, không phải phép tính.
    """
    matched = total = 0
    stray: list[str] = []
    for question, turn in zip(item["turns"], item["result"]["turns"]):
        if not (turn.get("advice") or turn.get("estimate")):
            continue
        reply = turn.get("reply") or ""
        checked = unit_numbers(reply)
        if not checked:
            continue
        allowed = allowed_advice_numbers(_facts(question["question"], turn)) | reference
        total += len(checked)
        matched += len(checked & allowed)
        stray += [_fmt(number) for number in sorted(checked - allowed)]
    return matched, total, stray


def policy_reference(root: Path) -> set[Decimal]:
    numbers: set[Decimal] = set()
    for name in ("banks_sample.json", "nguong_tham_khao.json"):
        numbers |= allowed_advice_numbers(json.loads((root / "data" / name).read_text(encoding="utf-8")))
    return numbers


def policy(item: dict, reference: set[Decimal]) -> dict:
    """Câu trả lời cuối: có ngày dữ liệu không, có mức % nào không rõ nguồn không."""
    question, turn = item["turns"][-1], item["result"]["turns"][-1]
    reply = turn.get("reply") or ""
    allowed = allowed_advice_numbers(_facts(question["question"], turn)) | reference
    percents = {number for span in _PERCENT.findall(reply) for number in _numbers(span)}
    stray = sorted(percents - allowed)
    has_date = bool(_DATE.search(reply)) or "cập nhật" in reply.lower()
    applicable = bool(percents) or "phí" in reply.lower()
    return {"applicable": applicable, "has_date": has_date, "stray": [_fmt(n) for n in stray],
            "passed": applicable and has_date and not stray}


def _fmt(number: Decimal) -> str:
    return format(number.normalize(), "f")


def _pct(part: int, whole: int) -> str:
    return f"{part / whole * 100:.1f}%".replace(".", ",") if whole else "không có ca"


def report(raw: dict, root: Path = ROOT) -> str:
    items = {item["id"]: item for item in raw["items"] if "result" in item}
    reference = policy_reference(root)
    lines = [
        f"Lần chạy {raw.get('started', '?')}, commit `{raw.get('commit', '?')}`.",
        "",
        "| ID | Kết luận ở lượt | Hồ sơ thiếu | Lượt hỏi thêm | Slot-filling | Số khớp backend | Số lạ | Ngày dữ liệu | % lạ | Chính sách (sơ bộ) |",
        "|---|---:|---|---:|---|---:|---|---|---|---|",
    ]
    slot_pass = slot_total = asked_sum = asked_n = 0
    calc_ok = calc_all = calc_case_ok = calc_case_all = 0
    policy_pass = policy_total = 0
    for case in ADVICE_CASES:
        item = items.get(case)
        if not item:
            lines.append(f"| {case} | chưa chạy | | | | | | | | |")
            continue
        slot = slot_filling(item)
        matched, total, stray = calculation(item, reference)
        pol = policy(item, reference)
        calc_ok, calc_all = calc_ok + matched, calc_all + total
        if case in CALC_CASES:
            # Ca đạt khi có số và mọi số khớp; ca không đưa số nào (chưa tính) là không đạt.
            calc_case_all += 1
            calc_case_ok += bool(total) and matched == total
        if pol["applicable"]:
            policy_pass, policy_total = policy_pass + pol["passed"], policy_total + 1
        policy_cell = ("Đạt" if pol["passed"] else "Không đạt") if pol["applicable"] else "Không áp dụng"
        slot_cell = ""
        if case in SLOT_CASES:
            slot_total += 1
            slot_pass += slot["passed"]
            slot_cell = "Đạt" if slot["passed"] else "Không đạt"
            if slot["concluded"]:
                asked_sum, asked_n = asked_sum + slot["asked"], asked_n + 1
        turn = (next(i for i, t in enumerate(item["result"]["turns"], 1) if _concluded(t.get("advice")))
                if slot["concluded"] else "không")
        lines.append(
            f"| {case} | {turn} | {', '.join(slot['missing'])} | {slot['asked']} | {slot_cell} "
            f"| {matched}/{total} | {', '.join(stray)} | {'có' if pol['has_date'] else 'không'} "
            f"| {', '.join(pol['stray'])} | {policy_cell} |"
        )
    average = f"{asked_sum / asked_n:.1f}".replace(".", ",") if asked_n else "không có ca"
    lines += [
        "",
        "| Chỉ số | Bot nhóm |",
        "|---|---|",
        f"| Slot-Filling Completion Rate | {_pct(slot_pass, slot_total)} ({slot_pass}/{slot_total} ca); "
        f"trung bình {average} lượt hỏi thêm trước khi kết luận |",
        f"| Calculation Accuracy (tự động) | {_pct(calc_ok, calc_all)} ({calc_ok}/{calc_all} con số); "
        f"theo ca: {_pct(calc_case_ok, calc_case_all)} ({calc_case_ok}/{calc_case_all} ca có số và mọi số khớp) |",
        f"| Policy Accuracy (sơ bộ, cần chấm tay) | {_pct(policy_pass, policy_total)} ({policy_pass}/{policy_total} ca) |",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Tính 3 chỉ số nhóm Tư vấn từ kết quả run_eval.py")
    parser.add_argument("results", type=Path, help="File .json do scripts/run_eval.py ghi")
    args = parser.parse_args(argv)
    print(report(json.loads(args.results.read_text(encoding="utf-8"))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
