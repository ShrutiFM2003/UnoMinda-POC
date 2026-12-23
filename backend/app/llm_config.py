"""
Single place for Azure OpenAI configuration. Every module that calls an
LLM — chat (app.chat), extraction (app.extraction), embeddings
(app.embeddings) — reads its deployment name and client settings from
here, which in turn come straight from the .env file. To change provider
or model, edit .env; no other module should ever hardcode a model or
deployment name.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

from openai import AzureOpenAI, OpenAI

_REQUIRED_VARS = (
    "AZURE_OPENAI_API_KEY",
    "AZURE_OPENAI_ENDPOINT",
    "AZURE_OPENAI_DEPLOYMENT",
    "AZURE_OPENAI_EMBEDDING_DEPLOYMENT",
)

# An alternate deployment used only for document extraction (app.services.
# extraction_service), set independently of the main AZURE_OPENAI_* trio so
# chat answering and embeddings keep using the main (cheaper/faster) one.
# Confirmed live: the main deployment (a "-mini" model) was reliably
# mis-reading fine arrow/fork detail in dense flow-map tables; the alt
# deployment is a full-size model picked specifically to do better on that
# fine-grained visual task. Its endpoint is Azure AI Foundry's OpenAI-
# compatible "v1" route (".../openai/v1"), which the plain `OpenAI` client
# talks to directly via `base_url` — NOT the `AzureOpenAI` client, which
# expects the older azure_endpoint/api_version shape the main deployment
# uses. All three ALT vars are optional: unset, extraction falls back to
# the main deployment exactly as before.
_ALT_VARS = ("AZURE_OPENAI_ALT_API_KEY", "AZURE_OPENAI_ALT_ENDPOINT", "AZURE_OPENAI_ALT_DEPLOYMENT")


@dataclass(frozen=True)
class AzureSettings:
    api_key: str
    endpoint: str
    api_version: str
    chat_deployment: str
    embedding_deployment: str
    reasoning_effort: str | None
    chat_reasoning_effort: str | None


def get_settings() -> AzureSettings:
    missing = [name for name in _REQUIRED_VARS if not os.environ.get(name)]
    if missing:
        raise RuntimeError(
            "Missing required environment variable(s): " + ", ".join(missing)
        )

    reasoning_effort = os.environ.get("AZURE_OPENAI_REASONING_EFFORT") or None
    return AzureSettings(
        api_key=os.environ["AZURE_OPENAI_API_KEY"],
        endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
        api_version=os.environ.get("AZURE_OPENAI_API_VERSION", "2024-10-21"),
        chat_deployment=os.environ["AZURE_OPENAI_DEPLOYMENT"],
        embedding_deployment=os.environ["AZURE_OPENAI_EMBEDDING_DEPLOYMENT"],
        reasoning_effort=reasoning_effort,
        # Chat answering (app.services.chat_service) used to share
        # AZURE_OPENAI_REASONING_EFFORT with document extraction — but
        # extraction genuinely needs "high" (see _REQUEST_TIMEOUT_SECONDS
        # below) while chat answering does not, and paying that same
        # reasoning budget on every question (sometimes several times per
        # question: tool-call rounds, the retrieve_expanded retry, the
        # validation/regenerate loop) made every chat response far slower
        # than the question actually required. Defaults to "low" so chat
        # is fast out of the box; set AZURE_OPENAI_CHAT_REASONING_EFFORT
        # explicitly to trade speed for deeper reasoning on answers.
        chat_reasoning_effort=os.environ.get("AZURE_OPENAI_CHAT_REASONING_EFFORT") or "low",
    )



# Without a timeout, a hung Azure call blocks forever: for the ingestion
# worker (app.ingestion_worker) that means a stuck thread permanently
# occupies one of its few concurrency slots and the job sits in
# "processing" forever with no visible error. Vision extraction over
# several page images is the slowest call this app makes, so the bound
# has to be generous — set from the slow end, not the typical case.
# Confirmed too tight even at 600s: with AZURE_OPENAI_REASONING_EFFORT=high,
# a 20-40+ step, multi-page document's structured-output vision call
# genuinely needs more than 10 minutes of reasoning to finish (confirmed not
# a quota/throttling issue — the deployment answers a trivial text call in
# ~2s with ample rate-limit headroom; it's reasoning depth vs. document
# complexity, not server health). Raised generously rather than lowering
# reasoning_effort, since that's shared with chat answering too.
_REQUEST_TIMEOUT_SECONDS = 1800


def get_client() -> AzureOpenAI:
    settings = get_settings()
    return AzureOpenAI(
        api_key=settings.api_key,
        azure_endpoint=settings.endpoint,
        api_version=settings.api_version,
        timeout=_REQUEST_TIMEOUT_SECONDS,
    )


def _alt_configured() -> bool:
    return all(os.environ.get(name) for name in _ALT_VARS)


@dataclass(frozen=True)
class ExtractionSettings:
    chat_deployment: str
    reasoning_effort: str | None


def get_extraction_settings() -> ExtractionSettings:
    """Same shape as AzureSettings' extraction-relevant fields, so
    app.services.extraction_service needs no changes beyond which getter it
    calls. Returns the alt deployment's settings when AZURE_OPENAI_ALT_* is
    fully configured, else the main deployment's — unset ALT vars are a
    no-op, not an error."""
    settings = get_settings()
    if _alt_configured():
        return ExtractionSettings(
            chat_deployment=os.environ["AZURE_OPENAI_ALT_DEPLOYMENT"],
            reasoning_effort=settings.reasoning_effort,
        )
    return ExtractionSettings(
        chat_deployment=settings.chat_deployment,
        reasoning_effort=settings.reasoning_effort,
    )


def get_extraction_client() -> AzureOpenAI | OpenAI:
    if _alt_configured():
        return OpenAI(
            api_key=os.environ["AZURE_OPENAI_ALT_API_KEY"],
            base_url=os.environ["AZURE_OPENAI_ALT_ENDPOINT"],
            timeout=_REQUEST_TIMEOUT_SECONDS,
        )
    return get_client()
