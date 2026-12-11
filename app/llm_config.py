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


def get_client() -> AzureOpenAI:
    settings = get_settings()
    return AzureOpenAI(
        api_key=settings.api_key,
        azure_endpoint=settings.endpoint,
        api_version=settings.api_version,
    )
