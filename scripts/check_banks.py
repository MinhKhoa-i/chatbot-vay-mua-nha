#!/usr/bin/env python3
"""
Script kiểm tra tính hợp lệ của file dữ liệu ngân hàng (data/banks_sample.json)
theo JSON Schema đã định nghĩa tại docs/schema.md.

Cách sử dụng:
    python scripts/check_banks.py
    python scripts/check_banks.py path/to/banks.json
    python scripts/check_banks.py --file data/banks_sample.json
"""

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Tuple

# Đảm bảo in tiếng Việt trên console Windows không bị UnicodeEncodeError
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# JSON Schema chuẩn hóa từ docs/schema.md
BANK_SCHEMA: Dict[str, Any] = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "BankLoanPackageList",
    "description": "Schema định dạng danh sách sản phẩm vay mua nhà của các ngân hàng thương mại",
    "type": "object",
    "required": ["version", "updated_at", "banks"],
    "properties": {
        "version": {"type": "string"},
        "updated_at": {"type": "string"},
        "description": {"type": "string"},
        "banks": {
            "type": "array",
            "items": {
                "type": "object",
                "required": [
                    "id",
                    "code",
                    "name",
                    "short_name",
                    "website",
                    "source_url",
                    "package_name",
                    "interest_rate",
                    "promotions",
                    "loan_limit",
                    "eligibility",
                    "repayment_methods",
                    "last_updated",
                    "disclaimer",
                ],
                "properties": {
                    "id": {"type": "string"},
                    "code": {"type": "string"},
                    "name": {"type": "string"},
                    "short_name": {"type": "string"},
                    "logo_url": {"type": ["string", "null"]},
                    "website": {"type": "string"},
                    "source_url": {"type": "string"},
                    "package_name": {"type": "string"},
                    "interest_rate": {
                        "type": "object",
                        "required": [
                            "promo_rate",
                            "promo_duration_months",
                            "floating_margin",
                            "reference_rate_type",
                            "adjustment_frequency_months",
                        ],
                        "properties": {
                            "promo_rate": {"type": ["number", "null"], "minimum": 0},
                            "promo_duration_months": {"type": ["integer", "null"], "minimum": 1},
                            "floating_margin": {"type": ["number", "null"], "minimum": 0},
                            "floating_rate_estimated": {"type": ["number", "null"]},
                            "reference_rate_type": {"type": "string"},
                            "adjustment_frequency_months": {"type": "integer", "minimum": 1},
                            "rate_options": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "required": ["duration_months", "rate"],
                                    "properties": {
                                        "duration_months": {"type": "integer"},
                                        "rate": {"type": "number"},
                                        "conditions": {"type": "string"},
                                    },
                                },
                            },
                            "floating_reference": {
                                "type": "object",
                                "required": [
                                    "reference_name",
                                    "reference_rate_percent",
                                    "margin_min_percent",
                                    "margin_max_percent",
                                    "formula_description",
                                    "as_of",
                                    "source_url",
                                ],
                                "properties": {
                                    "reference_name": {"type": "string"},
                                    "reference_rate_percent": {"type": ["number", "null"], "minimum": 0},
                                    "margin_min_percent": {"type": ["number", "null"], "minimum": 0},
                                    "margin_max_percent": {"type": ["number", "null"], "minimum": 0},
                                    "formula_description": {"type": "string"},
                                    "as_of": {"type": "string"},
                                    "source_url": {"type": "string"},
                                },
                            },
                        },
                    },
                    "promotions": {
                        "type": "object",
                        "required": ["summary", "grace_period_months", "early_repayment_penalty"],
                        "properties": {
                            "summary": {"type": "string"},
                            "grace_period_months": {"type": ["integer", "null"], "minimum": 0},
                            "early_repayment_penalty": {
                                "type": "object",
                                "required": ["fee_published", "rate_is_upper_bound", "description", "tiers"],
                                "properties": {
                                    "fee_published": {"type": "boolean"},
                                    "rate_is_upper_bound": {"type": "boolean"},
                                    "description": {"type": "string"},
                                    "tiers": {
                                        "type": "array",
                                        "items": {
                                            "type": "object",
                                            "required": ["from_year", "to_year", "rate_percent"],
                                            "properties": {
                                                "from_year": {"type": "integer"},
                                                "to_year": {"type": "integer"},
                                                "rate_percent": {"type": "number"},
                                            },
                                        },
                                    },
                                },
                            },
                            "special_offers": {
                                "type": "array",
                                "items": {"type": "string"},
                            },
                        },
                    },
                    "loan_limit": {
                        "type": "object",
                        "required": ["max_ltv_percent", "max_loan_term_years"],
                        "properties": {
                            "max_ltv_percent": {"type": ["number", "null"], "minimum": 1, "maximum": 100},
                            "max_ltv_note": {"type": "string"},
                            "max_loan_term_years": {"type": ["integer", "null"], "minimum": 1, "maximum": 50},
                            "min_loan_term_years": {"type": ["integer", "null"], "minimum": 1},
                            "max_loan_amount": {"type": ["number", "null"]},
                            "min_loan_amount": {"type": ["number", "null"]},
                        },
                    },
                    "eligibility": {
                        "type": "object",
                        "required": [
                            "min_age",
                            "max_age_at_loan_end",
                            "borrower_scope",
                            "accepted_collateral",
                            "general_requirements",
                        ],
                        "properties": {
                            "min_age": {"type": ["integer", "null"], "minimum": 18},
                            "max_age_at_loan_end": {"type": ["integer", "null"], "maximum": 80},
                            "borrower_scope": {"type": "string"},
                            "min_monthly_income": {"type": ["number", "null"]},
                            "accepted_collateral": {
                                "type": "array",
                                "items": {"type": "string"},
                            },
                            "processing_time_days": {"type": ["string", "null"]},
                            "general_requirements": {
                                "type": "array",
                                "items": {"type": "string"},
                            },
                        },
                    },
                    "repayment_methods": {
                        "type": "array",
                        "items": {"type": "string", "enum": ["annuity", "reducing_balance"]},
                    },
                    "last_updated": {"type": "string"},
                    "disclaimer": {"type": "string"},
                },
            },
        },
    },
}

DATE_REGEX = re.compile(r"^\d{4}-\d{2}-\d{2}$")
URL_REGEX = re.compile(r"^https?://")


def is_valid_date(date_str: str) -> bool:
    """Kiểm tra chuỗi định dạng YYYY-MM-DD hợp lệ."""
    if not isinstance(date_str, str) or not DATE_REGEX.match(date_str):
        return False
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def is_valid_url(url_str: str) -> bool:
    """Kiểm tra đường dẫn web hợp lệ."""
    return isinstance(url_str, str) and bool(URL_REGEX.match(url_str.strip()))


def check_as_of_staleness(as_of_str: str, label: str, warnings: List[str], max_days: int = 180) -> None:
    """Cảnh báo nếu ngày as_of cũ hơn 6 tháng (180 ngày)."""
    if not is_valid_date(as_of_str):
        return
    days_old = (datetime.now().date() - datetime.strptime(as_of_str, "%Y-%m-%d").date()).days
    if days_old > max_days:
        warnings.append(
            f"{label} có as_of ({as_of_str}) đã cũ hơn 6 tháng (cách nay {days_old} ngày); nên rà soát lại nguồn."
        )


def validate_with_jsonschema(data: Any) -> List[str]:
    """Kiểm tra dữ liệu qua thư viện jsonschema nếu có."""
    errors: List[str] = []
    try:
        import jsonschema

        validator = jsonschema.Draft7Validator(BANK_SCHEMA)
        for err in validator.iter_errors(data):
            path = " -> ".join(str(p) for p in err.absolute_path) or "root"
            errors.append(f"[JSONSchema] {path}: {err.message}")
    except ImportError:
        print("[CẢNH BÁO] Chưa cài jsonschema (pip install jsonschema), bỏ qua bước kiểm tra JSON Schema.")
    return errors


def validate_business_rules(data: Dict[str, Any]) -> Tuple[List[str], List[str]]:
    """Kiểm tra các ràng buộc nghiệp vụ chi tiết."""
    errors: List[str] = []
    warnings: List[str] = []

    # 1. Kiểm tra trường gốc
    if not isinstance(data, dict):
        return ["[Root] File phải chứa một JSON Object."], warnings

    for req_field in ["version", "updated_at", "banks"]:
        if req_field not in data:
            errors.append(f"[Root] Thiếu trường bắt buộc '{req_field}'")

    updated_at = data.get("updated_at")
    if updated_at and not is_valid_date(updated_at):
        errors.append(f"[Root] Trường 'updated_at' ('{updated_at}') không đúng định dạng YYYY-MM-DD")

    banks = data.get("banks")
    if not isinstance(banks, list):
        errors.append("[Root] Trường 'banks' phải là danh sách (array)")
        return errors, warnings

    bank_count = len(banks)
    if bank_count < 5 or bank_count > 8:
        warnings.append(
            f"[BankCount] Số lượng ngân hàng hiện tại là {bank_count} (khuyến nghị đủ từ 5 đến 8 ngân hàng)."
        )

    seen_ids = set()
    seen_codes = set()

    for idx, bank in enumerate(banks):
        prefix = f"[Bank #{idx + 1}"
        bank_id = bank.get("id", f"idx_{idx}")
        bank_code = bank.get("code", "")
        prefix += f" ({bank_code or bank_id})]"

        # ID & Code duy nhất
        if bank_id in seen_ids:
            errors.append(f"{prefix} Trùng lặp id: '{bank_id}'")
        seen_ids.add(bank_id)

        if bank_code:
            if bank_code in seen_codes:
                errors.append(f"{prefix} Trùng lặp mã ngân hàng (code): '{bank_code}'")
            seen_codes.add(bank_code)

        # Kiểm tra website và source_url
        website = bank.get("website")
        if not website or not is_valid_url(website):
            errors.append(f"{prefix} Trường 'website' ('{website}') không hợp lệ (cần bắt đầu bằng http:// hoặc https://)")

        source_url = bank.get("source_url")
        if not source_url or not is_valid_url(source_url):
            errors.append(
                f"{prefix} Trường 'source_url' ('{source_url}') không hợp lệ hoặc bị thiếu (bắt buộc theo yêu cầu nghiệp vụ)"
            )

        # Kiểm tra last_updated
        last_updated = bank.get("last_updated")
        if not last_updated:
            errors.append(f"{prefix} Thiếu trường bắt buộc 'last_updated'")
        elif not is_valid_date(last_updated):
            errors.append(f"{prefix} Trường 'last_updated' ('{last_updated}') không đúng định dạng YYYY-MM-DD")
        else:
            # Kiểm tra bản ghi cũ hơn 30 ngày
            days_old = (datetime.now().date() - datetime.strptime(last_updated, "%Y-%m-%d").date()).days
            if days_old > 30:
                warnings.append(
                    f"{prefix} Bản ghi chưa được rà soát hơn 30 ngày (last_updated: {last_updated}, cách nay {days_old} ngày). "
                    f"Nên cập nhật lãi suất từ {bank.get('source_url', 'nguồn chính thức')}."
                )

        # Lãi suất
        ir = bank.get("interest_rate", {})
        if isinstance(ir, dict):
            promo_rate = ir.get("promo_rate")
            promo_dur = ir.get("promo_duration_months")

            # Luật: promo_rate và promo_duration_months phải cùng có giá trị hoặc cùng null (phục vụ calculator.py)
            if (promo_rate is None and promo_dur is not None) or (promo_rate is not None and promo_dur is None):
                errors.append(
                    f"{prefix} 'promo_rate' và 'promo_duration_months' phải cùng có giá trị hoặc cùng null"
                )

            if promo_rate is not None:
                if not isinstance(promo_rate, (int, float)) or promo_rate < 0:
                    errors.append(f"{prefix} 'interest_rate.promo_rate' phải là số >= 0 hoặc null")
                elif promo_rate > 20:
                    warnings.append(f"{prefix} Lãi suất ưu đãi {promo_rate}%/năm có vẻ cao bất thường (>20%)")

            if promo_dur is not None:
                if not isinstance(promo_dur, int) or promo_dur <= 0:
                    errors.append(f"{prefix} 'interest_rate.promo_duration_months' phải là số nguyên dương hoặc null")

            margin = ir.get("floating_margin")
            if margin is not None and (not isinstance(margin, (int, float)) or margin < 0):
                errors.append(f"{prefix} 'interest_rate.floating_margin' phải là số >= 0 hoặc null")

            floating_est = ir.get("floating_rate_estimated")
            if floating_est is not None and not isinstance(floating_est, (int, float)):
                errors.append(f"{prefix} 'interest_rate.floating_rate_estimated' phải là số hoặc null")

            # Kiểm tra floating_reference nếu có
            fref = ir.get("floating_reference")
            if fref is not None:
                if not isinstance(fref, dict):
                    errors.append(f"{prefix} 'interest_rate.floating_reference' phải là object")
                else:
                    for req_f in ["reference_name", "formula_description", "as_of", "source_url"]:
                        if req_f not in fref or not isinstance(fref[req_f], str) or not fref[req_f].strip():
                            errors.append(f"{prefix} 'floating_reference.{req_f}' bắt buộc và phải là chuỗi không rỗng")
                    as_of_val = fref.get("as_of")
                    if as_of_val and not is_valid_date(as_of_val):
                        errors.append(f"{prefix} 'floating_reference.as_of' ('{as_of_val}') không đúng định dạng YYYY-MM-DD")
                    elif as_of_val:
                        check_as_of_staleness(as_of_val, f"{prefix} floating_reference", warnings)
                    f_url = fref.get("source_url")
                    if f_url and not is_valid_url(f_url):
                        errors.append(f"{prefix} 'floating_reference.source_url' ('{f_url}') không phải URL hợp lệ")
                    for num_f in ["reference_rate_percent", "margin_min_percent", "margin_max_percent"]:
                        val = fref.get(num_f)
                        if val is not None and (not isinstance(val, (int, float)) or val < 0):
                            errors.append(f"{prefix} 'floating_reference.{num_f}' phải là số >= 0 hoặc null")
        else:
            errors.append(f"{prefix} 'interest_rate' phải là object")

        # Hạn mức & thời hạn
        limit = bank.get("loan_limit", {})
        if isinstance(limit, dict):
            max_ltv = limit.get("max_ltv_percent")
            if max_ltv is not None and (not isinstance(max_ltv, (int, float)) or not (1 <= max_ltv <= 100)):
                errors.append(f"{prefix} 'loan_limit.max_ltv_percent' ({max_ltv}) phải từ 1 đến 100 hoặc null")

            max_term = limit.get("max_loan_term_years")
            if max_term is not None and (not isinstance(max_term, int) or not (1 <= max_term <= 50)):
                errors.append(f"{prefix} 'loan_limit.max_loan_term_years' ({max_term}) phải là số nguyên từ 1 đến 50 hoặc null")
        else:
            errors.append(f"{prefix} 'loan_limit' phải là object")

        # Phương thức trả nợ
        methods = bank.get("repayment_methods")
        if not isinstance(methods, list) or len(methods) == 0:
            errors.append(f"{prefix} 'repayment_methods' phải là danh sách không rỗng")
        else:
            valid_methods = {"annuity", "reducing_balance"}
            for m in methods:
                if m not in valid_methods:
                    errors.append(f"{prefix} Phương thức trả nợ '{m}' không hợp lệ (chỉ chấp nhận 'annuity', 'reducing_balance')")

        # Ưu đãi & phạt tất toán
        promotions = bank.get("promotions", {})
        if isinstance(promotions, dict):
            penalty = promotions.get("early_repayment_penalty", {})
            if isinstance(penalty, dict):
                # Kiểm tra fee_published và rate_is_upper_bound
                if "fee_published" not in penalty:
                    errors.append(f"{prefix} 'early_repayment_penalty' thiếu trường bắt buộc 'fee_published'")
                elif not isinstance(penalty["fee_published"], bool):
                    errors.append(f"{prefix} 'early_repayment_penalty.fee_published' phải là kiểu boolean (true/false)")

                if "rate_is_upper_bound" not in penalty:
                    errors.append(f"{prefix} 'early_repayment_penalty' thiếu trường bắt buộc 'rate_is_upper_bound'")
                elif not isinstance(penalty["rate_is_upper_bound"], bool):
                    errors.append(f"{prefix} 'early_repayment_penalty.rate_is_upper_bound' phải là kiểu boolean (true/false)")

                fee_pub = penalty.get("fee_published")
                rate_upper = penalty.get("rate_is_upper_bound")

                tiers = penalty.get("tiers")
                if not isinstance(tiers, list):
                    errors.append(f"{prefix} 'early_repayment_penalty.tiers' phải là danh sách (array)")
                else:
                    # fee_published phải bằng true khi và chỉ khi tiers khác rỗng
                    if isinstance(fee_pub, bool):
                        if fee_pub and len(tiers) == 0:
                            errors.append(f"{prefix} 'fee_published' là true nhưng 'tiers' lại rỗng")
                        elif not fee_pub and len(tiers) > 0:
                            errors.append(f"{prefix} 'fee_published' là false nhưng 'tiers' không rỗng (chưa công bố biểu phí thì tiers phải là [])")

                    # rate_is_upper_bound = true chỉ hợp lệ khi fee_published = true
                    if isinstance(fee_pub, bool) and isinstance(rate_upper, bool):
                        if rate_upper and not fee_pub:
                            errors.append(f"{prefix} 'rate_is_upper_bound' = true không hợp lệ khi 'fee_published' = false")

                    for t_idx, tier in enumerate(tiers):
                        if not isinstance(tier, dict):
                            errors.append(f"{prefix} Bậc phí #{t_idx + 1} phải là object")
                        else:
                            for f in ["from_year", "to_year", "rate_percent"]:
                                if f not in tier:
                                    errors.append(f"{prefix} Bậc phí #{t_idx + 1} thiếu trường '{f}'")
            else:
                errors.append(f"{prefix} 'promotions.early_repayment_penalty' phải là object")

            # Kiểm tra promotions.offers[] (Phần B)
            offers = promotions.get("offers")
            if offers is not None:
                if not isinstance(offers, list):
                    errors.append(f"{prefix} 'promotions.offers' phải là danh sách (array)")
                else:
                    for o_idx, offer in enumerate(offers):
                        o_label = f"{prefix} promotions.offers[{o_idx}]"
                        if not isinstance(offer, dict):
                            errors.append(f"{o_label} phải là object")
                            continue
                        for req_o in ["name", "conditions", "target", "as_of", "source_url"]:
                            if not isinstance(offer.get(req_o), str) or not offer[req_o].strip():
                                errors.append(f"{o_label} thiếu hoặc rỗng trường '{req_o}'")
                        o_rate = offer.get("rate")
                        if o_rate is not None and (not isinstance(o_rate, (int, float)) or o_rate < 0):
                            errors.append(f"{o_label}.rate phải là số >= 0 hoặc null")
                        o_months = offer.get("months")
                        if o_months is not None and (not isinstance(o_months, int) or isinstance(o_months, bool) or o_months < 1):
                            errors.append(f"{o_label}.months phải là số nguyên >= 1 hoặc null")
                        o_as_of = offer.get("as_of")
                        if o_as_of and not is_valid_date(o_as_of):
                            errors.append(f"{o_label}.as_of ('{o_as_of}') không đúng định dạng YYYY-MM-DD")
                        elif o_as_of:
                            check_as_of_staleness(o_as_of, o_label, warnings)
                        o_url = offer.get("source_url")
                        if o_url and not is_valid_url(o_url):
                            errors.append(f"{o_label}.source_url ('{o_url}') không phải URL hợp lệ")
        else:
            errors.append(f"{prefix} 'promotions' phải là object")

        # Kiểm tra nhóm fees (Phần B)
        fees = bank.get("fees")
        if fees is not None:
            if not isinstance(fees, dict):
                errors.append(f"{prefix} 'fees' phải là object")
            else:
                for fee_key in ["valuation_fee", "late_payment_fee", "insurance"]:
                    f_obj = fees.get(fee_key)
                    if not isinstance(f_obj, dict):
                        errors.append(f"{prefix} fees.{fee_key} bắt buộc và phải là object")
                        continue
                    f_as_of = f_obj.get("as_of")
                    if not f_as_of or not is_valid_date(f_as_of):
                        errors.append(f"{prefix} fees.{fee_key}.as_of ('{f_as_of}') thiếu hoặc sai định dạng YYYY-MM-DD")
                    else:
                        check_as_of_staleness(f_as_of, f"{prefix} fees.{fee_key}", warnings)
                    f_url = f_obj.get("source_url")
                    if not f_url or not is_valid_url(f_url):
                        errors.append(f"{prefix} fees.{fee_key}.source_url ('{f_url}') thiếu hoặc không hợp lệ")
                if isinstance(fees.get("valuation_fee"), dict):
                    if not isinstance(fees["valuation_fee"].get("amount_description"), str):
                        errors.append(f"{prefix} fees.valuation_fee.amount_description phải là chuỗi")
                    amt = fees["valuation_fee"].get("amount_vnd")
                    if amt is not None and (not isinstance(amt, (int, float)) or amt < 0):
                        errors.append(f"{prefix} fees.valuation_fee.amount_vnd phải là số >= 0 hoặc null")
                if isinstance(fees.get("late_payment_fee"), dict):
                    if not isinstance(fees["late_payment_fee"].get("rate_description"), str):
                        errors.append(f"{prefix} fees.late_payment_fee.rate_description phải là chuỗi")
                    rp = fees["late_payment_fee"].get("rate_percent")
                    if rp is not None and (not isinstance(rp, (int, float)) or rp < 0):
                        errors.append(f"{prefix} fees.late_payment_fee.rate_percent phải là số >= 0 hoặc null")
                if isinstance(fees.get("insurance"), dict):
                    for ik in ["mandatory", "optional", "rate_description"]:
                        if not isinstance(fees["insurance"].get(ik), str) or not fees["insurance"][ik].strip():
                            errors.append(f"{prefix} fees.insurance.{ik} bắt buộc và phải là chuỗi không rỗng")

        # Kiểm tra eligibility.required_documents (Phần B)
        elig = bank.get("eligibility", {})
        if isinstance(elig, dict):
            req_docs = elig.get("required_documents")
            if req_docs is not None:
                if not isinstance(req_docs, list) or not all(isinstance(x, str) and x.strip() for x in req_docs):
                    errors.append(f"{prefix} 'eligibility.required_documents' phải là danh sách chuỗi không rỗng")

    return errors, warnings


def check_banks_file(file_path: Path) -> bool:
    """Hàm chính kiểm tra file dữ liệu ngân hàng."""
    print(f"=== ĐANG KIỂM TRA FILE: {file_path.resolve()} ===")

    if not file_path.exists():
        print(f"[LỖI] Không tìm thấy file: {file_path}")
        return False

    try:
        with file_path.open("r", encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as exc:
        print(f"[LỖI] Cú pháp JSON không hợp lệ tại dòng {exc.lineno}, cột {exc.colno}: {exc.msg}")
        return False
    except Exception as exc:
        print(f"[LỖI] Không thể đọc file: {exc}")
        return False

    schema_errors = validate_with_jsonschema(data)
    biz_errors, warnings = validate_business_rules(data)

    all_errors = schema_errors + biz_errors

    # In cảnh báo (nếu có)
    if warnings:
        print("\n[CẢNH BÁO]:")
        for w in warnings:
            print(f"  * {w}")

    # In kết quả kiểm tra
    if all_errors:
        print(f"\n[THẤT BẠI] Tìm thấy {len(all_errors)} lỗi schema / dữ liệu:")
        for idx, err in enumerate(all_errors, start=1):
            print(f"  {idx}. {err}")
        return False

    banks = data.get("banks", [])
    print(f"\n[THÀNH CÔNG] File dữ liệu hoàn toàn hợp lệ theo Schema!")
    print(f"  * Phiên bản dữ liệu: {data.get('version')}")
    print(f"  * Ngày cập nhật chung (updated_at): {data.get('updated_at')}")
    print(f"  * Tổng số ngân hàng: {len(banks)}")
    print("\nChi tiết danh sách ngân hàng:")
    print(f"{'STT':<4} | {'Mã':<6} | {'Tên NH':<14} | {'Gói vay':<35} | {'Lãi suất':<10} | {'LTV':<6} | {'Thời hạn':<8} | {'Nguồn URL':<30}")
    print("-" * 125)
    for idx, b in enumerate(banks, start=1):
        ir = b.get("interest_rate", {})
        if ir.get("promo_rate") is not None:
            rate_str = f"{ir.get('promo_rate')}% ({ir.get('promo_duration_months')}T)"
        else:
            rate_str = "Chưa công bố"
        ltv, term = (b.get("loan_limit", {}).get(k) for k in ("max_ltv_percent", "max_loan_term_years"))
        ltv_str = "-" if ltv is None else f"{ltv}%"
        term_str = "-" if term is None else f"{term} năm"
        source = b.get("source_url", "")
        if len(source) > 30:
            source = source[:27] + "..."
        pkg = b.get("package_name", "")
        if len(pkg) > 35:
            pkg = pkg[:32] + "..."
        print(f"{idx:<4} | {b.get('code', ''):<6} | {b.get('short_name', ''):<14} | {pkg:<35} | {rate_str:<10} | {ltv_str:<6} | {term_str:<8} | {source:<30}")

    return True


def check_chi_phi_mua_nha_file(file_path: Path) -> bool:
    """Kiểm tra tính hợp lệ của data/chi_phi_mua_nha.json."""
    print(f"\n=== ĐANG KIỂM TRA FILE: {file_path.resolve()} ===")
    if not file_path.exists():
        print(f"[LỖI] Không tìm thấy file: {file_path}")
        return False
    try:
        with file_path.open("r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as exc:
        print(f"[LỖI] Không thể đọc JSON: {exc}")
        return False

    errors: List[str] = []
    warnings: List[str] = []
    for req in ["version", "updated_at", "description", "cost_groups"]:
        if req not in data:
            errors.append(f"[Root] Thiếu trường '{req}'")
    if data.get("updated_at") and not is_valid_date(data["updated_at"]):
        errors.append(f"[Root] updated_at ('{data['updated_at']}') không hợp lệ")

    total_items = 0
    for g_idx, group in enumerate(data.get("cost_groups", [])):
        if not isinstance(group, dict):
            errors.append(f"cost_groups[{g_idx}] phải là object")
            continue
        for i_idx, item in enumerate(group.get("items", [])):
            total_items += 1
            iprefix = f"[{item.get('code', f'item_{i_idx}')}]"
            for req_i in ["code", "name", "rate_description", "payer_typical", "legal_basis", "as_of"]:
                if not isinstance(item.get(req_i), str) or not item[req_i].strip():
                    errors.append(f"{iprefix} thiếu hoặc rỗng '{req_i}'")
            as_of = item.get("as_of")
            if as_of and not is_valid_date(as_of):
                errors.append(f"{iprefix} as_of ('{as_of}') không đúng YYYY-MM-DD")
            elif as_of:
                check_as_of_staleness(as_of, iprefix, warnings)
            s_url = item.get("source_url")
            if s_url is not None and not is_valid_url(s_url):
                errors.append(f"{iprefix} source_url ('{s_url}') không hợp lệ")
            if item.get("code") == "registration_fee":
                rp = item.get("rate_percent")
                if not isinstance(rp, (int, float)) or isinstance(rp, bool) or rp <= 0:
                    errors.append(f"{iprefix} thiếu hoặc sai kiểu 'rate_percent' (phải là số > 0)")
            if item.get("code") == "notary_fee_contract":
                brackets = item.get("brackets")
                if not isinstance(brackets, list) or len(brackets) == 0:
                    errors.append(f"{iprefix} thiếu hoặc rỗng danh sách 'brackets'")
                else:
                    for b_idx, br in enumerate(brackets):
                        if not isinstance(br, dict):
                            errors.append(f"{iprefix} brackets[{b_idx}] phải là object")
                            continue
                        up_to = br.get("up_to")
                        if up_to is not None and (not isinstance(up_to, (int, float)) or isinstance(up_to, bool) or up_to <= 0):
                            errors.append(f"{iprefix} brackets[{b_idx}].up_to phải là số > 0 hoặc null")
                        for bk in ["fixed", "percent", "over"]:
                            bv = br.get(bk)
                            if not isinstance(bv, (int, float)) or isinstance(bv, bool) or bv < 0:
                                errors.append(f"{iprefix} brackets[{b_idx}].{bk} phải là số >= 0")
                max_fee = item.get("max_fee")
                if not isinstance(max_fee, (int, float)) or isinstance(max_fee, bool) or max_fee <= 0:
                    errors.append(f"{iprefix} thiếu hoặc sai kiểu 'max_fee' (phải là số > 0)")

    if warnings:
        print("\n[CẢNH BÁO]:")
        for w in warnings:
            print(f"  * {w}")
    if errors:
        print(f"[THẤT BẠI] Tìm thấy {len(errors)} lỗi:")
        for e in errors:
            print(f"  - {e}")
        return False
    print(f"[THÀNH CÔNG] chi_phi_mua_nha.json hợp lệ! (Phiên bản {data.get('version')}, {total_items} khoản chi phí)")
    return True


def check_nguong_tham_khao_file(file_path: Path) -> bool:
    """Kiểm tra tính hợp lệ của data/nguong_tham_khao.json."""
    print(f"\n=== ĐANG KIỂM TRA FILE: {file_path.resolve()} ===")
    if not file_path.exists():
        print(f"[LỖI] Không tìm thấy file: {file_path}")
        return False
    try:
        with file_path.open("r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as exc:
        print(f"[LỖI] Không thể đọc JSON: {exc}")
        return False

    errors: List[str] = []
    warnings: List[str] = []
    for req in ["version", "updated_at", "description", "thresholds"]:
        if req not in data:
            errors.append(f"[Root] Thiếu trường '{req}'")
    if data.get("updated_at") and not is_valid_date(data["updated_at"]):
        errors.append(f"[Root] updated_at ('{data['updated_at']}') không hợp lệ")

    thresholds = data.get("thresholds", {})
    if not isinstance(thresholds, dict):
        errors.append("[Root] 'thresholds' phải là object")
    else:
        for req_t in [
            "dti",
            "ltv",
            "equity_ratio",
            "emergency_fund",
            "stress_test",
            "income_drop",
            "min_residual_income",
            "assumed_rate_after_promo",
        ]:
            if req_t not in thresholds:
                errors.append(f"[thresholds] Thiếu nhóm '{req_t}'")
        for key, obj in thresholds.items():
            if not isinstance(obj, dict):
                errors.append(f"[thresholds.{key}] phải là object")
                continue
            for rf in ["name", "unit", "basis", "as_of"]:
                if not isinstance(obj.get(rf), str) or not obj[rf].strip():
                    errors.append(f"[thresholds.{key}] thiếu hoặc rỗng '{rf}'")
            as_of = obj.get("as_of")
            if as_of and not is_valid_date(as_of):
                errors.append(f"[thresholds.{key}] as_of ('{as_of}') không đúng YYYY-MM-DD")
            elif as_of:
                check_as_of_staleness(as_of, f"[thresholds.{key}]", warnings)
            s_url = obj.get("source_url")
            if s_url is not None and not is_valid_url(s_url):
                errors.append(f"[thresholds.{key}] source_url ('{s_url}') không hợp lệ")
        st = thresholds.get("stress_test", {})
        if isinstance(st, dict):
            scenarios = st.get("scenarios", [])
            if not isinstance(scenarios, list) or len(scenarios) < 2:
                errors.append("[thresholds.stress_test] phải có ít nhất 2 kịch bản (+2% và +4%)")

        inc_drop = thresholds.get("income_drop", {})
        if isinstance(inc_drop, dict):
            id_scenarios = inc_drop.get("scenarios", [])
            if not isinstance(id_scenarios, list) or len(id_scenarios) < 2:
                errors.append("[thresholds.income_drop] phải có ít nhất 2 kịch bản giảm thu nhập")
            else:
                for idx_s, sc in enumerate(id_scenarios):
                    if not isinstance(sc, dict) or not sc.get("code"):
                        errors.append(f"[thresholds.income_drop.scenarios[{idx_s}]] thiếu 'code'")
                    dp = sc.get("drop_percent") if isinstance(sc, dict) else None
                    if not isinstance(dp, (int, float)) or isinstance(dp, bool) or dp <= 0:
                        errors.append(f"[thresholds.income_drop.scenarios[{idx_s}]] 'drop_percent' phải là số > 0")

        mri = thresholds.get("min_residual_income", {})
        if isinstance(mri, dict):
            for mk in ["first_person", "each_additional_person"]:
                mv = mri.get(mk)
                if not isinstance(mv, (int, float)) or isinstance(mv, bool) or mv <= 0:
                    errors.append(f"[thresholds.min_residual_income] '{mk}' phải là số > 0")

        arap = thresholds.get("assumed_rate_after_promo", {})
        if isinstance(arap, dict):
            rv = arap.get("rate_percent")
            if not isinstance(rv, (int, float)) or isinstance(rv, bool) or rv <= 0:
                errors.append("[thresholds.assumed_rate_after_promo] 'rate_percent' phải là số > 0")

    if warnings:
        print("\n[CẢNH BÁO]:")
        for w in warnings:
            print(f"  * {w}")
    if errors:
        print(f"[THẤT BẠI] Tìm thấy {len(errors)} lỗi:")
        for e in errors:
            print(f"  - {e}")
        return False
    print(f"[THÀNH CÔNG] nguong_tham_khao.json hợp lệ! (Phiên bản {data.get('version')}, {len(thresholds)} nhóm ngưỡng)")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Kiểm tra schema và tính hợp lệ của dữ liệu ngân hàng")
    parser.add_argument(
        "file",
        nargs="?",
        default="data/banks_sample.json",
        help="Đường dẫn file dữ liệu json (mặc định: data/banks_sample.json)",
    )
    parser.add_argument(
        "--file",
        dest="file_flag",
        default=None,
        help="Đường dẫn file dữ liệu json thay thế",
    )
    args = parser.parse_args()

    target_str = args.file_flag if args.file_flag else args.file
    target_file = Path(target_str)
    success = check_banks_file(target_file)

    # Nếu chạy mặc định với data/banks_sample.json, kiểm tra luôn 2 file bổ trợ Phần B
    if target_str.replace("\\", "/") == "data/banks_sample.json":
        base_dir = target_file.parent
        ok_chi_phi = check_chi_phi_mua_nha_file(base_dir / "chi_phi_mua_nha.json")
        ok_nguong = check_nguong_tham_khao_file(base_dir / "nguong_tham_khao.json")
        success = success and ok_chi_phi and ok_nguong

    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
