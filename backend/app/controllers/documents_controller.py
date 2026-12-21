"""Request handling for the document-library endpoints (upload, list,
delete, reprocess, raw PDF) — called by routes/documents.py. Owns the
session lifecycle and shapes responses; the actual extraction/indexing work
lives in app.services.
"""

import shutil

from fastapi import HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import select

from app.models import db_models as m
from app.db import get_session
from app.paths import UPLOAD_DIR
from app.services import bm25_store_service
from app.services.catalog_service import write_catalog
from app.services.ingestion_worker_service import submit_ingestion_job
from app.services.vector_store_service import load_index, remove_vectors, save_index


async def upload_document(file: UploadFile) -> dict:
    if file.content_type != "application/pdf":
        raise HTTPException(400, "Only PDF uploads are supported")

    dest = UPLOAD_DIR / file.filename
    with dest.open("wb") as f:
        shutil.copyfileobj(file.file, f)

    session = get_session()
    try:
        job = m.IngestionJob(filename=file.filename, status="pending")
        session.add(job)
        session.commit()
        job_id = job.id
    finally:
        session.close()

    submit_ingestion_job(job_id, dest)
    return {"job_id": job_id, "status": "pending"}


def list_documents() -> dict:
    """Every ingested document (with every revision it has) for the library
    view, plus any upload still in flight (or failed before a document even
    existed) so that's visible too."""
    session = get_session()
    try:
        documents = session.scalars(select(m.Document)).all()
        doc_payload = []
        for doc in documents:
            versions = sorted(doc.versions, key=lambda v: v.created_at, reverse=True)
            version_payload = []
            for v in versions:
                job = session.scalar(
                    select(m.IngestionJob)
                    .where(m.IngestionJob.document_version_id == v.id)
                    .order_by(m.IngestionJob.created_at.desc())
                )
                version_payload.append(
                    {
                        "revision_number": v.revision_number,
                        "revision_date": v.revision_date,
                        "source_file": v.source_file,
                        "created_at": v.created_at.isoformat(),
                        "chunk_count": len(v.chunks),
                        # A version loaded outside the API (e.g. the one-off
                        # ingestion scripts) has no job — treat it as settled.
                        "status": job.status if job else "completed",
                        "purpose": v.purpose,
                        "scope": v.scope,
                        "process_owner": v.process_owner,
                        "iatf_clauses": v.iatf_clauses,
                        "summary": v.summary,
                        "key_points": v.key_points,
                    }
                )
            doc_payload.append({"code": doc.code, "title": doc.title, "versions": version_payload})

        # A failed/orphaned job against a filename that has since been
        # ingested successfully (e.g. a retry after a bug fix) is stale —
        # the file is already in the library above, so showing its old
        # failure too is just clutter, and it would only grow over time as
        # documents get retried. Filter those out by filename.
        ingested_filenames = {v.source_file for doc in documents for v in doc.versions}
        active_jobs = session.scalars(
            select(m.IngestionJob)
            .where(
                m.IngestionJob.document_version_id.is_(None),
                m.IngestionJob.status.in_(["pending", "processing", "failed"]),
            )
            .order_by(m.IngestionJob.created_at.desc())
            .limit(50)
        ).all()
        jobs_payload = [
            {
                "id": j.id,
                "filename": j.filename,
                "status": j.status,
                "error": j.error_message,
                "created_at": j.created_at.isoformat(),
            }
            for j in active_jobs
            if j.filename not in ingested_filenames
        ]

        return {"documents": doc_payload, "jobs": jobs_payload}
    finally:
        session.close()


def delete_document(document_code: str) -> dict:
    session = get_session()
    try:
        document = session.scalar(select(m.Document).where(m.Document.code == document_code))
        if document is None:
            raise HTTPException(404, "Document not found")

        chunk_ids = [c.id for v in document.versions for c in v.chunks]
        source_files = {v.source_file for v in document.versions}

        session.delete(document)
        session.commit()
        write_catalog(session)
    finally:
        session.close()

    index = load_index()
    if index is not None and chunk_ids:
        remove_vectors(index, chunk_ids)
        save_index(index)

    if chunk_ids:
        bm25_session = get_session()
        try:
            bm25_store_service.rebuild_and_save(bm25_session)
        finally:
            bm25_session.close()

    for filename in source_files:
        path = UPLOAD_DIR / filename
        if path.is_file():
            path.unlink()

    return {"deleted": document_code, "chunks_removed": len(chunk_ids)}


def reprocess_document(document_code: str, revision_number: str) -> dict:
    """Re-run extraction + indexing against the already-stored PDF (e.g.
    after a prompt/schema change) — same pipeline, same job-polling path as
    a fresh upload."""
    session = get_session()
    try:
        version = (
            session.query(m.DocumentVersion)
            .join(m.Document)
            .filter(
                m.Document.code == document_code,
                m.DocumentVersion.revision_number == revision_number,
            )
            .first()
        )
        if version is None:
            raise HTTPException(404, "Document revision not found")
        source_file = version.source_file
        path = UPLOAD_DIR / source_file
        if not path.is_file():
            raise HTTPException(404, "Source PDF is no longer available on disk")

        job = m.IngestionJob(filename=source_file, status="pending")
        session.add(job)
        session.commit()
        job_id = job.id
    finally:
        session.close()

    submit_ingestion_job(job_id, path)
    return {"job_id": job_id, "status": "pending"}


def document_pdf(document_code: str, revision_number: str) -> FileResponse:
    session = get_session()
    try:
        version = (
            session.query(m.DocumentVersion)
            .join(m.Document)
            .filter(
                m.Document.code == document_code,
                m.DocumentVersion.revision_number == revision_number,
            )
            .first()
        )
        if version is None:
            raise HTTPException(404, "Document revision not found")
        path = UPLOAD_DIR / version.source_file
        if not path.is_file():
            raise HTTPException(404, "Source PDF is no longer available")
        return FileResponse(path, media_type="application/pdf")
    finally:
        session.close()
