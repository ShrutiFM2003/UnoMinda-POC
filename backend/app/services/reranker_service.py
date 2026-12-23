"""
Optional cross-encoder rerank pass over an already-fused candidate list
(`retrieval_service.Source` objects, typically the output of
`hybrid_search_service.hybrid_search` after dedupe/filtering).

OFF BY DEFAULT — and OFF under every `RAG_PROFILE`, including "improved" —
per `app/rag_config.py`'s `enable_reranker: bool = False`. This is not a
cautious default pending evaluation; it reflects a confirmed prior result
on this project's own dataset: a cross-encoder/LLM rerank pass was tried
here before and it LOWERED Hit@5 on the evaluation set rather than raising
it (fused RRF ranking already orders candidates well enough that an
extra rerank step mostly reshuffled good hits out of the top slots). Do
not flip `enable_reranker` / `RAG_ENABLE_RERANKER` to True by default or
as a "safe-looking" cleanup — only enable it after running this project's
own evaluation (see `evaluation/README.md` and `evaluation/cli.py`) and
confirming a real Hit@5 / MRR / Context Precision gain on the full
question set. If re-enabling it ever regresses those metrics again,
leave it off.

Requirements: this module imports `sentence_transformers` lazily (inside
`_get_model()`), so merely importing `reranker_service` — or running the
app with `enable_reranker=False` — never requires the dependency or
triggers a model download. `sentence-transformers` must be installed
(`pip install sentence-transformers`) before `enable_reranker=True` /
`RAG_ENABLE_RERANKER=1` can actually take effect; it is NOT currently
listed in the root `requirements.txt` or `backend/evaluation/
requirements-eval.txt`.

Safety: `rerank()` never raises. A missing dependency, a failed model
download, or any runtime error during scoring is caught, logged to
stderr, and the original, unreordered `sources` list is returned — a
broken or slow reranker must degrade to "no rerank," never take down
retrieval.
"""

from __future__ import annotations

import sys

from app.rag_config import RagConfig
from app.services.retrieval_service import Source

_MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"

_model = None


def _get_model():
    global _model
    if _model is None:
        from sentence_transformers import CrossEncoder

        _model = CrossEncoder(_MODEL_NAME)
    return _model


def rerank(sources: list[Source], question: str, config: RagConfig) -> list[Source]:
    """Reorders the top `config.reranker_top_n` of `sources` (by their
    existing `.score`, sorted defensively descending first — callers are
    not assumed to hand in a sorted list) using a cross-encoder's
    (question, chunk_text) relevance score, leaving the remainder of the
    list appended unchanged, in its original relative order, after the
    reranked prefix. Each Source's own `.score` field is left untouched
    (only the ORDER changes) since that score is also read elsewhere, e.g.
    chat_controller.py's citation/reference "top_page" tie-breaking, and
    overwriting its meaning would be a larger change than this function is
    meant to make.

    No-op (returns `sources` unchanged) when `config.enable_reranker` is
    False or there are 0-1 sources to order. Never raises: any failure
    loading or running the cross-encoder is caught and logged, falling
    back to the original ranking.
    """
    if not config.enable_reranker or len(sources) <= 1:
        return sources

    ranked = sorted(sources, key=lambda s: s.score, reverse=True)
    head = ranked[: config.reranker_top_n]
    tail = ranked[config.reranker_top_n :]

    try:
        model = _get_model()
        pairs = [(question, s.text) for s in head]
        ce_scores = model.predict(pairs)
        reranked_head = [
            s for _, s in sorted(
                zip(ce_scores, head), key=lambda pair: pair[0], reverse=True
            )
        ]
    except Exception as exc:
        print(
            f"reranker_service.rerank: cross-encoder rerank failed, "
            f"falling back to original ranking: {exc!r}",
            file=sys.stderr,
        )
        return sources

    return reranked_head + tail
