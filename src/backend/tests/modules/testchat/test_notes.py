"""T007: project notes, oldest first, written by members and read by administrators
(User Story 6)."""

from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from app.modules.accounts.service import STUB_BUILDER_ID, STUB_CLIENT_ID
from tests.modules.testchat.conftest import AuthHeaders
from tests.modules.testchat.helpers import base, error_code

Headers = dict[str, str]


def _add(client: TestClient, project_id: UUID, headers: Headers, content: str) -> None:
    response = client.post(f"{base(project_id)}/notes", headers=headers, json={"content": content})
    assert response.status_code == 201, response.text


def test_members_add_notes_that_are_listed_oldest_first_with_their_author(
    client: TestClient,
    project: UUID,
    client_headers: Headers,
    builder_headers: Headers,
) -> None:
    response = client.post(
        f"{base(project)}/notes", headers=client_headers, json={"content": "Please use my FAQ."}
    )
    assert response.status_code == 201, response.text
    created = response.json()["data"]
    assert created["author"] == {
        "id": str(STUB_CLIENT_ID),
        "displayName": "Client One",
        "role": "CLIENT",
    }
    _add(client, project, builder_headers, "I will start tomorrow.")

    listed = client.get(f"{base(project)}/notes", headers=builder_headers).json()

    assert [(n["content"], n["author"]["id"]) for n in listed["data"]] == [
        ("Please use my FAQ.", str(STUB_CLIENT_ID)),
        ("I will start tomorrow.", str(STUB_BUILDER_ID)),
    ]
    assert listed["data"][0] == created
    assert listed["meta"] == {"page": 1, "pageSize": 20, "totalItems": 2, "totalPages": 1}


def test_notes_stay_oldest_first_across_pages(
    client: TestClient, project: UUID, client_headers: Headers
) -> None:
    for number in range(1, 4):
        _add(client, project, client_headers, f"Note {number}")

    pages = [
        client.get(
            f"{base(project)}/notes", headers=client_headers, params={"page": page, "pageSize": 2}
        ).json()
        for page in (1, 2)
    ]

    assert [[n["content"] for n in page["data"]] for page in pages] == [
        ["Note 1", "Note 2"],
        ["Note 3"],
    ]
    assert pages[1]["meta"] == {"page": 2, "pageSize": 2, "totalItems": 3, "totalPages": 2}


def test_an_empty_note_history_is_valid(
    client: TestClient, project: UUID, client_headers: Headers
) -> None:
    listed = client.get(f"{base(project)}/notes", headers=client_headers).json()

    assert (listed["data"], listed["meta"]["totalItems"]) == ([], 0)


def test_administrators_read_notes_but_cannot_add_them(
    client: TestClient,
    project: UUID,
    client_headers: Headers,
    auth_headers: AuthHeaders,
) -> None:
    admin = auth_headers("ADMIN")
    _add(client, project, client_headers, "Please use my FAQ.")

    read = client.get(f"{base(project)}/notes", headers=admin)
    written = client.post(f"{base(project)}/notes", headers=admin, json={"content": "Hello."})

    assert [n["content"] for n in read.json()["data"]] == ["Please use my FAQ."]
    assert (written.status_code, error_code(written)) == (403, "FORBIDDEN")


def test_outsiders_cannot_read_or_add_notes(
    client: TestClient, project: UUID, outsider_headers: Headers
) -> None:
    read = client.get(f"{base(project)}/notes", headers=outsider_headers)
    written = client.post(
        f"{base(project)}/notes", headers=outsider_headers, json={"content": "Hello."}
    )

    assert (read.status_code, error_code(read)) == (404, "NOT_FOUND")
    assert (written.status_code, error_code(written)) == (404, "NOT_FOUND")


@pytest.mark.parametrize("content", ["", "x" * 2001])
def test_a_blank_or_overlong_note_is_rejected(
    client: TestClient, project: UUID, client_headers: Headers, content: str
) -> None:
    response = client.post(
        f"{base(project)}/notes", headers=client_headers, json={"content": content}
    )

    assert (response.status_code, error_code(response)) == (400, "VALIDATION_FAILED")


def test_notes_have_no_edit_or_delete_operation(
    client: TestClient, project: UUID, client_headers: Headers
) -> None:
    _add(client, project, client_headers, "Please use my FAQ.")
    note_id = client.get(f"{base(project)}/notes", headers=client_headers).json()["data"][0]["id"]
    path = f"{base(project)}/notes/{note_id}"

    edited = client.patch(path, headers=client_headers, json={"content": "Changed."})
    deleted = client.delete(path, headers=client_headers)

    assert {edited.status_code, deleted.status_code} <= {404, 405}
    listed = client.get(f"{base(project)}/notes", headers=client_headers).json()["data"]
    assert [n["content"] for n in listed] == ["Please use my FAQ."]
