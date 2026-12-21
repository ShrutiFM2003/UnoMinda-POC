"""
Build retrievable text chunks from a validated `SopExtraction` (Approach
Note section 4.2: embeddings of step descriptions, risks, glossary and CSR
text; section 5: "one chunk per step with metadata filters").

Each chunk is plain text plus the metadata needed to filter a semantic
search and to cite the hit back to its SOP/step/page.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.models.schema import SopExtraction, StepType, WorkflowTransition


@dataclass
class Chunk:
    # Content types describe the SOP's own process (what it says) —
    # "step" | "risk" | "opportunity" | "sla_matrix" | "term" |
    # "customer_requirement" | "side_note" | "document_reference".
    # "revision_history" and
    # "document_header" are different in kind, not just another entry in
    # that list: they're document-control/cover-page metadata — who changed
    # this document and when, and its purpose/scope/process owner — not
    # part of what the process itself says to do. They're chunked and
    # embedded the same way so they're still searchable, but keep that
    # distinction in mind if retrieval is ever tuned per chunk_type (e.g.
    # excluding them from a content-only ranking), since they answer a
    # different kind of question ("what changed in rev 03", "who owns this
    # process") than every other type here.
    chunk_type: str
    text: str
    page_number: int
    ref_step_number: int | None = None


def _index_transitions(
    transitions: list[WorkflowTransition],
) -> tuple[dict[int | str, list[WorkflowTransition]], dict[int | str, list[WorkflowTransition]]]:
    from_map: dict[int | str, list[WorkflowTransition]] = {}
    to_map: dict[int | str, list[WorkflowTransition]] = {}
    for t in transitions:
        from_map.setdefault(t.from_step, []).append(t)
        to_map.setdefault(t.to_step, []).append(t)
    return from_map, to_map


def _step_label(key: int | str) -> str:
    return f"step {key}" if isinstance(key, int) else str(key)


def _walk_forward(key: int | str, from_map: dict, visited: set | None = None) -> int | str:
    """Follow from_step->to_step hops through unnumbered side-branch boxes
    (e.g. a secondary NOT-OK column) until reaching a numbered step, Start
    or Finish, so a step's "Leads to" summary names the real destination
    rather than stopping on an intermediate hop. Stops early (returning
    the hop reached so far) if a link is ambiguous (not exactly one
    outgoing transition) or a cycle is detected."""
    visited = visited or set()
    while isinstance(key, str) and key not in ("Start", "Finish") and key not in visited:
        visited.add(key)
        further = from_map.get(key, [])
        if len(further) != 1:
            break
        key = further[0].to_step
    return key


def _walk_backward(key: int | str, to_map: dict, visited: set | None = None) -> int | str:
    """Mirror of `_walk_forward` for tracing a "Preceded by" chain back
    through unnumbered side-branch boxes to its real origin."""
    visited = visited or set()
    while isinstance(key, str) and key not in ("Start", "Finish") and key not in visited:
        visited.add(key)
        further = to_map.get(key, [])
        if len(further) != 1:
            break
        key = further[0].from_step
    return key


def _outgoing(key: int | str, from_map: dict) -> list[tuple[int | str, str | None]]:
    """(target, condition) for each path out of a step, resolved through
    any unnumbered side-branch chain so the flow reads continuously."""
    return [(_walk_forward(t.to_step, from_map), t.condition) for t in from_map.get(key, [])]


def _incoming(key: int | str, to_map: dict) -> list[tuple[int | str, str | None]]:
    return [(_walk_backward(t.from_step, to_map), t.condition) for t in to_map.get(key, [])]


def document_header_chunk(version) -> Chunk | None:
    """Purpose/scope/process owner/IATF clauses are extracted onto
    `document_version` (the cover-page header fields), not onto any
    workflow step — so unlike every other chunk type above, nothing here
    ever turned them into a retrievable passage. The model was then asked
    to answer "who is the process owner" or "what is the scope" from
    context that never contained the answer, and (correctly, per its own
    instructions) said it couldn't find it — confirmed live against the
    evaluation run: process-owner/scope/purpose questions failed with the
    exact content present in Postgres but absent from every retrieved
    chunk. One chunk per document version puts these header fields in
    context like anything else, citable the same way. No source page is
    tracked for them in the schema (unlike every other extracted item),
    so this always cites p.1 — the cover page these fields are printed
    on in every SOP seen so far.

    Duck-typed on purpose/scope/process_owner/iatf_clauses so it also
    accepts a stored `app.models.db_models.DocumentVersion` row directly —
    used by `ingestion.backfill_document_header_chunks` to add this chunk
    for document versions that were indexed before it existed, without a
    fresh extraction.
    """
    lines = []
    if version.process_owner:
        lines.append(f"Process owner: {version.process_owner}")
    if version.purpose:
        lines.append(f"Purpose: {version.purpose}")
    if version.scope:
        lines.append(f"Scope: {version.scope}")
    if version.iatf_clauses:
        lines.append("IATF clauses: " + ", ".join(version.iatf_clauses))
    if not lines:
        return None
    return Chunk(chunk_type="document_header", text="\n".join(lines), page_number=1)


def sla_matrix_chunk(entry) -> Chunk:
    """One chunk per SLA matrix row (app.models.schema.SlaMatrixEntry) —
    duck-typed the same way as document_header_chunk, so a one-off backfill
    script can build the same chunk from hand-verified source-PDF data
    without needing a full extraction run."""
    lines = [f"Activity: {entry.activity}"]
    if entry.responsible_role:
        lines.append(f"Responsible: {entry.responsible_role}")
    if entry.initial_sla:
        lines.append(f"SLA: {entry.initial_sla}")
    if entry.escalation_steps:
        rungs = [
            step.role + (f" ({step.sla})" if step.sla else "") for step in entry.escalation_steps
        ]
        lines.append("Escalation: " + " -> ".join(rungs))
    return Chunk(chunk_type="sla_matrix", text="\n".join(lines), page_number=entry.source.page_number)


def build_chunks(extraction: SopExtraction) -> list[Chunk]:
    chunks: list[Chunk] = []
    from_map, to_map = _index_transitions(extraction.workflow_transitions)

    header = document_header_chunk(extraction.document_version)
    if header is not None:
        chunks.append(header)

    for s in extraction.workflow_steps:
        if s.step_type not in (StepType.activity, StepType.decision):
            continue  # start/finish/connector nodes carry no searchable content

        lines = [f"Step {s.step_number}: {s.label}" if s.step_number is not None else s.label]
        if s.responsibility:
            lines.append(f"Responsibility: {s.responsibility}")
        if s.description:
            lines.append("Description: " + " ".join(s.description))
        if s.inputs:
            lines.append("Input required: " + "; ".join(s.inputs))
        if s.outputs:
            lines.append("Output expected: " + "; ".join(s.outputs))
        if s.methods_criteria:
            lines.append(f"Methods/Criteria: {s.methods_criteria}")
        if s.references:
            lines.append(
                "References: " + "; ".join(r.label for r in s.references)
            )

        # An unnumbered step (e.g. a secondary-column box, or one of several
        # parallel/alternative boxes sharing one step number in the source
        # table) is still referenced in workflow_transitions — just by its
        # own label text instead of a number. Resolve "Leads to"/"Preceded
        # by" through that same key, or an unnumbered step's chunk would
        # silently lose its place in the flow.
        key = s.step_number if s.step_number is not None else s.label
        outgoing = _outgoing(key, from_map)
        if outgoing:
            parts = [
                f"{_step_label(target)} (if {cond})" if cond else _step_label(target)
                for target, cond in outgoing
            ]
            lines.append("Leads to: " + "; ".join(parts))

        incoming = _incoming(key, to_map)
        if incoming:
            parts = [
                f"{_step_label(source)} (if {cond})" if cond else _step_label(source)
                for source, cond in incoming
            ]
            lines.append("Preceded by: " + "; ".join(parts))

        chunks.append(
            Chunk(
                chunk_type="step",
                text="\n".join(lines),
                page_number=s.source.page_number,
                ref_step_number=s.step_number,
            )
        )

    for h in extraction.page_headings:
        chunks.append(Chunk(chunk_type="heading", text=h.text, page_number=h.source.page_number))

    for n in extraction.side_notes:
        chunks.append(
            Chunk(
                chunk_type="side_note",
                text=n.text,
                page_number=n.source.page_number,
                ref_step_number=n.nearest_step_number,
            )
        )

    for d in extraction.document_references:
        text = f"{d.form_code} — {d.name}"
        details = []
        if d.retention_period:
            details.append(f"Retention period: {d.retention_period}")
        if d.responsibility:
            details.append(f"Responsibility: {d.responsibility}")
        if d.indexing_method:
            details.append(f"Indexing method: {d.indexing_method}")
        if details:
            text += "\n" + "\n".join(details)
        chunks.append(Chunk(chunk_type="document_reference", text=text, page_number=d.source.page_number))

    for r in extraction.risks:
        text = f"Issue: {r.issue}\nRisk: {r.risk}"
        if r.control_reference:
            text += f"\nControl reference: {r.control_reference}"
        chunks.append(Chunk(chunk_type="risk", text=text, page_number=r.source.page_number))

    for o in extraction.opportunities:
        text = f"Issue: {o.issue}\nOpportunity: {o.opportunity}"
        if o.control_reference:
            text += f"\nControl reference: {o.control_reference}"
        chunks.append(Chunk(chunk_type="opportunity", text=text, page_number=o.source.page_number))

    for e in extraction.sla_matrix_entries:
        chunks.append(sla_matrix_chunk(e))

    for t in extraction.terms:
        if not t.expansion:
            continue  # undefined abbreviations carry nothing to search on
        chunks.append(
            Chunk(
                chunk_type="term",
                text=f"{t.abbreviation}: {t.expansion}",
                page_number=t.source.page_number,
            )
        )

    for c in extraction.customer_requirements:
        chunks.append(
            Chunk(
                chunk_type="customer_requirement",
                text=f"Customer requirement ({c.customer}): {c.detail}",
                page_number=c.source.page_number,
                ref_step_number=c.linked_step_number,
            )
        )

    # Document-control metadata (see the Chunk.chunk_type note above), not
    # process content — but still chunked/embedded the same way so it's
    # searchable for "what changed in rev X" style questions.
    for h in extraction.revision_history:
        text = f"Revision {h.revision_no} ({h.date}), {h.doc_no} — {h.doc_title}"
        if h.amendment_detail:
            text += f": {h.amendment_detail}"
        chunks.append(Chunk(chunk_type="revision_history", text=text, page_number=h.source.page_number))

    return chunks
