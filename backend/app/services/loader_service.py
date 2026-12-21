"""
Persist a validated `SopExtraction` (app.schema) into the relational tables
(app.db_models) — Approach Note section 4.1 step 8 "Store".

Re-loading the same document code + revision_number replaces that revision's
records, so ingestion can be re-run safely (e.g. after a page is re-extracted).
"""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import db_models as m
from app.models.schema import SopExtraction


@dataclass
class LoadResult:
    version: m.DocumentVersion
    # Chunk ids that belonged to a revision just replaced by this load (empty
    # on a first-time load). The indexer must remove these from FAISS before
    # adding the new version's chunks, or they'd linger as dangling ids.
    removed_chunk_ids: list[int]


def load_extraction(session: Session, extraction: SopExtraction) -> LoadResult:
    document = session.scalar(
        select(m.Document).where(m.Document.code == extraction.document.code)
    )
    if document is None:
        document = m.Document(code=extraction.document.code, title=extraction.document.title)
        session.add(document)
        session.flush()
    else:
        document.title = extraction.document.title

    existing_version = session.scalar(
        select(m.DocumentVersion).where(
            m.DocumentVersion.document_id == document.id,
            m.DocumentVersion.revision_number == extraction.document_version.revision_number,
        )
    )
    removed_chunk_ids: list[int] = []
    if existing_version is not None:
        removed_chunk_ids = [c.id for c in existing_version.chunks]
        session.delete(existing_version)
        session.flush()

    version = m.DocumentVersion(
        document_id=document.id,
        revision_number=extraction.document_version.revision_number,
        revision_date=extraction.document_version.revision_date,
        purpose=extraction.document_version.purpose,
        scope=extraction.document_version.scope,
        process_owner=extraction.document_version.process_owner,
        iatf_clauses=extraction.document_version.iatf_clauses,
        summary=extraction.document_version.summary,
        key_points=extraction.document_version.key_points,
        source_file=extraction.document_version.source_file,
    )
    session.add(version)
    session.flush()

    workflow = m.Workflow(document_version_id=version.id, name=f"{document.title} flow")
    session.add(workflow)
    session.flush()

    step_by_number: dict[int, m.WorkflowStep] = {}
    for s in extraction.workflow_steps:
        step = m.WorkflowStep(
            workflow_id=workflow.id,
            step_number=s.step_number,
            step_type=s.step_type.value,
            label=s.label,
            connector_label=s.connector_label,
            responsibility=s.responsibility,
            methods_criteria=s.methods_criteria,
            display_order=s.display_order,
            page_number=s.source.page_number,
            bbox=s.source.bbox,
        )
        session.add(step)
        session.flush()
        if s.step_number is not None:
            step_by_number[s.step_number] = step

        for i, text in enumerate(s.inputs):
            session.add(m.StepInput(step_id=step.id, text=text, position=i))
        for i, text in enumerate(s.outputs):
            session.add(m.StepOutput(step_id=step.id, text=text, position=i))
        for i, text in enumerate(s.description):
            session.add(m.StepDescription(step_id=step.id, text=text, position=i))
        for ref in s.references:
            session.add(
                m.StepReference(step_id=step.id, form_code=ref.form_code, label=ref.label)
            )

    for n in extraction.side_notes:
        session.add(
            m.SideNote(
                workflow_id=workflow.id,
                text=n.text,
                nearest_step_number=n.nearest_step_number,
                nearest_connector_label=n.nearest_connector_label,
                page_number=n.source.page_number,
            )
        )

    for t in extraction.workflow_transitions:
        session.add(
            m.WorkflowTransition(
                workflow_id=workflow.id,
                from_step=str(t.from_step),
                to_step=str(t.to_step),
                condition=t.condition,
                page_number=t.source.page_number,
            )
        )

    for d in extraction.document_references:
        session.add(
            m.DocumentReference(
                document_version_id=version.id,
                form_code=d.form_code,
                name=d.name,
                retention_period=d.retention_period,
                responsibility=d.responsibility,
                indexing_method=d.indexing_method,
                page_number=d.source.page_number,
            )
        )

    for c in extraction.customer_requirements:
        session.add(
            m.CustomerRequirement(
                document_version_id=version.id,
                customer=c.customer,
                detail=c.detail,
                pfd_cell_reference=c.pfd_cell_reference,
                linked_step_number=c.linked_step_number,
                page_number=c.source.page_number,
            )
        )

    for r in extraction.risks:
        session.add(
            m.RiskItem(
                document_version_id=version.id,
                issue=r.issue,
                risk=r.risk,
                control_reference=r.control_reference,
                page_number=r.source.page_number,
            )
        )

    for o in extraction.opportunities:
        session.add(
            m.OpportunityItem(
                document_version_id=version.id,
                issue=o.issue,
                opportunity=o.opportunity,
                control_reference=o.control_reference,
                page_number=o.source.page_number,
            )
        )

    for e in extraction.sla_matrix_entries:
        session.add(
            m.SlaMatrixEntry(
                document_version_id=version.id,
                activity=e.activity,
                responsible_role=e.responsible_role,
                initial_sla=e.initial_sla,
                escalation_steps=[step.model_dump() for step in e.escalation_steps],
                page_number=e.source.page_number,
            )
        )

    for t in extraction.terms:
        session.add(
            m.Term(
                document_version_id=version.id,
                abbreviation=t.abbreviation,
                expansion=t.expansion,
                page_number=t.source.page_number,
            )
        )

    for h in extraction.page_headings:
        session.add(
            m.PageHeading(
                document_version_id=version.id,
                text=h.text,
                page_number=h.source.page_number,
            )
        )

    # Revision history is document-level (the log spans every revision of
    # the SOP and its forms), so each ingestion replaces the whole log with
    # whatever the latest revision's history sheet shows.
    for existing in list(document.revision_history):
        session.delete(existing)
    session.flush()
    for h in extraction.revision_history:
        session.add(
            m.RevisionHistoryEntry(
                document_id=document.id,
                serial_no=h.serial_no,
                date=h.date,
                revision_no=h.revision_no,
                doc_no=h.doc_no,
                doc_title=h.doc_title,
                amendment_detail=h.amendment_detail,
                page_number=h.source.page_number,
            )
        )

    session.commit()
    return LoadResult(version=version, removed_chunk_ids=removed_chunk_ids)
