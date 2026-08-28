"""Router de autenticação."""
from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List

from src.core.auth import (
    auth_manager, 
    get_current_user, 
    get_current_session, 
    LoginRequest, 
    LoginResponse,
    RegisterRequest,
    RegisterResponse,
    User,
    SessionData,
    ChangePasswordRequest
)

router = APIRouter(prefix="/auth", tags=["auth"])


class RegisterResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: dict


@router.post("/register", response_model=dict)
async def register(req: RegisterRequest, request: Request):
    """Registra novo usuário."""
    try:
        from src.core.auth import auth_manager
        user = auth_manager.create_user(req.username, req.password, req.email)
        session_id = auth_manager.create_session(user, Request)
        from src.core.auth import create_jwt_token
        token = auth_manager.create_jwt_token(user, session_id)
        return {
            "access_token": token,
            "token_type": "bearer",
            "expires_in": 30 * 24 * 3600,
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "created_at": user.created_at.isoformat(),
                "is_active": user.is_active
            }
        }
    except ValueError as e:
        from fastapi import HTTPException
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail=f"Erro ao registrar: {str(e)}")


# Import shared models from core.auth to avoid circular imports
from src.core.auth import (
    LoginRequest, 
    LoginResponse, 
    RegisterRequest,
    User,
    SessionData,
    ChangePasswordRequest,
    TokenPayload
)