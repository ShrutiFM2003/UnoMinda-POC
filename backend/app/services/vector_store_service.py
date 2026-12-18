"""
FAISS-backed vector store for semantic search over document_chunks.

FAISS only holds vectors keyed by an integer id (the matching
`document_chunks.id` row) — all metadata/filtering lives in Postgres
(app.db_models.DocumentChunk). The index is small enough at this corpus
size (Approach Note section 4.2: "roughly a few thousand steps") to just
rebuild it from Postgres on every ingestion rather than track incremental
add/remove, which keeps it trivially consistent.
"""

from __future__ import annotations

from pathlib import Path

import faiss
import numpy as np

INDEX_PATH = Path(__file__).resolve().parent.parent.parent.parent / "data" / "vector_store" / "chunks.faiss"


def _normalized(vectors: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return vectors / norms


def build_index(ids: list[int], vectors: list[list[float]]) -> faiss.IndexIDMap:
    """Build a brand-new index from a full vector list. Only for bootstrapping
    (no index file exists yet) or an explicit maintenance rebuild — normal
    ingestion should use `add_vectors` so it never re-embeds or re-adds
    vectors that are already indexed."""
    if not ids:
        raise ValueError("Cannot build a FAISS index with zero vectors")

    dim = len(vectors[0])  # derived from the embedding model's actual output, not hardcoded
    base = faiss.IndexFlatIP(dim)  # cosine similarity via normalized inner product
    index = faiss.IndexIDMap(base)
    add_vectors(index, ids, vectors)
    return index


def add_vectors(index: faiss.IndexIDMap, ids: list[int], vectors: list[list[float]]) -> None:
    """Add just these (already-embedded) vectors to an existing index,
    in place — the incremental counterpart to `build_index`."""
    if not ids:
        return
    matrix = _normalized(np.array(vectors, dtype="float32"))
    index.add_with_ids(matrix, np.array(ids, dtype="int64"))


def remove_vectors(index: faiss.IndexIDMap, ids: list[int]) -> None:
    """Remove vectors by id, in place — used when a document version is
    replaced or deleted, so stale ids never linger in the index."""
    if not ids:
        return
    index.remove_ids(np.array(ids, dtype="int64"))


def save_index(index: faiss.IndexIDMap) -> None:
    INDEX_PATH.parent.mkdir(exist_ok=True)
    faiss.write_index(index, str(INDEX_PATH))


def load_index() -> faiss.IndexIDMap | None:
    if not INDEX_PATH.exists():
        return None
    return faiss.read_index(str(INDEX_PATH))


def search(index: faiss.IndexIDMap, query_vector: list[float], top_k: int = 5) -> list[tuple[int, float]]:
    query = _normalized(np.array([query_vector], dtype="float32"))
    scores, ids = index.search(query, top_k)
    return [(int(i), float(s)) for i, s in zip(ids[0], scores[0]) if i != -1]
