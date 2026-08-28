"""Dependências de autenticação para endpoints."""
from functools import wraps
from typing import Optional

from fastapi import HTTPException, Request, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from .manager import auth_manager, SESSION_COOKIE_NAME
from .models import User, SessionData

security = HTTPBearer(auto_error=False)


async def get_current_user(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)
) -> User:
    """Dependency para obter usuário atual via JWT ou sessão."""
    # Tentar JWT primeiro
    if credentials:
        payload = auth_manager.decode_jwt_token(credentials.credentials)
        if payload:
            user = auth_manager._users.get(payload.username)
            if user and user.is_active:
                return user

    # Fallback: session cookie
    session_id = request.cookies.get(SESSION_COOKIE_NAME)
    if session_id:
        session = auth_manager.validate_session(session_id, request)
        if session:
            user = auth_manager._users.get(session.username)
            if user and user.is_active:
                return user

    # Tentar header X-Session-ID (para WebSocket)
    session_id = request.headers.get("X-Session-ID")
    if session_id:
        session = auth_manager.validate_session(session_id, request)
        if session:
            user = auth_manager._users.get(session.username)
            if user and user.is_active:
                return user

    raise HTTPException(status_code=401, detail="Não autenticado")


async def get_current_session(
    request: Request,
    current_user: User = Depends(get_current_user)
) -> SessionData:
    """Obtém sessão atual validando ownership."""
    session_id = request.cookies.get(SESSION_COOKIE_NAME) or request.headers.get("X-Session-ID")
    if not session_id:
        raise HTTPException(status_code=401, detail="Sessão não encontrada")

    session = auth_manager.validate_session(session_id, request)
    if not session:
        raise HTTPException(status_code=401, detail="Sessão inválida ou expirada")

    # Verificar ownership (IDOR protection)
    if session.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Acesso negado: sessão não pertence ao usuário")

    return session


def require_session_ownership(session_id: str):
    """Decorator para validar ownership de sessão em endpoints."""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Extrair session_id dos kwargs ou request
            request = kwargs.get('request') or kwargs.get('ws')
            current_user = kwargs.get('current_user')

            if not request or not current_user:
                raise HTTPException(status_code=401, detail="Não autenticado")

            session = auth_manager.validate_session(session_id, request)
            if not session or session.user_id != current_user.id:
                raise HTTPException(status_code=403, detail="Acesso negado: sessão não pertence ao usuário")

            return await func(*args, **kwargs)
        return wrapper
    return decorator
