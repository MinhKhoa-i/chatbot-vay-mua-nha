import json
import os
import subprocess
import sys
from collections import Counter
from types import SimpleNamespace
from uuid import NAMESPACE_URL, uuid5

import httpx
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from scripts import ingest_banks


def test_load_documents_returns_10_docs_8_banks_plus_process_and_costs():
    docs = ingest_banks.load_documents()
    assert len(docs) == 10
    bank_docs = [d for d in docs if d.bank_code is not None]
    non_bank_docs = [d for d in docs if d.bank_code is None]
    assert len(bank_docs) == 8
    assert len(non_bank_docs) == 2
    assert {d.bank_code for d in bank_docs} == {
        "vietcombank",
        "bidv",
        "techcombank",
        "vietinbank",
        "agribank",
        "mbbank",
        "vpbank",
        "acb",
    }
    assert {d.doc_key for d in non_bank_docs} == {"doc:quy-trinh-vay", "doc:chi-phi-mua-nha"}


def test_vietcombank_markdown_contains_name_promo_rate_last_updated_and_source():
    banks_data = json.loads(ingest_banks.DEFAULT_BANKS_SOURCE.read_text(encoding="utf-8"))
    vcb = next(b for b in banks_data["banks"] if b["id"] == "vietcombank")
    md = ingest_banks.bank_markdown(vcb)
    assert "Vietcombank" in md
    assert f"{vcb['interest_rate']['promo_rate']}%" in md
    assert vcb["last_updated"] in md
    assert vcb["source_url"] in md
    assert vcb["disclaimer"] in md
    assert "floating_reference" in md
    assert "## 5. Điều kiện vay" in md
    assert "## 6. Hồ sơ" in md


def test_bank_markdown_shows_unpublished_limits_instead_of_none():
    for bank in json.loads(ingest_banks.DEFAULT_BANKS_SOURCE.read_text(encoding="utf-8"))["banks"]:
        for key in ("max_ltv_percent", "max_loan_term_years", "min_loan_term_years", "min_loan_amount", "max_loan_amount"):
            bank["loan_limit"][key] = None
        for key in ("min_age", "max_age_at_loan_end", "min_monthly_income", "processing_time_days"):
            bank["eligibility"][key] = None
        bank["promotions"]["grace_period_months"] = None
        md = ingest_banks.bank_markdown(bank)
        assert "None" not in md
        assert "Thời hạn vay tối đa: Chưa công bố; tối thiểu: Chưa công bố" in md
        assert "Tuổi tối đa khi kết thúc khoản vay: Chưa công bố" in md
        assert "Thời gian ân hạn nợ gốc tối đa: Chưa công bố" in md


def test_bank_metadata_has_bank_code_and_stable_logical_id_across_runs():
    docs = ingest_banks.load_documents()
    vcb_doc = next(d for d in docs if d.bank_code == "vietcombank")
    meta_1 = ingest_banks.build_metadata(vcb_doc, "Vương", "2026-12-08T09:00:00+07:00")
    meta_2 = ingest_banks.build_metadata(vcb_doc, "Vương", "2026-12-08T09:00:00+07:00")
    assert meta_1["bank_code"] == "vietcombank"
    assert meta_1["logical_document_id"] == str(uuid5(NAMESPACE_URL, "bank:vietcombank"))
    assert meta_1["logical_document_id"] == meta_2["logical_document_id"]
    assert meta_1["title"].startswith("Vietcombank – ")
    assert meta_1["verified"] is True
    assert meta_1["source_url"] == vcb_doc.source_url
    assert meta_1["last_updated"] == vcb_doc.last_updated


def test_non_bank_documents_omit_bank_code_and_costs_markdown_has_details():
    docs = ingest_banks.load_documents()
    process_doc = next(d for d in docs if d.doc_key == "doc:quy-trinh-vay")
    costs_doc = next(d for d in docs if d.doc_key == "doc:chi-phi-mua-nha")

    p_meta = ingest_banks.build_metadata(process_doc, "Vương", "2026-12-08T09:00:00+07:00")
    c_meta = ingest_banks.build_metadata(costs_doc, "Vương", "2026-12-08T09:00:00+07:00")
    assert "bank_code" not in p_meta
    assert "bank_code" not in c_meta
    assert "Lệ phí trước bạ nhà đất" in costs_doc.markdown
    assert "Nghị định số 10/2022/NĐ-CP" in costs_doc.markdown
    assert "Người mua" in costs_doc.markdown
    assert "Ngày đối soát (as_of):" in costs_doc.markdown


def test_dry_run_prints_all_10_documents_and_sends_nothing(capsys):
    exit_code = ingest_banks.main(["--dry-run"])
    assert exit_code == 0
    out = capsys.readouterr().out
    assert "Tổng cộng 10 tài liệu" in out
    assert "[1/10] bank:vietcombank" in out
    assert "[8/10] bank:acb" in out
    assert "[9/10] doc:quy-trinh-vay" in out
    assert "[10/10] doc:chi-phi-mua-nha" in out
    assert "Chạy thử: chưa gửi gì lên ai_service." in out


def test_direct_script_dry_run_without_pythonpath():
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    result = subprocess.run(
        [sys.executable, "scripts/ingest_banks.py", "--dry-run", "--limit", "2"],
        cwd=ingest_banks.AI_SERVICE_DIR,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "Tổng cộng 2 tài liệu" in result.stdout
    assert "Chạy thử: chưa gửi gì lên ai_service." in result.stdout


def test_upload_then_wait_until_published():
    polls = Counter()

    def handler(request):
        assert request.headers["X-Admin-Key"] == "test-admin-key"
        if request.method == "POST":
            assert request.url.path == "/api/v1/knowledge/documents"
            assert b'"bank_code": "vietcombank"' in request.content
            return httpx.Response(202, json={"document_id": "d-vcb", "ingestion_status": "queued"})
        polls[request.url.path] += 1
        status = "processing" if polls[request.url.path] < 2 else "published"
        return httpx.Response(200, json={"document_id": "d-vcb", "ingestion_status": status})

    docs = ingest_banks.load_documents()
    vcb_doc = next(d for d in docs if d.bank_code == "vietcombank")
    with httpx.Client(
        base_url="http://ai.test",
        transport=httpx.MockTransport(handler),
        headers={"X-Admin-Key": "test-admin-key"},
    ) as client:
        result = ingest_banks.upload(client, vcb_doc, "Vương", "2026-12-08T09:00:00+07:00")
        assert result["ingestion_status"] == "queued"
        final = ingest_banks.wait_until_done(client, {vcb_doc.doc_key: "d-vcb"}, timeout=5, sleep=lambda _: None)
    assert final == {vcb_doc.doc_key: "published"}


def test_non_dry_run_requires_admin_api_key(monkeypatch):
    monkeypatch.setattr(ingest_banks, "get_settings", lambda: type("Settings", (), {"admin_api_key": ""})())
    with pytest.raises(SystemExit, match="Thiếu ADMIN_API_KEY"):
        ingest_banks.main(["--reviewed-by", "Vương"])


@pytest.mark.parametrize(
    "argv, message",
    [
        ([], "--reviewed-by"),
        (["--reviewed-by", "Vương", "--reviewed-at", "2026-12-08T09:00:00"], "múi giờ"),
    ],
)
def test_real_run_requires_reviewer_and_timezone(monkeypatch, argv, message):
    monkeypatch.setattr(
        ingest_banks, "get_settings", lambda: type("Settings", (), {"admin_api_key": "test-admin-key"})()
    )
    with pytest.raises(SystemExit, match=message):
        ingest_banks.main(argv)


@pytest.mark.parametrize(
    "outcome, expected_status",
    [
        ("new", 202),
        ("existing", 200),
        ("DOCUMENT_METADATA_CONFLICT", 409),
        ("IDEMPOTENCY_KEY_REUSED", 409),
    ],
)
def test_upload_matches_actual_knowledge_route_contract(outcome, expected_status):
    from app.infrastructure.knowledge.postgres_knowledge_repository import DocumentConflict
    from app.presentation.api.v1.endpoints import route_knowledge

    docs = ingest_banks.load_documents()
    vcb_doc = next(d for d in docs if d.bank_code == "vietcombank")
    document = SimpleNamespace(
        id=ingest_banks.logical_id("contract-bank-doc"),
        logical_document_id=ingest_banks.logical_id(vcb_doc.logical_id_key),
        version_no=1,
        title=vcb_doc.title,
        source_url=vcb_doc.source_url,
        review_status="approved",
        is_active=True,
        error_code=None,
        ingestion_status="queued" if outcome == "new" else "published",
    )

    class FakeUpload:
        async def execute(self, command):
            assert command.metadata.bank_code == "vietcombank"
            if outcome not in {"new", "existing"}:
                raise DocumentConflict(outcome)
            return SimpleNamespace(document=document, created=outcome == "new")

    app = FastAPI()
    app.include_router(route_knowledge.router, prefix="/api/v1")
    app.dependency_overrides[route_knowledge.require_admin_api_key] = lambda: None
    app.dependency_overrides[route_knowledge.get_upload_use_case] = lambda: FakeUpload()
    reviewed_at = "2026-12-08T09:00:00+07:00"
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/knowledge/documents",
            data={"metadata": json.dumps(ingest_banks.build_metadata(vcb_doc, "Vương", reviewed_at))},
            files={"file": (vcb_doc.filename, vcb_doc.markdown.encode("utf-8"), "text/markdown")},
        )
        assert response.status_code == expected_status
        if outcome == "IDEMPOTENCY_KEY_REUSED":
            with pytest.raises(SystemExit, match="bank:vietcombank: HTTP 409"):
                ingest_banks.upload(client, vcb_doc, "Vương", reviewed_at)
        else:
            result = ingest_banks.upload(client, vcb_doc, "Vương", reviewed_at)
            assert result["skipped"] is (outcome != "new")
            if outcome == "DOCUMENT_METADATA_CONFLICT":
                assert result["skip_reason"] == outcome
