"""
Step 2: execute every dataset question against the REAL RAG pipeline
(`app.chat.answer_question` — unmodified, imported as-is) and capture
everything later steps need: retrieved chunks/sources, the generated
answer, timing, and token usage.

This is the only place in the eval package that calls into `app/`. Nothing
under app/ is imported for its side effects or patched permanently — see
evaluation/capture/instrumented_client.py for how the per-call timing/token
capture is done without editing any app/ file.

Usage:
    python -m evaluation.capture.run_rag                     # full dataset, new run
    python -m evaluation.capture.run_rag --limit 10           # smoke test
    python -m evaluation.capture.run_rag --run-id run_20261218_153000 --resume
    python -m evaluation.capture.run_rag --question-ids Q001,Q055,Q060
    python -m evaluation.capture.run_rag --dataset-path evaluation/dataset/questions_optimized.json
    python -m evaluation.capture.run_rag --concurrency 8      # overlap live RAG calls

Output (one directory per run, so Step 8 regression testing can compare
across runs later):
    evaluation/runs/<run_id>/run_metadata.json
    evaluation/runs/<run_id>/raw_results.jsonl   (one JSON object per question,
                                                   written incrementally so a
                                                   long run can be interrupted
                                                   and resumed without losing
                                                   progress already made)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

from evaluation import config

# app is only ever imported here, for the one real call this module exists
# to make — never edited.
from app.services.chat_service import HistoryTurn, answer_question
from app.llm_config import get_settings

from evaluation.capture.instrumented_client import capture


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _run_id(explicit: str | None) -> str:
    if explicit:
        return explicit
    return "run_" + datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")


def _dataset_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def _load_dataset(dataset_path: Path) -> list[dict]:
    with open(dataset_path, encoding="utf-8") as f:
        data = json.load(f)
    return data["questions"]


def _already_done(results_path: Path) -> set[str]:
    if not results_path.exists():
        return set()
    done = set()
    with open(results_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                done.add(json.loads(line)["question_id"])
            except (json.JSONDecodeError, KeyError):
                continue
    return done


def _estimate_cost(prompt_tokens: int, completion_tokens: int, embedding_tokens: int) -> float:
    return (
        (prompt_tokens / 1000) * config.CHAT_PROMPT_COST_PER_1K_TOKENS
        + (completion_tokens / 1000) * config.CHAT_COMPLETION_COST_PER_1K_TOKENS
        + (embedding_tokens / 1000) * config.EMBEDDING_COST_PER_1K_TOKENS
    )


def _run_one(question_row: dict) -> dict:
    question_text = question_row["question"]
    t0 = time.perf_counter()
    error = None
    answer_text = None
    cited_sources: list[dict] = []
    metrics = None

    try:
        with capture() as m:
            result = answer_question(question_text, history=None)
        metrics = m
        answer_text = result.answer
        cited_sources = [
            {
                "document_code": s.document_code,
                "revision_number": s.revision_number,
                "chunk_type": s.chunk_type,
                "step_number": s.step_number,
                "page_number": s.page_number,
                "score": s.score,
                "text": s.text,
            }
            for s in result.sources
        ]
    except Exception as exc:  # noqa: BLE001 - one bad question must not kill the run
        error = f"{type(exc).__name__}: {exc}"

    total_time_s = time.perf_counter() - t0

    retrieved_sources = (
        [asdict(s) for s in metrics.retrieved_sources] if metrics is not None else []
    )
    retrieved_document_ids = sorted({s["document_code"] for s in retrieved_sources})

    prompt_tokens = metrics.prompt_tokens if metrics else 0
    completion_tokens = metrics.completion_tokens if metrics else 0
    embedding_tokens = metrics.embedding_tokens if metrics else 0
    total_tokens = metrics.total_tokens if metrics else 0

    return {
        "question_id": question_row["question_id"],
        "question": question_text,
        "question_type": question_row["question_type"],
        # Echoed straight from the dataset row so later metric stages don't
        # need to re-join against questions.json.
        "expected_answer": question_row.get("expected_answer"),
        "expected_context": question_row.get("expected_context"),
        "expected_document_id": question_row.get("expected_document_id"),
        "expected_page_number": question_row.get("expected_page_number"),
        "expected_chunk_ids": question_row.get("expected_chunk_ids"),
        "is_answerable": question_row.get("is_answerable", True),
        "expected_step_sequence": question_row.get("expected_step_sequence"),
        "needs_human_verification": question_row.get("needs_human_verification", True),
        # Captured from the real pipeline run:
        "generated_answer": answer_text,
        "cited_sources": cited_sources,
        "retrieved_sources": retrieved_sources,
        "retrieved_document_ids": retrieved_document_ids,
        "retrieval_mode": metrics.retrieval_mode if metrics else None,
        "used_flowchart_tool": metrics.used_flowchart_tool if metrics else False,
        "retrieval_time_s": round(metrics.retrieval_time_s, 4) if metrics else None,
        "llm_time_s": round(metrics.llm_time_s, 4) if metrics else None,
        "llm_calls": metrics.llm_calls if metrics else 0,
        "total_time_s": round(total_time_s, 4),
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "embedding_tokens": embedding_tokens,
        "total_tokens": total_tokens,
        "estimated_cost_usd": round(
            _estimate_cost(prompt_tokens, completion_tokens, embedding_tokens), 6
        ),
        "error": error,
        "captured_at": _utc_now_iso(),
    }


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", default=None, help="Reuse/continue a specific run id.")
    parser.add_argument("--resume", action="store_true", help="Skip question_ids already in raw_results.jsonl for this run.")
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
        "instead of evaluation/dataset/questions.json, e.g. the optimized ~60-question "
        "subset. questions.json itself is never written to by this script either way.",
    )
    parser.add_argument(
        "--concurrency",
        type=int,
        default=1,
        help="Run this many questions against the real RAG pipeline at once (threads). "
        "1 (default) is fully sequential, matching the original behavior exactly. "
        "capture() is thread-safe (see instrumented_client.py) so results are not "
        "cross-contaminated between concurrently-running questions.",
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

    skip = _already_done(results_path) if args.resume else set()
    to_run = [q for q in questions if q["question_id"] not in skip]

    settings = get_settings()
    metadata = {
        "run_id": run_id,
        "started_at": _utc_now_iso(),
        "dataset_path": str(dataset_path),
        "dataset_sha256_16": _dataset_sha256(dataset_path),
        "dataset_question_count": len(questions),
        "planned_this_invocation": len(to_run),
        "skipped_already_done": len(skip),
        "config": {
            "chat_deployment": settings.chat_deployment,
            "embedding_deployment": settings.embedding_deployment,
            "api_version": settings.api_version,
            "reasoning_effort": settings.reasoning_effort,
            "chat_reasoning_effort": settings.chat_reasoning_effort,
        },
        "status": "running",
    }
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    print(f"[run_rag] run_id={run_id} — {len(to_run)} question(s) to execute "
          f"({len(skip)} already done, skipped)", file=sys.stderr)

    error_count = 0
    write_lock = threading.Lock()
    done_count = 0

    def _run_and_write(q: dict, out) -> None:
        nonlocal error_count, done_count
        record = _run_one(q)
        with write_lock:
            done_count += 1
            if record["error"]:
                error_count += 1
            out.write(json.dumps(record, ensure_ascii=False) + "\n")
            out.flush()
            status = "ERROR" if record["error"] else "ok"
            print(
                f"[run_rag] ({done_count}/{len(to_run)}) {q['question_id']} [{status}] "
                f"total={record['total_time_s']}s tokens={record['total_tokens']}",
                file=sys.stderr,
            )

    with open(results_path, "a", encoding="utf-8") as out:
        if args.concurrency <= 1:
            for q in to_run:
                _run_and_write(q, out)
        else:
            # answer_question() opens its own DB session and reloads the
            # FAISS/BM25 indices per call (no shared mutable state across
            # calls), and capture() (instrumented_client.py) isolates its
            # per-question metrics via a contextvar plus a reference-counted
            # monkey-patch — both make concurrent questions here safe.
            with ThreadPoolExecutor(max_workers=args.concurrency) as pool:
                futures = [pool.submit(_run_and_write, q, out) for q in to_run]
                for fut in as_completed(futures):
                    fut.result()  # surface any unexpected exception immediately

    metadata["status"] = "completed"
    metadata["completed_at"] = _utc_now_iso()
    metadata["error_count"] = error_count
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"[run_rag] done. {error_count} error(s). Results: {results_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
