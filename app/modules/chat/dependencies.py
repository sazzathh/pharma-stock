from typing import Annotated

from fastapi import Depends

from app.db.session import SessionDep
from app.integrations.llm.dependencies import LLMProviderDep
from app.modules.chat.services import ChatService
	

def get_chat_service(llm: LLMProviderDep, session: SessionDep) -> ChatService:
    return ChatService(llm=llm, session=session)


ChatServiceDep = Annotated[ChatService, Depends(get_chat_service)]
