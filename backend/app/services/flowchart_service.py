"""
Build a Mermaid flowchart definition from the stored workflow data
(app.db_models.WorkflowStep / WorkflowTransition) for one document
revision. This is deterministic — the diagram always matches exactly
what was extracted and stored, never re-derived from an LLM's memory of
the conversation. It's used as a tool the chat model can call (see
app.chat) when a visual of the flow would help answer a question.

When a step's own label, description or references names a DIFFERENT
indexed document (e.g. "proceed per SOP-0501b"), or when a document holds
more than one physical process and a step in one bridges into another's
Start/Finish, that other flow is fetched and merged into the same diagram
as real, connected nodes — one single end-to-end flow — instead of being
left as a separate diagram or a dead-end placeholder node. See
`_merge_cross_document_references` and the component-merging pass in
`build_mermaid_sections` below.
"""

from __future__ import annotations

import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import db_models as m

# Upper bound on how many distinct documents one merged diagram can pull
# in (the root document plus however many it references), so a corpus
# where many documents cross-reference each other can't blow up one
# diagram into an unreadable, unbounded merge.
_MAX_MERGED_DOCUMENTS = 4


def _node_id(key: str, prefix: str = "") -> str:
    if key in ("Start", "Finish"):
        return prefix + key
    return prefix + "N" + re.sub(r"[^A-Za-z0-9]", "_", key)


def _label(text: str, max_len: int = 70) -> str:
    text = (text or "").replace('"', "'").strip()
    # Preserve the source box's own line breaks (e.g. a bulleted "a./b."
    # list) as visible line breaks in the rendered node, instead of
    # collapsing everything onto one line and truncating it away — mid-
    # length multi-line step text is common and shouldn't be silently
    # dropped. Short, single-line labels (the common case) are unaffected.
    lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
    text = "<br/>".join(lines)
    effective_max = max_len if len(lines) <= 1 else max(max_len, sum(len(ln) for ln in lines) + 20)
    if len(text) > effective_max:
        text = text[: effective_max - 1].rstrip() + "…"
    return text


def _step_search_texts(step: m.WorkflowStep) -> list[str]:
    """Only the step's own flow-chart content — its label and its
    description lines, the text that is actually drawn as that step's box
    — is scanned for a mention of another indexed document. Deliberately
    excludes step.inputs/step.references: those are supporting
    forms/records/inputs cited at the step, not part of the flow itself,
    so a step merely citing a form must not be treated as the flow
    continuing into that form's document."""
    texts = [step.label or ""]
    texts.extend((d.text or "") for d in step.descriptions)
    return texts


class _Prepared:
    __slots__ = (
        "workflow", "node_def", "transitions", "effective_from", "effective_to",
        "start_steps", "finish_steps", "find", "component_to_start",
        "component_to_finish", "start_instance_component", "finish_instance_component",
        "step_by_number", "step_by_label",
    )


def _resolve_step(p: _Prepared, key: str) -> m.WorkflowStep | None:
    key = key.strip()
    if key in ("Start", "Finish") or key.startswith("Start::") or key.startswith("Finish::"):
        return None
    if key.isdigit():
        return p.step_by_number.get(int(key))
    return p.step_by_label.get(key.lower())


def _prepare(session: Session, document_code: str, revision_number: str) -> _Prepared | None:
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
        return None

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
    def node_def(key: str, prefix: str = "") -> str:
        node_id = _node_id(key, prefix)
        if key == "Start" or key.startswith("Start::"):
            return f'{node_id}(["Start"])'
        if key == "Finish" or key.startswith("Finish::"):
            return f'{node_id}(["Finish"])'
        step = step_by_number.get(int(key)) if key.isdigit() else step_by_label.get(key.strip().lower())
        if step is None:
            return f'{node_id}["{_label(key)}"]'
        label = _label(f"{step.step_number}: {step.label}")
        if step.step_type == "decision":
            return f'{node_id}{{"{label}"}}'
        return f'{node_id}["{label}"]'

    # A document can legitimately contain more than one self-contained
    # flow on the page (e.g. an "Associate Training" flow and a separate
    # "Staff Training" flow stored under the same workflow). Each such
    # flow has its own physical Start oval and its own Finish oval, but
    # every transition just says the literal text "Start"/"Finish" with
    # no way to tell which oval it means — so by default they'd all
    # collapse onto one shared Start node and one shared Finish node,
    # wrongly wiring unrelated flows together. Detect that case and give
    # each physical Start/Finish instance its own node, by figuring out
    # which connected component of "real" steps each one actually leads
    # into/from. Single-Start/Finish documents (the common case) are
    # completely unaffected.
    start_steps = sorted(
        (s for s in workflow.steps if (s.label or "").strip() == "Start"),
        key=lambda s: s.display_order,
    )
    finish_steps = sorted(
        (s for s in workflow.steps if (s.label or "").strip() == "Finish"),
        key=lambda s: s.display_order,
    )
    effective_from: dict[int, str] = {}
    effective_to: dict[int, str] = {}
    parent: dict[str, str] = {}

    def find(x: str) -> str:
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: str, b: str) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    def is_start(key: str) -> bool:
        return key.strip() == "Start"

    def is_finish(key: str) -> bool:
        return key.strip() == "Finish"

    for t in transitions:
        a, b = t.from_step.strip(), t.to_step.strip()
        if not is_start(a) and not is_finish(a) and not is_start(b) and not is_finish(b):
            union(a, b)

    component_to_start: dict[str, m.WorkflowStep] = {}
    component_to_finish: dict[str, m.WorkflowStep] = {}
    start_used: set[int] = set()
    finish_used: set[int] = set()

    def next_unused_start() -> m.WorkflowStep:
        for s in start_steps:
            if s.id not in start_used:
                return s
        return start_steps[-1]

    def next_unused_finish() -> m.WorkflowStep:
        for s in finish_steps:
            if s.id not in finish_used:
                return s
        return finish_steps[-1]

    def start_other_than(exclude_comp: str) -> m.WorkflowStep:
        for c, inst in component_to_start.items():
            if c != exclude_comp:
                return inst
        return next_unused_start()

    def finish_other_than(exclude_comp: str) -> m.WorkflowStep:
        for c, inst in component_to_finish.items():
            if c != exclude_comp:
                return inst
        return next_unused_finish()

    # The instance-assignment passes below only run when a document
    # actually has more than one physical Start or Finish — single-
    # instance documents (the common case) must render with the exact
    # same plain "Start"/"Finish" keys as always; effective_from/
    # effective_to simply stay empty for them, so every lookup below
    # falls back to the transition's own literal from_step/to_step,
    # unchanged. (The union-find above still runs unconditionally since
    # it's needed by `build_mermaid_sections`, but it has no effect here
    # unless something actually consults component_to_start/_finish,
    # which only pass 1/2 do.)
    if len(start_steps) > 1 or len(finish_steps) > 1:
        # Pass 1: unambiguous cases, where "Start"/"Finish" is paired with
        # a real step on the other end — the real step's component tells
        # us which physical Start/Finish instance is meant. Guarded by
        # `start_steps`/`finish_steps` being non-empty too — some
        # documents use a transition that says "Finish" with no row by
        # that exact label (e.g. the row is labeled "End" instead); those
        # are left alone and keep rendering via the plain literal-key path.
        for t in transitions:
            a, b = t.from_step.strip(), t.to_step.strip()
            if start_steps and is_start(a) and not is_finish(b) and not is_start(b):
                comp = find(b)
                if comp not in component_to_start:
                    s = next_unused_start()
                    component_to_start[comp] = s
                    start_used.add(s.id)
            if finish_steps and is_finish(b) and not is_start(a) and not is_finish(a):
                comp = find(a)
                if comp not in component_to_finish:
                    s = next_unused_finish()
                    component_to_finish[comp] = s
                    finish_used.add(s.id)

        # Pass 2: resolve every transition's effective key, including
        # "bridge" edges where Start/Finish itself is the other endpoint
        # (e.g. a step in one flow pointing at the next flow's Start) —
        # those are resolved as "whichever instance is already tied to a
        # different flow than this edge's own real endpoint".
        for t in transitions:
            a, b = t.from_step.strip(), t.to_step.strip()
            if start_steps and is_start(a):
                if not is_finish(b) and not is_start(b) and find(b) in component_to_start:
                    s = component_to_start[find(b)]
                else:
                    s = next_unused_start()
                effective_from[t.id] = f"Start::{s.id}"
            if start_steps and is_start(b):
                if not is_finish(a) and not is_start(a):
                    s = start_other_than(find(a))
                else:
                    s = start_steps[0]
                effective_to[t.id] = f"Start::{s.id}"
            if finish_steps and is_finish(b):
                if not is_start(a) and not is_finish(a) and find(a) in component_to_finish:
                    s = component_to_finish[find(a)]
                else:
                    s = next_unused_finish()
                effective_to[t.id] = f"Finish::{s.id}"
            if finish_steps and is_finish(a):
                if not is_start(b) and not is_finish(b):
                    s = finish_other_than(find(b))
                else:
                    s = finish_steps[0]
                effective_from[t.id] = f"Finish::{s.id}"

    start_instance_component = {inst.id: comp for comp, inst in component_to_start.items()}
    finish_instance_component = {inst.id: comp for comp, inst in component_to_finish.items()}

    prepared = _Prepared()
    prepared.workflow = workflow
    prepared.node_def = node_def
    prepared.transitions = transitions
    prepared.effective_from = effective_from
    prepared.effective_to = effective_to
    prepared.start_steps = start_steps
    prepared.finish_steps = finish_steps
    prepared.find = find
    prepared.component_to_start = component_to_start
    prepared.component_to_finish = component_to_finish
    prepared.start_instance_component = start_instance_component
    prepared.finish_instance_component = finish_instance_component
    prepared.step_by_number = step_by_number
    prepared.step_by_label = step_by_label
    return prepared


def _build_lines(
    p: _Prepared, transitions, node_prefix: str = ""
) -> tuple[list[str], list[str], dict[str, int], str | None]:
    """Renders one set of transitions into Mermaid node/edge lines (no
    "flowchart TD" header — callers splice these into a shared one), plus
    a key->WorkflowStep.id map for every real-step node actually rendered
    (used to look up cross-document mentions afterward) and the first
    Start-type node key seen, if any (used as the join point when another
    diagram is merged into this one)."""
    seen_nodes: set[str] = set()
    node_lines: list[str] = []
    edge_lines: list[str] = []
    key_to_step_id: dict[str, int] = {}
    first_start_key: str | None = None
    for t in transitions:
        fk = p.effective_from.get(t.id, t.from_step)
        tk = p.effective_to.get(t.id, t.to_step)
        for key in (fk, tk):
            if key not in seen_nodes:
                seen_nodes.add(key)
                node_lines.append("    " + p.node_def(key, node_prefix))
                if first_start_key is None and (key == "Start" or key.startswith("Start::")):
                    first_start_key = key
                step = _resolve_step(p, key)
                if step is not None:
                    key_to_step_id[key] = step.id
        edge = f"    {_node_id(fk, node_prefix)} -->"
        if t.condition:
            edge += f'|"{_label(t.condition, 30)}"|'
        edge += f" {_node_id(tk, node_prefix)}"
        edge_lines.append(edge)
    return node_lines, edge_lines, key_to_step_id, first_start_key


def _merge_cross_document_references(
    session: Session,
    p: _Prepared,
    node_lines: list[str],
    edge_lines: list[str],
    key_to_step_id: dict[str, int],
    visited_docs: frozenset[str],
    merged_docs_count: int,
    already_merged_targets: set[str],
) -> tuple[list[str], list[str], int]:
    """For every real step actually rendered in this diagram, checks
    whether that step's own label/description/references names a
    different, indexed document — if so, fetches that document's latest
    revision's workflow (when it has one) and splices its nodes/edges
    straight into this diagram, connected by a real edge from the
    referencing step, instead of leaving the reference as dead prose or a
    dead-end placeholder node. Bounded by `_MAX_MERGED_DOCUMENTS` and
    `visited_docs` so a corpus of cross-referencing documents can't merge
    unboundedly or loop back on itself."""
    if merged_docs_count >= _MAX_MERGED_DOCUMENTS:
        return node_lines, edge_lines, merged_docs_count

    from app.services.retrieval_service import _latest_version, mentioned_document_codes

    known_codes = [c for c in session.scalars(select(m.Document.code)).all() if c not in visited_docs]
    if not known_codes:
        return node_lines, edge_lines, merged_docs_count

    node_lines = list(node_lines)
    edge_lines = list(edge_lines)

    for key, step_id in key_to_step_id.items():
        if merged_docs_count >= _MAX_MERGED_DOCUMENTS:
            break
        step = next((s for s in p.workflow.steps if s.id == step_id), None)
        if step is None:
            continue

        target_code = None
        for text in _step_search_texts(step):
            if not text:
                continue
            hits = mentioned_document_codes(text, known_codes)
            if hits:
                target_code = hits[0]
                break
        if not target_code or target_code in already_merged_targets:
            continue

        target_version = _latest_version(session, target_code)
        if target_version is None or target_version.workflow is None:
            continue
        target_p = _prepare(session, target_code, target_version.revision_number)
        if target_p is None:
            continue

        prefix = re.sub(r"[^A-Za-z0-9]", "", target_code) + "_"
        target_node_lines, target_edge_lines, _, target_start_key = _build_lines(
            target_p, target_p.transitions, node_prefix=prefix
        )
        if not target_node_lines:
            continue

        already_merged_targets.add(target_code)
        merged_docs_count += 1
        node_lines.extend(target_node_lines)
        edge_lines.extend(target_edge_lines)
        if target_start_key is not None:
            edge_lines.append(
                f'    {_node_id(key)} -->|"See {target_code}"| {_node_id(target_start_key, prefix)}'
            )

    return node_lines, edge_lines, merged_docs_count


def build_mermaid(
    session: Session,
    document_code: str,
    revision_number: str,
    step_numbers: list[int] | None = None,
) -> str:
    """Returns Mermaid flowchart source text covering the whole workflow
    (every process it contains, combined into one diagram). If
    `step_numbers` is given, only transitions touching one of those steps
    are included (a focused view, rendered as-is with no cross-document
    merging — it's about those specific steps, not the full end-to-end
    flow). See `build_mermaid_sections` for the full-flow entry point,
    which also merges in bridged same-document processes and referenced
    other documents."""

    p = _prepare(session, document_code, revision_number)
    if p is None:
        return 'flowchart TD\n    NotFound["No workflow found for that document/revision"]'

    if step_numbers:
        wanted = {str(n) for n in step_numbers}
        selected = [t for t in p.transitions if t.from_step in wanted or t.to_step in wanted]
    else:
        selected = list(p.transitions)

    if not selected:
        return 'flowchart TD\n    Empty["No matching steps found"]'

    node_lines, edge_lines, _, _ = _build_lines(p, selected)
    return "\n".join(["flowchart TD", *node_lines, *edge_lines])


def build_mermaid_sections(
    session: Session,
    document_code: str,
    revision_number: str,
    *,
    _visited_docs: frozenset[str] = frozenset(),
) -> list[tuple[str | None, str]]:
    """Like `build_mermaid`, but produces one single end-to-end diagram
    per *genuinely independent* process: when the stored workflow holds
    more than one physical process (more than one Start and/or Finish
    step — e.g. an "Associate Training" flow and a separate "Staff
    Training" flow extracted from the same document) and a step in one
    bridges into another's Start/Finish, those are merged into one
    connected diagram (real edges, not a placeholder) rather than kept as
    separate diagrams. Processes with no such bridge between them (truly
    unrelated flows that just happen to share a document) are still
    returned as separate, titled diagrams. A single-process workflow (the
    common case) still comes back as exactly one entry, title None.

    Either way, every resulting diagram is also checked for steps whose
    own label/description/references name a different indexed document —
    when that document has a stored workflow, it is fetched and merged in
    the same way, so a flow that continues into another SOP renders as
    one single end-to-end diagram instead of stopping at a dead reference.
    """

    p = _prepare(session, document_code, revision_number)
    if p is None:
        return [(None, 'flowchart TD\n    NotFound["No workflow found for that document/revision"]')]

    visited = _visited_docs | {document_code}
    merged_docs_count = len(visited)
    already_merged_targets: set[str] = set()

    if len(p.start_steps) <= 1 and len(p.finish_steps) <= 1:
        node_lines, edge_lines, key_to_step_id, _ = _build_lines(p, p.transitions)
        node_lines, edge_lines, merged_docs_count = _merge_cross_document_references(
            session, p, node_lines, edge_lines, key_to_step_id,
            visited, merged_docs_count, already_merged_targets,
        )
        return [(None, "\n".join(["flowchart TD", *node_lines, *edge_lines]))]

    def eff_from(t) -> str:
        return p.effective_from.get(t.id, t.from_step)

    def eff_to(t) -> str:
        return p.effective_to.get(t.id, t.to_step)

    def real_component(key: str) -> str | None:
        key = key.strip()
        if key in ("Start", "Finish"):
            return None
        return p.find(key)

    def host_component(t) -> str:
        # The transition "belongs" to whichever process has the real step
        # on one of its ends (both ends agree when both are real, since
        # real-to-real edges were unioned together already).
        return real_component(t.from_step) or real_component(t.to_step)

    transitions_by_component: dict[str, list] = {}
    for t in p.transitions:
        transitions_by_component.setdefault(host_component(t), []).append(t)

    # Order processes the way a reader would meet them: by their own
    # Start instance's display_order (a process with no Start of its own,
    # which doesn't happen today but is possible in principle, sorts last).
    def component_sort_key(comp: str) -> int:
        inst = p.component_to_start.get(comp)
        return inst.display_order if inst is not None else 10**9

    components = sorted(transitions_by_component, key=component_sort_key)

    # Title heuristic, in order of preference:
    #  1. A side note recorded against the process's own entry step (its
    #     nearest_step_number) — this is for a section heading the source
    #     document prints above that process (e.g. "Annual capacity
    #     planning"), which extraction captures as a side note rather than
    #     as a box, but is the document's own name for the process and
    #     beats anything inferred from box text.
    #  2. If another process has a step that bridges INTO this one's Start
    #     (e.g. "Staff Training" -> that flow's Start), that step's own
    #     label names this process — it's literally how the source
    #     document refers to it.
    #  3. Otherwise, if THIS process has a step that bridges OUT to
    #     another process, and that step was itself reached from a fork
    #     (a step with another, sibling branch that stayed inside this
    #     process), use that sibling branch's label — it names this
    #     process by contrast by the same logic as rule 2.
    #  4. Otherwise, fall back to the label of the real step immediately
    #     following this process's own Start.
    entry_step_number: dict[str, int] = {}
    for comp in components:
        start_inst = p.component_to_start.get(comp)
        entry_t = next(
            (t for t in transitions_by_component[comp] if start_inst and eff_from(t) == f"Start::{start_inst.id}"),
            None,
        )
        if entry_t is not None:
            entry_key = eff_to(entry_t).strip()
            step = (
                next((s for s in p.workflow.steps if s.step_number == int(entry_key)), None)
                if entry_key.isdigit()
                else next((s for s in p.workflow.steps if (s.label or "").strip().lower() == entry_key.lower()), None)
            )
            if step is not None and step.step_number is not None:
                entry_step_number[comp] = step.step_number
    side_note_title = {
        comp: next(
            (n.text for n in p.workflow.side_notes if n.nearest_step_number == num),
            None,
        )
        for comp, num in entry_step_number.items()
    }
    bridge_in_source: dict[str, str] = {}  # component -> label of the bridging step naming it
    bridge_out_step: dict[str, str] = {}  # component -> key of its own step that bridges out
    for t in p.transitions:
        a, b = t.from_step.strip(), t.to_step.strip()
        if b == "Start" and real_component(a) is not None:
            target_inst_key = eff_to(t)
            target_comp = next(
                (c for c, inst in p.component_to_start.items() if f"Start::{inst.id}" == target_inst_key),
                None,
            )
            if target_comp is not None and target_comp != real_component(a):
                bridge_in_source[target_comp] = a
                bridge_out_step[real_component(a)] = a

    def titleize(key: str) -> str:
        step = None
        if key.isdigit():
            step = next((s for s in p.workflow.steps if s.step_number == int(key)), None)
        if step is None:
            step = next((s for s in p.workflow.steps if (s.label or "").strip().lower() == key.lower()), None)
        return step.label if step is not None else key

    titles: dict[str, str] = {}
    for comp in components:
        if side_note_title.get(comp):
            titles[comp] = side_note_title[comp]
            continue
        if comp in bridge_in_source:
            titles[comp] = titleize(bridge_in_source[comp])
            continue
        if comp in bridge_out_step:
            out_step = bridge_out_step[comp]
            predecessor = next(
                (t for t in transitions_by_component[comp] if eff_to(t).strip() == out_step), None
            )
            if predecessor is not None:
                sibling = next(
                    (
                        tt for tt in transitions_by_component[comp]
                        if eff_from(tt).strip() == eff_from(predecessor).strip()
                        and eff_to(tt).strip() not in (out_step, "")
                        and real_component(eff_to(tt)) == comp
                    ),
                    None,
                )
                if sibling is not None:
                    titles[comp] = titleize(eff_to(sibling))
        if comp not in titles:
            start_inst = p.component_to_start.get(comp)
            entry = next(
                (t for t in transitions_by_component[comp] if start_inst and eff_from(t) == f"Start::{start_inst.id}"),
                None,
            )
            titles[comp] = titleize(eff_to(entry)) if entry is not None else f"Process {len(titles) + 1}"

    # Group components that are actually connected by a real bridge edge
    # (one process's own step leads straight into another's Start/Finish
    # instance) so they render as ONE end-to-end diagram with a real
    # connecting edge, instead of two separate diagrams linked only by a
    # dead-end "Continues in: ..." placeholder. Components with no such
    # connection to anything else are left split, same as before — there's
    # nothing to merge them on.
    def instance_component(key: str) -> str | None:
        if key.startswith("Start::"):
            inst_id = int(key.split("::", 1)[1])
            return next((c for c, inst in p.component_to_start.items() if inst.id == inst_id), None)
        if key.startswith("Finish::"):
            inst_id = int(key.split("::", 1)[1])
            return next((c for c, inst in p.component_to_finish.items() if inst.id == inst_id), None)
        return None

    merge_parent: dict[str, str] = {c: c for c in components}

    def mfind(x: str) -> str:
        while merge_parent[x] != x:
            merge_parent[x] = merge_parent[merge_parent[x]]
            x = merge_parent[x]
        return x

    def munion(a: str, b: str) -> None:
        ra, rb = mfind(a), mfind(b)
        if ra != rb:
            merge_parent[ra] = rb

    for comp in components:
        for t in transitions_by_component[comp]:
            for key in (eff_from(t), eff_to(t)):
                other_comp = instance_component(key)
                if other_comp is not None and other_comp != comp:
                    munion(comp, other_comp)

    groups: dict[str, list[str]] = {}
    for comp in components:
        groups.setdefault(mfind(comp), []).append(comp)

    sections: list[tuple[str | None, str]] = []
    for comps_in_group in groups.values():
        all_transitions = [t for c in comps_in_group for t in transitions_by_component[c]]
        node_lines, edge_lines, key_to_step_id, _ = _build_lines(p, all_transitions)
        node_lines, edge_lines, merged_docs_count = _merge_cross_document_references(
            session, p, node_lines, edge_lines, key_to_step_id,
            visited, merged_docs_count, already_merged_targets,
        )
        if len(comps_in_group) > 1:
            # Several bridged processes merged into one end-to-end flow —
            # name all of them, in the order the reader meets them, rather
            # than just the first.
            seen_titles: list[str] = []
            for c in comps_in_group:
                if titles[c] not in seen_titles:
                    seen_titles.append(titles[c])
            title = " → ".join(seen_titles)
        else:
            title = titles[comps_in_group[0]]
        sections.append((title, "\n".join(["flowchart TD", *node_lines, *edge_lines])))

    return sections
