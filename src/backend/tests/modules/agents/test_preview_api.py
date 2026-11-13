"""API tests for the builder's own AI key and the agent preview (architecture.md, ADR-011).

Test cases: docs/test/006-agents-tests.md, TC-006-056 to TC-006-066.
"""

from collections.abc import Callable
from typing import Any
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.modules.accounts.service import STUB_BUILDER_ID, STUB_PENDING_BUILDER_ID
from app.modules.agents import preview_service
from app.modules.agents.models import BuilderAiKey
from app.shared.ai import ChatModel, ProviderCredentials
from app.shared.ai.fake import FakeChatModel
from app.shared.auth import create_access_token
from app.shared.db import session_scope
from tests.modules.agents.helpers import action, config, create_document

AuthHeaders = Callable[..., dict[str, str]]

KEY_URL = "/api/v1/builders/me/ai-key"
KEY_BODY = {"baseUrl": "https://8.8.8.8/v1", "model": "gpt-test", "apiKey": "sk-test-secret-9876"}


def _headers(user_id: UUID, role: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {create_access_token(user_id, role).token}"}  # type: ignore[arg-type]


def _preview_url(project_id: UUID) -> str:
    return f"/api/v1/projects/{project_id}/agent/preview"


def _save_key(client: TestClient, auth_headers: AuthHeaders, **changes: Any) -> Any:
    return client.put(KEY_URL, json={**KEY_BODY, **changes}, headers=auth_headers("BUILDER"))


def _save_draft(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID, draft: dict[str, Any]
) -> None:
    response = client.put(
        f"/api/v1/projects/{project_id}/agent/draft",
        json={"config": draft},
        headers=auth_headers("BUILDER"),
    )
    assert response.status_code == 200, response.text


@pytest.fixture
def used_credentials(monkeypatch: pytest.MonkeyPatch) -> list[ProviderCredentials]:
    """Record the credentials the preview gives the AI gateway; answers come from the fake."""
    used: list[ProviderCredentials] = []

    def builder_chat_model(credentials: ProviderCredentials) -> ChatModel:
        used.append(credentials)
        return FakeChatModel()

    monkeypatch.setattr(preview_service, "get_builder_chat_model", builder_chat_model)
    return used


# ------------------------------------------------------------------ AI key


def test_builder_saves_a_key_and_sees_only_a_hint(
    client: TestClient, auth_headers: AuthHeaders
) -> None:
    empty = client.get(KEY_URL, headers=auth_headers("BUILDER"))
    saved = _save_key(client, auth_headers)
    read = client.get(KEY_URL, headers=auth_headers("BUILDER"))

    assert empty.status_code == 200
    assert empty.json()["data"] is None
    assert saved.status_code == 200, saved.text
    data = read.json()["data"]
    assert (data["baseUrl"], data["model"], data["keyHint"]) == (
        KEY_BODY["baseUrl"],
        "gpt-test",
        "…9876",
    )
    assert "sk-test-secret-9876" not in saved.text + read.text
    with session_scope() as session:
        row = session.scalar(select(BuilderAiKey).where(BuilderAiKey.builder_id == STUB_BUILDER_ID))
        assert row is not None
        assert "sk-test-secret-9876" not in row.api_key_encrypted


def test_model_can_change_without_sending_the_key_again(
    client: TestClient, auth_headers: AuthHeaders
) -> None:
    _save_key(client, auth_headers)
    body = {"baseUrl": KEY_BODY["baseUrl"], "model": "gpt-other"}

    response = client.put(KEY_URL, json=body, headers=auth_headers("BUILDER"))

    assert response.status_code == 200, response.text
    assert response.json()["data"]["model"] == "gpt-other"
    assert response.json()["data"]["keyHint"] == "…9876"


def test_first_save_requires_the_key(client: TestClient, auth_headers: AuthHeaders) -> None:
    body = {"baseUrl": KEY_BODY["baseUrl"], "model": "gpt-test"}

    response = client.put(KEY_URL, json=body, headers=auth_headers("BUILDER"))

    assert response.status_code == 400
    assert response.json()["error"]["details"][0]["field"] == "apiKey"


@pytest.mark.parametrize(
    "base_url", ["http://8.8.8.8/v1", "https://127.0.0.1/v1", "https://169.254.169.254/v1"]
)
def test_unsafe_base_urls_are_rejected(
    client: TestClient, auth_headers: AuthHeaders, base_url: str
) -> None:
    response = _save_key(client, auth_headers, baseUrl=base_url)

    assert response.status_code == 400
    error = response.json()["error"]
    assert error["code"] == "VALIDATION_FAILED"
    assert error["details"][0]["field"] == "baseUrl"


def test_builder_deletes_the_key(client: TestClient, auth_headers: AuthHeaders) -> None:
    _save_key(client, auth_headers)

    first = client.delete(KEY_URL, headers=auth_headers("BUILDER"))
    again = client.delete(KEY_URL, headers=auth_headers("BUILDER"))
    read = client.get(KEY_URL, headers=auth_headers("BUILDER"))

    assert (first.status_code, again.status_code) == (204, 204)
    assert read.json()["data"] is None


@pytest.mark.parametrize(
    ("role", "user_id", "code"),
    [("CLIENT", None, "FORBIDDEN"), ("BUILDER", STUB_PENDING_BUILDER_ID, "BUILDER_NOT_APPROVED")],
)
def test_clients_and_pending_builders_cannot_manage_a_key(
    client: TestClient, auth_headers: AuthHeaders, role: str, user_id: UUID | None, code: str
) -> None:
    headers = auth_headers(role) if user_id is None else _headers(user_id, role)

    responses = [
        client.get(KEY_URL, headers=headers),
        client.put(KEY_URL, json=KEY_BODY, headers=headers),
        client.delete(KEY_URL, headers=headers),
    ]

    assert [r.status_code for r in responses] == [403, 403, 403]
    assert {r.json()["error"]["code"] for r in responses} == {code}


# ------------------------------------------------------------------ preview


def test_preview_answers_from_the_draft_with_the_builder_key(
    client: TestClient,
    auth_headers: AuthHeaders,
    project_id: UUID,
    used_credentials: list[ProviderCredentials],
) -> None:
    document = create_document(project_id=project_id, texts=["We open at 8:00."])
    _save_draft(client, auth_headers, project_id, config(documentIds=[str(document.id)]))
    _save_key(client, auth_headers)

    response = client.post(
        _preview_url(project_id),
        json={"question": "When do you open?", "history": [{"question": "Hi", "answer": "Hello"}]},
        headers=auth_headers("BUILDER"),
    )

    assert response.status_code == 200, response.text
    data = response.json()["data"]
    assert data["content"] == "According to the documents: We open at 8:00."
    assert data["citations"][0]["documentId"] == str(document.id)
    assert data["handoff"] is False
    assert used_credentials == [
        ProviderCredentials(KEY_BODY["baseUrl"], KEY_BODY["apiKey"], KEY_BODY["model"])
    ]


def test_preview_actions_return_their_mock_responses(
    client: TestClient,
    auth_headers: AuthHeaders,
    project_id: UUID,
    used_credentials: list[ProviderCredentials],
) -> None:
    _save_draft(client, auth_headers, project_id, config(apiActions=[action(parameters=[])]))
    _save_key(client, auth_headers)

    response = client.post(
        _preview_url(project_id),
        json={"question": "Any slots? [action:check-slots] [handoff:medical-advice]"},
        headers=auth_headers("BUILDER"),
    )

    data = response.json()["data"]
    assert data["actions"] == [
        {"actionKey": "check-slots", "mockResponse": {"slots": ["09:00", "14:30"]}}
    ]
    assert data["handoff"] is True


def test_preview_without_a_key_asks_for_one(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID
) -> None:
    response = client.post(
        _preview_url(project_id), json={"question": "Hello?"}, headers=auth_headers("BUILDER")
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "AI_KEY_MISSING"


def test_preview_is_refused_after_the_draft_is_closed(
    client: TestClient,
    auth_headers: AuthHeaders,
    project_id: UUID,
    set_project_status: Callable[[str], None],
    used_credentials: list[ProviderCredentials],
) -> None:
    _save_key(client, auth_headers)
    set_project_status("SUBMITTED")

    response = client.post(
        _preview_url(project_id), json={"question": "Hello?"}, headers=auth_headers("BUILDER")
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "PROJECT_INVALID_STATE"
    assert used_credentials == []


def test_clients_and_other_builders_cannot_preview(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID
) -> None:
    body = {"question": "Hello?"}

    by_client = client.post(_preview_url(project_id), json=body, headers=auth_headers("CLIENT"))
    by_outsider = client.post(
        _preview_url(project_id), json=body, headers=_headers(STUB_PENDING_BUILDER_ID, "BUILDER")
    )

    assert by_client.status_code == 403
    assert by_outsider.status_code == 404


def test_preview_history_is_limited_to_ten_turns(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID
) -> None:
    history = [{"question": "Q", "answer": "A"}] * 11

    response = client.post(
        _preview_url(project_id),
        json={"question": "Hello?", "history": history},
        headers=auth_headers("BUILDER"),
    )

    assert response.status_code == 400
    assert response.json()["error"]["details"][0]["field"] == "history"
