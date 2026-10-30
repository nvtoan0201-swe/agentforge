# Proposals and Builder Selection Use Cases

## Scope
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

This document defines feature `005`: builders submit proposals, clients select one builder, and the proposals module owns the project lifecycle used by later features. Invalid state transitions raise `PROJECT_INVALID_STATE` or the more specific code defined by the contract.

## Actors and Rules
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

| Actor | Responsibility |
|---|---|
| Approved Builder | Submits and withdraws proposals and acts on projects where they are the assigned builder. |
| Client | Compares proposals, selects a builder, views projects, cancels before submission and responds to deliverables. |
| Administrator | Resolves disputes through `ProjectService`; administration screens belong to feature 007. |
| Requests module | Provides request snapshots and accepts assignment inside the selection transaction. |
| Wallet module | Holds, releases and refunds escrow inside the project transaction. |
| Accounts module | Provides approved-builder checks and builder cards. |

Only the proposals module changes `projects.status`. During selection, the project row is created and flushed before the wallet service inserts its escrow because `escrows.project_id` is a foreign key to `projects`. `agents` creates its own empty draft lazily; proposals never calls `agents`.

## Use Cases
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

| ID | Actor | Trigger | Preconditions | Successful outcome | Failure and alternative flow |
|---|---|---|---|---|---|
| UC-005-01 Submit proposal | Approved Builder | Sends a proposal | Request is `PUBLISHED`; builder has no proposal on it | `SUBMITTED` proposal is stored | Pending builder returns `BUILDER_NOT_APPROVED`; duplicate returns `PROPOSAL_ALREADY_SUBMITTED`; wrong request state returns `REQUEST_NOT_PUBLISHED` |
| UC-005-02 View own proposals | Builder | Opens own proposal list | Caller is an authenticated builder | Only own proposals and current statuses are returned | Other builders' proposals are not exposed |
| UC-005-03 Compare proposals | Client owner or Administrator | Opens proposals for a request | Request exists | Proposal and builder-card data are returned in a stable order | Client who does not own the request receives `NOT_FOUND` |
| UC-005-04 Withdraw proposal | Builder owner | Withdraws a submitted proposal | Proposal is `SUBMITTED` | Status becomes `WITHDRAWN` | Other states return `PROPOSAL_NOT_ACTIVE` |
| UC-005-05 Select builder | Client owner | Selects a submitted proposal | Request is `PUBLISHED` and proposal is `SUBMITTED` | One transaction creates and flushes the project, holds escrow, assigns the request, accepts the selected proposal and rejects the others | Insufficient balance rolls back every change; a concurrent or repeated selection creates at most one project |
| UC-005-06 List projects | Client, Builder or Administrator | Opens project list | Caller is authenticated | Client sees owned projects, builder sees assigned projects and administrator sees all | Other members' projects are not exposed |
| UC-005-07 View project | Project member or Administrator | Opens project detail | Caller is a member | Project status, price, counterpart and lifecycle data are returned | Non-member receives `NOT_FOUND` |
| UC-005-08 Cancel project | Client member | Cancels before the builder ever submitted | Project is `IN_PROGRESS` | Full escrow is refunded, project becomes `CANCELLED` and `ProjectClosed` is published | After any version submission returns `PROJECT_ALREADY_SUBMITTED` |
| UC-005-09 Submit version | Agents module through `ProjectService` | Builder submits an agent version | Project is `IN_PROGRESS` or `REVISION_REQUESTED` | Project becomes `SUBMITTED` | Invalid source state returns `PROJECT_INVALID_STATE` |
| UC-005-10 Request changes | Test Chat module through `ProjectService` | Client requests revision | Project is `SUBMITTED`; `revision_count < 2` | Project becomes `REVISION_REQUESTED`, revision count increments and `ProjectChangesRequested` is published | Third request returns `REVISION_LIMIT_REACHED` |
| UC-005-11 Approve project | Test Chat module through `ProjectService` | Client approves submitted work | Project is `SUBMITTED` | Escrow is released, project becomes `APPROVED`, and both approval events are published | Escrow or state failure rolls back the transaction |
| UC-005-12 Report violation | Project member | Opens a dispute | Project is `IN_PROGRESS`, `SUBMITTED` or `REVISION_REQUESTED`; no open report | Project becomes `DISPUTED` and previous state is saved | Duplicate open report returns `REPORT_ALREADY_OPEN` |
| UC-005-13 Resolve dispute | Administrator | Chooses release, refund or dismiss | Project is `DISPUTED`; report is `OPEN`; release additionally requires a submitted version before the dispute | Release approves, refund cancels or dismiss restores `status_before_dispute` | Release from `IN_PROGRESS`, invalid outcome or invalid state is rejected |
| UC-005-14 Handle request cancellation | Requests module event | `RequestCancelled` is published | Matching submitted proposals exist | Submitted proposals for that request become `REJECTED` | No proposal state is changed for accepted or already terminal proposals |

## Traceability
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

| Use case | API or service | State contract | Events | Test cases |
|---|---|---|---|---|
| UC-005-01, UC-005-02, UC-005-04 | Proposals API and builder view | `SUBMITTED`, `WITHDRAWN` | None | `TC-005-001` through `TC-005-005`, `TC-005-010` |
| UC-005-03, UC-005-05 | Proposal comparison and select endpoint | `PUBLISHED` request to `ASSIGNED`; project `IN_PROGRESS` | None | `TC-005-006` through `TC-005-012` |
| UC-005-06, UC-005-07 | Project list and detail endpoints | Membership visibility | None | `TC-005-013`, `TC-005-014` |
| UC-005-08 | Cancel project endpoint | `IN_PROGRESS` to `CANCELLED` | `ProjectClosed` | `TC-005-015`, `TC-005-016` |
| UC-005-09, UC-005-10, UC-005-11 | `ProjectService` methods | Submit, revision and approve transitions | `ProjectChangesRequested`; `ProjectApproved` and `ProjectClosed` on approval | `TC-005-017` through `TC-005-021` |
| UC-005-12, UC-005-13 | `ProjectService` dispute methods | Disputed transitions and restoration | Approval and closure events when resolved | `TC-005-022` through `TC-005-025` |
| UC-005-14 | `RequestCancelled` handler | Submitted proposals to `REJECTED` | Receives `RequestCancelled` | `TC-005-026` |
