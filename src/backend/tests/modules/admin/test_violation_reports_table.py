"""The `violation_reports` table and its migration (007 tasks T008)."""

from collections.abc import Iterator
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.accounts.service import STUB_ADMIN_ID, STUB_CLIENT_ID
from app.modules.admin.models import ViolationReport
from app.shared.db import get_engine, session_scope
from tests.conftest import BACKEND_DIR
from tests.modules.proposals.helpers import selected_project

DESCRIPTION = "The builder has not replied for two weeks."


@pytest.fixture
def project_id(db: Session) -> Iterator[UUID]:
    yield selected_project()


def insert(project_id: UUID, **values: Any) -> None:
    fields: dict[str, Any] = {
        "project_id": project_id,
        "reporter_id": STUB_CLIENT_ID,
        "reason": "NON_DELIVERY",
        "description": DESCRIPTION,
        **values,
    }
    with session_scope() as session:
        session.add(ViolationReport(**fields))


def resolved_values(**values: Any) -> dict[str, Any]:
    return {
        "status": "RESOLVED",
        "resolution": "DISMISS",
        "resolution_note": "No violation found.",
        "resolved_by": STUB_ADMIN_ID,
        "resolved_at": datetime.now(UTC),
        **values,
    }


def test_migration_downgrades_and_upgrades(migrated_database: None) -> None:
    config = Config(str(BACKEND_DIR / "alembic.ini"))
    command.downgrade(config, "0009")
    try:
        assert "violation_reports" not in inspect(get_engine()).get_table_names()
    finally:
        command.upgrade(config, "head")
    assert "violation_reports" in inspect(get_engine()).get_table_names()


def test_second_open_report_for_a_project_is_rejected(project_id: UUID) -> None:
    insert(project_id)
    with pytest.raises(IntegrityError, match="uq_violation_reports_open_project"):
        insert(project_id)


def test_new_report_is_allowed_after_the_first_is_resolved(project_id: UUID) -> None:
    insert(project_id, **resolved_values())
    insert(project_id)


@pytest.mark.parametrize(
    ("values", "constraint"),
    [
        ({"reason": "SPAM"}, "ck_violation_reports_reason"),
        # An unknown status also breaks the open/resolved rule; either CHECK may report it.
        ({"status": "CLOSED"}, "ck_violation_reports_(status|resolved_fields)"),
        (resolved_values(resolution="PAY"), "ck_violation_reports_resolution"),
        ({"description": "Too short"}, "ck_violation_reports_description_length"),
        (resolved_values(resolution=None), "ck_violation_reports_resolved_fields"),
        (resolved_values(resolved_at=None), "ck_violation_reports_resolved_fields"),
        ({"resolution": "REFUND"}, "ck_violation_reports_resolved_fields"),
    ],
)
def test_check_constraints(project_id: UUID, values: dict[str, Any], constraint: str) -> None:
    with pytest.raises(IntegrityError, match=constraint):
        insert(project_id, **values)
