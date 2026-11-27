"""Public endpoints 6 to 8 of contracts/delivery-api.md (T033): the agent card, starting a
conversation and reading it back."""

import hashlib
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.modules.delivery.models import VisitorConversation
from app.shared.config import get_settings
from app.shared.db import session_scope
from tests.modules.delivery.chat_helpers import (
    BASE,
    deployment,
    error_code,
    send,
    start,
    update_deployment,
)


def test_the_card_shows_the_agent_without_its_unavailability_reason(
    client: TestClient, approved: UUID
) -> None:
    key = deployment(approved).public_key

    response = client.get(f"{BASE}/{key}")

    assert response.status_code == 200
    data = response.json()["data"]
    assert data["name"] == "Bakery"
    assert data["welcomeMessage"] == "Hi! How can I help you?"
    assert data["available"] is True
    assert set(data) == {"name", "description", "welcomeMessage", "available"}


@pytest.mark.parametrize(
    "fields",
    [
        {"status": "PAUSED"},
        {"daily_message_limit": 1, "answers_today": 1},
    ],
)
def test_the_card_is_unavailable_when_paused_or_over_the_daily_limit(
    client: TestClient, approved: UUID, fields: dict[str, object]
) -> None:
    update_deployment(approved, **fields)

    data = client.get(f"{BASE}/{deployment(approved).public_key}").json()["data"]

    assert data["available"] is False


def test_the_card_is_unavailable_when_the_client_cannot_pay(
    client: TestClient, approved: UUID, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("HOSTED_ANSWER_PRICE_CENTS", "100000000")
    get_settings.cache_clear()

    data = client.get(f"{BASE}/{deployment(approved).public_key}").json()["data"]

    get_settings.cache_clear()
    assert data["available"] is False


def test_unknown_and_rotated_keys_are_not_found(client: TestClient, approved: UUID) -> None:
    old_key = deployment(approved).public_key
    update_deployment(approved, public_key="agt_" + "A" * 22)

    for key in (old_key, "agt_" + "B" * 22):
        assert error_code(client.get(f"{BASE}/{key}")) == "DEPLOYMENT_NOT_FOUND"
        response = client.post(f"{BASE}/{key}/conversations", json={"channel": "LINK"})
        assert response.status_code == 404
        assert error_code(response) == "DEPLOYMENT_NOT_FOUND"


def test_starting_a_conversation_stores_only_the_hash_of_the_token(
    client: TestClient, approved: UUID
) -> None:
    key = deployment(approved).public_key

    response = client.post(
        f"{BASE}/{key}/conversations",
        json={"channel": "WIDGET", "parentOrigin": "https://shop.example.com"},
    )

    assert response.status_code == 201
    data = response.json()["data"]
    assert data["messageLimit"] == 50
    assert len(data["conversationToken"]) >= 43  # 256 random bits, URL-safe
    with session_scope() as db:
        row = db.get(VisitorConversation, UUID(data["conversationId"]))
        assert row is not None
        assert row.token_hash == hashlib.sha256(data["conversationToken"].encode()).hexdigest()
        assert (row.channel, row.parent_origin, row.message_count) == (
            "WIDGET",
            "https://shop.example.com",
            0,
        )
    assert "set-cookie" not in response.headers


def test_a_widget_on_a_website_that_is_not_allowed_is_refused(
    client: TestClient, approved: UUID
) -> None:
    update_deployment(approved, allowed_origins=["https://lansbakery.vn"])
    key = deployment(approved).public_key

    refused = client.post(
        f"{BASE}/{key}/conversations",
        json={"channel": "WIDGET", "parentOrigin": "https://other.example.com"},
    )
    allowed_widget = client.post(
        f"{BASE}/{key}/conversations",
        json={"channel": "WIDGET", "parentOrigin": "https://lansbakery.vn"},
    )
    link = client.post(f"{BASE}/{key}/conversations", json={"channel": "LINK"})

    assert (refused.status_code, error_code(refused)) == (403, "DEPLOYMENT_ORIGIN_NOT_ALLOWED")
    assert (allowed_widget.status_code, link.status_code) == (201, 201)


def test_a_paused_agent_refuses_new_conversations(client: TestClient, approved: UUID) -> None:
    update_deployment(approved, status="PAUSED")

    response = client.post(
        f"{BASE}/{deployment(approved).public_key}/conversations", json={"channel": "LINK"}
    )

    assert (response.status_code, error_code(response)) == (409, "DEPLOYMENT_UNAVAILABLE")


def test_history_needs_the_right_token(client: TestClient, approved: UUID) -> None:
    key = deployment(approved).public_key
    conversation_id, token = start(client, key)
    assert send(client, key, conversation_id, token).status_code == 201
    path = f"{BASE}/{key}/conversations/{conversation_id}/messages"

    good = client.get(path, headers={"X-Conversation-Token": token})
    wrong = client.get(path, headers={"X-Conversation-Token": "x" * 43})
    missing = client.get(path)
    other = client.get(
        f"{BASE}/{key}/conversations/{uuid4()}/messages", headers={"X-Conversation-Token": token}
    )

    assert good.status_code == 200
    assert [m["role"] for m in good.json()["data"]] == ["USER", "AGENT"]
    assert set(good.json()["data"][1]) == {
        "id",
        "role",
        "content",
        "citations",
        "handoff",
        "createdAt",
    }
    for response in (wrong, missing, other):
        assert (response.status_code, error_code(response)) == (404, "CONVERSATION_NOT_FOUND")


def test_a_bearer_token_changes_nothing_on_public_endpoints(
    client: TestClient, approved: UUID, auth_headers: object
) -> None:
    key = deployment(approved).public_key

    response = client.get(f"{BASE}/{key}", headers={"Authorization": "Bearer not-a-token"})

    assert response.status_code == 200


def test_the_31st_request_per_minute_from_one_address_is_rate_limited(
    client: TestClient, approved: UUID
) -> None:
    key = deployment(approved).public_key
    responses = [
        client.post(f"{BASE}/{key}/conversations", json={"channel": "LINK"}) for _ in range(31)
    ]

    assert [r.status_code for r in responses[:30]] == [201] * 30
    assert (responses[30].status_code, error_code(responses[30])) == (429, "RATE_LIMITED")


def test_conversations_of_another_deployment_are_not_found(
    client: TestClient, approved: UUID
) -> None:
    key = deployment(approved).public_key
    conversation_id, token = start(client, key)
    with session_scope() as db:
        assert db.scalar(select(VisitorConversation.id)) is not None

    response = client.get(
        f"{BASE}/agt_{'C' * 22}/conversations/{conversation_id}/messages",
        headers={"X-Conversation-Token": token},
    )

    assert (response.status_code, error_code(response)) == (404, "DEPLOYMENT_NOT_FOUND")
