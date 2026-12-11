"""
Build retrievable text chunks from a validated `SopExtraction` (Approach
Note section 4.2: embeddings of step descriptions, risks, glossary and CSR
text; section 5: "one chunk per step with metadata filters").

Each chunk is plain text plus the metadata needed to filter a semantic
search and to cite the hit back to its SOP/step/page.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.schema import SopExtraction, StepType, WorkflowTransition


@dataclass
class Chunk:
    chunk_type: str  # "step" | "risk" | "term" | "customer_requirement"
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
    return f"step {key}" if isinstance(key, int) else f"connector {key}"


def _outgoing(step_number: int, from_map: dict) -> list[tuple[int | str, str | None]]:
    """(target, condition) for each path out of a step, resolved one hop through
    a page-break connector so the flow reads continuously."""
    results = []
    for t in from_map.get(step_number, []):
        target = t.to_step
        if isinstance(target, str):
            further = from_map.get(target, [])
            if len(further) == 1:
                target = further[0].to_step
        results.append((target, t.condition))
    return results


def _incoming(step_number: int, to_map: dict) -> list[tuple[int | str, str | None]]:
    results = []
    for t in to_map.get(step_number, []):
        source = t.from_step
        if isinstance(source, str):
            further = to_map.get(source, [])
            if len(further) == 1:
                source = further[0].from_step
        results.append((source, t.condition))
    return results


def build_chunks(extraction: SopExtraction) -> list[Chunk]:
    chunks: list[Chunk] = []
    from_map, to_map = _index_transitions(extraction.workflow_transitions)

    for s in extraction.workflow_steps:
        if s.step_type not in (StepType.activity, StepType.decision):
            continue  # start/finish/connector nodes carry no searchable content

        lines = [f"Step {s.step_number}: {s.label}"]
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

        if s.step_number is not None:
            outgoing = _outgoing(s.step_number, from_map)
            if outgoing:
                parts = [
                    f"{_step_label(target)} (if {cond})" if cond else _step_label(target)
                    for target, cond in outgoing
                ]
                lines.append("Leads to: " + "; ".join(parts))

            incoming = _incoming(s.step_number, to_map)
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

    for r in extraction.risks:
        text = f"Issue: {r.issue}\nRisk: {r.risk}"
        if r.control_reference:
            text += f"\nControl reference: {r.control_reference}"
        chunks.append(Chunk(chunk_type="risk", text=text, page_number=r.source.page_number))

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

    return chunks
