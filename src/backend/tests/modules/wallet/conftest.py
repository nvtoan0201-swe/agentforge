import pytest
from sqlalchemy.orm import Session

from app.modules.wallet import repository
from tests.modules.wallet.helpers import committed


@pytest.fixture
def platform_wallet(db: Session) -> None:
    """The migration creates the platform wallet, but `db` teardown empties every table."""
    committed(repository.ensure_platform_wallet)
