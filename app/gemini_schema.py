"""
Flat extraction contract for the Gemini structured-output call.

`schema.SopExtraction` (the internal / PostgreSQL-shaped model) uses things
Gemini's structured-output JSON Schema support handles poorly or not at
all: int|str unions (`WorkflowTransition.from_step/to_step`), dict keys
that aren't strings (`ExtractionMetadata.page_hashes`), and nested
`SourceRegion` objects. Rather than fight the API's schema subset, Gemini
is given this simpler, all-strings/all-flat model as its response_schema,
and `to_sop_extraction()` below converts its output into the real
internal model — which is where `schema.py`'s validators actually run.
"""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field

from app.schema import (
    CustomerRequirement,
    Document,
    DocumentReference,
    DocumentVersion,
    ExtractionMetadata,
    OpportunityItem,
    RevisionHistoryEntry,
    RiskItem,
    SideNote,
    SopExtraction,
    SourceRegion,
    StepReference,
    StepType,
    Term,
    WorkflowStep,
    WorkflowTransition,
)


class GeminiStep(BaseModel):
    step_number: Optional[int] = Field(
        None, description="None for start/finish/connector nodes with no step number"
    )
    step_type: str = Field(..., description="one of: start, activity, decision, connector, end")
    label: str = Field(..., description="the flow-box text, e.g. the activity name or decision question")
    connector_label: Optional[str] = Field(None, description='for step_type="connector" only, e.g. "A"')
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


class GeminiSideNote(BaseModel):
    text: str
    nearest_step_number: Optional[int] = None
    nearest_connector_label: Optional[str] = None
    page_number: int


class GeminiTransition(BaseModel):
    from_step: str = Field(..., description='step number as a string, or a connector label, or "Start"')
    to_step: str = Field(..., description='step number as a string, or a connector label, or "Finish"')
    condition: Optional[str] = Field(None, description='e.g. "OK", "NOT OK"; omit for a default/unlabelled path')
    page_number: int
    uncertain: bool = Field(
        False, description="true if you inferred this edge rather than traced a drawn arrow/line"
    )
    uncertainty_note: Optional[str] = Field(
        None, description="if uncertain, say specifically what is unclear and why"
    )


class GeminiDocumentReference(BaseModel):
    form_code: str
    name: str
    retention_period: Optional[str] = None
    responsibility: Optional[str] = None
    indexing_method: Optional[str] = None
    page_number: int


class GeminiCustomerRequirement(BaseModel):
    customer: str
    detail: str
    pfd_cell_reference: Optional[str] = None
    page_number: int


class GeminiRiskItem(BaseModel):
    issue: str
    risk: str
    control_reference: Optional[str] = None
    page_number: int


class GeminiOpportunityItem(BaseModel):
    issue: str
    opportunity: str
    control_reference: Optional[str] = None
    page_number: int


class GeminiTerm(BaseModel):
    abbreviation: str
    expansion: Optional[str] = Field(
        None, description="omit/null if undefined in the source document — never invent an expansion"
    )
    page_number: int


class GeminiRevisionHistoryEntry(BaseModel):
    serial_no: int
    date: str
    revision_no: str
    doc_no: str
    doc_title: str
    amendment_detail: Optional[str] = None
    page_number: int


class GeminiDocument(BaseModel):
    code: str
    title: str


class GeminiDocumentVersion(BaseModel):
    revision_number: str
    revision_date: str
    purpose: Optional[str] = None
    scope: Optional[str] = None
    process_owner: Optional[str] = None
    iatf_clauses: list[str] = Field(default_factory=list)


class GeminiPageType(BaseModel):
    page_number: int
    page_type: str = Field(
        ..., description="one of: flow_page, reference_table, risk_matrix, glossary, sla_matrix, revision_history"
    )


class GeminiSopExtraction(BaseModel):
    """The exact shape Gemini is asked to return for one SOP PDF."""

    document: GeminiDocument
    document_version: GeminiDocumentVersion
    page_count: int
    page_types: list[GeminiPageType] = Field(default_factory=list)
    workflow_steps: list[GeminiStep]
    workflow_transitions: list[GeminiTransition]
    side_notes: list[GeminiSideNote] = Field(default_factory=list)
    document_references: list[GeminiDocumentReference] = Field(default_factory=list)
    customer_requirements: list[GeminiCustomerRequirement] = Field(default_factory=list)
    risks: list[GeminiRiskItem] = Field(default_factory=list)
    opportunities: list[GeminiOpportunityItem] = Field(default_factory=list)
    terms: list[GeminiTerm] = Field(default_factory=list)
    revision_history: list[GeminiRevisionHistoryEntry] = Field(default_factory=list)


def to_sop_extraction(
    g: GeminiSopExtraction, *, source_pdf: str, extraction_model: str
) -> SopExtraction:
    """Convert Gemini's flat output into the internal, validated model.
    This is where schema.py's validators (continuous step numbers,
    decision branches, connector pairing, form-code resolution) run."""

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
            needs_review=s.uncertain,
            review_notes=s.uncertainty_note,
        )
        for i, s in enumerate(g.workflow_steps)
    ]

    workflow_transitions = [
        WorkflowTransition(
            from_step=_maybe_int(t.from_step),
            to_step=_maybe_int(t.to_step),
            condition=t.condition,
            source=sr(t.page_number),
            needs_review=t.uncertain,
            review_notes=t.uncertainty_note,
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

    return SopExtraction(
        document=Document(code=g.document.code, title=g.document.title),
        document_version=DocumentVersion(
            revision_number=g.document_version.revision_number,
            revision_date=g.document_version.revision_date,
            purpose=g.document_version.purpose,
            scope=g.document_version.scope,
            process_owner=g.document_version.process_owner,
            iatf_clauses=g.document_version.iatf_clauses,
            source_file=source_pdf,
        ),
        workflow_steps=workflow_steps,
        workflow_transitions=workflow_transitions,
        side_notes=side_notes,
        document_references=document_references,
        customer_requirements=customer_requirements,
        risks=risks,
        opportunities=opportunities,
        terms=terms,
        revision_history=revision_history,
        metadata=metadata,
    )


def _maybe_int(value: str) -> int | str:
    return int(value) if value.isdigit() else value
