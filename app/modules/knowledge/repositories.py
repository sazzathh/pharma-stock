from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.knowledge.models import KnowledgeChunk


class KnowledgeRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def replace_source(
        self, source: str, rows: list[dict]
    ) -> list[KnowledgeChunk]:
        await self.session.execute(
            delete(KnowledgeChunk).where(KnowledgeChunk.source == source)
        )
        chunks = [KnowledgeChunk(**row) for row in rows]
        self.session.add_all(chunks)
        await self.session.flush()
        return chunks

    async def search_similar(
        self, query_embedding: list[float], top_k: int = 4
    ) -> list[tuple[KnowledgeChunk, float]]:
        distance = KnowledgeChunk.embedding.cosine_distance(query_embedding)
        similarity = (1.0 - distance).label("similarity")
        stmt = (
            select(KnowledgeChunk, similarity)
            .order_by(distance.asc())
            .limit(top_k)
        )
        rows = (await self.session.execute(stmt)).all()
        return [(row[0], float(row[1])) for row in rows]
