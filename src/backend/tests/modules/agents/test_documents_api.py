"""API tests for project documents: upload, background processing, limits and soft delete."""

from collections.abc import Callable
from typing import Any
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app.main import create_app
from app.modules.accounts.service import STUB_CLIENT_ID, STUB_CLIENT_OTHER_ID
from app.modules.agents import document_service
from app.modules.agents.models import Agent, Document, DocumentChunk
from app.shared.auth import create_access_token
from app.shared.config import get_settings
from app.shared.db import session_scope
from app.shared.storage import get_storage
from tests.modules.agents.helpers import config, create_document, minimal_pdf, skill

AuthHeaders = Callable[..., dict[str, str]]


def _documents(project_id: UUID) -> str:
    return f"/api/v1/projects/{project_id}/documents"


def _upload(
    client: TestClient,
    headers: dict[str, str],
    project_id: UUID,
    name: str = "opening-hours.txt",
    content: bytes = b"Sunrise Clinic is open 8:00-17:00, Monday to Saturday.",
) -> Any:
    return client.post(_documents(project_id), files={"file": (name, content)}, headers=headers)


def _stored(document_id: str) -> Document:
    with session_scope() as session:
        row = session.get(Document, UUID(document_id))
        assert row is not None
        return row


def _chunk_count(document_id: str) -> int:
    with session_scope() as session:
        statement = select(func.count()).where(DocumentChunk.document_id == UUID(document_id))
        return session.scalar(statement) or 0


def test_upload_is_processed_in_the_background(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID
) -> None:
    response = _upload(client, auth_headers("CLIENT"), project_id, "../Giờ mở cửa.txt")

    assert response.status_code == 201, response.text
    data = response.json()["data"]
    assert (data["fileName"], data["contentType"]) == ("Giờ mở cửa.txt", "text/plain")
    assert data["status"] == "PROCESSING"
    assert data["uploadedBy"]["id"] == str(STUB_CLIENT_ID)
    stored = _stored(data["id"])
    assert stored.status == "READY"
    assert len(stored.sha256) == 64
    assert stored.storage_key.startswith(f"projects/{project_id}/")
    assert _chunk_count(data["id"]) == 1
    listed = client.get(_documents(project_id), headers=auth_headers("BUILDER")).json()["data"]
    assert [(d["id"], d["status"]) for d in listed] == [(data["id"], "READY")]


def test_pdf_upload_becomes_ready(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID
) -> None:
    response = _upload(
        client, auth_headers("BUILDER"), project_id, "hours.pdf", minimal_pdf("Open 8 to 5")
    )

    assert _stored(response.json()["data"]["id"]).status == "READY"


@pytest.mark.parametrize(
    ("name", "content"),
    [("broken.pdf", b"%PDF-1.4 not really"), ("broken.docx", b"not a zip"), ("empty.md", b" ")],
)
def test_unreadable_upload_becomes_failed(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID, name: str, content: bytes
) -> None:
    response = _upload(client, auth_headers("BUILDER"), project_id, name, content)

    assert response.status_code == 201
    assert _stored(response.json()["data"]["id"]).status == "FAILED"
    assert _chunk_count(response.json()["data"]["id"]) == 0


def test_embedding_failure_marks_the_document_failed(
    client: TestClient,
    auth_headers: AuthHeaders,
    project_id: UUID,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class BrokenEmbedder:
        def embed(self, texts: list[str]) -> list[list[float]]:
            raise RuntimeError("model not available")

    monkeypatch.setattr(document_service, "get_embedder", BrokenEmbedder)

    response = _upload(client, auth_headers("BUILDER"), project_id)

    assert _stored(response.json()["data"]["id"]).status == "FAILED"


def test_unsupported_type_is_rejected(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID
) -> None:
    response = _upload(client, auth_headers("BUILDER"), project_id, "virus.exe")

    assert response.status_code == 415
    assert response.json()["error"]["code"] == "UNSUPPORTED_FILE_TYPE"


def test_file_larger_than_the_limit_is_rejected(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID, monkeypatch: pytest.MonkeyPatch
) -> None:
    one_mb = get_settings().model_copy(update={"max_upload_mb": 1})
    monkeypatch.setattr(document_service, "get_settings", lambda: one_mb)

    exact = _upload(client, auth_headers("BUILDER"), project_id, "a.txt", b"a" * 1024 * 1024)
    over = _upload(client, auth_headers("BUILDER"), project_id, "b.txt", b"a" * (1024 * 1024 + 1))

    assert exact.status_code == 201
    assert over.status_code == 413
    assert over.json()["error"]["code"] == "FILE_TOO_LARGE"


def test_a_project_has_at_most_20_documents(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID
) -> None:
    for _ in range(19):
        create_document(project_id=project_id)
    create_document(project_id=project_id, deleted=True)  # deleted documents do not count

    twentieth = _upload(client, auth_headers("BUILDER"), project_id)
    twenty_first = _upload(client, auth_headers("BUILDER"), project_id)

    assert twentieth.status_code == 201
    assert twenty_first.status_code == 409
    assert twenty_first.json()["error"]["code"] == "AGENT_DOCUMENT_LIMIT"


def test_admins_and_outsiders_cannot_use_project_documents(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID
) -> None:
    admin = _upload(client, auth_headers("ADMIN"), project_id)
    outsider_token = create_access_token(STUB_CLIENT_OTHER_ID, "CLIENT").token
    outsider = client.get(
        _documents(project_id), headers={"Authorization": f"Bearer {outsider_token}"}
    )

    assert admin.status_code == 403
    assert outsider.status_code == 404


def test_builder_soft_deletes_a_document_and_it_leaves_the_draft(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID
) -> None:
    kept = create_document(project_id=project_id)
    removed = create_document(project_id=project_id)
    draft = config(
        documentIds=[str(kept.id), str(removed.id)],
        skills=[skill(documentIds=[str(removed.id)])],
    )
    client.put(
        f"/api/v1/projects/{project_id}/agent/draft",
        json={"config": draft},
        headers=auth_headers("BUILDER"),
    )

    response = client.delete(
        f"{_documents(project_id)}/{removed.id}", headers=auth_headers("BUILDER")
    )

    assert response.status_code == 204
    assert _stored(str(removed.id)).deleted_at is not None
    assert get_storage().exists(removed.storage_key)  # submitted versions keep the file
    with session_scope() as session:
        agent = session.scalar(select(Agent).where(Agent.project_id == project_id))
        assert agent is not None
        assert agent.draft_config["documentIds"] == [str(kept.id)]
        assert agent.draft_config["skills"][0]["documentIds"] == []
    listed = client.get(_documents(project_id), headers=auth_headers("CLIENT")).json()["data"]
    assert [d["id"] for d in listed] == [str(kept.id)]
    again = client.delete(f"{_documents(project_id)}/{removed.id}", headers=auth_headers("BUILDER"))
    assert again.status_code == 404


def test_client_deletes_only_own_uploads(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID
) -> None:
    builders = create_document(project_id=project_id)
    own = create_document(project_id=project_id, uploaded_by=STUB_CLIENT_ID)

    forbidden = client.delete(
        f"{_documents(project_id)}/{builders.id}", headers=auth_headers("CLIENT")
    )
    allowed = client.delete(f"{_documents(project_id)}/{own.id}", headers=auth_headers("CLIENT"))

    assert forbidden.status_code == 404
    assert allowed.status_code == 204
    assert _stored(str(builders.id)).deleted_at is None


def test_documents_of_another_project_cannot_be_deleted(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID
) -> None:
    other = create_document(project_id=uuid4())

    response = client.delete(
        f"{_documents(project_id)}/{other.id}", headers=auth_headers("BUILDER")
    )

    assert response.status_code == 404


@pytest.mark.parametrize("status", ["APPROVED", "CANCELLED"])
def test_documents_cannot_change_after_the_project_closes(
    client: TestClient,
    auth_headers: AuthHeaders,
    project_id: UUID,
    set_project_status: Callable[[str], None],
    status: str,
) -> None:
    existing = create_document(project_id=project_id)
    set_project_status(status)

    upload = _upload(client, auth_headers("BUILDER"), project_id)
    delete = client.delete(
        f"{_documents(project_id)}/{existing.id}", headers=auth_headers("BUILDER")
    )

    assert upload.status_code == 409
    assert upload.json()["error"]["code"] == "PROJECT_INVALID_STATE"
    assert delete.status_code == 409
    assert _stored(str(existing.id)).deleted_at is None


def test_start_up_resumes_documents_left_processing(
    client: TestClient, auth_headers: AuthHeaders, project_id: UUID
) -> None:
    left = create_document(project_id=project_id, status="PROCESSING")
    ready = create_document(project_id=project_id)

    left_ids = document_service.documents_left_processing()
    document_service.resume_processing(left_ids)

    assert left_ids == [left.id]
    assert _stored(str(left.id)).status == "READY"
    assert _chunk_count(str(left.id)) == 1
    assert _chunk_count(str(ready.id)) == 1


def test_the_app_resumes_left_documents_after_it_starts(
    migrated_database: None, project_id: UUID
) -> None:
    left = create_document(project_id=project_id, status="PROCESSING")

    with TestClient(create_app()):
        pass  # leaving the block waits for the start-up work to finish

    assert _stored(str(left.id)).status == "READY"


def test_a_document_being_processed_is_not_processed_twice(project_id: UUID) -> None:
    left = create_document(project_id=project_id, status="PROCESSING")

    with session_scope() as other_worker:
        assert other_worker.scalar(select(Document).where(Document.id == left.id).with_for_update())
        document_service.process_document(left.id)  # skipped: the row is locked elsewhere
        assert _chunk_count(str(left.id)) == 0

    document_service.process_document(left.id)
    assert _stored(str(left.id)).status == "READY"
