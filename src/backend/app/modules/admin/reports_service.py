"""Violation reports and the all-transactions list (feature 007, AF-56; research.md R4).

`admin` exposes no interface to other modules, so nothing here may be imported by another module.
Project changes go through `ProjectService` and money through `ProjectService` → `EscrowService`.
"""

from datetime import UTC, datetime
from typing import cast
from uuid import UUID

from sqlalchemy.orm import Session

from app.modules.accounts.schemas import UserSummaryOut
from app.modules.accounts.service import UserService
from app.modules.admin import repository
from app.modules.admin.errors import REPORT_ALREADY_RESOLVED
from app.modules.admin.models import ViolationReport
from app.modules.admin.schemas import (
    AdminTransactionOut,
    ReportIn,
    ReportReason,
    ReportStatus,
    Resolution,
    ResolveIn,
    ViolationReportOut,
)
from app.modules.proposals.service import ProjectService
from app.modules.wallet.service import TransactionFilter, TransactionType, WalletService
from app.shared.errors import AppError
from app.shared.pagination import Page, PageParams


class ReportService:
    def __init__(
        self, projects: ProjectService | None = None, users: UserService | None = None
    ) -> None:
        self.projects = projects or ProjectService()
        self.users = users or UserService()

    def report(
        self, db: Session, project_id: UUID, reporter_id: UUID, body: ReportIn
    ) -> ViolationReportOut:
        self.projects.require_member(db, project_id, reporter_id)
        if repository.has_open_report(db, project_id):
            raise repository.report_already_open()
        row = repository.insert_report(
            db,
            ViolationReport(
                project_id=project_id,
                reporter_id=reporter_id,
                reason=body.reason,
                description=body.description,
                status="OPEN",
            ),
        )
        self.projects.open_dispute(db, project_id)
        return self._outputs(db, [row])[0]

    def list_reports(
        self, db: Session, status: ReportStatus | None, page: PageParams
    ) -> Page[ViolationReportOut]:
        rows, total = repository.list_reports(db, status, page.offset, page.page_size)
        return Page.build(self._outputs(db, rows), total, page)

    def resolve(
        self, db: Session, report_id: UUID, admin_id: UUID, body: ResolveIn
    ) -> ViolationReportOut:
        # The row lock makes a second, concurrent decision wait and then see RESOLVED.
        row = repository.lock_report(db, report_id)
        if row is None:
            raise AppError("NOT_FOUND")
        if row.status != "OPEN":
            raise AppError(
                REPORT_ALREADY_RESOLVED, status=409, message="The report was already resolved."
            )
        self.projects.resolve_dispute(db, row.project_id, body.resolution)
        row.status = "RESOLVED"
        row.resolution = body.resolution
        row.resolution_note = body.note
        row.resolved_by = admin_id
        row.resolved_at = datetime.now(UTC)
        db.flush()
        return self._outputs(db, [row])[0]

    def _outputs(self, db: Session, rows: list[ViolationReport]) -> list[ViolationReportOut]:
        titles = self.projects.get_project_titles(db, list({row.project_id for row in rows}))
        reporters = self.users.get_users(db, list({row.reporter_id for row in rows}))
        return [
            ViolationReportOut(
                id=row.id,
                project_id=row.project_id,
                project_title=titles[row.project_id],
                reporter=UserSummaryOut.model_validate(reporters[row.reporter_id]),
                reason=cast(ReportReason, row.reason),
                description=row.description,
                status=cast(ReportStatus, row.status),
                resolution=cast(Resolution | None, row.resolution),
                resolution_note=row.resolution_note,
                created_at=row.created_at,
                resolved_at=row.resolved_at,
            )
            for row in rows
        ]


class AdminTransactionService:
    def __init__(
        self, wallet: WalletService | None = None, users: UserService | None = None
    ) -> None:
        self.wallet = wallet or WalletService()
        self.users = users or UserService()

    def list_transactions(
        self,
        db: Session,
        transaction_type: TransactionType | None,
        user_id: UUID | None,
        project_id: UUID | None,
        page: PageParams,
    ) -> Page[AdminTransactionOut]:
        filters = TransactionFilter(user_id=user_id, project_id=project_id, type=transaction_type)
        transactions = self.wallet.list_all_transactions(db, filters, page.page, page.page_size)
        owners = self.users.get_users(
            db, list({item.user_id for item in transactions.data if item.user_id is not None})
        )
        items = [
            AdminTransactionOut(
                id=item.id,
                type=item.type,
                amount_cents=item.amount_cents,
                balance_after_cents=item.balance_after_cents,
                project_id=item.project_id,
                description=item.description,
                user=(
                    UserSummaryOut.model_validate(owners[item.user_id])
                    if item.user_id is not None
                    else None
                ),
                created_at=item.created_at,
            )
            for item in transactions.data
        ]
        return Page[AdminTransactionOut](data=items, meta=transactions.meta)
