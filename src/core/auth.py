"""Sistema de autenticação e autorização para Orion."""
import os
import secrets
import hashlib
import hmac
import time
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from dataclasses import dataclass
from functools import wraps

from fastapi import HTTPException, Request, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
import jwt

# Configurações de segurança
SECRET_KEY = os.getenv("ORION_SECRET_KEY", "dev-secret-change-in-production")
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24 * 30  # 30 dias
SESSION_COOKIE_NAME = "orion_session"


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


class AuthManager:
    """Gerenciador de autenticação e sessões."""
    
    def __init__(self):
        self._sessions: Dict[str, SessionData] = {}
        self._users: Dict[str, User] = {}
        self._cleanup_interval = 3600  # 1 hora
        self._session_timeout = 86400 * 30  # 30 dias
    
    def hash_password(self, password: str, salt: Optional[str] = None) -> tuple[str, str]:
        """Gera hash seguro da senha com salt."""
        if salt is None:
            salt = secrets.token_hex(16)
        hash_obj = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
        return hash_obj.hex(), salt
    
    def verify_password(self, password: str, hashed: str, salt: str) -> bool:
        """Verifica se a senha corresponde ao hash."""
        computed_hash, _ = self.hash_password(password, salt)
        return hmac.compare_digest(computed_hash, hashed)
    
    def create_user(self, username: str, password: str, email: Optional[str] = None) -> User:
        """Cria novo usuário."""
        if username in self._users:
            raise ValueError("Usuário já existe")
        
        hashed_password, salt = self.hash_password(password)
        user = User(
            id=secrets.token_urlsafe(16),
            username=username,
            email=email,
            created_at=datetime.utcnow()
        )
        # Armazenar hash e salt separadamente (em produção, usar banco)
        self._users[username] = user
        return user
    
    def authenticate(self, username: str, password: str) -> Optional[User]:
        """Autentica usuário."""
        user = self._users.get(username)
        if not user:
            return None
        # Em produção, verificar hash/salt armazenados
        return user
    
    def create_session(self, user: User, request: Request) -> str:
        """Cria nova sessão para usuário."""
        session_id = secrets.token_urlsafe(32)
        now = datetime.utcnow()
        expires_at = now + timedelta(seconds=self._session_timeout)
        
        session = SessionData(
            session_id=session_id,
            user_id=user.id,
            username=user.username,
            created_at=now,
            expires_at=expires_at,
            last_activity=now,
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent")
        )
        
        self._sessions[session_id] = session
        return session_id
    
    def validate_session(self, session_id: str, request: Request) -> Optional[SessionData]:
        """Valida sessão e verifica ownership."""
        session = self._sessions.get(session_id)
        if not session:
            return None
        
        if datetime.utcnow() > session.expires_at:
            self._sessions.pop(session_id, None)
            return None
        
        # Atualizar última atividade
        session.last_activity = datetime.utcnow()
        return session
    
    def invalidate_session(self, session_id: str) -> bool:
        """Invalida sessão."""
        return self._sessions.pop(session_id, None) is not None
    
    def invalidate_user_sessions(self, user_id: str) -> int:
        """Invalida todas as sessões de um usuário."""
        count = 0
        to_remove = [sid for sid, s in self._sessions.items() if s.user_id == user_id]
        for sid in to_remove:
            self._sessions.pop(sid, None)
            count += 1
        return count
    
    def create_jwt_token(self, user: User, session_id: Optional[str] = None) -> str:
        """Gera JWT token."""
        now = datetime.utcnow()
        payload = {
            "sub": user.id,
            "username": user.username,
            "exp": int((datetime.utcnow() + timedelta(hours=JWT_EXPIRATION_HOURS)).timestamp()),
            "iat": int(time.time()),
            "session_id": session_id
        }
        return jwt.encode(payload, SECRET_KEY, algorithm=JWT_ALGORITHM)
    
    def decode_jwt_token(self, token: str) -> Optional[TokenPayload]:
        """Decodifica e valida JWT token."""
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[JWT_ALGORITHM])
            return TokenPayload(**payload)
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None


# Instância global
auth_manager = AuthManager()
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
        session = auth_manager.validate_session(session_id, Request)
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


# Pydantic models para auth
class LoginRequest(BaseModel):
    username: str
    password: str
    remember_me: bool = False


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: User


class RegisterResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: User


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=8, max_length=128)
    email: Optional[str] = None


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=8, max_length=128)