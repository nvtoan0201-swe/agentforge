from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from app.modules.accounts.service import STUB_CLIENT_OTHER_ID
from app.modules.delivery import repository
from app.shared.auth import create_access_token
from app.shared.config import get_settings
from app.shared.db import session_scope


def test_settings_key_and_visibility(
    client: TestClient,
    approved: UUID,
    auth_headers: Callable[..., dict[str, str]],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    path = f"/api/v1/projects/{approved}/deployment"
    headers = auth_headers()
    for forbidden in [
        auth_headers("BUILDER"),
        auth_headers("ADMIN"),
        {"Authorization": "Bearer " + create_access_token(STUB_CLIENT_OTHER_ID, "CLIENT").token},
    ]:
        assert client.get(path, headers=forbidden).json()["error"]["code"] == "NOT_FOUND"
    with session_scope() as db:
        row = repository.get_deployment_by_project(db, approved)
        assert row
        row.usage_date = datetime.now(UTC).date() - timedelta(days=1)
        row.answers_today = 3
        row.last_issue = "DAILY_LIMIT"
    before = client.get(path, headers=headers).json()["data"]
    assert before["answersToday"] == 0 and before["versionNo"] == 1
    assert before["answerPriceCents"] == get_settings().hosted_answer_price_cents
    base = get_settings().public_app_url.rstrip("/")
    key = before["publicKey"]
    assert before["chatUrl"] == f"{base}/a/{key}"
    assert (
        before["widgetSnippet"]
        == f'<script src="{base}/widget.js" data-agent="{key}" async></script>'
    )
    monkeypatch.setattr(
        "app.modules.delivery.service.get_settings",
        lambda: get_settings().model_copy(update={"hosted_max_daily_limit": 50}),
    )
    updated = client.patch(
        path,
        headers=headers,
        json={
            "status": "PAUSED",
            "welcomeMessage": "Welcome!",
            "allowedOrigins": ["https://shop.example"],
            "dailyMessageLimit": 50,
        },
    ).json()["data"]
    assert (
        updated["dailyMessageLimit"] == 50
        and updated["status"] == "PAUSED"
        and updated["lastIssue"] == "DAILY_LIMIT"
    )
    for field, value in [
        ("dailyMessageLimit", 51),
        ("allowedOrigins", ["https://ok.example"] * 11),
        ("allowedOrigins", ["http://example.com"]),
        ("welcomeMessage", ""),
        ("welcomeMessage", "x" * 301),
        ("status", "OTHER"),
        ("welcomeMessage", None),
    ]:
        response = client.patch(path, headers=headers, json={field: value})
        assert response.status_code == 400
        error = response.json()["error"]
        assert error["code"] == "VALIDATION_FAILED" and error["details"][0]["field"].startswith(
            field
        )
    new = client.post(path + "/rotate-key", headers=headers).json()["data"]
    assert new["publicKey"] != key
    with session_scope() as db:
        assert repository.get_deployment_by_public_key(db, key) is None
        row = repository.get_deployment_by_public_key(db, new["publicKey"])
        assert row and row.answers_today == 3


def test_before_approval(
    client: TestClient, submitted: UUID, auth_headers: Callable[..., dict[str, str]]
) -> None:
    path = f"/api/v1/projects/{submitted}"
    assert client.get(path + "/deployment", headers=auth_headers()).status_code == 404
    assert (
        client.post(path + "/reviews", headers=auth_headers(), json={"rating": 5}).json()["error"][
            "code"
        ]
        == "PACKAGE_NOT_AVAILABLE"
    )
