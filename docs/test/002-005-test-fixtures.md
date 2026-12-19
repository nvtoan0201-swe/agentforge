# Shared Fixtures for Features 002 to 005

## Revision History
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 30/10/2026 | Nguyễn Văn Toàn | chore: establish platform design and foundation |
| 1.1 | 06/11/2026 | Nguyễn Văn Toàn | fix: connect requests and proposals and fix review findings before PA3 |

## Scope
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

This document defines shared test data aliases, cross-module transaction checks and permission/error expectations for features `002` through `005`. It supplements the module-specific test plans and uses the fixed contracts in `docs/analysis-and-design/`.

## Fixture Principles
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

Tests communicate with domain aliases such as `client_owner` and `proposal.submitted`. Fixture helpers resolve those aliases to UUIDs created by the current test database, so tests are independent of generated values. Cross-module seed records use deterministic UUIDv5 values from documented seed keys; scenario-only rows may use UUIDv4. Shared seed data is read-only in tests that mutate state; a test that needs to modify a record creates its own scenario copy.

Each test starts from a migrated and empty test database unless it explicitly requests seed data. The fake AI mode is mandatory for automated tests. Tests control the application clock when checking deadlines, reset-token expiry or login-lock windows.

Concurrency tests use PostgreSQL, independent sessions and a synchronization barrier before the competing operations read their target rows. SQLite or a single shared session cannot prove row-locking behaviour.

## Logical Seed Data
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Alias | Seed source | Expected facts |
|---|---|---|
| `admin` | `admin@agentforge.test` | Role `ADMIN`, status `ACTIVE` |
| `client_owner` | `client1@agentforge.test` | Role `CLIENT`, status `ACTIVE`, final seed balance 350,000 cents |
| `client_other` | `client2@agentforge.test` | Role `CLIENT`, status `ACTIVE`, final seed balance 350,000 cents and 150,000 cents held |
| `builder_approved_a` | `builder1@agentforge.test` | Role `BUILDER`, status `ACTIVE`, profile `APPROVED`, final seed balance 0 |
| `builder_approved_b` | `builder2@agentforge.test` | Role `BUILDER`, status `ACTIVE`, profile `APPROVED`, final seed balance 135,000 cents |
| `builder_pending` | `builder3@agentforge.test` | Role `BUILDER`, status `ACTIVE`, profile `PENDING` |
| `wallet.platform` | Wallet migration and complete seed | Exactly one `PLATFORM` wallet with `user_id = NULL` and final seed balance 15,000 cents |
| `request.draft` | Requests seed | `DRAFT`, owned by `client_owner`, with an incomplete brief workflow |
| `request.published_a` | Requests seed | `PUBLISHED`, owned by `client_owner`; `builder_approved_a` proposal is `REJECTED`, `builder_approved_b` proposal is `ACCEPTED` |
| `request.published_b` | Requests seed | `PUBLISHED`, owned by `client_other`; `builder_approved_a` proposal is `ACCEPTED` |
| `project.in_progress` | Proposals seed | Linked to `request.published_b` and its accepted `builder_approved_a` proposal; members `client_other` and `builder_approved_a`; escrow `HELD` |
| `project.approved` | Proposals seed | Linked to `request.published_a` and its accepted `builder_approved_b` proposal; members `client_owner` and `builder_approved_b`; escrow `RELEASED` |

The seed runner creates wallets before proposals require escrow. The wallet seed creates balances only. The proposals seed creates each project and flushes it before calling `EscrowService.hold`; the approved project then calls `EscrowService.release`. If an early module's seed cannot yet create its cross-module data, it must use the agreed service stub rather than reading another module's tables.

## Scenario Fixtures
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Alias | Created by | Expected initial state |
|---|---|---|
| `user.blocked` | Accounts tests | Blocked user with valid refresh token |
| `request.ready_to_publish` | Requests tests | `DRAFT` with title, brief, positive budget and future deadline |
| `request.assigned` | Requests or fixtures tests | `ASSIGNED` with one project member pair |
| `wallet.rich_client` | Wallet tests | Client balance high enough for normal escrow cases |
| `wallet.poor_client` | Wallet tests | Client balance lower than target escrow |
| `escrow.held` | Wallet tests | One `HELD` escrow and matching project |
| `escrow.released` | Wallet tests | Terminal `RELEASED` escrow |
| `proposal.selected` | Proposals tests | Client has selected a submitted proposal |
| `project.disputed` | Proposals tests | `DISPUTED` with one open report and saved previous status |
| `project.revision_limit` | Proposals tests | `SUBMITTED`, `revision_count = 2` |

Scenario fixtures must assert their own assumptions before the action under test starts. For example, a request test must assert the deadline is tomorrow before publishing it.

## Permission, Error and State Matrix
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Feature | Operation | Allowed caller | Required state | Main documented failures |
|---|---|---|---|---|
| 002 | Register | Visitor | Email unused | `VALIDATION_FAILED`, `AUTH_EMAIL_TAKEN`, `RATE_LIMITED` |
| 002 | Sign in | Visitor | Account not locked or blocked | `AUTH_INVALID_CREDENTIALS`, `USER_BLOCKED`, `RATE_LIMITED` |
| 002 | Refresh or reload | Holder of refresh cookie | Token active and unreused | `AUTH_REFRESH_INVALID`; reuse revokes all user tokens |
| 002 | Read or edit own account | Signed-in user | User remains active | `UNAUTHENTICATED`, `USER_BLOCKED`, validation errors |
| 002 | Edit builder profile | Builder | Builder role | Validation errors; new or rejected profile becomes `PENDING` |
| 002 | View builder profile | Signed-in user | Viewer access rules hold | `NOT_FOUND` for inaccessible or unapproved profile |
| 003 | Create or answer request | Client owner | `DRAFT` | `VALIDATION_FAILED`, `REQUEST_QUESTIONS_UNANSWERED`, `AI_PROVIDER_ERROR`, `AI_PROVIDER_TIMEOUT` |
| 003 | Edit request | Client owner | `DRAFT` | `REQUEST_NOT_EDITABLE`, validation errors |
| 003 | Publish request | Client owner | `DRAFT` and complete | `REQUEST_INCOMPLETE` |
| 003 | Cancel request | Client owner | `DRAFT` or `PUBLISHED` | Invalid source state; must not publish a duplicate event |
| 003 | Browse requests | Approved builder | Builder profile `APPROVED` | `BUILDER_NOT_APPROVED` |
| 003 | View request detail | Owner, approved builder or admin | Published, owned or assigned as documented | `NOT_FOUND` |
| 004 | Top up or view own wallet | Client or authenticated user | Wallet exists for every registered client or builder | Permission error or amount validation. A missing wallet is an internal invariant failure; no public business error is defined. |
| 004 | Hold escrow | Proposals module | `PUBLISHED` request and sufficient client balance | `WALLET_INSUFFICIENT_BALANCE`; every change rolls back |
| 004 | Release escrow | Proposals module | Escrow `HELD` | `ESCROW_NOT_HELD`; duplicate request is harmless |
| 004 | Refund escrow | Proposals module | Escrow `HELD` | `ESCROW_NOT_HELD`; duplicate request is harmless |
| 004 | Charge hosted answer | Delivery module | Client has enough balance | `WALLET_INSUFFICIENT_BALANCE`; balance never becomes negative |
| 004 | List all transactions | Administrator | Authenticated administrator | Permission error for every other role |
| 005 | Submit proposal | Approved builder | Request `PUBLISHED`; no duplicate | `BUILDER_NOT_APPROVED`, `REQUEST_NOT_PUBLISHED`, `PROPOSAL_ALREADY_SUBMITTED` |
| 005 | Withdraw proposal | Proposal owner | Proposal `SUBMITTED` | `PROPOSAL_NOT_ACTIVE` |
| 005 | Compare proposals | Request owner or admin | Request exists | `NOT_FOUND` for another client |
| 005 | Select builder | Request owner | Request `PUBLISHED`, proposal `SUBMITTED`, enough balance | `WALLET_INSUFFICIENT_BALANCE`; all changes roll back |
| 005 | Cancel project | Client member | Project `IN_PROGRESS`, no submitted version | `PROJECT_ALREADY_SUBMITTED`, `PROJECT_INVALID_STATE` |
| 005 | Request changes | Client member through test chat | Project `SUBMITTED`, fewer than two revisions | `REVISION_LIMIT_REACHED`, `PROJECT_INVALID_STATE` |
| 005 | Approve project | Client member through test chat | Project `SUBMITTED` | `PROJECT_INVALID_STATE`, `ESCROW_NOT_HELD` |
| 005 | Open or resolve dispute | Project member or admin | Reportable state or `DISPUTED` | `REPORT_ALREADY_OPEN`, invalid transition or outcome |

## Cross-Module Transaction Tests
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Scenario | Steps that must share one transaction | Assertions |
|---|---|---|
| Select builder | Lock request, create and flush project, hold escrow, assign request, accept selected proposal, reject other submitted proposals | Success produces every effect; an injected hold failure leaves request, proposals, wallet, escrow and project unchanged |
| Cancel project | Verify no submitted version, refund escrow, set project `CANCELLED`, publish `ProjectClosed` | Failure at a project or event step rolls back the refund; retry does not refund twice |
| Approve project | Lock project, release escrow, set project `APPROVED`, update latest agent version, publish project events | Failure leaves all project, escrow and agent-version changes rolled back |
| Resolve dispute | Resolve report, release or refund escrow, change project status or restore saved state | Release and refund use the same invariants as approval and cancellation; dismiss moves no money |
| Registration to wallet | Insert user, publish `UserRegistered`, create wallet in the synchronous handler | User and wallet are both committed or both rolled back; event is handled once |
| Request cancellation to proposals | Set request `CANCELLED`, publish `RequestCancelled`, reject matching submitted proposals | Request and proposal changes commit together; accepted or terminal proposals remain unchanged |

## Execution and Evidence
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

Run backend tests against the PostgreSQL test database with `AI_MODE=fake`. Run frontend tests with MSW fixtures derived from the OpenAPI examples. Concurrency cases must run against PostgreSQL and report the two-session setup used.

Each feature pull request should record the module test command, the full-suite command, lint and type-check results, and any live-AI check performed separately. A skipped concurrency test cannot be reported as successful verification.

An integration test runs the complete seed twice and compares row counts, unique project/escrow links and all wallet balances. The second run must complete without a unique-constraint or `ESCROW_NOT_HELD` error and must not append duplicate transactions.

Dependency gates for parallel work are explicit:

- `002` uses the wallet stub for registration integration until `004` is merged, but it must test `UserRegistered` publication directly.
- `003` uses a spy for `RequestCancelled` until `005` is merged, then adds the real proposal-rejection integration without removing the contract test.
- `004` can test handlers with a fake user fixture before `002` is merged, then reruns the real registration-to-wallet transaction.
- `005` uses contract doubles for requests and wallet during initial development, then runs the real select/approve/cancel transactions after `003` and `004` are merged.

These dependencies may move an end-to-end case to a later PR, but they never justify deleting its test case or reporting it as passed while it has not run.
