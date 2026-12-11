"""
Minimal FastAPI backend for the extraction PoC: upload an SOP PDF, run it
through Azure OpenAI (app.extraction), validate against the internal
schema (app.schema), then store it (PostgreSQL structured tables + FAISS
embeddings for semantic search). This stands in for the "Document API" /
"Doc Type Detection Agent" box in the Approach Note's architecture diagram
(section 4, Figure 1) — just the single-document-type path for now.
"""

import shutil
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app import db_models as m
from app.chat import HistoryTurn, answer_question
from app.db import create_all, get_session
from app.extraction import extract_sop
from app.indexer import index_document_version
from app.llm_config import get_settings
from app.loader import load_extraction

load_dotenv()

ROOT = Path(__file__).resolve().parent.parent
UPLOAD_DIR = ROOT / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

app = FastAPI(title="SOP Assistant - Extraction PoC")


@app.on_event("startup")
def on_startup():
    create_all()
    get_settings()  # fail fast at startup if Azure OpenAI isn't configured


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

    try:
        extraction = extract_sop(dest)
    except Exception as e:
        raise HTTPException(502, f"Extraction failed: {e}") from e

    session = get_session()
    try:
        version = load_extraction(session, extraction)
        chunk_count = index_document_version(session, version, extraction)
    finally:
        session.close()

    return {
        "document": extraction.document.model_dump(),
        "revision": extraction.document_version.revision_number,
        "document_version_id": version.id,
        "step_count": len(extraction.workflow_steps),
        "transition_count": len(extraction.workflow_transitions),
        "chunk_count": chunk_count,
    }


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
