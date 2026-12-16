#!/usr/bin/env python3
"""Đo phần truy hồi của ai_service: Recall@1, Recall@3, Recall@5 và MRR trên docs/retrieval-gold.json.

Cần PostgreSQL đã nạp tri thức và khóa dịch vụ nhúng trong ai_service/.env. Chỉ đọc, không ghi dữ liệu:
    cd ai_service
    uv run --python 3.12 python -X utf8 ../scripts/eval_retrieval.py --out ../docs/eval-retrieval.md

Câu hỏi lấy từ docs/eval-questions.md. Mỗi câu gọi đúng dịch vụ truy hồi mà chatbot dùng (5 đoạn,
điểm từ 0,15), không qua mô hình ngôn ngữ và không có lịch sử trò chuyện. Một câu được tính là tìm đúng trong k
kết quả đầu khi có ít nhất một đoạn thuộc tài liệu đã gán nhãn.
"""

import argparse
import asyncio
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ai_service"))

from sqlalchemy import text  # noqa: E402

from app.core.config import get_settings  # noqa: E402
from app.infrastructure.db.session import get_async_session_factory  # noqa: E402
from app.presentation.api.chat_dependencies import (  # noqa: E402
    KnowledgeRetrievalService, PostgresKnowledgeRepository, QwenEmbeddingAdapter,
)

GOLD = ROOT / "docs" / "retrieval-gold.json"
QUESTIONS = ROOT / "docs" / "eval-questions.md"


def load_questions() -> dict[str, str]:
    found = re.findall(r"^### (EVAL-\d+)\. (.+)$", QUESTIONS.read_text(encoding="utf-8"), re.M)
    return {key: value.strip() for key, value in found}


async def run(out: Path | None) -> None:
    gold = json.loads(GOLD.read_text(encoding="utf-8"))["nhan"]
    questions = load_questions()
    settings = get_settings()
    sessions = get_async_session_factory()
    # Cùng cách dựng với _build_stream_chat_use_case() của ai_service.
    service = KnowledgeRetrievalService(PostgresKnowledgeRepository(sessions), QwenEmbeddingAdapter(
        base_url=settings.embedding_base_url, api_key=settings.embedding_api_key,
        model=settings.embedding_model, dimensions=settings.embedding_dimensions, source_dimensions=4096,
    ))
    async with sessions() as session:
        rows = (await session.execute(text("SELECT id, logical_document_id FROM knowledge_documents"))).all()
    logical = {row[0]: row[1] for row in rows}

    lines, ranks = [], []
    for case, names in gold.items():
        wanted = {uuid5(NAMESPACE_URL, name) for name in names}
        result = await service.retrieve(questions[case])
        rank = next(
            (i for i, item in enumerate(result.evidence, 1) if logical.get(item.document_id) in wanted), None,
        )
        ranks.append(rank)
        first = result.evidence[0].title if result.evidence else "(không có)"
        lines.append(f"| {case} | {', '.join(names)} | {rank or 'Không thấy'} | {first} |")
        print(case, rank, flush=True)

    total = len(ranks)
    summary = [
        f"| Recall@{k} | {sum(1 for r in ranks if r and r <= k)}/{total} | "
        f"{100 * sum(1 for r in ranks if r and r <= k) / total:.1f}%".replace(".", ",") + " |"
        for k in (1, 3, 5)
    ]
    mrr = f"{sum(1 / r for r in ranks if r) / total:.3f}".replace(".", ",")
    report = "\n".join([
        "# Kết quả đo phần truy hồi", "",
        f"- Lần chạy: {datetime.now():%d/%m/%Y %H:%M}. Nhãn: `docs/retrieval-gold.json`, gán trước khi chạy.",
        "- Một câu tìm đúng khi ít nhất một đoạn trong k đoạn đầu thuộc tài liệu đã gán nhãn.",
        "- Giới hạn: câu hỏi đánh giá và FAQ do cùng nhóm soạn nên cách diễn đạt gần nhau; kết quả với câu hỏi của"
        " người dùng thật có thể thấp hơn.", "",
        "| Chỉ số | Số câu | Giá trị |", "|---|---:|---:|", *summary, f"| MRR | {total} câu | {mrr} |", "",
        "| Câu | Tài liệu đúng | Thứ hạng tìm thấy | Nguồn của đoạn đầu tiên |", "|---|---|---:|---|", *lines, "",
    ])
    print("\n".join(summary), "MRR", mrr)
    if out:
        out.write_text(report, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path)
    asyncio.run(run(parser.parse_args().out))
