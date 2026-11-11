# Feature Specification: Marketplace Administration

**Feature Branch**: `docs/AF-54-speckit-007`

**Created**: 2026-11-09

**Status**: Draft

**Input**: User description: "Marketplace administration. Administrators keep the marketplace trustworthy: only reviewed builders can work, abusive users can be stopped, templates are curated, and disputes over held payments are decided fairly." (full prompt: `docs/onboarding/code/007-admin.md`, Prompt Specify)

## User Scenarios & Testing *(mandatory)*

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

### User Story 1 - Approve or reject builder profiles (Priority: P1)

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

An administrator opens the list of builder profiles, filtered by approval status (pending, approved, rejected). For a pending profile, the administrator reads the builder's headline, bio and skills and either approves or rejects it after confirming the action. An approved builder can browse requests and send proposals. A rejected builder can edit the profile, which puts it back in the pending list for another review.

**Why this priority**: New builders cannot work until an administrator approves them, so without this story no new builder can join the marketplace.

**Independent Test**: Register a builder, create a profile, then as an administrator approve it from the pending list; the builder can now browse requests. Repeat with reject; the builder cannot browse requests, edits the profile and appears in the pending list again.

**Acceptance Scenarios**:

1. **Given** a builder profile is pending, **When** the administrator approves it and confirms, **Then** the profile becomes approved, leaves the pending list and the builder can use builder-only features.
2. **Given** a builder profile is pending, **When** the administrator rejects it and confirms, **Then** the profile becomes rejected and the builder still cannot browse requests or send proposals.
3. **Given** a builder profile is rejected, **When** the builder edits the profile, **Then** the profile is pending again and appears in the administrator's pending list.
4. **Given** a builder profile is rejected, **When** the administrator approves it, **Then** the profile becomes approved.
5. **Given** a builder profile is approved, **When** the administrator tries to reject it, **Then** the action is refused and the profile stays approved.
6. **Given** a user who is not an administrator, **When** they try to list or decide on builder profiles, **Then** access is refused.

---

### User Story 2 - Block or unblock users (Priority: P1)

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

An administrator searches users by email or display name, filters by role (client, builder, administrator) and status (active, blocked), and blocks or unblocks a user after confirming. A blocked user is signed out on every device at once and cannot sign in again until unblocked. Projects that are already in progress are not changed by blocking; the administrator handles them through violation reports.

**Why this priority**: Stopping an abusive user immediately is the main safety tool of the marketplace and is part of the PA3 demonstration.

**Independent Test**: As an administrator, block a signed-in client; the client's next request fails with a "blocked" message and the client cannot sign in. Unblock the client; the client can sign in again.

**Acceptance Scenarios**:

1. **Given** an active user is signed in, **When** the administrator blocks the user and confirms, **Then** the user's status becomes blocked, all of the user's sessions end, and the next action of the user shows that the account was blocked.
2. **Given** a blocked user, **When** the user tries to sign in, **Then** sign-in is refused with a message that the account is blocked.
3. **Given** a blocked user, **When** the administrator unblocks the user and confirms, **Then** the user's status becomes active and the user can sign in.
4. **Given** many users, **When** the administrator searches by part of an email or name and filters by role and status, **Then** only matching users are listed, page by page.
5. **Given** a user who is not an administrator, **When** they try to list, block or unblock users, **Then** access is refused.

---

### User Story 3 - Report a violation (Priority: P1)

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

The client or the builder of a project that is in progress, submitted, or waiting for revisions reports a violation from the project page. They choose a reason (non-delivery, poor quality, abuse, other) and write a description of 20 to 2,000 characters. The project is frozen in a disputed state: the normal project actions (submit, approve, request changes, cancel) stop until an administrator decides. Only one report can be open per project.

**Why this priority**: A report is the only way to start a dispute over held money, and story 4 cannot be demonstrated without it.

**Independent Test**: As the client of an in-progress project, submit a report; the project shows as disputed and the report appears as open in the administrator's report list. A second report on the same project is refused.

**Acceptance Scenarios**:

1. **Given** a project in progress, submitted, or waiting for revisions, **When** its client or builder submits a report with a valid reason and description, **Then** an open report is created and the project becomes disputed.
2. **Given** a project already has an open report, **When** either member submits another report, **Then** the report is refused with a message that a report is already open, and nothing changes.
3. **Given** a project is approved or cancelled, **When** a member tries to report it, **Then** the report is refused because the project is not in a status that can be reported.
4. **Given** a user who is not a member of the project, **When** they try to report it, **Then** the project is treated as not found.
5. **Given** a description shorter than 20 or longer than 2,000 characters, or a missing reason, **When** the member submits the report, **Then** the form shows which field is invalid and no report is created.
6. **Given** two members submit a report for the same project at the same moment, **When** both requests are processed, **Then** exactly one report is created and the other is refused.

---

### User Story 4 - Resolve a violation report (Priority: P1)

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn

An administrator lists reports with open reports first, opens one to read the project summary, the reporter, the reason and the description, and resolves it with one of three decisions and a note (1 to 2,000 characters) explaining the decision:

- **Release:** the held payment is paid to the builder (the builder receives 90% and the platform 10%) and the project becomes approved. Allowed only when the builder has already submitted a version.
- **Refund:** the full held payment returns to the client and the project becomes cancelled.
- **Dismiss:** no money moves and the project returns to the status it had before the report.

Every money decision is applied exactly once, even if the administrator clicks twice or two administrators decide at the same time. A resolved report cannot be resolved again.

**Why this priority**: This is where the platform's escrow promise is kept; a wrong or duplicated decision would create or lose money.

**Independent Test**: Report an in-progress project, then as an administrator refund it; the client's balance increases by the held amount, the project is cancelled and the report shows the refund and the note. Trying to resolve the same report again is refused.

**Acceptance Scenarios**:

1. **Given** an open report on a disputed project whose builder has submitted a version, **When** the administrator releases with a note and confirms, **Then** the builder receives the payment minus the 10% platform fee, the project becomes approved, and the report shows "resolved, release" with the note and the time.
2. **Given** an open report on a disputed project, **When** the administrator refunds with a note and confirms, **Then** the client receives the full held amount, the project becomes cancelled, and the report is resolved as refund.
3. **Given** an open report on a disputed project, **When** the administrator dismisses with a note and confirms, **Then** no money moves, the project returns to the status it had before the report, and the report is resolved as dismiss.
4. **Given** an open report on a project whose builder has not submitted any version, **When** the administrator tries to release, **Then** the release is refused, the report stays open and no money moves.
5. **Given** a resolved report, **When** the administrator tries to resolve it again, **Then** the action is refused with a message that the report was already resolved, and no money moves.
6. **Given** an open report, **When** two resolve requests arrive at the same time, **Then** exactly one is applied and the other is refused as already resolved.
7. **Given** a missing note or a note longer than 2,000 characters, **When** the administrator submits the decision, **Then** the note field is shown as invalid and nothing changes.
8. **Given** a list with open and resolved reports, **When** the administrator opens the report list, **Then** open reports appear first, and the list can be filtered by status and paged.

---

### User Story 5 - View all wallet transactions (Priority: P2)

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

An administrator lists every wallet transaction of the platform, newest first, including the platform's own fee and usage revenue lines. The list can be filtered by transaction type, user and project, alone or together, and is paged. Each line shows the user, the type, the signed amount, the balance after the movement, the project and the time.

**Why this priority**: It lets the administrator check that every decision moved the right amount, but the marketplace still works without it.

**Independent Test**: After a top-up, a hold and a refund, the administrator sees the three movements for that client, filters by the refund type and sees only the refund line.

**Acceptance Scenarios**:

1. **Given** transactions of several users and projects, **When** the administrator opens the list without filters, **Then** all transactions are shown newest first, page by page.
2. **Given** filters by type, user and project, **When** the administrator applies one or several of them, **Then** only matching transactions are shown.
3. **Given** a user who is not an administrator, **When** they try to list all transactions, **Then** access is refused.

---

### User Story 6 - Curate agent templates (Priority: P3)

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

An administrator lists all agent templates, creates a new template (name, description and a starting agent configuration), edits one, and deactivates or reactivates it. A deactivated template is hidden from builders when they start a new agent, but agents that were already started from it keep their configuration.

**Why this priority**: Two templates are seeded already, so builders can work without this story; it improves the quality of starting points over time.

**Independent Test**: Create a template as an administrator; a builder sees it when starting an agent. Deactivate it; the builder no longer sees it, and an agent already started from it is unchanged.

**Acceptance Scenarios**:

1. **Given** the template list, **When** the administrator creates a template with a unique name and a valid configuration, **Then** it appears in the list as active and builders can start from it.
2. **Given** a template name that already exists, **When** the administrator saves a template with that name, **Then** the name field shows that the name is taken.
3. **Given** an invalid configuration, **When** the administrator saves the template, **Then** each invalid field is shown next to the field and nothing is saved.
4. **Given** an active template that was used by an existing agent, **When** the administrator deactivates it, **Then** builders no longer see it, and the existing agent keeps its configuration.
5. **Given** a deactivated template, **When** the administrator reactivates it, **Then** builders see it again.

---

### Edge Cases

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- The administrator double-clicks "Release" or "Refund": only one money movement happens; the second request is refused as already resolved.
- A project member reports at the same moment as the client approves or cancels the project: only one of the two status changes wins; the other is refused because the project status changed.
- The escrow of a disputed project is no longer held when the administrator resolves it: the decision is refused, the report stays open, and no money moves.
- A user is blocked while one of their projects is disputed: the report stays open and can still be resolved; the blocked user cannot sign in to see the result until unblocked.
- A builder whose profile is rejected still has projects from before: existing projects are not changed by the approval decision.
- An administrator searches with text that matches no user, or a filter combination with no transaction or report: an empty state is shown, with a way to clear the filters.
- A reporter writes exactly 20 or exactly 2,000 characters: the report is accepted; 19 or 2,001 characters are refused.

## Requirements *(mandatory)*

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

### Functional Requirements

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**Access**

- **FR-001**: Only administrators MUST be able to use the builder, user, report, transaction and template administration functions; every other user MUST be refused.
- **FR-002**: Only the client or the builder of a project MUST be able to report a violation on that project; any other user MUST be told that the project was not found.

**Builder approval**

- **FR-003**: Administrators MUST be able to list builder profiles filtered by approval status (pending, approved, rejected), page by page, with the builder's name, headline, skills and rating.
- **FR-004**: Administrators MUST be able to approve a pending or rejected profile and reject a pending profile; an approved profile MUST NOT be rejected.
- **FR-005**: When a rejected builder edits the profile, the profile MUST return to pending.

**User status**

- **FR-006**: Administrators MUST be able to search users by part of the email or display name and filter by role and status, page by page.
- **FR-007**: Administrators MUST be able to block an active user and unblock a blocked user, after confirming the action.
- **FR-008**: Blocking a user MUST end all of the user's sessions at once and MUST prevent the user from signing in until unblocked.
- **FR-009**: Blocking a user MUST NOT change the status of the user's projects.

**Templates**

- **FR-010**: Administrators MUST be able to list all templates, including deactivated ones, create a template with a unique name (1–80 characters), a description (up to 500 characters) and a valid agent configuration, edit a template, and deactivate or reactivate it.
- **FR-011**: Deactivated templates MUST be hidden from builders, and agents already started from them MUST keep their configuration.

**Violation reports**

- **FR-012**: A project member MUST be able to report a violation with a reason (non-delivery, poor quality, abuse, other) and a description of 20 to 2,000 characters.
- **FR-013**: A report MUST be accepted only when the project is in progress, submitted or waiting for revisions; the project MUST then become disputed, and the system MUST remember the status it had before.
- **FR-014**: At most one report per project MUST be open at any time, also when two reports are submitted at the same moment.
- **FR-015**: While a project is disputed, its normal actions (submit, approve, request changes, cancel) MUST be refused.
- **FR-016**: Administrators MUST be able to list reports with open reports first, filter them by status, and see the project title, the reporter, the reason, the description and, for resolved reports, the decision, the note and the time.
- **FR-017**: Administrators MUST be able to resolve an open report with exactly one decision (release, refund or dismiss) and a note of 1 to 2,000 characters.
- **FR-018**: Release MUST pay the held amount to the builder minus the 10% platform fee (rounded half up, the two parts always adding up to the held amount) and make the project approved; it MUST be allowed only when the builder submitted a version before the dispute.
- **FR-019**: Refund MUST return the full held amount to the client and make the project cancelled.
- **FR-020**: Dismiss MUST move no money and MUST return the project to the status it had before the dispute.
- **FR-021**: The report decision, the project status change and the money movement MUST succeed or fail together; if any part fails, nothing changes and the report stays open.
- **FR-022**: Each report MUST be resolved at most once, also when the same decision is sent twice or two decisions arrive at the same time; a later attempt MUST be refused with a message that the report was already resolved.
- **FR-023**: A resolved report MUST record who resolved it, when, the decision and the note.

**Transactions**

- **FR-024**: Administrators MUST be able to list all wallet transactions, including the platform's own lines, newest first, page by page, filtered by type, user and project alone or together.

**Interface**

- **FR-025**: Every administrator action that moves money or changes a user's access (approve, reject, block, unblock, release, refund, dismiss) MUST ask for confirmation, naming the user or project and, for money decisions, the amount.
- **FR-026**: Every list MUST show loading, empty, error and data states, and keep its filters and page in the address so a page can be reloaded or shared.

### Key Entities

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Violation report** (owned by this feature): a complaint by a project member about one project. It has the project, the reporter, a reason, a description, a status (open or resolved) and, once resolved, the decision (release, refund or dismiss), the note, the administrator who resolved it and the time.
- **Builder profile** (owned by accounts): the builder's public profile and its approval status (pending, approved, rejected). This feature changes only the approval status.
- **User** (owned by accounts): an account with a role and a status (active or blocked). This feature changes only the status.
- **Project** (owned by proposals): the work between a client and a builder. This feature asks the project owner to move it into and out of the disputed status.
- **Wallet transaction** (owned by wallet): one money movement. This feature only reads them.
- **Agent template** (owned by agents): a named starting configuration for new agents, active or deactivated.

## Success Criteria *(mandatory)*

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

### Measurable Outcomes

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **SC-001**: In 100% of tested cases, a report decision moves money at most once, including double clicks and two decisions sent at the same moment.
- **SC-002**: After any release, refund or dismiss, the total money of all wallets plus all held payments is unchanged, and released parts add up exactly to the held amount.
- **SC-003**: A blocked user loses access within one request: the next action after blocking is refused and a new sign-in is refused.
- **SC-004**: An administrator can find a user by part of the email and block them in under 1 minute.
- **SC-005**: An administrator can open a report, read it and record a decision with a note in under 2 minutes.
- **SC-006**: A project member can submit a violation report in under 2 minutes from the project page.
- **SC-007**: Every administration function refuses non-administrators in 100% of tested cases.
- **SC-008**: The PA3 demonstration scenario (approve a builder, report a project, refund it, check both wallets, block a user who then cannot sign in) completes without manual database changes.

## Assumptions

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- Accounts and builder profiles (feature 002), the wallet (feature 004), projects with dispute support (feature 005) and the template endpoints (feature 006) are already merged; this feature uses them and does not change their rules.
- The template functions reuse the template service of the agents feature; this feature adds only the administration screen.
- Administrators are created by the seed data; there is no screen to create administrators.
- Reports cannot be edited or withdrawn after they are submitted; only an administrator closes them.
- Reports do not include file attachments; evidence is written in the description.
- Notifications (e-mail, in-app) about decisions are out of scope; members see the result on the project page.
- The amounts, statuses, limits and error messages are those of the AgentForge design documents in `docs/analysis-and-design/`.
