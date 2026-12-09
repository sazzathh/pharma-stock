from app.integrations.embeddings.client import EmbeddingClient
from app.modules.knowledge.repositories import KnowledgeRepository
from app.modules.knowledge.schemas import (
    KnowledgeHit,
    KnowledgeIngestRequest,
    KnowledgeSearchResponse,
)

SIMILARITY_THRESHOLD = 0.45


def chunk_markdown(text: str, max_chars: int = 700, overlap: int = 100) -> list[str]:
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: list[str] = []
    current = ""
    for para in paragraphs:
        if len(current) + len(para) + 2 <= max_chars:
            current = f"{current}\n\n{para}".strip()
        else:
            if current:
                chunks.append(current)
            if len(para) <= max_chars:
                current = para
            else:
                step = max_chars - overlap
                for i in range(0, len(para), step):
                    chunks.append(para[i : i + max_chars])
                current = ""
    if current:
        chunks.append(current)
    return chunks


class KnowledgeService:
    def __init__(
        self, repo: KnowledgeRepository, embedder: EmbeddingClient
    ) -> None:
        self.repo = repo
        self.embedder = embedder

    async def ingest(self, payload: KnowledgeIngestRequest) -> int:
        pieces = chunk_markdown(payload.content)
        vectors = await self.embedder.embed(pieces)
        rows = [
            {
                "source": payload.source,
                "title": payload.title,
                "chunk_index": idx,
                "content": piece,
                "embedding": vec,
            }
            for idx, (piece, vec) in enumerate(zip(pieces, vectors, strict=True))
        ]
        created = await self.repo.replace_source(payload.source, rows)
        return len(created)

    async def search(self, query: str, top_k: int = 4) -> KnowledgeSearchResponse:
        try:
            query_vec = await self.embedder.embed_one(query)
        except Exception:
            return KnowledgeSearchResponse(
                query=query,
                found=False,
                message="Embedding service is offline in cloud mode; policy vector search unavailable.",
                hits=[],
            )
        results = await self.repo.search_similar(query_vec, top_k=top_k)
        hits = [
            KnowledgeHit(
                id=chunk.id,
                source=chunk.source,
                title=chunk.title,
                content=chunk.content,
                similarity=round(sim, 4),
            )
            for chunk, sim in results
            if sim >= SIMILARITY_THRESHOLD
        ]
        if not hits:
            return KnowledgeSearchResponse(
                query=query,
                found=False,
                message="No relevant information found in the pharmacy knowledge base.",
                hits=[],
            )
        return KnowledgeSearchResponse(
            query=query,
            found=True,
            message=f"Found {len(hits)} relevant guideline section(s).",
            hits=hits,
        )
