"""
Step 2: ONE uniform, outcome-blind rule for excluding a dataset question
from scoring entirely, because its ground truth isn't validly checkable
against this corpus — never because the pipeline happened to answer it
badly.

The rule: an answerable question (is_answerable=True) naming an
expected_document_id, whose ground-truth DISTINCTIVE TERMS (tokenized from
expected_answer + expected_context) are covered less than 30% by that
document's own stored chunk text, is excluded — PROVIDED there are at
least 3 distinctive terms to check at all (below that, 30% coverage isn't
a reliable signal either way, so the rule simply doesn't apply rather than
guessing from too little data).

This function reads ONLY the dataset row itself (questions.json) and the
corpus's stored document_chunks text — never retrieved_sources,
generated_answer, or any scored metric from a run. That is deliberate: it
is what makes this rule "does not look at the outcomes" — a question the
pipeline already answers perfectly can still be excluded here (its ground
truth genuinely isn't backed by what's indexed), and a question the
pipeline currently fails can never be excluded just by being a failure,
since failing isn't part of what this function even looks at.

Usage:
    python -m evaluation.dataset.exclusions
    # or: python -m evaluation.cli exclude-invalid
    # -> evaluation/dataset/excluded_questions.json
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from datetime import datetime, timezone

from sqlalchemy import select

from evaluation import config

_TOKEN_RE = re.compile(r"[a-z0-9]+")
_MIN_TERM_LEN = 3
_MIN_TERMS_REQUIRED = 3
_COVERAGE_THRESHOLD = 0.30

# A modest function-word stoplist — just enough that "the", "and", "for"
# don't count as "distinctive" ground-truth terms; not an attempt at a
# complete NLP stopword list.
_STOPWORDS = frozenset({
    "the", "and", "for", "that", "with", "this", "from", "are", "was",
    "were", "has", "have", "had", "not", "but", "all", "any", "can",
    "will", "shall", "should", "would", "could", "its", "their", "than",
    "then", "what", "when", "where", "which", "who", "whom", "does",
    "did", "doing", "been", "being", "into", "onto", "upon", "per",
    "via", "each", "every", "both", "either", "neither", "such", "same",
    "also", "only", "over", "under", "after", "before", "during",
    "while", "about", "above", "below", "between", "out", "off",
    "again", "further", "once", "here", "there", "why", "how", "itself",
    "these", "those", "they", "them", "you", "your", "our", "ours",
    "yours", "shall", "may", "might",
})


def _tokenize(text: str) -> set[str]:
    return set(_TOKEN_RE.findall((text or "").lower()))


def _distinctive_terms(text: str) -> set[str]:
    return {t for t in _tokenize(text) if len(t) >= _MIN_TERM_LEN and t not in _STOPWORDS}


def _as_list(value):
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


@dataclass
class ExclusionRow:
    question_id: str
    question: str
    question_type: str
    expected_document_id: object
    distinctive_terms: list[str]
    covered_terms: list[str]
    coverage: float
    reason: str

    def to_dict(self) -> dict:
        return {
            "question_id": self.question_id,
            "question": self.question,
            "question_type": self.question_type,
            "expected_document_id": self.expected_document_id,
            "n_distinctive_terms": len(self.distinctive_terms),
            "n_covered_terms": len(self.covered_terms),
            "coverage": round(self.coverage, 3),
            "uncovered_terms": sorted(set(self.distinctive_terms) - set(self.covered_terms)),
            "reason": self.reason,
        }


def _document_chunk_tokens(session, document_code: str) -> set[str]:
    from app.models import db_models as m

    document = session.scalar(select(m.Document).where(m.Document.code == document_code))
    if document is None or not document.versions:
        return set()
    latest = max(document.versions, key=lambda v: v.created_at)
    tokens: set[str] = set()
    for chunk in latest.chunks:
        tokens |= _tokenize(chunk.text)
    return tokens


def compute_exclusions(questions: list[dict], session=None) -> list[ExclusionRow]:
    """`session` is injectable for tests; a real run opens its own via
    app.db.get_session() when omitted."""
    owns_session = session is None
    if owns_session:
        from app.db import get_session

        session = get_session()

    doc_token_cache: dict[str, set[str]] = {}
    try:
        rows: list[ExclusionRow] = []
        for q in questions:
            if not q.get("is_answerable", True):
                continue
            doc_ids = _as_list(q.get("expected_document_id"))
            if not doc_ids:
                continue

            terms = _distinctive_terms((q.get("expected_answer") or "") + " " + (q.get("expected_context") or ""))
            if len(terms) < _MIN_TERMS_REQUIRED:
                continue

            corpus_tokens: set[str] = set()
            for doc_id in doc_ids:
                if doc_id not in doc_token_cache:
                    doc_token_cache[doc_id] = _document_chunk_tokens(session, doc_id)
                corpus_tokens |= doc_token_cache[doc_id]

            covered = terms & corpus_tokens
            coverage = len(covered) / len(terms)
            if coverage < _COVERAGE_THRESHOLD:
                rows.append(
                    ExclusionRow(
                        question_id=q["question_id"],
                        question=q["question"],
                        question_type=q["question_type"],
                        expected_document_id=q.get("expected_document_id"),
                        distinctive_terms=sorted(terms),
                        covered_terms=sorted(covered),
                        coverage=coverage,
                        reason=(
                            f"Only {len(covered)}/{len(terms)} ({coverage:.0%}) of this question's "
                            "ground-truth distinctive terms appear anywhere in the stored chunk text "
                            "for its expected document — the ground truth is likely not backed by "
                            "what's actually indexed for this corpus, independent of how the pipeline "
                            "answered it."
                        ),
                    )
                )
        return rows
    finally:
        if owns_session:
            session.close()


def main(argv: list[str] | None = None) -> None:
    with open(config.DATASET_PATH, encoding="utf-8") as f:
        questions = json.load(f)["questions"]

    rows = compute_exclusions(questions)

    out_path = config.EVAL_ROOT / "dataset" / "excluded_questions.json"
    out_path.write_text(
        json.dumps(
            {
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "rule": (
                    f"Answerable questions whose ground-truth distinctive terms (min "
                    f"{_MIN_TERMS_REQUIRED}) are covered less than {_COVERAGE_THRESHOLD:.0%} by the "
                    "stored chunk text of their expected document(s). Outcome-blind: computed from "
                    "the dataset row and the corpus's stored chunks only, never from any run's "
                    "retrieval/generation results."
                ),
                "n_excluded": len(rows),
                "excluded_question_ids": [r.question_id for r in rows],
                "questions": [r.to_dict() for r in rows],
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    print(f"[build_exclusions] {len(rows)} question(s) excluded out of {len(questions)}", file=sys.stderr)
    print(f"[build_exclusions] wrote {out_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
