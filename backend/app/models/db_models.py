"""
SQLAlchemy ORM models for the flowchart tables (Approach Note section 4.3).

These mirror `app.schema.SopExtraction` one-for-one: the schema is what the
extractor/validator produces, these tables are where an approved revision
is persisted so the chatbot can query it later.
"""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import JSON, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(255))

    versions: Mapped[list["DocumentVersion"]] = relationship(
        back_populates="document", cascade="all, delete-orphan"
    )
    revision_history: Mapped[list["RevisionHistoryEntry"]] = relationship(
        back_populates="document", cascade="all, delete-orphan"
    )


class DocumentVersion(Base):
    __tablename__ = "document_versions"
    __table_args__ = (UniqueConstraint("document_id", "revision_number"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    document_id: Mapped[int] = mapped_column(ForeignKey("documents.id"))
    revision_number: Mapped[str] = mapped_column(String(10))
    revision_date: Mapped[str] = mapped_column(String(20))
    purpose: Mapped[str | None] = mapped_column(String, nullable=True)
    scope: Mapped[str | None] = mapped_column(String, nullable=True)
    process_owner: Mapped[str | None] = mapped_column(String, nullable=True)
    iatf_clauses: Mapped[list] = mapped_column(JSON, default=list)
    summary: Mapped[str | None] = mapped_column(String, nullable=True)
    key_points: Mapped[list] = mapped_column(JSON, default=list)
    source_file: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(default=_utcnow)

    document: Mapped["Document"] = relationship(back_populates="versions")
    workflow: Mapped["Workflow"] = relationship(
        back_populates="document_version", cascade="all, delete-orphan", uselist=False
    )
    document_references: Mapped[list["DocumentReference"]] = relationship(
        back_populates="document_version", cascade="all, delete-orphan"
    )
    customer_requirements: Mapped[list["CustomerRequirement"]] = relationship(
        back_populates="document_version", cascade="all, delete-orphan"
    )
    risks: Mapped[list["RiskItem"]] = relationship(
        back_populates="document_version", cascade="all, delete-orphan"
    )
    opportunities: Mapped[list["OpportunityItem"]] = relationship(
        back_populates="document_version", cascade="all, delete-orphan"
    )
    sla_matrix_entries: Mapped[list["SlaMatrixEntry"]] = relationship(
        back_populates="document_version", cascade="all, delete-orphan"
    )
    terms: Mapped[list["Term"]] = relationship(
        back_populates="document_version", cascade="all, delete-orphan"
    )
    page_headings: Mapped[list["PageHeading"]] = relationship(
        back_populates="document_version", cascade="all, delete-orphan"
    )
    chunks: Mapped[list["DocumentChunk"]] = relationship(
        back_populates="document_version", cascade="all, delete-orphan"
    )


class Workflow(Base):
    __tablename__ = "workflows"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_version_id: Mapped[int] = mapped_column(
        ForeignKey("document_versions.id"), unique=True
    )
    name: Mapped[str | None] = mapped_column(String(255), nullable=True)

    document_version: Mapped["DocumentVersion"] = relationship(back_populates="workflow")
    steps: Mapped[list["WorkflowStep"]] = relationship(
        back_populates="workflow", cascade="all, delete-orphan", order_by="WorkflowStep.display_order"
    )
    transitions: Mapped[list["WorkflowTransition"]] = relationship(
        back_populates="workflow", cascade="all, delete-orphan"
    )
    side_notes: Mapped[list["SideNote"]] = relationship(
        back_populates="workflow", cascade="all, delete-orphan"
    )


class WorkflowStep(Base):
    __tablename__ = "workflow_steps"

    id: Mapped[int] = mapped_column(primary_key=True)
    workflow_id: Mapped[int] = mapped_column(ForeignKey("workflows.id"))
    step_number: Mapped[int | None] = mapped_column(nullable=True)
    step_type: Mapped[str] = mapped_column(String(20))
    label: Mapped[str] = mapped_column(String)
    connector_label: Mapped[str | None] = mapped_column(String(5), nullable=True)
    responsibility: Mapped[str | None] = mapped_column(String, nullable=True)
    methods_criteria: Mapped[str | None] = mapped_column(String, nullable=True)
    display_order: Mapped[int] = mapped_column()
    page_number: Mapped[int] = mapped_column()
    bbox: Mapped[list | None] = mapped_column(JSON, nullable=True)

    workflow: Mapped["Workflow"] = relationship(back_populates="steps")
    inputs: Mapped[list["StepInput"]] = relationship(
        back_populates="step", cascade="all, delete-orphan", order_by="StepInput.position"
    )
    outputs: Mapped[list["StepOutput"]] = relationship(
        back_populates="step", cascade="all, delete-orphan", order_by="StepOutput.position"
    )
    descriptions: Mapped[list["StepDescription"]] = relationship(
        back_populates="step", cascade="all, delete-orphan", order_by="StepDescription.position"
    )
    references: Mapped[list["StepReference"]] = relationship(
        back_populates="step", cascade="all, delete-orphan"
    )


class StepInput(Base):
    __tablename__ = "step_inputs"

    id: Mapped[int] = mapped_column(primary_key=True)
    step_id: Mapped[int] = mapped_column(ForeignKey("workflow_steps.id"))
    text: Mapped[str] = mapped_column(String)
    position: Mapped[int] = mapped_column(default=0)

    step: Mapped["WorkflowStep"] = relationship(back_populates="inputs")


class StepOutput(Base):
    __tablename__ = "step_outputs"

    id: Mapped[int] = mapped_column(primary_key=True)
    step_id: Mapped[int] = mapped_column(ForeignKey("workflow_steps.id"))
    text: Mapped[str] = mapped_column(String)
    position: Mapped[int] = mapped_column(default=0)

    step: Mapped["WorkflowStep"] = relationship(back_populates="outputs")


class StepDescription(Base):
    __tablename__ = "step_descriptions"

    id: Mapped[int] = mapped_column(primary_key=True)
    step_id: Mapped[int] = mapped_column(ForeignKey("workflow_steps.id"))
    text: Mapped[str] = mapped_column(String)
    position: Mapped[int] = mapped_column(default=0)

    step: Mapped["WorkflowStep"] = relationship(back_populates="descriptions")


class StepReference(Base):
    __tablename__ = "step_references"

    id: Mapped[int] = mapped_column(primary_key=True)
    step_id: Mapped[int] = mapped_column(ForeignKey("workflow_steps.id"))
    form_code: Mapped[str | None] = mapped_column(String(50), nullable=True)
    label: Mapped[str] = mapped_column(String)

    step: Mapped["WorkflowStep"] = relationship(back_populates="references")


class SideNote(Base):
    __tablename__ = "side_notes"

    id: Mapped[int] = mapped_column(primary_key=True)
    workflow_id: Mapped[int] = mapped_column(ForeignKey("workflows.id"))
    text: Mapped[str] = mapped_column(String)
    nearest_step_number: Mapped[int | None] = mapped_column(nullable=True)
    nearest_connector_label: Mapped[str | None] = mapped_column(String(5), nullable=True)
    page_number: Mapped[int] = mapped_column()

    workflow: Mapped["Workflow"] = relationship(back_populates="side_notes")


class WorkflowTransition(Base):
    __tablename__ = "workflow_transitions"

    id: Mapped[int] = mapped_column(primary_key=True)
    workflow_id: Mapped[int] = mapped_column(ForeignKey("workflows.id"))
    from_step: Mapped[str] = mapped_column(String(255))
    to_step: Mapped[str] = mapped_column(String(255))
    condition: Mapped[str | None] = mapped_column(String, nullable=True)
    page_number: Mapped[int] = mapped_column()

    workflow: Mapped["Workflow"] = relationship(back_populates="transitions")


class DocumentReference(Base):
    __tablename__ = "document_references"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_version_id: Mapped[int] = mapped_column(ForeignKey("document_versions.id"))
    form_code: Mapped[str] = mapped_column(String(50))
    name: Mapped[str] = mapped_column(String(255))
    retention_period: Mapped[str | None] = mapped_column(String, nullable=True)
    responsibility: Mapped[str | None] = mapped_column(String, nullable=True)
    indexing_method: Mapped[str | None] = mapped_column(String, nullable=True)
    page_number: Mapped[int] = mapped_column()

    document_version: Mapped["DocumentVersion"] = relationship(back_populates="document_references")


class CustomerRequirement(Base):
    __tablename__ = "customer_requirements"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_version_id: Mapped[int] = mapped_column(ForeignKey("document_versions.id"))
    customer: Mapped[str] = mapped_column(String(100))
    detail: Mapped[str] = mapped_column(String)
    pfd_cell_reference: Mapped[str | None] = mapped_column(String(50), nullable=True)
    linked_step_number: Mapped[int | None] = mapped_column(nullable=True)
    page_number: Mapped[int] = mapped_column()

    document_version: Mapped["DocumentVersion"] = relationship(back_populates="customer_requirements")


class RiskItem(Base):
    __tablename__ = "risks"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_version_id: Mapped[int] = mapped_column(ForeignKey("document_versions.id"))
    issue: Mapped[str] = mapped_column(String)
    risk: Mapped[str] = mapped_column(String)
    control_reference: Mapped[str | None] = mapped_column(String, nullable=True)
    page_number: Mapped[int] = mapped_column()

    document_version: Mapped["DocumentVersion"] = relationship(back_populates="risks")


class OpportunityItem(Base):
    __tablename__ = "opportunities"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_version_id: Mapped[int] = mapped_column(ForeignKey("document_versions.id"))
    issue: Mapped[str] = mapped_column(String)
    opportunity: Mapped[str] = mapped_column(String)
    control_reference: Mapped[str | None] = mapped_column(String, nullable=True)
    page_number: Mapped[int] = mapped_column()

    document_version: Mapped["DocumentVersion"] = relationship(back_populates="opportunities")


class SlaMatrixEntry(Base):
    """One row of a standalone SLA & Escalation Matrix table — see
    app.models.schema.SlaMatrixEntry. `escalation_steps` is stored as JSON
    (a list of {"role": ..., "sla": ...} dicts) rather than a child table:
    it's an ordered ladder read-and-displayed as a unit, never queried or
    filtered by individual rung, so a child table would add a join for no
    real benefit — the same tradeoff `iatf_clauses`/`key_points` above
    already make for similar list-of-primitives/small-dicts data."""

    __tablename__ = "sla_matrix_entries"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_version_id: Mapped[int] = mapped_column(ForeignKey("document_versions.id"))
    activity: Mapped[str] = mapped_column(String)
    responsible_role: Mapped[str | None] = mapped_column(String, nullable=True)
    initial_sla: Mapped[str | None] = mapped_column(String, nullable=True)
    escalation_steps: Mapped[list] = mapped_column(JSON, default=list)
    page_number: Mapped[int] = mapped_column()

    document_version: Mapped["DocumentVersion"] = relationship(back_populates="sla_matrix_entries")


class Term(Base):
    __tablename__ = "terms"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_version_id: Mapped[int] = mapped_column(ForeignKey("document_versions.id"))
    abbreviation: Mapped[str] = mapped_column(String(50))
    expansion: Mapped[str | None] = mapped_column(String, nullable=True)
    page_number: Mapped[int] = mapped_column()

    document_version: Mapped["DocumentVersion"] = relationship(back_populates="terms")


class PageHeading(Base):
    """A standalone heading/title printed on a page, applying to a whole
    table or section (not a per-row record) — e.g. 'RISK AND OPPORTUNITY
    ASSESSMENT (Reviewed once in 12 months)'."""

    __tablename__ = "page_headings"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_version_id: Mapped[int] = mapped_column(ForeignKey("document_versions.id"))
    text: Mapped[str] = mapped_column(String)
    page_number: Mapped[int] = mapped_column()

    document_version: Mapped["DocumentVersion"] = relationship(back_populates="page_headings")


class RevisionHistoryEntry(Base):
    __tablename__ = "revision_history"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_id: Mapped[int] = mapped_column(ForeignKey("documents.id"))
    serial_no: Mapped[int] = mapped_column()
    date: Mapped[str] = mapped_column(String(20))
    revision_no: Mapped[str] = mapped_column(String(10))
    doc_no: Mapped[str] = mapped_column(String(50))
    doc_title: Mapped[str] = mapped_column(String(255))
    amendment_detail: Mapped[str | None] = mapped_column(String, nullable=True)
    page_number: Mapped[int] = mapped_column()

    document: Mapped["Document"] = relationship(back_populates="revision_history")


class DocumentChunk(Base):
    """One retrievable unit of text for semantic search (Approach Note
    section 4.2: 'embeddings of step descriptions, risks, glossary and CSR
    text, tagged with SOP, revision, step and PDF page').

    This row's `id` doubles as the vector's id in the FAISS index (app
    .vector_store) — FAISS holds only the vector, this table holds the
    text and the metadata needed to filter/cite a search hit.
    """

    __tablename__ = "document_chunks"

    id: Mapped[int] = mapped_column(primary_key=True)
    document_version_id: Mapped[int] = mapped_column(ForeignKey("document_versions.id"))
    # See app.chunking.Chunk for the full set of values. One of them,
    # "revision_history", is document-control metadata (who changed this
    # document and when) rather than process content — kept here in the
    # same table/column since it's chunked and embedded the same way, but
    # worth remembering if retrieval is ever tuned per chunk_type.
    chunk_type: Mapped[str] = mapped_column(String(30))
    ref_step_number: Mapped[int | None] = mapped_column(nullable=True)
    page_number: Mapped[int] = mapped_column()
    text: Mapped[str] = mapped_column(String)
    # The embedding vector for `text`, computed once at ingestion time and
    # never recomputed — lets the FAISS index be rebuilt from Postgres with
    # zero embedding-API calls (see ingestion/rebuild_index.py).
    embedding: Mapped[list[float] | None] = mapped_column(JSON, nullable=True)

    document_version: Mapped["DocumentVersion"] = relationship(back_populates="chunks")


class IngestionJob(Base):
    """One upload's background-processing status. Separate from
    `DocumentVersion` because extraction can fail before a document code or
    revision is even known (e.g. the PDF isn't a readable SOP at all) — this
    table is the thing the UI polls, regardless of how far processing got."""

    __tablename__ = "ingestion_jobs"

    id: Mapped[int] = mapped_column(primary_key=True)
    filename: Mapped[str] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(20), default="pending")  # pending|processing|completed|failed
    error_message: Mapped[str | None] = mapped_column(String, nullable=True)
    # ON DELETE SET NULL: deleting a document (DELETE /api/documents/{code})
    # cascades to its DocumentVersion rows at the ORM level — without this,
    # the DB's FK constraint blocks that delete outright the moment any job
    # still points at the version being removed (confirmed live: deleting a
    # document whose upload job had completed raised ForeignKeyViolation).
    document_version_id: Mapped[int | None] = mapped_column(
        ForeignKey("document_versions.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(default=_utcnow)
    finished_at: Mapped[datetime | None] = mapped_column(nullable=True)

    document_version: Mapped["DocumentVersion | None"] = relationship()
