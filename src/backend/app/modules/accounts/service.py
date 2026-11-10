"""Business rules and public service interfaces of `accounts` (modules.md, Section 5.1)."""

import hashlib
import logging
import secrets
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any, Literal, cast
from uuid import NAMESPACE_URL, UUID, uuid5

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.accounts import repository
from app.modules.accounts.errors import (
    builder_not_approved_error,
    email_taken_error,
    invalid_credentials_error,
    refresh_invalid_error,
    reset_token_invalid_error,
    user_blocked_error,
)
from app.modules.accounts.models import (
    BuilderProfile,
    PasswordResetToken,
    RefreshToken,
    User,
)
from app.modules.accounts.schemas import (
    AuthResultOut,
    BuilderProfileInput,
    BuilderProfileOut,
    ForgotPasswordInput,
    LoginInput,
    MeOut,
    PortfolioItemOut,
    RegisterInput,
    ResetPasswordInput,
    UpdateMeInput,
    UserSummaryOut,
)
from app.shared.config import get_settings
from app.shared.errors import AppError, ErrorDetail
from app.shared.events import UserRegistered, publish
from app.shared.pagination import Page, PageParams

if TYPE_CHECKING:
    from app.shared.auth import CurrentUser

logger = logging.getLogger(__name__)

Role = Literal["CLIENT", "BUILDER", "ADMIN"]
UserStatus = Literal["ACTIVE", "BLOCKED"]
ApprovalStatus = Literal["PENDING", "APPROVED", "REJECTED"]

FAILED_LOGIN_WINDOW = timedelta(minutes=15)
ACCOUNT_LOCK_DURATION = timedelta(minutes=15)
FAILED_LOGIN_THRESHOLD = 5
RESET_TOKEN_LIFETIME = timedelta(minutes=30)

# Stable IDs kept for seed records and cross-module test fixtures.
STUB_ADMIN_ID = UUID("00000000-0000-4000-8000-000000000001")
STUB_CLIENT_ID = UUID("00000000-0000-4000-8000-000000000002")
STUB_BUILDER_ID = UUID("00000000-0000-4000-8000-000000000003")
STUB_PENDING_BUILDER_ID = UUID("00000000-0000-4000-8000-000000000004")
STUB_BLOCKED_CLIENT_ID = UUID("00000000-0000-4000-8000-000000000005")
STUB_CLIENT_OTHER_ID = UUID("00000000-0000-4000-8000-000000000006")
SEED_BUILDER2_ID = uuid5(NAMESPACE_URL, "agentforge:user:builder2")

_PASSWORD_HASHER = PasswordHasher()
# Fixed dummy Argon2id hash verified on unknown-email sign-in to equalize password work.
_DUMMY_PASSWORD_HASH = _PASSWORD_HASHER.hash("agentforge-dummy-timing-password-1")


def _utc_now() -> datetime:
    return datetime.now(UTC)


def hash_password(password: str) -> str:
    return _PASSWORD_HASHER.hash(password)


def verify_password(password_hash: str, password: str) -> bool:
    try:
        return _PASSWORD_HASHER.verify(password_hash, password)
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False


def generate_opaque_token() -> str:
    return secrets.token_urlsafe(32)


def hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class UserSummary:
    id: UUID
    display_name: str
    role: Role
    status: UserStatus


@dataclass(frozen=True)
class UserAccount:
    """Fields of the `Me` schema in openapi.yaml."""

    id: UUID
    email: str
    display_name: str
    role: Role
    status: UserStatus
    builder_approval_status: ApprovalStatus | None
    created_at: datetime


@dataclass(frozen=True)
class BuilderCard:
    user: UserSummary
    headline: str
    skills: list[str]
    rating_avg: float
    rating_count: int


@dataclass(frozen=True)
class IssuedSession:
    auth_result: AuthResultOut
    refresh_token: str


def _to_summary(user: User) -> UserSummary:
    return UserSummary(
        id=user.id,
        display_name=user.display_name,
        role=cast(Role, user.role),
        status=cast(UserStatus, user.status),
    )


def _to_user_account(user: User, approval_status: str | None) -> UserAccount:
    builder_status = (
        cast(ApprovalStatus, approval_status)
        if user.role == "BUILDER" and approval_status is not None
        else None
    )
    return UserAccount(
        id=user.id,
        email=user.email,
        display_name=user.display_name,
        role=cast(Role, user.role),
        status=cast(UserStatus, user.status),
        builder_approval_status=builder_status,
        created_at=user.created_at,
    )


def _to_me_out(user: User, approval_status: str | None) -> MeOut:
    account = _to_user_account(user, approval_status)
    return MeOut(
        id=account.id,
        email=account.email,
        display_name=account.display_name,
        role=account.role,
        status=account.status,
        builder_approval_status=account.builder_approval_status,
        created_at=account.created_at,
    )


def _to_builder_card(profile: BuilderProfile, user: User) -> BuilderCard:
    return BuilderCard(
        user=_to_summary(user),
        headline=profile.headline,
        skills=list(profile.skills),
        rating_avg=float(profile.rating_avg),
        rating_count=profile.rating_count,
    )


def _to_builder_profile_out(profile: BuilderProfile, user: User) -> BuilderProfileOut:
    portfolio_items = [
        PortfolioItemOut(
            title=str(item.get("title", "")),
            description=str(item.get("description", "")),
            url=cast(str | None, item.get("url")),
        )
        for item in profile.portfolio
    ]
    return BuilderProfileOut(
        user=UserSummaryOut(
            id=user.id,
            display_name=user.display_name,
            role=cast(Role, user.role),
        ),
        headline=profile.headline,
        bio=profile.bio,
        skills=list(profile.skills),
        portfolio=portfolio_items,
        approval_status=cast(ApprovalStatus, profile.approval_status),
        rating_avg=float(profile.rating_avg),
        rating_count=profile.rating_count,
        updated_at=profile.updated_at,
    )


def _clear_login_failures(user: User) -> None:
    user.failed_login_count = 0
    user.failed_login_window_started_at = None
    user.locked_until = None


def _apply_profile_edit(
    profile: BuilderProfile,
    body: BuilderProfileInput,
    deduped_skills: list[str],
    bio: str | None,
    portfolio_json: list[dict[str, Any]],
    current_time: datetime,
) -> None:
    profile.headline = body.headline
    profile.bio = bio
    profile.skills = deduped_skills
    profile.portfolio = portfolio_json
    if profile.approval_status == "REJECTED":
        profile.approval_status = "PENDING"
    profile.updated_at = current_time


def _issue_session(
    db: Session,
    user: User,
    approval_status: str | None,
    now: datetime,
) -> tuple[IssuedSession, RefreshToken]:
    from app.shared.auth import create_access_token

    settings = get_settings()
    raw_refresh = generate_opaque_token()
    refresh_row = RefreshToken(
        user_id=user.id,
        token_hash=hash_token(raw_refresh),
        expires_at=now + timedelta(days=settings.jwt_refresh_ttl_days),
    )
    repository.add_refresh_token(db, refresh_row)
    access = create_access_token(user.id, cast(Role, user.role), now=now)
    result = AuthResultOut(
        access_token=access.token,
        expires_in=access.expires_in,
        user=_to_me_out(user, approval_status),
    )
    return IssuedSession(auth_result=result, refresh_token=raw_refresh), refresh_row


class AuthService:
    def register(
        self,
        db: Session,
        body: RegisterInput,
        *,
        now: datetime | None = None,
    ) -> IssuedSession:
        current_time = now or _utc_now()
        if repository.get_user_by_email(db, body.email) is not None:
            raise email_taken_error()

        user = User(
            email=body.email,
            password_hash=hash_password(body.password),
            display_name=body.display_name,
            role=body.role,
            status="ACTIVE",
        )
        try:
            with db.begin_nested():
                repository.add_user(db, user)
        except IntegrityError as exc:
            raise email_taken_error() from exc

        publish(db, UserRegistered(user_id=user.id, role=body.role))
        issued, _ = _issue_session(db, user, None, current_time)
        return issued

    def login(
        self,
        db: Session,
        body: LoginInput,
        *,
        now: datetime | None = None,
    ) -> IssuedSession:
        current_time = now or _utc_now()
        candidate = repository.get_user_by_email(db, body.email)
        if candidate is None:
            verify_password(_DUMMY_PASSWORD_HASH, body.password)
            raise invalid_credentials_error()

        password_ok = verify_password(candidate.password_hash, body.password)
        user = repository.get_user_by_id(db, candidate.id, for_update=True)
        if user is None:
            raise invalid_credentials_error()

        # While the lock is active every attempt gets the generic error, even the correct password,
        # so the response cannot tell an attacker whether a guess was right.
        if user.locked_until is not None and user.locked_until > current_time:
            raise invalid_credentials_error()

        if not password_ok:
            lock_expired = user.locked_until is not None and user.locked_until <= current_time
            window_expired = (
                user.failed_login_window_started_at is None
                or current_time - user.failed_login_window_started_at >= FAILED_LOGIN_WINDOW
            )
            if lock_expired or window_expired:
                _clear_login_failures(user)
                user.failed_login_window_started_at = current_time
                user.failed_login_count = 1
            else:
                user.failed_login_count += 1
                if user.failed_login_count >= FAILED_LOGIN_THRESHOLD:
                    user.locked_until = current_time + ACCOUNT_LOCK_DURATION

            db.flush()
            db.commit()
            raise invalid_credentials_error()

        if user.status == "BLOCKED":
            raise user_blocked_error()

        _clear_login_failures(user)
        profile = repository.get_builder_profile(db, user.id) if user.role == "BUILDER" else None
        issued, _ = _issue_session(
            db,
            user,
            profile.approval_status if profile is not None else None,
            current_time,
        )
        return issued

    def refresh(
        self,
        db: Session,
        raw_refresh_token: str | None,
        *,
        now: datetime | None = None,
    ) -> IssuedSession:
        current_time = now or _utc_now()
        if not raw_refresh_token:
            raise refresh_invalid_error()

        token_hash = hash_token(raw_refresh_token)
        unlocked_token = repository.get_refresh_token_by_hash(db, token_hash, for_update=False)
        if unlocked_token is None:
            raise refresh_invalid_error()

        # Lock order: users first, then refresh_tokens (auth-and-permissions.md, Section 2.2).
        user = repository.get_user_by_id(db, unlocked_token.user_id, for_update=True)
        if user is None:
            raise refresh_invalid_error()

        token_row = repository.get_refresh_token_by_hash(db, token_hash, for_update=True)
        if token_row is None:
            raise refresh_invalid_error()

        if token_row.revoked_at is not None:
            repository.revoke_all_refresh_tokens(db, user.id, current_time)
            db.flush()
            db.commit()
            raise refresh_invalid_error()

        if token_row.expires_at <= current_time:
            raise refresh_invalid_error()

        if user.status == "BLOCKED":
            repository.revoke_all_refresh_tokens(db, user.id, current_time)
            db.flush()
            db.commit()
            raise user_blocked_error()

        profile = repository.get_builder_profile(db, user.id) if user.role == "BUILDER" else None
        issued, replacement = _issue_session(
            db,
            user,
            profile.approval_status if profile is not None else None,
            current_time,
        )
        token_row.revoked_at = current_time
        token_row.replaced_by_id = replacement.id
        db.flush()
        return issued

    def logout(
        self,
        db: Session,
        raw_refresh_token: str | None,
        *,
        now: datetime | None = None,
    ) -> None:
        if not raw_refresh_token:
            return
        current_time = now or _utc_now()
        token_hash = hash_token(raw_refresh_token)
        unlocked_token = repository.get_refresh_token_by_hash(db, token_hash, for_update=False)
        if unlocked_token is None:
            return

        user = repository.get_user_by_id(db, unlocked_token.user_id, for_update=True)
        if user is None:
            return
        token_row = repository.get_refresh_token_by_hash(db, token_hash, for_update=True)
        if token_row is not None and token_row.revoked_at is None:
            token_row.revoked_at = current_time
            db.flush()

    def forgot_password(
        self,
        db: Session,
        body: ForgotPasswordInput,
        *,
        now: datetime | None = None,
    ) -> None:
        current_time = now or _utc_now()
        unlocked_user = repository.get_user_by_email(db, body.email)
        if unlocked_user is None:
            return

        user = repository.get_user_by_id(db, unlocked_user.id, for_update=True)
        if user is None:
            return

        repository.revoke_usable_reset_tokens(db, user.id, current_time)
        raw_token = generate_opaque_token()
        reset_row = PasswordResetToken(
            user_id=user.id,
            token_hash=hash_token(raw_token),
            expires_at=current_time + RESET_TOKEN_LIFETIME,
        )
        repository.add_reset_token(db, reset_row)

        settings = get_settings()
        if settings.app_env == "development":
            reset_link = f"{settings.frontend_url.rstrip('/')}/reset-password?token={raw_token}"
            logger.info("Password reset link for %s: %s", user.email, reset_link)

    def reset_password(
        self,
        db: Session,
        body: ResetPasswordInput,
        *,
        now: datetime | None = None,
    ) -> None:
        current_time = now or _utc_now()
        token_hash = hash_token(body.token)
        unlocked_token = repository.get_reset_token_by_hash(db, token_hash, for_update=False)
        if unlocked_token is None:
            raise reset_token_invalid_error()

        # Lock order: users first, then password_reset_tokens.
        user = repository.get_user_by_id(db, unlocked_token.user_id, for_update=True)
        if user is None:
            raise reset_token_invalid_error()

        token_row = repository.get_reset_token_by_hash(db, token_hash, for_update=True)
        if (
            token_row is None
            or token_row.used_at is not None
            or token_row.revoked_at is not None
            or token_row.expires_at <= current_time
        ):
            raise reset_token_invalid_error()

        user.password_hash = hash_password(body.new_password)
        _clear_login_failures(user)
        token_row.used_at = current_time
        repository.revoke_usable_reset_tokens(db, user.id, current_time)
        repository.revoke_all_refresh_tokens(db, user.id, current_time)
        db.flush()


class UserService:
    def get_user(self, db: Session, user_id: UUID) -> UserSummary:
        user = repository.get_user_by_id(db, user_id)
        if user is None:
            raise AppError("NOT_FOUND")
        return _to_summary(user)

    def get_users(self, db: Session, user_ids: list[UUID]) -> dict[UUID, UserSummary]:
        rows = repository.get_users_by_ids(db, user_ids)
        return {row.id: _to_summary(row) for row in rows}

    def get_me(self, db: Session, user_id: UUID) -> MeOut:
        found = repository.get_user_with_approval(db, user_id)
        if found is None:
            raise AppError("NOT_FOUND")
        user, approval_status = found
        return _to_me_out(user, approval_status)

    def update_me(
        self,
        db: Session,
        user_id: UUID,
        body: UpdateMeInput,
        *,
        now: datetime | None = None,
    ) -> MeOut:
        current_time = now or _utc_now()
        user = repository.get_user_by_id(db, user_id, for_update=True)
        if user is None:
            raise AppError("NOT_FOUND")

        if body.current_password is not None and body.new_password is not None:
            if not verify_password(user.password_hash, body.current_password):
                raise invalid_credentials_error("The current password is incorrect.")
            user.password_hash = hash_password(body.new_password)
            _clear_login_failures(user)
            repository.revoke_all_refresh_tokens(db, user.id, current_time)

        if body.display_name is not None:
            user.display_name = body.display_name

        user.updated_at = current_time
        db.flush()
        profile = repository.get_builder_profile(db, user.id) if user.role == "BUILDER" else None
        return _to_me_out(user, profile.approval_status if profile is not None else None)

    def list_users(
        self,
        db: Session,
        role: str | None,
        status: str | None,
        q: str | None,
        page: int,
        page_size: int,
    ) -> Page[UserAccount]:
        params = PageParams(page=page, page_size=page_size)
        rows, total = repository.list_users_page(
            db,
            role=role,
            status=status,
            query=q,
            offset=params.offset,
            limit=params.page_size,
        )
        items = [_to_user_account(user, approval) for user, approval in rows]
        return Page[UserAccount].build(items, total, params)

    def block_user(self, db: Session, user_id: UUID) -> None:
        current_time = _utc_now()
        user = repository.get_user_by_id(db, user_id, for_update=True)
        if user is None:
            raise AppError("NOT_FOUND")
        user.status = "BLOCKED"
        user.updated_at = current_time
        repository.revoke_all_refresh_tokens(db, user.id, current_time)
        db.flush()

    def unblock_user(self, db: Session, user_id: UUID) -> None:
        current_time = _utc_now()
        user = repository.get_user_by_id(db, user_id, for_update=True)
        if user is None:
            raise AppError("NOT_FOUND")
        user.status = "ACTIVE"
        user.updated_at = current_time
        db.flush()


class BuilderService:
    def require_approved_builder(self, db: Session, user_id: UUID) -> None:
        user = repository.get_user_by_id(db, user_id)
        if user is None:
            raise AppError("NOT_FOUND")
        if user.role != "BUILDER":
            raise AppError("FORBIDDEN")
        profile = repository.get_builder_profile(db, user_id)
        if profile is None or profile.approval_status != "APPROVED":
            raise builder_not_approved_error()

    def upsert_my_profile(
        self,
        db: Session,
        user_id: UUID,
        body: BuilderProfileInput,
        *,
        now: datetime | None = None,
    ) -> BuilderProfileOut:
        current_time = now or _utc_now()
        user = repository.get_user_by_id(db, user_id)
        if user is None:
            raise AppError("NOT_FOUND")
        if user.role != "BUILDER":
            raise AppError("FORBIDDEN")

        deduped_skills = list(dict.fromkeys(body.skills))
        bio = body.bio if body.bio else None
        portfolio_json: list[dict[str, Any]] = [
            item.model_dump(by_alias=True) for item in body.portfolio
        ]

        profile = repository.get_builder_profile(db, user_id, for_update=True)
        if profile is None:
            candidate = BuilderProfile(
                user_id=user_id,
                headline=body.headline,
                bio=bio,
                skills=deduped_skills,
                portfolio=portfolio_json,
                approval_status="PENDING",
                created_at=current_time,
                updated_at=current_time,
            )
            try:
                with db.begin_nested():
                    profile = repository.add_builder_profile(db, candidate)
            except IntegrityError:
                profile = repository.get_builder_profile(db, user_id, for_update=True)
                if profile is None:
                    raise
                _apply_profile_edit(
                    profile, body, deduped_skills, bio, portfolio_json, current_time
                )
                db.flush()
        else:
            _apply_profile_edit(profile, body, deduped_skills, bio, portfolio_json, current_time)
            db.flush()

        return _to_builder_profile_out(profile, user)

    def get_profile_for_viewer(
        self,
        db: Session,
        viewer: "CurrentUser",
        target_user_id: UUID,
    ) -> BuilderProfileOut:
        found = repository.get_builder_profile_with_user(db, target_user_id)
        if found is None:
            raise AppError("NOT_FOUND")
        profile, user = found

        if viewer.role == "ADMIN":
            return _to_builder_profile_out(profile, user)
        if viewer.role == "BUILDER" and viewer.id == target_user_id:
            return _to_builder_profile_out(profile, user)
        if profile.approval_status == "APPROVED":
            return _to_builder_profile_out(profile, user)
        raise AppError("NOT_FOUND")

    def get_builder_card(self, db: Session, user_id: UUID) -> BuilderCard:
        found = repository.get_builder_profile_with_user(db, user_id)
        if found is None:
            raise AppError("NOT_FOUND")
        profile, user = found
        return _to_builder_card(profile, user)

    def get_builder_cards(self, db: Session, user_ids: list[UUID]) -> dict[UUID, BuilderCard]:
        rows = repository.get_builder_cards_by_ids(db, user_ids)
        return {profile.user_id: _to_builder_card(profile, user) for profile, user in rows}

    def list_builders(
        self,
        db: Session,
        approval_status: str | None,
        page: int,
        page_size: int,
    ) -> Page[BuilderCard]:
        params = PageParams(page=page, page_size=page_size)
        rows, total = repository.list_builders_page(
            db,
            approval_status=approval_status,
            offset=params.offset,
            limit=params.page_size,
        )
        items = [_to_builder_card(profile, user) for profile, user in rows]
        return Page[BuilderCard].build(items, total, params)

    def list_builder_profiles(
        self,
        db: Session,
        approval_status: str | None,
        page: int,
        page_size: int,
    ) -> Page[BuilderProfileOut]:
        """Full profiles in the order of `list_builders`. Called by `admin`."""
        params = PageParams(page=page, page_size=page_size)
        rows, total = repository.list_builders_page(
            db,
            approval_status=approval_status,
            offset=params.offset,
            limit=params.page_size,
        )
        items = [_to_builder_profile_out(profile, user) for profile, user in rows]
        return Page[BuilderProfileOut].build(items, total, params)

    def set_approval(self, db: Session, user_id: UUID, approved: bool) -> None:
        current_time = _utc_now()
        user = repository.get_user_by_id(db, user_id)
        if user is None or user.role != "BUILDER":
            raise AppError("NOT_FOUND")

        profile = repository.get_builder_profile(db, user_id, for_update=True)
        if profile is None:
            raise AppError("NOT_FOUND")

        if approved:
            profile.approval_status = "APPROVED"
        else:
            if profile.approval_status != "PENDING":
                raise AppError("CONFLICT")
            profile.approval_status = "REJECTED"

        profile.reviewed_at = current_time
        profile.updated_at = current_time
        db.flush()

    def record_rating(self, db: Session, builder_id: UUID, rating: int) -> None:
        if rating < 1 or rating > 5:
            raise AppError(
                "VALIDATION_FAILED",
                details=[ErrorDetail("rating", "must be between 1 and 5")],
            )
        user = repository.get_user_by_id(db, builder_id)
        if user is None or user.role != "BUILDER":
            raise AppError("NOT_FOUND")

        profile = repository.get_builder_profile(db, builder_id, for_update=True)
        if profile is None:
            raise AppError("NOT_FOUND")

        # The row lock serializes concurrent reviews, so no update is lost. PostgreSQL derives
        # `rating_avg` from the exact sum, so rounding does not accumulate.
        profile.rating_sum += rating
        profile.rating_count += 1
        profile.updated_at = _utc_now()
        db.flush()
