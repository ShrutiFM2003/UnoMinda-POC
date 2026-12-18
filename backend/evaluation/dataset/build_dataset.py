"""
Validates evaluation/dataset/questions.json against the EvalQuestion/
EvalDataset schema (schema.py) and prints a coverage summary — the
reusable check this project ran by hand (ad hoc Python one-liners) while
the dataset was being built up to 452 questions across all 10 documents.

This is a READ-ONLY validator, not a builder: the dataset itself is
authored content (verified against the source SOP PDFs), not something to
regenerate from code. Run this after hand-editing questions.json to catch
schema violations, duplicate IDs, or lopsided category/document coverage
before trusting the file again.

Usage:
    python -m evaluation.dataset.build_dataset
    python -m evaluation.dataset.build_dataset --path some/other/questions.json
"""

from __future__ import annotations

import argparse
import json
from collections import Counter

from evaluation import config
from evaluation.dataset.schema import EvalDataset


def _as_list(value):
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def validate(path) -> dict:
    with open(path, encoding="utf-8") as f:
        raw = json.load(f)

    dataset = EvalDataset.model_validate({"questions": raw["questions"]})
    questions = dataset.questions

    ids = [q.question_id for q in questions]
    duplicate_ids = [qid for qid, n in Counter(ids).items() if n > 1]

    by_type = Counter(q.question_type.value for q in questions)

    doc_counts: Counter = Counter()
    for q in questions:
        for doc in _as_list(q.expected_document_id):
            doc_counts[doc] += 1

    needs_review = sum(1 for q in questions if q.needs_human_verification)
    unanswerable = sum(1 for q in questions if not q.is_answerable)

    return {
        "total": len(questions),
        "duplicate_ids": duplicate_ids,
        "by_type": dict(by_type),
        "doc_mention_counts": dict(sorted(doc_counts.items())),
        "needs_human_verification": needs_review,
        "is_answerable_false": unanswerable,
        "ok": not duplicate_ids,
    }


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--path", default=str(config.DATASET_PATH))
    args = parser.parse_args(argv)

    result = validate(args.path)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    if not result["ok"]:
        raise SystemExit(f"FAILED: duplicate question_id(s): {result['duplicate_ids']}")


if __name__ == "__main__":
    main()
