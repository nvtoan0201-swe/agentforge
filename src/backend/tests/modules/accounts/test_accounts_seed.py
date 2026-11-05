"""Seed tests for `accounts` (data-model.md, Section 6)."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.accounts.models import BuilderProfile, User
from app.modules.accounts.seed import seed
from app.shared.config import get_settings
from app.shared.db import session_scope


def test_accounts_seed_creates_six_users_and_three_builder_profiles_idempotently(
    db: Session,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings = get_settings().model_copy(update={"seed_password": "SeedPassword123"})
    monkeypatch.setattr("app.modules.accounts.seed.get_settings", lambda: settings)

    seed(db)
    seed(db)
    db.flush()

    users = {row.email: row for row in db.scalars(select(User))}
    assert set(users) == {
        "admin@agentforge.test",
        "client1@agentforge.test",
        "client2@agentforge.test",
        "builder1@agentforge.test",
        "builder2@agentforge.test",
        "builder3@agentforge.test",
    }
    assert users["admin@agentforge.test"].role == "ADMIN"
    assert users["client1@agentforge.test"].role == "CLIENT"
    assert users["client2@agentforge.test"].role == "CLIENT"
    assert all(user.status == "ACTIVE" for user in users.values())

    profiles = {row.user_id: row for row in db.scalars(select(BuilderProfile))}
    assert len(profiles) == 3
    assert profiles[users["builder1@agentforge.test"].id].approval_status == "APPROVED"
    assert profiles[users["builder2@agentforge.test"].id].approval_status == "APPROVED"
    assert profiles[users["builder3@agentforge.test"].id].approval_status == "PENDING"


def test_accounts_seed_requires_seed_password(
    db: Session,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings = get_settings().model_copy(update={"seed_password": None})
    monkeypatch.setattr("app.modules.accounts.seed.get_settings", lambda: settings)

    with pytest.raises(RuntimeError, match="SEED_PASSWORD"):
        seed(db)


def test_seeded_account_can_sign_in_via_api(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seed_pw = "SeedPassword123"
    settings = get_settings().model_copy(update={"seed_password": seed_pw})
    monkeypatch.setattr("app.modules.accounts.seed.get_settings", lambda: settings)

    with session_scope() as session:
        seed(session)

    response = client.post(
        "/api/v1/auth/login",
        json={"email": "builder1@agentforge.test", "password": seed_pw},
    )
    assert response.status_code == 200, response.text
    payload = response.json()["data"]
    assert payload["user"]["email"] == "builder1@agentforge.test"
    assert payload["user"]["builderApprovalStatus"] == "APPROVED"
