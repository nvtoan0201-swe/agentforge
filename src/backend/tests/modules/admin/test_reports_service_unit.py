"""`ReportService` with stubbed `ProjectService` and `UserService` (007 tasks T019)."""

from datetime import UTC, datetime
from typing import Any, cast
from unittest.mock import MagicMock
from uuid import uuid4

import pytest
from sqlalchemy.orm import Session

from app.modules.accounts.service import UserService, UserSummary
from app.modules.admin import repository
from app.modules.admin.models import ViolationReport
from app.modules.admin.reports_service import AdminTransactionService, ReportService
from app.modules.admin.schemas import ReportIn, ResolveIn
from app.modules.proposals.service import ProjectService
from app.modules.wallet.service import Transaction, WalletService
from app.shared.errors import AppError
from app.shared.pagination import Page, PageParams
from tests.modules.admin.helpers import REPORT, RESOLVE

PROJECT_ID = uuid4()
REPORTER_ID = uuid4()
ADMIN_ID = uuid4()
DB = cast(Session, object())


def stub_report(status: str = "OPEN") -> ViolationReport:
    return ViolationReport(
        id=uuid4(),
        project_id=PROJECT_ID,
        reporter_id=REPORTER_ID,
        reason="NON_DELIVERY",
        description=REPORT["description"],
        status=status,
        created_at=datetime.now(UTC),
    )


@pytest.fixture
def calls() -> list[str]:
    return []


@pytest.fixture
def projects(calls: list[str]) -> MagicMock:
    stub = MagicMock(spec=ProjectService)
    stub.require_member.side_effect = lambda *_: calls.append("require_member")
    stub.open_dispute.side_effect = lambda *_: calls.append("open_dispute")
    stub.resolve_dispute.side_effect = lambda *_: calls.append("resolve_dispute")
    stub.get_project_titles.return_value = {PROJECT_ID: "Bakery assistant"}
    return stub


@pytest.fixture
def users() -> MagicMock:
    stub = MagicMock(spec=UserService)
    stub.get_users.return_value = {
        REPORTER_ID: UserSummary(REPORTER_ID, "Client One", "CLIENT", "ACTIVE")
    }
    return stub


@pytest.fixture
def service(projects: MagicMock, users: MagicMock) -> ReportService:
    return ReportService(projects=projects, users=users)


def test_report_checks_membership_then_inserts_then_opens_the_dispute(
    service: ReportService, calls: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(repository, "has_open_report", lambda *_: calls.append("check") or False)

    def insert(_: Session, row: ViolationReport) -> ViolationReport:
        calls.append("insert")
        row.id, row.created_at = uuid4(), datetime.now(UTC)
        return row

    monkeypatch.setattr(repository, "insert_report", insert)

    result = service.report(DB, PROJECT_ID, REPORTER_ID, ReportIn(**REPORT))

    assert calls == ["require_member", "check", "insert", "open_dispute"]
    assert result.project_title == "Bakery assistant"
    assert result.reporter.display_name == "Client One"
    assert result.status == "OPEN"


def test_report_stops_when_a_report_is_open(
    service: ReportService, projects: MagicMock, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(repository, "has_open_report", lambda *_: True)

    with pytest.raises(AppError) as error:
        service.report(DB, PROJECT_ID, REPORTER_ID, ReportIn(**REPORT))

    assert error.value.code == "REPORT_ALREADY_OPEN"
    projects.open_dispute.assert_not_called()


def test_resolve_locks_the_report_before_resolving_the_dispute(
    service: ReportService, calls: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    row = stub_report()
    monkeypatch.setattr(repository, "lock_report", lambda *_: calls.append("lock") or row)
    db = MagicMock(spec=Session)

    result = service.resolve(db, row.id, ADMIN_ID, ResolveIn(**RESOLVE))

    assert calls == ["lock", "resolve_dispute"]
    assert (row.status, row.resolution, row.resolved_by) == ("RESOLVED", "REFUND", ADMIN_ID)
    assert row.resolution_note == RESOLVE["note"]
    assert result.resolved_at is not None


def test_resolve_error_leaves_the_report_open(
    service: ReportService, projects: MagicMock, monkeypatch: pytest.MonkeyPatch
) -> None:
    row = stub_report()
    monkeypatch.setattr(repository, "lock_report", lambda *_: row)
    projects.resolve_dispute.side_effect = AppError(
        "ESCROW_NOT_HELD", status=409, message="Already released."
    )

    with pytest.raises(AppError) as error:
        service.resolve(DB, row.id, ADMIN_ID, ResolveIn(**RESOLVE))

    assert error.value.code == "ESCROW_NOT_HELD"
    assert (row.status, row.resolution, row.resolved_at) == ("OPEN", None, None)


def test_resolve_refuses_a_resolved_report(
    service: ReportService, projects: MagicMock, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(repository, "lock_report", lambda *_: stub_report("RESOLVED"))

    with pytest.raises(AppError) as error:
        service.resolve(DB, uuid4(), ADMIN_ID, ResolveIn(**RESOLVE))

    assert error.value.code == "REPORT_ALREADY_RESOLVED"
    projects.resolve_dispute.assert_not_called()


def test_transactions_add_the_user_once_per_page(users: MagicMock) -> None:
    def transaction(user_id: Any) -> Transaction:
        return Transaction(uuid4(), user_id, "TOPUP", 100, 100, None, "Top-up", datetime.now(UTC))

    wallet = MagicMock(spec=WalletService)
    wallet.list_all_transactions.return_value = Page[Transaction].build(
        [transaction(REPORTER_ID), transaction(None)], 2, PageParams()
    )

    page = AdminTransactionService(wallet=wallet, users=users).list_transactions(
        DB, None, None, None, PageParams()
    )

    users.get_users.assert_called_once_with(DB, [REPORTER_ID])
    assert page.data[0].user is not None and page.data[0].user.display_name == "Client One"
    assert page.data[1].user is None
    assert page.meta.total_items == 2
