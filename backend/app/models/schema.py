"""
Structured extraction schema for one SOP revision.

This is the contract between the extraction step (vision LLM + geometry
parser, per Approach Note section 4.1) and the PostgreSQL data model
(Approach Note section 4.3). The LLM is given this schema as its
structured-output / tool-call schema when reading an SOP's pages.

Nothing here is answered from model memory; every value must trace back
to `source_page` / `source_region` on the PDF the extraction ran against.
"""

from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Shared primitives
# ---------------------------------------------------------------------------

class SourceRegion(BaseModel):
    """Where a record came from in the source PDF, for citation and page
    highlighting (Approach Note section 4.2: "Every record keeps its
    revision, source page and source region")."""

    page_number: int = Field(..., description="1-indexed PDF page number")
    bbox: Optional[list[float]] = Field(
        None, description="[x0, y0, x1, y1] in normalized page coordinates, if known"
    )


class StepType(str, Enum):
    start = "start"
    activity = "activity"
    decision = "decision"
    connector = "connector"
    end = "end"


# ---------------------------------------------------------------------------
# documents / document_versions
# ---------------------------------------------------------------------------

class Document(BaseModel):
    code: str = Field(..., description='e.g. "SOP-0719"')
    title: str = Field(..., description='e.g. "Laboratory Management and DVP"')


class DocumentVersion(BaseModel):
    revision_number: str = Field(..., description='e.g. "04"')
    revision_date: str = Field(..., description="As printed on the document, e.g. 01.04.2026")
    purpose: Optional[str] = None
    scope: Optional[str] = None
    process_owner: Optional[str] = None
    iatf_clauses: list[str] = Field(default_factory=list)
    summary: Optional[str] = Field(
        None,
        description="A 2-4 sentence plain-English summary of what this whole document covers "
        "end to end (not copied from the Purpose field) — written for someone deciding whether "
        "to open it, not for someone already reading it.",
    )
    key_points: list[str] = Field(
        default_factory=list,
        description="5-10 short bullet points capturing the document's most important facts at "
        "a glance: the overall process in brief, major stages, standout risks, and any critical "
        "customer requirements — not a restatement of every workflow step.",
    )
    source_file: str = Field(..., description="Original PDF filename")


# ---------------------------------------------------------------------------
# workflow_steps and related per-step tables
# ---------------------------------------------------------------------------

class StepReference(BaseModel):
    """A form/procedure/record cited at a step (-> document_references.code)."""

    form_code: Optional[str] = Field(None, description='e.g. "SOP0719_F01"')
    label: str = Field(..., description='As written, e.g. "Lab Test Requisition (LTR)"')


class WorkflowStep(BaseModel):
    step_number: Optional[int] = Field(
        None, description="None for start/finish/connector nodes that carry no step number"
    )
    step_type: StepType
    label: str = Field(..., description="The flow-box text, e.g. the activity or decision question")
    connector_label: Optional[str] = Field(
        None, description='For step_type=connector only, e.g. "A" or "B"'
    )
    responsibility: Optional[str] = Field(None, description="Owning role, e.g. 'Laboratory', 'CQA'")
    description: list[str] = Field(
        default_factory=list, description="Description of activity column, split into bullet points"
    )
    inputs: list[str] = Field(default_factory=list, description="Input Required column, split into items")
    outputs: list[str] = Field(default_factory=list, description="Output expected column, split into items")
    documented_information: list[str] = Field(default_factory=list)
    methods_criteria: Optional[str] = None
    references: list[StepReference] = Field(default_factory=list)
    display_order: int = Field(..., description="Stable reading order; NOT the execution sequence")
    source: SourceRegion


class SideNote(BaseModel):
    """A box with no step number, attached to the nearest step (Approach
    Note section 2: 'side boxes with no step number', section 4.1 step 5:
    'side boxes attached to nearest step')."""

    text: str
    nearest_step_number: Optional[int] = None
    nearest_connector_label: Optional[str] = None
    source: SourceRegion


class WorkflowTransition(BaseModel):
    """One outgoing path from a real node (never a page-break connector,
    which is resolved through, not stored). This is the source of truth
    for sequence (Approach Note section 4.3 design rule: 'Transitions
    define the flow'). There must be one record per outgoing path,
    including every decision branch, loop-back, bypass, and every hop of
    a secondary (unnumbered) column chain, with any connector in between
    already resolved through to the real node on the other side."""

    from_step: int | str = Field(
        ..., description="step_number, or an unnumbered side-branch box's own text — never a connector_label"
    )
    to_step: int | str = Field(
        ...,
        description='step_number, "Start"/"Finish", or an unnumbered side-branch box\'s own text — never a connector_label',
    )
    condition: Optional[str] = Field(
        None, description='e.g. "OK", "NOT OK", "default", "if proto not applicable"'
    )
    source: SourceRegion


# ---------------------------------------------------------------------------
# document_references / customer_requirements / risks / terms / revision_history
# ---------------------------------------------------------------------------

class DocumentReference(BaseModel):
    form_code: str = Field(..., description='e.g. "SOP0719_F01"')
    name: str
    retention_period: Optional[str] = None
    responsibility: Optional[str] = None
    indexing_method: Optional[str] = None
    source: SourceRegion


class CustomerRequirement(BaseModel):
    customer: str = Field(..., description='e.g. "Mahindra", "TVSM", "Ford", "MSIL", "HMSI"')
    detail: str
    pfd_cell_reference: Optional[str] = Field(None, description='As printed, e.g. "F (15-16) Page 2"')
    linked_step_number: Optional[int] = Field(
        None, description="Resolved from pfd_cell_reference where possible"
    )
    source: SourceRegion


class RiskItem(BaseModel):
    issue: str
    risk: str
    control_reference: Optional[str] = None
    source: SourceRegion


class OpportunityItem(BaseModel):
    issue: str
    opportunity: str
    control_reference: Optional[str] = None
    source: SourceRegion


class SlaEscalationStep(BaseModel):
    """One rung of an SLA matrix row's escalation ladder, beyond the
    initial responsible role — e.g. "+2 days -> Business Materials
    Head", then "-> Business Head". Ordered list, not a fixed level
    count: tables seen so far use 2 or 3 levels, and a generic ordered
    list reads both without hardcoding either shape."""

    role: str = Field(..., description='e.g. "Business Materials Head", "CEO"')
    sla: Optional[str] = Field(
        None, description='Time allowed before escalating to this role, as printed, e.g. "+2 days", '
        "\"5\" (meaning 5 days, if that's how the column is written). None if the cell is blank/\"-\".",
    )


class SlaMatrixEntry(BaseModel):
    """One row of a standalone SLA & Escalation Matrix table (the
    `sla_matrix` page type) — distinct from an inline SLA/timing note
    attached to a single workflow step (capture those as a SideNote or
    within the step's own description instead). Confirmed live: this
    table type was recognized during page classification but never had
    anywhere to go, so the vision LLM would classify the page and then
    silently drop every row on it."""

    activity: str = Field(..., description='e.g. "Supplier capacity confirmation", "Active component shortage"')
    responsible_role: Optional[str] = Field(None, description="Initial owner, before any escalation")
    initial_sla: Optional[str] = Field(
        None, description='Time allowed before the first escalation, as printed, e.g. "Within 7 working days"'
    )
    escalation_steps: list[SlaEscalationStep] = Field(default_factory=list)
    source: SourceRegion


class PageHeading(BaseModel):
    """A standalone heading/title printed on a page that applies to a
    whole table or section rather than one row within it — e.g. 'RISK AND
    OPPORTUNITY ASSESSMENT (Reviewed once in 12 months)' above the risk
    and opportunity tables. Captured verbatim and on its own (not attached
    to any individual row) so wording like a stated review cadence, scope
    or owner isn't silently dropped just because no single extracted row
    carries it."""

    text: str
    source: SourceRegion


class Term(BaseModel):
    abbreviation: str
    expansion: Optional[str] = Field(
        None, description="None (not empty string) if undefined in the source — never invented"
    )
    source: SourceRegion


class RevisionHistoryEntry(BaseModel):
    serial_no: int
    date: str
    revision_no: str
    doc_no: str
    doc_title: str
    amendment_detail: Optional[str] = None
    source: SourceRegion


# ---------------------------------------------------------------------------
# Top-level container: one LLM extraction result for one SOP revision
# ---------------------------------------------------------------------------

class ExtractionMetadata(BaseModel):
    source_pdf: str
    page_count: int
    page_hashes: dict[int, str] = Field(
        default_factory=dict, description="page_number -> hash, for incremental re-extraction"
    )
    extraction_model: str = Field(..., description="Model id used for the vision extraction pass")
    page_types: dict[int, str] = Field(
        default_factory=dict,
        description="page_number -> one of: flow_page, reference_table, risk_matrix, "
        "glossary, sla_matrix, revision_history (section 4.1 step 2)",
    )


class SopExtraction(BaseModel):
    document: Document
    document_version: DocumentVersion
    workflow_steps: list[WorkflowStep]
    workflow_transitions: list[WorkflowTransition]
    side_notes: list[SideNote] = Field(default_factory=list)
    document_references: list[DocumentReference] = Field(default_factory=list)
    customer_requirements: list[CustomerRequirement] = Field(default_factory=list)
    risks: list[RiskItem] = Field(default_factory=list)
    opportunities: list[OpportunityItem] = Field(default_factory=list)
    sla_matrix_entries: list[SlaMatrixEntry] = Field(default_factory=list)
    page_headings: list[PageHeading] = Field(default_factory=list)
    terms: list[Term] = Field(default_factory=list)
    revision_history: list[RevisionHistoryEntry] = Field(default_factory=list)
    metadata: ExtractionMetadata
