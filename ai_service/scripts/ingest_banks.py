"""Nạp dữ liệu 8 ngân hàng, quy trình vay và chi phí mua nhà vào kho tri thức của ai_service.

Chạy từ thư mục ai_service/ (cần API và đúng một worker đang chạy, xem README mục 5):
    uv run python scripts/ingest_banks.py --dry-run
    uv run python scripts/ingest_banks.py --reviewed-by "Vương" --wait

Mỗi ngân hàng có logical_document_id cố định theo uuid5(NAMESPACE_URL, "bank:" + id) và
bank_code = id; 2 tài liệu bổ trợ (quy trình vay và chi phí mua nhà) không gắn bank_code.
Nội dung đổi thì API tạo phiên bản mới; tài liệu trùng nội dung (HTTP 200 hoặc 409
DOCUMENT_METADATA_CONFLICT) được bỏ qua như ingest_faq.py.
"""

import argparse
import json
import sys
import time
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from uuid import NAMESPACE_URL, UUID, uuid5

import httpx

# Cho phép chạy trực tiếp từ ai_service/ mà không cần đặt PYTHONPATH.
AI_SERVICE_DIR = Path(__file__).resolve().parents[1]
if str(AI_SERVICE_DIR) not in sys.path:
    sys.path.insert(0, str(AI_SERVICE_DIR))

from app.core.config import get_settings

REPO_ROOT = AI_SERVICE_DIR.parent
DEFAULT_BANKS_SOURCE = REPO_ROOT / "data" / "banks_sample.json"
DEFAULT_PROCESS_SOURCE = REPO_ROOT / "docs" / "quy-trinh-vay.md"
DEFAULT_COSTS_SOURCE = REPO_ROOT / "data" / "chi_phi_mua_nha.json"
MANIFEST_DIR = AI_SERVICE_DIR / "data" / "snapshots"

DEACTIVATE_OLD_SQL = """UPDATE knowledge_documents d SET is_active = false
WHERE d.is_active AND EXISTS (
    SELECT 1 FROM knowledge_documents n
    WHERE n.logical_document_id = d.logical_document_id
      AND n.version_no > d.version_no AND n.ingestion_status = 'published'
);"""


@dataclass(frozen=True)
class IngestDocument:
    doc_key: str
    filename: str
    title: str
    logical_id_key: str
    markdown: str
    source_url: str | None = None
    last_updated: str | None = None
    bank_code: str | None = None


def logical_id(key: str) -> UUID:
    return uuid5(NAMESPACE_URL, key)


def _fmt_vnd(amount: int | float | None) -> str:
    if amount is None:
        return "Chưa công bố"
    return f"{int(amount):,} VND".replace(",", ".")


def _fmt_rate(rate: int | float | None) -> str:
    if rate is None:
        return "Chưa công bố"
    return f"{rate}%/năm"


def _fmt_unit(value: int | float | None, unit: str) -> str:
    return "Chưa công bố" if value is None else f"{value}{unit}"


def bank_markdown(bank: dict) -> str:
    """Chuyển một bản ghi ngân hàng trong data/banks_sample.json thành tài liệu Markdown."""
    short_name = bank["short_name"]
    package_name = bank["package_name"]
    ir = bank.get("interest_rate") or {}
    promo = bank.get("promotions") or {}
    limit = bank.get("loan_limit") or {}
    elig = bank.get("eligibility") or {}
    fees = bank.get("fees") or {}

    lines: list[str] = [
        f"# {short_name} – {package_name}",
        "",
        "## 1. Gói vay",
        f"- Ngân hàng: {bank.get('name', short_name)} ({short_name}, mã: {bank.get('code', '')})",
        f"- Tên gói vay: {package_name}",
        f"- Website: {bank.get('website', '')}",
        f"- Phương thức trả nợ hỗ trợ: {', '.join(bank.get('repayment_methods', [])) or 'Chưa công bố'}",
        "",
        "## 2. Lãi suất và ưu đãi",
    ]

    if ir.get("promo_rate") is not None and ir.get("promo_duration_months") is not None:
        lines.append(
            f"- Lãi suất ưu đãi tiêu chuẩn: {ir['promo_rate']}%/năm trong {ir['promo_duration_months']} tháng đầu"
        )
    else:
        lines.append("- Lãi suất ưu đãi tiêu chuẩn: Chưa công bố mức cố định gắn với kỳ hạn cụ thể trên trang nguồn")

    lines.append(f"- Lãi suất tham chiếu áp dụng: {ir.get('reference_rate_type', 'Chưa công bố')}")
    if ir.get("adjustment_frequency_months"):
        lines.append(f"- Chu kỳ điều chỉnh lãi suất thả nổi: {ir['adjustment_frequency_months']} tháng/lần")
    if ir.get("floating_margin") is not None:
        lines.append(f"- Biên độ thả nổi công bố: {ir['floating_margin']}%/năm")
    if ir.get("floating_rate_estimated") is not None:
        lines.append(f"- Lãi suất thả nổi ước tính: {ir['floating_rate_estimated']}%/năm")

    rate_options = ir.get("rate_options") or []
    if rate_options:
        lines.append("- Các lựa chọn kỳ hạn ưu đãi:")
        for opt in rate_options:
            cond = f" ({opt['conditions']})" if opt.get("conditions") else ""
            lines.append(f"  - {opt['duration_months']} tháng: {opt['rate']}%/năm{cond}")

    fref = ir.get("floating_reference")
    if isinstance(fref, dict):
        lines.append("- Lãi suất tham chiếu sau ưu đãi (floating_reference):")
        lines.append(f"  - Tên lãi tham chiếu: {fref.get('reference_name', '')}")
        lines.append(f"  - Mức lãi tham chiếu: {_fmt_rate(fref.get('reference_rate_percent'))}")
        lines.append(
            f"  - Biên độ tối thiểu / tối đa: "
            f"{_fmt_rate(fref.get('margin_min_percent'))} / {_fmt_rate(fref.get('margin_max_percent'))}"
        )
        lines.append(f"  - Công thức / ghi chú: {fref.get('formula_description', '')}")
        lines.append(f"  - Ngày hiệu lực / rà soát (as_of): {fref.get('as_of', '')}")
        lines.append(f"  - Nguồn tham chiếu: {fref.get('source_url', '')}")

    lines.append(f"- Tóm tắt ưu đãi: {promo.get('summary', '')}")
    lines.append(f"- Thời gian ân hạn nợ gốc tối đa: {_fmt_unit(promo.get('grace_period_months', 0), ' tháng')}")
    special_offers = promo.get("special_offers") or []
    if special_offers:
        lines.append("- Ưu đãi kèm theo:")
        for so in special_offers:
            lines.append(f"  - {so}")

    offers = promo.get("offers") or []
    if offers:
        lines.append("- Danh sách gói ưu đãi chi tiết:")
        for off in offers:
            rate_str = _fmt_rate(off.get("rate"))
            months_str = f"{off['months']} tháng" if off.get("months") else "Chưa công bố kỳ cố định"
            lines.append(
                f"  - {off.get('name', '')}: lãi suất {rate_str}, kỳ hạn ưu đãi {months_str}. "
                f"Đối tượng: {off.get('target', '')}. Điều kiện: {off.get('conditions', '')} "
                f"(Số liệu ngày {off.get('as_of', '')}, nguồn: {off.get('source_url', '')})"
            )

    lines.extend([
        "",
        "## 3. Hạn mức và thời hạn",
        f"- Tỷ lệ cho vay tối đa (LTV): {_fmt_unit(limit.get('max_ltv_percent'), '%')}",
    ])
    if limit.get("max_ltv_note"):
        lines.append(f"- Ghi chú LTV: {limit['max_ltv_note']}")
    min_term = limit.get("min_loan_term_years")
    lines.append(
        f"- Thời hạn vay tối đa: {_fmt_unit(limit.get('max_loan_term_years'), ' năm')}"
        + f"; tối thiểu: {_fmt_unit(min_term, ' năm')}"
    )
    lines.append(f"- Số tiền vay tối thiểu: {_fmt_vnd(limit.get('min_loan_amount'))}")
    lines.append(f"- Số tiền vay tối đa: {_fmt_vnd(limit.get('max_loan_amount'))}")

    lines.extend(["", "## 4. Phí"])
    penalty = promo.get("early_repayment_penalty") or {}
    lines.append(f"- Phí trả nợ trước hạn: {penalty.get('description', 'Chưa công bố')}")
    if penalty.get("fee_published") and penalty.get("tiers"):
        bound_note = " (mức trần tối đa)" if penalty.get("rate_is_upper_bound") else ""
        for tier in penalty["tiers"]:
            lines.append(
                f"  - Năm {tier['from_year']} đến năm {tier['to_year']}: {tier['rate_percent']}%{bound_note}"
            )
    else:
        lines.append("  - Biểu phí chi tiết theo năm: Chưa công bố (không đồng nghĩa với miễn phí).")

    if isinstance(fees, dict) and fees:
        val_fee = fees.get("valuation_fee") or {}
        if val_fee:
            lines.append(
                f"- Phí thẩm định tài sản: {val_fee.get('amount_description', 'Chưa công bố')} "
                f"(Ngày {val_fee.get('as_of', '')}, nguồn: {val_fee.get('source_url', '')})"
            )
        late_fee = fees.get("late_payment_fee") or {}
        if late_fee:
            lines.append(
                f"- Phí trả chậm: {late_fee.get('rate_description', 'Chưa công bố')} "
                f"(Ngày {late_fee.get('as_of', '')}, nguồn: {late_fee.get('source_url', '')})"
            )
        ins = fees.get("insurance") or {}
        if ins:
            lines.append(f"- Bảo hiểm bắt buộc: {ins.get('mandatory', 'Chưa công bố')}")
            lines.append(f"- Bảo hiểm tự nguyện: {ins.get('optional', 'Chưa công bố')}")
            lines.append(
                f"- Mức phí bảo hiểm tham khảo: {ins.get('rate_description', 'Chưa công bố')} "
                f"(Ngày {ins.get('as_of', '')}, nguồn: {ins.get('source_url', '')})"
            )

    lines.extend([
        "",
        "## 5. Điều kiện vay",
        f"- Tuổi tối thiểu: {_fmt_unit(elig.get('min_age'), ' tuổi')}",
        f"- Tuổi tối đa khi kết thúc khoản vay: {_fmt_unit(elig.get('max_age_at_loan_end'), ' tuổi')}",
        f"- Đối tượng vay: {elig.get('borrower_scope', '')}",
        f"- Thu nhập tối thiểu hàng tháng: {_fmt_vnd(elig.get('min_monthly_income'))}",
    ])
    if elig.get("processing_time_days"):
        lines.append(f"- Thời gian xử lý hồ sơ tham khảo: {elig['processing_time_days']}")
    if elig.get("accepted_collateral"):
        lines.append("- Tài sản bảo đảm chấp nhận:")
        for col in elig["accepted_collateral"]:
            lines.append(f"  - {col}")
    if elig.get("general_requirements"):
        lines.append("- Yêu cầu chung:")
        for req in elig["general_requirements"]:
            lines.append(f"  - {req}")

    lines.extend(["", "## 6. Hồ sơ"])
    req_docs = elig.get("required_documents") or []
    if req_docs:
        for doc in req_docs:
            lines.append(f"- {doc}")
    else:
        lines.append("- Trang sản phẩm không liệt kê danh sách hồ sơ chi tiết.")
    if elig.get("documents_note"):
        lines.append(f"- Ghi chú hồ sơ: {elig['documents_note']}")

    lines.extend([
        "",
        "## 7. Nguồn và ngày cập nhật",
        f"- Nguồn chính thức: {bank.get('source_url', '')}",
        f"- Ngày cập nhật (last_updated): {bank.get('last_updated', '')}",
        "",
        "## 8. Lưu ý",
        bank.get("disclaimer", ""),
    ])
    return "\n".join(lines).strip() + "\n"


def costs_markdown(data: dict) -> str:
    """Chuyển data/chi_phi_mua_nha.json thành tài liệu Markdown."""
    lines: list[str] = [
        "# Chi phí mua nhà và vay vốn ngân hàng tại Việt Nam",
        "",
        data.get("description", ""),
        f"Ngày cập nhật chung: {data.get('updated_at', '')}",
        "",
    ]
    for group in data.get("cost_groups", []):
        lines.append(f"## {group.get('group_name', '')}")
        lines.append("")
        for item in group.get("items", []):
            lines.append(f"### {item.get('name', '')}")
            lines.append(f"- Cách tính / mức phí: {item.get('rate_description', '')}")
            lines.append(f"- Người trả thông thường: {item.get('payer_typical', '')}")
            lines.append(f"- Căn cứ pháp lý / áp dụng: {item.get('legal_basis', '')}")
            src = item.get("source_url") or "Không có văn bản chung (tùy ngân hàng/địa phương)"
            lines.append(f"- Nguồn: {src}")
            lines.append(f"- Ngày đối soát (as_of): {item.get('as_of', '')}")
            lines.append("")
    return "\n".join(lines).strip() + "\n"


def load_documents(
    banks_source: Path = DEFAULT_BANKS_SOURCE,
    process_source: Path = DEFAULT_PROCESS_SOURCE,
    costs_source: Path = DEFAULT_COSTS_SOURCE,
) -> list[IngestDocument]:
    """Đọc 8 ngân hàng, quy trình vay và chi phí mua nhà thành danh sách 10 tài liệu."""
    banks_data = json.loads(banks_source.read_text(encoding="utf-8"))
    banks = banks_data.get("banks")
    if not isinstance(banks, list) or not banks:
        raise SystemExit(f"{banks_source}: không có danh sách 'banks'.")

    docs: list[IngestDocument] = []
    seen_ids: set[str] = set()
    for bank in banks:
        bank_id = str(bank.get("id") or "").strip()
        if not bank_id:
            raise SystemExit(f"{banks_source}: thiếu trường 'id' ở một bản ghi ngân hàng.")
        if bank_id in seen_ids:
            raise SystemExit(f"{banks_source}: trùng bank id '{bank_id}'.")
        seen_ids.add(bank_id)
        docs.append(
            IngestDocument(
                doc_key=f"bank:{bank_id}",
                filename=f"bank_{bank_id}.md",
                title=f"{bank['short_name']} – {bank['package_name']}",
                logical_id_key=f"bank:{bank_id}",
                markdown=bank_markdown(bank),
                source_url=bank.get("source_url"),
                last_updated=bank.get("last_updated"),
                bank_code=bank_id,
            )
        )

    if not process_source.exists():
        raise SystemExit(f"Không tìm thấy file quy trình vay: {process_source}")
    process_md = process_source.read_text(encoding="utf-8")
    process_title = "Quy trình vay mua nhà tại các ngân hàng thương mại Việt Nam"
    for line in process_md.splitlines():
        if line.startswith("# "):
            process_title = line[2:].strip()
            break
    docs.append(
        IngestDocument(
            doc_key="doc:quy-trinh-vay",
            filename="quy-trinh-vay.md",
            title=process_title,
            logical_id_key="doc:quy-trinh-vay",
            markdown=process_md,
            source_url="https://vbpl.vn/",
            last_updated="2026-10-31",
            bank_code=None,
        )
    )

    costs_data = json.loads(costs_source.read_text(encoding="utf-8"))
    docs.append(
        IngestDocument(
            doc_key="doc:chi-phi-mua-nha",
            filename="chi-phi-mua-nha.md",
            title="Chi phí mua nhà và vay vốn ngân hàng tại Việt Nam",
            logical_id_key="doc:chi-phi-mua-nha",
            markdown=costs_markdown(costs_data),
            source_url=None,
            last_updated=costs_data.get("updated_at"),
            bank_code=None,
        )
    )
    return docs


def build_metadata(doc: IngestDocument, reviewed_by: str, reviewed_at: str) -> dict:
    metadata: dict = {
        "title": doc.title.strip(),
        "verified": True,
        "reviewed_by": reviewed_by,
        "reviewed_at": reviewed_at,
        "logical_document_id": str(logical_id(doc.logical_id_key)),
    }
    if doc.source_url:
        metadata["source_url"] = doc.source_url
    if doc.last_updated:
        metadata["last_updated"] = doc.last_updated
    if doc.bank_code:
        metadata["bank_code"] = doc.bank_code
    return metadata


def upload(client: httpx.Client, doc: IngestDocument, reviewed_by: str, reviewed_at: str) -> dict:
    response = client.post(
        "/api/v1/knowledge/documents",
        data={"metadata": json.dumps(build_metadata(doc, reviewed_by, reviewed_at), ensure_ascii=False)},
        files={"file": (doc.filename, doc.markdown.encode("utf-8"), "text/markdown")},
    )
    if response.status_code == 409:
        try:
            error = response.json()
        except ValueError:
            error = None
        if isinstance(error, dict) and error.get("detail") == "DOCUMENT_METADATA_CONFLICT":
            return {
                "skipped": True,
                "skip_reason": "DOCUMENT_METADATA_CONFLICT",
                "ingestion_status": "already_exists",
            }
    if response.is_error:
        raise SystemExit(f"{doc.doc_key}: HTTP {response.status_code}\n{response.text}")
    result = response.json()
    result["skipped"] = response.status_code == 200
    if result["skipped"]:
        result["skip_reason"] = "DOCUMENT_ALREADY_EXISTS"
    return result


def wait_until_done(
    client: httpx.Client,
    document_ids: dict[str, str],
    timeout: float,
    interval: float = 3.0,
    sleep=time.sleep,
) -> dict[str, str]:
    """Đợi các tài liệu chuyển sang published/failed; trả về {doc_key: trạng thái cuối}."""
    status = {doc_key: "queued" for doc_key in document_ids}
    deadline = time.monotonic() + timeout
    while True:
        for doc_key, document_id in document_ids.items():
            if status[doc_key] in {"published", "failed"}:
                continue
            response = client.get(f"/api/v1/knowledge/documents/{document_id}")
            if response.is_success:
                status[doc_key] = response.json().get("ingestion_status", status[doc_key])
        if all(s in {"published", "failed"} for s in status.values()) or time.monotonic() >= deadline:
            return status
        sleep(interval)


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Nạp dữ liệu 8 ngân hàng, quy trình vay và chi phí mua nhà vào kho tri thức ai_service"
    )
    parser.add_argument("--banks-source", type=Path, default=DEFAULT_BANKS_SOURCE)
    parser.add_argument("--process-source", type=Path, default=DEFAULT_PROCESS_SOURCE)
    parser.add_argument("--costs-source", type=Path, default=DEFAULT_COSTS_SOURCE)
    parser.add_argument("--base-url", default="http://127.0.0.1:8001")
    parser.add_argument("--reviewed-by", help="Tên người đã đối chiếu nội dung với nguồn")
    parser.add_argument(
        "--reviewed-at",
        help="Thời điểm review, ISO 8601 có múi giờ (mặc định: bây giờ). "
        "Chạy lại cùng lần review thì truyền lại đúng giá trị cũ.",
    )
    parser.add_argument("--limit", type=int, help="Chỉ nạp N tài liệu đầu tiên (để thử)")
    parser.add_argument("--dry-run", action="store_true", help="Chỉ in nội dung Markdown, không gửi lên API")
    parser.add_argument("--wait", action="store_true", help="Đợi tới khi mọi tài liệu published/failed")
    parser.add_argument("--wait-timeout", type=float, default=600.0, help="Số giây tối đa khi --wait")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    args = parse_args(sys.argv[1:] if argv is None else argv)
    docs = load_documents(args.banks_source, args.process_source, args.costs_source)
    if args.limit is not None:
        docs = docs[: args.limit]
    print(f"Tổng cộng {len(docs)} tài liệu (ngân hàng + quy trình vay + chi phí mua nhà)")

    if args.dry_run:
        for idx, doc in enumerate(docs, start=1):
            lid = logical_id(doc.logical_id_key)
            bank_info = f"bank_code={doc.bank_code}" if doc.bank_code else "bank_code=None"
            print(f"\n===== [{idx}/{len(docs)}] {doc.doc_key} | {bank_info} | logical_document_id={lid} =====")
            print(f"Title: {doc.title}")
            print(doc.markdown)
        print("Chạy thử: chưa gửi gì lên ai_service.")
        return 0

    reviewed_by = (args.reviewed_by or "").strip()
    if not reviewed_by:
        raise SystemExit("Cần --reviewed-by: tên người đã đối chiếu nội dung với nguồn.")
    reviewed_at = args.reviewed_at or datetime.now().astimezone().isoformat(timespec="seconds")
    parsed = datetime.fromisoformat(reviewed_at)
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise SystemExit("--reviewed-at phải có múi giờ, ví dụ 2026-12-08T09:00:00+07:00.")
    admin_api_key = get_settings().admin_api_key
    if not admin_api_key.strip():
        raise SystemExit("Thiếu ADMIN_API_KEY. Hãy đặt khóa quản trị trước khi gọi API.")

    results: dict[str, dict] = {}
    with httpx.Client(
        base_url=args.base_url,
        timeout=60.0,
        headers={"X-Admin-Key": admin_api_key},
    ) as client:
        for doc in docs:
            results[doc.doc_key] = upload(client, doc, reviewed_by, reviewed_at)
            result = results[doc.doc_key]
            if result["skipped"]:
                print(f"{doc.doc_key}: đã có sẵn ({result['skip_reason']})")
            else:
                print(
                    f"{doc.doc_key}: document_id={result['document_id']} "
                    f"status={result['ingestion_status']}"
                )
        uploaded = {k: r for k, r in results.items() if not r["skipped"]}
        final = {k: r["ingestion_status"] for k, r in uploaded.items()}
        if args.wait and uploaded:
            print("Đang đợi worker xử lý...")
            final = wait_until_done(
                client,
                {k: r["document_id"] for k, r in uploaded.items()},
                args.wait_timeout,
            )

    MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
    manifest = MANIFEST_DIR / f"banks_ingest_{datetime.now():%Y%m%d_%H%M%S}.json"
    manifest.write_text(
        json.dumps(
            {
                "reviewed_by": reviewed_by,
                "reviewed_at": reviewed_at,
                "banks_source": str(args.banks_source),
                "process_source": str(args.process_source),
                "costs_source": str(args.costs_source),
                "documents": {
                    k: {**r, "final_status": "already_exists" if r["skipped"] else final[k]}
                    for k, r in results.items()
                },
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    counts = Counter(final.values())
    summary = ", ".join(f"{k}: {v}" for k, v in sorted(counts.items()))
    skipped_count = len(results) - len(uploaded)
    status_summary = f" | {summary}" if summary else ""
    print(f"Đã có sẵn: {skipped_count} | Nạp mới: {len(uploaded)}{status_summary} | Danh sách: {manifest}")
    print(
        "Tài liệu đổi nội dung đã có phiên bản mới; retrieval chỉ dùng phiên bản mới nhất còn hợp lệ.\n"
        "Không bắt buộc: muốn dọn các phiên bản cũ, tắt chúng bằng SQL:\n" + DEACTIVATE_OLD_SQL
    )
    return 0 if set(final.values()) <= {"published"} or not args.wait else 1


if __name__ == "__main__":
    raise SystemExit(main())
