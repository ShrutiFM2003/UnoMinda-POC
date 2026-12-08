"""
Minimal FastAPI backend for the extraction PoC: upload an SOP PDF, run it
through Gemini (app.gemini_extraction), validate against the internal
schema (app.schema), and return the result plus anything flagged for
human review. This stands in for the "Document API" / "Doc Type
Detection Agent" box in the Approach Note's architecture diagram
(section 4, Figure 1) — just the single-document-type path for now.
"""

import os
import shutil
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse

from app.gemini_extraction import extract_sop
from app.schema import SopExtraction

load_dotenv()

ROOT = Path(__file__).resolve().parent.parent
UPLOAD_DIR = ROOT / "uploads"
EXTRACTED_DIR = ROOT / "ingestion" / "extracted"
UPLOAD_DIR.mkdir(exist_ok=True)
EXTRACTED_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="SOP Assistant - Extraction PoC")


@app.get("/")
def index():
    return FileResponse(Path(__file__).parent / "static" / "index.html")


def _collect_flags(extraction: SopExtraction) -> list[dict]:
    flags = []
    for s in extraction.workflow_steps:
        if s.needs_review:
            flags.append({
                "kind": "workflow_step",
                "id": s.step_number if s.step_number is not None else (s.connector_label or s.step_type),
                "note": s.review_notes,
            })
    for t in extraction.workflow_transitions:
        if t.needs_review:
            flags.append({"kind": "transition", "id": f"{t.from_step} -> {t.to_step}", "note": t.review_notes})
    for d in extraction.document_references:
        if d.needs_review:
            flags.append({"kind": "document_reference", "id": d.form_code, "note": d.review_notes})
    for c in extraction.customer_requirements:
        if c.needs_review:
            flags.append({"kind": "customer_requirement", "id": c.customer, "note": c.review_notes})
    for n in extraction.side_notes:
        flags.append({"kind": "side_note", "id": n.text[:60], "note": n.review_notes})
    return flags


@app.post("/api/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(400, "Only PDF uploads are supported")

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise HTTPException(500, "GEMINI_API_KEY is not configured on the server")

    dest = UPLOAD_DIR / file.filename
    with dest.open("wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        extraction = extract_sop(dest, api_key=api_key)
    except Exception as e:
        raise HTTPException(502, f"Extraction failed: {e}") from e

    out_path = EXTRACTED_DIR / f"{extraction.document.code}_rev{extraction.document_version.revision_number}.json"
    out_path.write_text(extraction.model_dump_json(indent=2))

    flags = _collect_flags(extraction)

    return {
        "document": extraction.document.model_dump(),
        "revision": extraction.document_version.revision_number,
        "step_count": len(extraction.workflow_steps),
        "transition_count": len(extraction.workflow_transitions),
        "needs_review_count": len(flags),
        "needs_review": flags,
        "saved_to": str(out_path.relative_to(ROOT)),
    }
