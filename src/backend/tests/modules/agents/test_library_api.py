"""API tests for the personal skill library and importing skills into a draft."""

from collections.abc import Callable
from typing import Any
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.agents.library_service import SkillLibraryService
from app.modules.agents.models import Document, DocumentChunk
from app.shared.auth import CurrentUser
from app.shared.db import session_scope
from app.shared.errors import AppError
from app.shared.storage import get_storage
from tests.modules.agents.helpers import config, create_document, create_library_skill, skill

AuthHeaders = Callable[..., dict[str, str]]


def _save_draft(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID, draft: dict[str, Any]
) -> None:
    response = client.put(
        f"/api/v1/projects/{project_id}/agent/draft",
        json={"config": draft},
        headers=auth_headers("BUILDER"),
    )
    assert response.status_code == 200, response.text


def _save_skill(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID, **body: Any
) -> Any:
    return client.post(
        "/api/v1/skills",
        json={"projectId": str(project_id), "skillKey": "billing", **body},
        headers=auth_headers("BUILDER"),
    )


def _import(client: TestClient, auth_headers: AuthHeaders, project_id: UUID, skill_id: str) -> Any:
    return client.post(
        f"/api/v1/projects/{project_id}/agent/skills/import",
        json={"librarySkillId": skill_id},
        headers=auth_headers("BUILDER"),
    )


def _documents_of(**where: Any) -> list[Document]:
    with session_scope() as session:
        statement = select(Document).filter_by(**where)
        return list(session.scalars(statement))


def test_save_a_skill_with_copies_of_its_documents(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID
) -> None:
    source = create_document(project_id=project_id, texts=["Prices: $35 per cake."])
    _save_draft(
        client, auth_headers, project_id, config(skills=[skill(documentIds=[str(source.id)])])
    )

    response = _save_skill(client, auth_headers, project_id, name="Cake prices")

    assert response.status_code == 201, response.text
    data = response.json()["data"]
    assert (data["name"], data["whenToUse"]) == ("Cake prices", skill()["whenToUse"])
    [copy] = data["documents"]
    assert copy["id"] != str(source.id)
    assert data["skill"]["documentIds"] == [copy["id"]]
    [stored] = _documents_of(id=UUID(copy["id"]))
    assert (stored.project_id, stored.status) == (None, "READY")
    assert stored.library_skill_id == UUID(data["id"])
    assert get_storage().read(stored.storage_key) == get_storage().read(source.storage_key)
    with session_scope() as session:
        chunks = session.scalars(
            select(DocumentChunk.content).where(DocumentChunk.document_id == stored.id)
        ).all()
    assert chunks == ["Prices: $35 per cake."]

    listed = client.get("/api/v1/skills", headers=auth_headers("BUILDER")).json()["data"]
    fetched = client.get(f"/api/v1/skills/{data['id']}", headers=auth_headers("BUILDER"))
    assert [s["id"] for s in listed] == [data["id"]]
    assert fetched.json()["data"] == data


def test_skill_names_are_unique_per_builder(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID
) -> None:
    _save_draft(client, auth_headers, project_id, config(skills=[skill()]))
    _save_skill(client, auth_headers, project_id)

    duplicate = _save_skill(client, auth_headers, project_id, name="BILLING QUESTIONS")

    assert duplicate.status_code == 409
    assert duplicate.json()["error"]["code"] == "SKILL_NAME_TAKEN"


def test_save_needs_an_existing_skill_with_ready_documents(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID
) -> None:
    processing = create_document(project_id=project_id, status="PROCESSING")
    _save_draft(
        client, auth_headers, project_id, config(skills=[skill(documentIds=[str(processing.id)])])
    )

    unknown = _save_skill(client, auth_headers, project_id, skillKey="other")
    not_ready = _save_skill(client, auth_headers, project_id)

    assert unknown.status_code == 404
    assert not_ready.status_code == 409
    assert not_ready.json()["error"]["code"] == "AGENT_DOCUMENT_NOT_READY"


def test_import_copies_the_skill_and_its_documents_into_the_draft(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID
) -> None:
    library_skill = create_library_skill(key="billing")
    library_document = create_document(library_skill_id=library_skill.id)
    with session_scope() as session:
        row = session.merge(library_skill)
        row.config = {**row.config, "documentIds": [str(library_document.id)]}

    response = _import(client, auth_headers, project_id, str(library_skill.id))

    assert response.status_code == 200, response.text
    [imported] = response.json()["data"]["draftConfig"]["skills"]
    [copy] = _documents_of(project_id=project_id)
    assert imported["key"] == "billing"
    assert imported["documentIds"] == [str(copy.id)]
    assert copy.library_skill_id is None

    deleted = client.delete(f"/api/v1/skills/{library_skill.id}", headers=auth_headers("BUILDER"))
    assert deleted.status_code == 204
    assert _documents_of(library_skill_id=library_skill.id) == []
    assert not get_storage().exists(library_document.storage_key)
    assert [d.id for d in _documents_of(project_id=project_id)] == [copy.id]  # the copy stays
    assert get_storage().exists(copy.storage_key)


def test_import_rejects_a_duplicate_key_or_too_many_skills(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID
) -> None:
    library_skill = create_library_skill(key="billing")
    _save_draft(client, auth_headers, project_id, config(skills=[skill("billing")]))
    duplicate = _import(client, auth_headers, project_id, str(library_skill.id))

    other = create_library_skill(key="extra", name="Extra")
    _save_draft(
        client, auth_headers, project_id, config(skills=[skill(f"s{i}") for i in range(10)])
    )
    too_many = _import(client, auth_headers, project_id, str(other.id))

    for response in (duplicate, too_many):
        assert response.status_code == 400
        assert response.json()["error"]["code"] == "AGENT_CONFIG_INVALID"
        assert response.json()["error"]["details"][0]["field"] == "config.skills"


def test_import_respects_the_document_limit(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID
) -> None:
    for _ in range(19):
        create_document(project_id=project_id)
    library_skill = create_library_skill()
    create_document(library_skill_id=library_skill.id)
    create_document(library_skill_id=library_skill.id)

    response = _import(client, auth_headers, project_id, str(library_skill.id))

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "AGENT_DOCUMENT_LIMIT"
    assert len(_documents_of(project_id=project_id)) == 19


def test_import_unknown_skill_returns_not_found(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID
) -> None:
    assert _import(client, auth_headers, project_id, str(uuid4())).status_code == 404


def test_another_builders_skill_is_not_found(db: Session) -> None:
    library_skill = create_library_skill()
    stranger = CurrentUser(id=uuid4(), role="BUILDER")

    for call in (
        lambda: SkillLibraryService().get_skill(db, stranger, library_skill.id),
        lambda: SkillLibraryService().delete_skill(db, stranger, library_skill.id),
    ):
        with pytest.raises(AppError) as error:
            call()
        assert error.value.code == "NOT_FOUND"
    assert SkillLibraryService().list_skills(db, stranger) == []


def test_clients_cannot_use_the_library(client: TestClient, auth_headers: AuthHeaders) -> None:
    assert client.get("/api/v1/skills", headers=auth_headers("CLIENT")).status_code == 403
