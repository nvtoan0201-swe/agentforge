"""Endpoints of `requests` (api/openapi.yaml, tag `requests`)."""

from datetime import date
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.modules.accounts.service import BuilderService
from app.modules.requests.schemas import (
    AnswersInput,
    RequestCreate,
    RequestOut,
    RequestSort,
    RequestStatus,
    RequestUpdate,
)
from app.modules.requests.service import RequestService
from app.shared.auth import CurrentUser, CurrentUserDep, limit_per_user, require_roles
from app.shared.db import get_db
from app.shared.pagination import Page, PageParams, page_params
from app.shared.rate_limit import AI_PER_USER
from app.shared.schemas import DataResponse

router = APIRouter(tags=["requests"])

SessionDep = Annotated[Session, Depends(get_db, scope="function")]
ClientDep = Annotated[CurrentUser, Depends(require_roles("CLIENT"))]
PageDep = Annotated[PageParams, Depends(page_params)]


def _require_viewer(user: CurrentUserDep, db: SessionDep) -> CurrentUser:
    """Builders must be approved before they can browse requests (auth-and-permissions.md, 3.2)."""
    if user.role == "BUILDER":
        BuilderService().require_approved_builder(db, user.id)
    return user


ViewerDep = Annotated[CurrentUser, Depends(_require_viewer)]


@router.post(
    "/requests",
    status_code=201,
    response_model=DataResponse[RequestOut],
    dependencies=[Depends(limit_per_user(AI_PER_USER))],
)
def create_request(
    body: RequestCreate,
    client: ClientDep,
    db: SessionDep,
) -> DataResponse[RequestOut]:
    request = RequestService().create_request(db, client.id, body)
    return DataResponse(data=request)


@router.get("/requests", response_model=Page[RequestOut])
def list_requests(
    viewer: ViewerDep,
    db: SessionDep,
    page: PageDep,
    status: Annotated[RequestStatus | None, Query()] = None,
    q: Annotated[str | None, Query(max_length=100)] = None,
    min_budget_cents: Annotated[int | None, Query(alias="minBudgetCents", ge=0)] = None,
    max_budget_cents: Annotated[int | None, Query(alias="maxBudgetCents", ge=0)] = None,
    deadline_before: Annotated[date | None, Query(alias="deadlineBefore")] = None,
    sort: Annotated[RequestSort, Query()] = "-publishedAt",
) -> Page[RequestOut]:
    return RequestService().list_requests(
        db,
        viewer,
        status=status,
        query=q,
        min_budget_cents=min_budget_cents,
        max_budget_cents=max_budget_cents,
        deadline_before=deadline_before,
        sort=sort,
        page=page,
    )


@router.get("/requests/{requestId}", response_model=DataResponse[RequestOut])
def get_request(
    requestId: UUID,  # noqa: N803  # path name from the contract
    viewer: ViewerDep,
    db: SessionDep,
) -> DataResponse[RequestOut]:
    request = RequestService().get_request_detail(db, viewer, requestId)
    return DataResponse(data=request)


@router.patch("/requests/{requestId}", response_model=DataResponse[RequestOut])
def update_request(
    requestId: UUID,  # noqa: N803  # path name from the contract
    body: RequestUpdate,
    client: ClientDep,
    db: SessionDep,
) -> DataResponse[RequestOut]:
    request = RequestService().update_request(db, client.id, requestId, body)
    return DataResponse(data=request)


@router.post(
    "/requests/{requestId}/answers",
    response_model=DataResponse[RequestOut],
    dependencies=[Depends(limit_per_user(AI_PER_USER))],
)
def answer_follow_up(
    requestId: UUID,  # noqa: N803  # path name from the contract
    body: AnswersInput,
    client: ClientDep,
    db: SessionDep,
) -> DataResponse[RequestOut]:
    request = RequestService().answer_questions(db, client.id, requestId, body)
    return DataResponse(data=request)


@router.post("/requests/{requestId}/publish", response_model=DataResponse[RequestOut])
def publish_request(
    requestId: UUID,  # noqa: N803  # path name from the contract
    client: ClientDep,
    db: SessionDep,
) -> DataResponse[RequestOut]:
    request = RequestService().publish_request(db, client.id, requestId)
    return DataResponse(data=request)


@router.post("/requests/{requestId}/cancel", response_model=DataResponse[RequestOut])
def cancel_request(
    requestId: UUID,  # noqa: N803  # path name from the contract
    client: ClientDep,
    db: SessionDep,
) -> DataResponse[RequestOut]:
    request = RequestService().cancel_request(db, client.id, requestId)
    return DataResponse(data=request)
