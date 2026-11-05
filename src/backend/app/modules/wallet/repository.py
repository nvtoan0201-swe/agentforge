"""SQLAlchemy queries on the tables of `wallet` only.

Functions whose name starts with `lock_` take `SELECT ... FOR UPDATE` row locks and refresh the
rows already loaded in the session, so the caller checks the latest committed values.
"""

import uuid
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqlalchemy import BigInteger, Select, cast, func, select, text
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.modules.wallet.models import Escrow, Transaction, Wallet


@dataclass(frozen=True)
class TransactionQuery:
    user_id: UUID | None = None
    wallet_id: UUID | None = None
    project_id: UUID | None = None
    type: str | None = None


@dataclass(frozen=True)
class TransactionRow:
    transaction: Transaction
    user_id: UUID | None


def create_user_wallet(db: Session, user_id: UUID) -> None:
    """Insert a zero-balance USER wallet; does nothing if the user already has one."""
    statement = (
        insert(Wallet)
        .values(id=uuid.uuid4(), user_id=user_id, kind="USER", balance_cents=0)
        .on_conflict_do_nothing(index_elements=[Wallet.user_id])
    )
    db.execute(statement)


def ensure_platform_wallet(db: Session) -> None:
    """Insert the single PLATFORM wallet; does nothing if it already exists."""
    statement = (
        insert(Wallet)
        .values(id=uuid.uuid4(), user_id=None, kind="PLATFORM", balance_cents=0)
        .on_conflict_do_nothing(index_elements=[Wallet.kind], index_where=text("kind = 'PLATFORM'"))
    )
    db.execute(statement)


def get_user_wallet(db: Session, user_id: UUID) -> Wallet | None:
    return db.scalars(select(Wallet).where(Wallet.user_id == user_id)).one_or_none()


def get_user_wallet_id(db: Session, user_id: UUID) -> UUID | None:
    return db.scalars(select(Wallet.id).where(Wallet.user_id == user_id)).one_or_none()


def get_platform_wallet_id(db: Session) -> UUID | None:
    return db.scalars(select(Wallet.id).where(Wallet.kind == "PLATFORM")).one_or_none()


def lock_wallets(db: Session, wallet_ids: list[UUID]) -> dict[UUID, Wallet]:
    """Lock the wallets in ascending id order, so concurrent operations never deadlock."""
    statement = (
        select(Wallet)
        .where(Wallet.id.in_(wallet_ids))
        .order_by(Wallet.id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    return {wallet.id: wallet for wallet in db.scalars(statement)}


def lock_escrow(db: Session, project_id: UUID) -> Escrow | None:
    statement = (
        select(Escrow)
        .where(Escrow.project_id == project_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    return db.scalars(statement).one_or_none()


def escrow_exists(db: Session, project_id: UUID) -> bool:
    statement = select(Escrow.id).where(Escrow.project_id == project_id)
    return db.scalars(statement).first() is not None


def add_escrow(
    db: Session, project_id: UUID, client_id: UUID, builder_id: UUID, amount_cents: int
) -> Escrow:
    escrow = Escrow(
        id=uuid.uuid4(),
        project_id=project_id,
        client_id=client_id,
        builder_id=builder_id,
        amount_cents=amount_cents,
        status="HELD",
    )
    db.add(escrow)
    db.flush()
    return escrow


def settle_escrow(db: Session, escrow: Escrow, status: str, settled_at: datetime) -> None:
    escrow.status = status
    escrow.settled_at = settled_at
    db.flush()


def move_money(
    db: Session,
    wallet: Wallet,
    amount_cents: int,
    transaction_type: str,
    description: str,
    project_id: UUID | None = None,
    escrow_id: UUID | None = None,
) -> None:
    """Change a locked wallet's balance and append its ledger row in one step."""
    wallet.balance_cents += amount_cents
    db.add(
        Transaction(
            id=uuid.uuid4(),
            wallet_id=wallet.id,
            type=transaction_type,
            amount_cents=amount_cents,
            balance_after_cents=wallet.balance_cents,
            project_id=project_id,
            escrow_id=escrow_id,
            description=description,
        )
    )
    db.flush()


def sum_held_for_client(db: Session, client_id: UUID) -> int:
    # PostgreSQL returns SUM(bigint) as numeric; cast it back so Python receives an int.
    total = cast(func.coalesce(func.sum(Escrow.amount_cents), 0), BigInteger)
    statement = select(total).where(Escrow.client_id == client_id, Escrow.status == "HELD")
    return db.scalar(statement) or 0


def _filtered_transactions(query: TransactionQuery) -> Select[Transaction, UUID | None]:
    statement = select(Transaction, Wallet.user_id).join(Wallet, Transaction.wallet_id == Wallet.id)
    if query.wallet_id is not None:
        statement = statement.where(Transaction.wallet_id == query.wallet_id)
    if query.user_id is not None:
        statement = statement.where(Wallet.user_id == query.user_id)
    if query.project_id is not None:
        statement = statement.where(Transaction.project_id == query.project_id)
    if query.type is not None:
        statement = statement.where(Transaction.type == query.type)
    return statement


def list_transactions(
    db: Session, query: TransactionQuery, offset: int, limit: int
) -> tuple[list[TransactionRow], int]:
    """A page of matching transactions, newest first, and the total number of matches."""
    statement = _filtered_transactions(query)
    total = db.scalar(select(func.count()).select_from(statement.subquery())) or 0
    page = statement.order_by(Transaction.created_at.desc(), Transaction.id.desc())
    rows = db.execute(page.offset(offset).limit(limit)).all()
    return [TransactionRow(transaction=row[0], user_id=row[1]) for row in rows], total
