"""Encryption of user secrets with `shared/crypto.py`."""

import pytest
from cryptography.fernet import Fernet
from pydantic import SecretStr

from app.shared import crypto
from app.shared.config import get_settings
from app.shared.crypto import decrypt_secret, encrypt_secret
from app.shared.errors import AppError


def _use_key(monkeypatch: pytest.MonkeyPatch, key: str | None) -> None:
    settings = get_settings().model_copy(
        update={"ai_key_encryption_key": SecretStr(key) if key is not None else None}
    )
    monkeypatch.setattr(crypto, "get_settings", lambda: settings)


def test_secret_round_trips_and_is_not_stored_in_plain_text() -> None:
    token = encrypt_secret("sk-live-1234")

    assert "sk-live-1234" not in token
    assert decrypt_secret(token) == "sk-live-1234"


def test_secret_encrypted_with_another_key_cannot_be_read(monkeypatch: pytest.MonkeyPatch) -> None:
    token = encrypt_secret("sk-live-1234")
    _use_key(monkeypatch, Fernet.generate_key().decode())

    with pytest.raises(AppError) as error:
        decrypt_secret(token)
    assert error.value.code == "INTERNAL_ERROR"


@pytest.mark.parametrize("key", [None, "not-a-fernet-key"])
def test_missing_or_invalid_encryption_key_refuses_to_store_secrets(
    monkeypatch: pytest.MonkeyPatch, key: str | None
) -> None:
    _use_key(monkeypatch, key)

    with pytest.raises(AppError) as error:
        encrypt_secret("sk-live-1234")
    assert error.value.code == "INTERNAL_ERROR"
