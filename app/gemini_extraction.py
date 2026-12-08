"""
The real extraction step (Approach Note section 4.1 step 3): upload an SOP
PDF to Gemini and have it read the flowchart the way a process engineer
does — boxes, arrows, decision diamonds, connectors — not just the table
text, returning JSON constrained to `gemini_schema.GeminiSopExtraction`.
"""

from __future__ import annotations

from pathlib import Path

from google import genai
from google.genai import types

from app.gemini_schema import GeminiSopExtraction, to_sop_extraction
from app.schema import SopExtraction

DEFAULT_MODEL = "gemini-3.5-flash"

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

For flow pages specifically:
- Walk the flow column top to bottom, left page to right page. Each
  shape is a node: Start, an activity (has a step number in the
  adjoining column), a decision (a diamond, with 2+ labelled outgoing
  branches such as "OK"/"NOT OK"), a lettered connector (a small
  circle/oval with just a letter — these always come in pairs: one
  page's exit, another page's entry for the same letter), or Finish.
- A box with no step number next to it, attached near another step or
  connector, is a side note (e.g. a bypass condition like "if X not
  applicable, skip to here") — capture it as a side note tied to the
  nearest step/connector, do not invent a step number for it.
- Emit one workflow_transition per outgoing path from every node,
  including every decision branch, every loop-back, every bypass, and
  both halves of every connector pairing.
- For each activity/decision step, also pull its Input Required,
  Responsibility, Description of activity, Output expected, Documented
  Information, and Methods/Criteria columns, verbatim, and the codes of
  any form/procedure/record it cites (e.g. "SOP0719_F01"). The
  Description of activity column is normally written as separate
  bullet points/sentences within the cell — return it as a list with
  one array item per bullet/sentence, in the order printed, not as one
  combined paragraph.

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


def extract_sop(
    pdf_path: Path | str,
    *,
    api_key: str,
    model: str = DEFAULT_MODEL,
) -> SopExtraction:
    pdf_path = Path(pdf_path)
    client = genai.Client(api_key=api_key)

    uploaded = client.files.upload(file=str(pdf_path))

    response = client.models.generate_content(
        model=model,
        contents=[uploaded, EXTRACTION_PROMPT],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=GeminiSopExtraction,
        ),
    )

    gemini_result = response.parsed
    if gemini_result is None:
        gemini_result = GeminiSopExtraction.model_validate_json(response.text)

    return to_sop_extraction(
        gemini_result,
        source_pdf=pdf_path.name,
        extraction_model=model,
    )
