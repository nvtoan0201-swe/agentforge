from collections.abc import Callable
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from app.modules.proposals.service import ProjectService
from app.shared.db import session_scope
from tests.modules.proposals.helpers import selected_project


@pytest.fixture
def submit_project(
    client: TestClient, auth_headers: Callable[..., dict[str, str]]
) -> Callable[[], UUID]:
    headers = auth_headers("BUILDER")

    def submit() -> UUID:
        pid = selected_project()
        path = f"/api/v1/projects/{pid}/agent"
        saved = client.put(
            path + "/draft",
            headers=headers,
            json={
                "config": {"name": "Bakery", "instructions": "Answer from the bakery documents."}
            },
        )
        assert saved.status_code == 200, saved.text
        assert client.post(path + "/submit", headers=headers).status_code == 201
        return pid

    return submit


@pytest.fixture
def submitted(submit_project: Callable[[], UUID]) -> UUID:
    return submit_project()


@pytest.fixture
def approved(submitted: UUID) -> UUID:
    with session_scope() as db:
        ProjectService().approve(db, submitted)
    return submitted
