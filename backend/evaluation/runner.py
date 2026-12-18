"""
Orchestrates Steps 3-4-6-7(C) over one run's captured results (produced by
evaluation/capture/run_rag.py) and writes the scored output + regression
history (evaluation/storage.py). This is the "score a run" half of the
pipeline; Step 2's "execute a run" half lives in capture/run_rag.py and is
intentionally a separate, independently-runnable step — scoring is cheap
to redo (e.g. after tuning a judge prompt) without paying to re-run the
RAG pipeline itself.

Usage:
    python -m evaluation.runner --run-id run_20261218_full
    python -m evaluation.runner --run-id run_20261218_full --skip-ragas   # faster, skips the Ragas LLM calls
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone

from evaluation import failures, performance, storage
from evaluation.metrics import generation_custom, generation_ragas, retrieval, unanswerable


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def score_run(run_id: str, skip_ragas: bool = False, skip_judge: bool = False) -> dict:
    records = storage.load_raw_results(run_id)
    metadata = storage.load_run_metadata(run_id)

    print(f"[runner] scoring {len(records)} record(s) for run {run_id}", file=sys.stderr)

    print("[runner] Step 3: retrieval metrics...", file=sys.stderr)
    retrieval_rows = retrieval.score_all(records)

    print("[runner] Step 4a: generation metrics (LLM-judge: correctness/completeness/hallucination/workflow)...", file=sys.stderr)
    generation_rows = [] if skip_judge else generation_custom.score_all(records)

    ragas_rows = []
    if not skip_ragas and not skip_judge:
        print("[runner] Step 4b: generation metrics (Ragas: faithfulness/answer_relevancy)...", file=sys.stderr)
        try:
            ragas_rows = generation_ragas.score_all(records)
        except Exception as exc:  # noqa: BLE001
            print(f"[runner] Ragas scoring unavailable, skipping: {exc}", file=sys.stderr)

    print("[runner] handling unanswerable/ambiguous questions separately...", file=sys.stderr)
    special_rows = [] if skip_judge else unanswerable.score_all(records)

    print("[runner] Step 6: performance metrics...", file=sys.stderr)
    perf = performance.compute(records)

    print("[runner] Step 7(C): failure analysis...", file=sys.stderr)
    failure_rows = failures.analyze(records, retrieval_rows, generation_rows, special_rows)

    by_type: dict[str, list[str]] = {}
    for r in records:
        by_type.setdefault(r["question_type"], []).append(r["question_id"])

    retrieval_by_id = {r.question_id: r.to_dict() for r in retrieval_rows}
    generation_by_id = {r.question_id: r.to_dict() for r in generation_rows}
    ragas_by_id = {r.question_id: r.to_dict() for r in ragas_rows}
    special_by_id = {r.question_id: r.to_dict() for r in special_rows}

    scored_rows = []
    for r in records:
        qid = r["question_id"]
        scored_rows.append(
            {
                "question_id": qid,
                "question": r["question"],
                "question_type": r["question_type"],
                "retrieval": retrieval_by_id.get(qid),
                "generation": generation_by_id.get(qid),
                "ragas": ragas_by_id.get(qid),
                "special_case": special_by_id.get(qid),
            }
        )
    storage.save_scored_results(run_id, scored_rows)

    retrieval_agg = retrieval.aggregate(retrieval_rows)
    generation_agg = generation_custom.aggregate(generation_rows) if generation_rows else {}
    ragas_agg = generation_ragas.aggregate(ragas_rows) if ragas_rows else {}
    special_agg = unanswerable.aggregate(special_rows)
    failure_agg = failures.aggregate(failure_rows)

    category_breakdown = {}
    for qtype, ids in by_type.items():
        id_set = set(ids)
        r_rows = [r for r in retrieval_rows if r.question_id in id_set]
        g_rows = [r for r in generation_rows if r.question_id in id_set]
        category_breakdown[qtype] = {
            "n": len(ids),
            "retrieval": retrieval.aggregate(r_rows) if r_rows else {},
            "generation": generation_custom.aggregate(g_rows) if g_rows else {},
            "n_failures": sum(1 for f in failure_rows if f.question_type == qtype),
        }

    summary = {
        "run_id": run_id,
        "scored_at": _utc_now_iso(),
        "config": metadata.get("config", {}),
        "dataset_question_count": metadata.get("dataset_question_count"),
        "security_rbac_evaluation": (
            "NOT APPLICABLE — this application has no authentication, user, or role "
            "layer (confirmed by inspecting app/main.py and app/db_models.py). "
            "Step 5 of the brief (unauthorized access / RBAC / cross-user isolation / "
            "document-level permissions) cannot be tested because there is nothing to "
            "test: every request currently has the same, unrestricted access to every "
            "document. This is a product gap worth flagging on its own, independent of "
            "this evaluation framework."
        ),
        "headline": {
            "context_precision_mean": retrieval_agg.get("context_precision_mean"),
            "context_recall_mean": retrieval_agg.get("context_recall_mean"),
            "hit_rate_at_k_mean": retrieval_agg.get("hit_rate_at_k_mean"),
            "mrr_mean": retrieval_agg.get("mrr_mean"),
            "answer_correctness_mean": generation_agg.get("answer_correctness_mean"),
            "completeness_mean": generation_agg.get("completeness_mean"),
            "hallucination_rate": generation_agg.get("hallucination_rate"),
            "citation_accuracy_mean": generation_agg.get("citation_accuracy_mean"),
            "faithfulness_mean": ragas_agg.get("faithfulness_mean"),
            "answer_relevancy_mean": ragas_agg.get("answer_relevancy_mean"),
            "unanswerable_handled_well_rate": (special_agg.get("unanswerable") or {}).get("handled_well_rate"),
            "ambiguous_handled_well_rate": (special_agg.get("ambiguous") or {}).get("handled_well_rate"),
            "n_failures": failure_agg["n_failures"],
            "api_error_rate": perf["api_error_rate"],
            "response_time_p95_s": perf["response_time_s"]["p95"],
        },
        "retrieval": retrieval_agg,
        "generation_custom": generation_agg,
        "generation_ragas": ragas_agg,
        "special_cases": special_agg,
        "performance": perf,
        "failures": failure_agg,
        "category_breakdown": category_breakdown,
        "failure_rows": [f.to_dict() for f in failure_rows],
    }
    storage.save_summary(run_id, summary)
    print(f"[runner] done. Summary: {storage.run_dir(run_id) / 'summary.json'}", file=sys.stderr)
    return summary


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--skip-ragas", action="store_true", help="Skip Ragas faithfulness/answer_relevancy (faster).")
    parser.add_argument("--skip-judge", action="store_true", help="Skip ALL LLM-judge calls — retrieval + performance metrics only (fastest, free).")
    args = parser.parse_args(argv)
    score_run(args.run_id, skip_ragas=args.skip_ragas, skip_judge=args.skip_judge)


if __name__ == "__main__":
    main()
