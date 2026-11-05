"""Domain event handlers of `wallet` (modules.md, Section 6)."""

from sqlalchemy.orm import Session

from app.modules.wallet.service import WalletService
from app.shared.events import UserRegistered, subscribe


def create_wallet_for_new_user(db: Session, event: UserRegistered) -> None:
    """Give every new user an empty wallet. Handling the same event twice is harmless."""
    WalletService().create_user_wallet(db, event.user_id)


def register_handlers() -> None:
    """Called once by `app.main` at start-up."""
    subscribe(UserRegistered, create_wallet_for_new_user)
