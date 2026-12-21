"""
Hybrid retrieval: combines the existing FAISS vector search
(`vector_store_service.search`) with BM25 keyword search
(`bm25_store_service.search`) via Reciprocal Rank Fusion, so a query that
matches on a specific term (an SOP code, a form number, an exact phrase)
ranks well even when embedding similarity alone would bury it, while a
purely semantic/paraphrased query still benefits from vector search.

Used both for corpus-wide retrieval and for ranking a scoped (named-document)
candidate set — see `chat_service.answer_question`.
"""

from __future__ import annotations

import faiss

from app.services import bm25_store_service
from app.services.embeddings_service import embed_query
from app.services.vector_store_service import search as vector_search

# Standard Reciprocal Rank Fusion constant (Cormack et al.) — dampens the
# influence of rank 1 vs. rank 2 so one list's top hit doesn't dominate
# purely by being first; 60 is the commonly-used default, not tuned here.
_RRF_K = 60

# Each underlying search (vector/BM25) is asked for this many candidates
# before fusion, independent of the final top_k requested — fusing from a
# wider candidate pool than the final cut gives a chunk that ranks, say,
# #3 in BM25 but outside the vector top_k a chance to still place well
# after fusion.
_CANDIDATE_POOL_SIZE = 100


def _rrf_scores(ranked_ids: list[int]) -> dict[int, float]:
    return {chunk_id: 1.0 / (_RRF_K + rank) for rank, chunk_id in enumerate(ranked_ids, start=1)}


def hybrid_search(
    index: faiss.IndexIDMap,
    bm25_index: bm25_store_service.Bm25Index | None,
    query: str,
    top_k: int,
    *,
    candidate_chunk_ids: set[int] | None = None,
) -> list[tuple[int, float]]:
    """Returns (chunk_id, fused_score) pairs, highest first, length <= top_k.

    `candidate_chunk_ids`, when given, restricts both underlying searches'
    results to that set before fusion (used to rank one document's own
    chunks in scoped mode) — fusion itself is unaffected by which chunks
    were eligible, since RRF only depends on each list's own rank order.
    """
    query_vector = embed_query(query)
    # The candidate pool must cover at least top_k (a caller like corpus-mode
    # chat_service.answer_question asks for more than _CANDIDATE_POOL_SIZE to
    # over-fetch past heading-exclusion) — never fuse from a narrower pool
    # than what's being asked for.
    pool_size = max(_CANDIDATE_POOL_SIZE, top_k)

    # When scoping to a known candidate set (e.g. one document's chunks),
    # search the WHOLE index rather than just the candidate pool — a flat
    # FAISS index is brute-force anyway, so this is cheap, and it
    # guarantees a chunk that matters only within a small scoped subset
    # isn't missed just because other documents' chunks rank higher
    # corpus-wide. See bm25_store_service.search's own candidate_ids
    # parameter for the equivalent BM25-side fix.
    vector_pool = index.ntotal if candidate_chunk_ids is not None else pool_size
    vector_hits = vector_search(index, query_vector, top_k=vector_pool)
    vector_ranked = [chunk_id for chunk_id, _score in vector_hits]
    if candidate_chunk_ids is not None:
        vector_ranked = [c for c in vector_ranked if c in candidate_chunk_ids]

    bm25_ranked: list[int] = []
    if bm25_index is not None:
        bm25_hits = bm25_store_service.search(
            bm25_index, query, top_k=pool_size, candidate_ids=candidate_chunk_ids
        )
        bm25_ranked = [chunk_id for chunk_id, _score in bm25_hits]

    fused: dict[int, float] = {}
    for chunk_id, score in _rrf_scores(vector_ranked).items():
        fused[chunk_id] = fused.get(chunk_id, 0.0) + score
    for chunk_id, score in _rrf_scores(bm25_ranked).items():
        fused[chunk_id] = fused.get(chunk_id, 0.0) + score

    ranked = sorted(fused.items(), key=lambda pair: pair[1], reverse=True)
    return ranked[:top_k]
