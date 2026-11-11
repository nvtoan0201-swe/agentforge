"""Queries confined to the proposals module's tables."""

from uuid import UUID

from sqlalchemy import func, or_, select, update
from sqlalchemy.orm import Session

from app.modules.proposals.models import Project, Proposal


def get_proposal(db: Session, proposal_id: UUID, *, lock: bool = False) -> Proposal | None:
    query = select(Proposal).where(Proposal.id == proposal_id)
    if lock:
        query = query.with_for_update().execution_options(populate_existing=True)
    return db.scalar(query)


def get_project(db: Session, project_id: UUID, *, lock: bool = False) -> Project | None:
    query = select(Project).where(Project.id == project_id)
    if lock:
        query = query.with_for_update().execution_options(populate_existing=True)
    return db.scalar(query)


def projects_by_ids(db: Session, project_ids: list[UUID]) -> list[Project]:
    if not project_ids:
        return []
    return list(db.scalars(select(Project).where(Project.id.in_(set(project_ids)))))


def proposal_for_builder(db: Session, request_id: UUID, builder_id: UUID) -> Proposal | None:
    return db.scalar(
        select(Proposal).where(Proposal.request_id == request_id, Proposal.builder_id == builder_id)
    )


def project_for_request(db: Session, request_id: UUID) -> Project | None:
    return db.scalar(select(Project).where(Project.request_id == request_id))


def request_proposals(db: Session, request_id: UUID) -> list[Proposal]:
    return list(
        db.scalars(
            select(Proposal)
            .where(Proposal.request_id == request_id)
            .order_by(Proposal.created_at, Proposal.id)
        )
    )


def reject_open(db: Session, request_id: UUID, except_id: UUID | None = None) -> None:
    query = update(Proposal).where(
        Proposal.request_id == request_id, Proposal.status == "SUBMITTED"
    )
    if except_id is not None:
        query = query.where(Proposal.id != except_id)
    db.execute(query.values(status="REJECTED"))


def mine(
    db: Session, builder_id: UUID, status: str | None, offset: int, limit: int
) -> tuple[list[Proposal], int]:
    filters = [Proposal.builder_id == builder_id]
    if status is not None:
        filters.append(Proposal.status == status)
    total = db.scalar(select(func.count()).select_from(Proposal).where(*filters)) or 0
    rows = db.scalars(
        select(Proposal)
        .where(*filters)
        .order_by(Proposal.created_at.desc(), Proposal.id)
        .offset(offset)
        .limit(limit)
    )
    return list(rows), total


def projects(
    db: Session, member_id: UUID | None, status: str | None, offset: int, limit: int
) -> tuple[list[Project], int]:
    filters = []
    if member_id is not None:
        filters.append(or_(Project.client_id == member_id, Project.builder_id == member_id))
    if status is not None:
        filters.append(Project.status == status)
    total = db.scalar(select(func.count()).select_from(Project).where(*filters)) or 0
    rows = db.scalars(
        select(Project)
        .where(*filters)
        .order_by(Project.created_at.desc(), Project.id)
        .offset(offset)
        .limit(limit)
    )
    return list(rows), total
