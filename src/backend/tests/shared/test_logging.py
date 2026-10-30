import logging

import pytest

from app.shared.logging import REDACTED, RedactSecretsFilter, redact


@pytest.mark.parametrize(
    ("text", "secret"),
    [
        ("Authorization: Bearer eyJhbGciOi.payload.sig", "eyJhbGciOi.payload.sig"),
        ("login failed password=hunter2 for user 42", "hunter2"),
        ('{"api_key": "sk-live-123"}', "sk-live-123"),
        ("refresh token: abcdef123456", "abcdef123456"),
    ],
)
def test_redact_removes_secrets(text: str, secret: str) -> None:
    cleaned = redact(text)

    assert secret not in cleaned
    assert REDACTED in cleaned


def test_redact_keeps_normal_text() -> None:
    assert redact("Project 3f6c approved by user 42") == "Project 3f6c approved by user 42"


def test_filter_redacts_formatted_arguments() -> None:
    record = logging.LogRecord("x", logging.INFO, "f", 1, "AI_API_KEY=%s", ("sk-abc",), None)

    RedactSecretsFilter().filter(record)

    assert "sk-abc" not in record.getMessage()
