"""`ProjectChangesRequested` and `ProjectApproved` handlers (modules.md, Section 6)."""

from datetime import UTC, datetime
from uuid import UUID, uuid4

import pytest
from sqlalchemy.orm import Session

from app.modules.accounts.service import STUB_BUILDER_ID, STUB_CLIENT_ID
from app.modules.agents.events import register_handlers
from app.modules.agents.models import Agent, AgentVersion
from app.shared.errors import AppError
from app.shared.events import (
    ProjectApproved,
    ProjectChangesRequested,
    clear_subscribers,
    publish,
)
from tests.modules.agents.helpers import config


@pytest.fixture(autouse=True)
def _handlers() -> object:
    clear_subscribers()
    register_handlers()
    yield
    clear_subscribers()


def _agent_with_versions(db: Session, *statuses: str) -> tuple[UUID, list[AgentVersion]]:
    project_id = uuid4()
    agent = Agent(project_id=project_id, draft_config=config(), latest_version_no=len(statuses))
    db.add(agent)
    db.flush()
    versions = [
        AgentVersion(
            agent_id=agent.id,
            version_no=number,
            config=config(),
            status=status,
            submitted_at=datetime.now(UTC),
        )
        for number, status in enumerate(statuses, start=1)
    ]
    db.add_all(versions)
    db.flush()
    return project_id, versions


def _approved(project_id: UUID) -> ProjectApproved:
    return ProjectApproved(project_id, STUB_CLIENT_ID, STUB_BUILDER_ID)


def test_changes_requested_marks_only_the_latest_version(db: Session) -> None:
    project_id, (first, second) = _agent_with_versions(db, "CHANGES_REQUESTED", "SUBMITTED")

    publish(db, ProjectChangesRequested(project_id, revision_count=2))

    assert (first.status, second.status) == ("CHANGES_REQUESTED", "CHANGES_REQUESTED")


@pytest.mark.parametrize("status", ["SUBMITTED", "CHANGES_REQUESTED"])
def test_approval_marks_the_latest_version_approved(db: Session, status: str) -> None:
    project_id, (version,) = _agent_with_versions(db, status)

    publish(db, _approved(project_id))

    assert version.status == "APPROVED"


@pytest.mark.parametrize(
    ("status", "event"),
    [("CHANGES_REQUESTED", "changes"), ("APPROVED", "changes"), ("APPROVED", "approved")],
)
def test_a_version_in_the_wrong_state_rolls_the_transition_back(
    db: Session, status: str, event: str
) -> None:
    project_id, (version,) = _agent_with_versions(db, status)
    message = (
        ProjectChangesRequested(project_id, 1) if event == "changes" else _approved(project_id)
    )

    with pytest.raises(AppError) as error:
        publish(db, message)

    assert error.value.code == "PROJECT_INVALID_STATE"
    assert version.status == status


def test_a_project_without_a_version_cannot_change_state(db: Session) -> None:
    with pytest.raises(AppError) as error:
        publish(db, _approved(uuid4()))

    assert error.value.code == "AGENT_NO_VERSION"
