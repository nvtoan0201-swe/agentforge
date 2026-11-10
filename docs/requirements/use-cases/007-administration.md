# Administration Use Cases

**Course:** CS300 - CSC13002 - Introduction to Software Engineering  
**Project Assignment:** PA3-2026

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
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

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

### UC-007-02 Block or unblock user
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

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

### UC-007-03 Manage templates
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn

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

### UC-007-04 Review violation report
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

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

### UC-007-05 Resolve dispute (release, refund or dismiss)
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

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

### UC-007-06 Inspect transaction records
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn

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
