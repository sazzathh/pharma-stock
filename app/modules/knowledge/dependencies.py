from typing import Annotated

from fastapi import Depends

from app.db.session import SessionDep
from app.integrations.embeddings.dependencies import EmbeddingClientDep
from app.modules.knowledge.repositories import KnowledgeRepository
from app.modules.knowledge.services import KnowledgeService


def get_knowledge_service(
    session: SessionDep, embedder: EmbeddingClientDep
) -> KnowledgeService:
    return KnowledgeService(repo=KnowledgeRepository(session), embedder=embedder)


KnowledgeServiceDep = Annotated[KnowledgeService, Depends(get_knowledge_service)]
