"""The eight endpoints owned by feature 005."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.modules.proposals.schemas import (
    ProjectOut,
    ProjectStatus,
    ProposalCreate,
    ProposalOut,
    ProposalSort,
    ProposalStatus,
)
from app.modules.proposals.service import ProjectService, ProposalService
from app.shared.auth import CurrentUser, CurrentUserDep, require_roles
from app.shared.db import get_db
from app.shared.pagination import Page, PageParams, page_params
from app.shared.schemas import DataResponse

router = APIRouter(tags=["proposals"])
SessionDep = Annotated[Session, Depends(get_db, scope="function")]
PageDep = Annotated[PageParams, Depends(page_params)]
ClientDep = Annotated[CurrentUser, Depends(require_roles("CLIENT"))]
BuilderDep = Annotated[CurrentUser, Depends(require_roles("BUILDER"))]


@router.post(
    "/requests/{requestId}/proposals", status_code=201, response_model=DataResponse[ProposalOut]
)
def submit(
    requestId: UUID,  # noqa: N803
    body: ProposalCreate,
    user: BuilderDep,
    db: SessionDep,
) -> DataResponse[ProposalOut]:
    return DataResponse(data=ProposalService().submit(db, requestId, user.id, body))


@router.get("/requests/{requestId}/proposals", response_model=Page[ProposalOut])
def compare(
    requestId: UUID,  # noqa: N803
    user: CurrentUserDep,
    db: SessionDep,
    page: PageDep,
    sort: Annotated[ProposalSort, Query()] = "createdAt",
) -> Page[ProposalOut]:
    return ProposalService().compare(db, requestId, user, sort, page)


@router.get("/proposals/mine", response_model=Page[ProposalOut])
def mine(
    user: BuilderDep,
    db: SessionDep,
    page: PageDep,
    status: Annotated[ProposalStatus | None, Query()] = None,
) -> Page[ProposalOut]:
    return ProposalService().mine(db, user.id, status, page)


@router.post("/proposals/{proposalId}/withdraw", response_model=DataResponse[ProposalOut])
def withdraw(proposalId: UUID, user: BuilderDep, db: SessionDep) -> DataResponse[ProposalOut]:  # noqa: N803
    return DataResponse(data=ProposalService().withdraw(db, proposalId, user.id))


@router.post("/proposals/{proposalId}/select", response_model=DataResponse[ProjectOut])
def select(proposalId: UUID, user: ClientDep, db: SessionDep) -> DataResponse[ProjectOut]:  # noqa: N803
    return DataResponse(data=ProposalService().select(db, proposalId, user.id))


@router.get("/projects", response_model=Page[ProjectOut])
def projects(
    user: CurrentUserDep,
    db: SessionDep,
    page: PageDep,
    status: Annotated[ProjectStatus | None, Query()] = None,
) -> Page[ProjectOut]:
    return ProjectService().list_projects(db, user, status, page)


@router.get("/projects/{projectId}", response_model=DataResponse[ProjectOut])
def detail(projectId: UUID, user: CurrentUserDep, db: SessionDep) -> DataResponse[ProjectOut]:  # noqa: N803
    return DataResponse(data=ProjectService().detail(db, projectId, user))


@router.post("/projects/{projectId}/cancel", response_model=DataResponse[ProjectOut])
def cancel(projectId: UUID, user: ClientDep, db: SessionDep) -> DataResponse[ProjectOut]:  # noqa: N803
    return DataResponse(data=ProjectService().cancel(db, projectId, user.id))
