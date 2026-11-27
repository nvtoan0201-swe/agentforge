"""Domain event handlers of `testchat` (modules.md, Section 6).

Both handlers run inside the publisher's transaction, which already holds the project lock, and
are idempotent: they only close sessions that are still OPEN. History stays readable.
"""

from sqlalchemy.orm import Session

from app.modules.testchat import repository
from app.shared.events import AgentVersionSubmitted, ProjectClosed, subscribe


def close_older_sessions(db: Session, event: AgentVersionSubmitted) -> None:
    """A newer version was submitted: sessions of every other version become read-only."""
    repository.close_open_sessions(db, event.project_id, except_version_id=event.version_id)


def close_all_sessions(db: Session, event: ProjectClosed) -> None:
    """The project was approved or cancelled: every session becomes read-only."""
    repository.close_open_sessions(db, event.project_id)


def register_handlers() -> None:
    """Called once by `app.main` at start-up."""
    subscribe(AgentVersionSubmitted, close_older_sessions)
    subscribe(ProjectClosed, close_all_sessions)
