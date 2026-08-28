"""Router para gerenciamento seguro de API keys do usuário."""
from fastapi import APIRouter, Depends, HTTPException, Request, Header
from pydantic import BaseModel, Field
from typing import Optional, Dict, List
import os
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from src.core.auth import get_current_user, User

router = APIRouter(prefix="/api-keys", tags=["api-keys"])

# Chave de criptografia derivada do segredo do sistema + user_id
def get_encryption_key(user_id: str) -> bytes:
    """Deriva chave de criptografia única por usuário."""
    secret = os.getenv("ORION_SECRET_KEY", "dev-secret-change-in-production")
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=user_id.encode(),
        iterations=100000,
    )
    key = base64.urlsafe_b64encode(kdf.derive(secret.encode()))
    return key


async def get_user_id(
    request: Request,
    x_user_id: Optional[str] = Header(None, alias="X-User-Id"),
    current_user: User = Depends(get_current_user)
) -> str:
    """Obtém user_id do JWT ou do header X-User-Id (fallback para MVP)."""
    # Tentar JWT primeiro
    if current_user:
        return current_user.id
    # Fallback: header X-User-Id (para MVP sem login real)
    if x_user_id:
        return x_user_id
    raise HTTPException(status_code=401, detail="Não autenticado: forneça token JWT ou header X-User-Id")

def encrypt_value(value: str, user_id: str) -> str:
    """Criptografa valor para armazenamento."""
    if not value:
        return ""
    key = get_encryption_key(user_id)
    f = Fernet(key)
    return f.encrypt(value.encode()).decode()

def decrypt_value(encrypted: str, user_id: str) -> str:
    """Descriptografa valor armazenado."""
    if not encrypted:
        return ""
    key = get_encryption_key(user_id)
    f = Fernet(key)
    try:
        return f.decrypt(encrypted.encode()).decode()
    except Exception:
        return ""


class ApiKeyRequest(BaseModel):
    """Request para salvar API key."""
    provider: str = Field(..., description="Nome do provedor (ex: anthropic, ninerouter, openai)")
    key: str = Field(..., description="Valor da API key")


class ApiKeyResponse(BaseModel):
    """Response com API key (mascarada para listagem)."""
    provider: str
    masked_key: str
    has_key: bool


class ApiKeysListResponse(BaseModel):
    """Lista de API keys do usuário."""
    keys: List[ApiKeyResponse]


# Armazenamento em memória (em produção, usar banco de dados)
_user_api_keys: Dict[str, Dict[str, str]] = {}


@router.post("/")
async def save_api_key(req: ApiKeyRequest, user_id: str = Depends(get_user_id)):
    """Salva API key criptografada para o usuário atual."""
    if req.provider not in ["anthropic", "ninerouter", "openai", "tavily", "google", "custom"]:
        raise HTTPException(status_code=400, detail=f"Provedor não suportado: {req.provider}")
    
    if user_id not in _user_api_keys:
        _user_api_keys[user_id] = {}
    
    _user_api_keys[user_id][req.provider] = encrypt_value(req.key, user_id)
    
    return {"message": f"API key para {req.provider} salva com sucesso"}


@router.get("/", response_model=ApiKeysListResponse)
async def list_api_keys(user_id: str = Depends(get_user_id)):
    """Lista API keys do usuário (mascaradas)."""
    user_keys = _user_api_keys.get(user_id, {})
    
    return ApiKeysListResponse(
        keys=[
            ApiKeyResponse(
                provider=provider,
                masked_key=decrypt_value(encrypted, user_id)[:4] + "****" + decrypt_value(encrypted, user_id)[-4:] if decrypt_value(encrypted, user_id) else "****",
                has_key=bool(encrypted)
            )
            for provider, encrypted in user_keys.items()
        ]
    )


@router.get("/{provider}")
async def get_api_key(provider: str, user_id: str = Depends(get_user_id)):
    """Recupera API key descriptografada (apenas para uso interno do backend)."""
    user_keys = _user_api_keys.get(user_id, {})
    encrypted = user_keys.get(provider)
    
    if not encrypted:
        raise HTTPException(status_code=404, detail=f"API key para {provider} não encontrada")
    
    decrypted = decrypt_value(encrypted, user_id)
    return {"provider": provider, "key": decrypted}


@router.delete("/{provider}")
async def delete_api_key(provider: str, user_id: str = Depends(get_user_id)):
    """Remove API key do usuário."""
    user_keys = _user_api_keys.get(user_id, {})
    if provider in user_keys:
        del user_keys[provider]
        return {"message": f"API key para {provider} removida"}
    raise HTTPException(status_code=404, detail=f"API key para {provider} não encontrada")