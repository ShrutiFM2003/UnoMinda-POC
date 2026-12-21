"""
Structured workflow retrieval: for a "what are the steps / what is the
sequence / what happens after X" question, build the complete, correctly
ordered step list directly from the persisted `Workflow`/`WorkflowStep`/
`WorkflowTransition` rows (db_models.py) instead of relying on whichever
individual step chunks a semantic/keyword search happens to rank highest.

Those tables already hold everything needed for this, with zero schema
changes: `Workflow.steps` is declared `order_by="WorkflowStep.display_order"`
(db_models.py), so `workflow.steps` is always the authoritative, in-order
sequence — this module only has to render it, not reconstruct the order.

The per-step text layout and the from_step/to_step transition-walking logic
(`_index_transitions`/`_walk_forward`/`_walk_backward`/`_outgoing`/
`_incoming`) deliberately mirror `chunking_service.py`'s — same idea, ported
to read from the persisted ORM rows (where from_step/to_step are always
plain strings, including numeric step numbers) instead of the ephemeral
extraction schema chunking_service.py builds chunks from right after
extraction, before anything is persisted.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.models import db_models as m

# Keyword heuristic for "this question wants the workflow's step sequence",
# in the same spirit as the short decline/clarifying-phrase lists in
# evaluation/metrics/unanswerable.py — no NLP dependency, just common
# phrasings confirmed to show up in how these questions get asked.
_WORKFLOW_PHRASES = (
    "step", "steps", "workflow", "sequence", "process flow", "flowchart",
    "flow chart", "start to finish", "start-to-finish", "in order",
    "what happens after", "what happens next", "what happens before",
    "leads to", "preceded by", "entire process", "whole process",
    "complete process",
)


def is_workflow_question(question: str) -> bool:
    lower = (question or "").lower()
    return any(phrase in lower for phrase in _WORKFLOW_PHRASES)


def _parse_step_key(raw: str) -> int | str:
    return int(raw) if raw.isdigit() else raw


def _step_label(key: int | str) -> str:
    return f"step {key}" if isinstance(key, int) else str(key)


def _index_transitions(
    transitions: list[m.WorkflowTransition],
) -> tuple[dict[int | str, list[tuple[int | str, str | None]]], dict[int | str, list[tuple[int | str, str | None]]]]:
    from_map: dict[int | str, list[tuple[int | str, str | None]]] = {}
    to_map: dict[int | str, list[tuple[int | str, str | None]]] = {}
    for t in transitions:
        from_key, to_key = _parse_step_key(t.from_step), _parse_step_key(t.to_step)
        from_map.setdefault(from_key, []).append((to_key, t.condition))
        to_map.setdefault(to_key, []).append((from_key, t.condition))
    return from_map, to_map


def _walk_forward(key: int | str, from_map: dict, visited: set | None = None) -> int | str:
    visited = visited or set()
    while isinstance(key, str) and key not in ("Start", "Finish") and key not in visited:
        visited.add(key)
        further = from_map.get(key, [])
        if len(further) != 1:
            break
        key = further[0][0]
    return key


def _walk_backward(key: int | str, to_map: dict, visited: set | None = None) -> int | str:
    visited = visited or set()
    while isinstance(key, str) and key not in ("Start", "Finish") and key not in visited:
        visited.add(key)
        further = to_map.get(key, [])
        if len(further) != 1:
            break
        key = further[0][0]
    return key


def _outgoing(key: int | str, from_map: dict) -> list[tuple[int | str, str | None]]:
    return [(_walk_forward(target, from_map), cond) for target, cond in from_map.get(key, [])]


def _incoming(key: int | str, to_map: dict) -> list[tuple[int | str, str | None]]:
    return [(_walk_backward(source, to_map), cond) for source, cond in to_map.get(key, [])]


@dataclass
class WorkflowStepText:
    step_number: int | None
    page_number: int
    text: str


def build_workflow_context(workflow: m.Workflow) -> list[WorkflowStepText]:
    """One block per activity/decision step (start/finish/connector nodes
    carry no searchable content, same exclusion chunking_service.py's
    build_chunks applies), in true `display_order` sequence."""
    from_map, to_map = _index_transitions(workflow.transitions)

    blocks: list[WorkflowStepText] = []
    for s in workflow.steps:
        if s.step_type not in ("activity", "decision"):
            continue

        lines = [f"Step {s.step_number}: {s.label}" if s.step_number is not None else s.label]
        if s.responsibility:
            lines.append(f"Responsibility: {s.responsibility}")
        descriptions = [d.text for d in s.descriptions]
        if descriptions:
            lines.append("Description: " + " ".join(descriptions))
        inputs = [i.text for i in s.inputs]
        if inputs:
            lines.append("Input required: " + "; ".join(inputs))
        outputs = [o.text for o in s.outputs]
        if outputs:
            lines.append("Output expected: " + "; ".join(outputs))
        if s.methods_criteria:
            lines.append(f"Methods/Criteria: {s.methods_criteria}")
        if s.references:
            lines.append("References: " + "; ".join(r.label for r in s.references))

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

        blocks.append(WorkflowStepText(step_number=s.step_number, page_number=s.page_number, text="\n".join(lines)))

    return blocks
