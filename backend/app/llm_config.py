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

from openai import AzureOpenAI

_REQUIRED_VARS = (
    "AZURE_OPENAI_API_KEY",
    "AZURE_OPENAI_ENDPOINT",
    "AZURE_OPENAI_DEPLOYMENT",
    "AZURE_OPENAI_EMBEDDING_DEPLOYMENT",
)


@dataclass(frozen=True)
class AzureSettings:
    api_key: str
    endpoint: str
    api_version: str
    chat_deployment: str
    embedding_deployment: str
    reasoning_effort: str | None


def get_settings() -> AzureSettings:
    missing = [name for name in _REQUIRED_VARS if not os.environ.get(name)]
    if missing:
        raise RuntimeError(
            "Missing required environment variable(s): " + ", ".join(missing)
        )

    return AzureSettings(
        api_key=os.environ["AZURE_OPENAI_API_KEY"],
        endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
        api_version=os.environ.get("AZURE_OPENAI_API_VERSION", "2024-10-21"),
        chat_deployment=os.environ["AZURE_OPENAI_DEPLOYMENT"],
        embedding_deployment=os.environ["AZURE_OPENAI_EMBEDDING_DEPLOYMENT"],
        reasoning_effort=os.environ.get("AZURE_OPENAI_REASONING_EFFORT") or None,
    )



# Without a timeout, a hung Azure call blocks forever: for the ingestion
# worker (app.ingestion_worker) that means a stuck thread permanently
# occupies one of its few concurrency slots and the job sits in
# "processing" forever with no visible error. Vision extraction over
# several page images is the slowest call this app makes, so the bound
# has to be generous — set from the slow end, not the typical case.
_REQUEST_TIMEOUT_SECONDS = 300


def get_client() -> AzureOpenAI:
    settings = get_settings()
    return AzureOpenAI(
        api_key=settings.api_key,
        azure_endpoint=settings.endpoint,
        api_version=settings.api_version,
        timeout=_REQUEST_TIMEOUT_SECONDS,
    )
