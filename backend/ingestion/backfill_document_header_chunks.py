"""
One-off backfill: add the "document_header" chunk (process owner, purpose,
scope, IATF clauses) for every document version that was indexed before
`app.services.chunking_service.document_header_chunk` existed.

These fields were always extracted and stored on document_versions, but
never turned into a retrievable chunk — so the model had no citable passage
to answer "who is the process owner" / "what is the scope" from, and
correctly (per its own instructions) said it couldn't find them. See
chunking_service.document_header_chunk's docstring for the evaluation
finding that surfaced this.

Reads straight from Postgres (no re-extraction, no vision-LLM calls): one
embedding call per document version missing the chunk, then an incremental
FAISS add — the same pattern app.services.indexer_service uses for a fresh
ingest, just for this one chunk type.

Safe to run more than once: a version that already has a document_header
chunk is skipped.

Run from backend/: python -m ingestion.backfill_document_header_chunks
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv

load_dotenv()

from sqlalchemy import select

from app.models import db_models as m
from app.db import get_session
from app.services.chunking_service import document_header_chunk
from app.services.embeddings_service import embed_texts
from app.services.vector_store_service import add_vectors, load_index, save_index

if __name__ == "__main__":
    session = get_session()
    try:
        versions = session.scalars(select(m.DocumentVersion)).all()
        have_header = set(
            session.scalars(
                select(m.DocumentChunk.document_version_id).where(
                    m.DocumentChunk.chunk_type == "document_header"
                )
            ).all()
        )

        to_add = []
        for version in versions:
            if version.id in have_header:
                continue
            chunk = document_header_chunk(version)
            if chunk is not None:
                to_add.append((version, chunk))

        if not to_add:
            print("Every document version already has a document_header chunk — nothing to do.")
            sys.exit(0)

        vectors = embed_texts([c.text for _, c in to_add])

        rows = []
        for (version, chunk), vector in zip(to_add, vectors):
            row = m.DocumentChunk(
                document_version_id=version.id,
                chunk_type=chunk.chunk_type,
                ref_step_number=chunk.ref_step_number,
                page_number=chunk.page_number,
                text=chunk.text,
                embedding=vector,
            )
            session.add(row)
            rows.append(row)
        session.commit()

        index = load_index()
        if index is None:
            print("No FAISS index file found — run ingestion.rebuild_index first, then re-run this.")
            sys.exit(1)
        add_vectors(index, [r.id for r in rows], vectors)
        save_index(index)

        print(f"Added {len(rows)} document_header chunk(s) for: "
              f"{', '.join(v.document.code for v, _ in to_add)}")
    finally:
        session.close()
