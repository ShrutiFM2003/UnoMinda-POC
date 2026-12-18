"""
The evaluation dataset's own schema — intentionally independent of
app.schema / app.db_models. A question's ground truth must come from the
source SOP PDFs themselves (see build_dataset.py), never from what the RAG
pipeline already extracted/chunked, or the eval would just validate the
pipeline against its own output and silently miss extraction/chunking bugs.

This independence is also what Step 8 (regression testing) relies on: the
same questions.json stays valid ground truth even if the chunking strategy,
embedding model, or vector store underneath the app changes completely.
"""

from __future__ import annotations

from enum import Enum
from typing import Optional, Union

from pydantic import BaseModel, Field

DocumentId = Union[str, list[str]]
PageNumber = Union[int, list[int]]


class QuestionType(str, Enum):
    simple_factual = "simple_factual"
    detailed = "detailed"
    workflow = "workflow"
    multi_step = "multi_step"
    document_specific = "document_specific"
    multi_document = "multi_document"
    unanswerable = "unanswerable"
    ambiguous = "ambiguous"


class EvalQuestion(BaseModel):
    question_id: str
    question: str
    question_type: QuestionType

    # Ground truth, authored/verified against the source PDFs in uploads/ —
    # never against app.db_models.DocumentChunk. None of these are used to
    # steer retrieval; they're the answer key the metrics compare against.
    expected_answer: Optional[str] = Field(
        None, description="Verified answer, or None for is_answerable=False / ambiguous rows"
    )
    expected_context: Optional[str] = Field(
        None, description="Source text (verbatim or close paraphrase) backing expected_answer"
    )
    expected_document_id: Optional[DocumentId] = Field(
        None, description="Document code(s) as they appear in the app, e.g. 'SOP-0719'"
    )
    expected_page_number: Optional[PageNumber] = Field(
        None, description="1-indexed source PDF page(s), where known"
    )
    expected_chunk_ids: Optional[list[int]] = Field(
        None,
        description="document_chunks.id values, where available. Deliberately left null in the "
        "hand-authored seed set (see README) — retrieval metrics fall back to matching on "
        "expected_document_id/expected_page_number when this is absent.",
    )

    is_answerable: bool = Field(
        True, description="False for questions the indexed corpus cannot answer at all"
    )

    # Workflow questions only: the step numbers (as printed in the SOP's
    # "Step No." column) that must all appear, in order, for full credit.
    expected_step_sequence: Optional[list[int]] = None

    notes: Optional[str] = Field(
        None, description="Caveats for a human reviewer — e.g. a source-document ambiguity found "
        "while authoring this row"
    )
    needs_human_verification: bool = Field(
        True,
        description="True until a human reviewer has checked expected_answer/expected_context "
        "against the actual SOP PDF and flipped this to False. See evaluation/README.md.",
    )


class EvalDataset(BaseModel):
    questions: list[EvalQuestion]
