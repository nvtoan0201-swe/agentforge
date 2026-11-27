"""Business error codes of `testchat` (api-conventions.md, Section 5.2).

Raise them as `AppError(CODE, status=..., message=...)` with the HTTP status from that table.
`REVISION_LIMIT_REACHED` is raised by `ProjectService.request_changes`, which owns the counter.
"""

from app.shared.errors import AppError

CHAT_MESSAGE_LIMIT = "CHAT_MESSAGE_LIMIT"
CHAT_SESSION_CLOSED = "CHAT_SESSION_CLOSED"
REVISION_LIMIT_REACHED = "REVISION_LIMIT_REACHED"


def message_limit() -> AppError:
    return AppError(
        CHAT_MESSAGE_LIMIT,
        status=409,
        message="This session reached 50 messages. Start a new session.",
    )


def session_closed() -> AppError:
    return AppError(
        CHAT_SESSION_CLOSED,
        status=409,
        message="This session is closed because a newer version exists or the project ended.",
    )
