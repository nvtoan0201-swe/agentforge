"""Two PostgreSQL sessions report or resolve at the same moment (007 tasks T018)."""

from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.accounts.service import STUB_ADMIN_ID, STUB_BUILDER_ID, STUB_CLIENT_ID
from app.modules.admin.models import ViolationReport
from app.modules.admin.reports_service import ReportService
from app.modules.admin.schemas import ReportIn, ResolveIn
from app.shared.errors import AppError
from tests.modules.accounts.helpers import run_concurrent_sessions
from tests.modules.admin.helpers import REPORT, RESOLVE
from tests.modules.proposals.helpers import selected_project
from tests.modules.wallet.helpers import committed, count_transactions


def outcome_codes(outcomes: list[tuple[Any | None, BaseException | None]]) -> list[str]:
    codes = []
    for _, error in outcomes:
        if error is None:
            codes.append("OK")
        elif isinstance(error, AppError):
            codes.append(error.code)
        else:
            raise error
    return sorted(codes)


def open_report(project_id: UUID) -> UUID:
    return committed(
        lambda s: ReportService().report(s, project_id, STUB_CLIENT_ID, ReportIn(**REPORT)).id
    )


def test_two_reports_on_one_project_open_one(db: Session) -> None:
    project_id = selected_project()

    def report_as(user_id: UUID) -> Any:
        return lambda s: ReportService().report(s, project_id, user_id, ReportIn(**REPORT))

    outcomes = run_concurrent_sessions([report_as(STUB_CLIENT_ID), report_as(STUB_BUILDER_ID)])

    assert outcome_codes(outcomes) == ["OK", "REPORT_ALREADY_OPEN"]
    assert db.scalar(select(func.count()).select_from(ViolationReport)) == 1


def test_two_resolves_of_one_report_move_money_once(db: Session) -> None:
    report_id = open_report(selected_project())

    def resolve(s: Session) -> Any:
        return ReportService().resolve(s, report_id, STUB_ADMIN_ID, ResolveIn(**RESOLVE))

    outcomes = run_concurrent_sessions([resolve, resolve])

    assert outcome_codes(outcomes) == ["OK", "REPORT_ALREADY_RESOLVED"]
    assert count_transactions(db, "ESCROW_REFUND") == 1


def test_refund_and_dismiss_at_once_apply_one_decision(db: Session) -> None:
    project_id = selected_project()
    report_id = open_report(project_id)

    def resolve(resolution: str) -> Any:
        body = ResolveIn(resolution=resolution, note="Decision.")  # type: ignore[arg-type]
        return lambda s: ReportService().resolve(s, report_id, STUB_ADMIN_ID, body)

    outcomes = run_concurrent_sessions([resolve("REFUND"), resolve("DISMISS")])

    assert outcome_codes(outcomes) == ["OK", "REPORT_ALREADY_RESOLVED"]
    row = db.get(ViolationReport, report_id)
    assert row is not None
    assert row.status == "RESOLVED"
    assert count_transactions(db, "ESCROW_REFUND") == (1 if row.resolution == "REFUND" else 0)
