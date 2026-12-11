"""
Index a stored document version for semantic search: build chunks, store
them in Postgres (document_chunks), embed them, and rebuild the FAISS index
from the full document_chunks table.
"""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import db_models as m
from app.chunking import build_chunks
from app.embeddings import embed_texts
from app.schema import SopExtraction
from app.vector_store import build_index, save_index


def index_document_version(
    session: Session,
    version: m.DocumentVersion,
    extraction: SopExtraction,
) -> int:
    """Chunk + embed one freshly-stored document version, then rebuild the
    whole FAISS index from every chunk in Postgres. Returns the number of
    chunks created for this version."""

    chunks = build_chunks(extraction)
    for c in chunks:
        session.add(
            m.DocumentChunk(
                document_version_id=version.id,
                chunk_type=c.chunk_type,
                ref_step_number=c.ref_step_number,
                page_number=c.page_number,
                text=c.text,
            )
        )
    session.commit()

    all_chunks = session.scalars(select(m.DocumentChunk)).all()
    vectors = embed_texts([c.text for c in all_chunks])
    index = build_index([c.id for c in all_chunks], vectors)
    save_index(index)

    return len(chunks)
