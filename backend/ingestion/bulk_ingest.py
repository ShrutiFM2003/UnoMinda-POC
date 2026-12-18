"""
Bulk-load a folder of SOP PDFs through the real extraction pipeline — the
same extract_sop -> load_extraction -> index_document_version path
/api/documents/upload uses, not hand-built schema objects. This is the
practical way to load the first batch of documents toward "100" without
going through the UI one at a time.

Skips a file whose name already matches a stored document_version (cheap,
filename-based de-dup, so re-running the script over a growing folder is
safe); pass --reingest to force re-extraction anyway. Continues past a
per-file failure and prints a pass/fail summary at the end.

Run from backend/: python -m ingestion.bulk_ingest <folder>
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv

load_dotenv()

from sqlalchemy import select

from app.models import db_models as m
from app.db import create_all, get_session
from app.services.extraction_service import extract_sop
from app.services.indexer_service import index_document_version
from app.services.loader_service import load_extraction


def _already_ingested(session, pdf_path: Path) -> bool:
    return (
        session.scalar(
            select(m.DocumentVersion).where(m.DocumentVersion.source_file == pdf_path.name)
        )
        is not None
    )


def ingest_folder(folder: Path, skip_existing: bool = True) -> None:
    create_all()
    pdf_paths = sorted(folder.glob("*.pdf"))
    if not pdf_paths:
        print(f"No PDFs found in {folder}")
        return

    succeeded: list[str] = []
    skipped: list[str] = []
    failed: list[tuple[str, str]] = []

    for pdf_path in pdf_paths:
        session = get_session()
        try:
            if skip_existing and _already_ingested(session, pdf_path):
                skipped.append(pdf_path.name)
                print(f"SKIP  {pdf_path.name} (already ingested)")
                continue

            print(f"...   {pdf_path.name}")
            extraction = extract_sop(pdf_path)
            result = load_extraction(session, extraction)
            chunk_count = index_document_version(
                session, result.version, extraction, result.removed_chunk_ids
            )
            print(
                f"OK    {pdf_path.name} -> {extraction.document.code} "
                f"rev{result.version.revision_number} ({chunk_count} chunks)"
            )
            succeeded.append(pdf_path.name)
        except Exception as e:
            print(f"FAIL  {pdf_path.name}: {e}")
            failed.append((pdf_path.name, str(e)))
        finally:
            session.close()

    print()
    print(f"Done: {len(succeeded)} ingested, {len(skipped)} skipped, {len(failed)} failed")
    for name, err in failed:
        print(f"  - {name}: {err}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Folder of PDFs to ingest")
    parser.add_argument(
        "--reingest",
        action="store_true",
        help="Re-run extraction even for a filename already stored (replaces that revision)",
    )
    args = parser.parse_args()
    ingest_folder(args.folder, skip_existing=not args.reingest)
