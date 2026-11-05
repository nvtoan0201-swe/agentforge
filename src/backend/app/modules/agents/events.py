"""Domain event handlers of `agents` (modules.md, Section 6).

Both handlers run synchronously inside the publisher's transaction: they lock the latest version,
check that it is in the source state of the project transition, and change only its `status`.
Raising rolls back the whole project transition.
"""

from uuid import UUID

from sqlalchemy.orm import Session

from app.modules.agents import errors, repository
from app.modules.agents.models import AgentVersion
from app.shared.events import ProjectApproved, ProjectChangesRequested, subscribe

SUBMITTED = "SUBMITTED"
CHANGES_REQUESTED = "CHANGES_REQUESTED"
APPROVED = "APPROVED"


def mark_changes_requested(db: Session, event: ProjectChangesRequested) -> None:
    """Project SUBMITTED -> REVISION_REQUESTED: the latest version becomes CHANGES_REQUESTED."""
    version = _lock_latest_version(db, event.project_id)
    if version.status != SUBMITTED:
        raise errors.project_invalid_state("The latest agent version is not waiting for review.")
    version.status = CHANGES_REQUESTED
    repository.save(db)


def mark_approved(db: Session, event: ProjectApproved) -> None:
    """Project approved, or a disputed REVISION_REQUESTED project released by an administrator
    (state-machines.md, Section 5): the latest version becomes APPROVED."""
    version = _lock_latest_version(db, event.project_id)
    if version.status not in (SUBMITTED, CHANGES_REQUESTED):
        raise errors.project_invalid_state("The latest agent version cannot be approved.")
    version.status = APPROVED
    repository.save(db)


def _lock_latest_version(db: Session, project_id: UUID) -> AgentVersion:
    agent = repository.get_agent(db, project_id, for_update=True)
    version = (
        repository.get_version(db, agent.id, agent.latest_version_no, for_update=True)
        if agent is not None and agent.latest_version_no > 0
        else None
    )
    if version is None:
        raise errors.no_version()
    return version


def register_handlers() -> None:
    """Called once by `app.main` at start-up."""
    subscribe(ProjectChangesRequested, mark_changes_requested)
    subscribe(ProjectApproved, mark_approved)
