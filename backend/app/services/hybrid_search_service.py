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

from app.rag_config import RagConfig, get_rag_config
from app.services import bm25_store_service
from app.services.embeddings_service import embed_query
from app.services.vector_store_service import search as vector_search

# Defaults below mirror RagConfig's own (rrf_k=60, candidate_pool_size=100,
# vector_weight=bm25_weight=1.0) — kept here too so a direct call with no
# `config` argument (e.g. existing tests) still gets the exact legacy
# behavior this module always had, without requiring every caller to thread
# a RagConfig through.
_RRF_K = 60
_CANDIDATE_POOL_SIZE = 100


def _rrf_scores(ranked_ids: list[int], rrf_k: int, weight: float) -> dict[int, float]:
    return {chunk_id: weight / (rrf_k + rank) for rank, chunk_id in enumerate(ranked_ids, start=1)}


def hybrid_search(
    index: faiss.IndexIDMap,
    bm25_index: bm25_store_service.Bm25Index | None,
    query: str,
    top_k: int,
    *,
    candidate_chunk_ids: set[int] | None = None,
    config: RagConfig | None = None,
) -> list[tuple[int, float]]:
    """Returns (chunk_id, fused_score) pairs, highest first, length <= top_k.

    `candidate_chunk_ids`, when given, restricts both underlying searches'
    results to that set before fusion (used to rank one document's own
    chunks in scoped mode) — fusion itself is unaffected by which chunks
    were eligible, since RRF only depends on each list's own rank order.

    `config` supplies the RRF k and per-list vector/BM25 weights (see
    RagConfig) — omit it (or pass None) to get this module's own
    hard-coded legacy defaults (RRF k=60, pool=100, weights 1.0/1.0),
    identical to this function's behavior before RagConfig existed.
    """
    rrf_k = config.rrf_k if config is not None else _RRF_K
    candidate_pool_size = config.candidate_pool_size if config is not None else _CANDIDATE_POOL_SIZE
    vector_weight = config.vector_weight if config is not None else 1.0
    bm25_weight = config.bm25_weight if config is not None else 1.0

    query_vector = embed_query(query)
    # The candidate pool must cover at least top_k (a caller like corpus-mode
    # chat_service.answer_question asks for more than _CANDIDATE_POOL_SIZE to
    # over-fetch past heading-exclusion) — never fuse from a narrower pool
    # than what's being asked for.
    pool_size = max(candidate_pool_size, top_k)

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
    for chunk_id, score in _rrf_scores(vector_ranked, rrf_k, vector_weight).items():
        fused[chunk_id] = fused.get(chunk_id, 0.0) + score
    for chunk_id, score in _rrf_scores(bm25_ranked, rrf_k, bm25_weight).items():
        fused[chunk_id] = fused.get(chunk_id, 0.0) + score

    ranked = sorted(fused.items(), key=lambda pair: pair[1], reverse=True)
    return ranked[:top_k]
