"""Complete project state machine with real escrow and isolated event consumers."""

from collections.abc import Callable
from uuid import UUID

import pytest
from sqlalchemy.orm import Session

from app.modules.accounts.service import STUB_BUILDER_ID, STUB_CLIENT_ID
from app.modules.proposals import service
from app.modules.proposals.models import Project
from app.modules.proposals.service import ProjectService
from app.shared.db import session_scope
from app.shared.errors import AppError
from app.shared.events import ProjectApproved, ProjectChangesRequested, ProjectClosed
from tests.modules.proposals.helpers import selected_project
from tests.modules.wallet.helpers import balance_of, escrow_status


@pytest.fixture
def events(monkeypatch: pytest.MonkeyPatch) -> list[object]:
    recorded: list[object] = []
    monkeypatch.setattr(service, "publish", lambda db, event: recorded.append(event))
    return recorded


def change(project_id: UUID, action: Callable[[Session, UUID], None]) -> None:
    with session_scope() as db:
        action(db, project_id)


def test_revisions_and_approval(db: Session, events: list[object]) -> None:
    pid = selected_project()
    lifecycle = ProjectService()
    for version in range(1, 4):
        change(pid, lifecycle.mark_submitted)
        db.expire_all()
        assert db.get(Project, pid).latest_version_no == version
        if version < 3:
            change(pid, lifecycle.request_changes)
    with pytest.raises(AppError) as exc:
        change(pid, lifecycle.request_changes)
    assert exc.value.code == "REVISION_LIMIT_REACHED"
    change(pid, lifecycle.approve)
    db.expire_all()
    row = db.get(Project, pid)
    assert (row.status, row.revision_count, row.latest_version_no) == ("APPROVED", 2, 3)
    assert row.approved_at is not None
    assert escrow_status(db, pid) == "RELEASED"
    assert balance_of(db, STUB_BUILDER_ID) == 9000
    assert [type(e) for e in events] == [
        ProjectChangesRequested,
        ProjectChangesRequested,
        ProjectApproved,
        ProjectClosed,
    ]


@pytest.mark.parametrize("source", ["IN_PROGRESS", "SUBMITTED", "REVISION_REQUESTED"])
@pytest.mark.parametrize("outcome", ["RELEASE", "REFUND", "DISMISS"])
def test_dispute_outcomes(db: Session, events: list[object], source: str, outcome: str) -> None:
    pid = selected_project()
    lifecycle = ProjectService()
    if source != "IN_PROGRESS":
        change(pid, lifecycle.mark_submitted)
    if source == "REVISION_REQUESTED":
        change(pid, lifecycle.request_changes)
    change(pid, lifecycle.open_dispute)
    db.expire_all()
    assert db.get(Project, pid).status_before_dispute == source
    if outcome == "RELEASE" and source == "IN_PROGRESS":
        with pytest.raises(AppError) as exc:
            change(pid, lambda s, p: lifecycle.resolve_dispute(s, p, outcome))
        assert exc.value.code == "PROJECT_INVALID_STATE"
        assert escrow_status(db, pid) == "HELD"
        return
    change(pid, lambda s, p: lifecycle.resolve_dispute(s, p, outcome))
    db.expire_all()
    row = db.get(Project, pid)
    assert row.status == {"DISMISS": source, "RELEASE": "APPROVED", "REFUND": "CANCELLED"}[outcome]
    assert row.status_before_dispute is None
    assert row.latest_version_no == (0 if source == "IN_PROGRESS" else 1)
    assert (
        escrow_status(db, pid)
        == {"DISMISS": "HELD", "RELEASE": "RELEASED", "REFUND": "REFUNDED"}[outcome]
    )


@pytest.mark.parametrize(
    "method,source",
    [
        ("mark_submitted", "SUBMITTED"),
        ("mark_submitted", "APPROVED"),
        ("request_changes", "IN_PROGRESS"),
        ("request_changes", "REVISION_REQUESTED"),
        ("approve", "IN_PROGRESS"),
        ("approve", "CANCELLED"),
        ("open_dispute", "DISPUTED"),
        ("open_dispute", "APPROVED"),
        ("resolve_dispute", "IN_PROGRESS"),
        ("resolve_dispute", "SUBMITTED"),
    ],
)
def test_invalid_transitions(db: Session, events: list[object], method: str, source: str) -> None:
    pid = selected_project()
    with session_scope() as setup:
        setup.get(Project, pid).status = source
    with pytest.raises(AppError) as exc:
        if method == "resolve_dispute":
            change(pid, lambda s, p: ProjectService().resolve_dispute(s, p, "DISMISS"))
        else:
            change(pid, getattr(ProjectService(), method))
    assert exc.value.code == "PROJECT_INVALID_STATE"
    db.expire_all()
    assert db.get(Project, pid).status == source
    assert escrow_status(db, pid) == "HELD"
    assert events == []


def test_cancel_after_submission_rejected(db: Session, events: list[object]) -> None:
    pid = selected_project()
    change(pid, ProjectService().mark_submitted)
    with pytest.raises(AppError) as exc:
        change(pid, lambda s, p: ProjectService().cancel(s, p, STUB_CLIENT_ID))
    assert exc.value.code == "PROJECT_ALREADY_SUBMITTED"
    assert escrow_status(db, pid) == "HELD"


def test_failed_event_rolls_back_release_and_status(
    db: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    pid = selected_project()
    change(pid, ProjectService().mark_submitted)

    def fail(session: Session, event: object) -> None:
        raise RuntimeError("consumer failed")

    monkeypatch.setattr(service, "publish", fail)
    with pytest.raises(RuntimeError, match="consumer failed"):
        change(pid, ProjectService().approve)
    db.expire_all()
    assert db.get(Project, pid).status == "SUBMITTED"
    assert escrow_status(db, pid) == "HELD"
    assert balance_of(db, STUB_BUILDER_ID) == 0


def test_failed_version_insert_rolls_back_counter(db: Session) -> None:
    pid = selected_project()
    with pytest.raises(RuntimeError, match="version failed"), session_scope() as session:
        ProjectService().mark_submitted(session, pid)
        raise RuntimeError("version failed")
    assert db.get(Project, pid).latest_version_no == 0
    assert db.get(Project, pid).status == "IN_PROGRESS"


def test_release_failure_leaves_project_submitted(
    db: Session, events: list[object], monkeypatch: pytest.MonkeyPatch
) -> None:
    from app.modules.wallet.service import EscrowService

    pid = selected_project()
    change(pid, ProjectService().mark_submitted)

    def fail(self: EscrowService, session: Session, project_id: UUID) -> None:
        raise service.conflict("ESCROW_NOT_HELD", "The escrow is not held.")

    monkeypatch.setattr(EscrowService, "release", fail)
    with pytest.raises(AppError) as exc:
        change(pid, ProjectService().approve)
    assert exc.value.code == "ESCROW_NOT_HELD"
    assert db.get(Project, pid).status == "SUBMITTED"
    assert events == []
