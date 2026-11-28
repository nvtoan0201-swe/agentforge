"""Business error codes of `delivery` (api-conventions.md, Section 5.2).

Raise them as `AppError(CODE, status=..., message=...)` with the HTTP status from that table.
"""

from app.shared.errors import AppError

PACKAGE_NOT_AVAILABLE = "PACKAGE_NOT_AVAILABLE"
REVIEW_ALREADY_SUBMITTED = "REVIEW_ALREADY_SUBMITTED"
DEPLOYMENT_NOT_FOUND = "DEPLOYMENT_NOT_FOUND"
DEPLOYMENT_UNAVAILABLE = "DEPLOYMENT_UNAVAILABLE"
DEPLOYMENT_ORIGIN_NOT_ALLOWED = "DEPLOYMENT_ORIGIN_NOT_ALLOWED"
CONVERSATION_NOT_FOUND = "CONVERSATION_NOT_FOUND"
CONVERSATION_MESSAGE_LIMIT = "CONVERSATION_MESSAGE_LIMIT"


def package_not_available() -> AppError:
    return AppError(PACKAGE_NOT_AVAILABLE, status=409, message="The project is not approved yet.")


# Errors of the public hosted chat (AF-79). Visitors see only these neutral messages; the exact
# reason for an unavailable agent is recorded as `last_issue` for the client.


def deployment_not_found() -> AppError:
    return AppError(DEPLOYMENT_NOT_FOUND, status=404, message="This assistant was not found.")


def deployment_unavailable() -> AppError:
    return AppError(
        DEPLOYMENT_UNAVAILABLE, status=409, message="This assistant is temporarily unavailable."
    )


def deployment_origin_not_allowed() -> AppError:
    return AppError(
        DEPLOYMENT_ORIGIN_NOT_ALLOWED,
        status=403,
        message="This assistant cannot be used on this website.",
    )


def conversation_not_found() -> AppError:
    return AppError(CONVERSATION_NOT_FOUND, status=404, message="This conversation was not found.")


def conversation_message_limit() -> AppError:
    return AppError(
        CONVERSATION_MESSAGE_LIMIT,
        status=409,
        message="This conversation reached 50 messages. Start a new conversation.",
    )
