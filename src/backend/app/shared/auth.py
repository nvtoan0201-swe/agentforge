"""Access tokens and the auth dependencies of every router (auth-and-permissions.md, 2.2 and 4).

Every non-public endpoint MUST depend on one of `get_current_user`, `require_roles(...)` or
`require_approved_builder`. `tests/shared/test_route_auth.py` fails if a route has none.
"""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Annotated, Literal
from uuid import UUID

import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.modules.accounts.service import BuilderService, UserService
from app.shared.config import get_settings
from app.shared.db import get_db
from app.shared.errors import AppError
from app.shared.rate_limit import DEFAULT_PER_USER, RateRule, rate_limiter

Role = Literal["CLIENT", "BUILDER", "ADMIN"]

JWT_ALGORITHM = "HS256"

_bearer = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class CurrentUser:
    id: UUID
    role: Role


@dataclass(frozen=True)
class AccessToken:
    token: str
    expires_in: int


@dataclass(frozen=True)
class TokenClaims:
    user_id: UUID
    role: Role


def create_access_token(user_id: UUID, role: Role, now: datetime | None = None) -> AccessToken:
    settings = get_settings()
    issued_at = now or datetime.now(UTC)
    lifetime = timedelta(minutes=settings.jwt_access_ttl_minutes)
    claims = {"sub": str(user_id), "role": role, "iat": issued_at, "exp": issued_at + lifetime}
    token = jwt.encode(claims, settings.jwt_secret.get_secret_value(), algorithm=JWT_ALGORITHM)
    return AccessToken(token=token, expires_in=int(lifetime.total_seconds()))


def decode_access_token(token: str) -> TokenClaims:
    """Raise TOKEN_EXPIRED for an expired token and UNAUTHENTICATED for any other invalid token."""
    secret = get_settings().jwt_secret.get_secret_value()
    try:
        claims = jwt.decode(
            token, secret, algorithms=[JWT_ALGORITHM], options={"require": ["sub", "exp", "iat"]}
        )
        return TokenClaims(user_id=UUID(claims["sub"]), role=claims["role"])
    except jwt.ExpiredSignatureError as exc:
        raise AppError("TOKEN_EXPIRED") from exc
    except (jwt.InvalidTokenError, KeyError, ValueError) as exc:
        raise AppError("UNAUTHENTICATED") from exc


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
    db: Annotated[Session, Depends(get_db, scope="function")],
) -> CurrentUser:
    """Any signed-in, active user. The user is reloaded on every request, so a blocked user or a
    role change takes effect immediately."""
    if credentials is None:
        raise AppError("UNAUTHENTICATED")
    claims = decode_access_token(credentials.credentials)
    try:
        user = UserService().get_user(db, claims.user_id)
    except AppError as exc:
        if exc.code == "NOT_FOUND":
            raise AppError("UNAUTHENTICATED") from exc
        raise
    if user.status == "BLOCKED":
        raise AppError(
            "USER_BLOCKED", status=403, message="Your account has been blocked by an administrator."
        )
    rate_limiter.hit(DEFAULT_PER_USER, str(user.id))
    return CurrentUser(id=user.id, role=user.role)


CurrentUserDep = Annotated[CurrentUser, Depends(get_current_user)]


def require_roles(*roles: Role) -> Callable[[CurrentUser], CurrentUser]:
    """Dependency factory: the signed-in user must have one of `roles`."""

    def dependency(user: CurrentUserDep) -> CurrentUser:
        if user.role not in roles:
            raise AppError("FORBIDDEN")
        return user

    return dependency


def require_approved_builder(
    user: CurrentUserDep, db: Annotated[Session, Depends(get_db, scope="function")]
) -> CurrentUser:
    """Role BUILDER with an APPROVED profile; otherwise FORBIDDEN or BUILDER_NOT_APPROVED."""
    if user.role != "BUILDER":
        raise AppError("FORBIDDEN")
    BuilderService().require_approved_builder(db, user.id)
    return user


def limit_per_user(rule: RateRule) -> Callable[[CurrentUser], None]:
    """Dependency factory for per-user limits such as `AI_PER_USER` (api-conventions.md, 7)."""

    def dependency(user: CurrentUserDep) -> None:
        rate_limiter.hit(rule, str(user.id))

    return dependency
