"""
Builds a validated `EvaluationReport` (output_schema.py) from a run's
already-scored `scored_results.json` (written by `evaluation/runner.py`).

This module never calls an LLM, never recomputes a metric, and never
touches `app/` — it only reads what `evaluation/metrics/*.py` already
computed and reshapes it into the requested Pydantic output schema
(nested `retrieval_scores` / `generation_scores`, plus a derived
`overall_score` / `failed_metrics` / `evaluation_status` per question).

One question's row failing validation (missing/corrupt data from an
interrupted run, say) is recorded in `EvaluationReport.build_errors` and
given an `error` status rather than aborting the whole report — a single
bad row must not make every other question's validated result
unavailable.
"""

from __future__ import annotations

import argparse
import statistics
import sys
from collections import Counter

from pydantic import ValidationError

from evaluation import storage
from evaluation.output_schema import (
    EvaluationReport,
    EvaluationResult,
    EvaluationStatus,
    GenerationScores,
    RetrievalScores,
)

# Mirrors the thresholds evaluation/failures.py uses for its (category-level)
# failure classification, kept here as the per-METRIC thresholds this
# schema's `failed_metrics` list is built from. See failures.py for why
# context_precision is deliberately excluded (the app's corpus-wide search
# intentionally overfetches broad context, so low precision alone is not a
# defect).
_CONTEXT_RECALL_FAIL = 1.0
_ANSWER_CORRECTNESS_FAIL = 0.6
_COMPLETENESS_FAIL = 0.6
_CITATION_ACCURACY_FAIL = 0.8
# Not in failures.py (that module predates Ragas reliably running in every
# environment, so it never leaned on faithfulness) — added here because
# Faithfulness is an explicit required generation metric for this schema.
_FAITHFULNESS_FAIL = 0.7

_RETRIEVAL_WEIGHT = 0.4
_GENERATION_WEIGHT = 0.6


def _retrieval_scores(row: dict | None) -> RetrievalScores:
    if not row:
        return RetrievalScores(applicable=False, note="no retrieval row for this question")
    try:
        return RetrievalScores(
            applicable=bool(row.get("applicable")),
            retrieval_mode=row.get("retrieval_mode"),
            context_precision=row.get("context_precision"),
            context_recall=row.get("context_recall"),
            hit_rate_at_k=row.get("hit_at_k"),
            mrr=row.get("reciprocal_rank"),
            note=row.get("note"),
        )
    except ValidationError as exc:
        return RetrievalScores(applicable=False, note=f"invalid retrieval data: {exc}")


def _generation_scores(gen_row: dict | None, ragas_row: dict | None) -> GenerationScores:
    if not gen_row and not ragas_row:
        return GenerationScores(applicable=False, note="no generation row for this question")
    gen_row = gen_row or {}
    ragas_row = ragas_row or {}
    citation = gen_row.get("citation") or {}
    claims = gen_row.get("hallucinated_claims") or []
    try:
        return GenerationScores(
            applicable=bool(gen_row.get("applicable")) or bool(ragas_row.get("applicable")),
            faithfulness=ragas_row.get("faithfulness"),
            answer_relevancy=ragas_row.get("answer_relevancy"),
            answer_correctness=gen_row.get("answer_correctness"),
            completeness=gen_row.get("completeness"),
            citation_accuracy=citation.get("accuracy"),
            hallucination_detected=bool(claims),
            hallucinated_claims=list(claims),
            workflow_sequence_ok=gen_row.get("workflow_sequence_ok"),
            note=gen_row.get("note") or ragas_row.get("note"),
        )
    except ValidationError as exc:
        return GenerationScores(applicable=False, note=f"invalid generation data: {exc}")


def _failed_metrics(retrieval: RetrievalScores, generation: GenerationScores) -> list[str]:
    failed: list[str] = []
    if retrieval.applicable and retrieval.context_recall is not None and retrieval.context_recall < _CONTEXT_RECALL_FAIL:
        failed.append("context_recall")
    if generation.applicable:
        if generation.answer_correctness is not None and generation.answer_correctness < _ANSWER_CORRECTNESS_FAIL:
            failed.append("answer_correctness")
        if generation.completeness is not None and generation.completeness < _COMPLETENESS_FAIL:
            failed.append("completeness")
        if generation.faithfulness is not None and generation.faithfulness < _FAITHFULNESS_FAIL:
            failed.append("faithfulness")
        if generation.citation_accuracy is not None and generation.citation_accuracy < _CITATION_ACCURACY_FAIL:
            failed.append("citation_accuracy")
        if generation.hallucination_detected:
            failed.append("hallucination")
        if generation.workflow_sequence_ok is False:
            failed.append("workflow_sequence")
    return failed


def _overall_score(retrieval: RetrievalScores, generation: GenerationScores) -> float | None:
    retrieval_values = [
        v for v in (retrieval.context_precision, retrieval.context_recall, retrieval.hit_rate_at_k, retrieval.mrr)
        if v is not None
    ] if retrieval.applicable else []
    generation_values = [
        v for v in (generation.faithfulness, generation.answer_relevancy, generation.answer_correctness, generation.completeness, generation.citation_accuracy)
        if v is not None
    ] if generation.applicable else []

    if not retrieval_values and not generation_values:
        return None

    parts: list[tuple[float, float]] = []  # (value, weight)
    if retrieval_values:
        parts.append((statistics.fmean(retrieval_values), _RETRIEVAL_WEIGHT))
    if generation_values:
        parts.append((statistics.fmean(generation_values), _GENERATION_WEIGHT))
    weight_sum = sum(w for _, w in parts)
    score = sum(v * w for v, w in parts) / weight_sum

    if generation.hallucination_detected:
        score -= 0.1 * min(len(generation.hallucinated_claims), 3)
    return max(0.0, min(1.0, score))


def _evaluation_status(
    record: dict,
    special_row: dict | None,
    retrieval: RetrievalScores,
    generation: GenerationScores,
    failed_metrics: list[str],
) -> EvaluationStatus:
    if record.get("error"):
        return EvaluationStatus.error
    if special_row is not None:
        return EvaluationStatus.passed if special_row.get("handled_well") else EvaluationStatus.failed
    if not retrieval.applicable and not generation.applicable:
        return EvaluationStatus.not_applicable
    if not failed_metrics:
        return EvaluationStatus.passed
    if len(failed_metrics) == 1 and "context_recall" not in failed_metrics and "hallucination" not in failed_metrics:
        return EvaluationStatus.partial
    return EvaluationStatus.failed


def build_evaluation_result(scored_row: dict) -> EvaluationResult:
    """`scored_row` is one entry of scored_results.json: {question_id,
    question, question_type, retrieval, generation, ragas, special_case}."""
    qid = scored_row.get("question_id", "UNKNOWN")
    retrieval = _retrieval_scores(scored_row.get("retrieval"))
    generation = _generation_scores(scored_row.get("generation"), scored_row.get("ragas"))
    failed_metrics = _failed_metrics(retrieval, generation)
    status = _evaluation_status(scored_row, scored_row.get("special_case"), retrieval, generation, failed_metrics)
    overall = _overall_score(retrieval, generation)

    return EvaluationResult(
        question_id=qid,
        question=scored_row.get("question"),
        question_type=scored_row.get("question_type"),
        retrieval_scores=retrieval,
        generation_scores=generation,
        overall_score=overall,
        failed_metrics=failed_metrics,
        evaluation_status=status,
    )


def _aggregate_scores(results: list[EvaluationResult]) -> dict[str, float]:
    def mean_of(values: list[float | None]) -> float | None:
        present = [v for v in values if v is not None]
        return statistics.fmean(present) if present else None

    fields = {
        "context_precision": [r.retrieval_scores.context_precision for r in results],
        "context_recall": [r.retrieval_scores.context_recall for r in results],
        "hit_rate_at_k": [r.retrieval_scores.hit_rate_at_k for r in results],
        "mrr": [r.retrieval_scores.mrr for r in results],
        "faithfulness": [r.generation_scores.faithfulness for r in results],
        "answer_relevancy": [r.generation_scores.answer_relevancy for r in results],
        "answer_correctness": [r.generation_scores.answer_correctness for r in results],
        "completeness": [r.generation_scores.completeness for r in results],
        "citation_accuracy": [r.generation_scores.citation_accuracy for r in results],
        "overall_score": [r.overall_score for r in results],
    }
    out = {name: mean_of(values) for name, values in fields.items()}
    return {name: value for name, value in out.items() if value is not None}


def build_evaluation_report(run_id: str) -> EvaluationReport:
    scored_rows = storage.load_scored_results(run_id)

    results: list[EvaluationResult] = []
    build_errors: list[str] = []
    for row in scored_rows:
        qid = row.get("question_id", "UNKNOWN") if isinstance(row, dict) else "UNKNOWN"
        try:
            results.append(build_evaluation_result(row))
        except (ValidationError, TypeError, KeyError, AttributeError) as exc:
            build_errors.append(f"{qid}: {type(exc).__name__}: {exc}")
            results.append(
                EvaluationResult(
                    question_id=qid,
                    retrieval_scores=RetrievalScores(applicable=False, note="build failed, see build_errors"),
                    generation_scores=GenerationScores(applicable=False, note="build failed, see build_errors"),
                    overall_score=None,
                    failed_metrics=[],
                    evaluation_status=EvaluationStatus.error,
                )
            )

    status_counts = Counter(r.evaluation_status.value for r in results)

    return EvaluationReport(
        run_id=run_id,
        dataset_question_count=len(scored_rows),
        results=results,
        status_counts=dict(status_counts),
        aggregate_scores=_aggregate_scores(results),
        build_errors=build_errors,
    )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--skip-md", action="store_true", help="Don't write evaluation_output.md.")
    parser.add_argument("--skip-xlsx", action="store_true", help="Don't write evaluation_output.xlsx.")
    args = parser.parse_args(argv)

    report = build_evaluation_report(args.run_id)
    run_dir = storage.run_dir(args.run_id)

    json_path = run_dir / "evaluation_output.json"
    json_path.write_text(report.model_dump_json(indent=2), encoding="utf-8")

    print(f"[output_builder] {len(report.results)} question(s) validated, {len(report.build_errors)} build error(s)", file=sys.stderr)
    print(f"[output_builder] status counts: {report.status_counts}", file=sys.stderr)
    print(f"[output_builder] aggregate scores: {report.aggregate_scores}", file=sys.stderr)
    print(f"[output_builder] wrote {json_path}", file=sys.stderr)

    from evaluation.output_report import render_excel, write_markdown

    if not args.skip_md:
        md_path = write_markdown(report, run_dir / "evaluation_output.md")
        print(f"[output_builder] wrote {md_path}", file=sys.stderr)
    if not args.skip_xlsx:
        xlsx_path = render_excel(report, run_dir / "evaluation_output.xlsx")
        print(f"[output_builder] wrote {xlsx_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
