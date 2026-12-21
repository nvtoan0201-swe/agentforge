# Wallet and Escrow Use Cases

**Course:** CS300 - CSC13002 - Introduction to Software Engineering  
**Project Assignment:** PA5-2026

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 30/10/2026 | Nguyễn Văn Toàn | chore: establish platform design and foundation |
| 1.1 | 10/11/2026 | Bế Trọng Cường | docs: rewrite PA3 use-case specs for 004 wallet, 005 proposals and add 007 administration (AF-64) |
| 1.2 | 11/11/2026 | Nguyễn Thế Phát | docs: add UI prototype screenshots for 002-005 and 007 use cases (AF-66) |
| 1.3 | 21/12/2026 | Nguyễn Minh Quân | docs: point the dispute and transaction prototypes to the renumbered 007 use cases (AF-105) |

## Scope
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

This document defines feature `004`: wallet and escrow management for the simulated platform wallet. All money is represented in integer cents. Wallet and escrow changes called by other modules run in the caller's database transaction; the wallet service never commits that transaction itself.

## Actors and Rules
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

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
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

### UC-004-01 Create user wallet
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

**ID:** UC-004-01  
**Actors:** System  
**Description:** The system creates a wallet for a user immediately after the user registers.  
**Preconditions:** `UserRegistered` event is published; no wallet exists for the user.  
**Basic Flow:**  
1. System receives the `UserRegistered` event.  
2. System verifies that no wallet exists for the user.  
3. System creates a `USER` wallet with a zero balance.  

**Alternative Flows:**  
- A1 (retry-safe): The operation is safe to retry and never creates a second wallet, even if the event is delivered more than once.  

**Postconditions:** A `USER` wallet with a zero balance exists for the user.  
**Special Requirements:** Wallet rows are locked before a balance or status is checked and changed; wallet rows are locked in a deterministic order; transaction rows are append-only and each write records `balance_after_cents`.

**Prototype:**

No screen of its own; it runs inside UC-002-01 (see the prototype in [002-accounts.md](002-accounts.md)).

### UC-004-02 Top up
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

**ID:** UC-004-02  
**Actors:** Client  
**Description:** The client adds funds to their own simulated wallet.  
**Preconditions:** The caller is an authenticated client.  
**Basic Flow:**  
1. Client submits a top-up amount from 1 to 1,000,000 cents.  
2. System validates the amount and the caller's role.  
3. Client wallet balance increases by the submitted amount.  
4. One `TOPUP` transaction row is appended.  

**Alternative Flows:**  
- A1 (invalid actor): A builder or non-client caller is rejected.  
- A2 (invalid amount): An amount outside 1–1,000,000 cents returns a validation error and no balance change occurs.  

**Postconditions:** Client balance increases by the top-up amount and one `TOPUP` transaction exists.  
**Special Requirements:** Wallet rows are locked before a balance or status is checked and changed; transaction rows are append-only with `balance_after_cents`.

**Prototype:**

Screens captured from the running application.

![Step 1 - Top-up amount dialog](prototypes/004/uc-004-02-01-top-up-dialog.png)
*Figure 004-02-1: Clicking Top up opens Add demo money? with a valid dollar amount inside the 1–1,000,000 cent range (basic flow, step 1).*

![Step 4 - Wallet balance increased and TOPUP appended](prototypes/004/uc-004-02-04-top-up-completed.png)
*Figure 004-02-2: After confirming Top up, the client's available balance increases by \$2,000.00 and a new `Top-up` transaction row appears (basic flow, steps 3–4).*

![A1 - Builder Earnings view without Top up](prototypes/004/uc-004-02-a1-builder-no-top-up.png)
*Figure 004-02-3: Builders see Earnings without a Top up control, and non-client calls are rejected server-side (alternative flow A1).*

![A2 - Top-up amount outside allowed range](prototypes/004/uc-004-02-a2-invalid-amount.png)
*Figure 004-02-4: Entering an amount above \$10,000.00 (1,000,000 cents) shows inline validation without changing the balance (alternative flow A2).*

### UC-004-03 View wallet
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

**ID:** UC-004-03  
**Actors:** Signed-in user  
**Description:** The signed-in user views their own wallet balance and held escrow total.  
**Preconditions:** User is authenticated; user opens the wallet page.  
**Basic Flow:**  
1. User requests wallet information.  
2. System returns the user's balance and held escrow total.  

**Alternative Flows:**  
- A1 (isolation): The user cannot view another user's balance; a request for another wallet is not exposed.  

**Postconditions:** Balance and held escrow total are returned to the owner only.  
**Special Requirements:** Wallet rows are locked before a balance or status is checked and changed.

**Prototype:**

Screens captured from the running application.

![Step 2 - Client wallet balance and held escrow overview](prototypes/004/uc-004-03-02-client-wallet-overview.png)
*Figure 004-03-1: The Client Wallet screen displaying the owner's available balance, held escrow total, and activity summary (basic flow, step 2).*

![Step 2 - Builder earnings balance view](prototypes/004/uc-004-02-a1-builder-no-top-up.png)
*Figure 004-03-2: A signed-in Builder viewing `/wallet` sees their own Earnings balance and released payouts (basic flow, step 2).*

### UC-004-04 View transactions
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

**ID:** UC-004-04  
**Actors:** Signed-in user  
**Description:** The signed-in user views their own transaction history.  
**Preconditions:** User is authenticated; user requests transaction history.  
**Basic Flow:**  
1. User requests transaction history.  
2. System returns the user's own transactions, newest first, with pagination.  

**Alternative Flows:**  
- A1 (isolation): Requests for another user's wallet are not exposed.  

**Postconditions:** Own transactions are returned newest first with pagination.  
**Special Requirements:** Wallet rows are locked before a balance or status is checked and changed; transaction rows are append-only.

**Prototype:**

Screens captured from the running application.

![Step 2 - Paginated transaction history](prototypes/004/uc-004-04-02-transactions-history.png)
*Figure 004-04-1: The owner's transaction list ordered newest first with status badges, signed amounts, and pagination controls (basic flow, step 2).*

![Step 2 - Empty transaction history](prototypes/004/uc-004-04-02-empty-transactions.png)
*Figure 004-04-2: A newly created wallet with zero movements displays `No transactions yet` (basic flow, step 2).*

### UC-004-05 Hold escrow
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

**ID:** UC-004-05  
**Actors:** Proposals module  
**Description:** The proposals module holds the agreed project payment in escrow when the client selects a builder.  
**Preconditions:** Client wallet has enough balance; project and selected parties are valid; client selects a builder and the price is known.  
**Basic Flow:**  
1. Proposals module triggers escrow hold inside the project transaction.  
2. System locks wallet and escrow rows in deterministic order.  
3. Client balance decreases by the escrow amount.  
4. Escrow status becomes `HELD`.  
5. One `ESCROW_HOLD` transaction row is appended.  

**Alternative Flows:**  
- A1 (insufficient balance): Insufficient balance returns `WALLET_INSUFFICIENT_BALANCE` and changes nothing (the whole project transaction rolls back).  

**Postconditions:** Client balance decreases, escrow is `HELD`, and one `ESCROW_HOLD` entry is appended.  
**Special Requirements:** Runs in the caller's database transaction; wallet service never commits the transaction itself; rows locked in deterministic order.

**Prototype:**

No screen of its own; it runs inside UC-005-05 (see the prototype in [005-proposals.md](005-proposals.md)).

### UC-004-06 Release escrow
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát, M4 - Nguyễn Minh Quân

**ID:** UC-004-06  
**Actors:** Proposals module via `ProjectService`  
**Description:** Escrow is released to the builder when the project is approved or a dispute is resolved as release.  
**Preconditions:** Escrow is `HELD`; project is approved or dispute resolved as release.  
**Basic Flow:**  
1. `ProjectService` triggers escrow release inside the project transaction.  
2. System verifies escrow is `HELD`.  
3. Builder receives the amount minus the platform fee.  
4. Platform receives the platform fee.  
5. Escrow becomes `RELEASED`.  
6. Transaction rows are appended for builder credit and platform fee.  

**Alternative Flows:**  
- A1 (not held): Non-held escrow returns `ESCROW_NOT_HELD` and changes nothing.  

**Postconditions:** Builder receives amount minus fee, platform receives fee, escrow becomes `RELEASED`.  
**Special Requirements:** Runs in the caller's database transaction; rows locked in deterministic order.

**Prototype:**

No screen of its own; it runs inside UC-008-02 and UC-007-04 (see the prototypes in [008-testchat.md](008-testchat.md) and [007-administration.md](007-administration.md)).

### UC-004-07 Refund escrow
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát, M4 - Nguyễn Minh Quân

**ID:** UC-004-07  
**Actors:** Proposals module via `ProjectService`  
**Description:** Escrow is refunded to the client when the project is cancelled or a dispute is resolved as refund.  
**Preconditions:** Escrow is `HELD`; project is cancelled or dispute resolved as refund.  
**Basic Flow:**  
1. `ProjectService` triggers escrow refund inside the project transaction.  
2. System verifies escrow is `HELD`.  
3. Client receives the full held amount.  
4. Escrow becomes `REFUNDED`.  
5. One `ESCROW_REFUND` transaction row is appended.  

**Alternative Flows:**  
- A1 (not held): Non-held escrow returns `ESCROW_NOT_HELD` and changes nothing.  

**Postconditions:** Client receives the full amount and escrow becomes `REFUNDED`.  
**Special Requirements:** Runs in the caller's database transaction; rows locked in deterministic order.

**Prototype:**

No screen of its own; it runs inside UC-005-08 and UC-007-04 (see the prototypes in [005-proposals.md](005-proposals.md) and [007-administration.md](007-administration.md)).

### UC-004-08 Check hosted-answer payment
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

**ID:** UC-004-08  
**Actors:** Delivery module  
**Description:** The delivery module checks whether the client wallet can cover one hosted-agent answer before charging.  
**Preconditions:** A visitor submits a question and the answer is ready to charge; wallet data is readable.  
**Basic Flow:**  
1. Delivery module calls `UsageService.can_pay`.  
2. System reads the client wallet balance.  
3. `can_pay` reports whether the balance covers one answer.  

**Alternative Flows:**  
- A1 (read-only): This read does not reserve funds and does not replace the locked check performed during `Charge hosted answer` (UC-004-09).  

**Postconditions:** `can_pay` reports whether the balance covers one answer.  
**Special Requirements:** Read-only operation; does not lock wallet rows or reserve funds.

**Prototype:**

No screen of its own; it runs inside UC-009-06 (see the prototype in [009-delivery.md](009-delivery.md)).

### UC-004-09 Charge hosted answer
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

**ID:** UC-004-09  
**Actors:** Delivery module  
**Description:** The client wallet is debited and the platform is credited when a hosted-agent answer is delivered.  
**Preconditions:** The model answer is ready and delivery is still available; client wallet has enough balance.  
**Basic Flow:**  
1. Delivery module triggers charge inside the delivery transaction.  
2. System locks wallet rows in deterministic order.  
3. System verifies client wallet has enough balance for one answer.  
4. Client is debited; platform is credited.  
5. Both transaction rows are appended.  

**Alternative Flows:**  
- A1 (insufficient balance): Insufficient balance discards the answer and returns `WALLET_INSUFFICIENT_BALANCE`.  

**Postconditions:** Client is debited, platform is credited, and both transaction rows are appended.  
**Special Requirements:** Wallet rows locked in deterministic order; transaction rows append-only with `balance_after_cents`.

**Prototype:**

No screen of its own; it runs inside UC-009-06 (see the prototype in [009-delivery.md](009-delivery.md)).

### UC-004-10 List all transactions
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát, M4 - Nguyễn Minh Quân

**ID:** UC-004-10  
**Actors:** Administrator  
**Description:** The administrator lists all wallet transactions across the platform.  
**Preconditions:** Caller is an administrator; administrator filters the administration transaction list.  
**Basic Flow:**  
1. Administrator requests the transaction list with optional filters.  
2. System verifies administrator role.  
3. Matching transactions are returned with pagination.  

**Alternative Flows:**  
- A1 (permission): A non-administrator is rejected by the API permission layer.  

**Postconditions:** Matching transactions are returned with pagination.  
**Special Requirements:** Read-only; API permission layer enforces administrator-only access.

**Prototype:**

No screen of its own; it runs inside UC-007-05 (see the prototype in [007-administration.md](007-administration.md)).

## Traceability
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

| Use case | API or service | Money movement | Test cases |
|---|---|---|---|
| UC-004-01 | `UserRegistered` handler | Create zero-balance wallet | `TC-004-001`, `TC-004-002` |
| UC-004-02, UC-004-03, UC-004-04 | `/wallet`, `/wallet/top-up`, `/wallet/transactions` | `TOPUP` | `TC-004-003` through `TC-004-008` |
| UC-004-05 | `EscrowService.hold` | `ESCROW_HOLD` debit | `TC-004-009`, `TC-004-010`, `TC-004-017` |
| UC-004-06 | `EscrowService.release` | Builder credit plus platform fee | `TC-004-011`, `TC-004-012`, `TC-004-016` |
| UC-004-07 | `EscrowService.refund` | Client refund | `TC-004-013`, `TC-004-014` |
| UC-004-08, UC-004-09 | `UsageService.can_pay`, `UsageService.charge_answer` | Client usage debit plus platform revenue | `TC-004-015`, `TC-004-017`, `TC-004-018` |
| UC-004-10 | `WalletService.list_all_transactions` | Read only | `TC-004-019` |
