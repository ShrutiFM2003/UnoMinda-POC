"""
The real extraction step (Approach Note section 4.1 step 3): render an SOP
PDF's pages to images and have the Azure OpenAI chat deployment configured
in app.llm_config read the flowchart the way a process engineer does —
boxes, arrows, decision diamonds, connectors — not just the table text,
returning JSON constrained to `extraction_schema.RawSopExtraction`.

Note: AZURE_OPENAI_DEPLOYMENT must point to a vision-capable chat model
(e.g. gpt-4o, gpt-4.1) — a text-only deployment cannot read the PDF pages.
"""

from __future__ import annotations

import base64
from pathlib import Path

import pymupdf

from app.models.extraction_schema import RawSopExtraction, to_sop_extraction
from app.llm_config import get_client, get_settings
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
- Walk the flow column top to bottom, left page to right page. Each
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
- A box with no step number next to it, attached near another step, is
  a side note (e.g. a bypass condition like "if X not applicable, skip
  to here") — capture it as a side note tied to the nearest step, do
  not invent a step number for it.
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
    settings = get_settings()
    client = get_client()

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

    return to_sop_extraction(
        parsed,
        source_pdf=pdf_path.name,
        extraction_model=settings.chat_deployment,
    )
