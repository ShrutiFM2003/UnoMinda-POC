"""
On-disk query-embedding cache for retrieval-only evaluation runs
(evaluation/capture/run_retrieval_only.py).

Embeddings are deterministic for a fixed (embedding model, text) pair, so
re-embedding the same ~452 dataset question texts on every retrieval-tuning
iteration (comparing RAG_* top-k/RRF/weight knobs from app.rag_config) is
pure waste — only the cheap local FAISS/BM25 search actually needs to
change between iterations, not the query embedding itself.

Cache file: evaluation/runs/.query_embedding_cache.json — a flat dict
`sha256(model_name + "\\x00" + text)[:32] -> list[float]`. Loaded once per
process on first use and written back to disk on last exit (see
`cached_query_embeddings` below), plus a safety-net save every
`_SAVE_EVERY_N_ADDITIONS` new entries so a crash mid-run doesn't lose
everything already earned.

Patch target: `app.services.hybrid_search_service.embed_query`, NOT
`app.services.embeddings_service.embed_query` (where `embed_query` is
actually *defined*). `hybrid_search_service.py` does
`from app.services.embeddings_service import embed_query` and then calls
the bare name — that import binds its OWN module-level reference at import
time, so reassigning the attribute on `embeddings_service` afterward would
not affect `hybrid_search_service`'s already-bound copy at all. This is the
exact same by-name-binding gotcha `evaluation/capture/instrumented_client.py`
documents and works around for `app.services.chat_service.hybrid_search`
(patch the *consuming* module's bound name, not the origin module). We
patch both names here: `hybrid_search_service.embed_query` because that is
the one call site retrieval actually goes through, and
`embeddings_service.embed_query` too (currently a no-op for interception
purposes, since nothing else calls it, but harmless and keeps the origin
module consistent for any future qualified caller).
"""

from __future__ import annotations

import hashlib
import json
import threading
from contextlib import contextmanager
from pathlib import Path

from app.llm_config import get_settings
from app.services import embeddings_service as app_embeddings_service
from app.services import hybrid_search_service as app_hybrid_search_service

from evaluation import config

CACHE_PATH = config.RUNS_DIR / ".query_embedding_cache.json"

# Flush to disk after this many new cache entries, in addition to the
# always-flush-on-exit in cached_query_embeddings() — bounds how much work
# a mid-run crash could lose without paying disk-write cost after every
# single question (452 of them).
_SAVE_EVERY_N_ADDITIONS = 25


def _cache_key(model: str, text: str) -> str:
    return hashlib.sha256(f"{model}\x00{text}".encode("utf-8")).hexdigest()[:32]


def _load_cache() -> dict[str, list[float]]:
    if not CACHE_PATH.exists():
        return {}
    try:
        with open(CACHE_PATH, encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return {}


def _save_cache(cache: dict[str, list[float]]) -> None:
    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = CACHE_PATH.with_suffix(".json.tmp")
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(cache, f)
    tmp_path.replace(CACHE_PATH)


_lock = threading.Lock()
_refcount = 0
_cache: dict[str, list[float]] | None = None
_original_embed_query = None
_hits = 0
_misses = 0
_additions_since_save = 0


def _cached_embed_query(text: str) -> list[float]:
    global _hits, _misses, _additions_since_save

    model = get_settings().embedding_deployment
    key = _cache_key(model, text)

    with _lock:
        cached = _cache.get(key) if _cache is not None else None
        if cached is not None:
            _hits += 1
            return cached

    vector = _original_embed_query(text)

    with _lock:
        _misses += 1
        if _cache is not None:
            _cache[key] = vector
            _additions_since_save += 1
            if _additions_since_save >= _SAVE_EVERY_N_ADDITIONS:
                _save_cache(_cache)
                _additions_since_save = 0
    return vector


def cache_stats() -> tuple[int, int]:
    """(hits, misses) accumulated so far in this process (across every
    `cached_query_embeddings()` block, not reset per-block)."""
    return _hits, _misses


@contextmanager
def cached_query_embeddings():
    """Usage:

        from evaluation.capture.embedding_cache import cached_query_embeddings

        with cached_query_embeddings():
            ... call code that eventually calls hybrid_search_service.embed_query ...

    Reference-counted like instrumented_client.py's capture(): the cache is
    loaded once and the patch applied once on the first (outermost) enter,
    and only saved/restored once the LAST concurrently-open block exits —
    safe if ever nested, though a single retrieval-only run is normally
    sequential.
    """
    global _refcount, _cache, _original_embed_query

    with _lock:
        if _refcount == 0:
            _cache = _load_cache()
            _original_embed_query = app_embeddings_service.embed_query
            app_embeddings_service.embed_query = _cached_embed_query
            app_hybrid_search_service.embed_query = _cached_embed_query
        _refcount += 1

    try:
        yield
    finally:
        with _lock:
            _refcount -= 1
            if _refcount == 0:
                _save_cache(_cache)
                app_embeddings_service.embed_query = _original_embed_query
                app_hybrid_search_service.embed_query = _original_embed_query
                _cache = None
                _original_embed_query = None
