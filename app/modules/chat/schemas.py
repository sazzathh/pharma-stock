from pydantic import BaseModel, Field

from app.integrations.llm.base import ChatMessage


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    history: list[ChatMessage] = []


class ChatResponse(BaseModel):
    reply: str
    tool_calls: list[str] = []
