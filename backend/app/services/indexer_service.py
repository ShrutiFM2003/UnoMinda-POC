"""
Index a stored document version for semantic search: build chunks, store
them in Postgres (document_chunks), embed only those new chunks, and update
the FAISS index incrementally (add the new vectors, remove any vectors that
belonged to a replaced revision) — never a full rebuild of the whole corpus.
"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import db_models as m
from app.services import bm25_store_service
from app.services.chunking_service import build_chunks
from app.services.embeddings_service import embed_texts
from app.models.schema import SopExtraction
from app.services.vector_store_service import add_vectors, build_index, load_index, remove_vectors, save_index


def index_document_version(
    session: Session,
    version: m.DocumentVersion,
    extraction: SopExtraction,
    removed_chunk_ids: list[int] | None = None,
) -> int:
    """Chunk + embed one freshly-stored document version, then update the
    FAISS index in place: remove `removed_chunk_ids` (a replaced revision's
    old chunks, if any) and add only this version's new vectors. Returns the
    number of chunks created for this version."""

    chunks = build_chunks(extraction)
    texts = [c.text for c in chunks]
    vectors = embed_texts(texts)

    rows = []
    for c, vector in zip(chunks, vectors):
        row = m.DocumentChunk(
            document_version_id=version.id,
            chunk_type=c.chunk_type,
            ref_step_number=c.ref_step_number,
            page_number=c.page_number,
            text=c.text,
            embedding=vector,
        )
        session.add(row)
        rows.append(row)
    session.commit()

    index = load_index()
    if index is None:
        # No index file on disk — bootstrap from every stored embedding
        # (not just this version's), so chunks from earlier documents
        # already in Postgres aren't silently dropped. Still zero
        # embedding-API calls: every row already has its vector stored.
        existing = session.scalars(
            select(m.DocumentChunk).where(m.DocumentChunk.embedding.is_not(None))
        ).all()
        index = build_index([c.id for c in existing], [c.embedding for c in existing])
    else:
        if removed_chunk_ids:
            remove_vectors(index, removed_chunk_ids)
        add_vectors(index, [r.id for r in rows], vectors)
    save_index(index)

    # Keyword (BM25) index has no incremental add/remove API — a full
    # rebuild from Postgres is the simplest way to keep it from drifting
    # out of sync with document_chunks; see bm25_store_service.py.
    bm25_store_service.rebuild_and_save(session)

    return len(chunks)
