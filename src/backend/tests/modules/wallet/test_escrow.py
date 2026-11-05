"""EscrowService: TC-004-009 to TC-004-014, TC-004-018, TC-004-020, TC-004-021."""

from collections.abc import Iterator
from uuid import uuid4

import pytest
from sqlalchemy import event, select
from sqlalchemy.orm import Session

from app.modules.wallet.models import Escrow, Transaction
from app.modules.wallet.service import EscrowService, platform_fee_cents
from app.shared.db import get_engine, get_session_factory
from app.shared.errors import AppError
from tests.modules.wallet.helpers import (
    balance_of,
    committed,
    count_transactions,
    escrow_status,
    held_project,
    new_user_wallet,
    platform_balance,
    total_money,
)

escrows = EscrowService()


@pytest.mark.parametrize(
    ("amount", "fee"), [(1, 0), (5, 1), (14, 1), (15, 2), (150_000, 15_000), (999_999, 100_000)]
)
def test_fee_is_ten_percent_rounded_half_up_and_parts_add_up(amount: int, fee: int) -> None:
    assert platform_fee_cents(amount) == fee
    assert (amount - platform_fee_cents(amount)) + platform_fee_cents(amount) == amount


def test_hold_debits_client_once_and_creates_held_escrow(db: Session) -> None:
    """TC-004-009"""
    client_id = new_user_wallet(db, 200_000)
    builder_id = new_user_wallet(db)
    project_id = uuid4()

    escrow_id = escrows.hold(db, project_id, client_id, builder_id, 150_000)

    assert balance_of(db, client_id) == 50_000
    assert escrow_status(db, project_id) == "HELD"
    hold_row = db.scalars(select(Transaction).where(Transaction.type == "ESCROW_HOLD")).one()
    assert (hold_row.amount_cents, hold_row.balance_after_cents) == (-150_000, 50_000)
    assert (hold_row.project_id, hold_row.escrow_id) == (project_id, escrow_id)


def test_hold_with_insufficient_balance_changes_nothing(db: Session) -> None:
    """TC-004-010"""
    client_id = new_user_wallet(db, 100)
    builder_id = new_user_wallet(db)
    project_id = uuid4()
    transactions_before = count_transactions(db)

    with pytest.raises(AppError) as error:
        escrows.hold(db, project_id, client_id, builder_id, 101)

    assert error.value.code == "WALLET_INSUFFICIENT_BALANCE"
    assert error.value.status == 409
    assert balance_of(db, client_id) == 100
    assert escrow_status(db, project_id) is None
    assert count_transactions(db) == transactions_before


def test_hold_rejects_a_non_positive_amount(db: Session) -> None:
    client_id = new_user_wallet(db, 100)
    with pytest.raises(AppError) as error:
        escrows.hold(db, uuid4(), client_id, new_user_wallet(db), 0)
    assert error.value.code == "VALIDATION_FAILED"


def test_hold_twice_for_one_project_is_rejected(db: Session) -> None:
    project = held_project(db, 1_000)
    with pytest.raises(AppError) as error:
        escrows.hold(db, project.project_id, project.client_id, project.builder_id, 1_000)
    assert error.value.code == "CONFLICT"
    assert balance_of(db, project.client_id) == 1_000_000 - 1_000


@pytest.mark.parametrize(("amount", "fee"), [(1, 0), (5, 1), (15, 2), (999_999, 100_000)])
def test_release_pays_builder_and_platform(
    db: Session, platform_wallet: None, amount: int, fee: int
) -> None:
    """TC-004-011"""
    project = held_project(db, amount)
    platform_before = platform_balance(db)

    escrows.release(db, project.project_id)

    assert balance_of(db, project.builder_id) == amount - fee
    assert platform_balance(db) - platform_before == fee
    assert escrow_status(db, project.project_id) == "RELEASED"
    assert count_transactions(db, "ESCROW_RELEASE") == 1
    assert count_transactions(db, "PLATFORM_FEE") == (1 if fee else 0)
    settled_at = db.scalars(select(Escrow.settled_at)).one()
    assert settled_at is not None


def test_release_twice_is_rejected_without_moving_money(db: Session, platform_wallet: None) -> None:
    """TC-004-012"""
    project = held_project(db, 10_000)
    escrows.release(db, project.project_id)
    transactions_before = count_transactions(db)

    with pytest.raises(AppError) as error:
        escrows.release(db, project.project_id)

    assert error.value.code == "ESCROW_NOT_HELD"
    assert balance_of(db, project.builder_id) == 9_000
    assert count_transactions(db) == transactions_before


def test_refund_returns_full_amount_to_client(db: Session) -> None:
    """TC-004-013"""
    project = held_project(db, 150_000, client_balance_cents=200_000)

    escrows.refund(db, project.project_id)

    assert balance_of(db, project.client_id) == 200_000
    assert balance_of(db, project.builder_id) == 0
    assert escrow_status(db, project.project_id) == "REFUNDED"
    refund_row = db.scalars(select(Transaction).where(Transaction.type == "ESCROW_REFUND")).one()
    assert (refund_row.amount_cents, refund_row.balance_after_cents) == (150_000, 200_000)


def test_refund_twice_is_rejected(db: Session) -> None:
    """TC-004-014"""
    project = held_project(db, 5_000)
    escrows.refund(db, project.project_id)
    transactions_before = count_transactions(db)

    with pytest.raises(AppError) as error:
        escrows.refund(db, project.project_id)

    assert error.value.code == "ESCROW_NOT_HELD"
    assert count_transactions(db) == transactions_before


def test_release_after_refund_is_rejected(db: Session, platform_wallet: None) -> None:
    project = held_project(db, 5_000)
    escrows.refund(db, project.project_id)
    with pytest.raises(AppError) as error:
        escrows.release(db, project.project_id)
    assert error.value.code == "ESCROW_NOT_HELD"


def test_release_of_unknown_project_is_rejected(db: Session) -> None:
    with pytest.raises(AppError) as error:
        escrows.release(db, uuid4())
    assert error.value.code == "ESCROW_NOT_HELD"


@pytest.mark.parametrize("operation", ["hold", "release", "refund"])
def test_total_money_is_unchanged_by_escrow_operations(
    db: Session, platform_wallet: None, operation: str
) -> None:
    """TC-004-018"""
    client_id = new_user_wallet(db, 500_000)
    builder_id = new_user_wallet(db)
    project_id = uuid4()
    if operation != "hold":
        escrows.hold(db, project_id, client_id, builder_id, 150_001)
    before = total_money(db)

    if operation == "hold":
        escrows.hold(db, project_id, client_id, builder_id, 150_001)
    elif operation == "release":
        escrows.release(db, project_id)
    else:
        escrows.refund(db, project_id)

    assert total_money(db) == before


def test_hold_rolls_back_with_the_callers_transaction(db: Session) -> None:
    """TC-004-020: the service never commits, so the caller's rollback undoes everything."""
    client_id = committed(lambda session: new_user_wallet(session, 10_000))
    builder_id = committed(new_user_wallet)
    project_id = uuid4()
    transactions_before = count_transactions(db)

    caller_session = get_session_factory()()
    try:
        escrows.hold(caller_session, project_id, client_id, builder_id, 4_000)
        caller_session.rollback()
    finally:
        caller_session.close()

    assert balance_of(db, client_id) == 10_000
    assert escrow_status(db, project_id) is None
    assert count_transactions(db) == transactions_before


@pytest.fixture
def statements() -> Iterator[list[str]]:
    captured: list[str] = []

    def capture(*args: object) -> None:
        captured.append(str(args[2]))

    event.listen(get_engine(), "before_cursor_execute", capture)
    yield captured
    event.remove(get_engine(), "before_cursor_execute", capture)


def test_release_locks_escrow_then_wallets_in_id_order_before_changing_them(
    db: Session, platform_wallet: None, statements: list[str]
) -> None:
    """TC-004-021"""
    project = held_project(db, 10_000)
    statements.clear()

    escrows.release(db, project.project_id)

    def first_index(*parts: str) -> int:
        return next(i for i, sql in enumerate(statements) if all(part in sql for part in parts))

    escrow_lock = first_index("SELECT", "FROM escrows")
    wallet_lock = first_index("FROM wallets", "FOR UPDATE")
    first_write = min(first_index("UPDATE wallets"), first_index("INSERT INTO transactions"))
    assert "FOR UPDATE" in statements[escrow_lock]
    assert "ORDER BY wallets.id" in statements[wallet_lock]
    assert escrow_lock < wallet_lock < first_write
