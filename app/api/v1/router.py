from fastapi import APIRouter

from app.api.health import router as health_router
from app.modules.chat.controllers import router as chat_router
from app.modules.knowledge.controllers import router as knowledge_router
from app.modules.medicines.controllers import router as medicines_router
from app.modules.users.controllers import router as auth_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(auth_router)
api_router.include_router(medicines_router)
api_router.include_router(chat_router)
api_router.include_router(knowledge_router)
