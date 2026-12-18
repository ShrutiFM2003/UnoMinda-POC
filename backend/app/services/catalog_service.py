"""
Markdown catalog of every ingested document (code, title, summary, key
points) — a human-readable artifact at data/vector_store/document_catalog.md,
and the text sent as extra context with every chat question
(app.services.chat_service) so
the model always has a one-shot overview of what's in the library, even
before retrieval narrows anything down to specific chunks.

Regenerated on every ingest/delete (see app.ingestion_worker, app.main) —
never hand-edited.
"""

from __future__ import annotations

from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import db_models as m

CATALOG_PATH = (
    Path(__file__).resolve().parent.parent.parent.parent / "data" / "vector_store" / "document_catalog.md"
)


def _tables_present(latest: m.DocumentVersion, doc: m.Document) -> list[str]:
    """Which table/reference sections this revision actually has, derived
    from the child rows already extracted and persisted for it — no re-
    extraction needed, since each of these corresponds to a table type the
    vision LLM already classifies pages into (reference tables, risk
    matrices, glossary, revision history, customer requirements)."""
    tables = []
    if latest.document_references:
        tables.append("reference table")
    if latest.risks or latest.opportunities:
        tables.append("risk/opportunity matrix")
    if latest.terms:
        tables.append("glossary")
    if doc.revision_history:
        tables.append("revision history")
    if latest.customer_requirements:
        tables.append("customer requirements")
    return tables


def _headings(latest: m.DocumentVersion) -> list[str]:
    seen: set[str] = set()
    headings = []
    for h in latest.page_headings:
        if h.text not in seen:
            seen.add(h.text)
            headings.append(h.text)
    return headings


def build_catalog_markdown(session: Session) -> str:
    """Just the per-document sections — no top-level title, since this is
    also inserted inline into the chat prompt (app.chat), which prefixes
    its own 'Available documents:' heading. `write_catalog` below adds a
    title when writing the standalone file."""
    documents = session.scalars(select(m.Document)).all()
    if not documents:
        return "_No documents indexed yet._"

    sections = []
    for doc in sorted(documents, key=lambda d: d.code):
        if not doc.versions:
            continue
        latest = max(doc.versions, key=lambda v: v.created_at)

        lines = [f"## {doc.code} — {doc.title} (rev{latest.revision_number})"]
        lines.append(f"**Purpose:** {latest.purpose or '_Not extracted_'}")
        tables = _tables_present(latest, doc)
        lines.append(f"**Tables present:** {', '.join(tables) if tables else 'None'}")
        headings = _headings(latest)
        lines.append(f"**Headings:** {'; '.join(headings) if headings else 'None'}")
        lines.append("")
        lines.append(latest.summary or "_No summary extracted for this revision._")
        if latest.key_points:
            lines.append("")
            lines.extend(f"- {point}" for point in latest.key_points)
        sections.append("\n".join(lines))

    return "\n\n".join(sections)


def write_catalog(session: Session) -> None:
    CATALOG_PATH.parent.mkdir(exist_ok=True)
    CATALOG_PATH.write_text(
        "# Document Catalog\n\n" + build_catalog_markdown(session), encoding="utf-8"
    )
