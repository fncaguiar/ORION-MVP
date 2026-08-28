"""Router de sessões."""
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

from src.core.auth import get_current_user, get_current_session, User, SessionData
from src.sessions import SessionManager

router = APIRouter(prefix="/sessions", tags=["sessions"])


class CreateSessionRequest(BaseModel):
    title: Optional[str] = "Nova conversa"


class RenameSessionRequest(BaseModel):
    title: str


class SessionResponse(BaseModel):
    id: str
    title: str
    created_at: str
    message_count: int


class SessionListResponse(BaseModel):
    sessions: List[dict]


class HistoryResponse(BaseModel):
    session_id: str
    messages: List[dict]


class RenameSessionRequest(BaseModel):
    title: str


# Global session manager (initialized in main.py)
sessions_manager = None


def get_sessions_router():
    """Retorna o router de sessões com dependências configuradas."""
    from fastapi import APIRouter, Depends
    from src.core.auth import get_current_user, get_current_session, User, SessionData
    from src.sessions import SessionManager
    
    router = APIRouter(prefix="/sessions", tags=["sessions"])
    
    @router.get("")
    async def list_sessions(current_user = Depends(get_current_user)):
        from src.sessions import SessionManager
        s = await SessionManager.list_sessions("default_user")
        return {"sessions": s}
    
    @router.post("")
    async def create_session(
        req: CreateSessionRequest,
        current_user = Depends(get_current_user)
    ):
        from src.sessions import SessionManager
        sid = await SessionManager.create_session("default_user", req.title or "Nova conversa")
        return {
            "id": sid,
            "title": req.title or "Nova conversa",
            "created_at": datetime.now().isoformat(),
            "message_count": 0,
        }
    
    @router.get("/{session_id}/history")
    async def session_history(
        session_id: str,
        current_user = Depends(get_current_user)
    ):
        from src.sessions import SessionManager
        messages = await SessionManager.get_history(session_id)
        return {"session_id": session_id, "messages": messages}
    
    @router.delete("/{session_id}")
    async def delete_session(session_id: str):
        from src.sessions import SessionManager
        await SessionManager.delete_session(session_id)
        return {"status": "ok"}
    
    class RenameSessionRequest(BaseModel):
        title: str
    
    @router.put("/{session_id}")
    async def rename_session(session_id: str, req: RenameSessionRequest):
        from src.sessions import SessionManager
        await SessionManager.update_title(session_id, req.title)
        return {"status": "ok"}
    
    return router


# Export the router factory
__all__ = ["get_sessions_router"]