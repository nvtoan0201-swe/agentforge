"""Fixtures of the `admin` tests (007 tasks T007).

Tests under `tests/modules/admin` get the stub accounts of `tests/conftest.py` (admin, client 1,
builder 1, pending builder 3, blocked client, client 2), and all tables are emptied afterwards.
"""

from collections.abc import Callable, Iterator
from typing import Literal
from uuid import UUID

import pytest

from app.main import MODULES
from app.modules.accounts.models import User
from app.modules.accounts.service import STUB_ADMIN_ID
from app.modules.proposals.service import ProjectService
from app.shared.db import session_scope
from app.shared.events import clear_subscribers
from tests.modules.accounts.helpers import bearer_for

MemberRole = Literal["CLIENT", "BUILDER"]


def headers_for(user_id: UUID) -> dict[str, str]:
    with session_scope() as db:
        user = db.get(User, user_id)
        assert user is not None
        return bearer_for(user)


@pytest.fixture(autouse=True)
def isolated_subscribers() -> Iterator[None]:
    """Escrow release publishes events; start each test with only the application subscribers."""
    clear_subscribers()
    for _, events in MODULES:
        events.register_handlers()
    yield
    clear_subscribers()


@pytest.fixture
def admin_headers(migrated_database: None) -> dict[str, str]:
    return headers_for(STUB_ADMIN_ID)


@pytest.fixture
def member_headers(migrated_database: None) -> Callable[[UUID, MemberRole], dict[str, str]]:
    """`member_headers(project_id, "CLIENT")` signs in as that project's client or builder."""

    def build(project_id: UUID, role: MemberRole) -> dict[str, str]:
        with session_scope() as db:
            project = ProjectService().get_project(db, project_id)
        return headers_for(project.client_id if role == "CLIENT" else project.builder_id)

    return build
