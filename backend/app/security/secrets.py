from cryptography.fernet import Fernet
from app.config import get_settings


def _fernet():
    import base64
    import hashlib
    key = base64.urlsafe_b64encode(hashlib.sha256(get_settings().credential_encryption_key.encode()).digest())
    return Fernet(key)


def encrypt_secret(value: str) -> str:
    return _fernet().encrypt(value.encode()).decode()


def decrypt_secret(value: str) -> str:
    return _fernet().decrypt(value.encode()).decode()
