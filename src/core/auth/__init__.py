"""Pacote de autenticação.

Re-exporta a API pública para manter compatibilidade com imports existentes:
    from src.core.auth import get_current_user, User, ...
"""
from .models import User, TokenPayload, SessionData
from .schemas import (
    LoginRequest,
    LoginResponse,
    RegisterResponse,
    RegisterRequest,
    ChangePasswordRequest,
)
from .manager import (
    AuthManager,
    auth_manager,
    SECRET_KEY,
    JWT_ALGORITHM,
    JWT_EXPIRATION_HOURS,
    SESSION_COOKIE_NAME,
)
from .dependencies import (
    security,
    get_current_user,
    get_current_session,
    require_session_ownership,
)

__all__ = [
    "User",
    "TokenPayload",
    "SessionData",
    "LoginRequest",
    "LoginResponse",
    "RegisterResponse",
    "RegisterRequest",
    "ChangePasswordRequest",
    "AuthManager",
    "auth_manager",
    "security",
    "SECRET_KEY",
    "JWT_ALGORITHM",
    "JWT_EXPIRATION_HOURS",
    "SESSION_COOKIE_NAME",
    "get_current_user",
    "get_current_session",
    "require_session_ownership",
]
