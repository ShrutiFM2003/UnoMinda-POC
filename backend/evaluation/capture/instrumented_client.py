"""
Step 2 instrumentation: times retrieval vs. generation and captures token
usage for one call to `app.chat.answer_question`, WITHOUT editing any file
under app/.

How: `app.chat` does `from app.services.embeddings_service import embed_query` etc., which
binds those names into app.chat's own module namespace. Python resolves a
bare name like `embed_query()` against that namespace at *call* time, not at
import time — so reassigning `app.chat.embed_query` from here swaps in a
timed wrapper for every call `answer_question` makes, and restoring it
afterward leaves app.chat exactly as it was. No source file changes, no
decorator added to app code, nothing persisted — this is pure in-memory
monkey-patching for the duration of one `with capture():` block, scoped to
this process only.

Instrumented:
- app.chat.embed_query / app.chat.search / app.chat._fetch_sources /
  app.chat._scoped_sources  -> retrieval_time_s, retrieved_sources (the
  FULL retrieved set, before chat.py's own post-hoc citation filtering —
  retrieval metrics must score what was actually retrieved, not just what
  the model happened to cite).
- app.chat.get_client()'s returned client -> llm_time_s, prompt/completion/
  total tokens, llm_calls (tool round-trips count separately).
- app.embeddings.get_client()'s returned client -> embedding token usage.
"""

from __future__ import annotations

import time
from contextlib import contextmanager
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


_active: CaptureMetrics | None = None


def _record_sources(result, mode: str) -> None:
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


def _timed(fn, mode: str | None = None, record: bool = False):
    def wrapper(*args, **kwargs):
        t0 = time.perf_counter()
        result = fn(*args, **kwargs)
        if _active is not None:
            _active.retrieval_time_s += time.perf_counter() - t0
            if record:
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
        if _active is not None:
            _active.llm_time_s += elapsed
            _active.llm_calls += 1
            usage = getattr(response, "usage", None)
            if usage is not None:
                _active.prompt_tokens += getattr(usage, "prompt_tokens", 0) or 0
                _active.completion_tokens += getattr(usage, "completion_tokens", 0) or 0
                _active.total_tokens += getattr(usage, "total_tokens", 0) or 0
            message = response.choices[0].message if response.choices else None
            if message is not None and getattr(message, "tool_calls", None):
                _active.used_flowchart_tool = True
        return response


class _WrappedEmbeddings:
    def __init__(self, real_embeddings):
        self._real = real_embeddings

    def create(self, *args, **kwargs):
        response = self._real.create(*args, **kwargs)
        usage = getattr(response, "usage", None)
        if _active is not None and usage is not None:
            _active.embedding_tokens += getattr(usage, "total_tokens", 0) or 0
            _active.total_tokens += getattr(usage, "total_tokens", 0) or 0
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


@contextmanager
def capture():
    """Usage:

        from evaluation.capture.instrumented_client import capture
        from app.services.chat_service import answer_question

        with capture() as metrics:
            result = answer_question(question)
        # metrics.retrieval_time_s, metrics.llm_time_s, metrics.total_tokens,
        # metrics.retrieved_sources, ... are now populated for that one call.
    """
    global _active
    metrics = CaptureMetrics()
    _active = metrics

    originals = {
        "embed_query": app_chat.embed_query,
        "search": app_chat.search,
        "_fetch_sources": app_chat._fetch_sources,
        "_scoped_sources": app_chat._scoped_sources,
        "get_client": app_chat.get_client,
    }
    embeddings_original_get_client = app_embeddings.get_client

    app_chat.embed_query = _timed(originals["embed_query"])
    app_chat.search = _timed(originals["search"])
    app_chat._fetch_sources = _timed(originals["_fetch_sources"], mode="corpus", record=True)
    app_chat._scoped_sources = _timed(originals["_scoped_sources"], mode="scoped", record=True)
    app_chat.get_client = lambda: _ChatClientProxy(originals["get_client"]())
    app_embeddings.get_client = lambda: _EmbeddingClientProxy(embeddings_original_get_client())

    try:
        yield metrics
    finally:
        app_chat.embed_query = originals["embed_query"]
        app_chat.search = originals["search"]
        app_chat._fetch_sources = originals["_fetch_sources"]
        app_chat._scoped_sources = originals["_scoped_sources"]
        app_chat.get_client = originals["get_client"]
        app_embeddings.get_client = embeddings_original_get_client
        _active = None
