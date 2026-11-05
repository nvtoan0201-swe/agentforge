"""UsageService, the UserRegistered handler, admin listing and database invariants:
TC-004-001, TC-004-002, TC-004-015, TC-004-022, TC-004-023 and the wallet seed."""

from uuid import uuid4

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.accounts.service import (
    STUB_ADMIN_ID,
    STUB_BLOCKED_CLIENT_ID,
    STUB_BUILDER_ID,
    STUB_CLIENT_ID,
    STUB_PENDING_BUILDER_ID,
)
from app.modules.wallet.events import register_handlers
from app.modules.wallet.models import Transaction, Wallet
from app.modules.wallet.seed import SEED_CLIENT_BALANCE_CENTS, seed
from app.modules.wallet.service import (
    EscrowService,
    TransactionFilter,
    UsageService,
    WalletService,
)
from app.shared.errors import AppError
from app.shared.events import UserRegistered, publish
from tests.modules.wallet.helpers import (
    balance_of,
    count_transactions,
    held_project,
    new_user_wallet,
    platform_balance,
)

usage = UsageService()
wallets = WalletService()


def test_user_registered_creates_an_empty_wallet(db: Session) -> None:
    """TC-004-001"""
    register_handlers()
    user_id = uuid4()

    publish(db, UserRegistered(user_id=user_id, role="CLIENT"))

    wallet = db.scalars(select(Wallet).where(Wallet.user_id == user_id)).one()
    assert (wallet.kind, wallet.balance_cents) == ("USER", 0)


def test_handling_the_same_registration_twice_keeps_one_wallet(db: Session) -> None:
    """TC-004-002"""
    register_handlers()
    registered = UserRegistered(user_id=uuid4(), role="BUILDER")

    publish(db, registered)
    publish(db, registered)

    owned = db.scalars(select(Wallet).where(Wallet.user_id == registered.user_id)).all()
    assert len(owned) == 1


def test_can_pay_reads_without_reserving_and_charge_pays_only_the_platform(
    db: Session, platform_wallet: None
) -> None:
    """TC-004-015"""
    client_id = new_user_wallet(db, 12)
    builder_id = new_user_wallet(db)
    project_id = uuid4()
    platform_before = platform_balance(db)

    assert usage.can_pay(db, client_id, 5) is True
    assert balance_of(db, client_id) == 12

    usage.charge_answer(db, client_id, project_id, 5)

    assert balance_of(db, client_id) == 7
    assert platform_balance(db) == platform_before + 5
    assert balance_of(db, builder_id) == 0
    rows = db.scalars(select(Transaction).where(Transaction.project_id == project_id)).all()
    assert sorted((row.type, row.amount_cents) for row in rows) == [
        ("USAGE_CHARGE", -5),
        ("USAGE_REVENUE", 5),
    ]


def test_charge_with_insufficient_balance_changes_nothing(
    db: Session, platform_wallet: None
) -> None:
    client_id = new_user_wallet(db, 4)
    transactions_before = count_transactions(db)

    assert usage.can_pay(db, client_id, 5) is False
    with pytest.raises(AppError) as error:
        usage.charge_answer(db, client_id, uuid4(), 5)

    assert error.value.code == "WALLET_INSUFFICIENT_BALANCE"
    assert balance_of(db, client_id) == 4
    assert count_transactions(db) == transactions_before


def test_a_zero_price_answer_moves_no_money(db: Session, platform_wallet: None) -> None:
    client_id = new_user_wallet(db, 4)
    transactions_before = count_transactions(db)

    usage.charge_answer(db, client_id, uuid4(), 0)

    assert balance_of(db, client_id) == 4
    assert count_transactions(db) == transactions_before


def test_can_pay_is_false_without_a_wallet(db: Session) -> None:
    assert usage.can_pay(db, uuid4(), 1) is False


def test_admin_list_filters_by_type_user_and_project(db: Session, platform_wallet: None) -> None:
    """TC-004-022"""
    first = held_project(db, 1_000)
    second = held_project(db, 2_000)
    EscrowService().release(db, second.project_id)

    def listed(filters: TransactionFilter) -> list[tuple[str, int]]:
        page = wallets.list_all_transactions(db, filters, 1, 100)
        return sorted((item.type, item.amount_cents) for item in page.data)

    assert listed(TransactionFilter(type="ESCROW_HOLD")) == [
        ("ESCROW_HOLD", -2_000),
        ("ESCROW_HOLD", -1_000),
    ]
    assert listed(TransactionFilter(user_id=first.client_id)) == [
        ("ESCROW_HOLD", -1_000),
        ("TOPUP", 1_000_000),
    ]
    assert listed(TransactionFilter(project_id=second.project_id)) == [
        ("ESCROW_HOLD", -2_000),
        ("ESCROW_RELEASE", 1_800),
        ("PLATFORM_FEE", 200),
    ]
    assert listed(TransactionFilter(user_id=second.builder_id, type="ESCROW_RELEASE")) == [
        ("ESCROW_RELEASE", 1_800)
    ]
    assert listed(TransactionFilter(user_id=first.client_id, project_id=second.project_id)) == []


def test_admin_list_shows_platform_rows_without_a_user(db: Session, platform_wallet: None) -> None:
    project = held_project(db, 1_000)
    EscrowService().release(db, project.project_id)

    page = wallets.list_all_transactions(db, TransactionFilter(type="PLATFORM_FEE"), 1, 20)

    assert [(item.user_id, item.amount_cents) for item in page.data] == [(None, 100)]
    assert page.meta.total_items == 1


def test_a_second_platform_wallet_is_rejected(db: Session, platform_wallet: None) -> None:
    """TC-004-023"""
    with pytest.raises(IntegrityError), db.begin_nested():
        db.add(Wallet(id=uuid4(), user_id=None, kind="PLATFORM", balance_cents=0))
        db.flush()


def test_a_second_wallet_for_one_user_is_rejected(db: Session) -> None:
    user_id = new_user_wallet(db)
    with pytest.raises(IntegrityError), db.begin_nested():
        db.add(Wallet(id=uuid4(), user_id=user_id, kind="USER", balance_cents=0))
        db.flush()


def test_a_negative_balance_is_rejected_by_the_database(db: Session) -> None:
    user_id = new_user_wallet(db)
    with pytest.raises(IntegrityError), db.begin_nested():
        wallet = db.scalars(select(Wallet).where(Wallet.user_id == user_id)).one()
        wallet.balance_cents = -1
        db.flush()


def test_seed_funds_clients_once_and_creates_the_platform_wallet(db: Session) -> None:
    seed(db)
    seed(db)

    for client_id in (STUB_CLIENT_ID, STUB_BLOCKED_CLIENT_ID):
        assert balance_of(db, client_id) == SEED_CLIENT_BALANCE_CENTS
    for other_id in (STUB_ADMIN_ID, STUB_BUILDER_ID, STUB_PENDING_BUILDER_ID):
        assert balance_of(db, other_id) == 0
    assert platform_balance(db) == 0
    assert count_transactions(db, "TOPUP") == 2
