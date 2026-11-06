"""Account, builder profile and service interface tests (TC-002-014..019, 026, 029)."""

from typing import Any
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event, select
from sqlalchemy.orm import Session

from app.modules.accounts.models import BuilderProfile, RefreshToken, User
from app.modules.accounts.schemas import BuilderProfileInput, PortfolioItemSchema
from app.modules.accounts.service import BuilderService, UserService, verify_password
from app.shared.db import get_engine, session_scope
from app.shared.errors import AppError
from tests.modules.accounts.helpers import (
    DEFAULT_PASSWORD,
    OTHER_PASSWORD,
    bearer_for,
    create_builder_profile_row,
    create_refresh_token_row,
    create_user_row,
    seed_aliases,
)


def test_tc_002_014_update_me_display_name_and_password_invalidates_refresh_tokens(
    client: TestClient,
) -> None:
    """TC-002-014: Correct currentPassword updates hash and revokes existing refresh tokens."""
    with session_scope() as session:
        user = create_user_row(session, email="account@example.com", display_name="Old Name")
        create_refresh_token_row(session, user_id=user.id)
        create_refresh_token_row(session, user_id=user.id)
        headers = bearer_for(user)
        user_id = user.id

    wrong_pw = client.patch(
        "/api/v1/users/me",
        headers=headers,
        json={"currentPassword": "WrongPassword1", "newPassword": OTHER_PASSWORD},
    )
    assert wrong_pw.status_code == 401
    assert wrong_pw.json()["error"]["code"] == "AUTH_INVALID_CREDENTIALS"

    updated = client.patch(
        "/api/v1/users/me",
        headers=headers,
        json={
            "displayName": "Updated Name",
            "currentPassword": DEFAULT_PASSWORD,
            "newPassword": OTHER_PASSWORD,
        },
    )
    assert updated.status_code == 200, updated.text
    assert updated.json()["data"]["displayName"] == "Updated Name"

    me = client.get("/api/v1/users/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["data"]["displayName"] == "Updated Name"

    with session_scope() as session:
        reloaded = session.get(User, user_id)
        tokens = list(session.scalars(select(RefreshToken).where(RefreshToken.user_id == user_id)))
        assert reloaded is not None
        assert verify_password(reloaded.password_hash, OTHER_PASSWORD)
        assert len(tokens) == 2
        assert all(token.revoked_at is not None for token in tokens)


def test_tc_002_015_builder_profile_state_machine_transitions(db: Session) -> None:
    """TC-002-015: New and REJECTED profiles become PENDING on edit; APPROVED stays APPROVED."""
    service = BuilderService()
    new_builder = create_user_row(db, email="b.new@example.com", role="BUILDER")
    pending_builder = create_user_row(db, email="b.pending@example.com", role="BUILDER")
    create_builder_profile_row(db, user_id=pending_builder.id, approval_status="PENDING")
    rejected_builder = create_user_row(db, email="b.rejected@example.com", role="BUILDER")
    create_builder_profile_row(db, user_id=rejected_builder.id, approval_status="REJECTED")
    approved_builder = create_user_row(db, email="b.approved@example.com", role="BUILDER")
    create_builder_profile_row(db, user_id=approved_builder.id, approval_status="APPROVED")

    payload = BuilderProfileInput(
        headline="Grounded RAG & Handoff Builder",
        bio="Configures verified customer support agents.",
        skills=["RAG", "Handoff", "RAG"],
        portfolio=[
            PortfolioItemSchema(
                title="Order Bot",
                description="Handles order lookup and human escalation.",
                url="https://example.com/order-bot",
            )
        ],
    )

    created_out = service.upsert_my_profile(db, new_builder.id, payload)
    pending_out = service.upsert_my_profile(db, pending_builder.id, payload)
    rejected_out = service.upsert_my_profile(db, rejected_builder.id, payload)
    approved_out = service.upsert_my_profile(db, approved_builder.id, payload)

    assert created_out.approval_status == "PENDING"
    assert created_out.skills == ["RAG", "Handoff"]
    assert pending_out.approval_status == "PENDING"
    assert rejected_out.approval_status == "PENDING"
    assert approved_out.approval_status == "APPROVED"


def test_tc_002_016_builder_profile_visibility_by_role_and_status(client: TestClient) -> None:
    """TC-002-016: Client sees APPROVED only; builder sees own; admin sees all."""
    with session_scope() as session:
        aliases = seed_aliases(session)
        rejected_builder = create_user_row(
            session, email="builder.rejected@example.com", role="BUILDER"
        )
        create_builder_profile_row(session, user_id=rejected_builder.id, approval_status="REJECTED")
        client_headers = bearer_for(aliases.client_owner)
        pending_builder_headers = bearer_for(aliases.builder_pending)
        admin_headers = bearer_for(aliases.admin)
        approved_id = aliases.builder_approved.id
        pending_id = aliases.builder_pending.id
        rejected_id = rejected_builder.id
        client_id = aliases.client_owner.id

    # Client sees APPROVED, gets 404 NOT_FOUND for PENDING, REJECTED, or non-builder user.
    ok_client = client.get(f"/api/v1/builders/{approved_id}", headers=client_headers)
    assert ok_client.status_code == 200
    assert ok_client.json()["data"]["approvalStatus"] == "APPROVED"

    for hidden_id in (pending_id, rejected_id, client_id, uuid4()):
        hidden = client.get(f"/api/v1/builders/{hidden_id}", headers=client_headers)
        assert hidden.status_code == 404
        assert hidden.json()["error"]["code"] == "NOT_FOUND"

    # Pending builder views own PENDING profile and APPROVED builders, not another non-approved one.
    own_pending = client.get(f"/api/v1/builders/{pending_id}", headers=pending_builder_headers)
    assert own_pending.status_code == 200
    assert own_pending.json()["data"]["approvalStatus"] == "PENDING"

    other_rejected = client.get(f"/api/v1/builders/{rejected_id}", headers=pending_builder_headers)
    assert other_rejected.status_code == 404

    # Admin can view PENDING and REJECTED profiles.
    admin_pending = client.get(f"/api/v1/builders/{pending_id}", headers=admin_headers)
    admin_rejected = client.get(f"/api/v1/builders/{rejected_id}", headers=admin_headers)
    assert admin_pending.status_code == 200
    assert admin_rejected.status_code == 200


def test_tc_002_018_builder_service_set_approval_updates_status_and_reviewed_at(
    db: Session,
) -> None:
    """TC-002-018: Approving or rejecting updates approval_status and reviewed_at only."""
    service = BuilderService()
    b1 = create_user_row(
        db, email="approve.me@example.com", display_name="Keep Name", role="BUILDER"
    )
    create_builder_profile_row(
        db, user_id=b1.id, headline="Keep Headline", approval_status="PENDING"
    )

    b2 = create_user_row(
        db, email="reject.me@example.com", display_name="Reject Name", role="BUILDER"
    )
    create_builder_profile_row(db, user_id=b2.id, approval_status="PENDING")

    service.set_approval(db, b1.id, approved=True)
    service.set_approval(db, b2.id, approved=False)

    p1 = db.get(BuilderProfile, b1.id)
    p2 = db.get(BuilderProfile, b2.id)
    assert p1 is not None and p1.approval_status == "APPROVED" and p1.reviewed_at is not None
    assert p1.headline == "Keep Headline"
    assert b1.display_name == "Keep Name"
    assert p2 is not None and p2.approval_status == "REJECTED" and p2.reviewed_at is not None

    # Rejecting an already APPROVED builder violates the state machine (CONFLICT).
    with pytest.raises(AppError) as exc_info:
        service.set_approval(db, b1.id, approved=False)
    assert exc_info.value.code == "CONFLICT"


def test_tc_002_019_user_a_cannot_update_user_b_via_patch_users_me(client: TestClient) -> None:
    """TC-002-019: PATCH /users/me acts only on caller; extra target fields are rejected."""
    with session_scope() as session:
        aliases = seed_aliases(session)
        headers_a = bearer_for(aliases.client_owner)
        user_b_id = aliases.client_other.id

    attempt_target = client.patch(
        "/api/v1/users/me",
        headers=headers_a,
        json={"id": str(user_b_id), "displayName": "Hijacked Name"},
    )
    assert attempt_target.status_code == 400
    assert attempt_target.json()["error"]["code"] == "VALIDATION_FAILED"

    valid_self_update = client.patch(
        "/api/v1/users/me",
        headers=headers_a,
        json={"displayName": "Owner Updated"},
    )
    assert valid_self_update.status_code == 200

    with session_scope() as session:
        user_b = session.get(User, user_b_id)
        assert user_b is not None
        assert user_b.display_name == "Client Other"


@pytest.mark.parametrize(
    "invalid_payload",
    [
        {},
        {"currentPassword": DEFAULT_PASSWORD},
        {"newPassword": OTHER_PASSWORD},
    ],
)
def test_tc_002_026_patch_users_me_rejects_empty_body_or_single_password_field(
    client: TestClient,
    invalid_payload: dict[str, Any],
) -> None:
    """TC-002-026: Empty body or single password field returns VALIDATION_FAILED."""
    with session_scope() as session:
        user = create_user_row(session, email="validate.me@example.com", display_name="Stable Name")
        headers = bearer_for(user)
        user_id = user.id
        original_hash = user.password_hash

    resp = client.patch("/api/v1/users/me", headers=headers, json=invalid_payload)
    assert resp.status_code == 400
    assert resp.json()["error"]["code"] == "VALIDATION_FAILED"

    with session_scope() as session:
        unchanged = session.get(User, user_id)
        assert unchanged is not None
        assert unchanged.display_name == "Stable Name"
        assert unchanged.password_hash == original_hash


def test_tc_002_029_get_builder_cards_deduplicates_omits_unknown_and_uses_single_query(
    db: Session,
) -> None:
    """TC-002-029: get_builder_cards deduplicates, omits unknown IDs, and uses one SELECT."""
    aliases = seed_aliases(db)
    service = BuilderService()
    unknown_id = uuid4()

    statements: list[str] = []

    def before_cursor_execute(
        _conn: Any,
        _cursor: Any,
        statement: str,
        _parameters: Any,
        _context: Any,
        _executemany: Any,
    ) -> None:
        if statement.lstrip().upper().startswith("SELECT"):
            statements.append(statement)

    engine = get_engine()
    event.listen(engine, "before_cursor_execute", before_cursor_execute)
    try:
        cards = service.get_builder_cards(
            db,
            [
                aliases.builder_approved.id,
                aliases.builder_pending.id,
                aliases.builder_approved.id,
                unknown_id,
                aliases.client_owner.id,
            ],
        )
    finally:
        event.remove(engine, "before_cursor_execute", before_cursor_execute)

    assert len(statements) == 1
    assert set(cards) == {aliases.builder_approved.id, aliases.builder_pending.id}
    assert cards[aliases.builder_approved.id] == service.get_builder_card(
        db, aliases.builder_approved.id
    )
    assert cards[aliases.builder_pending.id] == service.get_builder_card(
        db, aliases.builder_pending.id
    )


def test_builder_profile_put_endpoint_and_admin_service_helpers(client: TestClient) -> None:
    with session_scope() as session:
        aliases = seed_aliases(session)
        client_headers = bearer_for(aliases.client_owner)
        builder_headers = bearer_for(aliases.builder_pending)
        pending_id = aliases.builder_pending.id

    # Client cannot call PUT /builders/me/profile (403 FORBIDDEN).
    forbidden = client.put(
        "/api/v1/builders/me/profile",
        headers=client_headers,
        json={
            "headline": "Not a builder",
            "skills": ["Support"],
            "portfolio": [],
        },
    )
    assert forbidden.status_code == 403
    assert forbidden.json()["error"]["code"] == "FORBIDDEN"

    # Builder rejects http:// portfolio URL (HTTPS only per AGENTS.md Section 4 / openapi.yaml).
    bad_url = client.put(
        "/api/v1/builders/me/profile",
        headers=builder_headers,
        json={
            "headline": "Builder Headline",
            "skills": ["Support"],
            "portfolio": [
                {
                    "title": "Demo",
                    "description": "Insecure link",
                    "url": "http://example.com/demo",
                }
            ],
        },
    )
    assert bad_url.status_code == 400
    assert bad_url.json()["error"]["code"] == "VALIDATION_FAILED"

    ok = client.put(
        "/api/v1/builders/me/profile",
        headers=builder_headers,
        json={
            "headline": "Updated Builder Headline",
            "bio": "Grounded agent configuration specialist.",
            "skills": ["RAG", "API Actions"],
            "portfolio": [
                {
                    "title": "Helpdesk Assistant",
                    "description": "Answers billing questions from PDF policies.",
                    "url": "https://example.com/helpdesk",
                }
            ],
        },
    )
    assert ok.status_code == 200, ok.text
    assert ok.json()["data"]["headline"] == "Updated Builder Headline"

    with session_scope() as session:
        users_page = UserService().list_users(
            session, role="BUILDER", status="ACTIVE", q="Pending", page=1, page_size=10
        )
        assert users_page.meta.total_items == 1
        assert users_page.data[0].id == pending_id
        assert users_page.data[0].builder_approval_status == "PENDING"

        builders_page = BuilderService().list_builders(
            session, approval_status="APPROVED", page=1, page_size=10
        )
        assert builders_page.meta.total_items == 1

        with pytest.raises(AppError) as exc_info:
            BuilderService().require_approved_builder(session, pending_id)
        assert exc_info.value.code == "BUILDER_NOT_APPROVED"


def test_record_rating_keeps_the_average_exact_over_many_reviews() -> None:
    """Rebuilding the total from the rounded average drifted; the stored sum does not."""
    with session_scope() as session:
        builder = create_user_row(session, email="many.ratings@example.com", role="BUILDER")
        create_builder_profile_row(session, user_id=builder.id)
        for rating in [5, 4, 4] * 100:
            BuilderService().record_rating(session, builder.id, rating)
        profile = session.get(BuilderProfile, builder.id)
        assert profile is not None
        assert (profile.rating_count, profile.rating_sum) == (300, 1300)
        assert float(profile.rating_avg) == 4.33
