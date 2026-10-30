"""Business error codes of `requests` (api-conventions.md, Section 5.2).

Raise them as `AppError(CODE, status=..., message=...)` with the HTTP status from that table.
"""

REQUEST_NOT_EDITABLE = "REQUEST_NOT_EDITABLE"
REQUEST_NOT_PUBLISHED = "REQUEST_NOT_PUBLISHED"
REQUEST_INCOMPLETE = "REQUEST_INCOMPLETE"
REQUEST_QUESTIONS_UNANSWERED = "REQUEST_QUESTIONS_UNANSWERED"
