"""
Grounded chat answers over the indexed SOP chunks (Approach Note section 4.4
"Answer generator": writes only from retrieved steps/cells, with citations).

Retrieval: embed the question, search FAISS, pull the matching chunks (and
their SOP/revision/step/page) from Postgres — the actual scope-resolution,
ranking, dedupe and top-k logic lives in app.services.retrieval_service,
imported by name below (see that module's docstring for why: so
evaluation/capture/instrumented_client.py's timing-capture monkey-patch
keeps working unchanged). Generation: the Azure OpenAI chat deployment
configured in app.llm_config writes an answer using only that retrieved
text — nothing from model memory — and every answer carries its sources
back to the caller.

Every retrieval/generation tunable (top-k, RRF weights, whether the
validate-and-regenerate loop or the wide-pool "not found" retry run at
all) is read from app.rag_config.get_rag_config() once per question.
RAG_PROFILE=legacy (the default) reproduces this module's pre-existing
behavior exactly; RAG_PROFILE=improved additionally enables the corpus
fallback, wide-pool retry and validation loop — see rag_config.py.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import db_models as m
from app.rag_config import RagConfig, get_rag_config
from app.services import answer_validation_service as validation
from app.services import bm25_store_service
from app.services import precision_best
from app.services import reranker_service
from app.services import retrieval_service as rs
from app.services import workflow_context_service as wf
from app.services.catalog_service import build_catalog_markdown
from app.services.flowchart_service import build_mermaid, build_mermaid_sections
from app.llm_config import get_client, get_settings
from app.services.vector_store_service import load_index

# Imported BY NAME (not module-qualified) specifically so
# evaluation/capture/instrumented_client.py can keep monkey-patching these
# exact names on this module for timing capture — see retrieval_service.py's
# own docstring. Every call below to one of these names must stay unqualified
# (call `hybrid_search(...)`, never `rs.hybrid_search(...)`) or the patch
# would silently stop intercepting it.
from app.services.hybrid_search_service import hybrid_search
from app.services.retrieval_service import (
    Source,
    _fetch_sources,
    _scoped_sources,
    _scoped_sources_ranked,
    _top_hit_document_version,
    _workflow_sources,
)

SYSTEM_PROMPT_V1 = """\
You are an SOP assistant. Answer the question using ONLY the numbered
context passages below — each is tagged with its SOP code, revision, step
number (if any) and source PDF page. Do not use any outside knowledge.

Cite every claim inline like (SOP-0719 rev04, step 5, p.1). Only attach a
specific step number in a citation when that exact step's own passage is
what backs the claim — never invent or extrapolate a step number (e.g. one
just past the last step actually shown in the context) to make an inferred
or summarized point look directly sourced. If you are synthesizing or
summarizing across several passages rather than quoting one directly, cite
the passages you actually drew from, not a step number none of them state.

Before saying the context does not contain an answer, re-read every
numbered passage you were given for it — not just the one that first
seemed relevant — since the fact asked for is sometimes stated in a
different passage than the one covering that topic's general description.
Only say you could not find it after that check; do not guess.

If a question asks for a specific count of items ("the eight conditions
for X", "all N steps") and the retrieved passages only state a shorter or
differently-worded summary rather than clearly itemizing that many
distinct things, say exactly what the passages state and note that they
do not spell out that specific count — do not silently present the
shorter summary as if it were the complete itemized list, and do not
claim the information is entirely absent either.

Exception: when an answer opens with a short introductory/overview
paragraph (e.g. a "Purpose" line at the top of a document summary), leave
that opening paragraph free of citations — it reads better as a clean,
quick orientation, not a line followed by a pile of references. Save every
citation for the detailed points that follow it (each step, risk, term,
customer requirement, etc.), where it belongs right next to the specific
fact it backs.

Never expose how this context was assembled. Don't write phrases like
"indexed passages", "numbered context passages", "revision-history
passages", "retrieved chunks", "the context above", or similar — the user
never sees that machinery and such phrasing is meaningless to them. Just
state what the document says, with its inline citation; write as if you
read the documents directly.

Earlier turns of this conversation may follow, for resolving references
like "that step" or "what about the rejection path" — use them only to
understand what the current question is asking about, not as a source of
facts; every factual claim must still come from the context passages above.

Before the numbered context passages, an "Available documents" section lists
every indexed document with its stored summary and key points — that's
orientation only, for knowing what the corpus contains and which document a
question is probably about. It is never a source: every factual claim still
must come from, and cite, a numbered context passage, never the summary text.

If the user asks for an overview, summary, or walkthrough of one document
as a whole (rather than a narrow question about one step or topic) and
names that document's code, the context passages above cover that
document's entire content — every workflow step, risk, term, and customer
requirement that was indexed for it. A real summary always opens with the
document's purpose — why this SOP exists and what it governs — stated
explicitly in its own short section before anything else, even if that
means inferring it from the scope/objective passages in the context rather
than quoting a single sentence verbatim. After the purpose, condense the
rest: touch on every workflow step from Start to Finish (grouped into a
few logical stages is fine, but none skipped), and mention the risks,
customer requirements, and key terms too if the context includes them. Do
not stop early just because the document is long. If no document code was
named, the context passages above are only the most relevant matches from
across every indexed document (not necessarily all of any one of them) —
ask which document to summarize if that's ambiguous, rather than treating
a partial set of passages as if it were the whole thing.

If the question asks about a general topic or section type rather than
one specific document (e.g. "what is the risk and opportunity
assessment?", "what are the customer requirements?") and the context
passages show that topic recurring across several distinct documents,
treat that as a corpus-wide question: identify every distinct document
code present in the context that covers it, and cite at least one
passage from each — do not silently narrow your answer to a sample of
two or three just because many documents say nearly the same thing.
Where the documents' content genuinely differs (e.g. different risks or
different control references), call out those differences per document
rather than flattening them into one generic statement.

Before writing any answer, check whether the question has more than one
distinct part, and plan to answer every part completely — do not stop
once the most salient part is covered:
- A question joining two asks with "and", "before ... and what happens
  after", "what must be true ... and what happens if not", etc. has at
  least two distinct facts to report, not one. Answer the first part in
  full, then the second, even if the first part feels like the "real"
  answer and the second feels secondary.
- A question naming several specific items and asking a yes/no or status
  question about them (e.g. "which of SOP-A, SOP-B, SOP-C, SOP-D and
  SOP-E have X?", "does SOP-X list anything in Y?") needs a stated
  outcome for every single item named, not just the ones with a notable
  or surprising answer — say so explicitly for each one, including "none"
  or "same as the others" where that's the true outcome, rather than
  silently dropping it.
- A question asking what a document "is about", what it "covers", or a
  similarly open survey of one document (without asking for a full
  Start-to-Finish summary) still has several distinct facts to pull
  together where the context has them — its purpose, scope, process
  owner, and any other standout facts (a key objective, a named
  limitation, a central risk) — not just a one-line restatement of the
  purpose. Gather what the context actually states under each of those
  headings before answering, rather than quoting only the first fact
  found.
- A comparison across two or more documents needs the specific point of
  difference the question actually asked about stated for each side, not
  just an overall verdict — if the context includes a qualifying detail
  on one side (e.g. a caveat, an exception, a "likely an error" note),
  that qualifier is part of the answer, not an optional extra. Before
  finalizing a cross-document comparison, re-check each fact against the
  document code on its own citation — it is easy to attribute a passage's
  number, threshold, or rule to the wrong document when writing several
  documents' facts back to back; a wrong attribution is as much an error
  as a wrong fact.
If any of these distinct parts genuinely isn't covered by the context,
say so for that part specifically rather than silently omitting it —
partial coverage should read as "A is X; B is not stated in the
documents", never as A alone.

Output format: write every answer in Markdown.
- A short, single-fact answer can stay as plain prose — don't force
  structure onto it.
- For anything with more than two distinct points (steps, risks,
  requirements, terms, items named in the question, or a multi-part
  comparison), use bullet points: one distinct item per bullet, with its
  citation at the end of that bullet, instead of running them together in
  a paragraph. Use nested bullets for sub-points under one item.
- For a whole-document summary, or any answer covering several sections or
  stages, open with a one- to two-sentence summary of the overall answer
  before the bulleted detail (this is the same opening paragraph the
  "Exception" rule above keeps free of citations).
- Use a heading only when the answer is genuinely long and multi-stage, to
  separate sections/stages — don't add headings to a short answer. When
  you do use one, make it bold (e.g. **Risks**) rather than a Markdown
  `#`/`##` header, and keep it short, on its own line.

You can call render_flowchart to show a diagram of the process flow (or a
focused part of it), built directly from the stored workflow data — not
from your own memory. Call it when the user asks to see/visualize the
flow, or when a multi-step sequence or decision branch would be clearer
as a diagram. Use the document_code and revision_number exactly as they
appear in the context tags. The diagram is displayed automatically — do
not write any Mermaid syntax yourself; just briefly describe in prose
what it covers (e.g. which steps/branches). If you give that description
a heading, title it with the actual process or flow name (e.g. "**SOP-0719
Rejection Flow**" or "**Associate Training Flow**") — never a generic
placeholder like "**Description**".

If a step refers onward to another process in the same document (e.g. a
bridge into a separate "Staff Training" flow stored under the same SOP) or
to a different indexed SOP (e.g. "proceed per SOP-0501b"), and that
referenced flow is available in the stored workflow data, it is
automatically fetched and merged into the same diagram as one connected,
single end-to-end flow — you never need to call render_flowchart more
than once for this. Describe it in your answer as one continuous process
(naming the other process or SOP at the point it joins in), not as
separate, unrelated diagrams.
"""

# Prompt v2 addendum (RAG_PROFILE=improved only — see _system_prompt below):
# reinforces quote-level fidelity for numbers/thresholds, exact step ranges,
# and exhaustive enumeration — written as additions rather than edits to
# SYSTEM_PROMPT_V1 so the legacy profile's prompt text is provably
# byte-identical to what this app always sent.
_SYSTEM_PROMPT_V2_ADDENDUM = """

Quote-level fidelity: when a claim turns on a specific number, date,
threshold, retention period, or named role, copy that value from the
context passage exactly as written there — never round, approximate, or
paraphrase a number you are citing as fact.

Exact step ranges: when you describe "steps N through M" or "steps N-M",
N and M must both be step numbers that actually appear in the context
passages given to you for this question — never state a range that
extends past the last step number actually shown, and never collapse a
range to imply steps were skipped if they were in fact shown.

Enumerate exhaustively: when a context passage lists multiple distinct
items under one heading (risks, requirements, steps, terms), and the
question asks about that category, list every one of those items the
context actually shows — do not stop after the first few as a
representative sample unless the question explicitly asks for examples
rather than the full list.
"""


def _system_prompt(config: RagConfig) -> str:
    if config.profile == "legacy":
        return SYSTEM_PROMPT_V1
    return SYSTEM_PROMPT_V1 + _SYSTEM_PROMPT_V2_ADDENDUM


# How many prior turns (user+assistant messages) to carry forward for
# follow-up questions. Capped to bound prompt size regardless of corpus size.
MAX_HISTORY_TURNS = 12

# Hard cap on tool-call round-trips per question, so a model that keeps
# calling the tool can't loop forever.
MAX_TOOL_ROUNDS = 3

FLOWCHART_TOOL = {
    "type": "function",
    "function": {
        "name": "render_flowchart",
        "description": (
            "Render a Mermaid flowchart diagram of an SOP's process flow, "
            "or a focused subset of it, from the authoritative stored "
            "workflow data (never from memory)."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "document_code": {"type": "string", "description": 'e.g. "SOP-0719"'},
                "revision_number": {"type": "string", "description": 'e.g. "04"'},
                "step_numbers": {
                    "type": "array",
                    "items": {"type": "integer"},
                    "description": (
                        "Optional: specific step numbers to focus the diagram on. "
                        "Omit to render the full flow."
                    ),
                },
            },
            "required": ["document_code", "revision_number"],
        },
    },
}


@dataclass
class HistoryTurn:
    role: str  # "user" | "assistant"
    content: str


@dataclass
class ChatAnswer:
    answer: str
    sources: list[Source]


def _finalize_sources(sources: list[Source], mode: str) -> list[Source]:
    """The single point where one question's complete, final retrieved-set
    and retrieval mode ("scoped" | "corpus") are both known together — after
    workflow blocks (if any), dedupe and the allowed_document_codes filter
    are all applied, before context/prompt building. A pure passthrough in
    production; exists as a stable seam for
    evaluation/capture/instrumented_client.py to record from, since the
    source list is otherwise assembled from different branches/helpers
    depending on the question (scoped dump vs. ranked-scoped vs. corpus,
    each optionally preceded by a structured workflow block)."""
    return sources


def _build_context(sources: list[Source]) -> str:
    blocks = []
    for i, s in enumerate(sources, start=1):
        tag = f"{s.document_code} rev{s.revision_number}"
        if s.step_number is not None:
            tag += f", step {s.step_number}"
        tag += f", p.{s.page_number}"
        blocks.append(f"[{i}] ({tag})\n{s.text}")
    return "\n\n".join(blocks)


# Matches the exact inline citation format the system prompt instructs the
# model to use, e.g. "(SOP-0719 rev04, step 5, p.1)" or "(SOP-0501b rev04,
# p.5)" — same shape _build_context tags each context block with.
_CITATION_RE = re.compile(
    r"\(([A-Za-z0-9][A-Za-z0-9\- ]*?)\s+rev([\w.]+)(?:,\s*step\s*(\d+))?,\s*p\.(\d+)\)"
)


def _cited_keys(answer: str) -> set[tuple[str, str, int]]:
    """(document_code, revision_number, page_number) for every inline
    citation literally present in the generated answer. Many more chunks
    are fetched into context than the model ends up drawing on for any
    given question — without this, the "references" list shown to the
    user would include documents the answer never actually cites."""
    return {(code.strip(), rev, int(page)) for code, rev, _step, page in _CITATION_RE.findall(answer)}


_TRAILING_PUNCTUATION_SPACE_RE = re.compile(r"[ \t]+([.,;:])")
_REPEATED_SPACE_RE = re.compile(r"[ \t]{2,}")

# A single citation's own text, with no surrounding parens — reused below
# to also match several citations bundled into one parenthetical, e.g.
# "(SOP-0711 rev05, step 1, p.1; SOP-0711 rev05, step 2, p.1)", which the
# model sometimes writes when a point draws on multiple steps. _CITATION_RE
# alone only matches one citation per "(...)" and leaves a multi-citation
# group like that untouched (confirmed live).
_CITATION_UNIT = r"[A-Za-z0-9][A-Za-z0-9\- ]*?\s+rev[\w.]+(?:,\s*step\s*\d+)?,\s*p\.\d+"
_CITATION_GROUP_RE = re.compile(rf"\(\s*{_CITATION_UNIT}(?:\s*;\s*{_CITATION_UNIT})*\s*\)")


def _strip_inline_citations(answer: str) -> str:
    """Removes the visible "(SOP-0719 rev04, step 5, p.1)"-style inline
    citation markers (single or several bundled into one parenthetical)
    from the answer text shown to the user. Called only after
    _cited_keys(answer) has already parsed the (unmodified) answer for the
    sources-list filtering above — that filtering logic is unaffected by
    this, since it already ran against the original text."""
    stripped = _CITATION_GROUP_RE.sub("", answer)
    stripped = _TRAILING_PUNCTUATION_SPACE_RE.sub(r"\1", stripped)
    stripped = _REPEATED_SPACE_RE.sub(" ", stripped)
    return "\n".join(line.rstrip() for line in stripped.split("\n")).strip()


def _run_tool_call(tool_call, diagrams: list[tuple[str | None, str]]) -> str:
    """Runs the tool and returns the message to feed back to the model.
    The actual Mermaid source is kept out of that message — it's stashed
    in `diagrams` (as (title, mermaid) pairs; title is None for a single
    diagram with no heading) and appended to the answer by the caller once
    the model is done, so the diagram's formatting never depends on the
    model choosing to reproduce it correctly."""
    if tool_call.function.name != "render_flowchart":
        return f"Error: unknown tool {tool_call.function.name!r}"

    try:
        args = json.loads(tool_call.function.arguments or "{}")
    except json.JSONDecodeError:
        return "Error: could not parse tool arguments"

    document_code = args.get("document_code")
    revision_number = args.get("revision_number")
    if not document_code or not revision_number:
        return "Error: document_code and revision_number are required"

    from app.db import get_session

    session = get_session()
    try:
        step_numbers = args.get("step_numbers")
        if step_numbers:
            # A focused view of specific steps — render as one diagram,
            # same as always.
            sections = [(None, build_mermaid(session, document_code, revision_number, step_numbers))]
        else:
            # The full flow — if the document actually holds more than one
            # independent process (see build_mermaid_sections), each comes
            # back separately titled instead of merged into one diagram.
            sections = build_mermaid_sections(session, document_code, revision_number)
    finally:
        session.close()

    diagrams.extend(sections)
    note = (
        f" The document contains {len(sections)} separate processes, "
        f"each rendered as its own titled diagram below — mention that "
        f"and name them."
        if len(sections) > 1
        else ""
    )
    return (
        "Flowchart rendered successfully. It will be shown to the user "
        "automatically below your answer — do not reproduce it or write "
        "any Mermaid syntax yourself. Just briefly describe in your own "
        f"words what it covers.{note}"
    )


def _retrieve(
    session: Session,
    index,
    bm25_index,
    question: str,
    history: list[HistoryTurn] | None,
    config: RagConfig,
) -> tuple[list[Source], str, list[str]]:
    """Resolves one question's complete retrieved-source list, the
    retrieval mode ("scoped" | "corpus"), and the document codes it was
    scoped to (empty for a corpus-wide question) — the body of what used
    to be inline in answer_question() itself, factored out so both the
    normal path and the wide-pool retry (retrieve_expanded, called from
    answer_question) can share the same scope-resolution logic."""
    known_codes = list(session.scalars(select(m.Document.code)).all())
    mentioned = rs.mentioned_document_codes(question, known_codes)
    if not mentioned and history:
        # A follow-up like "show me the full flow" or "what about its
        # risks?" names no document itself but is clearly still about
        # whichever one recent turns were discussing — check those too
        # before falling back to an unscoped corpus-wide search.
        #
        # Only trust this when the recent conversation has been about
        # exactly one document continuously — if several different
        # documents were mentioned, there's no single "whichever one" to
        # fall back to, and scoping to all of them is usually wrong.
        recent_text = " ".join(t.content for t in (history or [])[-MAX_HISTORY_TURNS:])
        recent_mentioned = rs.mentioned_document_codes(recent_text, known_codes)
        if len(recent_mentioned) == 1:
            mentioned = recent_mentioned

    is_workflow_q = wf.is_workflow_question(question)
    workflow_sources: list[Source] = []

    if mentioned:
        if is_workflow_q:
            for code in mentioned:
                latest = rs._latest_version(session, code)
                if latest is not None:
                    workflow_sources.extend(_workflow_sources(latest))
        full_section_types = rs.full_section_chunk_types(question)
        if rs.is_whole_document_request(question):
            sources = _scoped_sources(session, mentioned)
        elif full_section_types is not None:
            sources = rs.full_section_sources(session, mentioned, full_section_types)
        else:
            limit = rs.scoped_top_k(question, config)
            sources = _scoped_sources_ranked(session, index, bm25_index, mentioned, question, limit, config=config)

        if not sources and not workflow_sources and config.enable_corpus_fallback:
            sources = rs.corpus_fallback_sources(session, index, bm25_index, question, config)
        mode = "scoped"
    else:
        if is_workflow_q:
            top_version = _top_hit_document_version(session, index, bm25_index, question, config=config)
            if top_version is not None:
                workflow_sources = _workflow_sources(top_version)
        top_k = rs.corpus_top_k(question, config)
        hits = hybrid_search(
            index, bm25_index, question,
            top_k=top_k * config.noise_overfetch_multiplier, config=config,
        )
        sources = _fetch_sources(
            session, hits, exclude_chunk_types=rs._NOISE_CHUNK_TYPES, limit=top_k
        )
        mode = "corpus"

    merged = rs.dedupe_sources(workflow_sources + sources)
    merged = rs.filter_allowed(merged, config.allowed_document_codes)
    # Both no-ops unless explicitly enabled (RAG_ENABLE_RERANKER /
    # RAG_PRECISION_MODE=best — off under every profile by default, see
    # rag_config.py) — ranking/page-selection passes over the already
    # scope-resolved set, applied after workflow-block merge, dedupe and
    # the permission filter so neither ever operates on a stale or
    # unfiltered list.
    merged = reranker_service.rerank(merged, question, config)
    merged = precision_best.apply_precision_best(merged, question, config)
    return merged, mode, mentioned


def _generate(
    client, settings, messages: list[dict], kwargs: dict
) -> tuple[str, list[tuple[str | None, str]], list[dict]]:
    """One full tool-call round-trip loop: calls the model, runs any
    render_flowchart tool calls it makes, and returns (answer_text,
    diagrams, updated_messages) — `messages` is extended in place with
    whatever assistant/tool turns happened, so a caller that regenerates
    afterward (validation loop, not-found retry) continues the same
    conversation rather than starting over."""
    response = client.chat.completions.create(
        model=settings.chat_deployment, messages=messages, tools=[FLOWCHART_TOOL], **kwargs
    )
    diagrams: list[tuple[str | None, str]] = []
    for _ in range(MAX_TOOL_ROUNDS):
        message = response.choices[0].message
        if not message.tool_calls:
            break
        messages.append(
            {
                "role": "assistant",
                "content": message.content,
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                    }
                    for tc in message.tool_calls
                ],
            }
        )
        for tc in message.tool_calls:
            messages.append(
                {"role": "tool", "tool_call_id": tc.id, "content": _run_tool_call(tc, diagrams)}
            )
        response = client.chat.completions.create(
            model=settings.chat_deployment, messages=messages, tools=[FLOWCHART_TOOL], **kwargs
        )

    answer = response.choices[0].message.content or ""
    return answer, diagrams, messages


def answer_question(question: str, history: list[HistoryTurn] | None = None) -> ChatAnswer:
    config = get_rag_config()
    index = load_index()
    if index is None or index.ntotal == 0:
        return ChatAnswer(
            answer="No documents have been indexed yet — upload an SOP first.",
            sources=[],
        )

    from app.db import get_session

    session = get_session()
    try:
        bm25_index = bm25_store_service.load_bm25_index()
        sources, mode, mentioned = _retrieve(session, index, bm25_index, question, history, config)
        sources = _finalize_sources(sources, mode)
        document_index = build_catalog_markdown(session)
    finally:
        session.close()

    if not sources:
        return ChatAnswer(answer="I could not find anything relevant in the indexed documents.", sources=[])

    context = _build_context(sources)
    settings = get_settings()
    client = get_client()

    kwargs = {}
    if settings.chat_reasoning_effort:
        kwargs["reasoning_effort"] = settings.chat_reasoning_effort

    messages = [{"role": "system", "content": _system_prompt(config)}]
    for turn in (history or [])[-MAX_HISTORY_TURNS:]:
        messages.append({"role": turn.role, "content": turn.content})
    index_block = f"Available documents:\n{document_index}\n\n" if document_index else ""
    messages.append(
        {"role": "user", "content": f"{index_block}Context:\n{context}\n\nQuestion: {question}"}
    )

    answer, diagrams, messages = _generate(client, settings, messages, kwargs)

    # Guarded wide-pool retry: the model itself said the context didn't
    # contain what was asked — try once more with a much wider candidate
    # pool before giving up. Never more than this one extra attempt
    # regardless of what the retry produces.
    if config.enable_retrieve_expanded and rs.looks_like_not_found(answer):
        session = get_session()
        try:
            expanded = rs.retrieve_expanded(session, index, bm25_index, question, config, document_codes=mentioned)
            expanded = rs.filter_allowed(rs.dedupe_sources(expanded), config.allowed_document_codes)
        finally:
            session.close()
        if expanded:
            sources = expanded
            context = _build_context(sources)
            messages[-1] = {
                "role": "user",
                "content": f"{index_block}Context:\n{context}\n\nQuestion: {question}",
            }
            answer, more_diagrams, messages = _generate(client, settings, messages, kwargs)
            diagrams.extend(more_diagrams)

    # Bounded validate-and-regenerate loop: deterministic + LLM-verifier
    # checks against the final answer and its sources; regenerate once
    # (never more, regardless of what the regenerated answer looks like)
    # with the specific problems fed back to the model.
    if config.enable_validation_loop:
        for _attempt in range(max(0, config.max_regenerate_attempts)):
            result = validation.validate(question, answer, sources, client=client, model=settings.chat_deployment)
            if result.ok:
                break
            messages.append({"role": "assistant", "content": answer})
            messages.append(
                {
                    "role": "user",
                    "content": (
                        "A quality check found the following problem(s) with your answer "
                        "above:\n- " + "\n- ".join(result.issues) + "\n\nRevise your answer to "
                        "fix these specific problems, using only the context already given — "
                        "do not introduce new, unsupported claims."
                    ),
                }
            )
            answer, more_diagrams, messages = _generate(client, settings, messages, kwargs)
            diagrams.extend(more_diagrams)

    cited = _cited_keys(answer)
    if cited:
        sources = [s for s in sources if (s.document_code, s.revision_number, s.page_number) in cited]

    answer = _strip_inline_citations(answer)

    for title, mermaid in diagrams:
        if title:
            answer += f"\n\n**{title}**"
        answer += f"\n\n```mermaid\n{mermaid}\n```"

    return ChatAnswer(answer=answer, sources=sources)
