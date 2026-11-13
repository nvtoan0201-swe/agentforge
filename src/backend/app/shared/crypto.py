"""Encryption of secrets that users give the platform, such as a builder's AI provider key
(architecture.md, ADR-011).

Values are encrypted with Fernet (AES-128-CBC with an HMAC) using `AI_KEY_ENCRYPTION_KEY`. Plain
values never leave the backend and are never logged.
"""

import logging

from cryptography.fernet import Fernet, InvalidToken

from app.shared.config import get_settings
from app.shared.errors import AppError

logger = logging.getLogger(__name__)


def encrypt_secret(plain: str) -> str:
    return _fernet().encrypt(plain.encode()).decode()


def decrypt_secret(token: str) -> str:
    try:
        return _fernet().decrypt(token.encode()).decode()
    except InvalidToken as exc:
        logger.error("A stored secret cannot be decrypted; was AI_KEY_ENCRYPTION_KEY changed?")
        raise AppError("INTERNAL_ERROR") from exc


def _fernet() -> Fernet:
    key = get_settings().ai_key_encryption_key
    if key is None:
        logger.error("AI_KEY_ENCRYPTION_KEY is not set; user secrets cannot be stored")
        raise AppError("INTERNAL_ERROR")
    try:
        return Fernet(key.get_secret_value())
    except ValueError as exc:
        logger.error("AI_KEY_ENCRYPTION_KEY is not a valid Fernet key")
        raise AppError("INTERNAL_ERROR") from exc
