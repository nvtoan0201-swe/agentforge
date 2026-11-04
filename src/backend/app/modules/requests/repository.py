"""SQLAlchemy queries on the tables of `requests` only."""

from datetime import date
from uuid import UUID

from sqlalchemy import Select, func, or_, select
from sqlalchemy.orm import Session

from app.modules.requests.models import Request
from app.modules.requests.schemas import RequestSort, RequestStatus


def get_request(db: Session, request_id: UUID, *, for_update: bool = False) -> Request | None:
    statement: Select[tuple[Request]] = select(Request).where(Request.id == request_id)
    if for_update:
        statement = statement.with_for_update()
    return db.scalar(statement)


def add_request(db: Session, request: Request) -> Request:
    db.add(request)
    db.flush()
    db.refresh(request)
    return request


def save_request(db: Session, request: Request) -> Request:
    db.flush()
    db.refresh(request)
    return request


def list_requests(
    db: Session,
    *,
    client_id: UUID | None,
    only_published: bool,
    status: RequestStatus | None,
    query: str | None,
    min_budget_cents: int | None,
    max_budget_cents: int | None,
    deadline_before: date | None,
    sort: RequestSort,
    offset: int,
    limit: int,
) -> tuple[list[Request], int]:
    conditions = []
    if client_id is not None:
        conditions.append(Request.client_id == client_id)
    if only_published:
        conditions.append(Request.status == "PUBLISHED")
    if status is not None:
        conditions.append(Request.status == status)
    if min_budget_cents is not None:
        conditions.append(Request.budget_cents >= min_budget_cents)
    if max_budget_cents is not None:
        conditions.append(Request.budget_cents <= max_budget_cents)
    if deadline_before is not None:
        conditions.append(Request.deadline <= deadline_before)
    if query:
        pattern = f"%{query.strip()}%"
        conditions.append(
            or_(
                Request.title.ilike(pattern),
                func.jsonb_extract_path_text(Request.brief, "goal").ilike(pattern),
            )
        )

    total = db.scalar(select(func.count()).select_from(Request).where(*conditions)) or 0
    statement = (
        select(Request).where(*conditions).order_by(*_order_by(sort)).offset(offset).limit(limit)
    )
    return list(db.scalars(statement)), total


def _order_by(sort: RequestSort) -> tuple:
    columns = {
        "publishedAt": Request.published_at,
        "-publishedAt": Request.published_at,
        "budgetCents": Request.budget_cents,
        "-budgetCents": Request.budget_cents,
        "deadline": Request.deadline,
        "-deadline": Request.deadline,
    }
    column = columns[sort]
    order = column.desc() if sort.startswith("-") else column.asc()
    return (order.nulls_last(), Request.created_at.desc())
