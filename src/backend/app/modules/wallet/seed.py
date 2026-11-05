"""Seed data of `wallet` (data-model.md, Section 6).

Every seed user gets a wallet; clients start with 500,000 cents through a TOPUP transaction and
everyone else with 0. Escrows are not created here: the proposals seed calls `EscrowService` after
it has created the projects.
"""

from collections.abc import Iterator

from sqlalchemy.orm import Session

from app.modules.accounts.service import UserAccount, UserService
from app.modules.wallet import repository
from app.modules.wallet.service import WalletService

SEED_CLIENT_BALANCE_CENTS = 500_000
_USERS_PAGE_SIZE = 100


def _all_users(db: Session) -> Iterator[UserAccount]:
    page = 1
    while True:
        result = UserService().list_users(db, None, None, None, page, _USERS_PAGE_SIZE)
        yield from result.data
        if page >= result.meta.total_pages:
            return
        page += 1


def seed(db: Session) -> None:
    """Create the module's seed rows. Users that already have a wallet are skipped."""
    repository.ensure_platform_wallet(db)
    wallets = WalletService()
    for user in _all_users(db):
        if repository.get_user_wallet_id(db, user.id) is not None:
            continue
        wallets.create_user_wallet(db, user.id)
        if user.role == "CLIENT":
            wallets.top_up(db, user.id, SEED_CLIENT_BALANCE_CENTS)
