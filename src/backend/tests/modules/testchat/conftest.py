"""Fixtures of the `testchat` tests (T009): a selected project whose builder submits versions
through the agents API, and the headers of the project's client, builder and an outsider."""

from collections.abc import Callable
from typing import Any
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from app.modules.accounts.service import STUB_CLIENT_OTHER_ID
from app.shared.auth import create_access_token
from tests.modules.proposals.helpers import selected_project

AuthHeaders = Callable[..., dict[str, str]]
SubmitVersion = Callable[..., None]


@pytest.fixture
def client_headers(auth_headers: AuthHeaders) -> dict[str, str]:
    return auth_headers("CLIENT")


@pytest.fixture
def builder_headers(auth_headers: AuthHeaders) -> dict[str, str]:
    return auth_headers("BUILDER")


@pytest.fixture
def outsider_headers(auth_headers: AuthHeaders) -> dict[str, str]:
    """Another client, who is not a member of the test projects."""
    return {"Authorization": f"Bearer {create_access_token(STUB_CLIENT_OTHER_ID, 'CLIENT').token}"}


@pytest.fixture
def submit_version(client: TestClient, builder_headers: dict[str, str]) -> SubmitVersion:
    """`submit_version(project_id, **config_fields)`: the builder saves the draft and submits."""

    def submit(project_id: UUID, **extra: Any) -> None:
        path = f"/api/v1/projects/{project_id}/agent"
        config = {"name": "Bakery", "instructions": "Answer from the bakery documents.", **extra}
        saved = client.put(path + "/draft", headers=builder_headers, json={"config": config})
        assert saved.status_code == 200, saved.text
        submitted = client.post(path + "/submit", headers=builder_headers)
        assert submitted.status_code == 201, submitted.text

    return submit


@pytest.fixture
def project() -> UUID:
    """A selected project (IN_PROGRESS, escrow HELD) with no version yet."""
    return selected_project()


@pytest.fixture
def submitted(project: UUID, submit_version: SubmitVersion) -> UUID:
    submit_version(project)
    return project
