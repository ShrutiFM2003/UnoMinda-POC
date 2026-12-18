"""
Build a Mermaid flowchart definition from the stored workflow data
(app.db_models.WorkflowStep / WorkflowTransition) for one document
revision. This is deterministic — the diagram always matches exactly
what was extracted and stored, never re-derived from an LLM's memory of
the conversation. It's used as a tool the chat model can call (see
app.chat) when a visual of the flow would help answer a question.
"""

from __future__ import annotations

import re

from sqlalchemy.orm import Session

from app.models import db_models as m


def _node_id(key: str) -> str:
    if key in ("Start", "Finish"):
        return key
    return "N" + re.sub(r"[^A-Za-z0-9]", "_", key)


def _label(text: str, max_len: int = 70) -> str:
    text = (text or "").replace('"', "'").replace("\n", " ").strip()
    if len(text) > max_len:
        text = text[: max_len - 1].rstrip() + "…"
    return text


def build_mermaid(
    session: Session,
    document_code: str,
    revision_number: str,
    step_numbers: list[int] | None = None,
) -> str:
    """Returns Mermaid flowchart source text. If `step_numbers` is given,
    only transitions touching one of those steps are included (a focused
    view); otherwise the full flow is rendered."""

    version = (
        session.query(m.DocumentVersion)
        .join(m.Document)
        .filter(
            m.Document.code == document_code,
            m.DocumentVersion.revision_number == revision_number,
        )
        .first()
    )
    if version is None or version.workflow is None:
        return 'flowchart TD\n    NotFound["No workflow found for that document/revision"]'

    workflow = version.workflow
    step_by_number = {s.step_number: s for s in workflow.steps if s.step_number is not None}
    # Most documents' transitions reference a step by its number, but at
    # least one (confirmed: SOP-0603) references every step by its label
    # text instead — functionally fine (every step still gets a node), but
    # since only the digit branch below ever looked up the real WorkflowStep,
    # those steps rendered as plain boxes with no number, and every decision
    # among them (e.g. "Skill assessment ?") rendered as a rectangle instead
    # of a diamond. Resolve by label too, so a text key gets the same
    # step-number prefix and decision shape a numeric key would.
    step_by_label = {s.label.strip().lower(): s for s in workflow.steps if s.step_number is not None}
    transitions = workflow.transitions

    # Plain, uncolored shapes matching the standard flowchart legend:
    # oval/stadium for start/finish, rectangle for a process/action step,
    # diamond for a decision. Page-break connectors are resolved through
    # at extraction time and never stored, so a non-numeric, non-Start/
    # Finish key is either a real step referenced by its label (see
    # step_by_label above) or a genuine unnumbered side-branch box (e.g. a
    # secondary NOT-OK column entry), rendered as a normal box using its
    # own text.
    def node_def(key: str) -> str:
        node_id = _node_id(key)
        if key == "Start":
            return f'{node_id}(["Start"])'
        if key == "Finish":
            return f'{node_id}(["Finish"])'
        step = step_by_number.get(int(key)) if key.isdigit() else step_by_label.get(key.strip().lower())
        if step is None:
            return f'{node_id}["{_label(key)}"]'
        label = _label(f"{step.step_number}: {step.label}")
        if step.step_type == "decision":
            return f'{node_id}{{"{label}"}}'
        return f'{node_id}["{label}"]'

    if step_numbers:
        wanted = {str(n) for n in step_numbers}
        selected = [t for t in transitions if t.from_step in wanted or t.to_step in wanted]
    else:
        selected = list(transitions)

    if not selected:
        return 'flowchart TD\n    Empty["No matching steps found"]'

    seen_nodes: set[str] = set()
    lines = ["flowchart TD"]
    edge_lines = []
    for t in selected:
        for key in (t.from_step, t.to_step):
            if key not in seen_nodes:
                seen_nodes.add(key)
                lines.append("    " + node_def(key))
        edge = f"    {_node_id(t.from_step)} -->"
        if t.condition:
            edge += f'|"{_label(t.condition, 30)}"|'
        edge += f" {_node_id(t.to_step)}"
        edge_lines.append(edge)

    lines.extend(edge_lines)
    return "\n".join(lines)
