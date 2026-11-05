"""Business error codes of `accounts` (api-conventions.md, Section 5.2).

Raise them as `AppError(CODE, status=..., message=...)` with the HTTP status from that table.
"""

from app.shared.errors import AppError

AUTH_INVALID_CREDENTIALS = "AUTH_INVALID_CREDENTIALS"
AUTH_ACCOUNT_LOCKED = "AUTH_ACCOUNT_LOCKED"
AUTH_REFRESH_INVALID = "AUTH_REFRESH_INVALID"
AUTH_RESET_TOKEN_INVALID = "AUTH_RESET_TOKEN_INVALID"
AUTH_EMAIL_TAKEN = "AUTH_EMAIL_TAKEN"
USER_BLOCKED = "USER_BLOCKED"
BUILDER_NOT_APPROVED = "BUILDER_NOT_APPROVED"
BUILDER_PROFILE_EXISTS = "BUILDER_PROFILE_EXISTS"


def invalid_credentials_error(message: str = "Invalid email or password.") -> AppError:
    return AppError(AUTH_INVALID_CREDENTIALS, status=401, message=message)


def account_locked_error() -> AppError:
    return AppError(
        AUTH_ACCOUNT_LOCKED,
        status=423,
        message="Your account is temporarily locked after too many failed sign-in attempts.",
    )


def refresh_invalid_error() -> AppError:
    return AppError(
        AUTH_REFRESH_INVALID,
        status=401,
        message="Your session is no longer valid. Please sign in again.",
    )


def reset_token_invalid_error() -> AppError:
    return AppError(
        AUTH_RESET_TOKEN_INVALID,
        status=400,
        message="This password reset link is invalid or has expired.",
    )


def email_taken_error() -> AppError:
    return AppError(
        AUTH_EMAIL_TAKEN,
        status=409,
        message="An account with this email address already exists.",
    )


def user_blocked_error() -> AppError:
    return AppError(
        USER_BLOCKED,
        status=403,
        message="Your account has been blocked by an administrator.",
    )


def builder_not_approved_error() -> AppError:
    return AppError(
        BUILDER_NOT_APPROVED,
        status=403,
        message="Your builder profile is not approved yet.",
    )
