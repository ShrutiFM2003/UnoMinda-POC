"""
One-off backfill for the SLA/escalation-matrix gap found via the evaluation
run: the vision LLM classified certain pages as the `sla_matrix` page type
but the extraction schema had nowhere to put their row content, so it was
silently dropped — and on SOP-0705 specifically, three flow-page steps
(18/19/20) also lost an inline SLA annotation printed next to their own
activity text. See app.models.schema.SlaMatrixEntry's docstring and
app.services.extraction_service.EXTRACTION_PROMPT's new SLA bullets for the
schema/prompt fix that stops this for future ingests.

This script supplies the missing data for the documents already ingested,
hand-verified against each source PDF page with PyMuPDF (quoted inline below
with its page number) rather than re-run through the vision LLM — cheap,
exact, and traceable to the same source-of-truth the pipeline itself would
have read. Safe to run more than once: each insert is guarded by a check for
existing rows.

Run from backend/: python -m ingestion.backfill_sla_matrix
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv

load_dotenv()

from sqlalchemy import select

from app.models import db_models as m
from app.models.schema import SlaEscalationStep, SlaMatrixEntry, SourceRegion
from app.db import get_session
from app.services.chunking_service import sla_matrix_chunk
from app.services.embeddings_service import embed_texts
from app.services.vector_store_service import add_vectors, load_index, remove_vectors, save_index

# --- SLA & Escalation Matrix tables -----------------------------------
# (document_code, page_number, rows). Each row: activity, responsible_role,
# initial_sla, [(escalation_role, escalation_sla), ...] in printed order.

SLA_MATRIX_TABLES = {
    "SOP-0705": (
        10,  # "SLA & Escalation Matrix - Component Development"
        [
            ("Active component shortage(e-component)", "CD-Head", "6 Months before Target delivery date",
             [("Product Development Head", "4 Months before Target delivery date"),
              ("Business Head", "2 Months before Target delivery date"),
              ("CEO", None)]),
            ("Passive component shortage(e-component)", "CD-Head", "3 Months before Target delivery date",
             [("Product Development Head", "2 Months before Target delivery date"),
              ("Business Head", "1 Months before Target delivery date"),
              ("CEO", None)]),
            ("Imported parts other than electronics", "CD-Head", "4 Months before Target delivery date",
             [("Product Development Head", "3 Months before Target delivery date"),
              ("Business Head", "2 Months before Target delivery date"),
              ("CEO", None)]),
            ("Local parts", "CD-Head", "15 days before Target delivery date",
             [("Product Development Head", "7 days before Target delivery date"),
              ("Business Head", None)]),
        ],
    ),
    "SOP-0710": (
        9,  # Sr.No | Activity | Responsible Dept (Role) | SLA-Time Line | Escalation-1st level | SLA-days | Escalation-2nd Level
        [
            ("Supplier Identification for selection", "Business Materials Head", "10",
             [("Business Head", "2"), ("CEO", None)]),
            ("Supplier Approval - Assessment Process", "Business Materials Head", "7",
             [("Business Head", "5"), ("CEO", None)]),
            ("Vendor Code Approval & Creation", "Category Head", "2",
             [("Head Group Materials", "1"), ("CPO", None)]),
        ],
    ),
    "SOP-0711": (
        6,  # Sr.No | Activity | Responsible Dept (Role) | SLA-Lead Time | Escalation-1st level | SLA-days | Escalation-2nd Level
        [
            ("Annual capacity planning (projection receipt & analysis)", "Business Materials",
             "Within 7 working days of budget release",
             [("Business Materials Head", "+2 days"), ("Business Head", None)]),
            ("Sharing projections with suppliers", "Business Materials", "Within 3 working days",
             [("Business Materials Head", "+2 days"), ("Business Head", None)]),
            ("Supplier capacity confirmation", "Business Materials", "Within 7 working days",
             [("Business Materials Head", "+3 days"), ("Business Head", None)]),
            ("Capacity validation", "PPC", "Monthly / Quarterly",
             [("Business Materials Head", "+5 days"), ("Business Head", None)]),
            ("Gap analysis & capacity enhancement discussion", "Business Materials",
             "Within 7 days of gap identification",
             [("Business Materials Head", "+3 days"), ("Business Head", None)]),
        ],
    ),
}

# --- Inline per-step SLA annotations missed on SOP-0705's flow pages ---
# (document_code, step_number) -> sentence to append to that step's
# existing description. Printed right next to the step's own box on
# pages 1-2 of the source PDF; confirmed absent from both the step's
# stored description and every side note for this document version.
SOP_0705_STEP_SLA_NOTES = {
    18: "SLA for raising RFQ to Supplier after receiving Drg. - within 3 Days",
    19: "SLA for receipt of Supplier Quotation - Max. 2 Weeks after raising RFQ",
    20: "SLA for Negotiation - 3 days, after quotation receiving date",
}


def _build_entries(document_version_id: int, page: int, rows) -> list[tuple[m.SlaMatrixEntry, SlaMatrixEntry]]:
    pairs = []
    for activity, responsible_role, initial_sla, escalation in rows:
        pydantic_entry = SlaMatrixEntry(
            activity=activity,
            responsible_role=responsible_role,
            initial_sla=initial_sla,
            escalation_steps=[SlaEscalationStep(role=r, sla=s) for r, s in escalation],
            source=SourceRegion(page_number=page),
        )
        db_row = m.SlaMatrixEntry(
            document_version_id=document_version_id,
            activity=activity,
            responsible_role=responsible_role,
            initial_sla=initial_sla,
            escalation_steps=[{"role": r, "sla": s} for r, s in escalation],
            page_number=page,
        )
        pairs.append((db_row, pydantic_entry))
    return pairs


def _backfill_sla_tables(session) -> list[m.DocumentChunk]:
    new_chunk_rows = []
    for code, (page, rows) in SLA_MATRIX_TABLES.items():
        document = session.scalar(select(m.Document).where(m.Document.code == code))
        if document is None:
            print(f"  skip {code}: not ingested")
            continue
        version = max(document.versions, key=lambda v: v.created_at)
        if version.sla_matrix_entries:
            print(f"  skip {code}: already has {len(version.sla_matrix_entries)} sla_matrix_entries")
            continue

        texts = []
        for db_row, pydantic_entry in _build_entries(version.id, page, rows):
            session.add(db_row)
            texts.append(sla_matrix_chunk(pydantic_entry))
        session.flush()

        vectors = embed_texts([c.text for c in texts])
        for chunk, vector in zip(texts, vectors):
            row = m.DocumentChunk(
                document_version_id=version.id,
                chunk_type=chunk.chunk_type,
                ref_step_number=chunk.ref_step_number,
                page_number=chunk.page_number,
                text=chunk.text,
                embedding=vector,
            )
            session.add(row)
            new_chunk_rows.append(row)
        session.commit()
        print(f"  {code}: added {len(rows)} sla_matrix_entries (p.{page})")
    return new_chunk_rows


def _backfill_step_notes(session) -> tuple[list[int], list[m.DocumentChunk]]:
    document = session.scalar(select(m.Document).where(m.Document.code == "SOP-0705"))
    if document is None:
        print("  skip SOP-0705 step notes: not ingested")
        return [], []
    version = max(document.versions, key=lambda v: v.created_at)

    removed_ids = []
    touched_chunks = []
    for step in version.workflow.steps:
        note = SOP_0705_STEP_SLA_NOTES.get(step.step_number)
        if note is None:
            continue
        existing_texts = {d.text for d in step.descriptions}
        if note in existing_texts:
            continue  # already backfilled

        chunk = next(
            (c for c in version.chunks if c.chunk_type == "step" and c.ref_step_number == step.step_number),
            None,
        )
        if chunk is None:
            print(f"  skip step {step.step_number}: no stored chunk to update")
            continue

        session.add(m.StepDescription(step_id=step.id, text=note, position=len(step.descriptions)))
        lines = chunk.text.split("\n")
        lines = [f"{line} {note}" if line.startswith("Description: ") else line for line in lines]
        chunk.text = "\n".join(lines)
        removed_ids.append(chunk.id)
        touched_chunks.append(chunk)

    session.flush()

    if not touched_chunks:
        return [], []

    vectors = embed_texts([c.text for c in touched_chunks])
    for chunk, vector in zip(touched_chunks, vectors):
        chunk.embedding = vector
    session.commit()
    print(f"  SOP-0705: backfilled SLA note into {len(touched_chunks)} step description(s)")
    return removed_ids, touched_chunks


if __name__ == "__main__":
    session = get_session()
    try:
        print("SLA matrix tables:")
        new_rows = _backfill_sla_tables(session)

        print("Inline step SLA notes:")
        removed_ids, updated_rows = _backfill_step_notes(session)

        if not new_rows and not updated_rows:
            print("Nothing to do — already backfilled.")
            sys.exit(0)

        index = load_index()
        if index is None:
            print("No FAISS index file found — run ingestion.rebuild_index first, then re-run this.")
            sys.exit(1)

        if removed_ids:
            remove_vectors(index, removed_ids)
            add_vectors(index, [c.id for c in updated_rows], [c.embedding for c in updated_rows])
        if new_rows:
            add_vectors(index, [c.id for c in new_rows], [c.embedding for c in new_rows])
        save_index(index)
        print(f"FAISS index updated: +{len(new_rows)} new vector(s), {len(updated_rows)} replaced in place.")
    finally:
        session.close()
