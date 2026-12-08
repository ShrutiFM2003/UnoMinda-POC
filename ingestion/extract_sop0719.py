"""
First worked extraction: SOP-0719 (Laboratory Management and DVP), Rev 04.

This is a manually-built stand-in for the vision-LLM extraction step
(Approach Note section 4.1 step 3) — I read the PDF directly and the
mineru layout JSON as a cross-check, and hand-built the result against
`schema.SopExtraction`. In production this same output is produced by
prompting a vision model with the schema as its structured-output
target; what matters here is proving the schema holds real data and
that its validators (section 4.1 step 6) fire on the real ambiguities
in this document, not synthetic ones.

Known ambiguities are left as `needs_review=True` with notes rather
than resolved by guessing (design principle 4: "Grounded or silent").
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.schema import (
    CustomerRequirement,
    Document,
    DocumentReference,
    DocumentVersion,
    ExtractionMetadata,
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

SRC = "SOP0719--LABORATORY MANAGEMENT AND DVP.pdf"


def sr(page: int) -> SourceRegion:
    return SourceRegion(page_number=page)


document = Document(code="SOP-0719", title="Laboratory Management and DVP")

document_version = DocumentVersion(
    revision_number="04",
    revision_date="01.04.2026",
    purpose="This procedure describes the validation procedure of products.",
    scope="Applicable to all products & parts under development & in regular production.",
    process_owner="Laboratory",
    iatf_clauses=["7.1", "8.3.4.2", "8.3.5", "8.3.5.1", "7.1.5.3.1", "7.1.5.3.2"],
    source_file=SRC,
)

workflow_steps = [
    WorkflowStep(
        step_type=StepType.start, label="Start",
        display_order=0, source=sr(1),
    ),
    WorkflowStep(
        step_number=1, step_type=StepType.activity,
        label="Release of C to B and Regular Products list for the upcoming Financial Year",
        responsibility="NPC/MKT",
        description=[
            "After MRSP finalization.",
            "Interfaces to be defined for capacity planning by the units in case Lab is "
            "a remote location or external.",
            "DVP timing as per MDS.",
            "Annual Calender for regular product.",
        ],
        inputs=[
            "List of C to B products.", "List of A Product (Regular Product).",
            "List of D to C Products.", "List of VA/VE Products.",
        ],
        outputs=["Annual testing schedule"],
        documented_information=["C to B List.", "Regular Products List"],
        display_order=1, source=sr(1),
    ),
    WorkflowStep(
        step_number=2, step_type=StepType.activity,
        label="Capacity planning as per the budget requirement",
        responsibility="Laboratory",
        description=[
            "Scope of internal laboratory shall be defined and includes its capability "
            "to perform the required specification.",
            "External laboratory shall be accredited to ISO/IEC 17025 or national "
            "equivalent.",
            "Feasibility analysis for In-House testing for B to C products.",
            "Budgeting for new test facilities if required.",
            "Infrastructure for samples retention.",
            "Preparation of inventory of resources — this includes surveying, mapping "
            "and measurement of characteristic and properties of resources.",
            "Planning for exploitation of resources.",
            "Planning by considering future technology.",
        ],
        inputs=["Annual testing schedule"],
        outputs=[
            "List of Product for In-House testing.",
            "List of Products which need to send outside.",
            "Project complete with existing facility",
            "TESTING LABORATORY SCOPE",
        ],
        documented_information=[
            "Capacity planning Sheet", "TESTING LABORATORY SCOPE (SOP0719/F08)",
        ],
        references=[StepReference(form_code="SOP0719_F08", label="TESTING LABORATORY SCOPE")],
        display_order=2, source=sr(1),
        needs_review=True,
        review_notes=(
            "Documented-information cell is yellow-highlighted in the source as a Rev 04 "
            "change (new SOP0719/F08 linkage) — confirm exact wording against the rendered "
            "page, not just the table text."
        ),
    ),
    WorkflowStep(
        step_number=3, step_type=StepType.activity,
        label="Receipt of Master Development Schedule",
        responsibility="NPC to Laboratory",
        description=[
            "Master Development Schedule is released in New Developments/Projects "
            "Review meeting.",
            "Release of Microplan to NPC.",
            "Releasing time of master development schedule from NPD.",
            "List of Annual testing calendar (CQA to Lab) (A-Product).",
        ],
        inputs=[
            "List of Product for In-House testing.",
            "List of Products which need to send outside.",
        ],
        outputs=["Planning for upcoming Projects", "Lab Microplan"],
        documented_information=["Master Development Schedule"],
        display_order=3, source=sr(1),
    ),
    WorkflowStep(
        step_number=4, step_type=StepType.activity,
        label="Receiving and review of Product drawing & specifications",
        responsibility="Laboratory",
        description=[
            "Review agenda - for design input review - lab to provide & get updates on "
            "the test facilities & test reqmts.",
            "CFT - Design and QA (Lab.)",
        ],
        inputs=["Product drawing", "Test specifications", "Customer Test Standard"],
        outputs=["Understanding of products and specification"],
        documented_information=[
            "Product drawing", "Test specifications", "Customer Test Standard",
            "Review MOM (MOM-LR-1)",
        ],
        display_order=4, source=sr(1),
    ),
    WorkflowStep(
        step_number=5, step_type=StepType.activity,
        label="Preparation of Design Validation Plan (DVP) / Test Plan",
        responsibility="Laboratory",
        description=[
            "As per product spec, Minda standard and customer requirement.",
            "Additional test as per past failures.",
            "Statutory and regulatory requirements need to be considered.",
            "Timeline for test.",
        ],
        inputs=["Product drawing", "Customer Test Standard"],
        outputs=["Draft Test plan"],
        documented_information=["Design Validation plan (Unit specific)", "Test Plan in line with MDS"],
        display_order=5, source=sr(1),
        needs_review=True,
        review_notes=(
            "Description was reconstructed by joining the table's Description cell with "
            "an opening clause recovered only from the rendered page (row-5 text runs "
            "into row-4's cell in the raw layout) — confirm wording and cell boundary "
            "against the source page."
        ),
    ),
    WorkflowStep(
        step_number=6, step_type=StepType.activity,
        label="Review of DVP / Test Plan",
        responsibility="Laboratory",
        description=[
            "Review CFT - Lab, Design, MT, CQA, Customer.",
            "Review agenda - plan for testing w.r.t. environmental, vehicle usage, DVP "
            "& Customer Test Standard.",
            "Incorporation of customer inputs.",
        ],
        inputs=["Input/Feedback of internal and external customer"],
        outputs=["Final design verification test plan"],
        documented_information=["Review Minutes Of Meeting (MOM-LR-2)"],
        display_order=6, source=sr(1),
        needs_review=True,
        review_notes=(
            "MOM-LR-2 attribution to this step is inferred by position (step 4 pairs "
            "with MOM-LR-1, the next review slot is MOM-LR-2) — the raw text does not "
            "rule this to a specific cell; confirm."
        ),
    ),
    WorkflowStep(
        step_number=7, step_type=StepType.activity,
        label="Facility Planning",
        responsibility="Laboratory",
        description=[
            "Review CFT - Lab, Design, PE & QA.",
            "Review agenda - augmentation of the test facility, as required w.r.t. "
            "environmental, vehicle usage & Customer Test Standard.",
            "Periodic evaluation of laboratory capabilities, especially when new "
            "products are taken up for development, new tests are to be carried out, "
            "new instruments/gauges/equipment are added, etc.",
            "Internal Laboratory requirements.",
            "Refer SOP 0718.",
        ],
        inputs=["Testing facility planning sheet"],
        outputs=["Machine/JIG/Fixtures", "Mating Connectors", "Testing accessories etc."],
        documented_information=["Test Facility and Planning Schedule", "Check sheet, Test procedure, Data sheet"],
        references=[StepReference(form_code=None, label="SOP 0718")],
        display_order=7, source=sr(1),
    ),
    WorkflowStep(
        step_number=8, step_type=StepType.activity,
        label="Manufacturing, Installation & validation of test facility",
        responsibility="Laboratory",
        description=["Installation of new machines/Jig/Fixtures etc."],
        outputs=["Test Facility Validation"],
        display_order=8, source=sr(1),
    ),
]

# Side note and connectors (kept separate from the numbered list above for clarity)
side_notes = [
    SideNote(
        text="In case of regular product only i.e. A product, Process should start from Here.",
        nearest_step_number=8,
        nearest_connector_label="B",
        source=sr(1),
    ),
]

workflow_steps = [s for s in workflow_steps if s is not None] + [
    WorkflowStep(
        step_type=StepType.connector, connector_label="A", label="A",
        display_order=9, source=sr(1),
    ),
    WorkflowStep(
        step_type=StepType.connector, connector_label="B", label="B",
        display_order=10, source=sr(1),
    ),
    WorkflowStep(
        step_type=StepType.connector, connector_label="A", label="A",
        display_order=11, source=sr(2),
    ),
    WorkflowStep(
        step_number=9, step_type=StepType.activity,
        label="Receiving of the samples with Test Requisition",
        responsibility="Design to Lab (for New Products); CQA (PDQA) to Lab (for Regular products)",
        description=[
            "Samples size for testing as specified by the DVP.",
            "Customer/test standard.",
            "Review of monthly schedule-plan v/s actual.",
            "Job order through SAP for Regular product and new product.",
        ],
        inputs=["Test samples"],
        outputs=["Annual testing schedule"],
        documented_information=["Lab Test Requisition (LTR) - SOP0719_F01"],
        references=[StepReference(form_code="SOP0719_F01", label="Lab Test Requisition (LTR)")],
        display_order=12, source=sr(2),
        needs_review=True,
        review_notes=(
            "Output expected reads 'Annual testing schedule', identical to step 1's "
            "output — likely an authoring copy/paste error in the source SOP rather "
            "than an extraction error. Flag to the SOP owner; do not silently correct."
        ),
    ),
    WorkflowStep(
        step_number=10, step_type=StepType.activity,
        label="Allotment of LTR No. & entry on display board",
        responsibility="Laboratory",
        description=[
            "All the documents required before lab testing shall be checked prior to "
            "validation.",
            "Daily/Weekly review of Dashboard.",
        ],
        inputs=["Annual testing schedule"],
        outputs=["Document Traceability", "Testing status update"],
        documented_information=["Lab Test Requisition", "LTR register (SOP0719_F02)", "Display board"],
        references=[StepReference(form_code="SOP0719_F02", label="LTR register")],
        display_order=13, source=sr(2),
    ),
    WorkflowStep(
        step_number=11, step_type=StepType.activity,
        label="Identification/marking of control nos. on each sample",
        responsibility="Laboratory",
        description=[
            "Each test specimen is marked.",
            "Control no. is given on each individual sample and samples retained as "
            "per retention guidelines (Customer specific / Internal).",
            "Dashboard to monitor individual LTR status & update.",
        ],
        inputs=["Lab Test Requisition", "LTR register"],
        outputs=["Part Traceability"],
        documented_information=["Work instruction"],
        display_order=14, source=sr(2),
    ),
    WorkflowStep(
        step_number=12, step_type=StepType.activity,
        label="Test planning",
        responsibility="Laboratory",
        description=[
            "Test planning is done as per the test sequence defined in DVP.",
            "Arrangements of mating parts if required.",
        ],
        inputs=["Testing facility planning sheet"],
        outputs=["Machine/JIG/Fixtures", "Mating Connectors", "Testing accessories etc."],
        documented_information=["Test facility planning sheet"],
        display_order=15, source=sr(2),
    ),
    WorkflowStep(
        step_number=13, step_type=StepType.activity,
        label="Initial Performance testing",
        responsibility="Laboratory",
        description=[
            "Qualification and skill of the personnel.",
            "Mahindra Process Instructions.",
            "Product v/s Process parameter relationship matrix.",
        ],
        inputs=["Products specification", "Data sheet"],
        outputs=["Technical Knowledge upgrade"],
        documented_information=["Skill matrix of employee", "Drawing/Testing standards"],
        display_order=16, source=sr(2),
    ),
    WorkflowStep(
        step_number=14, step_type=StepType.activity,
        label="Sample validation",
        responsibility="Laboratory",
        description=["Validation is done as per DVP & test plan."],
        inputs=["Test samples and Testing facility availability"],
        outputs=["Data recording"],
        documented_information=["Machine Operation Card (SOP0719_F07)"],
        references=[StepReference(form_code="SOP0719_F07", label="Machine Operation Card")],
        display_order=17, source=sr(2),
    ),
    WorkflowStep(
        step_number=15, step_type=StepType.activity,
        label="Performance monitoring/measurement",
        responsibility="Laboratory",
        description=[
            "Performance is checked regularly as per customer specification and "
            "records are maintained.",
            "Test specimens are evaluated & recorded at regular frequency as "
            "mentioned in respective W.I.",
        ],
        inputs=["Test samples and Testing facility availability"],
        outputs=["Data recording"],
        documented_information=["Machine Operation Card (SOP0719_F07)", "Check sheet"],
        references=[StepReference(form_code="SOP0719_F07", label="Machine Operation Card")],
        display_order=18, source=sr(2),
    ),
    WorkflowStep(
        step_number=16, step_type=StepType.decision,
        label="DVP/Test Results ?",
        responsibility="Laboratory",
        description=[
            "QPR is generated and handed over to Design/Assembly (as per the product "
            "status) through SAP for regular parts.",
            "Post Countermeasure samples are again submitted for Validation.",
            "QPR reported to the department that submitted samples and LTR in lab.",
        ],
        inputs=["Testing results"],
        outputs=["Part not meeting customer expectation"],
        documented_information=["Quality Problem Report SOP 0802"],
        references=[StepReference(form_code=None, label="SOP 0802 Quality Problem Report")],
        display_order=19, source=sr(2),
    ),
    WorkflowStep(
        step_number=17, step_type=StepType.activity,
        label="Report preparation",
        responsibility="Laboratory",
        description=[
            "Tested specimens' photographs to be shown along with test results.",
            "Mahindra Validation report.",
        ],
        inputs=["Testing results and performance data"],
        outputs=["Lab testing reports"],
        documented_information=["Raw data and machine operation card"],
        display_order=20, source=sr(2),
    ),
    WorkflowStep(
        step_number=18, step_type=StepType.activity,
        label="Identification of suspected material",
        responsibility="Laboratory",
        description=["Suspected material is kept separately till c/ms finalization."],
        inputs=["QPR"],
        outputs=["Failure reported during lab testing"],
        documented_information=["Failure countermeasure"],
        references=[StepReference(form_code=None, label="SAPSERV009 - Lab Test Mgmt.")],
        display_order=21, source=sr(2),
    ),
    WorkflowStep(
        step_number=19, step_type=StepType.activity,
        label="Updating of the test schedule for layout inspection / Communication to customer",
        responsibility="CQA",
        description=["Customer is informed in case any suspected product is shipped."],
        inputs=["Failure countermeasure & corrected sample"],
        outputs=["Re-Validation Plan"],
        documented_information=["Customer specified format", "Telephonic", "Mail"],
        display_order=22, source=sr(2),
    ),
    WorkflowStep(
        step_number=20, step_type=StepType.activity,
        label="SOP-0809 PDQA & Product Layout",
        responsibility="CQA",
        description=["Layout inspection - as per MISP."],
        outputs=["Layout Inspection Report"],
        documented_information=["Layout inspection schedule."],
        references=[StepReference(form_code=None, label="SOP-0809 PDQA & Product Layout")],
        display_order=23, source=sr(2),
    ),
    WorkflowStep(
        step_number=21, step_type=StepType.activity,
        label="Release of monthly schedule for regular",
        responsibility="CQA",
        description=["Release of Annual Testing calendar and sample submission plan."],
        inputs=["Annual Routine Validation plan"],
        outputs=["Monthwise testing plan"],
        documented_information=["Annual testing calender"],
        display_order=24, source=sr(2),
    ),
    WorkflowStep(
        step_type=StepType.end, label="Finish",
        display_order=25, source=sr(2),
    ),
    WorkflowStep(
        step_type=StepType.connector, connector_label="B", label="B",
        display_order=26, source=sr(2),
    ),
]

workflow_transitions = [
    WorkflowTransition(from_step="Start", to_step=1, source=sr(1)),
    WorkflowTransition(from_step=1, to_step=2, source=sr(1)),
    WorkflowTransition(from_step=2, to_step=3, source=sr(1)),
    WorkflowTransition(from_step=3, to_step=4, source=sr(1)),
    WorkflowTransition(from_step=4, to_step=5, source=sr(1)),
    WorkflowTransition(from_step=5, to_step=6, source=sr(1)),
    WorkflowTransition(from_step=6, to_step=7, source=sr(1)),
    WorkflowTransition(from_step=7, to_step=8, source=sr(1)),
    WorkflowTransition(from_step=8, to_step="A", source=sr(1)),
    WorkflowTransition(from_step="A", to_step=9, source=sr(2)),
    WorkflowTransition(
        from_step=8, to_step="B", source=sr(1),
        needs_review=True,
        review_notes=(
            "Connector B sits beside A at the bottom of page 1, next to the side note "
            "'regular product (A product) should start from Here' — this looks like a "
            "bypass entry point for regular/A-product runs that skips steps 1-8, not a "
            "normal sequential exit from step 8. Cannot confirm direction from text "
            "alone; needs arrow-geometry check or SOP-owner confirmation."
        ),
    ),
    WorkflowTransition(
        from_step=21, to_step="Finish", source=sr(2),
    ),
    WorkflowTransition(
        from_step="Finish", to_step="B", source=sr(2),
        needs_review=True,
        review_notes=(
            "Connector B reappears right after Finish on page 2. Combined with the "
            "page-1 B/side-note, the most coherent reading is an annual-cycle loop: "
            "regular (A) product runs skip steps 1-8 each year and re-enter near step "
            "9 via B, exiting at Finish back to B for the next cycle. This is inferred "
            "from label position only — not verified against drawn arrow direction. "
            "Do not use this edge to answer questions until confirmed."
        ),
    ),
    WorkflowTransition(from_step=9, to_step=10, source=sr(2)),
    WorkflowTransition(from_step=10, to_step=11, source=sr(2)),
    WorkflowTransition(from_step=11, to_step=12, source=sr(2)),
    WorkflowTransition(from_step=12, to_step=13, source=sr(2)),
    WorkflowTransition(from_step=13, to_step=14, source=sr(2)),
    WorkflowTransition(from_step=14, to_step=15, source=sr(2)),
    WorkflowTransition(from_step=15, to_step=16, source=sr(2)),
    WorkflowTransition(from_step=16, to_step=17, condition="OK", source=sr(2)),
    WorkflowTransition(
        from_step=16, to_step=18, condition="NOT OK", source=sr(2),
        needs_review=True,
        review_notes=(
            "Step 18's input is literally 'QPR', matching the NOT OK branch's output — "
            "a strong label match, but the decision's NOT OK shape is annotated 'Refer "
            "SOP-0802 Internal QPR & SAPPTS001D - Internal QPR Handling', which may mean "
            "the NOT OK path hands off to an external SOP rather than continuing to "
            "step 18 in this document. Confirm against the rendered page before relying "
            "on this edge."
        ),
    ),
    WorkflowTransition(
        from_step=17, to_step=20, source=sr(2),
        needs_review=True,
        review_notes="Convergence point after the OK branch inferred from layout proximity, not a traced arrow.",
    ),
    WorkflowTransition(
        from_step=18, to_step=19, source=sr(2),
        needs_review=True,
        review_notes=(
            "Step 18's output ('Failure reported during lab testing') does not "
            "literally match step 19's input ('Failure countermeasure & corrected "
            "sample') — an intermediate countermeasure activity is implied but not "
            "captured as its own numbered step. Confirm with SOP owner."
        ),
    ),
    WorkflowTransition(
        from_step=19, to_step=20, source=sr(2),
        needs_review=True,
        review_notes="Convergence point after the NOT OK branch inferred from layout proximity, not a traced arrow.",
    ),
    WorkflowTransition(from_step=20, to_step=21, source=sr(2)),
]

document_references = [
    DocumentReference(form_code="SOP0719_F01", name="LAB TEST REQUISITION", retention_period="3 Years", responsibility="Lab", indexing_method="Soft/Hard", source=sr(3)),
    DocumentReference(
        form_code="SOP0719_F02", name="LAB TEST RECORD REGISTER", retention_period="3 Years (10 years)",
        responsibility="Lab", indexing_method="Soft/Hard", source=sr(3),
        needs_review=True, review_notes="Two retention figures given ('3 Years' and '10 years') — conflicting, confirm with document owner.",
    ),
    DocumentReference(
        form_code="SOP0719_F03", name="TEST REPORT", retention_period="Product Life+1 Year / 10 years",
        responsibility="Lab", indexing_method="Soft/Hard", source=sr(3),
        needs_review=True, review_notes="Two retention figures stacked, one in red text in the source (looks like an uncommitted correction) — confirm with document owner.",
    ),
    DocumentReference(form_code="SOP0719_F04", name="ANNUAL LAB TEST PLAN- Regular Products", retention_period="3 Years", responsibility="Lab", indexing_method="Soft/Hard", source=sr(3)),
    DocumentReference(
        form_code="SOP0719_F05", name="LAB MICROPLAN", retention_period="Product Life+1 Year / 3 years",
        responsibility="Lab", indexing_method="Soft/Hard", source=sr(3),
        needs_review=True, review_notes="Two retention figures given — conflicting, confirm with document owner.",
    ),
    DocumentReference(
        form_code="SOP0719_F06", name="DESIGN VALIDATION PLAN", retention_period="Product Life+1 Year / 3 years",
        responsibility="Lab", indexing_method="Soft/Hard", source=sr(3),
        needs_review=True, review_notes="Two retention figures given — conflicting, confirm with document owner.",
    ),
    DocumentReference(
        form_code="SOP0719_F07", name="MACHINE OPERATION CARD", retention_period="5 Years / 2 years",
        responsibility="Lab", indexing_method="Soft/Hard", source=sr(3),
        needs_review=True, review_notes="Two retention figures given — conflicting, confirm with document owner.",
    ),
    DocumentReference(
        form_code="SOP0719_F08", name="TESTING LABORATORY SCOPE", retention_period=None,
        responsibility="Lab", indexing_method="Soft/Hard", source=sr(3),
        needs_review=True, review_notes="Retention period left blank for this newly-added (Rev 04) form — flag to owner rather than invent a value.",
    ),
]

customer_requirements = [
    CustomerRequirement(
        customer="Mahindra",
        detail="Process Instructions. Product v/s Process parameter relationship matrix.",
        pfd_cell_reference="F (15-16) Page 2",
        source=sr(3),
        needs_review=True,
        review_notes=(
            "PFD cell reference names a row-range (15-16), not a single step — resolving "
            "this to an exact step number must go through review, not be guessed (this is "
            "the same failure mode the Approach Note flags for SOP-0705's CSR sheet: step "
            "numbers cited in supporting sheets can drift from the actual flowchart)."
        ),
    ),
    CustomerRequirement(
        customer="Mahindra",
        detail="Validation report.",
        pfd_cell_reference="F(23-24) Page 2",
        source=sr(3),
        needs_review=True,
        review_notes="Same as above — row-range reference, not a single step; resolve via review.",
    ),
]

risks = [
    RiskItem(
        issue="Resource utilization mapping.",
        risk="Loss of time, minimum use of facility, duplication of facility. Effective management of available facility and manpower.",
        control_reference="F (9-10) Page 1", source=sr(4),
    ),
    RiskItem(
        issue="Minimum qualification and level of lab associated considering future technologies.",
        risk="Need qualification and skill of associate people to be defined.",
        control_reference="F (15-16) Page 2", source=sr(4),
    ),
    RiskItem(
        issue="Lab preparation in view of future technology.",
        risk="Future technology roadmap sharing need with lab, lab resource upgradation and facility need identification not available.",
        control_reference="F (9-10) Page 1", source=sr(4),
    ),
    RiskItem(
        issue="Revenue generation.",
        risk="Lab facilities usage charges need to be decided. Robust/transparent system to be defined to avoid cost conflicts. Resource availability visibility to end user to avoid delay in test.",
        control_reference="F (9-10) Page 1", source=sr(4),
    ),
    RiskItem(
        issue="Updated Test standards and Regulation.",
        risk="Latest updates of test standards may impact repeat of test, causing time and money loss. Delay in readiness of DVP plan.",
        control_reference="F (15-16) Page 1", source=sr(4),
    ),
]

terms_data = [
    ("DVP", "Design Validation plan"),
    ("D, C, B, A-Product", (
        "D Product - Targeted Potential business but RFQ not received; "
        "C Product - RFQ received but PFS not signed; "
        "B Product - PFS signed but handover to production alongwith complete documents not done; "
        "A Product - Regular production started"
    )),
    ("MDS", "Master Development Schedule"),
    ("QPR", "Quality Problem Report"),
    ("MRSP", "Mid Range Sales Plan"),
    ("ISO/IEC", "International Organization for Standardization/International Electrotechnical Commission"),
    ("CFT", "Cross Functional Team"),
    ("QA", "Quality Assurance"),
    ("SQA", "Supplier Quality Assurance"),
    ("Mktg.", "Marketing"),
    ("P.E.", "Production Engineering"),
    ("CQA", "Customer Quality Assurance"),
    ("PDQA", "Pre-Dispatch Quality Audit"),
    ("Lab.", "Laboratory"),
]
terms = [Term(abbreviation=a, expansion=e, source=sr(5)) for a, e in terms_data]

revision_history_data = [
    (1, "01.04.2021", "00", "SOP 0719", "LABORATORY MANAGEMENT AND DVP", "Released first time"),
    (2, "01.08.2022", "01", "SOP 0719", "LABORATORY MANAGEMENT AND DVP", "Updated for New Company Name & Logo (Uno Minda Limited)"),
    (3, "01.08.2022", "01", "SOP0719-F01", "LAB TEST REQUISITION", "Updated for New Company Name & Logo (Uno Minda Limited)"),
    (4, "01.08.2022", "01", "SOP0719-F02", "LAB TEST RECORD REGISTER", "Updated for New Company Name & Logo (Uno Minda Limited)"),
    (5, "01.08.2022", "01", "SOP0719-F03", "TEST REPORT", "Updated for New Company Name & Logo (Uno Minda Limited)"),
    (6, "01.08.2022", "01", "SOP0719-F04", "ANNUAL LAB TEST PLAN- Regular Products", "Updated for New Company Name & Logo (Uno Minda Limited)"),
    (7, "01.08.2022", "02", "SOP0719-F05", "LAB MICROPLAN", "Updated for New Company Name & Logo (Uno Minda Limited)"),
    (8, "01.08.2022", "01", "SOP0719-F06", "DESIGN VALIDATION PLAN", "Updated for New Company Name & Logo (Uno Minda Limited)"),
    (9, "01.08.2022", "01", "SOP0719-F07", "MACHINE OPERATION CARD", "Updated for New Company Name & Logo (Uno Minda Limited)"),
    (10, "24.04.2024", "01", "SOP 0719", "PFD", "PFD updated in accordance with OBT 2.0"),
    (11, "01.05.2024", "02", "SOP 0719", "LABORATORY MANAGEMENT AND DVP.", "S.O.P PFD updated (As per latest changes in OBT 2.0 / Adequacy: Input/output, Responsibility, Description of activity)."),
    (12, "01.07.2024", "03", "SOP 0719", "LABORATORY MANAGEMENT AND DVP.", (
        "S.O.P Updated: Simplification of S.O.P. 1. Removal of Turtle diagram from S.O.P. "
        "2. PURPOSE, SCOPE, PROCESS OWNER details mentioned in Turtle moved to PFD. "
        "3. Removed Performance Indicators from ROA sheet, ref. link with SQPCDM MIS (6M wise). "
        "4. Re-sequencing of Sheets: 1. PFD, 2. References, 3. ROA, 4. Abbreviations, 5. Revision History."
    )),
    (13, "01.04.2026", "00", "SOP0719/F08", "TESTING LABORATORY SCOPE", "Newly Added."),
    (14, "01.04.2026", "04", "SOP 0719", "LABORATORY MANAGEMENT AND DVP.", (
        "S.O.P Updated: 1. PFD step no. 2 linkage marked for LABORATORY SCOPE. "
        "2. Revision History updated for SOP0719/F08."
    )),
]
revision_history = [
    RevisionHistoryEntry(
        serial_no=n, date=d, revision_no=rn, doc_no=dn, doc_title=dt,
        amendment_detail=amend, source=sr(6),
    )
    for n, d, rn, dn, dt, amend in revision_history_data
]

metadata = ExtractionMetadata(
    source_pdf=SRC,
    page_count=6,
    extraction_model="claude-sonnet-5 (manual stand-in for vision extraction pass)",
    page_types={
        1: "flow_page", 2: "flow_page", 3: "reference_table",
        4: "risk_matrix", 5: "glossary", 6: "revision_history",
    },
)

extraction = SopExtraction(
    document=document,
    document_version=document_version,
    workflow_steps=workflow_steps,
    workflow_transitions=workflow_transitions,
    side_notes=side_notes,
    document_references=document_references,
    customer_requirements=customer_requirements,
    risks=risks,
    opportunities=[],
    terms=terms,
    revision_history=revision_history,
    metadata=metadata,
)

if __name__ == "__main__":
    out_path = Path(__file__).parent / "extracted" / "SOP-0719_rev04.json"
    out_path.parent.mkdir(exist_ok=True)
    out_path.write_text(extraction.model_dump_json(indent=2))
    print(f"Wrote {out_path}")

    flagged = (
        [("workflow_step", s.step_number or s.connector_label or s.step_type, s.review_notes)
         for s in extraction.workflow_steps if s.needs_review]
        + [("transition", f"{t.from_step}->{t.to_step}", t.review_notes)
           for t in extraction.workflow_transitions if t.needs_review]
        + [("document_reference", d.form_code, d.review_notes)
           for d in extraction.document_references if d.needs_review]
        + [("customer_requirement", c.customer, c.review_notes)
           for c in extraction.customer_requirements if c.needs_review]
        + [("side_note", sn.text[:40], sn.review_notes) for sn in extraction.side_notes]
    )
    print(f"\n{len(flagged)} records flagged needs_review:")
    for kind, ident, note in flagged:
        print(f"  [{kind}] {ident}: {note}")
