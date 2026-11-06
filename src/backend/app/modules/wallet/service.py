"""Public interface of `wallet` (modules.md, Section 5.6).

Money rules (data-model.md, Section 3.6; ADR-006):
- Amounts are integer cents. The platform fee is 10% rounded half up; the builder gets the rest.
- Every wallet or escrow row is locked with SELECT ... FOR UPDATE before it is checked and changed,
  and wallets are locked in ascending id order.
- Every balance change appends one `transactions` row with `balance_after_cents`; no row has a zero
  amount, and rows are never updated or deleted.
- No method commits. The caller owns the database transaction (modules.md, Section 7).
"""

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Literal
from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.wallet import repository
from app.modules.wallet.errors import ESCROW_NOT_HELD, WALLET_INSUFFICIENT_BALANCE
from app.modules.wallet.models import Escrow
from app.shared.errors import AppError, ErrorDetail
from app.shared.pagination import Page, PageParams

TransactionType = Literal[
    "TOPUP",
    "ESCROW_HOLD",
    "ESCROW_RELEASE",
    "PLATFORM_FEE",
    "ESCROW_REFUND",
    "USAGE_CHARGE",
    "USAGE_REVENUE",
]

PLATFORM_FEE_PERCENT = 10
MIN_TOP_UP_CENTS = 1
MAX_TOP_UP_CENTS = 1_000_000

DESCRIPTIONS: dict[TransactionType, str] = {
    "TOPUP": "Demo top-up",
    "ESCROW_HOLD": "Payment held in escrow for a project",
    "ESCROW_RELEASE": "Project payment released to you",
    "PLATFORM_FEE": "Platform fee (10%) on a released project payment",
    "ESCROW_REFUND": "Project payment refunded from escrow",
    "USAGE_CHARGE": "Hosted agent answer",
    "USAGE_REVENUE": "Hosted agent answer revenue",
}


@dataclass(frozen=True)
class TransactionFilter:
    user_id: UUID | None = None
    project_id: UUID | None = None
    type: TransactionType | None = None


@dataclass(frozen=True)
class Transaction:
    id: UUID
    user_id: UUID | None
    type: TransactionType
    amount_cents: int
    balance_after_cents: int
    project_id: UUID | None
    description: str
    created_at: datetime


@dataclass(frozen=True)
class WalletSummary:
    balance_cents: int
    held_cents: int


def platform_fee_cents(amount_cents: int) -> int:
    """10% of `amount_cents`, rounded half up, using integers only."""
    return (amount_cents * PLATFORM_FEE_PERCENT + 50) // 100


def _insufficient_balance() -> AppError:
    return AppError(
        WALLET_INSUFFICIENT_BALANCE,
        status=409,
        message="Your wallet balance is too low. Please top up and try again.",
    )


def _escrow_not_held() -> AppError:
    return AppError(
        ESCROW_NOT_HELD,
        status=409,
        message="The payment for this project was already released or refunded.",
    )


def _invalid_amount(issue: str) -> AppError:
    return AppError("VALIDATION_FAILED", details=[ErrorDetail(field="amountCents", issue=issue)])


def _require_positive(amount_cents: int) -> None:
    if amount_cents <= 0:
        raise _invalid_amount("Must be greater than 0.")


def _user_wallet_id(db: Session, user_id: UUID) -> UUID:
    wallet_id = repository.get_user_wallet_id(db, user_id)
    if wallet_id is None:
        raise AppError("NOT_FOUND", message="The wallet was not found.")
    return wallet_id


def _platform_wallet_id(db: Session) -> UUID:
    wallet_id = repository.get_platform_wallet_id(db)
    if wallet_id is None:
        raise RuntimeError("The platform wallet is missing. Run `alembic upgrade head`.")
    return wallet_id


def _lock_held_escrow(db: Session, project_id: UUID) -> Escrow:
    escrow = repository.lock_escrow(db, project_id)
    if escrow is None or escrow.status != "HELD":
        raise _escrow_not_held()
    return escrow


def _to_transaction(row: repository.TransactionRow) -> Transaction:
    transaction = row.transaction
    return Transaction(
        id=transaction.id,
        user_id=row.user_id,
        type=transaction.type,  # type: ignore[arg-type]  # guarded by the CHECK constraint
        amount_cents=transaction.amount_cents,
        balance_after_cents=transaction.balance_after_cents,
        project_id=transaction.project_id,
        description=transaction.description,
        created_at=transaction.created_at,
    )


def _transaction_page(
    db: Session, query: repository.TransactionQuery, page: int, page_size: int
) -> Page[Transaction]:
    params = PageParams(page=page, page_size=page_size)
    rows, total = repository.list_transactions(db, query, params.offset, params.page_size)
    return Page[Transaction].build([_to_transaction(row) for row in rows], total, params)


class EscrowService:
    """Called only by `proposals`, inside the transaction that changes the project status."""

    def hold(
        self, db: Session, project_id: UUID, client_id: UUID, builder_id: UUID, amount_cents: int
    ) -> UUID:
        """Move `amount_cents` from the client's wallet into a new HELD escrow."""
        _require_positive(amount_cents)
        client_wallet_id = _user_wallet_id(db, client_id)
        client_wallet = repository.lock_wallets(db, [client_wallet_id])[client_wallet_id]
        if client_wallet.balance_cents < amount_cents:
            raise _insufficient_balance()
        try:
            # The unique project_id of `escrows` decides between two holds for one project.
            with db.begin_nested():
                escrow = repository.add_escrow(db, project_id, client_id, builder_id, amount_cents)
        except IntegrityError as exc:
            raise AppError("CONFLICT", message="This project already has an escrow.") from exc
        repository.move_money(
            db,
            client_wallet,
            -amount_cents,
            "ESCROW_HOLD",
            DESCRIPTIONS["ESCROW_HOLD"],
            project_id=project_id,
            escrow_id=escrow.id,
        )
        return escrow.id

    def release(self, db: Session, project_id: UUID) -> None:
        """Pay the builder the amount minus the fee and the platform the fee."""
        escrow = _lock_held_escrow(db, project_id)
        fee_cents = platform_fee_cents(escrow.amount_cents)
        builder_wallet_id = _user_wallet_id(db, escrow.builder_id)
        platform_wallet_id = _platform_wallet_id(db)
        wallets = repository.lock_wallets(db, [builder_wallet_id, platform_wallet_id])
        repository.move_money(
            db,
            wallets[builder_wallet_id],
            escrow.amount_cents - fee_cents,
            "ESCROW_RELEASE",
            DESCRIPTIONS["ESCROW_RELEASE"],
            project_id=project_id,
            escrow_id=escrow.id,
        )
        if fee_cents > 0:
            repository.move_money(
                db,
                wallets[platform_wallet_id],
                fee_cents,
                "PLATFORM_FEE",
                DESCRIPTIONS["PLATFORM_FEE"],
                project_id=project_id,
                escrow_id=escrow.id,
            )
        repository.settle_escrow(db, escrow, "RELEASED", datetime.now(UTC))

    def refund(self, db: Session, project_id: UUID) -> None:
        """Return the full held amount to the client."""
        escrow = _lock_held_escrow(db, project_id)
        client_wallet_id = _user_wallet_id(db, escrow.client_id)
        client_wallet = repository.lock_wallets(db, [client_wallet_id])[client_wallet_id]
        repository.move_money(
            db,
            client_wallet,
            escrow.amount_cents,
            "ESCROW_REFUND",
            DESCRIPTIONS["ESCROW_REFUND"],
            project_id=project_id,
            escrow_id=escrow.id,
        )
        repository.settle_escrow(db, escrow, "REFUNDED", datetime.now(UTC))


class WalletService:
    def create_user_wallet(self, db: Session, user_id: UUID) -> None:
        """Create a zero-balance wallet; safe to call again for the same user."""
        repository.create_user_wallet(db, user_id)

    def get_wallet(self, db: Session, user_id: UUID) -> WalletSummary:
        wallet = repository.get_user_wallet(db, user_id)
        if wallet is None:
            raise AppError("NOT_FOUND", message="The wallet was not found.")
        held_cents = repository.sum_held_for_client(db, user_id)
        return WalletSummary(balance_cents=wallet.balance_cents, held_cents=held_cents)

    def top_up(self, db: Session, user_id: UUID, amount_cents: int) -> WalletSummary:
        """Add demo money to a client's wallet (1 to 1,000,000 cents)."""
        if not MIN_TOP_UP_CENTS <= amount_cents <= MAX_TOP_UP_CENTS:
            raise _invalid_amount(
                f"Must be between {MIN_TOP_UP_CENTS} and {MAX_TOP_UP_CENTS} cents."
            )
        wallet_id = _user_wallet_id(db, user_id)
        wallet = repository.lock_wallets(db, [wallet_id])[wallet_id]
        repository.move_money(db, wallet, amount_cents, "TOPUP", DESCRIPTIONS["TOPUP"])
        return self.get_wallet(db, user_id)

    def list_my_transactions(
        self,
        db: Session,
        user_id: UUID,
        transaction_type: TransactionType | None,
        page: int,
        page_size: int,
    ) -> Page[Transaction]:
        """The user's own transactions, newest first."""
        query = repository.TransactionQuery(user_id=user_id, type=transaction_type)
        return _transaction_page(db, query, page, page_size)

    def list_all_transactions(
        self, db: Session, filters: TransactionFilter, page: int, page_size: int
    ) -> Page[Transaction]:
        """Every transaction, including the platform wallet's, newest first. Called by `admin`."""
        query = repository.TransactionQuery(
            user_id=filters.user_id, project_id=filters.project_id, type=filters.type
        )
        return _transaction_page(db, query, page, page_size)


class UsageService:
    """Called by `delivery` to charge the client for each hosted-agent answer."""

    def can_pay(self, db: Session, client_id: UUID, amount_cents: int) -> bool:
        """Read-only check; it reserves nothing, so `charge_answer` checks again under lock."""
        if amount_cents < 0:
            raise _invalid_amount("Must not be negative.")
        wallet = repository.get_user_wallet(db, client_id)
        return wallet is not None and wallet.balance_cents >= amount_cents

    def charge_answer(
        self, db: Session, client_id: UUID, project_id: UUID, amount_cents: int
    ) -> None:
        """Debit the client and credit the platform. A zero price moves no money."""
        if amount_cents < 0:
            raise _invalid_amount("Must not be negative.")
        if amount_cents == 0:
            return
        client_wallet_id = _user_wallet_id(db, client_id)
        platform_wallet_id = _platform_wallet_id(db)
        wallets = repository.lock_wallets(db, [client_wallet_id, platform_wallet_id])
        client_wallet = wallets[client_wallet_id]
        if client_wallet.balance_cents < amount_cents:
            raise _insufficient_balance()
        repository.move_money(
            db,
            client_wallet,
            -amount_cents,
            "USAGE_CHARGE",
            DESCRIPTIONS["USAGE_CHARGE"],
            project_id=project_id,
        )
        repository.move_money(
            db,
            wallets[platform_wallet_id],
            amount_cents,
            "USAGE_REVENUE",
            DESCRIPTIONS["USAGE_REVENUE"],
            project_id=project_id,
        )
