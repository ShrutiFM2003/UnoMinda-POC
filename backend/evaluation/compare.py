"""
Step 8 (comparison half): diff two scored runs' headline metrics, or show
the trend across every run recorded in evaluation/runs/history.json.
Storage (what gets saved per run) lives in evaluation/storage.py; this
module only reads what's already there.

Usage:
    python -m evaluation.compare --list
    python -m evaluation.compare --baseline run_A --candidate run_B
"""

from __future__ import annotations

import argparse
import json

from evaluation import storage

_HIGHER_IS_BETTER = {
    "context_precision_mean", "context_recall_mean", "hit_rate_at_k_mean", "mrr_mean",
    "answer_correctness_mean", "completeness_mean", "citation_accuracy_mean",
    "faithfulness_mean", "answer_relevancy_mean",
    "unanswerable_handled_well_rate", "ambiguous_handled_well_rate",
}
_LOWER_IS_BETTER = {"hallucination_rate", "n_failures", "api_error_rate", "response_time_p95_s"}


def diff_runs(baseline_id: str, candidate_id: str) -> dict:
    baseline = storage.load_summary(baseline_id)
    candidate = storage.load_summary(candidate_id)

    rows = []
    keys = sorted(set(baseline.get("headline", {})) | set(candidate.get("headline", {})))
    for key in keys:
        b = baseline["headline"].get(key)
        c = candidate["headline"].get(key)
        delta = None
        direction = None
        if isinstance(b, (int, float)) and isinstance(c, (int, float)):
            delta = c - b
            if key in _HIGHER_IS_BETTER:
                direction = "better" if delta > 0 else ("worse" if delta < 0 else "same")
            elif key in _LOWER_IS_BETTER:
                direction = "better" if delta < 0 else ("worse" if delta > 0 else "same")
        rows.append({"metric": key, "baseline": b, "candidate": c, "delta": delta, "direction": direction})

    return {
        "baseline_run_id": baseline_id,
        "candidate_run_id": candidate_id,
        "baseline_config": baseline.get("config"),
        "candidate_config": candidate.get("config"),
        "config_changed": baseline.get("config") != candidate.get("config"),
        "metrics": rows,
        "regressions": [r["metric"] for r in rows if r["direction"] == "worse"],
        "improvements": [r["metric"] for r in rows if r["direction"] == "better"],
    }


def list_runs() -> list[dict]:
    return storage.list_runs()


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true", help="List every recorded run with its headline metrics.")
    parser.add_argument("--baseline", help="run_id to compare FROM.")
    parser.add_argument("--candidate", help="run_id to compare TO.")
    args = parser.parse_args(argv)

    if args.list:
        print(json.dumps(list_runs(), indent=2, ensure_ascii=False))
        return

    if args.baseline and args.candidate:
        result = diff_runs(args.baseline, args.candidate)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        if result["regressions"]:
            print(f"\n{len(result['regressions'])} regression(s): {', '.join(result['regressions'])}")
        return

    parser.print_help()


if __name__ == "__main__":
    main()
