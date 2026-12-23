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

import re
from dataclasses import dataclass

from app.models import db_models as m

# Keyword heuristic for "this question wants the workflow's step sequence",
# in the same spirit as the short decline/clarifying-phrase lists in
# evaluation/metrics/unanswerable.py — no NLP dependency, just common
# phrasings confirmed to show up in how these questions get asked.
#
# Deliberately NOT bare "step": a question that merely mentions the word
# "step" once in passing (e.g. "is there a dedicated step for X in the risk
# matrix?") is not asking for the step sequence — it was wrongly pulling in
# the full, unranked workflow dump instead of normal ranked retrieval.
# "steps" (plural) and the more specific multi-word phrases below are kept,
# since those reliably do mean "give me the sequence" rather than a passing
# mention of one step.
_WORKFLOW_PHRASES = (
    "steps", "workflow", "sequence", "process flow", "flowchart",
    "flow chart", "start to finish", "start-to-finish", "in order",
    "what happens after", "what happens next", "what happens before",
    "leads to", "preceded by", "entire process", "whole process",
    "complete process", "next step", "previous step", "following step",
    "step by step", "step-by-step",
)

_WORKFLOW_PHRASE_RE = re.compile(
    r"\b(?:" + "|".join(re.escape(p) for p in _WORKFLOW_PHRASES) + r")\b"
)


def is_workflow_question(question: str) -> bool:
    lower = (question or "").lower()
    return bool(_WORKFLOW_PHRASE_RE.search(lower))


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


def build_workflow_overview(workflow: m.Workflow) -> str | None:
    """One authoritative, ordered summary line per workflow: the full
    numbered step sequence in true `display_order`, plus explicit notes
    for any duplicate step number (the same number extracted twice, e.g.
    from a revision that repeats a number) or gap in the numeric sequence
    (e.g. steps 1, 2, 4 — 3 missing) — both real data-quality conditions
    this app's source PDFs are known to contain. Returns None when the
    workflow has no numbered activity/decision steps at all (e.g. a
    connector-only or non-process workflow), since there is nothing to
    summarize then.

    This is deliberately a plain description, not a correction: the
    numbers reported are exactly what was extracted, duplicates and gaps
    included — silently renumbering or dropping one would misrepresent
    what the source document actually says, which is worse than surfacing
    the irregularity so the model (and a human reader) can account for it.
    """
    numbered = [s.step_number for s in workflow.steps if s.step_type in ("activity", "decision") and s.step_number is not None]
    if not numbered:
        return None

    seen: dict[int, int] = {}
    for n in numbered:
        seen[n] = seen.get(n, 0) + 1
    duplicates = sorted(n for n, count in seen.items() if count > 1)

    distinct_sorted = sorted(seen)
    gaps: list[int] = []
    for lo, hi in zip(distinct_sorted, distinct_sorted[1:]):
        gaps.extend(range(lo + 1, hi))

    lines = [
        f"Workflow overview: {len(numbered)} step(s) extracted, numbered "
        f"{distinct_sorted[0]} to {distinct_sorted[-1]} in order "
        f"{', '.join(str(n) for n in distinct_sorted)}."
    ]
    if duplicates:
        lines.append(
            "Note: step number(s) " + ", ".join(str(n) for n in duplicates)
            + " appear more than once in the source document's extracted steps "
            "— this is in the source data, not a retrieval error."
        )
    if gaps:
        lines.append(
            "Note: step number(s) " + ", ".join(str(n) for n in gaps)
            + " do not appear at all — likely skipped/merged in the source "
            "document rather than missing from extraction."
        )
    return "\n".join(lines)
