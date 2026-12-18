"""
Step 6: performance metrics — average/P95 response time, retrieval
latency, LLM generation latency, token consumption, cost per query, and
API error rate. Pure arithmetic over evaluation/capture/run_rag.py's
captured fields; no LLM calls, no app/ calls — this just summarizes numbers
already measured during Step 2's real pipeline run.
"""

from __future__ import annotations

import math


def _percentile(values: list[float], pct: float) -> float:
    """Nearest-rank percentile — no numpy dependency needed for this."""
    if not values:
        return 0.0
    ordered = sorted(values)
    k = max(0, min(len(ordered) - 1, math.ceil(pct / 100 * len(ordered)) - 1))
    return ordered[k]


def _stats(values: list[float]) -> dict:
    if not values:
        return {"mean": 0.0, "p50": 0.0, "p95": 0.0, "max": 0.0, "min": 0.0}
    return {
        "mean": sum(values) / len(values),
        "p50": _percentile(values, 50),
        "p95": _percentile(values, 95),
        "max": max(values),
        "min": min(values),
    }


def compute(records: list[dict]) -> dict:
    n = len(records)
    errors = [r for r in records if r.get("error")]
    ok = [r for r in records if not r.get("error")]

    total_times = [r["total_time_s"] for r in ok if r.get("total_time_s") is not None]
    retrieval_times = [r["retrieval_time_s"] for r in ok if r.get("retrieval_time_s") is not None]
    llm_times = [r["llm_time_s"] for r in ok if r.get("llm_time_s") is not None]

    total_tokens = [r.get("total_tokens", 0) for r in ok]
    prompt_tokens = [r.get("prompt_tokens", 0) for r in ok]
    completion_tokens = [r.get("completion_tokens", 0) for r in ok]
    costs = [r.get("estimated_cost_usd", 0.0) for r in ok]

    return {
        "n_questions": n,
        "n_ok": len(ok),
        "n_errors": len(errors),
        "api_error_rate": len(errors) / n if n else 0.0,
        "error_question_ids": [r["question_id"] for r in errors],
        "response_time_s": _stats(total_times),
        "retrieval_latency_s": _stats(retrieval_times),
        "llm_generation_latency_s": _stats(llm_times),
        "tokens": {
            "total_mean": sum(total_tokens) / len(total_tokens) if total_tokens else 0.0,
            "prompt_mean": sum(prompt_tokens) / len(prompt_tokens) if prompt_tokens else 0.0,
            "completion_mean": sum(completion_tokens) / len(completion_tokens) if completion_tokens else 0.0,
            "total_sum": sum(total_tokens),
        },
        "cost_usd": {
            "mean_per_query": sum(costs) / len(costs) if costs else 0.0,
            "total": sum(costs),
            "note": (
                "0 unless EVAL_PROMPT_COST_PER_1K / EVAL_COMPLETION_COST_PER_1K / "
                "EVAL_EMBEDDING_COST_PER_1K env vars are set to your actual Azure "
                "contract rate — see evaluation/config.py."
            ),
        },
    }
