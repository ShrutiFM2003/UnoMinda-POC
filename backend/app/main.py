"""FastAPI app for the extraction PoC: upload an SOP PDF, run it through
Azure OpenAI (app.services.extraction_service), validate against the
internal schema (app.models.schema), then store it (PostgreSQL structured
tables + FAISS embeddings for semantic search). This stands in for the
"Document API" / "Doc Type Detection Agent" box in the Approach Note's
architecture diagram (section 4, Figure 1) — just the single-document-type
path for now.

Routing only lives here: each resource's endpoints are an APIRouter under
app.routes, which delegate to app.controllers for request handling, which
in turn call into app.services for the actual business logic.

Extraction itself runs on a bounded background thread pool
(app.services.ingestion_worker_service), not on the request thread — see
IngestionJob / GET /api/jobs/{id} for how a caller polls for the result.
"""

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import FileResponse

from app.db import create_all, get_session
from app.llm_config import get_settings
from app.paths import FRONTEND_DIR
from app.routes import chat, documents, jobs
from app.services.catalog_service import write_catalog

load_dotenv()

app = FastAPI(title="SOP Assistant - Extraction PoC")

app.include_router(documents.router)
app.include_router(jobs.router)
app.include_router(chat.router)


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
        FRONTEND_DIR / "index.html",
        headers={"Cache-Control": "no-store"},
    )
