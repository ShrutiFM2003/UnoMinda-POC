"""
Grounded chat answers over the indexed SOP chunks (Approach Note section 4.4
"Answer generator": writes only from retrieved steps/cells, with citations).

Retrieval: embed the question, search FAISS, pull the matching chunks (and
their SOP/revision/step/page) from Postgres. Generation: the Azure OpenAI
chat deployment configured in app.llm_config writes an answer using only
that retrieved text — nothing from model memory — and every answer carries
its sources back to the caller.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import db_models as m
from app.services import bm25_store_service, workflow_context_service as wf
from app.services.catalog_service import build_catalog_markdown
from app.services.flowchart_service import build_mermaid
from app.services.hybrid_search_service import hybrid_search
from app.llm_config import get_client, get_settings
from app.services.vector_store_service import load_index

SYSTEM_PROMPT = """\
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

You can call render_flowchart to show a diagram of the process flow (or a
focused part of it), built directly from the stored workflow data — not
from your own memory. Call it when the user asks to see/visualize the
flow, or when a multi-step sequence or decision branch would be clearer
as a diagram. Use the document_code and revision_number exactly as they
appear in the context tags. The diagram is displayed automatically — do
not write any Mermaid syntax yourself; just briefly describe in prose
what it covers (e.g. which steps/branches).
"""

# How many prior turns (user+assistant messages) to carry forward for
# follow-up questions. Capped to bound prompt size regardless of corpus size.
MAX_HISTORY_TURNS = 12

# Hard cap on tool-call round-trips per question, so a model that keeps
# calling the tool can't loop forever.
MAX_TOOL_ROUNDS = 3

# Bound on how many semantically-ranked chunks go into the prompt for a
# corpus-wide question. Independent of total corpus size (unlike the old
# top_k=index.ntotal, which handed the model literally every indexed chunk
# from every document). A document-scoped question (one naming a known
# document code — see `_scoped_sources`) bypasses this cap entirely and
# gets that document's full chunk set instead, since a summary needs the
# whole thing, not just the top matches.
#
# Lowered from 40: hybrid_search() already fully ranks its whole candidate
# pool via RRF before any truncation happens, so this constant only moves
# the truncation point — it has no way to change which chunk ranks where,
# only how many low-ranked extras ride along into the prompt. Real
# evaluation data (evaluation/runs/optimized60_timed) showed corpus-mode
# Hit Rate@5 already at 1.0 for most of these rows well before the cap,
# with true-hit counts far below 40 (e.g. 13/40, 4/40, 1/40) — meaning most
# of those 40 slots were irrelevant filler actively hurting Context
# Precision for no retrieval-quality benefit. 15 keeps comfortable headroom
# above the Hit Rate@5/MRR window (k=5) while cutting that filler sharply.
CORPUS_SEARCH_TOP_K = 15

# Bound on how many hybrid-ranked chunks go into the prompt for a
# document-scoped question that is NOT a whole-document summary/overview
# request (see _is_whole_document_request) and not a workflow-sequence
# question (see workflow_context_service.is_workflow_question, which gets
# the structured step list instead). Smaller than CORPUS_SEARCH_TOP_K since
# one document has far fewer chunks than the whole corpus — ranking was
# previously entirely absent for scoped questions (_scoped_sources returned
# every chunk unordered), which left scoped-mode Hit Rate@5/MRR close to
# meaningless (see evaluation/README.md "Known limitations").
#
# Lowered from 15 for the same reason as CORPUS_SEARCH_TOP_K above: real
# data showed a median of only ~4-5 true-hit chunks per scoped question
# against a 15-slot cap (e.g. one row at 1/15), while Hit Rate@5 was
# already 1.0 for nearly all of them — the correct chunk already ranks
# inside the top 5, so an 8-slot cap keeps headroom above that window
# without the extra filler that was capping Context Precision low.
SCOPED_SEARCH_TOP_K = 8

# Phrases indicating the user wants the whole named document covered (every
# step/risk/term indexed for it), not just the parts most relevant to a
# narrow question — matches the language SYSTEM_PROMPT above already uses
# for this case. These questions keep getting the full, unranked
# _scoped_sources() dump; only narrower scoped questions are now ranked.
_WHOLE_DOCUMENT_PHRASES = (
    "summarize", "summary", "overview", "walkthrough", "walk through",
    "walk me through", "explain the whole", "explain the entire",
    "describe the whole", "describe the entire", "entire document",
    "whole document", "full document",
)


def _is_whole_document_request(question: str) -> bool:
    lower = (question or "").lower()
    return any(phrase in lower for phrase in _WHOLE_DOCUMENT_PHRASES)


# A named, multi-row structured section (risk matrix, CSR table, revision
# history, reference-documents table) whose full set a ranked top-K search
# can't reliably return intact — the table's rows are chunked individually
# (see chunking_service.py), so truncation can silently drop some of them
# while the model still presents what it got as the complete section, or
# wrongly claims the missing rows don't exist. Confirmed live on this
# project's own evaluation dataset (evaluation/runs/optimized60_timed):
# "Describe SOP-0711's full risk matrix" and "What customer-specific
# requirements are called out in SOP-0719, SOP-0705 and SOP-703 R" each
# got judged as hallucinating/incomplete for exactly this reason. Each
# phrase below is deliberately specific (the literal compound term, not a
# bare topic word like "risk") so a narrow question about ONE named risk
# or term — which should still go through ranked retrieval, not a full
# section dump — doesn't false-trigger this path.
_FULL_SECTION_TRIGGERS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("risk matrix", ("risk", "opportunity")),
    ("opportunity matrix", ("risk", "opportunity")),
    ("risk and opportunity assessment", ("risk", "opportunity")),
    ("customer specific requirement", ("customer_requirement",)),
    ("customer-specific requirement", ("customer_requirement",)),
    ("revision history", ("revision_history",)),
    ("reference document", ("document_reference",)),
)


def _full_section_chunk_types(question: str) -> tuple[str, ...] | None:
    lower = (question or "").lower()
    for phrase, chunk_types in _FULL_SECTION_TRIGGERS:
        if phrase in lower:
            return chunk_types
    return None

# "heading" chunks (section banner titles like "RISK AND OPPORTUNITY
# ASSESSMENT (Reviewed once in 12 months)") are excluded from the generic
# ranking-based retrieval paths below: a question naming that same topic
# reads deceptively close to the banner text itself, so it can out-rank the
# real content underneath it — confirmed live: a bounded top-40 search for
# "risk and opportunity assessment" returned mostly heading chunks, and 7
# of 10 documents' actual risk data never made it into context despite
# existing.
#
# "revision_history" and "document_reference" chunks get the same
# treatment, for the same reason: they are numerous (a single document can
# have a dozen+ revision-history rows), generically worded (dates, revision
# numbers, form codes), and semantically close to a wide range of unrelated
# questions. Confirmed live across both scoped and corpus-wide ranked
# retrieval: Q320/Q415/Q464/Q070/Q565 each had their final retrieved set
# dominated by 5-13 revision_history chunks against only 1-2 chunks that
# actually answered the question (context_precision as low as 0.067), and
# Q179/Q113 showed the same crowding from document_reference chunks.
#
# All three excluded types are still fully reachable when a question
# actually asks for that section: `_scoped_sources` returns everything
# unranked for a whole-document request (headings included — useful for
# "summarize this document"), and `_full_section_sources` fetches every
# revision_history/document_reference row directly, unranked, for the
# "revision history" / "reference document" triggers in
# `_FULL_SECTION_TRIGGERS`. So excluding these types from the *generic*
# ranked path only ever removes noise, never a section a question actually
# requested. Over-fetch by this multiplier so filtering them out never
# shrinks the final result below the cap.
_HEADING_OVERFETCH_MULTIPLIER = 4
_NOISE_CHUNK_TYPES = frozenset({"heading", "revision_history", "document_reference"})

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
class Source:
    document_code: str
    revision_number: str
    chunk_type: str
    step_number: int | None
    page_number: int
    text: str
    score: float


@dataclass
class ChatAnswer:
    answer: str
    sources: list[Source]


def _source_from_chunk(chunk: m.DocumentChunk, score: float) -> Source:
    version = chunk.document_version
    return Source(
        document_code=version.document.code,
        revision_number=version.revision_number,
        chunk_type=chunk.chunk_type,
        step_number=chunk.ref_step_number,
        page_number=chunk.page_number,
        text=chunk.text,
        score=score,
    )


def _fetch_sources(
    session: Session,
    hits: list[tuple[int, float]],
    *,
    exclude_chunk_types: frozenset[str] = frozenset(),
    limit: int | None = None,
) -> list[Source]:
    sources = []
    for chunk_id, score in hits:
        chunk = session.get(m.DocumentChunk, chunk_id)
        if chunk is None:
            continue  # stale FAISS id (e.g. index not yet saved after a delete)
        if chunk.chunk_type in exclude_chunk_types:
            continue
        sources.append(_source_from_chunk(chunk, score))
        if limit is not None and len(sources) >= limit:
            break
    return sources


def _normalize_code(text: str) -> str:
    """Strip everything but letters/digits and uppercase, so "SOP-0719",
    "SOP 0719" and "sop0719" all compare equal."""
    return re.sub(r"[^A-Za-z0-9]", "", text).upper()


_DIGIT_RUN_RE = re.compile(r"\d+")


def _code_match_keys(code: str) -> set[str]:
    """Every normalized form a document code should be recognized under:
    itself, plus the same code with leading zeros stripped from its
    numeric part. Confirmed live: real questions casually drop the
    leading zero ("SOP-711" for "SOP-0711", "SOP-501b" for "SOP-0501b"),
    and without this, `_mentioned_document_codes` missed the document
    entirely and fell back to a much weaker ranked corpus search. Safe
    for the current codes (no two differ only by zero-padding — e.g.
    "SOP-702R" vs "SOP-703 R" differ in the digits themselves, not
    padding, so stripping zeros never makes them collide); if a future
    document code ever did collide this way, both would simply become
    reachable by the shared shorthand, same as today's exact-code
    ambiguity would be."""
    normalized = _normalize_code(code)
    variants = {normalized}
    match = _DIGIT_RUN_RE.search(normalized)
    if match:
        stripped = match.group().lstrip("0") or "0"
        if stripped != match.group():
            variants.add(normalized[: match.start()] + stripped + normalized[match.end() :])
    return variants


def _mentioned_document_codes(question: str, codes: list[str]) -> list[str]:
    normalized_question = _normalize_code(question)
    return [
        code
        for code in codes
        if any(key in normalized_question for key in _code_match_keys(code))
    ]


def _latest_version(session: Session, code: str) -> m.DocumentVersion | None:
    document = session.scalar(select(m.Document).where(m.Document.code == code))
    if document is None or not document.versions:
        return None
    return max(document.versions, key=lambda v: v.created_at)


def _scoped_sources(session: Session, document_codes: list[str]) -> list[Source]:
    """Every chunk of each named document's latest (most recently loaded)
    revision — bypasses semantic ranking entirely, so a "summarize this
    document" question gets the whole document, not just its top matches."""
    sources: list[Source] = []
    for code in document_codes:
        latest = _latest_version(session, code)
        if latest is None:
            continue
        for chunk in latest.chunks:
            sources.append(_source_from_chunk(chunk, score=1.0))
    return sources


# The section's own banner heading (e.g. "RISK AND OPPORTUNITY ASSESSMENT
# (Reviewed once in 12 months)") is chunk_type="heading", not one of the
# row types above — but it's where section-level facts like review
# frequency live, and its absence/presence is how the model would notice a
# section has zero entries (e.g. "OPPORTUNITY MATRIX:" with no following
# opportunity-type chunk). Confirmed live: a first version of this fetch
# that pulled only the row chunk_types regressed a previously-correct
# answer by losing the review-frequency fact that lives in the heading.
_HEADING_KEYWORDS_BY_CHUNK_TYPE = {
    "risk": ("risk",),
    "opportunity": ("opportunity",),
    "customer_requirement": ("customer",),
    "revision_history": ("revision",),
    "document_reference": ("reference",),
}


def _full_section_sources(
    session: Session, document_codes: list[str], chunk_types: tuple[str, ...]
) -> list[Source]:
    """Every chunk of a specific structured, multi-row section (risk
    matrix, CSR table, revision history, ...) across the named document(s),
    plus that section's own heading chunk(s) — bypasses ranking entirely,
    like _scoped_sources, but scoped to one section instead of the whole
    document. See _FULL_SECTION_TRIGGERS for why this exists."""
    heading_keywords = {kw for ct in chunk_types for kw in _HEADING_KEYWORDS_BY_CHUNK_TYPE.get(ct, ())}
    sources: list[Source] = []
    for code in document_codes:
        latest = _latest_version(session, code)
        if latest is None:
            continue
        for chunk in latest.chunks:
            if chunk.chunk_type in chunk_types:
                sources.append(_source_from_chunk(chunk, score=1.0))
            elif chunk.chunk_type == "heading" and any(kw in chunk.text.lower() for kw in heading_keywords):
                sources.append(_source_from_chunk(chunk, score=1.0))
    return sources


def _scoped_sources_ranked(
    session: Session,
    index,
    bm25_index,
    document_codes: list[str],
    question: str,
    limit: int = SCOPED_SEARCH_TOP_K,
) -> list[Source]:
    """Like _scoped_sources, but ranks each named document's own chunks by
    relevance to the question (hybrid vector+BM25 search restricted to that
    document's chunk ids) instead of returning every chunk unordered — see
    SCOPED_SEARCH_TOP_K. Over-fetches and excludes heading/revision_history/
    document_reference chunks the same way the corpus-wide ranked path does
    — see _NOISE_CHUNK_TYPES."""
    sources: list[Source] = []
    for code in document_codes:
        latest = _latest_version(session, code)
        if latest is None:
            continue
        candidate_ids = {c.id for c in latest.chunks}
        if not candidate_ids:
            continue
        hits = hybrid_search(
            index,
            bm25_index,
            question,
            top_k=limit * _HEADING_OVERFETCH_MULTIPLIER,
            candidate_chunk_ids=candidate_ids,
        )
        sources.extend(
            _fetch_sources(session, hits, exclude_chunk_types=_NOISE_CHUNK_TYPES, limit=limit)
        )
    return sources


def _workflow_sources(version: m.DocumentVersion) -> list[Source]:
    """The complete, correctly-ordered step sequence for one document
    version's workflow, as its own citeable Source blocks — see
    workflow_context_service.build_workflow_context. Empty if this document
    has no extracted workflow (e.g. a non-process SOP) or no workflow
    question was asked."""
    if version.workflow is None:
        return []
    blocks = wf.build_workflow_context(version.workflow)
    return [
        Source(
            document_code=version.document.code,
            revision_number=version.revision_number,
            chunk_type="step",
            step_number=b.step_number,
            page_number=b.page_number,
            text=b.text,
            score=1.0,
        )
        for b in blocks
    ]


def _top_hit_document_version(
    session: Session, index, bm25_index, question: str
) -> m.DocumentVersion | None:
    """Best-guess target document for a workflow question that names no
    document explicitly (e.g. "what are the steps to escalate a risk") —
    the document holding the single highest-ranked hybrid-search hit."""
    hits = hybrid_search(index, bm25_index, question, top_k=1)
    if not hits:
        return None
    chunk_id, _score = hits[0]
    chunk = session.get(m.DocumentChunk, chunk_id)
    return chunk.document_version if chunk is not None else None


def _finalize_sources(sources: list[Source], mode: str) -> list[Source]:
    """The single point where one question's complete, final retrieved-set
    and retrieval mode ("scoped" | "corpus") are both known together — after
    workflow blocks (if any) are merged in, before context/prompt building.
    A pure passthrough in production; exists as a stable seam for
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


def _run_tool_call(tool_call, diagrams: list[str]) -> str:
    """Runs the tool and returns the message to feed back to the model.
    The actual Mermaid source is kept out of that message — it's stashed
    in `diagrams` and appended to the answer by the caller once the model
    is done, so the diagram's formatting never depends on the model
    choosing to reproduce it correctly."""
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
        mermaid = build_mermaid(session, document_code, revision_number, args.get("step_numbers"))
    finally:
        session.close()

    diagrams.append(mermaid)
    return (
        "Flowchart rendered successfully. It will be shown to the user "
        "automatically below your answer — do not reproduce it or write "
        "any Mermaid syntax yourself. Just briefly describe in your own "
        "words what it covers."
    )


def answer_question(question: str, history: list[HistoryTurn] | None = None) -> ChatAnswer:
    index = load_index()
    if index is None or index.ntotal == 0:
        return ChatAnswer(
            answer="No documents have been indexed yet — upload an SOP first.",
            sources=[],
        )

    from app.db import get_session

    session = get_session()
    try:
        known_codes = list(session.scalars(select(m.Document.code)).all())
        mentioned = _mentioned_document_codes(question, known_codes)
        if not mentioned and history:
            # A follow-up like "show me the full flow" or "what about its
            # risks?" names no document itself but is clearly still about
            # whichever one recent turns were discussing — check those too
            # before falling back to an unscoped corpus-wide search, or a
            # follow-up like this would get citations from unrelated SOPs
            # even when the model (reading the same history) answers about
            # the right one.
            #
            # Only trust this when the recent conversation has been about
            # exactly one document continuously — if several different
            # documents were mentioned, there's no single "whichever one"
            # to fall back to, and scoping to all of them is usually wrong.
            # Confirmed live: a fresh, unrelated corpus-wide question asked
            # after a conversation spanning 4 different documents was
            # wrongly scoped to just those 4 instead of searching the
            # whole corpus.
            recent_text = " ".join(t.content for t in (history or [])[-MAX_HISTORY_TURNS:])
            recent_mentioned = _mentioned_document_codes(recent_text, known_codes)
            if len(recent_mentioned) == 1:
                mentioned = recent_mentioned
        bm25_index = bm25_store_service.load_bm25_index()
        is_workflow_q = wf.is_workflow_question(question)
        workflow_sources: list[Source] = []

        if mentioned:
            if is_workflow_q:
                for code in mentioned:
                    latest = _latest_version(session, code)
                    if latest is not None:
                        workflow_sources.extend(_workflow_sources(latest))
            full_section_types = _full_section_chunk_types(question)
            if _is_whole_document_request(question):
                # Genuine whole-document request: fetch the entire chunk
                # set directly, since a summary needs everything indexed
                # for it, not just the top matches for this one question.
                sources = _scoped_sources(session, mentioned)
            elif full_section_types is not None:
                # A full-section request (e.g. "the complete risk matrix"):
                # fetch every row of that section directly, unranked — see
                # _FULL_SECTION_TRIGGERS.
                sources = _full_section_sources(session, mentioned, full_section_types)
            else:
                # A narrower scoped question: rank this document's own
                # chunks instead of handing the model every chunk unordered
                # (see SCOPED_SEARCH_TOP_K).
                sources = _scoped_sources_ranked(session, index, bm25_index, mentioned, question)
        else:
            if is_workflow_q:
                top_version = _top_hit_document_version(session, index, bm25_index, question)
                if top_version is not None:
                    workflow_sources = _workflow_sources(top_version)
            # No document named: rank across the whole corpus (hybrid
            # vector+BM25), bounded to CORPUS_SEARCH_TOP_K so prompt size
            # stays independent of how many documents are indexed in total.
            hits = hybrid_search(index, bm25_index, question, top_k=CORPUS_SEARCH_TOP_K * _HEADING_OVERFETCH_MULTIPLIER)
            sources = _fetch_sources(
                session, hits, exclude_chunk_types=_NOISE_CHUNK_TYPES, limit=CORPUS_SEARCH_TOP_K
            )

        # Workflow blocks go first: one authoritative, correctly-ordered
        # unit the model can transcribe directly for a step-sequence
        # question, ahead of (not instead of) the normally retrieved
        # chunks, so a question combining a workflow ask with something
        # else ("list the steps and the related risks") still gets both.
        sources = _finalize_sources(workflow_sources + sources, "scoped" if mentioned else "corpus")
        document_index = build_catalog_markdown(session)
    finally:
        session.close()

    if not sources:
        return ChatAnswer(answer="I could not find anything relevant in the indexed documents.", sources=[])

    context = _build_context(sources)
    settings = get_settings()
    client = get_client()

    kwargs = {}
    if settings.reasoning_effort:
        kwargs["reasoning_effort"] = settings.reasoning_effort

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for turn in (history or [])[-MAX_HISTORY_TURNS:]:
        messages.append({"role": turn.role, "content": turn.content})
    index_block = f"Available documents:\n{document_index}\n\n" if document_index else ""
    messages.append(
        {"role": "user", "content": f"{index_block}Context:\n{context}\n\nQuestion: {question}"}
    )

    response = client.chat.completions.create(
        model=settings.chat_deployment,
        messages=messages,
        tools=[FLOWCHART_TOOL],
        **kwargs,
    )

    diagrams: list[str] = []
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
            model=settings.chat_deployment,
            messages=messages,
            tools=[FLOWCHART_TOOL],
            **kwargs,
        )

    answer = response.choices[0].message.content or ""

    cited = _cited_keys(answer)
    if cited:
        sources = [s for s in sources if (s.document_code, s.revision_number, s.page_number) in cited]

    for mermaid in diagrams:
        answer += f"\n\n```mermaid\n{mermaid}\n```"

    return ChatAnswer(answer=answer, sources=sources)
