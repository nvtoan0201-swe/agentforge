"""Builder and user administration endpoints (openapi.yaml, tag `admin`; AF-55)."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.modules.accounts.schemas import (
    ApprovalStatus,
    BuilderProfileOut,
    MeOut,
    UserRole,
    UserStatus,
)
from app.modules.admin.service import AdminBuilderService, AdminUserService
from app.shared.auth import CurrentUser, require_roles
from app.shared.db import get_db
from app.shared.pagination import Page, PageParams, page_params
from app.shared.schemas import DataResponse

router = APIRouter(tags=["admin"])
SessionDep = Annotated[Session, Depends(get_db, scope="function")]
PageDep = Annotated[PageParams, Depends(page_params)]
AdminDep = Annotated[CurrentUser, Depends(require_roles("ADMIN"))]


@router.get("/admin/builders", response_model=Page[BuilderProfileOut])
def list_builders(
    _: AdminDep,
    db: SessionDep,
    page: PageDep,
    approval_status: Annotated[ApprovalStatus | None, Query(alias="approvalStatus")] = None,
) -> Page[BuilderProfileOut]:
    return AdminBuilderService().list_builders(db, approval_status, page)


@router.post("/admin/builders/{userId}/approve", response_model=DataResponse[BuilderProfileOut])
def approve_builder(
    userId: UUID,  # noqa: N803
    admin: AdminDep,
    db: SessionDep,
) -> DataResponse[BuilderProfileOut]:
    return DataResponse(data=AdminBuilderService().approve(db, admin, userId))


@router.post("/admin/builders/{userId}/reject", response_model=DataResponse[BuilderProfileOut])
def reject_builder(
    userId: UUID,  # noqa: N803
    admin: AdminDep,
    db: SessionDep,
) -> DataResponse[BuilderProfileOut]:
    return DataResponse(data=AdminBuilderService().reject(db, admin, userId))


@router.get("/admin/users", response_model=Page[MeOut])
def list_users(
    _: AdminDep,
    db: SessionDep,
    page: PageDep,
    role: Annotated[UserRole | None, Query()] = None,
    status: Annotated[UserStatus | None, Query()] = None,
    q: Annotated[str | None, Query(max_length=100)] = None,
) -> Page[MeOut]:
    return AdminUserService().list_users(db, role, status, q, page)


@router.post("/admin/users/{userId}/block", response_model=DataResponse[MeOut])
def block_user(userId: UUID, _: AdminDep, db: SessionDep) -> DataResponse[MeOut]:  # noqa: N803
    return DataResponse(data=AdminUserService().block(db, userId))


@router.post("/admin/users/{userId}/unblock", response_model=DataResponse[MeOut])
def unblock_user(userId: UUID, _: AdminDep, db: SessionDep) -> DataResponse[MeOut]:  # noqa: N803
    return DataResponse(data=AdminUserService().unblock(db, userId))
