"""API calls and committed reads of the `testchat` tests."""

from typing import Any
from uuid import UUID

from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy import select

from app.modules.testchat.models import ChatMessage, ChatSession, ProjectNote
from app.shared.db import session_scope

QUESTION = "When are you open?"


def base(project_id: UUID) -> str:
    return f"/api/v1/projects/{project_id}"


def open_session(client: TestClient, project_id: UUID, headers: dict[str, str]) -> dict[str, Any]:
    response = client.post(f"{base(project_id)}/chat/sessions", headers=headers)
    assert response.status_code == 201, response.text
    data: dict[str, Any] = response.json()["data"]
    return data


def send(
    client: TestClient,
    project_id: UUID,
    session_id: str,
    headers: dict[str, str],
    content: str = QUESTION,
) -> Response:
    return client.post(
        f"{base(project_id)}/chat/sessions/{session_id}/messages",
        headers=headers,
        json={"content": content},
    )


def error_code(response: Response) -> str:
    return str(response.json()["error"]["code"])


def session_row(session_id: str) -> ChatSession:
    with session_scope() as db:
        row = db.get(ChatSession, UUID(session_id))
        assert row is not None
        db.expunge(row)
        return row


def set_message_count(session_id: str, count: int) -> None:
    with session_scope() as db:
        row = db.get(ChatSession, UUID(session_id))
        assert row is not None
        row.message_count = count


def stored_messages(session_id: str) -> list[ChatMessage]:
    with session_scope() as db:
        rows = list(
            db.scalars(
                select(ChatMessage)
                .where(ChatMessage.session_id == UUID(session_id))
                .order_by(ChatMessage.created_at)
            )
        )
        for row in rows:
            db.expunge(row)
        return rows


def note_contents(project_id: UUID) -> list[str]:
    with session_scope() as db:
        return list(
            db.scalars(
                select(ProjectNote.content)
                .where(ProjectNote.project_id == project_id)
                .order_by(ProjectNote.created_at)
            )
        )
