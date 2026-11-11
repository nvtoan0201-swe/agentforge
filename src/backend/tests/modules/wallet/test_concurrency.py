"""TC-004-016 and TC-004-017: two PostgreSQL sessions race on the same rows.

Both workers wait at a barrier before calling the service, so both try to take the row locks at
the same time. Setup rows are committed so that both sessions can see them.
"""

import threading
from collections.abc import Callable
from uuid import uuid4

from sqlalchemy.orm import Session

from app.modules.wallet.service import EscrowService, UsageService
from app.shared.db import session_scope
from app.shared.errors import AppError
from tests.modules.wallet.helpers import (
    balance_of,
    committed,
    count_transactions,
    held_project,
    new_user_wallet,
    platform_balance,
)


def run_concurrently(action: Callable[[Session], None]) -> list[str]:
    """Run `action` in two threads, each with its own committed session; return the outcomes."""
    barrier = threading.Barrier(2)
    outcomes: list[str] = []
    lock = threading.Lock()

    def worker() -> None:
        try:
            with session_scope() as session:
                barrier.wait(timeout=10)
                action(session)
            outcome = "OK"
        except AppError as error:
            outcome = error.code
        with lock:
            outcomes.append(outcome)

    threads = [threading.Thread(target=worker) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=30)
    return sorted(outcomes)


def test_two_concurrent_releases_pay_out_only_once(db: Session, platform_wallet: None) -> None:
    """TC-004-016"""
    project = committed(lambda session: held_project(session, 10_000))

    outcomes = run_concurrently(
        lambda session: EscrowService().release(session, project.project_id)
    )

    assert outcomes == ["ESCROW_NOT_HELD", "OK"]
    assert balance_of(db, project.builder_id) == 9_000
    assert platform_balance(db) == 1_000
    assert count_transactions(db, "ESCROW_RELEASE") == 1
    assert count_transactions(db, "PLATFORM_FEE") == 1


def test_two_concurrent_charges_never_make_the_balance_negative(
    db: Session, platform_wallet: None
) -> None:
    """TC-004-017"""
    client_id = committed(lambda session: new_user_wallet(session, 5))
    project_id = uuid4()

    outcomes = run_concurrently(
        lambda session: UsageService().charge_answer(session, client_id, project_id, 5)
    )

    assert outcomes == ["OK", "WALLET_INSUFFICIENT_BALANCE"]
    assert balance_of(db, client_id) == 0
    assert platform_balance(db) == 5
    assert count_transactions(db, "USAGE_CHARGE") == 1
    assert count_transactions(db, "USAGE_REVENUE") == 1


def test_two_concurrent_holds_for_one_project_create_one_escrow(
    db: Session, platform_wallet: None
) -> None:
    client_id = committed(lambda session: new_user_wallet(session, 1_000))
    builder_id = committed(new_user_wallet)
    project_id = uuid4()

    outcomes = run_concurrently(
        lambda session: EscrowService().hold(session, project_id, client_id, builder_id, 100)
    )

    assert outcomes == ["CONFLICT", "OK"]
    assert balance_of(db, client_id) == 900
    assert count_transactions(db, "ESCROW_HOLD") == 1


def test_concurrent_hold_and_charge_never_overspend(db: Session, platform_wallet: None) -> None:
    client_id = committed(lambda session: new_user_wallet(session, 100))
    builder_id = committed(new_user_wallet)
    project_id = uuid4()
    started = threading.Event()
    call_lock = threading.Lock()

    def hold_or_charge(session: Session) -> None:
        """The first worker holds the whole balance, the second charges one answer."""
        with call_lock:
            is_first = not started.is_set()
            started.set()
        if is_first:
            EscrowService().hold(session, project_id, client_id, builder_id, 100)
        else:
            UsageService().charge_answer(session, client_id, uuid4(), 5)

    outcomes = run_concurrently(hold_or_charge)

    assert outcomes.count("OK") == 1
    assert outcomes.count("WALLET_INSUFFICIENT_BALANCE") == 1
    assert balance_of(db, client_id) in (0, 95)
