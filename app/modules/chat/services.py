from sqlalchemy.ext.asyncio import AsyncSession

from app.integrations.llm.base import ChatMessage, LLMProvider
from app.modules.chat.prompts import SYSTEM_PROMPT
from app.modules.chat.schemas import ChatRequest, ChatResponse
from app.modules.chat.tools import PHARMACY_TOOLS, build_tool_runner


class ChatService:
    def __init__(self, llm: LLMProvider, session: AsyncSession) -> None:
        self.llm = llm
        self.session = session

    async def chat(self, payload: ChatRequest) -> ChatResponse:
        messages = [
            *payload.history,
            ChatMessage(role="user", content=payload.message),
        ]
        result = await self.llm.chat_with_tools(
            system=SYSTEM_PROMPT,
            messages=messages,
            tools=PHARMACY_TOOLS,
            run_tool=build_tool_runner(self.session),
        )
        return ChatResponse(reply=result.text, tool_calls=result.tool_calls)
