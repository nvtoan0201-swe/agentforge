# Proposals and Builder Selection Use Cases

**Course:** CS300 - CSC13002 - Introduction to Software Engineering  
**Project Assignment:** PA3-2026

## Scope
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

This document defines feature `005`: builders submit proposals, clients select one builder, and the proposals module owns the project lifecycle used by later features. Invalid state transitions raise `PROJECT_INVALID_STATE` or the more specific code defined by the contract.

## Actors and Rules
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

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
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

### UC-005-01 Submit proposal
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

**ID:** UC-005-01  
**Actors:** Approved Builder  
**Description:** An approved builder submits a proposal for a published request.  
**Preconditions:** Request is `PUBLISHED`; builder has no proposal on it; builder is approved.  
**Basic Flow:**  
1. Builder sends a proposal with quoted price and offer description.  
2. System validates that the request is `PUBLISHED` and the builder has no existing proposal on it.  
3. System stores a `SUBMITTED` proposal.  

**Alternative Flows:**  
- A1 (builder not approved): Pending builder returns `BUILDER_NOT_APPROVED`.  
- A2 (duplicate): Duplicate proposal on the same request returns `PROPOSAL_ALREADY_SUBMITTED`.  
- A3 (wrong request state): Request not in `PUBLISHED` state returns `REQUEST_NOT_PUBLISHED`.  

**Postconditions:** A `SUBMITTED` proposal is stored for the builder on the request.  
**Special Requirements:** Only the proposals module changes `projects.status`; this use case does not change project status.

### UC-005-02 View own proposals
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

**ID:** UC-005-02  
**Actors:** Builder  
**Description:** A builder views their own proposals and current statuses.  
**Preconditions:** Caller is an authenticated builder; builder opens own proposal list.  
**Basic Flow:**  
1. Builder opens the proposal list.  
2. System returns only the builder's own proposals and their current statuses.  

**Alternative Flows:**  
- A1 (isolation): Other builders' proposals are not exposed.  

**Postconditions:** Only own proposals and current statuses are returned.  
**Special Requirements:** Role-based visibility enforced by API permission layer.

### UC-005-03 Compare proposals
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

**ID:** UC-005-03  
**Actors:** Client owner or Administrator  
**Description:** The client compares proposals for their request, or an administrator reviews them.  
**Preconditions:** Request exists; caller is the request owner or an administrator.  
**Basic Flow:**  
1. Caller opens proposals for a request.  
2. System returns proposal data and builder-card data in a stable order.  

**Alternative Flows:**  
- A1 (not owner): A client who does not own the request receives `NOT_FOUND`.  

**Postconditions:** Proposal and builder-card data are returned in a stable order.  
**Special Requirements:** Ownership or administrator role required.

### UC-005-04 Withdraw proposal
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

**ID:** UC-005-04  
**Actors:** Builder owner  
**Description:** A builder withdraws a submitted proposal before selection.  
**Preconditions:** Proposal is `SUBMITTED`; builder is the proposal owner.  
**Basic Flow:**  
1. Builder withdraws a submitted proposal.  
2. System changes proposal status to `WITHDRAWN`.  

**Alternative Flows:**  
- A1 (wrong state): Other states return `PROPOSAL_NOT_ACTIVE`.  

**Postconditions:** Proposal status becomes `WITHDRAWN`.  
**Special Requirements:** Only the proposal owner may withdraw.

### UC-005-05 Select builder
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

**ID:** UC-005-05  
**Actors:** Client owner  
**Description:** The client selects a submitted proposal, creating a project and holding escrow in one transaction.  
**Preconditions:** Request is `PUBLISHED`; proposal is `SUBMITTED`; caller is the request owner.  
**Basic Flow:**  
1. Client selects a submitted proposal.  
2. System creates and flushes the project row (`IN_PROGRESS`) inside the caller's transaction.  
3. Wallet service inserts the escrow hold inside the same transaction (after project flush because `escrows.project_id` is a foreign key to `projects`).  
4. System assigns the request to the selected builder.  
5. System accepts the selected proposal and rejects the others.  

**Alternative Flows:**  
- A1 (insufficient balance): Insufficient client balance rolls back every change in the transaction.  
- A2 (concurrency): A concurrent or repeated selection creates at most one project.  

**Postconditions:** One transaction creates and flushes the project, holds escrow, assigns the request, accepts the selected proposal and rejects the others.  
**Special Requirements:** All changes run in one database transaction; project row flushed before wallet escrow insert (foreign key constraint); at most one project per request.

### UC-005-06 List projects
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

**ID:** UC-005-06  
**Actors:** Client, Builder or Administrator  
**Description:** Authenticated users list projects visible to their role.  
**Preconditions:** Caller is authenticated; caller opens the project list.  
**Basic Flow:**  
1. Caller opens the project list.  
2. System returns projects according to role: client sees owned projects, builder sees assigned projects, administrator sees all.  

**Alternative Flows:**  
- A1 (isolation): Other members' projects are not exposed.  

**Postconditions:** Client sees owned projects, builder sees assigned projects, administrator sees all.  
**Special Requirements:** Membership-based visibility enforced by API permission layer.

### UC-005-07 View project
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

**ID:** UC-005-07  
**Actors:** Project member or Administrator  
**Description:** A project member or administrator views project detail.  
**Preconditions:** Caller is a project member or administrator; caller opens project detail.  
**Basic Flow:**  
1. Caller opens project detail.  
2. System returns project status, price, counterpart and lifecycle data according to role.  

**Alternative Flows:**  
- A1 (non-member): A non-member receives `NOT_FOUND`.  

**Postconditions:** Project status, price, counterpart and lifecycle data are returned.  
**Special Requirements:** Membership or administrator role required.

### UC-005-08 Cancel project
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

**ID:** UC-005-08  
**Actors:** Client member  
**Description:** The client cancels a project before the builder ever submitted a version, refunding the full escrow.  
**Preconditions:** Project is `IN_PROGRESS`; caller is the client member; builder never submitted a version.  
**Basic Flow:**  
1. Client cancels the project.  
2. System refunds the full escrow to the client.  
3. Project becomes `CANCELLED`.  
4. `ProjectClosed` event is published.  

**Alternative Flows:**  
- A1 (version submitted): After any version submission returns `PROJECT_ALREADY_SUBMITTED`.  

**Postconditions:** Full escrow is refunded, project becomes `CANCELLED`, and `ProjectClosed` is published.  
**Special Requirements:** Refund runs inside the project transaction; `ProjectClosed` published on transition.

### UC-005-09 Submit version
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

**ID:** UC-005-09  
**Actors:** Agents module through `ProjectService`  
**Description:** The builder submits an agent version for client review.  
**Preconditions:** Project is `IN_PROGRESS` or `REVISION_REQUESTED`; builder is the assigned builder.  
**Basic Flow:**  
1. Agents module submits an agent version through `ProjectService`.  
2. System validates the source state (`IN_PROGRESS` or `REVISION_REQUESTED`).  
3. Project becomes `SUBMITTED`.  

**Alternative Flows:**  
- A1 (invalid state): Invalid source state returns `PROJECT_INVALID_STATE`.  

**Postconditions:** Project becomes `SUBMITTED`.  
**Special Requirements:** State transition governed by `ProjectService` contract.

### UC-005-10 Request changes
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

**ID:** UC-005-10  
**Actors:** Test Chat module through `ProjectService`  
**Description:** The client requests a revision of the submitted agent (up to two revisions).  
**Preconditions:** Project is `SUBMITTED`; revision count is less than 2; caller is the client.  
**Basic Flow:**  
1. Client requests a revision through `ProjectService`.  
2. Project becomes `REVISION_REQUESTED`.  
3. Revision count increments by one.  
4. `ProjectChangesRequested` event is published.  

**Alternative Flows:**  
- A1 (limit reached): A third revision request returns `REVISION_LIMIT_REACHED`.  

**Postconditions:** Project becomes `REVISION_REQUESTED`, revision count increments, and `ProjectChangesRequested` is published.  
**Special Requirements:** Maximum two revision requests per project.

### UC-005-11 Approve project
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

**ID:** UC-005-11  
**Actors:** Test Chat module through `ProjectService`  
**Description:** The client approves the submitted agent work, releasing escrow to the builder.  
**Preconditions:** Project is `SUBMITTED`; caller is the client.  
**Basic Flow:**  
1. Client approves submitted work through `ProjectService`.  
2. Escrow is released (builder receives amount minus fee, platform receives fee).  
3. Project becomes `APPROVED`.  
4. Approval events are published.  

**Alternative Flows:**  
- A1 (rollback): Escrow or state failure rolls back the transaction.  

**Postconditions:** Escrow is released, project becomes `APPROVED`, and approval events are published.  
**Special Requirements:** Escrow release runs inside the project transaction via wallet service.

### UC-005-12 Report violation
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

**ID:** UC-005-12  
**Actors:** Project member  
**Description:** A project member opens a dispute on an active project.  
**Preconditions:** Project is `IN_PROGRESS`, `SUBMITTED` or `REVISION_REQUESTED`; no open report exists for the project.  
**Basic Flow:**  
1. Project member opens a dispute.  
2. Project becomes `DISPUTED`.  
3. Previous state is saved for possible restoration.  

**Alternative Flows:**  
- A1 (duplicate): A duplicate open report returns `REPORT_ALREADY_OPEN`.  

**Postconditions:** Project becomes `DISPUTED` and previous state is saved.  
**Special Requirements:** Administrator resolves the dispute through UC-005-13.

### UC-005-13 Resolve dispute
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

**ID:** UC-005-13  
**Actors:** Administrator  
**Description:** The administrator resolves a dispute by choosing release, refund or dismiss.  
**Preconditions:** Project is `DISPUTED`; report is `OPEN`; release additionally requires a submitted version before the dispute.  
**Basic Flow:**  
1. Administrator chooses an outcome: release, refund or dismiss.  
2. Release: approves the project, releases escrow, restores or sets final state.  
3. Refund: cancels the project and refunds the client.  
4. Dismiss: restores `status_before_dispute`.  

**Alternative Flows:**  
- A1 (invalid release): Release from `IN_PROGRESS`, invalid outcome or invalid state is rejected.  
- A2 (no submitted version): Release requires a submitted version before the dispute; otherwise rejected.  

**Postconditions:** Release approves, refund cancels, or dismiss restores `status_before_dispute`.  
**Special Requirements:** Administrator-only; release requires a submitted version before the dispute.

### UC-005-14 Handle request cancellation
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

**ID:** UC-005-14  
**Actors:** Requests module event  
**Description:** The proposals module reacts to a `RequestCancelled` event by rejecting submitted proposals.  
**Preconditions:** `RequestCancelled` is published; matching submitted proposals exist for the request.  
**Basic Flow:**  
1. `RequestCancelled` event is published by the requests module.  
2. Proposals module changes submitted proposals for that request to `REJECTED`.  

**Alternative Flows:**  
- A1 (terminal proposals): No proposal state is changed for accepted or already terminal proposals.  

**Postconditions:** Submitted proposals for the cancelled request become `REJECTED`.  
**Special Requirements:** Reacts to an event; `requests` never calls `proposals` directly.

## Traceability
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

| Use case | API or service | State contract | Events | Test cases |
|---|---|---|---|---|
| UC-005-01, UC-005-02, UC-005-04 | Proposals API and builder view | `SUBMITTED`, `WITHDRAWN` | None | `TC-005-001` through `TC-005-005`, `TC-005-010` |
| UC-005-03, UC-005-05 | Proposal comparison and select endpoint | `PUBLISHED` request to `ASSIGNED`; project `IN_PROGRESS` | None | `TC-005-006` through `TC-005-012` |
| UC-005-06, UC-005-07 | Project list and detail endpoints | Membership visibility | None | `TC-005-013`, `TC-005-014` |
| UC-005-08 | Cancel project endpoint | `IN_PROGRESS` to `CANCELLED` | `ProjectClosed` | `TC-005-015`, `TC-005-016` |
| UC-005-09, UC-005-10, UC-005-11 | `ProjectService` methods | Submit, revision and approve transitions | `ProjectChangesRequested`; `ProjectApproved` and `ProjectClosed` on approval | `TC-005-017` through `TC-005-021` |
| UC-005-12, UC-005-13 | `ProjectService` dispute methods | Disputed transitions and restoration | Approval and closure events when resolved | `TC-005-022` through `TC-005-025` |
| UC-005-14 | `RequestCancelled` handler | Submitted proposals to `REJECTED` | Receives `RequestCancelled` | `TC-005-026` |
