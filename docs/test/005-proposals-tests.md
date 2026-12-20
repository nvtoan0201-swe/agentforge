# Proposals and Builder Selection Test Plan

## Revision History
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 30/10/2026 | Nguyễn Văn Toàn | chore: establish platform design and foundation |
| 1.1 | 02/11/2026 | Dương Văn Phước | docs: define project version tracking for feature 005 |
| 1.2 | 06/11/2026 | Nguyễn Văn Toàn | fix: connect requests and proposals and fix review findings before PA3 |

## Scope and Evidence
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước

This plan covers proposal rules, project ownership, state transitions, events and the cross-module selection transaction for feature `005`. Unit tests replace `RequestService`, `EscrowService`, `BuilderService` and event publishers with contract doubles; API and integration tests use the test database and real module services.

## Test Data and Preconditions
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước

| Alias | Source | Required initial state |
|---|---|---|
| `client_owner` | Shared seed fixture | Active client who owns the request |
| `client_other` | Shared seed fixture | Active client with sufficient wallet balance |
| `builder_approved_a` | Shared seed fixture | Approved builder with no proposal on the target request |
| `builder_approved_b` | Shared seed fixture | Approved builder used for competing proposal cases |
| `builder_pending` | Shared seed fixture | Builder whose profile is `PENDING` |
| `request.published` | Scenario fixture | `PUBLISHED` with valid brief, budget and deadline |
| `proposal.submitted` | Scenario fixture | `SUBMITTED` on `request.published` |
| `project.in_progress` | Scenario fixture | `IN_PROGRESS` with `HELD` escrow and no submitted version |
| `project.submitted` | Scenario fixture | `SUBMITTED` with one submitted agent version |

Each concurrency case allocates its own request and wallets so cases can run independently. Seed aliases are resolved through helpers rather than literal UUIDs.

## Test Cases
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước

| ID | Level | Given | When | Then |
|---|---|---|---|---|
| TC-005-001 | API | Approved builder and published unproposed request | Builder submits a valid proposal | Proposal is `SUBMITTED` with validated cover letter, price and days |
| TC-005-002 | API/Security | Builder profile is `PENDING` | Builder submits a proposal | Response is `BUILDER_NOT_APPROVED`; no proposal exists |
| TC-005-003 | API | Request is `DRAFT`, `ASSIGNED` or `CANCELLED` | Approved builder submits a proposal | Response is `REQUEST_NOT_PUBLISHED` |
| TC-005-004 | API | Builder already submitted on the request | Builder submits again | Response is `PROPOSAL_ALREADY_SUBMITTED`; first proposal is unchanged |
| TC-005-005 | Unit | Proposal is `SUBMITTED`, `ACCEPTED` or `REJECTED` | Builder attempts withdrawal | Only `SUBMITTED` becomes `WITHDRAWN`; other states return `PROPOSAL_NOT_ACTIVE` |
| TC-005-006 | API | Request owner has two or more proposals | Owner lists proposals | All expected proposals and builder cards are returned; one bulk accounts query resolves builder cards without cross-module table joins or N+1 lookups |
| TC-005-007 | Security | Another client and administrator view proposals | Each requests the list | Other client receives `NOT_FOUND`; administrator succeeds |
| TC-005-008 | Unit/Integration | Request and proposal are eligible; client has enough balance | Client selects proposal | Same transaction assigns request, holds escrow, creates one `IN_PROGRESS` project, accepts selected proposal and rejects all other submitted proposals |
| TC-005-009 | Integration | Client balance is insufficient | Client selects proposal | Request, proposal states, project count, wallet and escrow remain unchanged |
| TC-005-010 | API | Builder owns proposals in several states | Builder lists own proposals | Only own proposals and current statuses are returned |
| TC-005-011 | Concurrency | Two clients or two requests race to select on the same request | Both selection transactions run concurrently | At most one selection succeeds and exactly one project exists |
| TC-005-012 | Concurrency | One selection request is repeated concurrently | The endpoint processes both attempts | Side effects occur once; no double hold or duplicate project is created |
| TC-005-013 | API/Security | Projects belong to different clients and builders | Client, builder and administrator list projects | Each role sees only the documented scope; outsider receives `NOT_FOUND` |
| TC-005-014 | API | Caller is a project member or outsider | Opens project detail | Members and administrator succeed; outsider receives `NOT_FOUND` rather than `FORBIDDEN` |
| TC-005-015 | Unit/Integration | Project is `IN_PROGRESS` and no version was submitted | Client cancels project | Escrow is refunded, project becomes `CANCELLED` and one `ProjectClosed` is published |
| TC-005-016 | Unit | Project has any submitted version | Client attempts cancellation | Response is `PROJECT_ALREADY_SUBMITTED`; project and escrow are unchanged |
| TC-005-017 | Unit | Project is `IN_PROGRESS` or `REVISION_REQUESTED` | `mark_submitted` runs | Project becomes `SUBMITTED`; invalid source state returns `PROJECT_INVALID_STATE` |
| TC-005-018 | Unit/Integration | Project is `SUBMITTED` with revision count below two | Client requests changes | Status becomes `REVISION_REQUESTED`, count increments once, `ProjectChangesRequested` is published and the latest version becomes `CHANGES_REQUESTED` |
| TC-005-019 | Unit | Project is `SUBMITTED` with revision count two | Client requests changes again | Response is `REVISION_LIMIT_REACHED`; status and count do not change |
| TC-005-020 | Unit/Integration | Project is `SUBMITTED` | Client approves | Escrow is released, status becomes `APPROVED`, the latest version becomes `APPROVED`, and `ProjectApproved` plus `ProjectClosed` are published once |
| TC-005-021 | Integration | Escrow release fails during approval | `ProjectService.approve` runs | Project status and all events roll back |
| TC-005-022 | Unit | Project is in a reportable state | Member reports a violation | Status becomes `DISPUTED` and `status_before_dispute` is stored |
| TC-005-023 | Unit | Project is already `DISPUTED` with an open report | Member reports again | Response is `REPORT_ALREADY_OPEN`; previous status remains unchanged |
| TC-005-024 | Integration | Project is `DISPUTED` after a submitted version | Admin resolves with `RELEASE` | Escrow is released, project becomes `APPROVED`, approval and closure events are published |
| TC-005-025 | Integration | Project is `DISPUTED` | Admin resolves with `REFUND` or `DISMISS` | Refund cancels and publishes closure; dismiss restores the saved source state and clears it |
| TC-005-026 | Event | Target request has `SUBMITTED`, `ACCEPTED`, `REJECTED` and `WITHDRAWN` proposals | `RequestCancelled` is handled | Only `SUBMITTED` proposals become `REJECTED` |
| TC-005-027 | Unit | Every project status method is invoked | A valid and an invalid source state are supplied | Every valid transition from the state machine succeeds and each invalid source raises the documented error |
| TC-005-028 | Frontend | Proposal or project API returns success, empty, loading and server error | Pages render each response | Components show the matching state; cross-module tabs are plain URL links |
| TC-005-029 | Integration | Project row is created and flushed before escrow hold is attempted | Injected `hold` failure aborts selection | Project, request assignment, proposal states and wallet changes all roll back; no foreign-key error occurs |
| TC-005-030 | Concurrency | A project has no open report | Two members report a violation concurrently | The partial unique index permits one open report; the other request returns `REPORT_ALREADY_OPEN` and leaves the project record consistent |
| TC-005-031 | Architecture | `ProjectService.request_changes` and `approve` are called from an outer testchat transaction | Events and later note insertion fail or succeed together | Project module writes only its own tables; agent-version updates and project notes are performed by their owners; a failure rolls back every participant |
| TC-005-032 | Seed integration | The complete seed has already created projects, escrows and wallet transactions | The complete seed runs a second time | No duplicate project, proposal, escrow or transaction is created; balances remain unchanged and no escrow service error is raised |
| TC-005-033 | Concurrency | A builder submits a proposal while the client cancels the same published request | Both operations lock the request row and run concurrently | If submit commits first, cancellation rejects the proposal; if cancellation commits first, proposal creation fails with `REQUEST_NOT_PUBLISHED` |
| TC-005-034 | Unit | Project is `DISPUTED` with `status_before_dispute = IN_PROGRESS` and no agent version | Admin chooses `RELEASE` | Response is `PROJECT_INVALID_STATE`; project, escrow and wallet remain unchanged |
| TC-005-035 | Unit/Integration | Project is `DISPUTED` with `status_before_dispute = REVISION_REQUESTED` and a latest `CHANGES_REQUESTED` version | Admin chooses `RELEASE` | Escrow is released; project and latest version become `APPROVED`; approval events create the deployment |
| TC-005-036 | Unit/Integration | A project has zero or more committed submissions | Submit, request changes, resubmit, approve or resolve a dispute; also retry or fail a submission | `latestVersionNo` starts at zero, increases only on each successful submission and agrees with the agent version number; an invalid or rolled-back submission does not increment it; requesting changes and resolving disputes preserve it |
| TC-005-037 | API | A published request | A builder submits a proposal, withdraws it, then another proposal is selected | `proposalCount` follows each submission and withdrawal; after selection the request is `ASSIGNED` and the selected builder can still open it |
