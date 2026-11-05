"""Database queries of `accounts` on its own four tables."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import Select, func, or_, select, update
from sqlalchemy.orm import Session

from app.modules.accounts.models import (
    BuilderProfile,
    PasswordResetToken,
    RefreshToken,
    User,
)


def _escape_like(term: str) -> str:
    return term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def get_user_by_id(db: Session, user_id: UUID, *, for_update: bool = False) -> User | None:
    stmt: Select[User] = select(User).where(User.id == user_id)
    if for_update:
        stmt = stmt.with_for_update().execution_options(populate_existing=True)
    return db.scalar(stmt)


def get_user_by_email(db: Session, email: str, *, for_update: bool = False) -> User | None:
    normalized = email.strip().lower()
    stmt: Select[User] = select(User).where(User.email == normalized)
    if for_update:
        stmt = stmt.with_for_update().execution_options(populate_existing=True)
    return db.scalar(stmt)


def get_users_by_ids(db: Session, user_ids: list[UUID]) -> list[User]:
    unique_ids = list(dict.fromkeys(user_ids))
    if not unique_ids:
        return []
    stmt = select(User).where(User.id.in_(unique_ids))
    return list(db.scalars(stmt))


def get_user_with_approval(db: Session, user_id: UUID) -> tuple[User, str | None] | None:
    stmt = (
        select(User, BuilderProfile.approval_status)
        .outerjoin(BuilderProfile, BuilderProfile.user_id == User.id)
        .where(User.id == user_id)
    )
    row = db.execute(stmt).first()
    if row is None:
        return None
    return row[0], row[1]


def list_users_page(
    db: Session,
    *,
    role: str | None,
    status: str | None,
    query: str | None,
    offset: int,
    limit: int,
) -> tuple[list[tuple[User, str | None]], int]:
    filters = []
    if role is not None:
        filters.append(User.role == role)
    if status is not None:
        filters.append(User.status == status)
    if query is not None and query.strip():
        pattern = f"%{_escape_like(query.strip())}%"
        filters.append(
            or_(
                User.email.ilike(pattern, escape="\\"),
                User.display_name.ilike(pattern, escape="\\"),
            )
        )

    count_stmt = select(func.count()).select_from(User).where(*filters)
    total = int(db.scalar(count_stmt) or 0)

    items_stmt = (
        select(User, BuilderProfile.approval_status)
        .outerjoin(BuilderProfile, BuilderProfile.user_id == User.id)
        .where(*filters)
        .order_by(User.created_at.desc(), User.id.asc())
        .offset(offset)
        .limit(limit)
    )
    rows: list[tuple[User, str | None]] = [(row[0], row[1]) for row in db.execute(items_stmt).all()]
    return rows, total


def add_user(db: Session, user: User) -> User:
    db.add(user)
    db.flush()
    return user


def get_refresh_token_by_hash(
    db: Session, token_hash: str, *, for_update: bool = False
) -> RefreshToken | None:
    stmt: Select[RefreshToken] = select(RefreshToken).where(RefreshToken.token_hash == token_hash)
    if for_update:
        stmt = stmt.with_for_update().execution_options(populate_existing=True)
    return db.scalar(stmt)


def add_refresh_token(db: Session, token: RefreshToken) -> RefreshToken:
    db.add(token)
    db.flush()
    return token


def revoke_all_refresh_tokens(db: Session, user_id: UUID, now: datetime) -> None:
    stmt = (
        update(RefreshToken)
        .where(RefreshToken.user_id == user_id, RefreshToken.revoked_at.is_(None))
        .values(revoked_at=now)
        .execution_options(synchronize_session="fetch")
    )
    db.execute(stmt)


def get_reset_token_by_hash(
    db: Session, token_hash: str, *, for_update: bool = False
) -> PasswordResetToken | None:
    stmt: Select[PasswordResetToken] = select(PasswordResetToken).where(
        PasswordResetToken.token_hash == token_hash
    )
    if for_update:
        stmt = stmt.with_for_update().execution_options(populate_existing=True)
    return db.scalar(stmt)


def revoke_usable_reset_tokens(db: Session, user_id: UUID, now: datetime) -> None:
    stmt = (
        update(PasswordResetToken)
        .where(
            PasswordResetToken.user_id == user_id,
            PasswordResetToken.used_at.is_(None),
            PasswordResetToken.revoked_at.is_(None),
        )
        .values(revoked_at=now)
        .execution_options(synchronize_session="fetch")
    )
    db.execute(stmt)


def add_reset_token(db: Session, token: PasswordResetToken) -> PasswordResetToken:
    db.add(token)
    db.flush()
    return token


def get_builder_profile(
    db: Session, user_id: UUID, *, for_update: bool = False
) -> BuilderProfile | None:
    stmt: Select[BuilderProfile] = select(BuilderProfile).where(BuilderProfile.user_id == user_id)
    if for_update:
        stmt = stmt.with_for_update().execution_options(populate_existing=True)
    return db.scalar(stmt)


def get_builder_profile_with_user(db: Session, user_id: UUID) -> tuple[BuilderProfile, User] | None:
    stmt = (
        select(BuilderProfile, User)
        .join(User, User.id == BuilderProfile.user_id)
        .where(BuilderProfile.user_id == user_id, User.role == "BUILDER")
    )
    row = db.execute(stmt).first()
    if row is None:
        return None
    return row[0], row[1]


def get_builder_cards_by_ids(
    db: Session, user_ids: list[UUID]
) -> list[tuple[BuilderProfile, User]]:
    unique_ids = list(dict.fromkeys(user_ids))
    if not unique_ids:
        return []
    stmt = (
        select(BuilderProfile, User)
        .join(User, User.id == BuilderProfile.user_id)
        .where(BuilderProfile.user_id.in_(unique_ids), User.role == "BUILDER")
    )
    return [(row[0], row[1]) for row in db.execute(stmt).all()]


def list_builders_page(
    db: Session,
    *,
    approval_status: str | None,
    offset: int,
    limit: int,
) -> tuple[list[tuple[BuilderProfile, User]], int]:
    filters = [User.role == "BUILDER"]
    if approval_status is not None:
        filters.append(BuilderProfile.approval_status == approval_status)

    count_stmt = (
        select(func.count())
        .select_from(BuilderProfile)
        .join(User, User.id == BuilderProfile.user_id)
        .where(*filters)
    )
    total = int(db.scalar(count_stmt) or 0)

    items_stmt = (
        select(BuilderProfile, User)
        .join(User, User.id == BuilderProfile.user_id)
        .where(*filters)
        .order_by(BuilderProfile.updated_at.desc(), BuilderProfile.user_id.asc())
        .offset(offset)
        .limit(limit)
    )
    rows = [(row[0], row[1]) for row in db.execute(items_stmt).all()]
    return rows, total


def add_builder_profile(db: Session, profile: BuilderProfile) -> BuilderProfile:
    db.add(profile)
    db.flush()
    return profile
