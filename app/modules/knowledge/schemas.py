from pydantic import BaseModel, Field


class KnowledgeIngestRequest(BaseModel):
    source: str = Field(..., min_length=1, max_length=200)
    title: str = Field(..., min_length=1, max_length=250)
    content: str = Field(..., min_length=10)


class KnowledgeHit(BaseModel):
    id: int
    source: str
    title: str
    content: str
    similarity: float


class KnowledgeSearchResponse(BaseModel):
    query: str
    found: bool
    message: str
    hits: list[KnowledgeHit]
