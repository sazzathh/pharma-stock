from functools import lru_cache
from typing import Annotated

from fastapi import Depends

from app.core.config import get_settings
from app.integrations.embeddings.client import EmbeddingClient


@lru_cache()
def get_embedding_client() -> EmbeddingClient:
    settings = get_settings()
    return EmbeddingClient(
        base_url=settings.EMBEDDING_BASE_URL,
        model=settings.EMBEDDING_MODEL,
    )


EmbeddingClientDep = Annotated[EmbeddingClient, Depends(get_embedding_client)]
