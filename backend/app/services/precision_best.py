"""
Optional final-selection pass applied to a retrieval result right before
chat_service.py builds its prompt context: trims the returned sources down
to their best-scoring pages via precision_filter.select_best_pages(), with no
page cap (the score-cliff rule alone decides how many pages survive).

Worth turning on (RAG_PRECISION_MODE=best) when a corpus-wide question's top
matches include a long tail of unrelated pages dragging Context Precision
down (evaluation/metrics/retrieval.py's page-level metric: the fraction of
retrieved (document_code, page_number) pairs that match an expected one) —
typically a broad question whose hybrid search pulls in several
weakly-related documents alongside the genuinely relevant ones.

This is a real precision/recall tradeoff, not a free win: trimming can go
either way depending on the corpus and the question mix, so RAG_PRECISION_MODE
must stay "off" (the default) until this project's own evaluation/ framework
is run and shows Context Precision improving WITHOUT Context Recall dropping.
Flip it to "best" only after that measured run confirms a net gain, never on
assumption alone.
"""

from __future__ import annotations

from app.rag_config import RagConfig
from app.services import precision_filter
from app.services.retrieval_service import Source


def apply_precision_best(sources: list[Source], question: str, config: RagConfig) -> list[Source]:
    if config.precision_mode != "best" or len(sources) <= 1:
        return sources
    return precision_filter.select_best_pages(sources, question)
