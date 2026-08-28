"""Modelos de autenticação."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class User(BaseModel):
    """Modelo de usuário autenticado."""
    id: str
    username: str
    email: Optional[str] = None
    created_at: datetime
    is_active: bool = True


class TokenPayload(BaseModel):
    """Payload do JWT."""
    sub: str  # user_id
    username: str
    exp: int
    iat: int
    session_id: Optional[str] = None


class SessionData(BaseModel):
    """Dados da sessão do usuário."""
    session_id: str
    user_id: str
    username: str
    created_at: datetime
    expires_at: datetime
    last_activity: datetime
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
