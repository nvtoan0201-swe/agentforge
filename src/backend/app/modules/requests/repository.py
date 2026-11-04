"""SQLAlchemy queries on the tables of `requests` only."""

from datetime import date
from typing import Any
from uuid import UUID

from sqlalchemy import ColumnElement, Select, UnaryExpression, func, literal_column, select
from sqlalchemy.orm import Session

from app.modules.requests.models import SEARCH_CONFIG, SEARCH_DOCUMENT, Request
from app.modules.requests.schemas import RequestSort, RequestStatus


def get_request(db: Session, request_id: UUID, *, for_update: bool = False) -> Request | None:
    statement: Select[Request] = select(Request).where(Request.id == request_id)
    if for_update:
        # Reload the attributes too: the row may already be in the session from an unlocked read.
        statement = statement.with_for_update().execution_options(populate_existing=True)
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
    if query and query.strip():
        conditions.append(_matches_keywords(query.strip()))

    total = db.scalar(select(func.count()).select_from(Request).where(*conditions)) or 0
    statement = (
        select(Request).where(*conditions).order_by(*_order_by(sort)).offset(offset).limit(limit)
    )
    return list(db.scalars(statement)), total


def _matches_keywords(query: str) -> ColumnElement[bool]:
    """Full-text match that uses the GIN index `ix_requests_search` (data-model.md, Section 3.2).

    `SEARCH_DOCUMENT` is the index expression, so PostgreSQL can use the index.
    """
    document: ColumnElement[Any] = literal_column(SEARCH_DOCUMENT)
    return document.op("@@")(func.plainto_tsquery(SEARCH_CONFIG, query))


def _order_by(sort: RequestSort) -> tuple[UnaryExpression[Any], ...]:
    columns = {
        "createdAt": Request.created_at,
        "-createdAt": Request.created_at,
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
