"""Business error codes of `wallet` (api-conventions.md, Section 5.2).

Raise them as `AppError(CODE, status=..., message=...)` with the HTTP status from that table.
"""

WALLET_INSUFFICIENT_BALANCE = "WALLET_INSUFFICIENT_BALANCE"
ESCROW_NOT_HELD = "ESCROW_NOT_HELD"
