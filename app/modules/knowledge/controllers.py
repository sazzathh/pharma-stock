from fastapi import APIRouter, Query, status

from app.modules.knowledge.dependencies import KnowledgeServiceDep
from app.modules.knowledge.schemas import (
    KnowledgeIngestRequest,
    KnowledgeSearchResponse,
)
from app.modules.users.dependencies import AdminUserDep

router = APIRouter(prefix="/knowledge", tags=["knowledge"])


@router.post("/ingest", status_code=status.HTTP_201_CREATED)
async def ingest_document(
    payload: KnowledgeIngestRequest, service: KnowledgeServiceDep, _: AdminUserDep
) -> dict[str, str | int]:
    count = await service.ingest(payload)
    return {"source": payload.source, "chunks_ingested": count}


@router.get("/search", response_model=KnowledgeSearchResponse)
async def search_knowledge(
    service: KnowledgeServiceDep,
    q: str = Query(..., min_length=2),
    top_k: int = Query(default=4, ge=1, le=10),
) -> KnowledgeSearchResponse:
    return await service.search(query=q, top_k=top_k)
