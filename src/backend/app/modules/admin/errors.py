"""Business error codes of `admin` (api-conventions.md, Section 5.2).

Raise them as `AppError(CODE, status=..., message=...)` with the HTTP status from that table.
"""

REPORT_ALREADY_OPEN = "REPORT_ALREADY_OPEN"
REPORT_ALREADY_RESOLVED = "REPORT_ALREADY_RESOLVED"
