"""
Embedding generation via the Azure OpenAI embeddings deployment configured
in app.llm_config / .env (AZURE_OPENAI_EMBEDDING_DEPLOYMENT).
"""

from __future__ import annotations

from app.llm_config import get_client, get_settings

_BATCH_SIZE = 100


def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []

    client = get_client()
    deployment = get_settings().embedding_deployment

    vectors: list[list[float]] = []
    for i in range(0, len(texts), _BATCH_SIZE):
        batch = texts[i : i + _BATCH_SIZE]
        response = client.embeddings.create(model=deployment, input=batch)
        vectors.extend(item.embedding for item in response.data)
    return vectors


def embed_query(text: str) -> list[float]:
    return embed_texts([text])[0]
