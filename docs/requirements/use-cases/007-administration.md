# Administration Use Cases

**Course:** CS300 - CSC13002 - Introduction to Software Engineering  
**Project Assignment:** PA3-2026

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 10/11/2026 | Bế Trọng Cường | docs: rewrite PA3 use-case specs for 004 wallet, 005 proposals and add 007 administration (AF-64) |
| 1.1 | 10/11/2026 | Nguyễn Văn Toàn | docs: correct audit, template removal and test references in 007 use cases (AF-64) |
| 1.2 | 11/11/2026 | Nguyễn Thế Phát | docs: add UI prototype screenshots for 002-005 and 007 use cases (AF-66) |

## Scope
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

This document defines feature `007`: platform administration. Administrators supervise marketplace activity by approving or blocking builder accounts, managing agent configuration templates, reviewing violation reports, deciding how held escrow funds are handled when resolving reported issues, and inspecting simulated wallet transaction records.

## Actors and Rules
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn

| Actor | Responsibility |
|---|---|
| Administrator | Approves or blocks builders, manages templates, reviews violation reports, decides escrow outcomes on disputes, and inspects transaction records. |
| Builder | Subject to approval, blocking and template availability; cannot perform administrator actions. |
| Client | Indirectly affected by builder approval/blocking and dispute outcomes; cannot perform administrator actions. |
| System | Enforces that only administrators can access administration endpoints, and records every money movement of a dispute decision in the transaction history. |

Only administrators may change builder account status, builder approval status, template availability, or dispute resolution outcomes. Administration screens belong to feature 007; the underlying dispute state transitions are owned by feature 005 (`ProjectService`).

## Use Cases
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

### UC-007-01 Approve or reject builder
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

**ID:** UC-007-01  
**Actors:** Administrator  
**Description:** The administrator approves or rejects a builder profile so the builder can (or cannot) participate in the marketplace.  
**Preconditions:** Caller is an administrator; target user has a builder profile.  
**Basic Flow:**  
1. Administrator approves or rejects a builder through the accounts service.  
2. System updates the builder's approval status and review time.  
3. An approved builder may submit proposals; a rejected builder may not.  

**Alternative Flows:**  
- A1 (missing profile): Missing profile or invalid target returns `NOT_FOUND`.  

**Postconditions:** Builder approval status and review time are updated.  
**Special Requirements:** Administrator-only action through `BuilderService.set_approval`.

**Prototype:**

Screens captured from the running application.

![Step 1 - Builder approvals list](prototypes/007/uc-007-01-01-builder-approvals-list.png)
*Figure 007-01-1: Builder approvals lists builder profiles with status tabs (`All`, `Pending`, `Approved`, `Rejected`), skills, portfolio counts, ratings, and Reject / Approve actions (basic flow, step 1).*

![Step 1 - Approve builder confirmation dialog](prototypes/007/uc-007-01-01-approve-confirm.png)
*Figure 007-01-2: Clicking Approve opens a confirmation dialog before updating the builder's marketplace approval status (basic flow, step 1).*

![Step 2 - Updated builder approval statuses](prototypes/007/uc-007-01-02-builder-approved-and-rejected.png)
*Figure 007-01-3: After approving Thu Hà and rejecting Khang Đỗ, each row reflects its updated `Approved` or `Rejected` status badge and review timestamp (basic flow, steps 2–3).*

### UC-007-02 Block or unblock user
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

**ID:** UC-007-02  
**Actors:** Administrator  
**Description:** The administrator blocks or unblocks a user account, controlling marketplace participation.  
**Preconditions:** Caller is an administrator; target user exists.  
**Basic Flow:**  
1. Administrator blocks or unblocks a user through the accounts service.  
2. System changes the user account status (`ACTIVE` or `BLOCKED`).  
3. Blocking revokes all refresh tokens for the user.  

**Alternative Flows:**  
- A1 (invalid target): Invalid target or missing user returns `NOT_FOUND`.  

**Postconditions:** User status changes; blocking revokes all refresh tokens.  
**Special Requirements:** Administrator-only action through `UserService.block_user` / `unblock_user`.

**Prototype:**

Screens captured from the running application.

![Step 1 - Admin users directory](prototypes/007/uc-007-02-01-admin-users-list.png)
*Figure 007-02-1: Users lists platform accounts with search, role and status filters, showing `Active` and `Blocked` badges alongside Block / Unblock actions while marking the signed-in admin row as `You` (basic flow, step 1).*

![Step 1 - Block user confirmation dialog](prototypes/007/uc-007-02-01-block-confirm.png)
*Figure 007-02-2: Clicking Block opens a confirmation dialog warning that blocking signs the user out and revokes active sessions (basic flow, step 1).*

![Step 2 - Updated account statuses](prototypes/007/uc-007-02-02-user-status-updated.png)
*Figure 007-02-3: Confirming Block or Unblock updates the user row between `Blocked` and `Active` immediately (basic flow, steps 2–3).*

### UC-007-03 Manage templates
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn, M3 - Nguyễn Thế Phát

**ID:** UC-007-03  
**Actors:** Administrator  
**Description:** The administrator manages the agent configuration templates available to builders.  
**Preconditions:** Caller is an administrator; administrator opens the template management screen.  
**Basic Flow:**  
1. Administrator adds, edits, enables or disables a starter agent configuration template. Templates are never deleted; a disabled template is hidden from builders but kept for agents that already use it.  
2. System updates the template catalog.  
3. Builders see only available (enabled) templates when starting a new agent configuration.  

**Alternative Flows:**  
- A1 (invalid template): Invalid template data returns a validation error and no catalog change occurs.  

**Postconditions:** Template catalog is updated; builders see enabled templates.  
**Special Requirements:** Administrator-only; templates are starter configurations used by feature 006 agent configuration.

**Prototype:**

Screens captured from the running application.

![Step 1 - Agent templates catalog](prototypes/007/uc-007-03-01-templates-catalog.png)
*Figure 007-03-1: Agent templates displays starter template cards with availability switches, summary counts, New template, and Edit actions without any delete option (basic flow, step 1).*

![Step 1 - Template configuration editor](prototypes/007/uc-007-03-01-template-editor-form.png)
*Figure 007-03-2: Opening Edit or New template displays the structured form for name, slug, category, starter instructions, sample answers, handoff rules, and availability toggle (basic flow, step 1).*

![Step 2 - Template catalog updated](prototypes/007/uc-007-03-02-template-toggled-saved.png)
*Figure 007-03-3: Saving changes or toggling availability updates the template catalog and active count shown to builders (basic flow, steps 2–3).*

![A1 - Template validation error](prototypes/007/uc-007-03-a1-template-validation-error.png)
*Figure 007-03-4: Invalid template configuration data surfaces field-level `AGENT_CONFIG_INVALID` validation errors without altering the catalog (alternative flow A1).*

### UC-007-04 Review violation report
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

**ID:** UC-007-04  
**Actors:** Administrator  
**Description:** The administrator reviews a violation report opened by a project member.  
**Preconditions:** Caller is an administrator; a project is `DISPUTED` with an `OPEN` report.  
**Basic Flow:**  
1. Administrator opens the violation report and reviews the project history, messages and submitted versions.  
2. System displays the report details and the project's state before the dispute.  

**Alternative Flows:**  
- A1 (no open report): No open report exists; administrator cannot review a non-existent report.  

**Postconditions:** Report details and pre-dispute project state are displayed to the administrator.  
**Special Requirements:** Read-only review; resolution is performed in UC-007-05.

**Prototype:**

Screens captured from the running application.

![Step 1 - Reviewing an open violation report](prototypes/007/uc-007-04-01-review-open-report.png)
*Figure 007-04-1: Selecting Review on an `Open` report opens the detail side panel displaying the reporter, linked project, held escrow amount of \$1,200.00, and full report statement (basic flow, steps 1–2).*

![A1 - No open violation reports](prototypes/007/uc-007-04-a1-no-open-reports.png)
*Figure 007-04-2: When no open reports exist under the `Open` tab, Reports displays the all-clear empty state so no report can be opened for review (alternative flow A1).*

### UC-007-05 Resolve dispute (release, refund or dismiss)
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

**ID:** UC-007-05  
**Actors:** Administrator  
**Description:** The administrator decides how held escrow funds are handled when resolving a reported issue: release to builder, refund to client, or dismiss.  
**Preconditions:** Caller is an administrator; project is `DISPUTED`; report is `OPEN`; release additionally requires a submitted version before the dispute.  
**Basic Flow:**  
1. Administrator chooses an outcome: release, refund or dismiss.  
2. **Release:** approves the project, releases escrow (builder receives amount minus fee, platform receives fee), and publishes approval events.  
3. **Refund:** cancels the project, refunds the client the full held amount, and escrow becomes `REFUNDED`.  
4. **Dismiss:** restores `status_before_dispute` and closes the report without fund movement.  

**Alternative Flows:**  
- A1 (invalid release): Release from `IN_PROGRESS` (no submitted version), invalid outcome, or invalid state is rejected.  
- A2 (no submitted version): Release requires a submitted version before the dispute; otherwise the administrator must choose refund or dismiss.  

**Postconditions:** Release approves and releases escrow, refund cancels and refunds the client, or dismiss restores `status_before_dispute`.  
**Special Requirements:** Administrator-only; fund movement runs through the wallet service inside the project transaction; release requires a submitted version before the dispute.

**Prototype:**

Screens captured from the running application.

![Step 2 - Release escrow confirmation dialog](prototypes/007/uc-007-05-02-release-confirm.png)
*Figure 007-05-1: Choosing Release with a decision note opens a confirmation dialog before approving the project and releasing escrow minus the platform fee to the builder (basic flow, step 2).*

![Step 3 - Refund client confirmation dialog](prototypes/007/uc-007-05-03-refund-confirm.png)
*Figure 007-05-2: Choosing Refund opens a confirmation dialog before cancelling the project and returning the full held escrow to the client wallet (basic flow, step 3).*

![Step 4 - Resolved report status](prototypes/007/uc-007-05-04-report-resolved.png)
*Figure 007-05-3: After confirming an outcome (`Release`, `Refund`, or `Dismiss`), the report transitions to `Resolved` and records the administrator's decision (basic flow, steps 2–4).*

![A1 / A2 - Release rejected when no version was submitted](prototypes/007/uc-007-05-a1-release-no-submitted-version.png)
*Figure 007-05-4: Attempting to release escrow on a project that was disputed from `IN_PROGRESS` without a submitted agent version is rejected with an error banner requiring Refund or Dismiss instead (alternative flows A1, A2).*

### UC-007-06 Inspect transaction records
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn, M3 - Nguyễn Thế Phát

**ID:** UC-007-06  
**Actors:** Administrator  
**Description:** The administrator inspects simulated wallet and escrow transaction records for marketplace oversight.  
**Preconditions:** Caller is an administrator; administrator opens the administration transaction list.  
**Basic Flow:**  
1. Administrator filters and paginates the transaction list.  
2. System returns matching wallet and escrow transactions with `balance_after_cents` and timestamps.  

**Alternative Flows:**  
- A1 (permission): A non-administrator is rejected by the API permission layer.  

**Postconditions:** Matching transactions are returned with pagination.  
**Special Requirements:** Read-only; administrator-only access. Transaction rows are append-only, so the list is a complete record of wallet and escrow movements. Approval, blocking and template changes are not money movements and do not appear in it.

**Prototype:**

Screens captured from the running application.

![Step 1 - Admin transaction ledger](prototypes/007/uc-007-06-01-admin-transactions.png)
*Figure 007-06-1: Transactions displays append-only wallet and escrow rows across the platform with page summary totals, type/user/project filters, amounts, and `Balance after` columns (basic flow, steps 1–2).*

![A1 - Non-administrator blocked from /admin/transactions](prototypes/007/uc-007-06-a1-non-admin-forbidden.png)
*Figure 007-06-2: A non-administrator attempting to open `/admin/transactions` is blocked from accessing administration transaction records (alternative flow A1).*

## Traceability
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn

| Use case | API or service | State contract | Events | Test cases |
|---|---|---|---|---|
| UC-007-01 | `BuilderService.set_approval` | `PENDING`, `APPROVED`, `REJECTED` | None | `TC-007-001`, `TC-007-002` |
| UC-007-02 | `UserService.block_user`, `unblock_user` | `ACTIVE`, `BLOCKED` | Session revocation on block | `TC-007-003`, `TC-007-004` |
| UC-007-03 | Template management API | Template enabled/disabled | None | `TC-007-005` through `TC-007-008` |
| UC-007-04 | Dispute report view | `DISPUTED`, report `OPEN` | None | `TC-007-009`, `TC-007-010` |
| UC-007-05 | `ProjectService` dispute methods | Dispute release/refund/dismiss | Approval and closure events when resolved | `TC-007-011` through `TC-007-014` |
| UC-007-06 | `WalletService.list_all_transactions` | Read only | None | `TC-007-015`, `TC-007-016` |

TODO: The `TC-007-*` test cases are not written yet. Add them to `docs/test/` (as for `docs/test/004-wallet-tests.md`) and keep these IDs.
