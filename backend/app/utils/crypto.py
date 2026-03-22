"""Cryptography utilities for API key encryption."""
import base64
import hashlib

from cryptography.fernet import Fernet

from app.config import settings


def _get_fernet() -> Fernet:
    """Get Fernet instance using SECRET_KEY."""
    # Derive a 32-byte key from SECRET_KEY using SHA256
    key = hashlib.sha256(settings.secret_key.encode()).digest()
    # Fernet requires base64-encoded 32-byte key
    fernet_key = base64.urlsafe_b64encode(key)
    return Fernet(fernet_key)


def encrypt_api_key(key: str) -> str:
    """Encrypt an API key using Fernet (AES-128-CBC)."""
    if not key:
        return ""
    fernet = _get_fernet()
    encrypted = fernet.encrypt(key.encode())
    return encrypted.decode()


def decrypt_api_key(encrypted: str) -> str:
    """Decrypt an API key."""
    if not encrypted:
        return ""
    try:
        fernet = _get_fernet()
        decrypted = fernet.decrypt(encrypted.encode())
        return decrypted.decode()
    except Exception:
        # If decryption fails, return as-is (might be unencrypted)
        return encrypted


def mask_api_key(key: str) -> str:
    """Mask an API key for display (show first 4 chars + ****)."""
    if not key:
        return ""
    if len(key) <= 4:
        return "****"
    return key[:4] + "****"
