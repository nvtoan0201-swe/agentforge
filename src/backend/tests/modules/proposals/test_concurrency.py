"""Independent PostgreSQL sessions verify request and project row locks."""

import threading
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor

from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from app.modules.accounts.service import STUB_BUILDER_ID, STUB_CLIENT_ID
from app.modules.proposals.models import Project, Proposal
from app.modules.proposals.schemas import ProposalCreate
from app.modules.proposals.service import ProjectService, ProposalService
from app.modules.requests.models import Request
from app.modules.requests.service import RequestService
from app.shared.db import session_scope
from app.shared.errors import AppError
from tests.modules.proposals.helpers import BODY, funded_request, proposal, selected_project
from tests.modules.wallet.helpers import count_transactions


def race(*actions: Callable[[Session], object]) -> list[str]:
    barrier = threading.Barrier(len(actions))

    def worker(action: Callable[[Session], object]) -> str:
        try:
            with session_scope() as session:
                session.execute(text("SET LOCAL lock_timeout = '5s'"))
                barrier.wait(timeout=5)
                action(session)
            return "OK"
        except AppError as error:
            return error.code

    with ThreadPoolExecutor(max_workers=len(actions)) as pool:
        return sorted(pool.map(worker, actions))


def test_double_selection_creates_one_project(db: Session) -> None:
    pid = proposal(funded_request())

    def select_builder(s: Session) -> object:
        return ProposalService().select(s, pid, STUB_CLIENT_ID)

    assert race(select_builder, select_builder) == ["OK", "REQUEST_NOT_PUBLISHED"]
    assert db.scalar(select(func.count()).select_from(Project)) == 1
    assert count_transactions(db, "ESCROW_HOLD") == 1


def test_duplicate_submission_serialized(db: Session) -> None:
    rid = funded_request()

    def submit(s: Session) -> object:
        return ProposalService().submit(s, rid, STUB_BUILDER_ID, ProposalCreate(**BODY))

    assert race(submit, submit) == ["OK", "PROPOSAL_ALREADY_SUBMITTED"]
    assert db.scalar(select(func.count()).select_from(Proposal)) == 1


def test_submit_and_cancel_request_leave_no_open_proposal(db: Session) -> None:
    rid = funded_request()
    outcomes = race(
        lambda s: ProposalService().submit(s, rid, STUB_BUILDER_ID, ProposalCreate(**BODY)),
        lambda s: RequestService().cancel_request(s, STUB_CLIENT_ID, rid),
    )
    assert outcomes in (["OK", "OK"], ["OK", "REQUEST_NOT_PUBLISHED"])
    assert db.get(Request, rid).status == "CANCELLED"
    assert (
        db.scalar(select(func.count()).select_from(Proposal).where(Proposal.status == "SUBMITTED"))
        == 0
    )


def test_double_cancel_refunds_once(db: Session) -> None:
    pid = selected_project()

    def cancel(s: Session) -> object:
        return ProjectService().cancel(s, pid, STUB_CLIENT_ID)

    assert race(cancel, cancel) == ["OK", "PROJECT_INVALID_STATE"]
    assert count_transactions(db, "ESCROW_REFUND") == 1
