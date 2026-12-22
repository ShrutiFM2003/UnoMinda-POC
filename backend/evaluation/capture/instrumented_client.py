"""
Step 2 instrumentation: times retrieval vs. generation and captures token
usage for one call to `app.chat.answer_question`, WITHOUT editing any file
under app/ (beyond the small, pure `_finalize_sources` passthrough seam
chat_service.py itself defines for exactly this purpose — see its
docstring).

How: `app.chat` does `from app.services.hybrid_search_service import
hybrid_search` etc., which binds those names into app.chat's own module
namespace. Python resolves a bare name like `hybrid_search()` against that
namespace at *call* time, not at import time — so reassigning
`app.chat.hybrid_search` from here swaps in a timed wrapper for every call
`answer_question` makes, and restoring it afterward leaves app.chat exactly
as it was. No source file changes, no decorator added to app code, nothing
persisted — this is pure in-memory monkey-patching for the duration of one
`with capture():` block, scoped to this process only.

Instrumented:
- app.chat.hybrid_search / app.chat._fetch_sources / app.chat._scoped_sources /
  app.chat._scoped_sources_ranked / app.chat._workflow_sources /
  app.chat._top_hit_document_version -> retrieval_time_s (summed across
  whichever subset of these one question's branch actually calls — a
  workflow question's structured-retrieval helpers plus its normal
  retrieval path both count).
- app.chat._finalize_sources -> retrieved_sources (the FULL final retrieved
  set, workflow blocks included, before chat.py's own post-hoc citation
  filtering — retrieval metrics must score what was actually retrieved,
  not just what the model happened to cite) and retrieval_mode ("scoped" |
  "corpus"). This is the one place chat_service.py itself always funnels
  the complete, merged source list through, regardless of which branch
  (scoped dump / ranked-scoped / corpus / workflow-prefixed) built it —
  recording anywhere earlier would only ever see one branch's partial
  contribution.
- app.chat.get_client()'s returned client -> llm_time_s, prompt/completion/
  total tokens, llm_calls (tool round-trips count separately).
- app.embeddings.get_client()'s returned client -> embedding token usage.
"""

from __future__ import annotations

import threading
import time
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field

from app.services import chat_service as app_chat
from app.services import embeddings_service as app_embeddings


@dataclass
class Source:
    document_code: str
    revision_number: str
    chunk_type: str
    step_number: int | None
    page_number: int
    score: float
    text: str


@dataclass
class CaptureMetrics:
    retrieval_time_s: float = 0.0
    llm_time_s: float = 0.0
    llm_calls: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    embedding_tokens: int = 0
    total_tokens: int = 0
    retrieval_mode: str | None = None  # "scoped" | "corpus"
    retrieved_sources: list[Source] = field(default_factory=list)
    used_flowchart_tool: bool = False


_active_var: ContextVar["CaptureMetrics | None"] = ContextVar("_active", default=None)


def _record_sources(result, mode: str) -> None:
    _active = _active_var.get()
    if _active is None:
        return
    _active.retrieval_mode = mode
    _active.retrieved_sources = [
        Source(
            document_code=s.document_code,
            revision_number=s.revision_number,
            chunk_type=s.chunk_type,
            step_number=s.step_number,
            page_number=s.page_number,
            score=s.score,
            text=s.text,
        )
        for s in result
    ]


def _timed(fn):
    """Accumulates retrieval_time_s only — for a retrieval helper whose
    result isn't itself the final, complete source list (several of these
    can run during one answer_question() call, e.g. a workflow lookup plus
    the normal retrieval path; time from each adds up, nothing is recorded
    as the sources list from here)."""

    def wrapper(*args, **kwargs):
        t0 = time.perf_counter()
        result = fn(*args, **kwargs)
        active = _active_var.get()
        if active is not None:
            active.retrieval_time_s += time.perf_counter() - t0
        return result

    return wrapper


def _timed_finalize(fn):
    """Wraps app.chat._finalize_sources specifically — the one point where
    chat_service.py always funnels the complete, final (sources, mode) for
    a question, regardless of which branch built that list."""

    def wrapper(sources, mode):
        t0 = time.perf_counter()
        result = fn(sources, mode)
        active = _active_var.get()
        if active is not None:
            active.retrieval_time_s += time.perf_counter() - t0
            _record_sources(result, mode)
        return result

    return wrapper


class _WrappedCompletions:
    def __init__(self, real_completions):
        self._real = real_completions

    def create(self, *args, **kwargs):
        t0 = time.perf_counter()
        response = self._real.create(*args, **kwargs)
        elapsed = time.perf_counter() - t0
        active = _active_var.get()
        if active is not None:
            active.llm_time_s += elapsed
            active.llm_calls += 1
            usage = getattr(response, "usage", None)
            if usage is not None:
                active.prompt_tokens += getattr(usage, "prompt_tokens", 0) or 0
                active.completion_tokens += getattr(usage, "completion_tokens", 0) or 0
                active.total_tokens += getattr(usage, "total_tokens", 0) or 0
            message = response.choices[0].message if response.choices else None
            if message is not None and getattr(message, "tool_calls", None):
                active.used_flowchart_tool = True
        return response


class _WrappedEmbeddings:
    def __init__(self, real_embeddings):
        self._real = real_embeddings

    def create(self, *args, **kwargs):
        response = self._real.create(*args, **kwargs)
        usage = getattr(response, "usage", None)
        active = _active_var.get()
        if active is not None and usage is not None:
            active.embedding_tokens += getattr(usage, "total_tokens", 0) or 0
            active.total_tokens += getattr(usage, "total_tokens", 0) or 0
        return response


class _ChatClientProxy:
    """Wraps only `.chat.completions.create`; every other attribute passes
    through to the real client unchanged."""

    def __init__(self, real_client):
        self._real_client = real_client
        self.chat = type("_Chat", (), {})()
        self.chat.completions = _WrappedCompletions(real_client.chat.completions)

    def __getattr__(self, name):
        return getattr(self._real_client, name)


class _EmbeddingClientProxy:
    def __init__(self, real_client):
        self._real_client = real_client
        self.embeddings = _WrappedEmbeddings(real_client.embeddings)

    def __getattr__(self, name):
        return getattr(self._real_client, name)


_TIMED_NAMES = (
    "hybrid_search", "_fetch_sources", "_scoped_sources",
    "_scoped_sources_ranked", "_workflow_sources", "_top_hit_document_version",
)

# Guards _patch_refcount and the one-time patch/restore below, so concurrent
# capture() calls (run_rag.py --concurrency > 1 runs several questions in
# parallel via a thread pool) apply the monkey-patch exactly once and only
# restore the real functions once the LAST concurrent capture() exits —
# patching/restoring per-call like the single-threaded version used to would
# let one thread's `finally` restore the originals while another thread's
# `with capture():` block is still mid-flight, losing its instrumentation.
_patch_lock = threading.Lock()
_patch_refcount = 0
_originals: dict[str, object] = {}
_embeddings_original_get_client = None


def _apply_patches() -> None:
    global _embeddings_original_get_client
    _originals.update({name: getattr(app_chat, name) for name in _TIMED_NAMES})
    _originals["_finalize_sources"] = app_chat._finalize_sources
    _originals["get_client"] = app_chat.get_client
    _embeddings_original_get_client = app_embeddings.get_client

    for name in _TIMED_NAMES:
        setattr(app_chat, name, _timed(_originals[name]))
    app_chat._finalize_sources = _timed_finalize(_originals["_finalize_sources"])
    app_chat.get_client = lambda: _ChatClientProxy(_originals["get_client"]())
    app_embeddings.get_client = lambda: _EmbeddingClientProxy(_embeddings_original_get_client())


def _restore_patches() -> None:
    for name in _TIMED_NAMES:
        setattr(app_chat, name, _originals[name])
    app_chat._finalize_sources = _originals["_finalize_sources"]
    app_chat.get_client = _originals["get_client"]
    app_embeddings.get_client = _embeddings_original_get_client
    _originals.clear()


@contextmanager
def capture():
    """Usage:

        from evaluation.capture.instrumented_client import capture
        from app.services.chat_service import answer_question

        with capture() as metrics:
            result = answer_question(question)
        # metrics.retrieval_time_s, metrics.llm_time_s, metrics.total_tokens,
        # metrics.retrieved_sources, ... are now populated for that one call.

    Thread-safe: concurrent `with capture():` blocks (e.g. several questions
    run at once via a thread pool) each get their own CaptureMetrics, isolated
    through a ContextVar rather than a shared global — a thread pool task
    carries its own copy of the context, so one task's `_active_var.set()`
    never leaks into another's. The actual monkey-patch of app.chat/
    app.embeddings is applied once (reference-counted) regardless of how many
    capture() blocks are concurrently open, since the patched functions
    themselves already dispatch per-call through the ContextVar.
    """
    global _patch_refcount
    metrics = CaptureMetrics()
    token = _active_var.set(metrics)

    with _patch_lock:
        if _patch_refcount == 0:
            _apply_patches()
        _patch_refcount += 1

    try:
        yield metrics
    finally:
        with _patch_lock:
            _patch_refcount -= 1
            if _patch_refcount == 0:
                _restore_patches()
        _active_var.reset(token)
