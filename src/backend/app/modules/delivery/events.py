import secrets

from sqlalchemy.orm import Session

from app.modules.agents.service import AgentService
from app.modules.delivery import repository
from app.shared.config import get_settings
from app.shared.events import ProjectApproved, subscribe


def new_public_key() -> str:
    return "agt_" + secrets.token_urlsafe(16)


def create_deployment(db: Session, event: ProjectApproved) -> None:
    version = AgentService().get_latest_version(db, event.project_id)
    repository.insert_deployment_if_missing(
        db,
        event.project_id,
        event.client_id,
        version.id,
        new_public_key(),
        min(200, get_settings().hosted_max_daily_limit),
    )


def register_handlers() -> None:
    subscribe(ProjectApproved, create_deployment)
