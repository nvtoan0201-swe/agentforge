"""SQLAlchemy queries on the tables of `admin` only (`violation_reports`)."""

from uuid import UUID

from sqlalchemy import case, exists, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.admin.errors import REPORT_ALREADY_OPEN
from app.modules.admin.models import ViolationReport
from app.shared.errors import AppError

OPEN_REPORT_INDEX = "uq_violation_reports_open_project"


def report_already_open() -> AppError:
    return AppError(
        REPORT_ALREADY_OPEN, status=409, message="The project already has an open report."
    )


def has_open_report(db: Session, project_id: UUID) -> bool:
    return bool(
        db.scalar(
            select(
                exists().where(
                    ViolationReport.project_id == project_id, ViolationReport.status == "OPEN"
                )
            )
        )
    )


def insert_report(db: Session, report: ViolationReport) -> ViolationReport:
    """Insert inside a savepoint, so a concurrent open report becomes REPORT_ALREADY_OPEN and the
    request transaction stays usable."""
    try:
        with db.begin_nested():
            db.add(report)
            db.flush()
    except IntegrityError as exc:
        if OPEN_REPORT_INDEX in str(exc.orig):
            raise report_already_open() from exc
        raise
    return report


def lock_report(db: Session, report_id: UUID) -> ViolationReport | None:
    return db.scalar(
        select(ViolationReport)
        .where(ViolationReport.id == report_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )


def list_reports(
    db: Session, status: str | None, offset: int, limit: int
) -> tuple[list[ViolationReport], int]:
    filters = [] if status is None else [ViolationReport.status == status]
    total = db.scalar(select(func.count()).select_from(ViolationReport).where(*filters)) or 0
    open_first = case((ViolationReport.status == "OPEN", 0), else_=1)
    rows = db.scalars(
        select(ViolationReport)
        .where(*filters)
        .order_by(open_first, ViolationReport.created_at.desc(), ViolationReport.id)
        .offset(offset)
        .limit(limit)
    )
    return list(rows), total
