from uuid import UUID

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.modules.delivery.models import Deployment


def insert_deployment_if_missing(
    db: Session,
    project_id: UUID,
    client_id: UUID,
    version_id: UUID,
    public_key: str,
    daily_limit: int,
) -> None:
    db.execute(
        insert(Deployment)
        .values(
            project_id=project_id,
            client_id=client_id,
            agent_version_id=version_id,
            public_key=public_key,
            daily_message_limit=daily_limit,
        )
        .on_conflict_do_nothing(index_elements=[Deployment.project_id])
    )


def get_deployment_by_project(
    db: Session, project_id: UUID, for_update: bool = False
) -> Deployment | None:
    query = select(Deployment).where(Deployment.project_id == project_id)
    return db.scalar(query.with_for_update() if for_update else query)


def get_deployment_by_public_key(db: Session, public_key: str) -> Deployment | None:
    return db.scalar(select(Deployment).where(Deployment.public_key == public_key))
