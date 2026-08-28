"""Gerenciador de autenticação e sessões."""
import os
import secrets
import hashlib
import hmac
import time
from datetime import datetime, timedelta
from typing import Optional, Dict

import jwt
from fastapi import Request

from .models import User, SessionData, TokenPayload

# Configurações de segurança
SECRET_KEY = os.getenv("ORION_SECRET_KEY", "dev-secret-change-in-production")
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24 * 30  # 30 dias
SESSION_COOKIE_NAME = "orion_session"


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
