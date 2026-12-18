"""
Rebuild vector_store/chunks.faiss from the embeddings already stored in
Postgres (document_chunks.embedding) — zero calls to the embeddings API.

Use this to recover if the .faiss file is ever lost or corrupted, or to
repair it if it's ever suspected to have drifted from document_chunks
(e.g. ids present in one but not the other).

Run from backend/: python -m ingestion.rebuild_index
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv

load_dotenv()

from sqlalchemy import select

from app.models import db_models as m
from app.db import get_session
from app.services.vector_store_service import build_index, save_index

if __name__ == "__main__":
    session = get_session()
    try:
        chunks = session.scalars(
            select(m.DocumentChunk).where(m.DocumentChunk.embedding.is_not(None))
        ).all()
        missing = session.scalars(
            select(m.DocumentChunk.id).where(m.DocumentChunk.embedding.is_(None))
        ).all()
    finally:
        session.close()

    if not chunks:
        print("No chunks with a stored embedding found — nothing to rebuild.")
        sys.exit(1)

    index = build_index([c.id for c in chunks], [c.embedding for c in chunks])
    save_index(index)

    print(f"Rebuilt vector_store/chunks.faiss from {len(chunks)} stored embeddings.")
    if missing:
        print(
            f"Warning: {len(missing)} chunk(s) have no stored embedding and were "
            f"left out of the index: ids {missing}"
        )
