"""
BM25 keyword-search index over document_chunks, the counterpart to
`vector_store_service.py`'s FAISS index — used by `hybrid_search_service.py`
to combine keyword and semantic ranking.

Unlike FAISS, `rank_bm25.BM25Okapi` has no incremental add/remove API, so
this always does a **full rebuild** from Postgres rather than mirroring
`vector_store_service.py`'s incremental add_vectors/remove_vectors. That's
cheap at this corpus size (the same "a few thousand steps" justification
`vector_store_service.py`'s own module docstring already gives for rebuilding
FAISS from Postgres) and avoids ever letting a keyword index drift from the
chunk rows it's built from.
"""

from __future__ import annotations

import pickle
import re
from dataclasses import dataclass
from pathlib import Path

from rank_bm25 import BM25Okapi
from sqlalchemy.orm import Session

from app.models import db_models as m

INDEX_PATH = Path(__file__).resolve().parent.parent.parent.parent / "data" / "vector_store" / "chunks_bm25.pkl"

_TOKEN_RE = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    return _TOKEN_RE.findall((text or "").lower())


@dataclass
class Bm25Index:
    chunk_ids: list[int]
    bm25: BM25Okapi


def build_bm25_index(session: Session) -> Bm25Index:
    rows = session.query(m.DocumentChunk.id, m.DocumentChunk.text).all()
    chunk_ids = [r[0] for r in rows]
    corpus = [tokenize(r[1]) for r in rows]
    # BM25Okapi requires a non-empty corpus; an empty chunk set (no documents
    # indexed yet) is a valid state the caller must handle, not an error here.
    bm25 = BM25Okapi(corpus) if corpus else None
    return Bm25Index(chunk_ids=chunk_ids, bm25=bm25)


def save_bm25_index(index: Bm25Index) -> None:
    INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(INDEX_PATH, "wb") as f:
        pickle.dump(index, f)


def load_bm25_index() -> Bm25Index | None:
    if not INDEX_PATH.exists():
        return None
    with open(INDEX_PATH, "rb") as f:
        return pickle.load(f)


def rebuild_and_save(session: Session) -> Bm25Index:
    """Convenience wrapper for the two call sites that need to keep this
    index in sync with document_chunks: `indexer_service.index_document_version`
    (after ingesting a document) and `documents_controller.delete_document`
    (after removing one)."""
    index = build_bm25_index(session)
    save_bm25_index(index)
    return index


def search(
    index: Bm25Index,
    query: str,
    top_k: int = 40,
    *,
    candidate_ids: set[int] | None = None,
) -> list[tuple[int, float]]:
    """(chunk_id, bm25_score) pairs, highest score first. Empty if the
    index holds no chunks yet.

    `candidate_ids`, when given, restricts scoring to that subset BEFORE
    ranking/truncating to `top_k` — so a chunk that only ranks within, say,
    the top few of one document's own ~30 chunks (but far outside the
    corpus-wide top `top_k`) still surfaces when the caller already knows
    it only cares about that document (see hybrid_search_service.py's
    scoped-mode use)."""
    if index.bm25 is None or not index.chunk_ids:
        return []
    scores = index.bm25.get_scores(tokenize(query))
    pairs = zip(index.chunk_ids, scores)
    if candidate_ids is not None:
        pairs = (p for p in pairs if p[0] in candidate_ids)
    ranked = sorted(pairs, key=lambda pair: pair[1], reverse=True)
    return [(cid, float(score)) for cid, score in ranked[:top_k] if score > 0]
