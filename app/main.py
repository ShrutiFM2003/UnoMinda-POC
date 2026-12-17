"""
Minimal FastAPI backend for the extraction PoC: upload an SOP PDF, run it
through Azure OpenAI (app.extraction), validate against the internal
schema (app.schema), then store it (PostgreSQL structured tables + FAISS
embeddings for semantic search). This stands in for the "Document API" /
"Doc Type Detection Agent" box in the Approach Note's architecture diagram
(section 4, Figure 1) — just the single-document-type path for now.

Extraction itself runs on a bounded background thread pool
(app.ingestion_worker), not on the request thread — see IngestionJob /
GET /api/jobs/{id} for how a caller polls for the result.
"""

import shutil
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy import select

from app import db_models as m
from app.catalog import write_catalog
from app.chat import HistoryTurn, answer_question
from app.db import create_all, get_session
from app.ingestion_worker import submit_ingestion_job
from app.llm_config import get_settings
from app.vector_store import load_index, remove_vectors, save_index

load_dotenv()

ROOT = Path(__file__).resolve().parent.parent
UPLOAD_DIR = ROOT / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

app = FastAPI(title="SOP Assistant - Extraction PoC")


@app.on_event("startup")
def on_startup():
    create_all()
    get_settings()  # fail fast at startup if Azure OpenAI isn't configured
    session = get_session()
    try:
        write_catalog(session)  # keep the catalog file in sync even after a manual DB edit
    finally:
        session.close()


@app.get("/")
def index():
    return FileResponse(
        Path(__file__).parent / "static" / "index.html",
        headers={"Cache-Control": "no-store"},
    )


@app.post("/api/documents/upload")
async def upload_document(file: UploadFile = File(...)):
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


def _job_result(session, version: m.DocumentVersion) -> dict:
    return {
        "document": {"code": version.document.code, "title": version.document.title},
        "revision": version.revision_number,
        "document_version_id": version.id,
        "step_count": len(version.workflow.steps) if version.workflow else 0,
        "transition_count": len(version.workflow.transitions) if version.workflow else 0,
        "chunk_count": len(version.chunks),
    }


@app.get("/api/jobs/{job_id}")
def job_status(job_id: int):
    session = get_session()
    try:
        job = session.get(m.IngestionJob, job_id)
        if job is None:
            raise HTTPException(404, "Job not found")

        result = None
        if job.status == "completed" and job.document_version_id is not None:
            version = session.get(m.DocumentVersion, job.document_version_id)
            if version is not None:
                result = _job_result(session, version)

        return {
            "id": job.id,
            "filename": job.filename,
            "status": job.status,
            "error": job.error_message,
            "result": result,
        }
    finally:
        session.close()


@app.get("/api/documents")
def list_documents():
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


@app.delete("/api/documents/{document_code}")
def delete_document(document_code: str):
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

    for filename in source_files:
        path = UPLOAD_DIR / filename
        if path.is_file():
            path.unlink()

    return {"deleted": document_code, "chunks_removed": len(chunk_ids)}


@app.post("/api/documents/{document_code}/{revision_number}/reprocess")
def reprocess_document(document_code: str, revision_number: str):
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


class ChatHistoryTurn(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    question: str
    history: list[ChatHistoryTurn] = []


@app.post("/api/chat")
async def chat(request: ChatRequest):
    try:
        history = [HistoryTurn(role=t.role, content=t.content) for t in request.history]
        result = answer_question(request.question, history)
    except Exception as e:
        raise HTTPException(502, f"Chat failed: {e}") from e

    # Collapse the (possibly many) retrieved chunks down to one entry per
    # source document — a citation should name which SOP backed the answer,
    # not list every chunk pulled from it. Keep the page of the
    # highest-scoring chunk so the frontend can link straight to it.
    documents: dict[tuple[str, str], dict] = {}
    for s in result.sources:
        key = (s.document_code, s.revision_number)
        doc = documents.setdefault(
            key,
            {
                "document_code": s.document_code,
                "revision_number": s.revision_number,
                "chunk_count": 0,
                "top_score": s.score,
                "top_page": s.page_number,
            },
        )
        doc["chunk_count"] += 1
        if s.score >= doc["top_score"]:
            doc["top_score"] = s.score
            doc["top_page"] = s.page_number

    return {
        "answer": result.answer,
        "sources": sorted(documents.values(), key=lambda d: -d["top_score"]),
    }


@app.get("/api/documents/{document_code}/{revision_number}/pdf")
def document_pdf(document_code: str, revision_number: str):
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
