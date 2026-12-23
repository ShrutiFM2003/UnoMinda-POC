"""
Fast retrieval-only evaluation path: executes every dataset question against
the real retrieval pipeline (`app.services.chat_service._retrieve` —
unmodified, imported as-is) WITHOUT calling the chat LLM at all, so an
iteration over retrieval tunables (top-k, RRF k, vector/BM25 weights, etc. —
see app.rag_config.RagConfig and its RAG_* env overrides) only pays for one
cheap embedding call per question plus local FAISS/BM25 search, not a full
chat completion.

IMPORTANT — this is NOT a substitute for a full `run_rag.py` +
`evaluation.runner` run. Every record this script writes has
`generated_answer: None` and no token/cost fields, by design: there is no
generation to measure here. Only pass this run's `raw_results.jsonl` to
`evaluation.metrics.retrieval.score_all` / `.aggregate` directly — NOT to
`evaluation.runner.score_run`, which also runs the LLM-judge
(generation_custom.py) and Ragas (generation_ragas.py) steps that need a
`generated_answer` this script never produces. Use this script only to
iterate quickly on retrieval-quality metrics (Context Precision/Recall,
Hit Rate@K, MRR); use the normal `run_rag.py` + `evaluation.cli score` path
whenever you need generation-quality metrics (answer correctness,
faithfulness, hallucination, citation accuracy, ...).

Query embeddings are cached on disk across runs/iterations (embeddings are
deterministic for a fixed embedding model + text) — see
evaluation/capture/embedding_cache.py.

Usage:
    python -m evaluation.capture.run_retrieval_only --run-id my_run
    python -m evaluation.capture.run_retrieval_only --run-id my_run --limit 10
    python -m evaluation.capture.run_retrieval_only --run-id my_run --question-ids Q001,Q055
    python -m evaluation.capture.run_retrieval_only --run-id my_run --dataset-path evaluation/dataset/questions_optimized.json

Output:
    evaluation/runs/<run_id>/run_metadata.json
    evaluation/runs/<run_id>/raw_results.jsonl   (same record shape
        evaluation.metrics.retrieval.score_record reads: question_id,
        question_type, error, is_answerable, expected_document_id,
        expected_page_number, retrieval_mode, retrieved_sources — each a
        dict with at least document_code and page_number)

Score just the retrieval metrics from this run's output directly, e.g.:

    python -c "
    import json
    from evaluation.metrics import retrieval
    records = [json.loads(l) for l in open('evaluation/runs/my_run/raw_results.jsonl', encoding='utf-8')]
    rows = retrieval.score_all(records)
    print(retrieval.aggregate(rows))
    "
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

from evaluation import config

# app is only ever imported here, for the one real call this module exists
# to make — never edited. Mirrors how run_rag.py calls answer_question();
# this script instead calls the retrieval half of it directly, skipping the
# chat-completion half entirely.
from app.db import get_session
from app.rag_config import get_rag_config
from app.services import bm25_store_service
from app.services.chat_service import _retrieve
from app.services.vector_store_service import load_index

from evaluation.capture.embedding_cache import cache_stats, cached_query_embeddings
from evaluation.capture.run_rag import _dataset_sha256, _load_dataset


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _run_id(explicit: str | None) -> str:
    if explicit:
        return explicit
    return "retrieval_only_" + datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")


def _run_one(question_row: dict, session, index, bm25_index, rag_config) -> dict:
    question_text = question_row["question"]
    t0 = time.perf_counter()
    error = None
    retrieved_sources: list[dict] = []
    retrieval_mode = None

    try:
        sources, mode, _mentioned = _retrieve(
            session, index, bm25_index, question_text, history=None, config=rag_config
        )
        retrieval_mode = mode
        retrieved_sources = [asdict(s) for s in sources]
    except Exception as exc:  # noqa: BLE001 - one bad question must not kill the run
        error = f"{type(exc).__name__}: {exc}"

    retrieval_time_s = time.perf_counter() - t0

    return {
        "question_id": question_row["question_id"],
        "question": question_text,
        "question_type": question_row["question_type"],
        "expected_answer": question_row.get("expected_answer"),
        "expected_context": question_row.get("expected_context"),
        "expected_document_id": question_row.get("expected_document_id"),
        "expected_page_number": question_row.get("expected_page_number"),
        "expected_chunk_ids": question_row.get("expected_chunk_ids"),
        "is_answerable": question_row.get("is_answerable", True),
        "expected_step_sequence": question_row.get("expected_step_sequence"),
        "needs_human_verification": question_row.get("needs_human_verification", True),
        "retrieval_mode": retrieval_mode,
        "retrieved_sources": retrieved_sources,
        "retrieval_time_s": round(retrieval_time_s, 4),
        # Retrieval-only: no chat completion ever runs, so there is no
        # generated answer, citations, or token/cost data for this record —
        # see this module's docstring for why that's expected.
        "generated_answer": None,
        "cited_sources": [],
        "error": error,
        "captured_at": _utc_now_iso(),
    }


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run-id", default=None, help="Run id to write under evaluation/runs/.")
    parser.add_argument("--limit", type=int, default=None, help="Only run the first N questions (smoke test).")
    parser.add_argument(
        "--question-ids",
        default=None,
        help="Comma-separated question_id list to run instead of the whole dataset.",
    )
    parser.add_argument(
        "--dataset-path",
        default=None,
        help="Alternate dataset JSON file (same EvalQuestion/EvalDataset schema) to run "
        "instead of evaluation/dataset/questions.json.",
    )
    args = parser.parse_args(argv)

    run_id = _run_id(args.run_id)
    run_dir = config.RUNS_DIR / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    results_path = run_dir / "raw_results.jsonl"
    metadata_path = run_dir / "run_metadata.json"

    dataset_path = Path(args.dataset_path) if args.dataset_path else config.DATASET_PATH
    questions = _load_dataset(dataset_path)
    if args.question_ids:
        wanted = set(args.question_ids.split(","))
        questions = [q for q in questions if q["question_id"] in wanted]
    if args.limit:
        questions = questions[: args.limit]

    rag_config = get_rag_config()
    metadata = {
        "run_id": run_id,
        "kind": "retrieval_only",
        "started_at": _utc_now_iso(),
        "dataset_path": str(dataset_path),
        "dataset_sha256_16": _dataset_sha256(dataset_path),
        "dataset_question_count": len(questions),
        "planned_this_invocation": len(questions),
        "rag_config": {
            "profile": rag_config.profile,
            "scoped_top_k": rag_config.scoped_top_k,
            "corpus_top_k": rag_config.corpus_top_k,
            "rrf_k": rag_config.rrf_k,
            "candidate_pool_size": rag_config.candidate_pool_size,
            "vector_weight": rag_config.vector_weight,
            "bm25_weight": rag_config.bm25_weight,
            "enable_reranker": rag_config.enable_reranker,
            "precision_mode": rag_config.precision_mode,
        },
        "status": "running",
    }
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    print(
        f"[run_retrieval_only] run_id={run_id} — {len(questions)} question(s) to execute "
        f"(retrieval only, no LLM generation)",
        file=sys.stderr,
    )

    index = load_index()
    if index is None or index.ntotal == 0:
        raise RuntimeError("FAISS index is empty or missing — nothing to retrieve against.")
    bm25_index = bm25_store_service.load_bm25_index()

    error_count = 0
    with cached_query_embeddings():
        session = get_session()
        try:
            with open(results_path, "a", encoding="utf-8") as out:
                for i, q in enumerate(questions, start=1):
                    record = _run_one(q, session, index, bm25_index, rag_config)
                    if record["error"]:
                        error_count += 1
                    out.write(json.dumps(record, ensure_ascii=False) + "\n")
                    out.flush()
                    status = "ERROR" if record["error"] else "ok"
                    print(
                        f"[run_retrieval_only] ({i}/{len(questions)}) {q['question_id']} [{status}] "
                        f"mode={record['retrieval_mode']} n_sources={len(record['retrieved_sources'])} "
                        f"time={record['retrieval_time_s']}s",
                        file=sys.stderr,
                    )
        finally:
            session.close()

    hits, misses = cache_stats()
    print(
        f"[run_retrieval_only] query-embedding cache: {hits} hit(s), {misses} miss(es) this run",
        file=sys.stderr,
    )

    metadata["status"] = "completed"
    metadata["completed_at"] = _utc_now_iso()
    metadata["error_count"] = error_count
    metadata["embedding_cache_hits"] = hits
    metadata["embedding_cache_misses"] = misses
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"[run_retrieval_only] done. {error_count} error(s). Results: {results_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
