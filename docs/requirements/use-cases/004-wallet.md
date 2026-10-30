# Wallet and Escrow Use Cases

## Scope
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

This document defines feature `004`. All money is represented in integer cents. Wallet and escrow changes called by other modules run in the caller's database transaction; the wallet service never commits that transaction itself.

## Actors and Rules
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

| Actor | Responsibility |
|---|---|
| Client | Tops up the simulated wallet and pays for projects or hosted answers. |
| Builder | Receives released project funds. |
| Administrator | Lists all transactions through the wallet service. |
| Proposals module | Holds and refunds escrow while changing project state. |
| Test Chat and Delivery modules | Request project release or hosted-answer charges through `ProjectService` or `UsageService`. |
| System | Creates a user wallet after `UserRegistered` and maintains exactly one platform wallet. |

Rows in `wallets` and `escrows` are locked before a balance or status is checked and changed. Wallet rows are locked in a deterministic order. Transaction rows are append-only, and each write records `balance_after_cents`.

## Use Cases
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

| ID | Actor | Trigger | Preconditions | Successful outcome | Failure and alternative flow |
|---|---|---|---|---|---|
| UC-004-01 Create user wallet | System | `UserRegistered` is published | No wallet exists for the user | A `USER` wallet with zero balance is created | The operation is safe to retry and never creates a second wallet |
| UC-004-02 Top up | Client | Submits an amount from 1 to 1,000,000 cents | Caller is a client | Balance increases and one `TOPUP` transaction is appended | Builder or invalid amount is rejected |
| UC-004-03 View wallet | Signed-in user | Opens the wallet page | User is authenticated | Balance and held escrow total are returned | User cannot view another user's balance |
| UC-004-04 View transactions | Signed-in user | Requests history | User is authenticated | Own transactions are returned newest first with pagination | Requests for another wallet are not exposed |
| UC-004-05 Hold escrow | Proposals module | Client selects a builder and the price is known | Client wallet has enough balance; project and selected parties are valid | Client balance decreases, escrow becomes `HELD`, and one `ESCROW_HOLD` entry is appended | Insufficient balance returns `WALLET_INSUFFICIENT_BALANCE` and changes nothing |
| UC-004-06 Release escrow | Proposals module via `ProjectService` | Project is approved or a dispute is resolved as release | Escrow is `HELD` | Builder receives amount minus fee, platform receives fee, escrow becomes `RELEASED` | Non-held escrow returns `ESCROW_NOT_HELD` |
| UC-004-07 Refund escrow | Proposals module via `ProjectService` | Project is cancelled or a dispute is resolved as refund | Escrow is `HELD` | Client receives the full amount and escrow becomes `REFUNDED` | Non-held escrow returns `ESCROW_NOT_HELD` |
| UC-004-08 Check hosted-answer payment | Delivery module | A visitor submits a question and the answer is ready to charge | Wallet data is readable | `can_pay` reports whether the balance covers one answer | This read does not reserve funds and does not replace the locked check during charge |
| UC-004-09 Charge hosted answer | Delivery module | The model answer is ready and delivery is still available | Client wallet has enough balance | Client is debited, platform is credited and both transaction rows are appended | Insufficient balance discards the answer and returns `WALLET_INSUFFICIENT_BALANCE` |
| UC-004-10 List all transactions | Administrator | Filters the administration transaction list | Caller is an administrator | Matching transactions are returned with pagination | A non-administrator is rejected by the API permission layer |

## Traceability
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

| Use case | API or service | Money movement | Test cases |
|---|---|---|---|
| UC-004-01 | UserRegistered handler | Create zero-balance wallet | `TC-004-001`, `TC-004-002` |
| UC-004-02, UC-004-03, UC-004-04 | `/wallet`, `/wallet/top-up`, `/wallet/transactions` | `TOPUP` | `TC-004-003` through `TC-004-008` |
| UC-004-05 | `EscrowService.hold` | `ESCROW_HOLD` debit | `TC-004-009`, `TC-004-010`, `TC-004-017` |
| UC-004-06 | `EscrowService.release` | Builder credit plus platform fee | `TC-004-011`, `TC-004-012`, `TC-004-016` |
| UC-004-07 | `EscrowService.refund` | Client refund | `TC-004-013`, `TC-004-014` |
| UC-004-08, UC-004-09 | `UsageService.can_pay`, `UsageService.charge_answer` | Client usage debit plus platform revenue | `TC-004-015`, `TC-004-017`, `TC-004-018` |
| UC-004-10 | `WalletService.list_all_transactions` | Read only | `TC-004-019` |
