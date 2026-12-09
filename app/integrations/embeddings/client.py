import httpx
from google import genai
from google.genai import types

from app.core.config import get_settings


class EmbeddingClient:
    def __init__(self, base_url: str, model: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model

    async def _embed_gemini(self, texts: list[str]) -> list[list[float]]:
        settings = get_settings()
        client = genai.Client(api_key=settings.GEMINI_API_KEY.get_secret_value())
        res = await client.aio.models.embed_content(
            model="gemini-embedding-001",
            contents=texts,
            config=types.EmbedContentConfig(output_dimensionality=768),
        )
        return [list(e.values) for e in res.embeddings]

    async def embed(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.post(
                    f"{self.base_url}/embed",
                    json={"inputs": texts},
                )
                response.raise_for_status()
                return response.json()
        except Exception:
            return await self._embed_gemini(texts)

    async def embed_one(self, text: str) -> list[float]:
        vectors = await self.embed([text])
        return vectors[0]
