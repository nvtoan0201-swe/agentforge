"""Business error codes of `proposals` (api-conventions.md, Section 5.2).

Raise them as `AppError(CODE, status=..., message=...)` with the HTTP status from that table.
"""

PROPOSAL_ALREADY_SUBMITTED = "PROPOSAL_ALREADY_SUBMITTED"
PROPOSAL_NOT_ACTIVE = "PROPOSAL_NOT_ACTIVE"
PROJECT_INVALID_STATE = "PROJECT_INVALID_STATE"
PROJECT_ALREADY_SUBMITTED = "PROJECT_ALREADY_SUBMITTED"
