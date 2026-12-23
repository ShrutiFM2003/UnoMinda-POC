"""
The real extraction step (Approach Note section 4.1 step 3): render an SOP
PDF's pages to images and have the Azure OpenAI chat deployment configured
in app.llm_config read the flowchart the way a process engineer does —
boxes, arrows, decision diamonds, connectors — not just the table text,
returning JSON constrained to `extraction_schema.RawSopExtraction`.

A second, narrower vision pass (`_verify_extraction`) then re-checks that
result against the same page images, specifically looking for a box the
first pass skipped, and any correction it finds is merged in automatically
(`_apply_verification`) before the result is returned.

Note: AZURE_OPENAI_DEPLOYMENT must point to a vision-capable chat model
(e.g. gpt-4o, gpt-4.1) — a text-only deployment cannot read the PDF pages.
"""

from __future__ import annotations

import base64
from pathlib import Path

import pymupdf

from app.models.extraction_schema import RawSopExtraction, VerificationResult, to_sop_extraction
from app.llm_config import get_extraction_client, get_extraction_settings
from app.models.schema import SopExtraction

_RENDER_DPI = 200
# A true-A3 page rendered at the same DPI as A4 has ~2x the pixel area —
# confirmed live: three 10-page A3-format SOPs each sent ~5-6MB of base64
# image data in one vision call and ran 10-15+ min (some timing out) versus
# a few minutes for a similarly-sized A4 document. Cap the long edge so an
# oversized page gets a lower DPI instead of ballooning the payload; a
# normal A4/letter page stays at the full _RENDER_DPI (its long edge is
# already under this cap, so min() leaves it unchanged).
_MAX_LONG_EDGE_PX = 2400

EXTRACTION_PROMPT = """\
You are reading one revision of a controlled SOP (Standard Operating
Procedure) PDF for an automotive supplier. Read it the way a process
engineer would, not as plain text: the "Process Flow Map" column is a
flowchart (boxes, arrows, a decision diamond, lettered page connectors
like "A"/"B"), not just more table text, and you must reconstruct its
structure, not transcribe it.

For every page, work out: the document header fields (code, title,
revision number/date, purpose, scope, process owner, IATF clause
numbers); which page is a flow page vs. a reference/forms table, risk
matrix, glossary, SLA matrix, or revision history; and extract each
accordingly.

After reading every page, also write two document-level fields that
don't come from any single page: a `summary` — 2-4 plain-English
sentences describing what the whole document covers end to end (the
process it governs, from start to finish, and what kind of document it
is), written for someone deciding whether to open it, not a copy of the
printed Purpose field — and `key_points` — 5-10 short bullet points
giving the most important facts at a glance: the overall process in
brief, its major stages, any standout risks, and any critical customer
requirements. Base both only on what you actually read on the pages;
key_points is a highlights list, not a restatement of every workflow
step.

For flow pages specifically:
- GOVERNING RULE, above every other instruction below: a workflow_transition
  exists only where you can point to an actual drawn line with an
  arrowhead connecting two shapes, followed in the direction the
  arrowhead points. The SL.No/step-number column and a box's vertical
  position in the table tell you nothing about what connects to what —
  they only supply the number to print on that step's own label.
  Consecutive step numbers (step 6 directly above step 7), or two boxes
  simply sitting next to or below each other, are NEVER by themselves
  evidence of a direct transition between them. A real flow routinely
  forks, skips numbers, detours through a dead-end reference box, or
  merges — so treat "step N connects straight to step N+1" as something
  you must find a specific arrow to justify, not as the default you fall
  back to when a page doesn't obviously match one of the named patterns
  below. When you are about to emit step N -> step N+1, first find the
  line leaving N's box and trace it with your eyes to whatever shape its
  arrowhead actually enters — only emit that transition if the shape it
  lands on is in fact step N+1; if the line forks, detours, or lands
  somewhere else, follow the rules below instead.
- Walk the flow column top to bottom, left page to right page, to locate
  every shape on the page — this ordering is only a convenient way to
  make sure you notice every box, diamond and connector; it is not
  evidence of how they connect. Each
  shape is a node: Start, an activity (has a step number in the
  adjoining column), a decision (a diamond, with 2+ labelled outgoing
  branches such as "OK"/"NOT OK"), a lettered connector (a small
  circle/oval with just a letter), or Finish. A connector is purely a
  page-layout device — the real flow didn't fit on one page, so the
  diagram exits one page through a lettered circle and re-enters
  through the matching letter elsewhere (sometimes through more than
  one connector in a row, e.g. a loop-back from Finish into an earlier
  step). A connector is never a real step: it has no action, owner or
  output, and it must NOT be emitted as its own workflow_step or
  appear as a from_step/to_step value. Instead, trace straight through
  every connector in the chain and emit exactly one workflow_transition
  directly between the real nodes (a numbered step, a decision, Start,
  or Finish, or an unnumbered side-branch box per the next bullet) on
  either end, carrying over any condition label. You may still note a
  connector's letter in a side note's nearest_connector_label if that
  helps tie a nearby annotation to the right spot, but the transition
  graph itself must contain only real nodes.
- A box with no step number next to it, attached near another step and
  carrying no flow impact of its own (e.g. a reference to an external
  system/schedule, a timing/SLA aside, a label naming what a nearby
  arrow means), is a side note — capture it as a side note, and always
  set its nearest_step_number to the step number it is visually
  attached to; never leave nearest_step_number null when a specific
  step is identifiable from its position on the page. Do not invent a
  step number for the side note itself.
- A bypass/skip condition (e.g. "if X not applicable, skip to here", "if
  Proto is not Applicable") is NOT just a side note — it marks a real
  conditional branch: a drawn or clearly implied arrow that skips one or
  more steps under that condition. For this case you must do BOTH: (1)
  capture the condition text as a side note, tied to the nearest step,
  same as above, AND (2) separately emit the branch itself as its own
  workflow_transition — from_step is the step the bypass branches off
  of, to_step is the step it rejoins at (the step the skip arrow actually
  points into), and condition is the bypass text itself (e.g. "if Proto
  is not Applicable"). Do not record a bypass condition only as an
  unanchored side note with no matching transition — that leaves the
  branch invisible in the reconstructed flow. If you cannot tell exactly
  which two steps it connects from what is drawn, still emit your best
  single reading as the transition, but set its uncertain=true and give
  a specific uncertainty_note — never omit the transition entirely just
  because the exact endpoints take inference.
- Some rows fan out into two or more boxes drawn side by side under one
  shared step number (one row in the SL.No/step column, e.g. "Lab
  Validation" / "Fitment Trial (If Required)" / "Field Trial (If
  Required)" all under step 20) — concurrent alternative activities, not
  a decision (no diamond, no OK/NOT OK branch labels) and not a brief
  side note (each box has its own full description/input/output, not a
  one-line aside). Tell this apart from a true side note by its own
  drawn arrows: if a box has its own arrow in from the row above and its
  own arrow out to the row below, it is a real parallel step, however
  short its text. Emit every one of these boxes as its own
  workflow_step (activity, step_number left null since none of them is
  individually numbered — the printed number belongs to the row as a
  whole, not to any one box in it) and emit the full fan-out and fan-in
  as their own transitions: one hop from the common predecessor into
  each box (using that box's own text as the to_step), and one hop from
  each box into the common successor (using that box's own text as the
  from_step) — never a single transition that jumps straight from
  predecessor to successor and skips the parallel boxes, and never
  collapse them into one combined step.
- Many flow pages draw TWO sub-columns side by side within the Process
  Flow Map column: a primary column (the main numbered sequence) and a
  secondary column beside it (unnumbered boxes forming an alternate
  path, e.g. a decision's non-default branch such as "NOT OK", or a
  failure/exception-handling path). Trace each column independently by
  following its own drawn arrows:
  - The primary column's numbered steps chain straight to the next
    numbered box below them. A decision's default/pass branch
    continues the primary column; do not let a box drawn in the
    secondary column interrupt or redirect that chain, even if it sits
    in the same row as the next numbered step.
  - The secondary column's unnumbered boxes form their own ordered
    chain (box 1 -> box 2 -> ...), read top to bottom by their own
    arrows, exactly like side notes with a sequence. Each box in that
    chain is a real node of its own: emit it as its own
    workflow_transition hop using the box's own text as the from_step
    or to_step value (e.g. decision --"NOT OK"--> "box 1 text", "box 1
    text" -> "box 2 text", ...), never a single transition that jumps
    straight from the decision (or other branch point) to wherever the
    chain eventually merges back in — that skips every box in between
    and must not be done even as a simplification. You may also record
    each box as a side note (for context/citation), but the side note
    alone is not enough — the chain must still appear in
    workflow_transitions, with every box in it, or it will be invisible
    in the rendered flow. Follow the chain until it visibly merges back
    into the primary column via a drawn arrow entering a later numbered
    step — emit that arrow as its own workflow_transition (from the
    last secondary-column box into that numbered step), so the two
    paths are shown reconverging. Do not assume the secondary chain
    dead-ends just because it has no step numbers of its own, and do
    not drop any box in it for looking like a minor/administrative
    aside (e.g. "refer to SOP X" or "report to department Y") — every
    box that has its own arrow in and out is a real hop, not a footnote.
  - Never give a decision branch's transition a numbered step as its
    target unless a drawn arrow actually enters that numbered box
    directly. If the arrow instead enters an adjacent unnumbered box,
    the transition's target is that unnumbered box, not the numbered
    step beside it — even though they're drawn in the same table row.
- A plain activity box (not a decision diamond) can still fork into two
  paths via an ordinary T-junction on its outgoing line: one branch
  continues straight down, skipping one or more rows, into a LATER
  numbered step; the other branch turns aside into a nearby box — often
  a numbered one — that has no drawn arrow leaving it at all (a common
  case: a box whose text is just a cross-reference to another SOP, e.g.
  "SOP-0710 New Supplier Evaluation, Selection & Approval", sitting
  between the forking step and the step the straight line actually
  reaches). When you see a T-junction like this, emit BOTH paths as
  their own workflow_transition from the forking step — one into the
  box it turns aside into, and one directly into the later numbered
  step the straight line reaches. Do NOT render this as a single chain
  (forking step -> aside box -> later step) unless a drawn arrow
  genuinely leaves the aside box and enters the later step; a dead-end
  reference box must not be spliced into the main sequence just because
  it is drawn between two steps that are numbered consecutively. Before
  adding step N -> step N+1 as a direct, sequential hop, always check
  whether step N's arrow actually forks like this instead of running
  straight into N+1.
- Emit one workflow_transition per outgoing path from every real node,
  including every decision branch, every loop-back, every bypass, and
  every secondary-column hop and merge point — but, per the connector
  rule above, never a transition that starts or ends on a connector
  letter itself; resolve through it to the real node on the other side.
- For each activity/decision step, also pull its Input Required,
  Responsibility, Description of activity, Output expected, Documented
  Information, and Methods/Criteria columns, verbatim, and the codes of
  any form/procedure/record it cites (e.g. "SOP0719_F01"). The
  Description of activity column is normally written as separate
  bullet points/sentences within the cell — return it as a list with
  one array item per bullet/sentence, in the order printed, not as one
  combined paragraph.
- A page may carry a standalone "SLA & Escalation Matrix" (or similar)
  table: one row per activity/issue, each naming an initial responsible
  role and SLA, then one or more escalation rungs (a role plus how long
  before escalating to it, e.g. "+2 days -> Business Materials Head",
  then "-> Business Head"). Extract every row as its own
  sla_matrix_entry — do not just record the page as a "sla_matrix" page
  type and stop, and do not fold these rows into risks, opportunities,
  or document_references. Tables seen so far use 2 or 3 escalation
  levels; list however many the row actually prints, in order, rather
  than assuming a fixed count.
- An SLA or timing note can also appear inline, next to or inside a
  single flow-page step's own box (e.g. "SLA for raising RFQ to
  Supplier after receiving Drg. - within 3 Days" printed right under
  that step's activity text) rather than in a separate matrix table.
  This is NOT an sla_matrix_entry (it has no escalation ladder) — it
  belongs on that step: append it as its own item in the step's
  `description` list (or, if it's physically a separate box with no
  step number of its own, capture it as a side note tied to the nearest
  step instead). Read every line printed in and around a step's box,
  not just its main activity sentence — a short SLA/timing aside is
  real content, not decoration, and dropping it silently is a known
  failure mode confirmed live on this kind of document.
- Any page may carry a standalone heading or banner title that applies
  to a whole table or section rather than to one row within it — e.g.
  "RISK AND OPPORTUNITY ASSESSMENT (Reviewed once in 12 months)" above
  the risk/opportunity tables, or a similar section title elsewhere.
  Capture every one of these verbatim, including any cadence, scope, or
  owner it states, as its own page_heading entry. Do not skip one just
  because its wording isn't repeated in any individual row you also
  extract, and do not paraphrase it. This does not include ordinary
  column headers within a table (e.g. "ISSUE", "RISK", "CONTROL
  REFERENCE") — only a title/banner for the table or section as a whole.
- Final self-check before you finalize workflow_transitions: go through
  every transition you are about to emit between two numbered steps. For
  each one, confirm again, by looking at the actual page image, that you
  can point to the specific drawn arrowhead that justifies it — not that
  the two step numbers merely happen to be consecutive. Pay particular
  attention to any step whose own box text is itself a bare cross-
  reference to another document/SOP (a strong sign it is a dead-end
  branch box per the T-junction rule above, not a sequential hop), and to
  any step that sits visually offset from the main column rather than
  directly in line with it.

Rules:
- Never invent or guess. If an abbreviation's expansion is not written
  in the document, leave it null — do not use outside knowledge to
  fill it in.
- If you are inferring a connection (e.g. a bypass's exact entry point,
  which branch a box belongs to) from layout/proximity rather than a
  arrow or line you can actually see drawn, still include your best
  answer, but set uncertain=true and explain specifically what is
  unclear in uncertainty_note. Do not silently resolve genuine
  ambiguity.
- If two cells conflict (e.g. two different retention periods for the
  same form), capture both of them as written (e.g. "3 Years / 10
  years") rather than picking one.
- Step numbers must be read from the printed step-number column, not
  inferred from reading order.


"""

# A second, narrower vision pass run after the first, full extraction
# (Approach Note step 3's own single read occasionally skips a box in a
# dense flow diagram — confirmed live on SOP-702R, which dropped two real
# steps between "Receive the micro planning from Stakeholders" and
# "Preparation of review minutes"). Rather than re-reading the whole
# document from scratch (2x cost, still needs a diff step to find what
# changed), this pass hands the model its own first-pass step/transition
# list alongside the same page images and asks it to specifically check
# for boxes it skipped — a much narrower, cheaper comparison task.
VERIFICATION_PROMPT = (
    EXTRACTION_PROMPT
    + """
--- SECOND PASS: VERIFICATION ---

You already read this SOP once and produced the workflow step/transition
list shown below. This is a second, targeted pass over the same page
images — not a redo from scratch — to check that list for completeness.
Apply all the same rules above (connectors are never steps, trace
secondary/side-branch columns as their own chained hops, never invent or
guess) while comparing the list against what is actually drawn.

Look only for:
- A box drawn in a Process Flow Map column that has no matching entry in
  the known step list (most often: a box sitting between two steps the
  list shows as directly connected, e.g. the list has step 6 -> step 7
  directly, but the diagram actually draws one or more boxes between
  them).
- A drawn arrow that is missing from the known transition list.
- A known transition that is wrong because it skips over a box you can
  see drawn between its two endpoints — if so, add the correct hop(s)
  through that box to missing_transitions AND list the skipping
  transition in removed_transitions, so it isn't kept alongside the new,
  correct path.
- A known transition between two steps whose numbers are simply
  consecutive (step N -> step N+1) that was recorded WITHOUT actually
  confirming a drawn arrow runs directly between those two shapes.
  Re-check every such transition against the page image specifically: if
  N's real outgoing line instead forks (one branch skipping ahead to a
  later step, another detouring into a dead-end box such as a bare
  cross-reference to another SOP, per the T-junction rule above), or
  lands on a different box entirely, the known transition is wrong — add
  the correct path(s) to missing_transitions and list the wrong one in
  removed_transitions.

Do not re-report anything already correctly in the list below, and do not
rename or restate existing steps. If, after careful comparison, everything
below already matches the diagram, set complete=true and leave every list
empty.

Known steps (step_number | step_type | label | page):
{step_summary}

Known transitions (from -> to [condition] | page):
{transition_summary}
"""
)


def _summarize_for_verification(raw: RawSopExtraction) -> tuple[str, str]:
    step_lines = [
        f"{s.step_number if s.step_number is not None else '(unnumbered)'} | {s.step_type} | "
        f"{s.label} | p.{s.page_number}"
        for s in raw.workflow_steps
    ]
    transition_lines = [
        f"{t.from_step} -> {t.to_step}" + (f" [{t.condition}]" if t.condition else "") + f" | p.{t.page_number}"
        for t in raw.workflow_transitions
    ]
    return "\n".join(step_lines) or "(none)", "\n".join(transition_lines) or "(none)"


def _verify_extraction(
    client, settings, page_images: list[dict], raw: RawSopExtraction
) -> VerificationResult | None:
    step_summary, transition_summary = _summarize_for_verification(raw)
    kwargs = {}
    if settings.reasoning_effort:
        kwargs["reasoning_effort"] = settings.reasoning_effort

    try:
        response = client.beta.chat.completions.parse(
            model=settings.chat_deployment,
            messages=[
                {
                    "role": "system",
                    "content": VERIFICATION_PROMPT.format(
                        step_summary=step_summary, transition_summary=transition_summary
                    ),
                },
                {"role": "user", "content": page_images},
            ],
            response_format=VerificationResult,
            **kwargs,
        )
        return response.choices[0].message.parsed
    except Exception:
        # Best-effort safety net, not the extraction of record — if this
        # pass fails for any reason (timeout, rate limit, bad parse),
        # ingestion still proceeds with the first pass's result rather than
        # failing the whole upload over it.
        return None


def _apply_verification(raw: RawSopExtraction, verification: VerificationResult | None) -> RawSopExtraction:
    if not verification or (
        not verification.missing_steps
        and not verification.missing_transitions
        and not verification.removed_transitions
    ):
        return raw

    removed_pairs = {(r.from_step, r.to_step) for r in verification.removed_transitions}
    kept_transitions = [t for t in raw.workflow_transitions if (t.from_step, t.to_step) not in removed_pairs]

    return raw.model_copy(
        update={
            "workflow_steps": raw.workflow_steps + verification.missing_steps,
            "workflow_transitions": kept_transitions + verification.missing_transitions,
        }
    )


def _render_pages(pdf_path: Path) -> tuple[list[dict], int]:
    """Each SOP page becomes one base64 PNG image block for the vision
    model, labelled with its page number so citations stay traceable."""
    doc = pymupdf.open(pdf_path)
    try:
        page_count = doc.page_count
        content: list[dict] = []
        for i in range(page_count):
            page = doc[i]
            long_edge_in = max(page.rect.width, page.rect.height) / 72
            dpi = min(_RENDER_DPI, round(_MAX_LONG_EDGE_PX / long_edge_in))
            pixmap = page.get_pixmap(dpi=dpi)
            b64 = base64.b64encode(pixmap.tobytes("png")).decode("ascii")
            content.append({"type": "text", "text": f"--- Page {i + 1} ---"})
            content.append(
                {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}}
            )
        return content, page_count
    finally:
        doc.close()


def extract_sop(pdf_path: Path | str) -> SopExtraction:
    pdf_path = Path(pdf_path)
    settings = get_extraction_settings()
    client = get_extraction_client()

    page_images, page_count = _render_pages(pdf_path)

    kwargs = {}
    if settings.reasoning_effort:
        kwargs["reasoning_effort"] = settings.reasoning_effort

    response = client.beta.chat.completions.parse(
        model=settings.chat_deployment,
        messages=[
            {"role": "system", "content": EXTRACTION_PROMPT},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": f"This SOP PDF has {page_count} pages."},
                    *page_images,
                ],
            },
        ],
        response_format=RawSopExtraction,
        **kwargs,
    )

    parsed = response.choices[0].message.parsed
    if parsed is None:
        raise RuntimeError("Azure OpenAI did not return a parsed structured result")

    verification = _verify_extraction(client, settings, page_images, parsed)
    parsed = _apply_verification(parsed, verification)

    return to_sop_extraction(
        parsed,
        source_pdf=pdf_path.name,
        extraction_model=settings.chat_deployment,
    )
