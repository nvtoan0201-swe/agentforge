"""Violation report and transaction endpoints (openapi.yaml, tag `admin`; AF-56)."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.modules.admin.reports_service import AdminTransactionService, ReportService
from app.modules.admin.schemas import (
    AdminTransactionOut,
    ReportIn,
    ReportStatus,
    ResolveIn,
    ViolationReportOut,
)
from app.modules.wallet.service import TransactionType
from app.shared.auth import CurrentUser, CurrentUserDep, require_roles
from app.shared.db import get_db
from app.shared.pagination import Page, PageParams, page_params
from app.shared.schemas import DataResponse

router = APIRouter(tags=["admin"])
SessionDep = Annotated[Session, Depends(get_db, scope="function")]
PageDep = Annotated[PageParams, Depends(page_params)]
AdminDep = Annotated[CurrentUser, Depends(require_roles("ADMIN"))]


@router.post(
    "/projects/{projectId}/reports",
    status_code=201,
    response_model=DataResponse[ViolationReportOut],
)
def report_violation(
    projectId: UUID,  # noqa: N803
    body: ReportIn,
    user: CurrentUserDep,
    db: SessionDep,
) -> DataResponse[ViolationReportOut]:
    return DataResponse(data=ReportService().report(db, projectId, user.id, body))


@router.get("/admin/reports", response_model=Page[ViolationReportOut])
def list_reports(
    _: AdminDep,
    db: SessionDep,
    page: PageDep,
    status: Annotated[ReportStatus | None, Query()] = None,
) -> Page[ViolationReportOut]:
    return ReportService().list_reports(db, status, page)


@router.post("/admin/reports/{reportId}/resolve", response_model=DataResponse[ViolationReportOut])
def resolve_report(
    reportId: UUID,  # noqa: N803
    body: ResolveIn,
    admin: AdminDep,
    db: SessionDep,
) -> DataResponse[ViolationReportOut]:
    return DataResponse(data=ReportService().resolve(db, reportId, admin.id, body))


@router.get("/admin/transactions", response_model=Page[AdminTransactionOut])
def list_transactions(
    _: AdminDep,
    db: SessionDep,
    page: PageDep,
    transaction_type: Annotated[TransactionType | None, Query(alias="type")] = None,
    user_id: Annotated[UUID | None, Query(alias="userId")] = None,
    project_id: Annotated[UUID | None, Query(alias="projectId")] = None,
) -> Page[AdminTransactionOut]:
    return AdminTransactionService().list_transactions(
        db, transaction_type, user_id, project_id, page
    )
