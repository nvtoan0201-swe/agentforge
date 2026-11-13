"""Startup checks of `shared/config.py`."""

from typing import Any

import pytest
from pydantic import ValidationError

from app.shared.config import Settings

BASE: dict[str, Any] = {
    "database_url": "postgresql+psycopg://unused",
    "frontend_url": "http://localhost:5173",
    "public_app_url": "http://localhost:5173",
    "jwt_secret": "unused",
    "ai_mode": "fake",
    "storage_dir": "unused",
}


def test_production_requires_the_ai_key_encryption_key() -> None:
    with pytest.raises(ValidationError, match="AI_KEY_ENCRYPTION_KEY"):
        Settings(**BASE, app_env="production", ai_key_encryption_key=None)


def test_development_starts_without_the_ai_key_encryption_key() -> None:
    settings = Settings(**BASE, app_env="development", ai_key_encryption_key=None)

    assert settings.ai_key_encryption_key is None
