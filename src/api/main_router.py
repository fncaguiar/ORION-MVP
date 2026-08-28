"""Router principal que agrega todos os sub-routers."""
from fastapi import APIRouter

from src.api.routers.auth import router as auth_router
from src.api.routers.chat import router as chat_router
from src.api.routers.sessions import router as sessions_router
from src.api.routers.agents import router as agents_router
from src.api.routers.voice import router as voice_router
from src.api.routers.tools import router as tools_router
from src.api.routers.web import router as web_router
from src.api.routers.api_keys import router as api_keys_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth_router)
api_router.include_router(chat_router)
api_router.include_router(sessions_router)
api_router.include_router(agents_router)
api_router.include_router(voice_router)
api_router.include_router(tools_router)
api_router.include_router(web_router)
api_router.include_router(api_keys_router)


# Router legado para compatibilidade
legacy_router = APIRouter()
# ... endpoints legados mantidos para compatibilidade