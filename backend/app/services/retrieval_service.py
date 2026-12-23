"""
Retrieval: everything that decides WHICH chunks answer a question, before
chat_service.py builds a prompt from them — scope resolution (does the
question name a known document?), hybrid vector+BM25 candidate ranking,
deduplication, adaptive top-k, an optional corpus-wide fallback within the
caller's permitted documents, and the optional wide-pool retry used when a
first-pass answer claims the context doesn't contain something.

Every top-k / fallback / fusion tunable here is read from an explicit
`RagConfig` (app/rag_config.py) rather than a hardcoded constant — pass
`get_rag_config()`'s result (or a profile/test-specific RagConfig) in; there
is no module-level default profile baked into this file.

chat_service.py imports several of this module's functions BY NAME (not
module-qualified) specifically so evaluation/capture/instrumented_client.py
can keep monkey-patching them by reassigning `app.services.chat_service.
<name>` for timing capture, exactly as it already documents doing for
hybrid_search_service.hybrid_search — moving these functions here changes
nothing about that mechanism as long as chat_service.py keeps importing
them as bare names (`from app.services.retrieval_service import
_fetch_sources, ...`) and calling them unqualified.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import db_models as m
from app.rag_config import RagConfig
from app.services import bm25_store_service
from app.services import workflow_context_service as wf
from app.services.hybrid_search_service import hybrid_search


@dataclass
class Source:
    document_code: str
    revision_number: str
    chunk_type: str
    step_number: int | None
    page_number: int
    text: str
    score: float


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


# --------------------------------------------------------------- dedupe --

def _source_identity(s: Source) -> tuple:
    """Stand-in for a chunk's primary key: Source itself carries no chunk
    id (chat_service.ChatAnswer.sources is the public, DB-id-free shape the
    frontend and evaluation capture already depend on), so identity is this
    tuple of everything that would differ between two distinct chunks.
    Two different real chunks landing on the exact same tuple would have to
    share document, revision, type, step, page AND text — indistinguishable
    in every way that matters to the answer, so treating them as one
    dedupes without any real information loss."""
    return (s.document_code, s.revision_number, s.chunk_type, s.step_number, s.page_number, s.text)


def dedupe_sources(sources: list[Source]) -> list[Source]:
    """First occurrence wins (keeps the highest-priority copy — workflow
    blocks and higher-ranked hits are always placed earlier in the list
    they're deduped from), order otherwise preserved. Needed because a
    workflow-prefixed answer can otherwise cite the exact same step twice
    (once from `_workflow_sources`, once again from ranked retrieval
    surfacing that same chunk), and `_full_section_sources` plus a ranked
    fetch can likewise both return the section's own heading chunk."""
    seen: set[tuple] = set()
    out: list[Source] = []
    for s in sources:
        key = _source_identity(s)
        if key in seen:
            continue
        seen.add(key)
        out.append(s)
    return out


def filter_allowed(sources: list[Source], allowed_document_codes: frozenset[str] | None) -> list[Source]:
    """Drops any source whose document isn't in `allowed_document_codes`.
    A no-op when that's None (the app's current, unrestricted-access
    default — see RagConfig.allowed_document_codes) — this is the one hook
    a future permission layer would call with a real, non-None allow-list,
    applied here so every retrieval path (scoped, corpus, full-section,
    workflow, fallback, expanded) is filtered the same way rather than
    each needing its own check."""
    if allowed_document_codes is None:
        return sources
    return [s for s in sources if s.document_code in allowed_document_codes]


# --------------------------------------------------------- code matching --

def _normalize_code(text: str) -> str:
    """Strip everything but letters/digits and uppercase, so "SOP-0719",
    "SOP 0719" and "sop0719" all compare equal."""
    return re.sub(r"[^A-Za-z0-9]", "", text).upper()


_DIGIT_RUN_RE = re.compile(r"\d+")


def _code_match_keys(code: str) -> set[str]:
    """Every normalized form a document code should be recognized under:
    itself, the same code with leading zeros stripped from its numeric
    part, AND the same code zero-padded a bit wider. Confirmed live: real
    questions casually drop the leading zero ("SOP-711" for "SOP-0711",
    "SOP-501b" for "SOP-0501b") — the stripped variant covers that.

    The padded variants cover the opposite, less common but real
    direction: a stored code that happens to have NO leading zero
    (e.g. "SOP-711") while a question adds one ("SOP-0711") — stripping
    alone can't produce a match there, since a shorter digit run is never
    a substring of a longer, zero-inserted one. Padding to a couple of
    wider widths (this corpus's own codes are consistently 3-4 digits)
    covers that without having to know the "right" width up front."""
    normalized = _normalize_code(code)
    variants = {normalized}
    match = _DIGIT_RUN_RE.search(normalized)
    if match:
        digits = match.group()
        stripped = digits.lstrip("0") or "0"
        if stripped != digits:
            variants.add(normalized[: match.start()] + stripped + normalized[match.end() :])
        for width in (len(digits) + 1, len(digits) + 2):
            padded = digits.zfill(width)
            if padded != digits:
                variants.add(normalized[: match.start()] + padded + normalized[match.end() :])
    return variants


def mentioned_document_codes(question: str, codes: list[str]) -> list[str]:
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


# ------------------------------------------------------- broad questions --

# A question asking for an entire category/list rather than one narrow
# fact genuinely needs more of the corpus/document to answer completely —
# see RagConfig.scoped_top_k_broad / corpus_top_k_broad. Deliberately
# phrase-based like the workflow/whole-document heuristics beside it, not a
# length or word-count heuristic, since a long but narrow question should
# not get the wider cap.
_BROAD_PHRASES = (
    "list all", "list every", "all of the", "every one of", "each of the",
    "all the risks", "all the steps", "all steps", "all risks",
    "every risk", "every step", "every requirement", "all requirements",
    "all customer requirements", "complete list", "full list",
    "enumerate all", "enumerate every",
)


def is_broad_question(question: str) -> bool:
    lower = (question or "").lower()
    return any(phrase in lower for phrase in _BROAD_PHRASES)


# ------------------------------------------------------- whole document --

_WHOLE_DOCUMENT_PHRASES = (
    "summarize", "summary", "overview", "walkthrough", "walk through",
    "walk me through", "explain the whole", "explain the entire",
    "describe the whole", "describe the entire", "entire document",
    "whole document", "full document",
)


def is_whole_document_request(question: str) -> bool:
    lower = (question or "").lower()
    return any(phrase in lower for phrase in _WHOLE_DOCUMENT_PHRASES)


# A named, multi-row structured section (risk matrix, CSR table, revision
# history, reference-documents table) whose full set a ranked top-K search
# can't reliably return intact — see chat_service.py's historical docstring
# for the confirmed-live regressions this guards against.
_FULL_SECTION_TRIGGERS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("risk matrix", ("risk", "opportunity")),
    ("opportunity matrix", ("risk", "opportunity")),
    ("risk and opportunity assessment", ("risk", "opportunity")),
    ("customer specific requirement", ("customer_requirement",)),
    ("customer-specific requirement", ("customer_requirement",)),
    ("revision history", ("revision_history",)),
    ("reference document", ("document_reference",)),
)


def full_section_chunk_types(question: str) -> tuple[str, ...] | None:
    lower = (question or "").lower()
    for phrase, chunk_types in _FULL_SECTION_TRIGGERS:
        if phrase in lower:
            return chunk_types
    return None


_HEADING_KEYWORDS_BY_CHUNK_TYPE = {
    "risk": ("risk",),
    "opportunity": ("opportunity",),
    "customer_requirement": ("customer",),
    "revision_history": ("revision",),
    "document_reference": ("reference",),
}

_NOISE_CHUNK_TYPES = frozenset({"heading", "revision_history", "document_reference"})


# ------------------------------------------------------------- fetching --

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


def full_section_sources(
    session: Session, document_codes: list[str], chunk_types: tuple[str, ...]
) -> list[Source]:
    """Every chunk of a specific structured, multi-row section (risk
    matrix, CSR table, revision history, ...) across the named document(s),
    plus that section's own heading chunk(s) — bypasses ranking entirely,
    like `_scoped_sources`, but scoped to one section instead of the whole
    document."""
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
    limit: int,
    *,
    config: RagConfig | None = None,
) -> list[Source]:
    """Like `_scoped_sources`, but ranks each named document's own chunks
    by relevance to the question (hybrid vector+BM25 search restricted to
    that document's chunk ids) instead of returning every chunk unordered.
    Over-fetches and excludes heading/revision_history/document_reference
    chunks the same way the corpus-wide ranked path does."""
    overfetch = config.noise_overfetch_multiplier if config is not None else 4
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
            top_k=limit * overfetch,
            candidate_chunk_ids=candidate_ids,
            config=config,
        )
        sources.extend(
            _fetch_sources(session, hits, exclude_chunk_types=_NOISE_CHUNK_TYPES, limit=limit)
        )
    return sources


def _workflow_sources(version: m.DocumentVersion) -> list[Source]:
    """The complete, correctly-ordered step sequence for one document
    version's workflow, as its own citeable Source blocks. Empty if this
    document has no extracted workflow (e.g. a non-process SOP) or no
    workflow question was asked."""
    if version.workflow is None:
        return []
    overview = wf.build_workflow_overview(version.workflow)
    blocks = wf.build_workflow_context(version.workflow)
    sources = [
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
    if overview:
        sources.insert(
            0,
            Source(
                document_code=version.document.code,
                revision_number=version.revision_number,
                chunk_type="workflow_overview",
                step_number=None,
                page_number=blocks[0].page_number if blocks else 1,
                text=overview,
                score=1.0,
            ),
        )
    return sources


def _top_hit_document_version(
    session: Session, index, bm25_index, question: str, *, config: RagConfig | None = None
) -> m.DocumentVersion | None:
    """Best-guess target document for a workflow question that names no
    document explicitly (e.g. "what are the steps to escalate a risk") —
    the document holding the single highest-ranked hybrid-search hit."""
    hits = hybrid_search(index, bm25_index, question, top_k=1, config=config)
    if not hits:
        return None
    chunk_id, _score = hits[0]
    chunk = session.get(m.DocumentChunk, chunk_id)
    return chunk.document_version if chunk is not None else None


# ----------------------------------------------------------- top-k rules --

def scoped_top_k(question: str, config: RagConfig) -> int:
    return config.scoped_top_k_broad if is_broad_question(question) else config.scoped_top_k


def corpus_top_k(question: str, config: RagConfig) -> int:
    return config.corpus_top_k_broad if is_broad_question(question) else config.corpus_top_k


# ------------------------------------------------------- corpus fallback --

def corpus_fallback_sources(
    session: Session,
    index,
    bm25_index,
    question: str,
    config: RagConfig,
) -> list[Source]:
    """A corpus-wide hybrid search, restricted to `config.allowed_document_codes`
    when set (unrestricted otherwise) — used when a scoped/full-section
    fetch for a named document comes up empty (e.g. the question named a
    document but the specific section it asked about doesn't exist in that
    document) so the question still gets *something* plausibly relevant
    instead of an empty context. Only called when
    `config.enable_corpus_fallback` is True (off under the legacy profile,
    where this path never existed)."""
    top_k = corpus_top_k(question, config)
    candidate_ids: set[int] | None = None
    if config.allowed_document_codes is not None:
        rows = session.execute(
            select(m.DocumentChunk.id)
            .join(m.DocumentVersion, m.DocumentChunk.document_version_id == m.DocumentVersion.id)
            .join(m.Document, m.DocumentVersion.document_id == m.Document.id)
            .where(m.Document.code.in_(config.allowed_document_codes))
        ).all()
        candidate_ids = {r[0] for r in rows}
        if not candidate_ids:
            return []
    hits = hybrid_search(
        index,
        bm25_index,
        question,
        top_k=top_k * config.noise_overfetch_multiplier,
        candidate_chunk_ids=candidate_ids,
        config=config,
    )
    return _fetch_sources(session, hits, exclude_chunk_types=_NOISE_CHUNK_TYPES, limit=top_k)


# ------------------------------------------------------- wide-pool retry --

def retrieve_expanded(
    session: Session,
    index,
    bm25_index,
    question: str,
    config: RagConfig,
    *,
    document_codes: list[str] | None = None,
) -> list[Source]:
    """Wide-pool retry: a much larger candidate pool than the normal
    top-k, for the one case where it's worth paying for — the model's
    first answer said the retrieved context didn't contain what was
    asked, so the normal top-k apparently missed it. Scoped to
    `document_codes`'s own chunks when given (the question named a
    document), corpus-wide (within `config.allowed_document_codes`, if
    set) otherwise. Only called when `config.enable_retrieve_expanded` is
    True — see chat_service.py's guarded retry, which never calls this
    more than once per question regardless."""
    multiplier = config.expanded_pool_multiplier
    if document_codes:
        base_k = scoped_top_k(question, config) * multiplier
        sources: list[Source] = []
        for code in document_codes:
            latest = _latest_version(session, code)
            if latest is None:
                continue
            candidate_ids = {c.id for c in latest.chunks}
            if not candidate_ids:
                continue
            hits = hybrid_search(
                index, bm25_index, question,
                top_k=base_k, candidate_chunk_ids=candidate_ids, config=config,
            )
            sources.extend(_fetch_sources(session, hits, limit=base_k))
        return filter_allowed(dedupe_sources(sources), config.allowed_document_codes)

    base_k = corpus_top_k(question, config) * multiplier
    candidate_ids = None
    if config.allowed_document_codes is not None:
        rows = session.execute(
            select(m.DocumentChunk.id)
            .join(m.DocumentVersion, m.DocumentChunk.document_version_id == m.DocumentVersion.id)
            .join(m.Document, m.DocumentVersion.document_id == m.Document.id)
            .where(m.Document.code.in_(config.allowed_document_codes))
        ).all()
        candidate_ids = {r[0] for r in rows}
        if not candidate_ids:
            return []
    hits = hybrid_search(
        index, bm25_index, question,
        top_k=base_k, candidate_chunk_ids=candidate_ids, config=config,
    )
    return _fetch_sources(session, hits, limit=base_k)


# Phrases a generated answer uses to say the context didn't contain what
# was asked — triggers the guarded retrieve_expanded() retry in
# chat_service.py. Matches the system prompt's own "say you could not find
# it" instruction, so this stays in sync with what the model is actually
# told to write when it draws a blank.
NOT_FOUND_PHRASES = (
    "could not find", "couldn't find", "does not contain", "doesn't contain",
    "do not contain", "don't contain", "no information", "not mentioned",
    "not stated", "not specified", "cannot find", "can't find",
    "does not appear to", "not available in the",
)


def looks_like_not_found(answer: str) -> bool:
    lower = (answer or "").lower()
    return any(phrase in lower for phrase in NOT_FOUND_PHRASES)
