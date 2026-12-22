# Proposals and Builder Selection Use Cases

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
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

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

**Prototype:**

Screens captured from the running application.

![Step 1 - Send a proposal form](prototypes/005/uc-005-01-01-submit-proposal-form.png)
*Figure 005-01-1: An approved builder enters a quoted price of \$1,500.00, estimated delivery days, and cover letter while reviewing the live 10% service-fee payout preview (basic flow, step 1).*

![Step 3 - Submitted proposal on My proposals](prototypes/005/uc-005-01-03-proposal-submitted.png)
*Figure 005-01-2: After submitting, the proposal is stored in `SUBMITTED` state (`Waiting` badge) on the builder's My proposals list (basic flow, step 3).*

![A1 - Pending builder blocked from submitting](prototypes/005/uc-005-01-a1-builder-not-approved.png)
*Figure 005-01-3: Submitting from a pending builder account displays the `BUILDER_NOT_APPROVED` alert banner (alternative flow A1).*

![A2 - Duplicate proposal rejected](prototypes/005/uc-005-01-a2-duplicate-proposal.png)
*Figure 005-01-4: Submitting a second proposal on the same published request displays the `PROPOSAL_ALREADY_SUBMITTED` error banner (alternative flow A2).*

![A3 - Request no longer published](prototypes/005/uc-005-01-a3-request-not-published.png)
*Figure 005-01-5: Submitting on a request that is no longer `PUBLISHED` displays the `REQUEST_NOT_PUBLISHED` error banner (alternative flow A3).*

### UC-005-02 View own proposals
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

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

**Prototype:**

Screens captured from the running application.

![Step 2 - Builder's own proposals list](prototypes/005/uc-005-02-02-my-proposals-list.png)
*Figure 005-02-1: My proposals lists only the signed-in builder's own proposals with status tabs and badges (`Waiting`, `Accepted`, `Not picked`, `Withdrawn`), isolating other builders' offers (basic flow, step 2; alternative flow A1).*

![Step 2 - Empty proposals state](prototypes/005/uc-005-02-02-empty-proposals.png)
*Figure 005-02-2: When the builder has not submitted any proposals yet, My proposals displays the empty state with a Find work shortcut (basic flow, step 2).*

### UC-005-03 Compare proposals
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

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

**Prototype:**

Screens captured from the running application.

![Step 2 - Side-by-side proposal comparison](prototypes/005/uc-005-03-02-compare-proposals.png)
*Figure 005-03-1: Compare proposals displays submitted builder cards side by side in stable order with ratings, quoted prices, delivery timelines, focus headlines, and cover letters (basic flow, step 2).*

![A1 - Non-owner client receives NOT_FOUND](prototypes/005/uc-005-03-a1-not-owner.png)
*Figure 005-03-2: A client who does not own the request receives `NOT_FOUND` when opening its proposal comparison URL (alternative flow A1).*

### UC-005-04 Withdraw proposal
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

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

**Prototype:**

Screens captured from the running application.

![Step 1 - Withdraw proposal confirmation dialog](prototypes/005/uc-005-04-01-withdraw-confirm.png)
*Figure 005-04-1: Clicking Withdraw on an active `SUBMITTED` proposal opens the confirmation dialog before removing the offer (basic flow, step 1).*

![Step 2 - Proposal status updated to WITHDRAWN](prototypes/005/uc-005-04-02-proposal-withdrawn.png)
*Figure 005-04-2: After confirming, the proposal row updates to `Withdrawn` (`WITHDRAWN`) without a Withdraw button (basic flow, step 2).*

![A1 - Withdrawing a non-active proposal](prototypes/005/uc-005-04-a1-proposal-not-active.png)
*Figure 005-04-3: Attempting to withdraw a proposal that is already accepted, rejected, or withdrawn displays the `PROPOSAL_NOT_ACTIVE` error toast (alternative flow A1).*

### UC-005-05 Select builder
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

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

**Prototype:**

Screens captured from the running application.

![Step 1 - Hire builder confirmation dialog](prototypes/005/uc-005-05-01-select-builder-confirm.png)
*Figure 005-05-1: Clicking Hire Minh · hold \$1,500 opens the confirmation dialog summarizing the escrow hold before creating the project (basic flow, step 1).*

![Step 5 - Project created with escrow held](prototypes/005/uc-005-05-05-project-created-escrow-held.png)
*Figure 005-05-2: After confirming selection, the client lands on the new `IN_PROGRESS` project workspace showing \$1,500.00 held in escrow and the assigned builder (basic flow, steps 2–5).*

![A1 - Insufficient wallet balance](prototypes/005/uc-005-05-a1-insufficient-balance.png)
*Figure 005-05-3: When the client's available wallet balance cannot cover the proposal price, selection rolls back and shows an insufficient-balance error banner with a Top up wallet link (alternative flow A1).*

![A2 - Concurrent or repeated selection](prototypes/005/uc-005-05-a2-concurrent-selection.png)
*Figure 005-05-4: A repeated or concurrent selection attempt on an already assigned request is rejected so at most one project is created (alternative flow A2).*

### UC-005-06 List projects
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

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

**Prototype:**

Screens captured from the running application.

![Step 2 - Projects list scoped to caller](prototypes/005/uc-005-06-02-projects-list.png)
*Figure 005-06-1: Projects displays only projects where the signed-in user is a member, with status filter tabs and held/released escrow amounts (basic flow, step 2; alternative flow A1).*

![Step 2 - Empty projects list](prototypes/005/uc-005-06-02-empty-projects.png)
*Figure 005-06-2: When the user has no projects yet, Projects displays the empty state (basic flow, step 2).*

### UC-005-07 View project
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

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

**Prototype:**

Screens captured from the running application.

![Step 2 - Project detail workspace](prototypes/005/uc-005-07-02-project-overview.png)
*Figure 005-07-1: Project detail displays the project status stepper, held escrow card, counterpart summary, version list, and workspace navigation tabs according to the caller's role (basic flow, step 2).*

![A1 - Non-member receives NOT_FOUND](prototypes/005/uc-005-07-a1-project-not-found.png)
*Figure 005-07-2: Opening a project URL where the caller is neither a project member nor an administrator renders the `NOT_FOUND` state (alternative flow A1).*

### UC-005-08 Cancel project
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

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

**Prototype:**

Screens captured from the running application.

![Step 1 - Cancel project confirmation dialog](prototypes/005/uc-005-08-01-cancel-project-confirm.png)
*Figure 005-08-1: Before any agent version has been submitted, clicking Cancel project opens the confirmation dialog explaining that the full escrow will be refunded to the client wallet (basic flow, step 1).*

![Step 3 - Project cancelled and escrow refunded](prototypes/005/uc-005-08-03-project-cancelled.png)
*Figure 005-08-2: After confirming, the project transitions to `CANCELLED` (`Cancelled`) and the held escrow is refunded to the client's wallet balance (basic flow, steps 2–3).*

![A1 - Cancel blocked after version submission](prototypes/005/uc-005-08-a1-already-submitted.png)
*Figure 005-08-3: Once a builder has submitted an agent version, attempting to cancel returns `PROJECT_ALREADY_SUBMITTED` and keeps the project active (alternative flow A1).*

### UC-005-09 Submit version
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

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

**Prototype:**

No screen of its own; it runs inside UC-006-09 (see the prototype in [006-agents.md](006-agents.md)).

### UC-005-10 Request changes
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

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

**Prototype:**

No screen of its own; it runs inside UC-008-03 (see the prototype in [008-testchat.md](008-testchat.md)).

### UC-005-11 Approve project
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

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

**Prototype:**

No screen of its own; it runs inside UC-008-02 (see the prototype in [008-testchat.md](008-testchat.md)).

### UC-005-12 Report violation
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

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

**Prototype:**

Screens captured from the running application.

![Step 1 - Report a problem form](prototypes/005/uc-005-12-01-report-violation-form.png)
*Figure 005-12-1: A project member selects a violation reason (`Non-delivery`, `Poor quality`, `Abuse`, or `Other`) and explains what went wrong on Report a problem (basic flow, step 1).*

![Step 2 - Project status updated to DISPUTED](prototypes/005/uc-005-12-02-project-disputed.png)
*Figure 005-12-2: Submitting the report transitions the project to `DISPUTED` (`Disputed`) while keeping the held escrow safe pending administrator review (basic flow, steps 2–3).*

![A1 - Duplicate open report rejected](prototypes/005/uc-005-12-a1-report-already-open.png)
*Figure 005-12-3: Submitting another report while an open report already exists displays the `REPORT_ALREADY_OPEN` error message (alternative flow A1).*

### UC-005-13 Resolve dispute
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát, M4 - Nguyễn Minh Quân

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

**Prototype:**

No screen of its own; it runs inside UC-007-04 (see the prototype in [007-administration.md](007-administration.md)).

### UC-005-14 Handle request cancellation
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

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

**Prototype:**

No screen of its own; it runs inside UC-003-08 (see the prototype in [003-requests.md](003-requests.md)).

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
