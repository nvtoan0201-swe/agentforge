"""The partial unique index must be inferable with generic prepared query plans."""

from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from app.modules.wallet.models import Wallet
from app.modules.wallet.repository import ensure_platform_wallet


def test_platform_wallet_upsert_with_generic_plan_is_idempotent(db: Session) -> None:
    db.execute(text("SET LOCAL plan_cache_mode = force_generic_plan"))
    for _ in range(12):
        ensure_platform_wallet(db)
    assert db.scalar(select(func.count()).select_from(Wallet).where(Wallet.kind == "PLATFORM")) == 1
