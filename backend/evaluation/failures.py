"""
Step 7(C): failed-question analysis. Decides which questions failed and
WHY, classifying each into one of the brief's 8 failure categories —
document extraction / chunking / embedding / retrieval / missing context /
prompt / LLM generation / citation issue — plus a `pipeline_error` category
for a question that raised an exception during Step 2's capture run.

Classification is RULE-BASED over the metrics already computed in Step 3/4
(retrieval.py, generation_custom.py, generation_ragas.py, unanswerable.py)
— not a fresh LLM-judge call per failure. This is a deliberate choice: the
rules below are transparent and reproducible (the same inputs always
produce the same category), whereas asking an LLM "why did this fail" per
failure would (a) cost another ~100+ judge calls on top of the ones
Step 4 already makes, and (b) give a plausible-sounding but unverifiable
guess. `possible_reason` and `suggested_improvement` are short, templated
strings per category — a human reviewing the report should treat the
CATEGORY as the reliable signal and the reason/improvement text as a
starting hypothesis to check, not a verdict.
"""

from __future__ import annotations

from dataclasses import dataclass, field

# Thresholds below which a question counts as "failed" for its applicable
# metrics. Deliberately conservative (fairly easy to trip) so the report
# surfaces borderline cases for human review rather than only outright
# failures — Step 7's whole point is to be the thing a person reads next.
_CONTEXT_RECALL_FAIL = 1.0  # strictly: anything less than this is a miss
_ANSWER_CORRECTNESS_FAIL = 0.6
_COMPLETENESS_FAIL = 0.6
_CITATION_ACCURACY_FAIL = 0.8

# Deliberately NO context_precision threshold: app.chat.answer_question's
# corpus-wide search intentionally overfetches broadly (CORPUS_SEARCH_TOP_K
# = 40 chunks, by its own code comments) rather than returning only the
# handful of chunks one question needs. Measured on this run, 95% of
# corpus-mode questions score under 0.3 precision even when the system
# worked perfectly (context_recall was still 1.0 — the right document WAS
# retrieved, just alongside ~35 other chunks of broader context). Flagging
# low precision as a "failure" here would mean flagging the system's
# designed behavior, not a defect — so precision stays a REPORTED metric
# only; it never drives a failure classification on its own. Recall
# (something relevant was found at all) is the real retrieval-failure
# signal; whether the extra context actually confused the model is instead
# visible in the generation-quality metrics below, not here.


@dataclass
class FailureRow:
    question_id: str
    question: str
    question_type: str
    failure_category: str
    possible_reason: str
    suggested_improvement: str
    expected_answer: str | None
    generated_answer: str | None
    expected_source: str | None
    retrieved_context_summary: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "question_id": self.question_id,
            "question": self.question,
            "question_type": self.question_type,
            "failure_category": self.failure_category,
            "possible_reason": self.possible_reason,
            "suggested_improvement": self.suggested_improvement,
            "expected_answer": self.expected_answer,
            "generated_answer": self.generated_answer,
            "expected_source": self.expected_source,
            "retrieved_context_summary": self.retrieved_context_summary,
        }


def _expected_source_str(record: dict) -> str | None:
    doc = record.get("expected_document_id")
    page = record.get("expected_page_number")
    if doc is None:
        return None
    return f"{doc} (p.{page})" if page is not None else str(doc)


def _context_summary(record: dict, limit: int = 6) -> list[str]:
    out = []
    for s in (record.get("retrieved_sources") or [])[:limit]:
        tag = f"{s['document_code']} rev{s['revision_number']}"
        if s.get("step_number") is not None:
            tag += f", step {s['step_number']}"
        tag += f", p.{s['page_number']}"
        out.append(tag)
    return out


def _classify_special_case(record: dict, special_row) -> FailureRow | None:
    """unanswerable / ambiguous questions that were handled badly."""
    if special_row is None or special_row.handled_well:
        return None
    category = "prompt"
    if record["question_type"] == "unanswerable":
        reason = "The system answered a question with no correct answer instead of declining."
        improvement = (
            "Strengthen the system prompt's 'say you could not find it — do not guess' "
            "instruction, or check whether irrelevant context was retrieved and fed to "
            "the model, making a confident-sounding wrong answer look supported."
        )
    else:
        reason = "The system silently picked one interpretation of an ambiguous question instead of asking for clarification or naming the ambiguity."
        improvement = (
            "Add an instruction for the model to ask a clarifying question (or name the "
            "ambiguity explicitly) when a question names no document/topic and several "
            "equally-relevant documents were retrieved."
        )
    return FailureRow(
        question_id=record["question_id"], question=record["question"], question_type=record["question_type"],
        failure_category=category, possible_reason=f"{reason} (judge: {special_row.reason})",
        suggested_improvement=improvement,
        expected_answer=None, generated_answer=record.get("generated_answer"),
        expected_source=None, retrieved_context_summary=_context_summary(record),
    )


def _classify_normal(record: dict, retrieval_row, generation_row) -> FailureRow | None:
    reasons: list[str] = []
    category = None

    recall = retrieval_row.context_recall if retrieval_row and retrieval_row.applicable else None
    precision = retrieval_row.context_precision if retrieval_row and retrieval_row.applicable else None
    mode = retrieval_row.retrieval_mode if retrieval_row else record.get("retrieval_mode")

    correctness = generation_row.answer_correctness if generation_row and generation_row.applicable else None
    completeness = generation_row.completeness if generation_row and generation_row.applicable else None
    hallucinated = generation_row.hallucinated_claims if generation_row else []
    workflow_ok = generation_row.workflow_sequence_ok if generation_row else None
    citation = generation_row.citation if generation_row else {}

    failed = False

    if recall is not None and recall < _CONTEXT_RECALL_FAIL:
        failed = True
        if mode == "scoped":
            category = "document_extraction_or_chunking"
            reasons.append(
                "The expected document was named/scoped directly, so its ENTIRE chunk set "
                "was fetched — yet the expected content still wasn't found among those "
                "chunks. That points to the fact never having been extracted into "
                "document_chunks at all (vision extraction or chunking gap), not a ranking problem."
            )
        else:
            category = "retrieval"
            reasons.append(
                "A corpus-wide semantic search never surfaced the expected document in the "
                "retrieved set, even though it's presumably indexed — a ranking/embedding "
                "issue (the query embedding didn't score the right chunks highly enough) "
                "rather than a missing-content issue."
            )

    if category is None and correctness is not None and correctness < _ANSWER_CORRECTNESS_FAIL:
        failed = True
        category = "llm_generation"
        reasons.append(f"LLM-judged answer correctness was low ({correctness:.2f}): {generation_row.correctness_reasoning or ''}")

    if category is None and completeness is not None and completeness < _COMPLETENESS_FAIL:
        failed = True
        # recall < 1.0 means the expected document genuinely wasn't in the
        # retrieved set — completeness was never achievable. recall == 1.0
        # means the content WAS there and the model still left facts out,
        # which points at generation, not retrieval (precision is excluded
        # from this call for the same reason it's excluded above).
        category = "missing_context" if (recall is not None and recall < 1.0) else "llm_generation"
        reasons.append(f"LLM-judged completeness was low ({completeness:.2f}): {generation_row.completeness_reasoning or ''}")

    if hallucinated:
        failed = True
        if category is None:
            category = "llm_generation"
        reasons.append(f"{len(hallucinated)} unsupported claim(s) flagged by the judge: {'; '.join(hallucinated[:3])}")

    if workflow_ok is False:
        failed = True
        if category is None:
            category = "llm_generation"
        reasons.append(f"Workflow step sequence check failed: {generation_row.workflow_sequence_reasoning or ''}")

    if citation.get("n_citations") and citation.get("accuracy") is not None and citation["accuracy"] < _CITATION_ACCURACY_FAIL:
        failed = True
        if category is None:
            category = "citation_issue"
        reasons.append(
            f"{len(citation['bad_citations'])}/{citation['n_citations']} inline citation(s) "
            "pointed to a (document, page) that was never actually retrieved — a fabricated "
            "or mis-copied citation."
        )

    if record.get("error"):
        return FailureRow(
            question_id=record["question_id"], question=record["question"], question_type=record["question_type"],
            failure_category="pipeline_error", possible_reason=f"The pipeline raised an exception: {record['error']}",
            suggested_improvement="Check the stack trace against app/chat.py and the DB/FAISS index state for this run.",
            expected_answer=record.get("expected_answer"), generated_answer=None,
            expected_source=_expected_source_str(record), retrieved_context_summary=[],
        )

    if not failed:
        return None

    improvements = {
        "document_extraction_or_chunking": (
            "Re-run ingestion for this document and inspect its stored document_chunks rows "
            "for the expected page — the vision extraction may have skipped/misread this "
            "table or section."
        ),
        "retrieval": (
            "Try a higher CORPUS_SEARCH_TOP_K / overfetch multiplier, or check whether this "
            "chunk's embedding is an outlier (e.g. a heading-like chunk crowding it out, as "
            "app.chat already guards against for pure heading chunks)."
        ),
        "missing_context": (
            "The right document was found but not the specific fact needed — check chunk "
            "boundaries around the expected page; the fact may be split across chunks."
        ),
        "llm_generation": (
            "Review the system prompt's instructions for this question type; consider a "
            "few-shot example for this failure pattern."
        ),
        "citation_issue": (
            "Check app.chat._cited_keys / the citation-filtering logic against this "
            "question's actual retrieved set."
        ),
    }

    return FailureRow(
        question_id=record["question_id"], question=record["question"], question_type=record["question_type"],
        failure_category=category or "llm_generation",
        possible_reason=" | ".join(reasons) if reasons else "Failed one or more thresholds; see metric rows.",
        suggested_improvement=improvements.get(category or "llm_generation", "Review manually."),
        expected_answer=record.get("expected_answer"), generated_answer=record.get("generated_answer"),
        expected_source=_expected_source_str(record), retrieved_context_summary=_context_summary(record),
    )


def analyze(
    records: list[dict],
    retrieval_rows: list,
    generation_rows: list,
    special_rows: list,
) -> list[FailureRow]:
    retrieval_by_id = {r.question_id: r for r in retrieval_rows}
    generation_by_id = {r.question_id: r for r in generation_rows}
    special_by_id = {r.question_id: r for r in special_rows}

    out: list[FailureRow] = []
    for record in records:
        qid = record["question_id"]
        special = special_by_id.get(qid)
        if special is not None:
            row = _classify_special_case(record, special)
        else:
            row = _classify_normal(record, retrieval_by_id.get(qid), generation_by_id.get(qid))
        if row is not None:
            out.append(row)
    return out


def aggregate(rows: list[FailureRow]) -> dict:
    by_category: dict[str, int] = {}
    for r in rows:
        by_category[r.failure_category] = by_category.get(r.failure_category, 0) + 1
    return {"n_failures": len(rows), "by_category": by_category}
