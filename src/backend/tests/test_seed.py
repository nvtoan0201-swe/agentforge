import pytest
from sqlalchemy.orm import Session

from app.shared.ai.fake import FakeEmbedder
from app.shared.config import get_settings
from scripts.seed import SEED_STEPS, run_seed


def test_modules_are_seeded_in_dependency_order() -> None:
    assert [name for name, _ in SEED_STEPS] == [
        "accounts",
        "wallet",
        "requests",
        "proposals",
        "agents",
        "testchat",
        "delivery",
        "admin",
    ]


def test_seed_refuses_to_run_in_production(monkeypatch: pytest.MonkeyPatch) -> None:
    production = get_settings().model_copy(update={"app_env": "production"})
    monkeypatch.setattr("scripts.seed.get_settings", lambda: production)

    with pytest.raises(SystemExit, match="production"):
        run_seed()


def test_seed_runs_twice_on_the_test_database(db: Session, monkeypatch: pytest.MonkeyPatch) -> None:
    settings = get_settings().model_copy(update={"seed_password": "seed-password-1"})
    monkeypatch.setattr("scripts.seed.get_settings", lambda: settings)
    monkeypatch.setattr("app.modules.accounts.seed.get_settings", lambda: settings)
    monkeypatch.setattr("app.modules.agents.seed.get_embedder", FakeEmbedder)

    run_seed()
    run_seed()
