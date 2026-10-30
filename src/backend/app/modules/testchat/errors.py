"""Business error codes of `testchat` (api-conventions.md, Section 5.2).

Raise them as `AppError(CODE, status=..., message=...)` with the HTTP status from that table.
"""

CHAT_MESSAGE_LIMIT = "CHAT_MESSAGE_LIMIT"
CHAT_SESSION_CLOSED = "CHAT_SESSION_CLOSED"
REVISION_LIMIT_REACHED = "REVISION_LIMIT_REACHED"
