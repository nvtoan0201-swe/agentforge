# Wallet and Escrow Test Plan

## Revision History
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 30/10/2026 | Nguyễn Văn Toàn | chore: establish platform design and foundation |
| 1.1 | 06/11/2026 | Nguyễn Văn Toàn | fix: connect requests and proposals and fix review findings before PA3 |

## Scope and Evidence
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước

This plan covers integer-cent arithmetic, append-only transaction records, escrow transitions, permissions and concurrency for feature `004`. Wallet methods are tested both directly and through the cross-module transactions defined in `modules.md`.

## Test Data and Preconditions
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước

| Alias | Source | Required initial state |
|---|---|---|
| `wallet.client_owner` | Shared seed fixture | `USER` wallet with known initial balance |
| `wallet.client_other` | Shared seed fixture | `USER` wallet with known initial balance |
| `wallet.builder_receiver` | Shared seed fixture | `USER` wallet with known initial balance |
| `wallet.platform` | Migration fixture | One `PLATFORM` wallet |
| `escrow.held` | Scenario fixture | `HELD` escrow linked to an active project |
| `escrow.released` | Scenario fixture | Terminal `RELEASED` escrow |
| `escrow.refunded` | Scenario fixture | Terminal `REFUNDED` escrow |

Each test records initial wallet balances and transaction counts. A rollback assertion checks both values after an expected failure. Concurrency tests use two independent SQLAlchemy sessions against PostgreSQL and synchronize them with a barrier before lock acquisition.

## Test Cases
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước

| ID | Level | Given | When | Then |
|---|---|---|---|---|
| TC-004-001 | Event | A registered user has no wallet | `UserRegistered` handler runs | One zero-balance `USER` wallet exists |
| TC-004-002 | Integration | A user already has a wallet | The same registration event is handled again | No duplicate wallet is created and operation remains safe |
| TC-004-003 | API | A client has a known balance | Tops up valid boundary amounts 1 and 1,000,000 cents | Balance increases exactly; one `TOPUP` transaction is stored per call |
| TC-004-004 | API/Security | Caller is a builder or amount is zero or greater than 1,000,000 | Top-up is attempted | Request is rejected; balance and transactions do not change |
| TC-004-005 | API | Client has one or more `HELD` escrows | Reads `/wallet` | Balance and held total match wallet and escrow rows |
| TC-004-006 | Security | Two clients have wallets | First client reads wallet summary and transactions | No second client's balance or transaction appears |
| TC-004-007 | API | A user has multiple transactions | Requests history with pagination | Newest-first order and page metadata match the contract |
| TC-004-008 | Frontend | Wallet has nonempty history and then an empty API response | Renders the page in both states | Balance is formatted from cents and the empty state uses `EmptyState` |
| TC-004-009 | Unit | Client has enough balance and no escrow exists | `hold` runs | Client balance decreases once, one `ESCROW_HOLD` row is stored, escrow is `HELD` |
| TC-004-010 | Unit | Client has less than the requested amount | `hold` runs | `WALLET_INSUFFICIENT_BALANCE` is raised; balances, escrow and transaction counts are unchanged |
| TC-004-011 | Unit | A `HELD` escrow exists | `release` runs for amounts 1, 5, 15 and 999,999 cents | Fees are 0, 1, 2 and 100,000; builder receives the remainder; zero-value movement rows are omitted and nonzero transaction rows match |
| TC-004-012 | Unit | A `RELEASED` escrow exists | `release` runs again | `ESCROW_NOT_HELD` is raised and no wallet or escrow row changes |
| TC-004-013 | Unit | A `HELD` escrow exists | `refund` runs | Full amount returns to the client and status becomes `REFUNDED` |
| TC-004-014 | Unit | A `REFUNDED` escrow exists | `refund` runs again | `ESCROW_NOT_HELD` is raised and no money moves |
| TC-004-015 | Unit | Client has enough balance for one hosted answer | `can_pay` and `charge_answer` run | Read check does not reserve funds; charge debits client and credits only the platform wallet |
| TC-004-016 | Concurrency | One escrow is `HELD` and two sessions attempt release | Both transactions start concurrently | Only one release succeeds; exactly one set of release transactions exists |
| TC-004-017 | Concurrency | Client balance covers one answer but two charges race | Two sessions charge concurrently | At most one succeeds; balance never becomes negative and ledger remains coherent |
| TC-004-018 | Invariant | System has user wallets, platform wallet and held escrow | Hold, release and refund are run in separate scenarios | Total money outside top-up remains unchanged; released parts add exactly to the held amount |
| TC-004-019 | API/Security | Administrator and ordinary user exist | Each requests all transactions | Administrator succeeds; ordinary user is rejected before service execution |
| TC-004-020 | Integration | A caller wraps `hold` in its own transaction and then fails | Caller attempts to roll back after a simulated project-creation failure | Wallet debit, escrow row and transaction row all roll back; service did not commit internally |
| TC-004-021 | Unit | Wallet and escrow checks require row locks | Inspect statements or run instrumented sessions | Lock acquisition occurs before balance/status checks and wallets are locked in deterministic order |
| TC-004-022 | Unit/API | Transactions have different types, users and projects | Admin applies `type`, `userId` and `projectId` filters, individually and together | Only matching rows are returned and filters match the OpenAPI contract |
| TC-004-023 | Database invariant | The platform wallet already exists | Migration or setup attempts to create another `PLATFORM` wallet | The partial unique index rejects the duplicate; a normal user retains exactly one `USER` wallet |
| TC-004-024 | Concurrency | A client wallet has enough balance | Two sessions call `EscrowService.hold` for the same project at the same time | One hold succeeds and the other returns `CONFLICT`; one `ESCROW_HOLD` transaction is written and the balance is debited once |
