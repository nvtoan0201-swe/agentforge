# Administration Use Cases

**Course:** CS300 - CSC13002 - Introduction to Software Engineering  
**Project Assignment:** PA5-2026

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 10/11/2026 | Bế Trọng Cường | docs: rewrite PA3 use-case specs for 004 wallet, 005 proposals and add 007 administration (AF-64) |
| 1.1 | 10/11/2026 | Nguyễn Văn Toàn | docs: correct audit, template removal and test references in 007 use cases (AF-64) |
| 1.2 | 11/11/2026 | Nguyễn Thế Phát | docs: add UI prototype screenshots for 002-005 and 007 use cases (AF-66) |
| 1.3 | 21/12/2026 | Nguyễn Minh Quân | docs: renumber 007 use cases to match the use-case model (AF-105) |

## Scope
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

This document defines feature `007`: platform administration. Administrators supervise marketplace activity by approving or blocking builder accounts, reviewing violation reports that project members open, deciding how held escrow funds are handled when resolving reported issues, and inspecting simulated wallet transaction records.

## Actors and Rules
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn, M4 - Nguyễn Minh Quân

| Actor | Responsibility |
|---|---|
| Administrator | Approves or blocks builders, manages templates (UC-006-10), reviews violation reports, decides escrow outcomes on disputes, and inspects transaction records. |
| Builder | Subject to approval, blocking and template availability; reports a violation on a project they belong to (UC-007-03); cannot perform administrator actions. |
| Client | Indirectly affected by builder approval/blocking and dispute outcomes; reports a violation on a project they belong to (UC-007-03); cannot perform administrator actions. |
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

### UC-007-03 Report violation
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**ID:** UC-007-03  
**Actors:** Client or Builder who is a member of the project  
**Description:** A project member reports a problem with an active project, so an administrator can decide what happens to the held escrow.  
**Preconditions:** The member is signed in; the project is `IN_PROGRESS`, `SUBMITTED` or `REVISION_REQUESTED`; the project has no open report.  
**Basic Flow:**  
1. The member opens the project's **Report** tab, which shows the **Report a problem** form.  
2. The member chooses what happened (**Non-delivery**, **Poor quality**, **Abuse** or **Other**), describes it in 20 to 2,000 characters and chooses **Send report**.  
3. The system stores an `OPEN` report and moves the project to `DISPUTED` through UC-005-12, keeping the status before the dispute for a later Dismiss.  
4. The system shows "Report submitted. An administrator will review it." and opens the project overview, which shows the status **Disputed** and no longer offers **Cancel project**.  

**Alternative Flows:**  
- A1 (invalid form, at step 2): without a reason the form shows "Choose what happened."; a description shorter than 20 characters shows "Write at least 20 characters explaining what happened."; one longer than 2,000 characters shows "Use at most 2,000 characters.". Nothing is sent.  
- A2 (report already open, at step 3): the system refuses with `409 REPORT_ALREADY_OPEN` and the form shows "The project already has an open report."; no second report is stored.  
- A3 (project in another state, at step 3): for example an `APPROVED` or `CANCELLED` project; the system refuses with `409 PROJECT_INVALID_STATE` and the form shows "The project cannot perform this action in its current state.".  
- A4 (not a member, at step 1): the page shows "Project not found" and no form, as for a project that does not exist.  

**Postconditions:** One `OPEN` report exists for the project, and the project is `DISPUTED` with its previous status saved. No money moves; the escrow stays held until UC-007-04.  
**Special Requirements:** The report and the status change are stored in one transaction. Administrators cannot report.

**Prototype:**

Screens captured from the running application.

![Step 2 - Report a problem form](prototypes/005/uc-005-12-01-report-violation-form.png)
*Figure 007-03-1: The member chooses a reason and explains what went wrong on Report a problem (basic flow, step 2).*

![Step 4 - Project status updated to Disputed](prototypes/005/uc-005-12-02-project-disputed.png)
*Figure 007-03-2: After the report, the project shows the status Disputed while the escrow stays held (basic flow, steps 3 and 4).*

![A2 - Report already open](prototypes/005/uc-005-12-a1-report-already-open.png)
*Figure 007-03-3: A second report on a project with an open report is refused with `REPORT_ALREADY_OPEN` (alternative flow A2).*

### UC-007-04 Resolve report
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**ID:** UC-007-04  
**Actors:** Administrator  
**Description:** The administrator reviews an open violation report and decides what happens to the held escrow: release it to the builder, refund it to the client, or dismiss the report.  
**Preconditions:** Caller is an administrator; a project is `DISPUTED` with an `OPEN` report; Release additionally requires a version submitted before the dispute.  
**Basic Flow:**  
1. The administrator opens **Reports**, where open reports are listed first, and chooses **Review** on an `Open` report.  
2. The system shows the reporter, the project, the amount held in escrow and the full description.  
3. The administrator writes a decision note and chooses **Release**, **Refund** or **Dismiss**; for Release and Refund a confirmation dialog names the project and the amounts.  
4. The system applies the outcome through UC-005-13:  
   - **Release:** approves the project, pays the builder the held amount minus the 10% platform fee (UC-004-06) and creates the hosted agent, as an approval does.  
   - **Refund:** cancels the project and returns the full held amount to the client (UC-004-07).  
   - **Dismiss:** restores the project's status before the dispute; no money moves.  
5. The report becomes **Resolved** with the outcome, the note and the time, and the system shows "Report resolved: released to builder.", "Report resolved: refunded to client." or "Report resolved: dismissed.".  

**Alternative Flows:**  
- A1 (no open report, at step 1): the `Open` tab shows an empty state and there is nothing to review.  
- A2 (missing note, at step 3): the panel shows "Enter a note explaining the decision." and opens no dialog.  
- A3 (Release without a submitted version, at step 4): the system refuses with `409 PROJECT_INVALID_STATE` and the panel shows "This dispute cannot be resolved with that outcome."; the report stays `Open`, the project stays `DISPUTED` and no money moves. The administrator chooses Refund or Dismiss instead.  
- A4 (report already resolved, at step 3): the panel is read-only and shows the earlier decision; a request that still arrives is refused with `409 REPORT_ALREADY_RESOLVED` ("The report was already resolved.") and no money moves.  

**Postconditions:** The report is resolved; the project is `APPROVED` (Release), `CANCELLED` (Refund) or back in its earlier status (Dismiss), and every money movement is in the transaction history.  
**Special Requirements:** Administrator-only; the money movement runs through the wallet service inside the project transaction.

**Prototype:**

Screens captured from the running application.

![Step 1 - Reviewing an open violation report](prototypes/007/uc-007-04-01-review-open-report.png)
*Figure 007-04-1: Selecting Review on an `Open` report opens the detail side panel displaying the reporter, linked project, held escrow amount of \$1,200.00, and full report statement (basic flow, steps 1 and 2).*

![Step 3 - Release escrow confirmation dialog](prototypes/007/uc-007-04-03-release-confirm.png)
*Figure 007-04-2: Choosing Release with a decision note opens a confirmation dialog before approving the project and releasing escrow minus the platform fee to the builder (basic flow, steps 3 and 4).*

![Step 3 - Refund client confirmation dialog](prototypes/007/uc-007-04-03-refund-confirm.png)
*Figure 007-04-3: Choosing Refund opens a confirmation dialog before cancelling the project and returning the full held escrow to the client wallet (basic flow, steps 3 and 4).*

![Step 5 - Resolved report status](prototypes/007/uc-007-04-05-report-resolved.png)
*Figure 007-04-4: After confirming an outcome, the report becomes `Resolved` and records the administrator's decision (basic flow, step 5).*

![A1 - No open violation reports](prototypes/007/uc-007-04-a1-no-open-reports.png)
*Figure 007-04-5: When no open reports exist under the `Open` tab, Reports shows the empty state (alternative flow A1).*

![A3 - Release rejected when no version was submitted](prototypes/007/uc-007-04-a3-release-no-submitted-version.png)
*Figure 007-04-6: Releasing escrow on a project disputed from `IN_PROGRESS` without a submitted version is rejected with an error banner (alternative flow A3).*

### UC-007-05 View all transactions
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn, M3 - Nguyễn Thế Phát, M4 - Nguyễn Minh Quân

**ID:** UC-007-05  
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

![Step 1 - Admin transaction ledger](prototypes/007/uc-007-05-01-admin-transactions.png)
*Figure 007-05-1: Transactions displays append-only wallet and escrow rows across the platform with page summary totals, type/user/project filters, amounts, and `Balance after` columns (basic flow, steps 1–2).*

![A1 - Non-administrator blocked from /admin/transactions](prototypes/007/uc-007-05-a1-non-admin-forbidden.png)
*Figure 007-05-2: A non-administrator attempting to open `/admin/transactions` is blocked from accessing administration transaction records (alternative flow A1).*

## Traceability
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn, M4 - Nguyễn Minh Quân

| Use case | API or service | State contract | Events | Test cases |
|---|---|---|---|---|
| UC-007-01 | `BuilderService.set_approval` | `PENDING`, `APPROVED`, `REJECTED` | None | `TC-007-01` through `TC-007-05` |
| UC-007-02 | `UserService.block_user`, `unblock_user` | `ACTIVE`, `BLOCKED` | Session revocation on block | `TC-007-06`, `TC-007-07` |
| UC-007-03 | `ReportService.report`, `ProjectService.open_dispute` | Project to `DISPUTED`, report `OPEN` | None | `TC-007-12` through `TC-007-16`, `TC-007-24` |
| UC-007-04 | `ReportService.resolve`, `ProjectService` dispute methods | Report `RESOLVED`; project `APPROVED`, `CANCELLED` or restored | Approval and closure events when resolved | `TC-007-17` through `TC-007-21`, `TC-007-24` |
| UC-007-05 | `WalletService.list_all_transactions` | Read only | None | `TC-007-22` |

Template management is UC-006-10 in [006-agents.md](006-agents.md) (`TC-007-08` through `TC-007-11`). The test cases are in [docs/test/test-cases/007-admin.md](../../test/test-cases/007-admin.md); `TC-007-23` and `TC-007-25` cover several use cases.
