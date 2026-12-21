"""
Eval-owned configuration: where to put `app` on sys.path, where runs are
stored, and eval-owned Azure OpenAI clients.

Deliberately separate from app.llm_config: this module reads the same
environment variables (so the eval judge talks to the same Azure deployment
the production app uses) but constructs its OWN client instances. Nothing
here imports or mutates app.llm_config.get_client()'s shared client, and
nothing in app/ is ever edited to make this work — see evaluation/README.md
"Design principle".
"""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path

EVAL_ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = EVAL_ROOT.parent

# So `import app...` works when a script under evaluation/ is run directly
# (python evaluation/cli.py ...) rather than via `python -m evaluation.cli`.
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv  # noqa: E402

# PROJECT_ROOT (backend/) is right for sys.path (that's where the `app`
# package lives), but .env sits one level up, at the repo root — since the
# backend/frontend/evaluation reorg moved this file under backend/evaluation.
load_dotenv(PROJECT_ROOT.parent / ".env")

RUNS_DIR = EVAL_ROOT / "runs"
DATASET_PATH = EVAL_ROOT / "dataset" / "questions.json"

# How many top retrieval hits count toward Hit Rate@K.
RETRIEVAL_TOP_K = 5

# Cost-per-query estimation (Step 6, performance metrics). Left at 0.0 by
# default rather than guessing a $ figure — actual Azure OpenAI pricing
# depends on the subscription's negotiated rate and region, which this repo
# has no way to know. Set these via env vars to your real contract rate
# (USD per 1,000 tokens) to get real cost figures in the run report; left
# at 0, the report still shows token counts, just with cost as 0.
EMBEDDING_COST_PER_1K_TOKENS = float(os.environ.get("EVAL_EMBEDDING_COST_PER_1K", "0") or 0)
CHAT_PROMPT_COST_PER_1K_TOKENS = float(os.environ.get("EVAL_PROMPT_COST_PER_1K", "0") or 0)
CHAT_COMPLETION_COST_PER_1K_TOKENS = float(os.environ.get("EVAL_COMPLETION_COST_PER_1K", "0") or 0)


@dataclass(frozen=True)
class EvalAzureSettings:
    api_key: str
    endpoint: str
    api_version: str
    chat_deployment: str
    embedding_deployment: str
    # The deployment the LLM-as-judge calls use. Defaults to the same chat
    # deployment the app answers questions with (EVAL_JUDGE_DEPLOYMENT lets
    # you point judging at a different/stronger model without touching the
    # app's own .env var).
    judge_deployment: str


def get_eval_settings() -> EvalAzureSettings:
    """Reads the same env vars app.llm_config.get_settings() does, but
    returns an eval-local dataclass — no dependency on that module's return
    type, so eval code never silently changes if app.llm_config does."""
    missing = [
        name
        for name in ("AZURE_OPENAI_API_KEY", "AZURE_OPENAI_ENDPOINT", "AZURE_OPENAI_DEPLOYMENT", "AZURE_OPENAI_EMBEDDING_DEPLOYMENT")
        if not os.environ.get(name)
    ]
    if missing:
        raise RuntimeError(
            "Missing required environment variable(s) for evaluation: " + ", ".join(missing)
        )
    return EvalAzureSettings(
        api_key=os.environ["AZURE_OPENAI_API_KEY"],
        endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
        api_version=os.environ.get("AZURE_OPENAI_API_VERSION", "2024-10-21"),
        chat_deployment=os.environ["AZURE_OPENAI_DEPLOYMENT"],
        embedding_deployment=os.environ["AZURE_OPENAI_EMBEDDING_DEPLOYMENT"],
        judge_deployment=os.environ.get("EVAL_JUDGE_DEPLOYMENT") or os.environ["AZURE_OPENAI_DEPLOYMENT"],
    )


_JUDGE_REQUEST_TIMEOUT_SECONDS = 120


def get_judge_client():
    """A plain, eval-owned openai.AzureOpenAI client for the custom
    LLM-as-judge prompts (evaluation/metrics/generation_custom.py). Separate
    instance from app.llm_config.get_client() on purpose."""
    from openai import AzureOpenAI

    settings = get_eval_settings()
    return AzureOpenAI(
        api_key=settings.api_key,
        azure_endpoint=settings.endpoint,
        api_version=settings.api_version,
        timeout=_JUDGE_REQUEST_TIMEOUT_SECONDS,
    )


def get_async_judge_client():
    """Async counterpart of get_judge_client(), for Ragas metrics
    (generation_ragas.py) — Ragas's `.ascore()` methods call their LLM/
    embeddings client with `await`, which requires an AsyncAzureOpenAI
    client; a sync client's embed call inside an async context raises
    (confirmed live: 'Cannot use aembed_text() with a synchronous client')."""
    from openai import AsyncAzureOpenAI

    settings = get_eval_settings()
    return AsyncAzureOpenAI(
        api_key=settings.api_key,
        azure_endpoint=settings.endpoint,
        api_version=settings.api_version,
        timeout=_JUDGE_REQUEST_TIMEOUT_SECONDS,
    )


def get_ragas_llm():
    """A LangChain-wrapped chat model for Ragas metrics
    (evaluation/metrics/generation_ragas.py). Imports langchain_openai lazily
    so the rest of the eval package works even before
    `pip install -r evaluation/requirements-eval.txt` has been run."""
    from langchain_openai import AzureChatOpenAI

    settings = get_eval_settings()
    return AzureChatOpenAI(
        api_key=settings.api_key,
        azure_endpoint=settings.endpoint,
        api_version=settings.api_version,
        azure_deployment=settings.judge_deployment,
        timeout=_JUDGE_REQUEST_TIMEOUT_SECONDS,
    )


def get_ragas_embeddings():
    """A LangChain-wrapped embeddings model for Ragas's context precision /
    recall metrics, which need their own embedder for semantic similarity."""
    from langchain_openai import AzureOpenAIEmbeddings

    settings = get_eval_settings()
    return AzureOpenAIEmbeddings(
        api_key=settings.api_key,
        azure_endpoint=settings.endpoint,
        api_version=settings.api_version,
        azure_deployment=settings.embedding_deployment,
    )
