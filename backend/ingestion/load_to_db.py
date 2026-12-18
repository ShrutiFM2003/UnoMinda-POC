"""
Load the hand-built SOP-0719 extraction (extract_sop0719.py) into PostgreSQL
and index it for semantic search.

Run from backend/: python -m ingestion.load_to_db
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv

load_dotenv()

from app.db import create_all, get_session
from app.services.indexer_service import index_document_version
from app.services.loader_service import load_extraction
from ingestion.extract_sop0719 import extraction

if __name__ == "__main__":
    create_all()
    session = get_session()
    try:
        result = load_extraction(session, extraction)
        chunk_count = index_document_version(
            session, result.version, extraction, result.removed_chunk_ids
        )
        print(
            f"Loaded {extraction.document.code} rev{result.version.revision_number} "
            f"(document_version.id={result.version.id}), indexed {chunk_count} chunks"
        )
    finally:
        session.close()
