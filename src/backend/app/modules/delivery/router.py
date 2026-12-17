# ruff: noqa: N803 -- path parameter names match the OpenAPI contract.
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.modules.delivery import package_router, public_router
from app.modules.delivery.schemas import (
    DeploymentOut,
    DeploymentUpdate,
    ReviewInput,
    ReviewOut,
    VisitorConversationOut,
    VisitorMessageOut,
)
from app.modules.delivery.service import DeploymentService, ReviewService
from app.shared.auth import CurrentUserDep
from app.shared.db import get_db
from app.shared.pagination import Page, PageParams, page_params
from app.shared.schemas import DataResponse

router = APIRouter(tags=["delivery"])
router.include_router(public_router.router)
router.include_router(package_router.router)

SessionDep = Annotated[Session, Depends(get_db, scope="function")]
PageDep = Annotated[PageParams, Depends(page_params)]
DEPLOYMENT = "/projects/{projectId}/deployment"
REVIEWS = "/projects/{projectId}/reviews"


@router.get(DEPLOYMENT)
def deployment(
    projectId: UUID, user: CurrentUserDep, db: SessionDep
) -> DataResponse[DeploymentOut]:
    return DataResponse(data=DeploymentService().get(db, projectId, user))


@router.patch(DEPLOYMENT)
def update_deployment(
    projectId: UUID, body: DeploymentUpdate, user: CurrentUserDep, db: SessionDep
) -> DataResponse[DeploymentOut]:
    return DataResponse(data=DeploymentService().update(db, projectId, user, body))


@router.post(DEPLOYMENT + "/rotate-key")
def rotate_key(
    projectId: UUID, user: CurrentUserDep, db: SessionDep
) -> DataResponse[DeploymentOut]:
    return DataResponse(data=DeploymentService().rotate_key(db, projectId, user))


@router.get(DEPLOYMENT + "/conversations")
def conversations(
    projectId: UUID,
    user: CurrentUserDep,
    db: SessionDep,
    page: PageDep,
    handoff: Annotated[bool | None, Query(alias="handoffRequested")] = None,
) -> Page[VisitorConversationOut]:
    return DeploymentService().list_conversations(db, projectId, user, handoff, page)


@router.get(DEPLOYMENT + "/conversations/{conversationId}/messages")
def messages(
    projectId: UUID, conversationId: UUID, user: CurrentUserDep, db: SessionDep
) -> DataResponse[list[VisitorMessageOut]]:
    return DataResponse(data=DeploymentService().list_messages(db, projectId, user, conversationId))


@router.get(REVIEWS)
def project_reviews(
    projectId: UUID, user: CurrentUserDep, db: SessionDep
) -> DataResponse[list[ReviewOut]]:
    return DataResponse(data=ReviewService().project_reviews(db, projectId, user))


@router.post(REVIEWS, status_code=201)
def write_review(
    projectId: UUID, body: ReviewInput, user: CurrentUserDep, db: SessionDep
) -> DataResponse[ReviewOut]:
    return DataResponse(data=ReviewService().write(db, projectId, user, body))


@router.get("/users/{userId}/reviews")
def user_reviews(
    userId: UUID, user: CurrentUserDep, db: SessionDep, page: PageDep
) -> Page[ReviewOut]:
    return ReviewService().user_reviews(db, userId, page)
