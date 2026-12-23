"""
Single place every retrieval/generation tunable in the RAG pipeline is
read from. Before this module existed, those tunables were scattered
module-level constants in chat_service.py / hybrid_search_service.py
(CORPUS_SEARCH_TOP_K, SCOPED_SEARCH_TOP_K, _RRF_K, ...); every one of them
now lives here instead, read once via `get_rag_config()` rather than
hardcoded where it's used.

RAG_PROFILE=legacy (the default) reproduces this app's pre-existing
retrieval/generation behavior exactly: same top-k values, same RRF k, no
reranking, no validation/regenerate loop, no wide-pool retry, no corpus
fallback, no precision filter. RAG_PROFILE=improved turns on the subset of
new behavior that measurement (evaluation/runs/) showed actually helps;
every one of those stays individually overridable by its own RAG_* env var
regardless of profile, so a specific knob can be tuned without switching
the whole profile.

Reranking (RAG_ENABLE_RERANKER) and the precision_best final-selection pass
(RAG_PRECISION_MODE=best) default to OFF even under RAG_PROFILE=improved,
per this project's own prior finding (see reranker_service.py) that
reranking lowered Hit@5 last time it was tried — either should only be
flipped on after its own measured evaluation run shows a real gain, not by
default.
"""

from __future__ import annotations

import os
from dataclasses import dataclass


def _env_bool(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None or raw == "":
        return default
    return raw.strip().lower() in ("1", "true", "yes", "on")


def _env_int(name: str, default: int) -> int:
    raw = os.environ.get(name)
    return int(raw) if raw not in (None, "") else default


def _env_float(name: str, default: float) -> float:
    raw = os.environ.get(name)
    return float(raw) if raw not in (None, "") else default


def _env_str(name: str, default: str) -> str:
    raw = os.environ.get(name)
    return raw if raw not in (None, "") else default


@dataclass(frozen=True)
class RagConfig:
    profile: str = "legacy"

    # --- retrieval_service.py: adaptive top-k ------------------------------
    # Scoped (named-document) and corpus-wide result caps for a normal
    # question, and the larger caps for a "broad" question (e.g. "list all
    # the risks", "what are every one of the steps") that genuinely needs
    # more of the corpus/document to answer completely. Matches this app's
    # existing SCOPED_SEARCH_TOP_K=8 / CORPUS_SEARCH_TOP_K=15 defaults.
    scoped_top_k: int = 8
    corpus_top_k: int = 15
    scoped_top_k_broad: int = 15
    corpus_top_k_broad: int = 25

    # Over-fetch multiplier applied before heading/revision_history/
    # document_reference chunks are filtered out of the generic ranked
    # path, so filtering never shrinks the final result below the cap.
    # Matches the existing _HEADING_OVERFETCH_MULTIPLIER=4.
    noise_overfetch_multiplier: int = 4

    # Whether a scoped question whose named document's own ranked search
    # comes up empty (or a corpus-wide question whose top hits are all
    # thin) falls back to a corpus-wide search restricted to the
    # permitted document set, rather than returning nothing. OFF under
    # legacy (that fallback never existed before).
    enable_corpus_fallback: bool = False

    # Wide-pool retry: when the model's first answer says the context does
    # not contain the fact asked for, retrieve a much wider candidate pool
    # once and let it try again (see chat_service.py's guarded retry).
    # OFF under legacy.
    enable_retrieve_expanded: bool = False
    expanded_pool_multiplier: int = 3

    # --- hybrid_search_service.py -------------------------------------------
    # Standard Reciprocal Rank Fusion constant and the candidate-pool size
    # each underlying search is asked for before fusion. Matches the
    # existing _RRF_K=60 / _CANDIDATE_POOL_SIZE=100 defaults.
    rrf_k: int = 60
    candidate_pool_size: int = 100
    # Per-list weight applied to each ranked list's RRF contribution before
    # the two are summed (1.0/1.0 reproduces the existing unweighted fusion
    # exactly).
    vector_weight: float = 1.0
    bm25_weight: float = 1.0

    # --- reranker_service.py ------------------------------------------------
    # Optional cross-encoder/LLM rerank pass over the fused candidate list.
    # OFF by default under every profile — see module docstring above.
    enable_reranker: bool = False
    reranker_top_n: int = 20

    # --- answer_validation_service.py / chat_service.py ----------------------
    # Bounded validate-and-regenerate loop: after the first generated
    # answer, run deterministic + LLM-verifier checks and regenerate once
    # (never more) if they fail. OFF under legacy.
    enable_validation_loop: bool = False
    max_regenerate_attempts: int = 1

    # --- precision_filter.py / precision_best.py -----------------------------
    # "off" (default, legacy): no page-level final-selection pass.
    # "best": apply it — see precision_best.py's own module docstring for
    # when this is worth turning on.
    precision_mode: str = "off"

    # --- access control -------------------------------------------------------
    # Optional allow-list of document codes a caller is permitted to see.
    # None (default) means unrestricted, matching the app's current total
    # absence of an auth/permission layer (see evaluation/README.md
    # "Security / access-control evaluation"). Every retrieval_service.py
    # entry point accepts this and filters by it at every stage when set,
    # so a future permission layer has a ready-made hook without this
    # module needing to change.
    allowed_document_codes: frozenset[str] | None = None


# Profile presets: only lists the fields a profile changes away from
# RagConfig's own dataclass defaults, which themselves already ARE
# "legacy" — this dict only has to describe "improved"'s diff from that.
_PROFILE_OVERRIDES: dict[str, dict] = {
    "legacy": {},
    "improved": {
        "enable_corpus_fallback": True,
        "enable_retrieve_expanded": True,
        "enable_validation_loop": True,
    },
}


def _parse_allowed_document_codes(raw: str | None) -> frozenset[str] | None:
    if not raw:
        return None
    codes = {c.strip() for c in raw.split(",") if c.strip()}
    return frozenset(codes) if codes else None


def get_rag_config() -> RagConfig:
    """Reads RAG_PROFILE plus every RAG_* override from the environment.
    Called once per request/question (cheap: just os.environ reads), so a
    changed env var takes effect on the next call without a process
    restart — matches how app.llm_config.get_settings() already behaves."""
    profile = _env_str("RAG_PROFILE", "legacy")
    preset = _PROFILE_OVERRIDES.get(profile, _PROFILE_OVERRIDES["legacy"])
    base = RagConfig(**preset)

    return RagConfig(
        profile=profile,
        scoped_top_k=_env_int("RAG_SCOPED_TOP_K", base.scoped_top_k),
        corpus_top_k=_env_int("RAG_CORPUS_TOP_K", base.corpus_top_k),
        scoped_top_k_broad=_env_int("RAG_SCOPED_TOP_K_BROAD", base.scoped_top_k_broad),
        corpus_top_k_broad=_env_int("RAG_CORPUS_TOP_K_BROAD", base.corpus_top_k_broad),
        noise_overfetch_multiplier=_env_int("RAG_NOISE_OVERFETCH_MULTIPLIER", base.noise_overfetch_multiplier),
        enable_corpus_fallback=_env_bool("RAG_ENABLE_CORPUS_FALLBACK", base.enable_corpus_fallback),
        enable_retrieve_expanded=_env_bool("RAG_ENABLE_RETRIEVE_EXPANDED", base.enable_retrieve_expanded),
        expanded_pool_multiplier=_env_int("RAG_EXPANDED_POOL_MULTIPLIER", base.expanded_pool_multiplier),
        rrf_k=_env_int("RAG_RRF_K", base.rrf_k),
        candidate_pool_size=_env_int("RAG_CANDIDATE_POOL_SIZE", base.candidate_pool_size),
        vector_weight=_env_float("RAG_VECTOR_WEIGHT", base.vector_weight),
        bm25_weight=_env_float("RAG_BM25_WEIGHT", base.bm25_weight),
        enable_reranker=_env_bool("RAG_ENABLE_RERANKER", base.enable_reranker),
        reranker_top_n=_env_int("RAG_RERANKER_TOP_N", base.reranker_top_n),
        enable_validation_loop=_env_bool("RAG_ENABLE_VALIDATION_LOOP", base.enable_validation_loop),
        max_regenerate_attempts=_env_int("RAG_MAX_REGENERATE_ATTEMPTS", base.max_regenerate_attempts),
        precision_mode=_env_str("RAG_PRECISION_MODE", base.precision_mode),
        allowed_document_codes=_parse_allowed_document_codes(os.environ.get("RAG_ALLOWED_DOCUMENT_CODES")),
    )
