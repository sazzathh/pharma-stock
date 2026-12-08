"""Ingest pharmacy SOP markdown into pgvector knowledge_chunks. Safe to re-run."""

import asyncio
from pathlib import Path

from app.db.session import SessionLocal, engine
from app.integrations.embeddings.dependencies import get_embedding_client
from app.modules.knowledge.repositories import KnowledgeRepository
from app.modules.knowledge.schemas import KnowledgeIngestRequest
from app.modules.knowledge.services import KnowledgeService

SOP_FILE = Path(__file__).parent / "data" / "pharmacy_sop.md"


async def main() -> None:
    content = SOP_FILE.read_text(encoding="utf-8")
    async with SessionLocal() as session:
        service = KnowledgeService(
            repo=KnowledgeRepository(session),
            embedder=get_embedding_client(),
        )
        count = await service.ingest(
            KnowledgeIngestRequest(
                source="pharmacy_sop.md",
                title="Bangladesh Retail Pharmacy SOP & DGDA Guidelines",
                content=content,
            )
        )
        await session.commit()

    print(f"Ingested {count} knowledge chunks from {SOP_FILE.name} .")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
