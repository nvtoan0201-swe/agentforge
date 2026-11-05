"""Seed data of `accounts` (data-model.md, Section 6)."""

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from app.modules.accounts import repository
from app.modules.accounts.models import BuilderProfile, User
from app.modules.accounts.service import (
    SEED_BUILDER2_ID,
    STUB_ADMIN_ID,
    STUB_BUILDER_ID,
    STUB_CLIENT_ID,
    STUB_CLIENT_OTHER_ID,
    STUB_PENDING_BUILDER_ID,
    hash_password,
)
from app.shared.config import get_settings


@dataclass(frozen=True)
class _SeedBuilderSpec:
    headline: str
    bio: str
    skills: list[str]
    portfolio: list[dict[str, Any]]
    approval_status: str


@dataclass(frozen=True)
class _SeedAccountSpec:
    id: UUID
    email: str
    display_name: str
    role: str
    builder: _SeedBuilderSpec | None = None


SEED_ACCOUNTS: tuple[_SeedAccountSpec, ...] = (
    _SeedAccountSpec(
        id=STUB_ADMIN_ID,
        email="admin@agentforge.test",
        display_name="Platform Admin",
        role="ADMIN",
    ),
    _SeedAccountSpec(
        id=STUB_CLIENT_ID,
        email="client1@agentforge.test",
        display_name="Linh Tran",
        role="CLIENT",
    ),
    _SeedAccountSpec(
        id=STUB_CLIENT_OTHER_ID,
        email="client2@agentforge.test",
        display_name="Minh Nguyen",
        role="CLIENT",
    ),
    _SeedAccountSpec(
        id=STUB_BUILDER_ID,
        email="builder1@agentforge.test",
        display_name="An Pham",
        role="BUILDER",
        builder=_SeedBuilderSpec(
            headline="Customer support and booking AI agent specialist",
            bio=(
                "Builds knowledge-grounded support and appointment assistants for clinics, "
                "retail shops and local service businesses."
            ),
            skills=["Customer Support", "RAG", "Booking", "FAQ"],
            portfolio=[
                {
                    "title": "Clinic Appointment Assistant",
                    "description": "Answers insurance and preparation questions from clinic PDFs.",
                    "url": "https://example.com/portfolio/clinic-assistant",
                }
            ],
            approval_status="APPROVED",
        ),
    ),
    _SeedAccountSpec(
        id=SEED_BUILDER2_ID,
        email="builder2@agentforge.test",
        display_name="Binh Le",
        role="BUILDER",
        builder=_SeedBuilderSpec(
            headline="E-commerce and bakery FAQ agent builder",
            bio=(
                "Designs reliable no-code assistants with clear handoff rules and mock-tested "
                "order lookup actions."
            ),
            skills=["E-commerce", "FAQ", "Order Lookup", "Handoff Design"],
            portfolio=[
                {
                    "title": "Bakery Storefront Assistant",
                    "description": "Handles cake pricing, opening hours and local delivery zones.",
                    "url": "https://example.com/portfolio/bakery-assistant",
                }
            ],
            approval_status="APPROVED",
        ),
    ),
    _SeedAccountSpec(
        id=STUB_PENDING_BUILDER_ID,
        email="builder3@agentforge.test",
        display_name="Chi Vo",
        role="BUILDER",
        builder=_SeedBuilderSpec(
            headline="Internal knowledge-base assistant builder",
            bio="Configures document Q&A agents for small teams onboarding new staff.",
            skills=["Knowledge Base", "Onboarding", "Document Search"],
            portfolio=[],
            approval_status="PENDING",
        ),
    ),
)


def seed(db: Session) -> None:
    """Create the six seed accounts and three builder profiles idempotently."""
    settings = get_settings()
    if settings.seed_password is None:
        raise RuntimeError("SEED_PASSWORD must be configured before seeding accounts.")
    secret = settings.seed_password
    raw_password = secret.get_secret_value() if hasattr(secret, "get_secret_value") else str(secret)
    if not raw_password:
        raise RuntimeError("SEED_PASSWORD must not be empty when seeding accounts.")
    now = datetime.now(UTC)

    for spec in SEED_ACCOUNTS:
        user = repository.get_user_by_email(db, spec.email)
        if user is None:
            user = repository.get_user_by_id(db, spec.id)
        if user is None:
            user = User(
                id=spec.id,
                email=spec.email,
                password_hash=hash_password(raw_password),
                display_name=spec.display_name,
                role=spec.role,
                status="ACTIVE",
            )
            db.add(user)
            db.flush()

        if spec.builder is not None and repository.get_builder_profile(db, user.id) is None:
            reviewed_at = now if spec.builder.approval_status == "APPROVED" else None
            db.add(
                BuilderProfile(
                    user_id=user.id,
                    headline=spec.builder.headline,
                    bio=spec.builder.bio,
                    skills=list(spec.builder.skills),
                    portfolio=[dict(item) for item in spec.builder.portfolio],
                    approval_status=spec.builder.approval_status,
                    reviewed_at=reviewed_at,
                )
            )

    db.flush()
