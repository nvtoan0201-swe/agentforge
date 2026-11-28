from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.modules.delivery.models import Deployment, Review, VisitorConversation, VisitorMessage
from app.shared.pagination import PageParams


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


def page_conversations(
    db: Session, deployment_id: UUID, handoff: bool | None, page: PageParams
) -> tuple[list[VisitorConversation], int]:
    filters = [VisitorConversation.deployment_id == deployment_id]
    if handoff is not None:
        filters.append(VisitorConversation.handoff_requested == handoff)
    total = db.scalar(select(func.count()).select_from(VisitorConversation).where(*filters)) or 0
    rows = db.scalars(
        select(VisitorConversation)
        .where(*filters)
        .order_by(VisitorConversation.last_message_at.desc(), VisitorConversation.id)
        .offset(page.offset)
        .limit(page.page_size)
    )
    return list(rows), total


def list_messages(
    db: Session, deployment_id: UUID, conversation_id: UUID
) -> list[VisitorMessage] | None:
    exists = db.scalar(
        select(VisitorConversation.id).where(
            VisitorConversation.id == conversation_id,
            VisitorConversation.deployment_id == deployment_id,
        )
    )
    if exists is None:
        return None
    return list(
        db.scalars(
            select(VisitorMessage)
            .where(VisitorMessage.conversation_id == conversation_id)
            .order_by(VisitorMessage.created_at, VisitorMessage.role.desc(), VisitorMessage.id)
        )
    )


def insert_review(
    db: Session,
    project_id: UUID,
    reviewer_id: UUID,
    reviewee_id: UUID,
    rating: int,
    comment: str | None,
) -> Review | None:
    return db.scalar(
        insert(Review)
        .values(
            project_id=project_id,
            reviewer_id=reviewer_id,
            reviewee_id=reviewee_id,
            rating=rating,
            comment=comment,
        )
        .on_conflict_do_nothing(index_elements=[Review.project_id, Review.reviewer_id])
        .returning(Review)
    )


def project_reviews(db: Session, project_id: UUID) -> list[Review]:
    return list(
        db.scalars(
            select(Review)
            .where(Review.project_id == project_id)
            .order_by(Review.created_at.desc(), Review.id)
        )
    )


def user_reviews(db: Session, user_id: UUID, page: PageParams) -> tuple[list[Review], int]:
    condition = Review.reviewee_id == user_id
    total = db.scalar(select(func.count()).select_from(Review).where(condition)) or 0
    rows = db.scalars(
        select(Review)
        .where(condition)
        .order_by(Review.created_at.desc(), Review.id)
        .offset(page.offset)
        .limit(page.page_size)
    )
    return list(rows), total
