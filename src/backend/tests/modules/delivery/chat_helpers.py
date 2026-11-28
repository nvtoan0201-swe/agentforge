"""Helpers of the hosted-chat tests (AF-79): public API calls and committed reads of the rows."""

from typing import Any
from uuid import UUID

from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy import select

from app.modules.accounts.service import STUB_CLIENT_ID
from app.modules.delivery.models import Deployment, VisitorConversation, VisitorMessage
from app.modules.wallet.service import TransactionFilter, WalletService
from app.shared.db import session_scope

BASE = "/api/v1/public/agents"
QUESTION = "When are you open?"


def deployment(project_id: UUID) -> Deployment:
    with session_scope() as db:
        row = db.scalar(select(Deployment).where(Deployment.project_id == project_id))
        assert row is not None
        db.expunge(row)
        return row


def update_deployment(project_id: UUID, **fields: Any) -> None:
    with session_scope() as db:
        row = db.scalar(select(Deployment).where(Deployment.project_id == project_id))
        assert row is not None
        for name, value in fields.items():
            setattr(row, name, value)


def update_conversation(conversation_id: str, **fields: Any) -> None:
    with session_scope() as db:
        row = db.get(VisitorConversation, UUID(conversation_id))
        assert row is not None
        for name, value in fields.items():
            setattr(row, name, value)


def conversation(conversation_id: str) -> VisitorConversation:
    with session_scope() as db:
        row = db.get(VisitorConversation, UUID(conversation_id))
        assert row is not None
        db.expunge(row)
        return row


def messages(conversation_id: str) -> list[VisitorMessage]:
    with session_scope() as db:
        rows = list(
            db.scalars(
                select(VisitorMessage)
                .where(VisitorMessage.conversation_id == UUID(conversation_id))
                .order_by(VisitorMessage.created_at)
            )
        )
        for row in rows:
            db.expunge(row)
        return rows


def start(
    client: TestClient, key: str, channel: str = "LINK", origin: str | None = None
) -> tuple[str, str]:
    response = client.post(
        f"{BASE}/{key}/conversations", json={"channel": channel, "parentOrigin": origin}
    )
    assert response.status_code == 201, response.text
    data = response.json()["data"]
    return data["conversationId"], data["conversationToken"]


def send(
    client: TestClient, key: str, conversation_id: str, token: str, content: str = QUESTION
) -> Response:
    return client.post(
        f"{BASE}/{key}/conversations/{conversation_id}/messages",
        headers={"X-Conversation-Token": token},
        json={"content": content},
    )


def client_balance() -> int:
    with session_scope() as db:
        return WalletService().get_wallet(db, STUB_CLIENT_ID).balance_cents


def usage_totals() -> tuple[int, int]:
    """(total charged to clients, total platform usage revenue), both as positive cents."""
    with session_scope() as db:
        totals = []
        for kind in ("USAGE_CHARGE", "USAGE_REVENUE"):
            page = WalletService().list_all_transactions(db, TransactionFilter(type=kind), 1, 100)
            totals.append(sum(abs(t.amount_cents) for t in page.data))
        return totals[0], totals[1]


def error_code(response: Response) -> str:
    return str(response.json()["error"]["code"])
