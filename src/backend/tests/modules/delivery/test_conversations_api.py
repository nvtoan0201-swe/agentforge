from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

from fastapi.testclient import TestClient

from app.modules.delivery import repository
from app.modules.delivery.models import VisitorConversation, VisitorMessage
from app.modules.proposals.service import ProjectService
from app.shared.db import session_scope


def test_conversations_and_message_contract(
    client: TestClient,
    approved: UUID,
    auth_headers: Callable[..., dict[str, str]],
    submit_project: Callable[[], UUID],
) -> None:
    now = datetime.now(UTC)
    with session_scope() as db:
        deployment = repository.get_deployment_by_project(db, approved)
        assert deployment
        recent = VisitorConversation(
            deployment_id=deployment.id,
            channel="LINK",
            token_hash="recent",
            handoff_requested=True,
            last_message_at=now,
        )
        older = VisitorConversation(
            deployment_id=deployment.id,
            channel="LINK",
            token_hash="older",
            last_message_at=now - timedelta(days=1),
        )
        db.add_all([older, recent])
        db.flush()
        cid = recent.id
        citation = {
            "documentId": str(uuid4()),
            "fileName": "guide.txt",
            "chunkIndex": 1,
            "excerpt": "Contact our team.",
        }
        actions = [{"actionKey": "contact", "ok": True}]
        answer = VisitorMessage(
            conversation_id=cid,
            role="AGENT",
            content="Contact us.",
            handoff=True,
            citations=[citation],
            actions=actions,
            created_at=now,
        )
        db.add_all(
            [
                answer,
                VisitorMessage(
                    conversation_id=cid,
                    role="USER",
                    content="Help",
                    created_at=now - timedelta(seconds=1),
                ),
            ]
        )
        db.flush()
        mid = answer.id
    path = f"/api/v1/projects/{approved}/deployment/conversations"
    headers = auth_headers()
    result = client.get(path, headers=headers).json()
    assert result["meta"]["pageSize"] == 20 and result["data"][0]["id"] == str(cid)
    filtered = client.get(path, params={"handoffRequested": True}, headers=headers).json()
    assert len(filtered["data"]) == 1 and filtered["meta"]["totalItems"] == 1
    assert client.get(path, params={"pageSize": 101}, headers=headers).status_code == 400
    assert client.get(path, headers=auth_headers("BUILDER")).status_code == 404
    assert client.get(path + f"/{uuid4()}/messages", headers=headers).status_code == 404
    other_project = submit_project()
    with session_scope() as db:
        ProjectService().approve(db, other_project)
    other_path = f"/api/v1/projects/{other_project}/deployment/conversations"
    assert client.get(other_path, headers=headers).json()["data"] == []
    foreign = client.get(f"{other_path}/{cid}/messages", headers=headers)
    assert foreign.status_code == 404 and foreign.json()["error"]["code"] == "NOT_FOUND"
    messages = client.get(path + f"/{cid}/messages", headers=headers).json()["data"]
    assert [m["role"] for m in messages] == ["USER", "AGENT"]
    assert messages[1]["citations"] == [citation] and messages[1]["handoff"]
    assert "actions" not in messages[1]
    with session_scope() as db:
        stored = db.get(VisitorMessage, mid)
        assert stored and stored.actions == actions
