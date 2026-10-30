"""Load the demo data of data-model.md, Section 6: `uv run python scripts/seed.py`.

Calls each module's `seed()` in dependency order inside one transaction. Every module's seed is
idempotent, so the script can be run again. It refuses to run when APP_ENV=production.
"""

import logging
import sys
from collections.abc import Callable

from sqlalchemy.orm import Session

from app.modules.accounts.seed import seed as seed_accounts
from app.modules.admin.seed import seed as seed_admin
from app.modules.agents.seed import seed as seed_agents
from app.modules.delivery.seed import seed as seed_delivery
from app.modules.proposals.seed import seed as seed_proposals
from app.modules.requests.seed import seed as seed_requests
from app.modules.testchat.seed import seed as seed_testchat
from app.modules.wallet.seed import seed as seed_wallet
from app.shared.config import get_settings
from app.shared.db import session_scope
from app.shared.logging import configure_logging

logger = logging.getLogger("seed")

SEED_STEPS: tuple[tuple[str, Callable[[Session], None]], ...] = (
    ("accounts", seed_accounts),
    ("wallet", seed_wallet),
    ("requests", seed_requests),
    ("proposals", seed_proposals),
    ("agents", seed_agents),
    ("testchat", seed_testchat),
    ("delivery", seed_delivery),
    ("admin", seed_admin),
)


def run_seed() -> None:
    settings = get_settings()
    if settings.app_env == "production":
        raise SystemExit("Refusing to seed: APP_ENV is production.")
    if settings.seed_password is None:
        raise SystemExit("SEED_PASSWORD is not set in .env.")
    with session_scope() as db:
        for module_name, seed in SEED_STEPS:
            logger.info("Seeding %s", module_name)
            seed(db)
    logger.info("Seed data loaded")


if __name__ == "__main__":
    configure_logging(get_settings().log_level)
    try:
        run_seed()
    except SystemExit as exc:
        logger.error("%s", exc)
        sys.exit(1)
