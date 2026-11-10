"""`BuilderService.list_builder_profiles`, called by `admin` (007 R2)."""

from sqlalchemy.orm import Session

from app.modules.accounts.service import BuilderService
from tests.modules.accounts.helpers import create_builder_profile_row, create_user_row


def _builders(db: Session) -> None:
    for name, status in (
        ("pending.one", "PENDING"),
        ("pending.two", "PENDING"),
        ("approved", "APPROVED"),
        ("rejected", "REJECTED"),
    ):
        user = create_user_row(db, email=f"{name}@example.com", role="BUILDER")
        create_builder_profile_row(db, user_id=user.id, approval_status=status)  # type: ignore[arg-type]
    create_user_row(db, email="client@example.com", role="CLIENT")


def test_filters_by_each_approval_status(db: Session) -> None:
    _builders(db)
    service = BuilderService()

    assert service.list_builder_profiles(db, "PENDING", 1, 20).meta.total_items == 2
    assert service.list_builder_profiles(db, "APPROVED", 1, 20).meta.total_items == 1
    assert service.list_builder_profiles(db, "REJECTED", 1, 20).meta.total_items == 1
    assert service.list_builder_profiles(db, None, 1, 20).meta.total_items == 4


def test_paginates(db: Session) -> None:
    _builders(db)

    page = BuilderService().list_builder_profiles(db, None, 2, 3)

    assert len(page.data) == 1
    assert (page.meta.page, page.meta.page_size, page.meta.total_pages) == (2, 3, 2)


def test_returns_full_profile_fields(db: Session) -> None:
    user = create_user_row(
        db, email="full@example.com", display_name="Full Profile", role="BUILDER"
    )
    create_builder_profile_row(
        db,
        user_id=user.id,
        bio="Long bio",
        portfolio=[{"title": "Bot", "description": "A support bot", "url": None}],
        approval_status="PENDING",
    )

    profile = BuilderService().list_builder_profiles(db, "PENDING", 1, 20).data[0]

    assert profile.user.id == user.id
    assert profile.user.display_name == "Full Profile"
    assert profile.bio == "Long bio"
    assert profile.portfolio[0].title == "Bot"
    assert profile.approval_status == "PENDING"
    assert profile.updated_at is not None
