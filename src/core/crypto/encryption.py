"""Utilitários de criptografia."""
import os
import base64

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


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
