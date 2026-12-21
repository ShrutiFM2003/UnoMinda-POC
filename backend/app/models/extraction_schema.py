"""
Flat extraction contract for the structured-output call to the LLM.

`schema.SopExtraction` (the internal / PostgreSQL-shaped model) uses things
structured-output JSON Schema support handles poorly or not at all: int|str
unions (`WorkflowTransition.from_step/to_step`), dict keys that aren't
strings (`ExtractionMetadata.page_hashes`), and nested `SourceRegion`
objects. Rather than fight the API's schema subset, the model is given
this simpler, all-strings/all-flat model as its response schema, and
`to_sop_extraction()` below converts its output into the real internal
model.
"""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field

from app.models.schema import (
    CustomerRequirement,
    Document,
    DocumentReference,
    DocumentVersion,
    ExtractionMetadata,
    OpportunityItem,
    RevisionHistoryEntry,
    RiskItem,
    PageHeading,
    SideNote,
    SlaEscalationStep,
    SlaMatrixEntry,
    SopExtraction,
    SourceRegion,
    StepReference,
    StepType,
    Term,
    WorkflowStep,
    WorkflowTransition,
)


class RawStep(BaseModel):
    step_number: Optional[int] = Field(
        None, description="None for start/finish nodes, or an unnumbered side-branch box, with no step number"
    )
    step_type: str = Field(
        ...,
        description='one of: start, activity, decision, end. Never "connector" — a lettered '
        "page-break connector is not a real step; resolve through it in workflow_transitions instead "
        "of recording it here",
    )
    label: str = Field(..., description="the flow-box text, e.g. the activity name or decision question")
    connector_label: Optional[str] = Field(
        None, description="leave null — connectors are not recorded as steps"
    )
    responsibility: Optional[str] = None
    description: list[str] = Field(
        default_factory=list, description="activity/description column, split into bullet points"
    )
    inputs: list[str] = Field(default_factory=list)
    outputs: list[str] = Field(default_factory=list)
    documented_information: list[str] = Field(default_factory=list)
    methods_criteria: Optional[str] = None
    reference_form_codes: list[str] = Field(
        default_factory=list, description="form/procedure codes cited at this step, e.g. SOP0719_F01"
    )
    page_number: int
    uncertain: bool = Field(
        False, description="true if you are not confident in this step's content or boundaries"
    )
    uncertainty_note: Optional[str] = Field(
        None, description="if uncertain, say specifically what is unclear and why"
    )


class RawSideNote(BaseModel):
    text: str
    nearest_step_number: Optional[int] = None
    nearest_connector_label: Optional[str] = None
    page_number: int


class RawTransition(BaseModel):
    from_step: str = Field(
        ...,
        description='step number as a string, "Start", or an unnumbered side-branch box\'s own text — '
        "never a connector letter, resolve through it instead",
    )
    to_step: str = Field(
        ...,
        description='step number as a string, "Finish", or an unnumbered side-branch box\'s own text — '
        "never a connector letter, resolve through it instead",
    )
    condition: Optional[str] = Field(None, description='e.g. "OK", "NOT OK"; omit for a default/unlabelled path')
    page_number: int
    uncertain: bool = Field(
        False, description="true if you inferred this edge rather than traced a drawn arrow/line"
    )
    uncertainty_note: Optional[str] = Field(
        None, description="if uncertain, say specifically what is unclear and why"
    )


class RawDocumentReference(BaseModel):
    form_code: str
    name: str
    retention_period: Optional[str] = None
    responsibility: Optional[str] = None
    indexing_method: Optional[str] = None
    page_number: int


class RawCustomerRequirement(BaseModel):
    customer: str
    detail: str
    pfd_cell_reference: Optional[str] = None
    page_number: int


class RawRiskItem(BaseModel):
    issue: str
    risk: str
    control_reference: Optional[str] = None
    page_number: int


class RawOpportunityItem(BaseModel):
    issue: str
    opportunity: str
    control_reference: Optional[str] = None
    page_number: int


class RawSlaEscalationStep(BaseModel):
    role: str = Field(..., description='e.g. "Business Materials Head", "CEO"')
    sla: Optional[str] = Field(None, description='Time before escalating to this role, as printed, e.g. "+2 days"')


class RawSlaMatrixEntry(BaseModel):
    activity: str = Field(..., description='the row\'s activity/issue label, e.g. "Supplier capacity confirmation"')
    responsible_role: Optional[str] = Field(None, description="Initial owner, before any escalation")
    initial_sla: Optional[str] = Field(None, description='Time before the first escalation, as printed')
    escalation_steps: list[RawSlaEscalationStep] = Field(
        default_factory=list,
        description="Every escalation rung after the initial owner, in printed order (2 or 3 levels seen "
        "so far — do not assume a fixed count, just list every level/role/SLA column the row actually has)",
    )
    page_number: int


class RawPageHeading(BaseModel):
    text: str = Field(
        ...,
        description="A standalone heading/title that applies to a whole table or section on "
        "this page (e.g. 'RISK AND OPPORTUNITY ASSESSMENT (Reviewed once in 12 months)' above "
        "the risk/opportunity tables), captured verbatim including any cadence/scope/owner it "
        "states. Not a per-row or per-column label within a table.",
    )
    page_number: int


class RawTerm(BaseModel):
    abbreviation: str
    expansion: Optional[str] = Field(
        None, description="omit/null if undefined in the source document — never invent an expansion"
    )
    page_number: int


class RawRevisionHistoryEntry(BaseModel):
    serial_no: int
    date: str
    revision_no: str
    doc_no: str
    doc_title: str
    amendment_detail: Optional[str] = None
    page_number: int


class RawDocument(BaseModel):
    code: str
    title: str


class RawDocumentVersion(BaseModel):
    revision_number: str
    revision_date: str
    purpose: Optional[str] = None
    scope: Optional[str] = None
    process_owner: Optional[str] = None
    iatf_clauses: list[str] = Field(default_factory=list)
    summary: Optional[str] = Field(
        None,
        description="A 2-4 sentence plain-English summary of what this whole document covers "
        "end to end — written for someone deciding whether to open it, not copied from Purpose.",
    )
    key_points: list[str] = Field(
        default_factory=list,
        description="5-10 short bullet points: the overall process in brief, major stages, "
        "standout risks, and any critical customer requirements — not every workflow step.",
    )


class RawPageType(BaseModel):
    page_number: int
    page_type: str = Field(
        ..., description="one of: flow_page, reference_table, risk_matrix, glossary, sla_matrix, revision_history"
    )


class RawSopExtraction(BaseModel):
    """The exact shape the model is asked to return for one SOP PDF."""

    document: RawDocument
    document_version: RawDocumentVersion
    page_count: int
    page_types: list[RawPageType] = Field(default_factory=list)
    workflow_steps: list[RawStep]
    workflow_transitions: list[RawTransition]
    side_notes: list[RawSideNote] = Field(default_factory=list)
    document_references: list[RawDocumentReference] = Field(default_factory=list)
    customer_requirements: list[RawCustomerRequirement] = Field(default_factory=list)
    risks: list[RawRiskItem] = Field(default_factory=list)
    opportunities: list[RawOpportunityItem] = Field(default_factory=list)
    sla_matrix_entries: list[RawSlaMatrixEntry] = Field(default_factory=list)
    page_headings: list[RawPageHeading] = Field(default_factory=list)
    terms: list[RawTerm] = Field(default_factory=list)
    revision_history: list[RawRevisionHistoryEntry] = Field(default_factory=list)


class RemovedTransition(BaseModel):
    """A first-pass transition to delete during verification merge — see
    VerificationResult.removed_transitions."""

    from_step: str
    to_step: str


class VerificationResult(BaseModel):
    """Response schema for the second, targeted vision pass that re-checks
    a completed extraction's workflow_steps/workflow_transitions against
    the same page images, looking specifically for boxes the first pass
    skipped (see app.services.extraction_service._verify_extraction)."""

    complete: bool = Field(
        ..., description="true only if you found no missed steps, transitions, or incorrect connections"
    )
    missing_steps: list[RawStep] = Field(
        default_factory=list,
        description="Any step/box the known step list is missing. Same fields as a normal "
        "workflow step; step_number may be null if it's an unnumbered side-branch box.",
    )
    missing_transitions: list[RawTransition] = Field(
        default_factory=list,
        description="Transitions needed to wire the missing steps into the flow (and any other "
        "missed transition between steps already in the list).",
    )
    removed_transitions: list[RemovedTransition] = Field(
        default_factory=list,
        description="A known transition that is now wrong and must be deleted — most often "
        "because a missing step was found between its two endpoints (e.g. if the known list has "
        "6 -> 7 directly, but a missed box sits between them, add 6 -> missed box and missed box "
        "-> 7 to missing_transitions, and list 6 -> 7 here so it isn't kept alongside the new, "
        "correct path).",
    )
    notes: Optional[str] = Field(None, description="Anything uncertain or worth a human double-check")


def to_sop_extraction(
    g: RawSopExtraction, *, source_pdf: str, extraction_model: str
) -> SopExtraction:
    """Convert the model's flat output into the internal model."""

    def sr(page_number: int) -> SourceRegion:
        return SourceRegion(page_number=page_number)

    form_names = {r.form_code: r.name for r in g.document_references}

    workflow_steps = [
        WorkflowStep(
            step_number=s.step_number,
            step_type=StepType(s.step_type),
            label=s.label,
            connector_label=s.connector_label,
            responsibility=s.responsibility,
            description=s.description,
            inputs=s.inputs,
            outputs=s.outputs,
            documented_information=s.documented_information,
            methods_criteria=s.methods_criteria,
            references=[
                StepReference(form_code=code, label=form_names.get(code, code))
                for code in s.reference_form_codes
            ],
            display_order=i,
            source=sr(s.page_number),
        )
        for i, s in enumerate(g.workflow_steps)
    ]

    workflow_transitions = [
        WorkflowTransition(
            from_step=_maybe_int(t.from_step),
            to_step=_maybe_int(t.to_step),
            condition=t.condition,
            source=sr(t.page_number),
        )
        for t in g.workflow_transitions
    ]

    side_notes = [
        SideNote(
            text=n.text,
            nearest_step_number=n.nearest_step_number,
            nearest_connector_label=n.nearest_connector_label,
            source=sr(n.page_number),
        )
        for n in g.side_notes
    ]

    document_references = [
        DocumentReference(
            form_code=r.form_code, name=r.name, retention_period=r.retention_period,
            responsibility=r.responsibility, indexing_method=r.indexing_method,
            source=sr(r.page_number),
        )
        for r in g.document_references
    ]

    customer_requirements = [
        CustomerRequirement(
            customer=c.customer, detail=c.detail, pfd_cell_reference=c.pfd_cell_reference,
            source=sr(c.page_number),
        )
        for c in g.customer_requirements
    ]

    risks = [
        RiskItem(issue=r.issue, risk=r.risk, control_reference=r.control_reference, source=sr(r.page_number))
        for r in g.risks
    ]
    opportunities = [
        OpportunityItem(
            issue=o.issue, opportunity=o.opportunity, control_reference=o.control_reference,
            source=sr(o.page_number),
        )
        for o in g.opportunities
    ]
    terms = [
        Term(abbreviation=t.abbreviation, expansion=t.expansion, source=sr(t.page_number))
        for t in g.terms
    ]
    sla_matrix_entries = [
        SlaMatrixEntry(
            activity=e.activity,
            responsible_role=e.responsible_role,
            initial_sla=e.initial_sla,
            escalation_steps=[
                SlaEscalationStep(role=step.role, sla=step.sla) for step in e.escalation_steps
            ],
            source=sr(e.page_number),
        )
        for e in g.sla_matrix_entries
    ]
    revision_history = [
        RevisionHistoryEntry(
            serial_no=rh.serial_no, date=rh.date, revision_no=rh.revision_no, doc_no=rh.doc_no,
            doc_title=rh.doc_title, amendment_detail=rh.amendment_detail, source=sr(rh.page_number),
        )
        for rh in g.revision_history
    ]

    metadata = ExtractionMetadata(
        source_pdf=source_pdf,
        page_count=g.page_count,
        extraction_model=extraction_model,
        page_types={pt.page_number: pt.page_type for pt in g.page_types},
    )

    page_headings = [
        PageHeading(text=h.text, source=sr(h.page_number)) for h in g.page_headings
    ]

    return SopExtraction(
        document=Document(code=g.document.code, title=g.document.title),
        document_version=DocumentVersion(
            revision_number=g.document_version.revision_number,
            revision_date=g.document_version.revision_date,
            purpose=g.document_version.purpose,
            scope=g.document_version.scope,
            process_owner=g.document_version.process_owner,
            iatf_clauses=g.document_version.iatf_clauses,
            summary=g.document_version.summary,
            key_points=g.document_version.key_points,
            source_file=source_pdf,
        ),
        workflow_steps=workflow_steps,
        workflow_transitions=workflow_transitions,
        side_notes=side_notes,
        document_references=document_references,
        customer_requirements=customer_requirements,
        risks=risks,
        opportunities=opportunities,
        sla_matrix_entries=sla_matrix_entries,
        page_headings=page_headings,
        terms=terms,
        revision_history=revision_history,
        metadata=metadata,
    )


def _maybe_int(value: str) -> int | str:
    return int(value) if value.isdigit() else value
