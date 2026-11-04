"""API tests for templates, the agent draft and version submission.

Test cases: docs/test/006-agents-tests.md.
"""

from collections.abc import Callable
from typing import Any
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app.modules.accounts.service import STUB_CLIENT_OTHER_ID, STUB_PENDING_BUILDER_ID
from app.modules.agents.models import Agent, AgentVersion
from app.modules.proposals.service import ProjectService
from app.shared.auth import create_access_token
from app.shared.db import session_scope
from app.shared.errors import AppError
from app.shared.events import AgentVersionSubmitted, clear_subscribers, subscribe
from tests.modules.agents.helpers import config, create_document, skill

AuthHeaders = Callable[..., dict[str, str]]


def _headers(user_id: UUID, role: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {create_access_token(user_id, role).token}"}  # type: ignore[arg-type]


def _agent(project_id: UUID) -> str:
    return f"/api/v1/projects/{project_id}/agent"


def _create_template(
    client: TestClient, auth_headers: AuthHeaders, name: str = "FAQ Assistant", **data: Any
) -> dict[str, Any]:
    body = {"name": name, "description": "Answers FAQs.", "config": config(), **data}
    response = client.post("/api/v1/templates", json=body, headers=auth_headers("ADMIN"))
    assert response.status_code == 201, response.text
    result: dict[str, Any] = response.json()["data"]
    return result


def _save(client: TestClient, auth_headers: AuthHeaders, project_id: UUID, body: Any) -> Any:
    return client.put(f"{_agent(project_id)}/draft", json=body, headers=auth_headers("BUILDER"))


def _count(model: type) -> int:
    with session_scope() as session:
        return session.scalar(select(func.count()).select_from(model)) or 0


# ------------------------------------------------------------------ templates


def test_admin_manages_templates_and_builders_see_only_active_ones(
    client: TestClient, auth_headers: AuthHeaders
) -> None:
    active = _create_template(client, auth_headers, "FAQ Assistant")
    hidden = _create_template(client, auth_headers, "Old template")
    patched = client.patch(
        f"/api/v1/templates/{hidden['id']}",
        json={"isActive": False, "description": "Retired."},
        headers=auth_headers("ADMIN"),
    )
    assert patched.status_code == 200, patched.text
    assert patched.json()["data"]["isActive"] is False

    builder_list = client.get(
        "/api/v1/templates?includeInactive=true", headers=auth_headers("BUILDER")
    )
    admin_list = client.get("/api/v1/templates?includeInactive=true", headers=auth_headers("ADMIN"))
    hidden_for_builder = client.get(
        f"/api/v1/templates/{hidden['id']}", headers=auth_headers("BUILDER")
    )

    assert [t["id"] for t in builder_list.json()["data"]] == [active["id"]]
    assert {t["id"] for t in admin_list.json()["data"]} == {active["id"], hidden["id"]}
    assert hidden_for_builder.status_code == 404


@pytest.mark.parametrize(
    ("role", "user_id", "code"),
    [("CLIENT", None, "FORBIDDEN"), ("BUILDER", STUB_PENDING_BUILDER_ID, "BUILDER_NOT_APPROVED")],
)
def test_clients_and_pending_builders_cannot_list_templates(
    client: TestClient, auth_headers: AuthHeaders, role: str, user_id: UUID | None, code: str
) -> None:
    headers = auth_headers(role) if user_id is None else _headers(user_id, role)

    response = client.get("/api/v1/templates", headers=headers)

    assert response.status_code == 403
    assert response.json()["error"]["code"] == code


def test_template_names_are_unique(client: TestClient, auth_headers: AuthHeaders) -> None:
    _create_template(client, auth_headers, "FAQ Assistant")
    other = _create_template(client, auth_headers, "Support")

    duplicate = client.post(
        "/api/v1/templates",
        json={"name": "faq assistant", "config": config()},
        headers=auth_headers("ADMIN"),
    )
    rename = client.patch(
        f"/api/v1/templates/{other['id']}",
        json={"name": "FAQ Assistant"},
        headers=auth_headers("ADMIN"),
    )

    for response in (duplicate, rename):
        assert response.status_code == 409
        assert response.json()["error"]["code"] == "TEMPLATE_NAME_TAKEN"


def test_template_config_is_validated_and_has_no_documents(
    client: TestClient, auth_headers: AuthHeaders
) -> None:
    bad_url = config(apiActions=[{**config()["apiActions"][0], "url": "http://x.com"}])
    with_document = config(documentIds=[str(uuid4())])

    responses = [
        client.post(
            "/api/v1/templates",
            json={"name": f"T{i}", "config": data},
            headers=auth_headers("ADMIN"),
        )
        for i, data in enumerate((bad_url, with_document))
    ]

    assert [r.json()["error"]["code"] for r in responses] == ["AGENT_CONFIG_INVALID"] * 2
    assert responses[0].json()["error"]["details"][0]["field"] == "config.apiActions[0].url"
    assert responses[1].json()["error"]["details"][0]["field"] == "config.documentIds[0]"


def test_only_admins_create_templates(client: TestClient, auth_headers: AuthHeaders) -> None:
    response = client.post(
        "/api/v1/templates",
        json={"name": "Mine", "config": config()},
        headers=auth_headers("BUILDER"),
    )

    assert response.status_code == 403


# ------------------------------------------------------------------ workspace


def test_first_open_creates_one_empty_agent(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID
) -> None:
    first = client.get(_agent(project_id), headers=auth_headers("BUILDER"))
    second = client.get(_agent(project_id), headers=auth_headers("CLIENT"))
    admin = client.get(_agent(project_id), headers=auth_headers("ADMIN"))

    assert first.status_code == 200, first.text
    data = first.json()["data"]
    assert data["draftConfig"]["name"] == "Untitled agent"
    assert data["draftConfig"]["instructions"] == ""
    assert (data["latestVersionNo"], data["versions"], data["templateId"]) == (0, [], None)
    assert second.json()["data"]["draftConfig"] is None
    assert admin.status_code == 200
    assert _count(Agent) == 1


def test_non_members_cannot_see_the_agent(client: TestClient, project_id: UUID) -> None:
    response = client.get(_agent(project_id), headers=_headers(STUB_CLIENT_OTHER_ID, "CLIENT"))

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


def test_builder_saves_a_draft(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID
) -> None:
    document = create_document(project_id=project_id)
    draft = config(documentIds=[str(document.id)], skills=[skill()])

    response = _save(client, auth_headers, project_id, {"config": draft})

    assert response.status_code == 200, response.text
    assert response.json()["data"]["draftConfig"] == draft


def test_invalid_draft_points_at_the_field(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID
) -> None:
    response = _save(
        client, auth_headers, project_id, {"config": config(skills=[skill(), skill()])}
    )

    assert response.status_code == 400
    error = response.json()["error"]
    assert error["code"] == "AGENT_CONFIG_INVALID"
    assert error["details"][0]["field"] == "config.skills"


@pytest.mark.parametrize("owner", ["unknown", "other-project", "deleted"])
def test_draft_can_reference_only_live_documents_of_the_project(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID, owner: str
) -> None:
    if owner == "unknown":
        document_id = uuid4()
    else:
        other = uuid4() if owner == "other-project" else project_id
        document_id = create_document(project_id=other, deleted=owner == "deleted").id

    response = _save(
        client,
        auth_headers,
        project_id,
        {"config": config(skills=[skill(documentIds=[str(document_id)])])},
    )

    assert response.status_code == 400
    assert response.json()["error"]["details"][0]["field"] == "config.skills[0].documentIds[0]"


def test_client_cannot_edit_the_draft(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID
) -> None:
    response = client.put(
        f"{_agent(project_id)}/draft", json={"config": config()}, headers=auth_headers("CLIENT")
    )

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "FORBIDDEN"


def test_builder_starts_from_an_active_template(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID
) -> None:
    template = _create_template(client, auth_headers)
    inactive = _create_template(
        client,
        auth_headers,
        "Retired",
    )
    client.patch(
        f"/api/v1/templates/{inactive['id']}",
        json={"isActive": False},
        headers=auth_headers("ADMIN"),
    )

    started = _save(client, auth_headers, project_id, {"templateId": template["id"]})
    hidden = _save(client, auth_headers, project_id, {"templateId": inactive["id"]})
    both = _save(
        client, auth_headers, project_id, {"templateId": template["id"], "config": config()}
    )

    assert started.status_code == 200, started.text
    assert started.json()["data"]["templateId"] == template["id"]
    assert started.json()["data"]["draftConfig"] == template["config"]
    assert hidden.status_code == 404
    assert both.status_code == 400
    assert both.json()["error"]["code"] == "VALIDATION_FAILED"


@pytest.mark.parametrize("status", ["SUBMITTED", "APPROVED", "CANCELLED", "DISPUTED"])
def test_draft_is_locked_outside_in_progress_and_revision_requested(
    client: TestClient,
    auth_headers: AuthHeaders,
    project_id: UUID,
    set_project_status: Callable[[str], None],
    status: str,
) -> None:
    set_project_status(status)

    saved = _save(client, auth_headers, project_id, {"config": config()})
    submitted = client.post(f"{_agent(project_id)}/submit", headers=auth_headers("BUILDER"))

    for response in (saved, submitted):
        assert response.status_code == 409
        assert response.json()["error"]["code"] == "PROJECT_INVALID_STATE"
    assert _count(AgentVersion) == 0


# ------------------------------------------------------------------ submit and versions


def test_submit_creates_numbered_immutable_versions(
    client: TestClient,
    auth_headers: AuthHeaders,
    project_id: UUID,
    monkeypatch: pytest.MonkeyPatch,
    set_project_status: Callable[[str], None],
) -> None:
    marked: list[UUID] = []
    events: list[AgentVersionSubmitted] = []
    monkeypatch.setattr(ProjectService, "mark_submitted", lambda self, db, pid: marked.append(pid))
    subscribe(AgentVersionSubmitted, lambda db, event: events.append(event))
    try:
        _save(client, auth_headers, project_id, {"config": config(name="First")})
        first = client.post(f"{_agent(project_id)}/submit", headers=auth_headers("BUILDER"))
        set_project_status("REVISION_REQUESTED")
        _save(client, auth_headers, project_id, {"config": config(name="Second")})
        second = client.post(f"{_agent(project_id)}/submit", headers=auth_headers("BUILDER"))
    finally:
        clear_subscribers()

    assert first.status_code == 201, first.text
    assert (first.json()["data"]["versionNo"], first.json()["data"]["status"]) == (1, "SUBMITTED")
    assert second.json()["data"]["versionNo"] == 2
    assert marked == [project_id, project_id]
    assert [(e.project_id, e.version_no) for e in events] == [(project_id, 1), (project_id, 2)]

    version_one = client.get(f"{_agent(project_id)}/versions/1", headers=auth_headers("CLIENT"))
    workspace = client.get(_agent(project_id), headers=auth_headers("CLIENT")).json()["data"]
    assert version_one.json()["data"]["config"]["name"] == "First"
    assert workspace["latestVersionNo"] == 2
    assert [v["versionNo"] for v in workspace["versions"]] == [2, 1]


def test_submit_requires_instructions(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID
) -> None:
    _save(client, auth_headers, project_id, {"config": config(instructions="")})

    response = client.post(f"{_agent(project_id)}/submit", headers=auth_headers("BUILDER"))

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "AGENT_CONFIG_INVALID"
    assert response.json()["error"]["details"][0]["field"] == "config.instructions"


@pytest.mark.parametrize("status", ["PROCESSING", "FAILED"])
def test_submit_requires_ready_documents(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID, status: str
) -> None:
    document = create_document(project_id=project_id, status=status)
    _save(client, auth_headers, project_id, {"config": config(documentIds=[str(document.id)])})

    response = client.post(f"{_agent(project_id)}/submit", headers=auth_headers("BUILDER"))

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "AGENT_DOCUMENT_NOT_READY"
    assert _count(AgentVersion) == 0


def test_failed_mark_submitted_rolls_back_the_version(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID, monkeypatch: pytest.MonkeyPatch
) -> None:
    def refuse(self: ProjectService, db: object, pid: UUID) -> None:
        raise AppError("PROJECT_INVALID_STATE", status=409, message="Not allowed.")

    monkeypatch.setattr(ProjectService, "mark_submitted", refuse)
    _save(client, auth_headers, project_id, {"config": config()})

    response = client.post(f"{_agent(project_id)}/submit", headers=auth_headers("BUILDER"))

    assert response.status_code == 409
    assert _count(AgentVersion) == 0
    with session_scope() as session:
        agent = session.scalar(select(Agent).where(Agent.project_id == project_id))
        assert agent is not None and agent.latest_version_no == 0


def test_unknown_version_and_client_submit(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID
) -> None:
    missing = client.get(f"{_agent(project_id)}/versions/3", headers=auth_headers("CLIENT"))
    by_client = client.post(f"{_agent(project_id)}/submit", headers=auth_headers("CLIENT"))
    outsider = client.get(
        f"{_agent(project_id)}/versions/1", headers=_headers(STUB_CLIENT_OTHER_ID, "CLIENT")
    )

    assert missing.status_code == 404
    assert by_client.status_code == 403
    assert outsider.status_code == 404
