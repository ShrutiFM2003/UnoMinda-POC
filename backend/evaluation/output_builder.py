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
import json
import statistics
import sys
from collections import Counter

from pydantic import ValidationError

from evaluation import config, storage
from evaluation.output_schema import (
    EvaluationReport,
    EvaluationResult,
    EvaluationStatus,
    GenerationScores,
    RetrievalScores,
)

# Per-metric fail thresholds for the checks this report actually surfaces:
# answer correctness, citation accuracy, hallucination (any flagged claim),
# workflow sequence (false), context recall. Mirrors evaluation/failures.py
# for the metrics the two share. See failures.py for why context_precision
# is deliberately excluded from this list entirely (the app's corpus-wide
# search intentionally overfetches broad context, so low precision alone is
# not a defect) — it's still REPORTED (aggregate_scores, the Results sheet)
# as a measurement, just never a pass/fail check.
#
# Faithfulness and completeness are deliberately NOT checks here and do not
# appear anywhere in this report (md/xlsx) — only the five checks above,
# plus Context Precision/Hit@K/MRR/overall_score as measurements. Ragas
# faithfulness and generation_custom's completeness are still computed
# upstream (generation_ragas.py / generation_custom.py) for anyone reading
# scored_results.json directly; this module just never promotes either into
# the report surface or the status/failed_metrics determination.
_CONTEXT_RECALL_FAIL = 1.0
_ANSWER_CORRECTNESS_FAIL = 0.6
_CITATION_ACCURACY_FAIL = 0.8

_RETRIEVAL_WEIGHT = 0.4
_GENERATION_WEIGHT = 0.6

# Status rule: pass = no failed check; partial = exactly one failed check,
# UNLESS that one check is context_recall, which counts as a fail even
# alone (a context_recall miss means the right document was never even
# retrieved — too fundamental a miss to call "partial"); fail = two or
# more failed checks. See `_evaluation_status`.
_ALWAYS_FAIL_ALONE = frozenset({"context_recall"})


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
    """Only the five checks this report surfaces — see the module-level
    threshold comment above for why completeness/faithfulness are never
    included here."""
    failed: list[str] = []
    if retrieval.applicable and retrieval.context_recall is not None and retrieval.context_recall < _CONTEXT_RECALL_FAIL:
        failed.append("context_recall")
    if generation.applicable:
        if generation.answer_correctness is not None and generation.answer_correctness < _ANSWER_CORRECTNESS_FAIL:
            failed.append("answer_correctness")
        if generation.citation_accuracy is not None and generation.citation_accuracy < _CITATION_ACCURACY_FAIL:
            failed.append("citation_accuracy")
        if generation.hallucination_detected:
            failed.append("hallucination")
        if generation.workflow_sequence_ok is False:
            failed.append("workflow_sequence")
    return failed


def _overall_score(retrieval: RetrievalScores, generation: GenerationScores) -> float | None:
    """Blended from exactly the metrics this report surfaces as checks or
    measurements (context_precision, context_recall, hit_rate_at_k, mrr,
    answer_correctness, citation_accuracy) — faithfulness, answer_relevancy
    and completeness are deliberately excluded from this blend too, so
    overall_score stays consistent with what the rest of the report shows
    rather than being pulled by a metric nobody else sees."""
    retrieval_values = [
        v for v in (retrieval.context_precision, retrieval.context_recall, retrieval.hit_rate_at_k, retrieval.mrr)
        if v is not None
    ] if retrieval.applicable else []
    generation_values = [
        v for v in (generation.answer_correctness, generation.citation_accuracy)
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
    if len(failed_metrics) == 1 and not _ALWAYS_FAIL_ALONE.intersection(failed_metrics):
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
    """Only the metrics this report surfaces: Context Precision, Context
    Recall, Hit@K, MRR, Answer Correctness, Citation Accuracy, plus
    overall_score. Faithfulness/Answer Relevancy/Completeness are
    deliberately left out — see the threshold comment above
    `_failed_metrics` for why."""

    def mean_of(values: list[float | None]) -> float | None:
        present = [v for v in values if v is not None]
        return statistics.fmean(present) if present else None

    fields = {
        "context_precision": [r.retrieval_scores.context_precision for r in results],
        "context_recall": [r.retrieval_scores.context_recall for r in results],
        "hit_rate_at_k": [r.retrieval_scores.hit_rate_at_k for r in results],
        "mrr": [r.retrieval_scores.mrr for r in results],
        "answer_correctness": [r.generation_scores.answer_correctness for r in results],
        "citation_accuracy": [r.generation_scores.citation_accuracy for r in results],
        "overall_score": [r.overall_score for r in results],
    }
    out = {name: mean_of(values) for name, values in fields.items()}
    return {name: value for name, value in out.items() if value is not None}


def _load_excluded_question_ids() -> dict[str, dict]:
    """question_id -> its exclusion row, from
    evaluation/dataset/excluded_questions.json (evaluation/dataset/
    exclusions.py's output) — empty if that file doesn't exist yet (nobody
    has run `python -m evaluation.dataset.build_exclusions` for this
    dataset version). Never computed inline here: this module only reads
    the already-written exclusion list, so a report build never silently
    re-derives (and potentially re-decides) exclusions from a different
    code path than the one that's actually meant to own that rule."""
    path = config.EVAL_ROOT / "dataset" / "excluded_questions.json"
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    return {q["question_id"]: q for q in data.get("questions", [])}


def build_evaluation_report(run_id: str) -> EvaluationReport:
    scored_rows = storage.load_scored_results(run_id)
    excluded_by_id = _load_excluded_question_ids()

    results: list[EvaluationResult] = []
    excluded: list[dict] = []
    build_errors: list[str] = []
    for row in scored_rows:
        qid = row.get("question_id", "UNKNOWN") if isinstance(row, dict) else "UNKNOWN"
        if qid in excluded_by_id:
            excluded.append(excluded_by_id[qid])
            continue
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
        excluded=excluded,
    )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--skip-md", action="store_true", help="Don't write evaluation_output.md.")
    parser.add_argument("--skip-xlsx", action="store_true", help="Don't write evaluation_output.xlsx.")
    parser.add_argument(
        "--write-json",
        action="store_true",
        help="Also write evaluation_output.json (off by default; the report is .md/.xlsx only).",
    )
    args = parser.parse_args(argv)

    report = build_evaluation_report(args.run_id)
    run_dir = storage.run_dir(args.run_id)

    print(f"[output_builder] {len(report.results)} question(s) validated, {len(report.build_errors)} build error(s)", file=sys.stderr)
    print(f"[output_builder] status counts: {report.status_counts}", file=sys.stderr)
    print(f"[output_builder] aggregate scores: {report.aggregate_scores}", file=sys.stderr)

    if args.write_json:
        json_path = run_dir / "evaluation_output.json"
        json_path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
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
