# Feature Specification: Knowledge-grounded Test Chat and Approval

- **Feature Branch**: `docs/AF-74-speckit-008`
- **Created**: 2026-11-25
- **Status**: Draft
- **Input**: AF-74 and [the feature 008 guide](../../../docs/onboarding/code/008-testchat.md).

## User Scenarios & Testing
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

### User Story 1 — Open test chat on the latest submission (P1)
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

As the project's client, I want to open a session on the latest submitted version so I can evaluate the agent before releasing the held payment.

**Independent test**: Submit a version and open a session as the client. The session shows the version number and 50 available questions.

1. Given a submitted project with a version, when the client opens a session, then it starts open with zero messages on that version.
2. Given a project outside the submitted state, when the client opens a session, then the request is rejected. A submitted project without a version reports that no version is available.
3. Given a builder or a non-member, when they try to open a session, then access is denied.

### User Story 2 — Inspect a grounded answer (P1)
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

As the project's client, I want to see sources, the selected skill, mock action results and handoff indicators so I can verify the agent follows my configuration.

**Independent test**: Send questions to a submitted test agent with seeded documents, a skill, a mock action and a handoff rule. Inspect the answers and reload the session to verify the details remain available.

1. Given an open session, when the client asks a question covered by the documents, then the answer shows the passages it cites and their sources.
2. Given a question that selects a skill, an action or a handoff, then the answer shows the selected skill, the configured mock result or the handoff indicator as applicable. Test chat uses the platform's AI budget and makes no live action calls. Test questions never deduct simulated credit from the client's wallet.
3. Given a provider failure or timeout, then the client sees an error and the question leaves the session history and remaining allowance unchanged.

### User Story 3 — Respect session limits and preserve history (P1)
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

As the project's client, I want to start another session when one fills up, and revisit older sessions so I can compare submitted versions.

**Independent test**: Complete 50 questions, attempt a 51st, and open a fresh session. Submit a newer version and verify the earlier histories stay readable.

1. The client can send up to 50 successful questions in a session. The 51st is rejected and the client can open another session while the project is submitted.
2. A new submission makes sessions on older versions read-only. Approval or cancellation makes every open session read-only.
3. The client can list sessions and read their messages in order after closure.

### User Story 4 — Approve the latest version (P1)
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

As the project's client, I want to approve the current submission and release the held payment after accepting the agent.

**Independent test**: Approve a submitted project with escrow held. Check the approved project and released escrow, including the builder credit and platform fee.

1. Given a submitted project with held escrow, when the client approves, then the project and the latest version become approved and the escrow is released with a 90% builder share and 10% platform fee under the existing rounding rules.
2. Approval starts the delivery handoff for the approved version. Availability in hosted chat depends on feature 009.
3. Approval outside the submitted state or without held escrow is rejected without a second payment.

### User Story 5 — Request changes with feedback (P1)
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

As the project's client, I want to record what the builder should change and receive a new submission to test.

**Independent test**: Request changes twice on successive submissions with distinct feedback, then try a third request on a new submission.

1. A valid request marks the project and latest version as needing changes, consumes one revision and records the feedback as a project note. Existing sessions remain readable and available until a newer version or project closure.
2. Invalid feedback, an invalid state or an exhausted revision allowance leaves the project and its notes unchanged.

### User Story 6 — Keep a project note history (P2)
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

As the client or builder, I want to read and add project notes so coordination and revision feedback stay with the project. Administrators need read access.

**Independent test**: Add notes from both project accounts and read them as each member and as an administrator. Verify outsiders cannot read them and administrators cannot add them.

1. Valid member notes keep their content, author and creation time and appear oldest first, even across pages.
2. Notes have no edit or delete operation. Non-members cannot read or write them, and administrators have read access only.

### Edge Cases
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

- A session identifier for another project must never expose its messages.
- When a session closes or reaches 50 while the agent is answering, only a still-open session with remaining capacity can save the answer and count the question.
- A blank or overlong question, feedback or note is rejected. Empty histories and empty notes are valid responses.
- Rate-limited questions return retry information. A request blocked before inference leaves the session unchanged.

## Requirements
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

- **FR-001**: Only the project's client may open, list, read and send messages in test chat. For a client outside the project, access is indistinguishable from a missing project.
- **FR-002**: Opening a session requires a submitted project and attaches it to the latest submitted version. New sessions start open, with a count of zero.
- **FR-003**: The client can send questions of 1–2,000 characters to an open session. Conversation history is carried forward in chronological order.
- **FR-004**: The submitted agent answers using the applicable knowledge and configured rules. When the available information does not answer the question, it says so. It exposes cited passages, selected skill, mock action results and handoff status where applicable.
- **FR-005**: Each successful exchange saves the question and answer together and increases the client-message count by one. If the model fails or times out, neither message is saved and the count is unchanged.
- **FR-006**: A session supports at most 50 successful exchanges. Closure and capacity are enforced even if requests overlap. The client can start a new session within the project.
- **FR-007**: A new submission closes sessions for earlier versions. Approval and cancellation close all open sessions. Closed histories remain readable in order.
- **FR-008**: Only the project's client may approve or request changes. Both actions require a submitted project.
- **FR-009**: Approval releases the held payment exactly once, applying the existing 90/10 split and rounding, marks the latest version approved and initiates the delivery handoff.
- **FR-010**: The client can request changes at most twice, with feedback of 1–2,000 characters. Each successful request updates the project and latest version and records its feedback note together.
- **FR-011**: Members can create notes of 1–2,000 characters. Members and administrators can read a paginated, oldest-first history. A note records its author and creation time and is immutable.
- **FR-012**: Sending a question uses the signed-in AI limit of 20 requests per minute per user. The interface shows errors and disables sending while a reply is pending or a session is closed or full.

### Key Entities
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

- **Test session**: One project's client and submitted version, with open or closed status and the number of successful questions.
- **Test message**: A client question or agent answer. Answers can carry citations, a skill, action results and a handoff flag.
- **Project note**: An immutable message by a member, including feedback created by a revision request.

## Success Criteria
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

- **SC-001**: A new test session displays the latest submitted version and allows 50 successful questions. The next question is rejected.
- **SC-002**: A reference conversation shows the expected citation, skill, mock action and handoff indicators after reload.
- **SC-003**: In provider-failure and timeout scenarios, zero new messages are visible and the remaining allowance is unchanged.
- **SC-004**: After a new submission, approval or cancellation, all affected previous histories are readable and reject new messages.
- **SC-005**: One accepted approval releases the whole held amount under the existing 90/10 rounding policy. A repeated approval releases zero additional funds.
- **SC-006**: Two written revision requests create two notes and a third creates zero additional notes. Access checks enforce the client, builder, administrator and outsider rules.

## Dependencies and Scope
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

Submitted configuration and grounded answers come from feature 006. Project transitions and escrow use the established project and wallet flows. Hosted delivery is implemented by feature 009. Prompt tuning with a live provider is a separate optional change.
