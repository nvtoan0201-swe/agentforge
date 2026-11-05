"""Factory and query helpers of the wallet tests (docs/test/004-wallet-tests.md).

Rows written through `committed()` are visible to other sessions (API client, concurrent workers).
Every test that writes data also requests `db`, whose teardown empties all tables.
"""

from collections.abc import Callable
from dataclasses import dataclass
from uuid import UUID, uuid4

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.wallet.models import Escrow, Transaction, Wallet
from app.modules.wallet.service import EscrowService, WalletService
from app.shared.db import session_scope


def committed[T](action: Callable[[Session], T]) -> T:
    """Run `action` in its own session and commit it."""
    with session_scope() as session:
        return action(session)


def new_user_wallet(db: Session, balance_cents: int = 0, user_id: UUID | None = None) -> UUID:
    """Create a user wallet funded through TOPUP transactions; return the user id."""
    owner = user_id or uuid4()
    WalletService().create_user_wallet(db, owner)
    if balance_cents:
        WalletService().top_up(db, owner, balance_cents)
    return owner


def balance_of(db: Session, user_id: UUID) -> int:
    return db.scalars(select(Wallet.balance_cents).where(Wallet.user_id == user_id)).one()


def platform_balance(db: Session) -> int:
    return db.scalars(select(Wallet.balance_cents).where(Wallet.kind == "PLATFORM")).one()


def count_transactions(db: Session, transaction_type: str | None = None) -> int:
    statement = select(func.count()).select_from(Transaction)
    if transaction_type is not None:
        statement = statement.where(Transaction.type == transaction_type)
    return db.scalar(statement) or 0


def escrow_status(db: Session, project_id: UUID) -> str | None:
    return db.scalars(select(Escrow.status).where(Escrow.project_id == project_id)).one_or_none()


def total_money(db: Session) -> int:
    """Every wallet balance plus every HELD escrow (TC-004-018)."""
    wallets = db.scalar(select(func.coalesce(func.sum(Wallet.balance_cents), 0))) or 0
    held = (
        db.scalar(
            select(func.coalesce(func.sum(Escrow.amount_cents), 0)).where(Escrow.status == "HELD")
        )
        or 0
    )
    return int(wallets) + int(held)


@dataclass(frozen=True)
class HeldProject:
    project_id: UUID
    client_id: UUID
    builder_id: UUID
    amount_cents: int


def held_project(
    db: Session, amount_cents: int, client_balance_cents: int = 1_000_000
) -> HeldProject:
    """A client and a builder with wallets and a HELD escrow of `amount_cents`."""
    client_id = new_user_wallet(db, client_balance_cents)
    builder_id = new_user_wallet(db)
    project_id = uuid4()
    EscrowService().hold(db, project_id, client_id, builder_id, amount_cents)
    return HeldProject(project_id, client_id, builder_id, amount_cents)
