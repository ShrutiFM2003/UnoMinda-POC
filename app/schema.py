"""
Structured extraction schema for one SOP revision.

This is the contract between the extraction step (vision LLM + geometry
parser, per Approach Note section 4.1) and the PostgreSQL data model
(Approach Note section 4.3). The LLM is given this schema as its
structured-output / tool-call schema when reading an SOP's pages; the
result is validated (section 4.1 step 6) before being split into the
PostgreSQL tables and before a human reviewer approves the revision
(section 4.3 "Human approval before use").

Any field the extractor could not determine with confidence must be left
empty/None and flagged via `needs_review` + `review_notes` on the owning
record, rather than guessed. Nothing here is answered from model memory;
every value must trace back to `source_page` / `source_region` on the
PDF the extraction ran against.
"""

from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, model_validator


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
    source_file: str = Field(..., description="Original PDF filename")
    review_status: str = Field(
        "pending",
        description="pending | processed | needs_review | approved — "
        "set by the pipeline/reviewer, never by the extractor itself",
    )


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
    needs_review: bool = False
    review_notes: Optional[str] = Field(
        None, description="Why this record needs human review before approval, if needs_review"
    )

    @model_validator(mode="after")
    def _activity_steps_need_a_number_and_owner(self):
        if self.step_type == StepType.activity:
            if self.step_number is None:
                self.needs_review = True
                self.review_notes = (self.review_notes or "") + " Missing step number on activity step."
            if not self.responsibility:
                self.needs_review = True
                self.review_notes = (self.review_notes or "") + " Missing owner/responsibility."
        if self.step_type == StepType.connector and not self.connector_label:
            self.needs_review = True
            self.review_notes = (self.review_notes or "") + " Connector node missing its A/B label."
        return self


class SideNote(BaseModel):
    """A box with no step number, attached to the nearest step (Approach
    Note section 2: 'side boxes with no step number', section 4.1 step 5:
    'side boxes attached to nearest step')."""

    text: str
    nearest_step_number: Optional[int] = None
    nearest_connector_label: Optional[str] = None
    source: SourceRegion
    needs_review: bool = True
    review_notes: Optional[str] = (
        "Side note: confirm which step/connector it actually qualifies before use."
    )


class WorkflowTransition(BaseModel):
    """One outgoing path from a step. This is the source of truth for
    sequence (Approach Note section 4.3 design rule: 'Transitions define
    the flow'). There must be one record per outgoing path, including
    every decision branch, loop-back, bypass, and connector pairing."""

    from_step: int | str = Field(..., description="step_number, or connector_label if from a connector")
    to_step: int | str = Field(..., description="step_number, or connector_label if to a connector")
    condition: Optional[str] = Field(
        None, description='e.g. "OK", "NOT OK", "default", "if proto not applicable"'
    )
    source: SourceRegion
    needs_review: bool = False
    review_notes: Optional[str] = None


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
    needs_review: bool = False
    review_notes: Optional[str] = None


class CustomerRequirement(BaseModel):
    customer: str = Field(..., description='e.g. "Mahindra", "TVSM", "Ford", "MSIL", "HMSI"')
    detail: str
    pfd_cell_reference: Optional[str] = Field(None, description='As printed, e.g. "F (15-16) Page 2"')
    linked_step_number: Optional[int] = Field(
        None, description="Resolved from pfd_cell_reference where possible"
    )
    source: SourceRegion
    needs_review: bool = False
    review_notes: Optional[str] = None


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
    terms: list[Term] = Field(default_factory=list)
    revision_history: list[RevisionHistoryEntry] = Field(default_factory=list)
    metadata: ExtractionMetadata

    # --- Validation rules from Approach Note section 4.1 step 6 ---------

    @model_validator(mode="after")
    def _continuous_step_numbers(self):
        numbered = sorted(
            s.step_number for s in self.workflow_steps if s.step_number is not None
        )
        for prev, nxt in zip(numbered, numbered[1:]):
            if nxt != prev + 1:
                for s in self.workflow_steps:
                    if s.step_number == nxt:
                        s.needs_review = True
                        s.review_notes = (
                            s.review_notes or ""
                        ) + f" Step number gap: {prev} -> {nxt}."
        return self

    @model_validator(mode="after")
    def _decisions_need_two_or_more_labelled_branches(self):
        decision_steps = {
            s.step_number for s in self.workflow_steps if s.step_type == StepType.decision
        }
        for step_num in decision_steps:
            branches = [
                t for t in self.workflow_transitions
                if t.from_step == step_num and t.condition
            ]
            if len(branches) < 2:
                for t in self.workflow_transitions:
                    if t.from_step == step_num:
                        t.needs_review = True
                        t.review_notes = (
                            t.review_notes or ""
                        ) + " Decision step has fewer than 2 labelled branches."
        return self

    @model_validator(mode="after")
    def _every_connector_paired(self):
        connectors = [s for s in self.workflow_steps if s.step_type == StepType.connector]
        by_label: dict[str, list[WorkflowStep]] = {}
        for c in connectors:
            by_label.setdefault(c.connector_label or "?", []).append(c)
        for label, nodes in by_label.items():
            if len(nodes) != 2:
                for n in nodes:
                    n.needs_review = True
                    n.review_notes = (
                        n.review_notes or ""
                    ) + f" Connector '{label}' appears {len(nodes)} time(s); expected exactly 2 (one exit, one entry)."
        return self

    @model_validator(mode="after")
    def _every_form_code_in_references(self):
        known_codes = {r.form_code for r in self.document_references}
        for s in self.workflow_steps:
            for ref in s.references:
                if ref.form_code and ref.form_code not in known_codes:
                    s.needs_review = True
                    s.review_notes = (
                        s.review_notes or ""
                    ) + f" Form '{ref.form_code}' cited at step {s.step_number} is missing from document_references."
        return self
