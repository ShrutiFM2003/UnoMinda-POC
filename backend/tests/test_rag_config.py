from app.rag_config import get_rag_config

_ALL_RAG_ENV_VARS = (
    "RAG_PROFILE",
    "RAG_SCOPED_TOP_K",
    "RAG_CORPUS_TOP_K",
    "RAG_SCOPED_TOP_K_BROAD",
    "RAG_CORPUS_TOP_K_BROAD",
    "RAG_NOISE_OVERFETCH_MULTIPLIER",
    "RAG_ENABLE_CORPUS_FALLBACK",
    "RAG_ENABLE_RETRIEVE_EXPANDED",
    "RAG_EXPANDED_POOL_MULTIPLIER",
    "RAG_RRF_K",
    "RAG_CANDIDATE_POOL_SIZE",
    "RAG_VECTOR_WEIGHT",
    "RAG_BM25_WEIGHT",
    "RAG_ENABLE_RERANKER",
    "RAG_RERANKER_TOP_N",
    "RAG_ENABLE_VALIDATION_LOOP",
    "RAG_MAX_REGENERATE_ATTEMPTS",
    "RAG_PRECISION_MODE",
    "RAG_ALLOWED_DOCUMENT_CODES",
)


def _clear_rag_env(monkeypatch):
    for name in _ALL_RAG_ENV_VARS:
        monkeypatch.delenv(name, raising=False)


def test_legacy_defaults(monkeypatch):
    _clear_rag_env(monkeypatch)
    config = get_rag_config()
    assert config.profile == "legacy"
    assert config.scoped_top_k == 8
    assert config.corpus_top_k == 15
    assert config.rrf_k == 60
    assert config.enable_reranker is False
    assert config.enable_validation_loop is False
    assert config.enable_corpus_fallback is False
    assert config.enable_retrieve_expanded is False
    assert config.precision_mode == "off"


def test_improved_profile_enables_only_its_documented_subset(monkeypatch):
    _clear_rag_env(monkeypatch)
    monkeypatch.setenv("RAG_PROFILE", "improved")
    config = get_rag_config()
    assert config.enable_corpus_fallback is True
    assert config.enable_retrieve_expanded is True
    assert config.enable_validation_loop is True
    assert config.enable_reranker is False
    assert config.precision_mode == "off"


def test_explicit_env_override_wins_regardless_of_profile(monkeypatch):
    _clear_rag_env(monkeypatch)
    monkeypatch.setenv("RAG_PROFILE", "improved")
    monkeypatch.setenv("RAG_SCOPED_TOP_K", "99")
    config = get_rag_config()
    assert config.scoped_top_k == 99


def test_allowed_document_codes_parsed_to_frozenset(monkeypatch):
    _clear_rag_env(monkeypatch)
    monkeypatch.setenv("RAG_ALLOWED_DOCUMENT_CODES", "SOP-0719,SOP-0501b")
    config = get_rag_config()
    assert config.allowed_document_codes == frozenset({"SOP-0719", "SOP-0501b"})


def test_allowed_document_codes_unset_is_none(monkeypatch):
    _clear_rag_env(monkeypatch)
    config = get_rag_config()
    assert config.allowed_document_codes is None
