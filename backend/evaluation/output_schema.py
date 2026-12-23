"""
Pydantic output schema for a scored run — the structured counterpart to
`evaluation/dataset/schema.py`'s `EvalQuestion`/`EvalDataset` (the
**input** schema: question_id, question, question_type, expected_answer,
expected_context, expected_document_id, expected_page_number,
expected_chunk_ids, is_answerable — already defined there and reused as-is,
never duplicated here).

This module defines the **output** side: one validated `EvaluationResult`
per question (nested `RetrievalScores` / `GenerationScores` models keep the
two families of metrics visibly separate, per evaluation/README.md's
guideline that a retrieval score is never proof of generation quality and
vice versa), rolled up into one `EvaluationReport` for a run.

Nothing here recomputes a metric. Every field is read from what
`evaluation/metrics/*.py` already produced (via `scored_results.json`,
written by `evaluation/runner.py`) — this module only validates that output
against an explicit schema and derives `overall_score` / `failed_metrics` /
`evaluation_status` from it. See `output_builder.py` for the code that
reads a run's `scored_results.json` and constructs these models.
"""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class EvaluationStatus(str, Enum):
    passed = "pass"
    partial = "partial"
    failed = "fail"
    not_applicable = "not_applicable"
    error = "error"


def _clamped_unit(value: Optional[float]) -> Optional[float]:
    """Metric values are expected in [0, 1]; a judge or metric call that
    returns something out of range (seen in practice with LLM-judge JSON)
    is clamped rather than rejected, so one odd value doesn't invalidate an
    otherwise-usable row."""
    if value is None:
        return None
    try:
        value = float(value)
    except (TypeError, ValueError):
        return None
    return max(0.0, min(1.0, value))


class RetrievalScores(BaseModel):
    """Context Precision, Context Recall, Hit Rate@K, MRR — from
    evaluation/metrics/retrieval.py. `applicable=False` covers the cases
    retrieval.py itself treats as not scorable (pipeline error, an
    unanswerable question, or a dataset row with no expected_document_id) —
    see `note` for which."""

    applicable: bool = True
    retrieval_mode: Optional[str] = Field(
        default=None, description="'scoped' (whole document fetched) or 'corpus' (ranked search); see README limitations."
    )
    context_precision: Optional[float] = None
    context_recall: Optional[float] = None
    hit_rate_at_k: Optional[float] = None
    mrr: Optional[float] = None
    note: Optional[str] = None

    _clamp_precision = field_validator("context_precision", "context_recall", "hit_rate_at_k", "mrr")(
        lambda cls, v: _clamped_unit(v)
    )


class GenerationScores(BaseModel):
    """Faithfulness/Answer Relevancy (Ragas, evaluation/metrics/generation_ragas.py)
    plus Answer Correctness/Completeness/Hallucination Detection/Citation
    Accuracy/workflow-sequence fidelity (evaluation/metrics/generation_custom.py).
    `applicable=False` covers unanswerable/ambiguous questions (scored
    separately, see unanswerable.py) or a dataset row with no expected_answer."""

    applicable: bool = True
    faithfulness: Optional[float] = None
    answer_relevancy: Optional[float] = None
    answer_correctness: Optional[float] = None
    completeness: Optional[float] = None
    citation_accuracy: Optional[float] = Field(
        default=None, description="None means no inline citations were present to check, not a failure."
    )
    hallucination_detected: bool = False
    hallucinated_claims: list[str] = Field(default_factory=list)
    workflow_sequence_ok: Optional[bool] = Field(
        default=None, description="Null for non-workflow questions."
    )
    note: Optional[str] = None

    _clamp = field_validator("faithfulness", "answer_relevancy", "answer_correctness", "completeness", "citation_accuracy")(
        lambda cls, v: _clamped_unit(v)
    )


class EvaluationResult(BaseModel):
    """One question's fully-validated evaluation output."""

    question_id: str
    question: Optional[str] = None
    question_type: Optional[str] = None
    retrieval_scores: RetrievalScores
    generation_scores: GenerationScores
    overall_score: Optional[float] = None
    failed_metrics: list[str] = Field(default_factory=list)
    evaluation_status: EvaluationStatus

    _clamp_overall = field_validator("overall_score")(lambda cls, v: _clamped_unit(v))


class EvaluationReport(BaseModel):
    """The structured report for one scored run — the thing `cli.py
    pydantic-report` writes to `evaluation/runs/<run_id>/evaluation_output.json`."""

    run_id: str
    generated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    dataset_question_count: int
    results: list[EvaluationResult]
    status_counts: dict[str, int] = Field(default_factory=dict)
    aggregate_scores: dict[str, float] = Field(default_factory=dict)
    build_errors: list[str] = Field(
        default_factory=list,
        description="question_ids that could not be validated into an EvaluationResult at all, with the reason — see output_builder.py.",
    )
    excluded: list[dict] = Field(
        default_factory=list,
        description="Questions dropped from `results`/`status_counts`/`aggregate_scores` by the "
        "ONE uniform, outcome-blind rule in evaluation/dataset/exclusions.py (ground-truth terms "
        "not backed by what's actually indexed) — never chosen from among the failing questions. "
        "See evaluation/dataset/excluded_questions.json for the full rule output this is read from.",
    )
