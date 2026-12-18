"""
Step 3: retrieval-quality metrics — Context Precision, Context Recall,
Hit Rate@K, MRR.

Deliberately NOT LLM-judged: every one of these is scored by comparing the
pipeline's actually-retrieved (document_code, page_number) pairs against the
dataset's hand-verified expected_document_id / expected_page_number ground
truth (see evaluation/dataset/questions.json's "_comment" and schema.py).
A deterministic ground-truth match is a stronger signal than an LLM's
opinion of "was this chunk relevant" — and per the brief's guideline #8, a
high retrieval score here is never, by itself, proof the final generated
answer is correct; that's scored independently in generation_ragas.py /
generation_custom.py.

Two retrieval modes exist in the real pipeline (app.chat.answer_question):
- "scoped": the question names a document, so the WHOLE document's chunks
  are fetched (no semantic ranking at all, score=1.0 uniform). Hit rate/MRR
  are close to meaningless here by construction — if the named document is
  the right one, it is trivially "ranked first" because there is no ranking.
  Context precision/recall still mean something (does the fetched document
  match the expected one?).
- "corpus": an unranked-document question, scored by real FAISS similarity
  search. All four metrics are meaningful here.
`retrieval_mode` is carried through on every row so the report (Step 7) can
(and should) break results out by mode rather than blending them.

ambiguous / unanswerable questions have no expected_document_id in the
dataset by design (there is no "correct" document to retrieve) and are
marked not-applicable here; see evaluation/metrics/unanswerable.py for how
those are scored instead.
"""

from __future__ import annotations

from dataclasses import dataclass

from evaluation import config


def _as_list(value):
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def _expected_keys(record: dict) -> set[tuple[str, int | None]]:
    """(document_code, page_number) pairs that count as a relevant hit.

    Page numbers are matched positionally when the expected-document and
    expected-page lists are the same length (the dataset's convention for a
    multi_document question naming N documents and N corresponding pages);
    otherwise every expected document is paired with every expected page
    (safe over-match, since a cross product only ever makes `_hit` easier
    to satisfy, never harder, matching the spirit of "recall what matters").
    """
    docs = _as_list(record.get("expected_document_id"))
    pages = _as_list(record.get("expected_page_number"))
    if not docs:
        return set()
    if not pages:
        return {(d, None) for d in docs}
    if len(docs) == len(pages):
        return {(d, p) for d, p in zip(docs, pages)}
    return {(d, p) for d in docs for p in pages}


def _retrieved_keys(record: dict) -> list[tuple[str, int | None]]:
    return [(s["document_code"], s["page_number"]) for s in record.get("retrieved_sources", [])]


def _hit(expected: set[tuple[str, int | None]], got: tuple[str, int | None]) -> bool:
    if got in expected:
        return True
    doc, _page = got
    # A page-agnostic expected entry (pages weren't specified in the
    # dataset row) matches on document code alone.
    return any(d == doc and p is None for d, p in expected)


@dataclass
class RetrievalScoreRow:
    question_id: str
    question_type: str
    retrieval_mode: str | None
    applicable: bool
    context_precision: float | None = None
    context_recall: float | None = None
    hit_at_k: float | None = None
    reciprocal_rank: float | None = None
    note: str | None = None

    def to_dict(self) -> dict:
        return {
            "question_id": self.question_id,
            "question_type": self.question_type,
            "retrieval_mode": self.retrieval_mode,
            "applicable": self.applicable,
            "context_precision": self.context_precision,
            "context_recall": self.context_recall,
            "hit_at_k": self.hit_at_k,
            "reciprocal_rank": self.reciprocal_rank,
            "note": self.note,
        }


def score_record(record: dict, top_k: int = config.RETRIEVAL_TOP_K) -> RetrievalScoreRow:
    qid = record["question_id"]
    qtype = record["question_type"]
    mode = record.get("retrieval_mode")

    if record.get("error"):
        return RetrievalScoreRow(qid, qtype, mode, applicable=False, note=f"pipeline error: {record['error']}")

    if not record.get("is_answerable", True):
        return RetrievalScoreRow(
            qid, qtype, mode, applicable=False,
            note="unanswerable question — scored separately in metrics/unanswerable.py",
        )

    expected = _expected_keys(record)
    if not expected:
        return RetrievalScoreRow(
            qid, qtype, mode, applicable=False,
            note="no expected_document_id in dataset (e.g. an ambiguous question) — retrieval precision/recall not defined",
        )

    retrieved = _retrieved_keys(record)
    if not retrieved:
        return RetrievalScoreRow(
            qid, qtype, mode, applicable=True,
            context_precision=0.0, context_recall=0.0, hit_at_k=0.0, reciprocal_rank=0.0,
            note="nothing was retrieved for this question",
        )

    hits = [_hit(expected, r) for r in retrieved]
    context_precision = sum(hits) / len(hits)

    expected_docs = {d for d, _ in expected}
    retrieved_docs = {d for d, _ in retrieved}
    context_recall = len(expected_docs & retrieved_docs) / len(expected_docs) if expected_docs else 0.0

    hit_at_k = 1.0 if any(hits[:top_k]) else 0.0

    reciprocal_rank = 0.0
    for rank, is_hit in enumerate(hits, start=1):
        if is_hit:
            reciprocal_rank = 1.0 / rank
            break

    return RetrievalScoreRow(
        qid, qtype, mode, applicable=True,
        context_precision=context_precision,
        context_recall=context_recall,
        hit_at_k=hit_at_k,
        reciprocal_rank=reciprocal_rank,
    )


def score_all(records: list[dict], top_k: int = config.RETRIEVAL_TOP_K) -> list[RetrievalScoreRow]:
    return [score_record(r, top_k=top_k) for r in records]


def _mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def aggregate(rows: list[RetrievalScoreRow]) -> dict:
    applicable = [r for r in rows if r.applicable]
    out = {
        "n_total": len(rows),
        "n_applicable": len(applicable),
        "n_not_applicable": len(rows) - len(applicable),
    }
    if applicable:
        out["context_precision_mean"] = _mean([r.context_precision for r in applicable])
        out["context_recall_mean"] = _mean([r.context_recall for r in applicable])
        out["hit_rate_at_k_mean"] = _mean([r.hit_at_k for r in applicable])
        out["mrr_mean"] = _mean([r.reciprocal_rank for r in applicable])

    for mode in ("scoped", "corpus"):
        subset = [r for r in applicable if r.retrieval_mode == mode]
        if subset:
            out[f"by_mode.{mode}"] = {
                "n": len(subset),
                "context_precision_mean": _mean([r.context_precision for r in subset]),
                "context_recall_mean": _mean([r.context_recall for r in subset]),
                "hit_rate_at_k_mean": _mean([r.hit_at_k for r in subset]),
                "mrr_mean": _mean([r.reciprocal_rank for r in subset]),
            }
    return out
