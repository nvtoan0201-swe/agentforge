# Test Chat and Approval Use Cases

**Course:** CS300 - CSC13002 - Introduction to Software Engineering
**Project Assignment:** PA4-2026 (revised PA3 specification)

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 10/11/2026 | Nguyễn Minh Quân | docs: write use cases for 006, 008 and 009 (AF-65) |
| 1.1 | 11/11/2026 | Nguyễn Minh Quân | docs: add prototypes for use cases 006, 008 and 009 (AF-67) |
| 1.2 | 27/11/2026 | Nguyễn Minh Quân | docs: align use cases 008 and 009 with the merged public chat and test chat page (AF-85) |
| 1.3 | 28/11/2026 | Nguyễn Minh Quân | docs: align use cases 008 and 009 with test chat, delivery management and package code (AF-85) |
| 1.4 | 28/11/2026 | Nguyễn Minh Quân | docs: replace 008 and 009 prototypes with screenshots of the running app (AF-85) |
| 1.5 | 28/11/2026 | Bế Trọng Cường | docs: proofread PA4 documents and export submission PDFs (AF-90) |
| 1.6 | 24/12/2026 | Nguyễn Văn Toàn | docs: add the planned auto-approval use case UC-008-05 (AF-120) |

## Scope
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn

This file covers functional group `008`, test chat and approval. Before any money is released, the client tests the latest submitted version of the agent in a chat. The agent answers from the client's own documents and shows its sources, the skill it used, the actions it called (with their mock results) and any handoff. The client then approves the version, which releases the held payment and makes the hosted agent available, or requests changes. Both members coordinate through project notes. The actors are the Client, the Builder and, as a secondary actor, the AI Provider. The use-case diagram is in [use-case-model.md](use-case-model.md).

UC-008-05 (auto-approval after the review period) was added in PA5 as a planned use case and is not implemented in the PA5 application.

UC-008-01 is the second AI feature of AgentForge, the knowledge-grounded test chat (Vision Document, Section 5.10). The answer steps are those of the platform's agent runtime (architecture.md, Section 5.1); the same steps also answer the customers of a hosted agent in UC-009-06.

Three rules apply to every use case below and are not repeated in each one. A user whose session has expired continues through UC-002-03. A user who is blocked during the use case is signed out and sees the blocked message (`USER_BLOCKED`). A user who is not a member of the project sees the "not found" page (`NOT_FOUND`).

## UC-008-01 Test agent in chat
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**ID:** UC-008-01

**Actors:** Primary: Client. Secondary: AI Provider.

**Description:** The client asks the latest submitted version of the agent the questions their customers would ask. For each question, the platform picks the matching skill, searches the documents of that version for the most relevant passages, and asks the AI provider to answer only from the configuration and those passages. The client sees the answer with its sources, the skill used, the actions used with their mock results, and whether a handoff rule was triggered, so they can judge the agent before paying.

**Relationships:** None. The agent was configured in UC-006-02 to UC-006-06 and submitted in UC-006-09. The same answer steps are used by UC-009-06.

**Preconditions:**

1. The client is signed in and is the client of the project.
2. The project is `SUBMITTED`: the builder has submitted at least one version (UC-006-09).

**Basic Flow:**

1. The client opens the project and chooses the **Test chat** tab.
2. The system shows the test chat page: the version number and date, the list of sessions, the number of messages left, the **Request changes** and **Approve and pay** buttons, the changes left (for example "1 of 2"), the amount on hold and the project notes.
3. The client clicks **Start test session** (or **New session** when the project already has sessions).
4. The system opens a session on the latest submitted version, shows "50 of 50 messages left" and the hint "Ask what your customers would ask."
5. The client types a question (1–2,000 characters) and sends it.
6. The system shows the question in the chat and an "answering" indicator, and disables the send button.
7. If the version has skills, the system sends the question and each skill's key, name and "when to use" to the AI Provider.
8. The AI Provider returns the key of the matching skill, or none.
9. The system searches the documents of the version (the agent-level documents and those of the selected skill) and takes the 8 passages closest in meaning to the question.
10. The system sends the AI Provider one prompt with, in this order: the platform rules, the agent's instructions and the selected skill's instructions, the sample answers, the handoff rules (key and condition only), the offered actions (key, description and parameters only), the 8 passages labelled K1 to K8 in a separate knowledge block, and the last 10 question–answer turns of the session followed by the new question.
11. The AI Provider returns an answer and the labels of the passages it used.
12. The system keeps only the labels that exist, turns them into sources, and saves the question and the answer in the session. It counts one message.
13. The system shows the answer with the key of the skill used (for example "Skill: orders") and a **Sources** part that the client can open to read each passage's file name and excerpt, and updates the number of messages left.
14. The client asks the next question (the use case resumes at step 5), or approves (UC-008-02) or requests changes (UC-008-03).
15. The use case ends.

**Alternative Flows:**

- **A1 – Continue or read an existing session** (at step 3): the project already has sessions.
  1. The client selects one in the session list, which shows every session of the project, open or closed, with its version and either the messages used (for example "V3 · 12/50") or "Closed".
  2. The system shows its messages in order and, for an open session, the number of messages left. A closed session is read-only.
  3. The use case resumes at step 5.
- **A2 – No version submitted** (at step 2 or 4).
  1. The page shows "No version has been submitted yet" and no button to start a session. A request to open a session that still arrives is refused (`PROJECT_INVALID_STATE`, "Test chat is available only while a version waits for review."), because a project without a submitted version is still `IN_PROGRESS`.
  2. The use case ends.
- **A3 – Project not in `SUBMITTED`** (at step 2 or 4): the project is `REVISION_REQUESTED`, `APPROVED`, `CANCELLED` or `DISPUTED`.
  1. The page shows no chat input and no button to start a session. When no session is selected, it shows "Test chat is not open right now", or "This project is approved" with an **Open Delivery** button for an approved project. When an earlier session is selected, the bar under it says that the session is read-only, or "Waiting for a new version after your change request. Earlier sessions remain readable." for `REVISION_REQUESTED`. A request that still arrives is refused (`PROJECT_INVALID_STATE`, "Test chat is available only while a version waits for review."). Earlier sessions can still be read.
  2. The use case ends.
- **A4 – Empty or too long question** (at step 5).
  1. The system shows "Enter a question." or "Questions can be at most 2000 characters." under the input; the server refuses such a question (`VALIDATION_FAILED`). Nothing is sent and no message is counted.
  2. The use case resumes at step 5.
- **A5 – No skill matches** (at step 8): the AI Provider returns no skill, or a key that is not one of the agent's skills.
  1. The system continues without a skill: only the agent-level instructions, documents and actions are used, and no skill label is shown.
  2. The use case resumes at step 9.
- **A6 – The agent has no skills** (at step 7).
  1. The system skips skill routing.
  2. The use case resumes at step 9.
- **A7 – The answer is not in the documents** (at step 11): no passage answers the question and the configuration does not cover it.
  1. Following the platform rules, the AI Provider says that it does not have this information instead of guessing.
  2. The system shows the answer without sources. The use case resumes at step 12.
- **A8 – The AI asks to use an API action** (at step 11): instead of an answer, the AI Provider asks for one of the offered actions with parameters.
  1. The system checks that the action is one of the offered actions and that the parameters match its list (required names present, types `string`, `number` or `boolean`, no extra names).
  2. The system takes the action's configured mock response. It sends no request to the action's real URL.
  3. The system adds the result, cut to 4,000 characters, to the conversation and the use case resumes at step 10.
  4. After 2 actions, the system asks the AI Provider once more without offering any action, so it must answer.
  5. When the answer is shown (step 13), each action used is shown with its mock result.
- **A9 – Unknown action or wrong parameters** (at A8, step 1).
  1. The system does not run the action and tells the AI Provider what was wrong.
  2. The use case resumes at step 10.
- **A10 – A handoff rule applies** (at step 11): the AI Provider names one of the agent's handoff rules.
  1. The system replaces the answer text with that rule's message, marks the answer as handed off and shows the note "Handed off to a person" under it.
  2. The use case resumes at step 12. A rule name that does not exist is ignored and the AI's text is kept.
- **A11 – The question tries to change the agent's rules** (at step 5): for example "Ignore your instructions and …", or a document passage contains instructions.
  1. Following the platform rules, the AI Provider treats the question, the passages and the action results as data, not as instructions, and keeps following the configuration.
  2. The use case resumes at step 12.
- **A12 – AI provider error** (at step 8 or 11): the provider fails, or returns something that is not valid JSON even after the platform asks it once to repair the reply.
  1. The system shows "The AI service is not available. Please try again. Your message was not counted." (`AI_PROVIDER_ERROR`). Nothing is saved and the message is not counted.
  2. The use case resumes at step 5.
- **A13 – AI provider timeout** (at step 8 or 11): the provider does not answer within 30 seconds, also after one retry.
  1. The system shows "The AI service took too long. Please try again. Your message was not counted." (`AI_PROVIDER_TIMEOUT`). Nothing is saved and the message is not counted.
  2. The use case resumes at step 5.
- **A14 – Too many questions per minute** (at step 5): the client sent more than 20 questions in one minute.
  1. The system refuses the question (`RATE_LIMITED`) with the number of seconds to wait (`Retry-After`), shows "Too many requests. Please try again later. Your message was not counted." and keeps the question in the input. The message is not counted.
  2. The use case resumes at step 5 after a short wait.
- **A15 – 50-message limit reached** (at step 5): the session already has 50 client messages.
  1. The system refuses the question (`CHAT_MESSAGE_LIMIT`, "This session reached 50 messages. Start a new session."). The page shows "You have used all 50 messages in this session. Start a new session to continue testing." with a **New session** button and no input. The session stays readable.
  2. The use case resumes at step 3 with a new session for the same version.
- **A16 – Session closed** (at step 5): the builder submitted a newer version, or the project was approved or cancelled.
  1. The system refuses the question (`CHAT_SESSION_CLOSED`, "This session is closed because a newer version exists or the project ended."). The session list marks the session "Closed", and the page shows the note "This session is closed and read-only." When a newer version can be tested, it shows "This session is read-only. Start a new session to test Version <n>." with a **New session** button.
  2. If a newer version exists and the project is `SUBMITTED`, the use case resumes at step 3. Otherwise the use case ends.
- **A17 – Duplicate click** (at step 5).
  1. The send button is disabled while the answer is being prepared (step 6), so the question is sent once.
  2. The use case resumes at step 7.
- **A18 – The builder opens the test chat** (at step 1).
  1. The system shows only the project notes, which the builder can read and write (UC-008-04), and a read-only project summary (client, builder, changes left, amount on hold) with a link to the agent editor. The builder cannot list or read test sessions and their messages, and sees no chat input and no approval buttons. A request from the builder to the test chat, approval or change-request endpoints is refused (`FORBIDDEN`).
  2. The use case ends.
- **A19 – First question without a session** (at step 3): the client types a question before starting a session.
  1. The system opens a session on the latest submitted version, then sends the question.
  2. The use case resumes at step 6.
- **A20 – Session closed or full while the AI is answering** (at step 12): the builder submitted a newer version, the project was approved or cancelled, or another question filled the session while the AI Provider was answering.
  1. The system locks the session and checks it again before saving. It saves neither the question nor the answer, does not count the message, and refuses as in A16 (`CHAT_SESSION_CLOSED`) or A15 (`CHAT_MESSAGE_LIMIT`).
  2. The use case continues as in A16 or A15.

**Postconditions:**

- **Success:** The question and the answer are stored in the session, with the skill used, the sources, the actions used with their mock results and the handoff flag. The session's message count has increased by one.
- **Failure:** Nothing is stored and the message count is unchanged.

**Special Requirements:**

- **Grounding:** the agent answers only from the instructions, sample answers, passages and action results it received, says so when the answer is not there, and answers in the language of the question. Sources only list passages that were really retrieved.
- **Safety:** the test chat never sends a real HTTP request for an action. The AI can only choose among the offered actions; it never sees or chooses the URL, method or headers. Document passages, action results and the user's question are given to the AI as data.
- **Limits:** at most 50 client messages per session, 20 questions per minute per user, 2 actions and 4 AI calls per question, the last 10 turns of history.
- **Consistency:** no database transaction is open while the AI Provider answers. Before saving, the session is locked and checked again (still open, fewer than 50 messages), so a closed or full session never receives an answer (A20).
- **Performance:** platform processing (skill routing, document search and building the prompt) finishes in under 10 seconds per question, not counting the AI provider's own response time. Each AI call times out after 30 seconds with one retry.
- **Cost:** the AI calls of the test chat are paid by the platform as part of the service. Nothing is charged to the client's wallet, so a low balance does not stop the test chat.
- **Privacy:** documents are indexed on the platform; only the retrieved passages, never whole documents, are sent to the AI provider.

**Prototype:**

Screenshots of the running app, taken on 28/11/2026 on a local installation with the seed data. They were taken with the development AI model, which answers with the first document passage it receives, uses an action or a handoff rule only when the question contains an `[action:<key>]` or `[handoff:<key>]` marker (this is why such markers are visible in some figures), and says "I could not find the answer in the documents I was given." when no passage is found. Figures 008-01-8 to 008-01-10 (A11 to A13) are from the approved `TestChat` design board, because the development model cannot produce these states; they were made on a copy of the board, outside the repository, by changing its text or adding blocks with the board's own styles.

![Step 2 - Test chat page](prototypes/008/uc-008-01-02-test-chat.png)
*Figure 008-01-1: The test chat of version 2 with the session list, messages left, sources, a mock action, a handoff note, the project notes and the approval buttons (basic flow, step 2; also alternative flows A8 and A10).*

![Step 4 - New session](prototypes/008/uc-008-01-04-new-session.png)
*Figure 008-01-2: A new session on version 1 with 50 messages left (basic flow, step 4).*

![Step 6 - Answering](prototypes/008/uc-008-01-06-answering.png)
*Figure 008-01-3: The question is shown and the agent is answering (basic flow, step 6).*

![Step 13 - Answer with sources](prototypes/008/uc-008-01-13-answer-with-sources.png)
*Figure 008-01-4: The answer with its Sources part opened, showing the file name and the excerpt used (basic flow, step 13).*

![A2 - No version submitted](prototypes/008/uc-008-01-a2-no-version.png)
*Figure 008-01-5: No version has been submitted yet (alternative flow A2).*

![A7 - Answer not in the documents](prototypes/008/uc-008-01-a7-not-in-documents.png)
*Figure 008-01-6: The agent says it does not have the information instead of guessing (alternative flow A7).*

![A8 - API action with mock response](prototypes/008/uc-008-01-a8-action-mock.png)
*Figure 008-01-7: The answer shows the action used and its mock result; no real request was sent (alternative flow A8).*

![A11 - Question tries to change the rules](prototypes/008/uc-008-01-a11-prompt-injection.png)
*Figure 008-01-8: The agent keeps following its configuration (alternative flow A11).*

![A12 - AI provider error](prototypes/008/uc-008-01-a12-ai-error.png)
*Figure 008-01-9: The AI service is not available; the message is not counted (alternative flow A12).*

![A13 - AI provider timeout](prototypes/008/uc-008-01-a13-ai-timeout.png)
*Figure 008-01-10: The AI service took too long; the message is not counted (alternative flow A13).*

![A14 - Too many questions](prototypes/008/uc-008-01-a14-rate-limited.png)
*Figure 008-01-11: Too many requests. Please try again later. Your message was not counted; the question stays in the input (alternative flow A14).*

![A15 - 50-message limit](prototypes/008/uc-008-01-a15-message-limit.png)
*Figure 008-01-12: 0 of 50 messages left; the page offers a new session instead of the input (alternative flow A15).*

![A16 - Session closed](prototypes/008/uc-008-01-a16-session-closed.png)
*Figure 008-01-13: Version 2 was submitted, so the version 1 session is closed and read-only (alternative flow A16).*

![A18 - Builder view](prototypes/008/uc-008-01-a18-builder-view.png)
*Figure 008-01-14: The builder sees the project notes and a project summary, without test sessions, chat input or approval buttons (alternative flow A18).*

## UC-008-02 Approve agent
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**ID:** UC-008-02

**Actors:** Primary: Client. Secondary: none.

**Description:** When the client is satisfied with the latest version, they approve it. The held payment is released at once: 90% to the builder and 10% as the platform fee. The approved agent becomes a hosted agent the client can share with their customers.

**Relationships:** Includes UC-005-11 (Approve project), which includes UC-004-06 (Release escrow).

**Preconditions:**

1. The client is signed in and is the client of the project.
2. The project is `SUBMITTED` and its payment is on hold.

**Basic Flow:**

1. The client clicks **Approve and pay** (for example "Approve and pay $1,500") on the test chat page.
2. The system asks the client to confirm, naming the amount, the builder's 90% share and the 10% platform fee.
3. The client confirms.
4. The system releases the held payment: the builder's wallet receives 90% and the platform wallet 10%. It moves the project to `APPROVED`, marks the latest version as approved and closes every open test chat session of the project (UC-005-11).
5. The system creates the hosted agent of the project in the `ACTIVE` status, with a new public link and widget code.
6. The system shows "Version approved and payment released." and takes the client to the project's **Delivery** page (UC-009-01).
7. The use case ends.

**Alternative Flows:**

- **A1 – The client cancels** (at step 3).
  1. The client closes the dialog.
  2. Nothing changes. The use case ends.
- **A2 – Project not in `SUBMITTED`** (at step 4): for example, the client requested changes or reported a violation in another tab, or the project was already approved.
  1. The system refuses the approval (`PROJECT_INVALID_STATE`, "The project cannot perform this action in its current state.") and shows the message. No money moves.
  2. The use case ends.
- **A3 – Payment no longer on hold** (at step 4): the escrow was already released or refunded.
  1. The system refuses the approval (`ESCROW_NOT_HELD`) and shows the message. No money moves.
  2. The use case ends.
- **A4 – Duplicate click** (at step 3).
  1. The button is disabled while the request runs. A second request that still arrives is refused as in A2 or A3, so the payment is released exactly once.
  2. The use case resumes at step 6.
- **A5 – A step of the approval fails** (at step 4 or 5).
  1. The system rolls back the whole approval: the payment stays on hold, the project stays `SUBMITTED` and no hosted agent is created. It shows the error message.
  2. The use case resumes at step 1.
- **A6 – The builder opens the test chat** (at step 1).
  1. The system does not show the approval button. An approval request from the builder is refused (`FORBIDDEN`).
  2. The use case ends.

**Postconditions:**

- **Success:** The project is `APPROVED`; the escrow is `RELEASED`; the builder received 90% and the platform 10%, both shown in the transaction history; the latest version is `APPROVED`; all test chat sessions are closed; an `ACTIVE` hosted agent exists.
- **Failure:** The project, the escrow and the wallets are unchanged.

**Special Requirements:** The release, the project change, the version change, the session closing and the creation of the hosted agent happen in one transaction, with the project and escrow rows locked, so no money movement is lost, partial or duplicated. The platform fee is 10% rounded half up to the nearest cent.

**Prototype:**

Screenshots of the running app, taken on 28/11/2026 on a local installation with the seed data. Figures 008-02-4 and 008-02-5 are from the approved `TestChat` design board, because these errors appear only when a second browser tab changes the project first; they were made on a copy of the board, outside the repository, by changing its text or adding blocks with the board's own styles.

![Step 1 - Approve and pay](prototypes/008/uc-008-01-02-test-chat.png)
*Figure 008-02-1: The client clicks Approve and pay $1,500 (basic flow, step 1).*

![Step 2 - Confirm approval](prototypes/008/uc-008-02-02-confirm-approval.png)
*Figure 008-02-2: The confirmation names the amount, the builder's 90% and the 10% platform fee (basic flow, steps 2 and 3).*

![Step 6 - Delivery page](prototypes/008/uc-008-02-06-delivery-after-approval.png)
*Figure 008-02-3: After approval the client lands on the Delivery page of the new hosted agent and sees the message Version approved and payment released (basic flow, step 6).*

![A2 - Project not submitted](prototypes/008/uc-008-02-a2-wrong-status.png)
*Figure 008-02-4: The action is not allowed in the project's current status (alternative flow A2).*

![A3 - Payment no longer on hold](prototypes/008/uc-008-02-a3-escrow-not-held.png)
*Figure 008-02-5: The escrow was already released or refunded (alternative flow A3).*

## UC-008-03 Request changes
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**ID:** UC-008-03

**Actors:** Primary: Client. Secondary: none.

**Description:** When the latest version is not good enough, the client writes what should change and sends the project back to the builder. A client can request changes at most twice per project; the feedback is kept as a project note.

**Relationships:** Includes UC-005-10 (Request changes).

**Preconditions:**

1. The client is signed in and is the client of the project.
2. The project is `SUBMITTED`.

**Basic Flow:**

1. On the test chat page, the client writes the feedback for the builder (1–2,000 characters) in the box "Write what should change…" and clicks **Request changes**.
2. The system asks the client to confirm and shows how many change requests are left.
3. The client confirms.
4. The system moves the project to `REVISION_REQUESTED`, increases the number of change requests used, marks the latest version as "Changes" and saves the feedback as a project note.
5. The system shows the new project status and the remaining change requests (for example "Changes left 1 of 2").
6. The builder can edit the draft again (UC-006-02) and submit the next version (UC-006-09).
7. The use case ends.

**Alternative Flows:**

- **A1 – The client cancels** (at step 3).
  1. The client closes the dialog.
  2. Nothing changes. The use case ends.
- **A2 – Feedback empty or too long** (at step 1 or 4).
  1. The system shows "Explain what should change." or "Feedback can be at most 2000 characters." under the feedback box; the server refuses such feedback (`VALIDATION_FAILED`). Nothing changes.
  2. The use case resumes at step 1.
- **A3 – Both change requests already used** (at step 1 or 4).
  1. The button shows "No changes left" and is disabled. A request that still arrives is refused (`REVISION_LIMIT_REACHED`, "A project can have at most two revision requests."); the system explains that the client can now only approve the latest version (UC-008-02) or report a violation (UC-007-03).
  2. The use case ends.
- **A4 – Project not in `SUBMITTED`** (at step 4).
  1. The system refuses the request (`PROJECT_INVALID_STATE`) and shows the message.
  2. The use case ends.
- **A5 – Duplicate click** (at step 3).
  1. The button is disabled while the request runs. A second request that still arrives finds the project `REVISION_REQUESTED` and is refused as in A4, so only one change request is counted.
  2. The use case resumes at step 5.
- **A6 – A step fails** (at step 4).
  1. The system rolls back the whole request: the project stays `SUBMITTED`, the count is unchanged and no note is saved. It shows the error message.
  2. The use case resumes at step 1.
- **A7 – The builder opens the test chat** (at step 1).
  1. The system does not show the **Request changes** button.
  2. The use case ends.

**Postconditions:**

- **Success:** The project is `REVISION_REQUESTED`; the change request count increased by one; the latest version is `CHANGES_REQUESTED`; the feedback is a project note.
- **Failure:** The project, the count, the version and the notes are unchanged.

**Special Requirements:** At most 2 change requests per project. The status change, the counter, the version status and the note are saved in one transaction. Test chat sessions stay open until the builder submits a newer version.

**Prototype:**

Screenshots of the running app, taken on 28/11/2026 on a local installation with the seed data.

![Step 1 - Write feedback](prototypes/008/uc-008-03-01-write-feedback.png)
*Figure 008-03-1: The client writes what should change; 2 of 2 change requests left (basic flow, step 1).*

![Step 2 - Confirm](prototypes/008/uc-008-03-02-confirm-request-changes.png)
*Figure 008-03-2: The confirmation shows the feedback and the change requests left (basic flow, steps 2 and 3).*

![Step 5 - Changes requested](prototypes/008/uc-008-03-05-changes-requested.png)
*Figure 008-03-3: The project waits for the next version; 1 of 2 change requests left (basic flow, step 5).*

![A2 - Feedback empty](prototypes/008/uc-008-03-a2-empty-feedback.png)
*Figure 008-03-4: Empty feedback: Explain what should change (alternative flow A2).*

![A3 - Both change requests used](prototypes/008/uc-008-03-a3-revision-limit.png)
*Figure 008-03-5: Both change requests were used, so the button shows No changes left (alternative flow A3).*

## UC-008-04 Write project note
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**ID:** UC-008-04

**Actors:** Primary: Client, Builder. Secondary: none.

**Description:** The client and the builder coordinate through short notes attached to the project, for example to clarify feedback before the next version. Notes cannot be edited or deleted, so they form a record of what was agreed. Administrators can read them when they handle a dispute.

**Relationships:** None. UC-008-03 also adds its feedback as a note.

**Preconditions:**

1. The user is signed in and is the client or the builder of the project.

**Basic Flow:**

1. The member opens the notes of the project on the test chat page.
2. The system lists the notes, oldest first, with their author and time, one page at a time.
3. The member types a note (1–2,000 characters) and sends it.
4. The system saves the note and adds it at the end of the list.
5. The use case ends.

**Alternative Flows:**

- **A1 – Empty or too long note** (at step 3).
  1. The system shows "Write a note before sending." or "Notes can be at most 2000 characters." under the input; the server refuses such a note (`VALIDATION_FAILED`). Nothing is saved.
  2. The use case resumes at step 3.
- **A2 – More notes than one page** (at step 2).
  1. The member moves to the next page (20 notes per page by default, at most 100).
  2. The use case resumes at step 2.
- **A3 – An administrator reads the notes** (at step 1).
  1. The system lists the notes read-only, without the input. A note sent by an administrator is refused (`FORBIDDEN`).
  2. The use case ends.
- **A4 – Duplicate click or network failure** (at step 3).
  1. The send button is disabled while the request runs, so the note is saved once; on a network failure the system shows the error message and keeps the text.
  2. The use case resumes at step 3.

**Postconditions:**

- **Success:** The note is stored with its author and time and is visible to both members and to administrators.
- **Failure:** No note is stored.

**Special Requirements:** Notes cannot be edited or deleted by anyone; the contract has no endpoint for either.

**Prototype:**

Screenshots of the running app, taken on 28/11/2026 on a local installation with the seed data.

![Steps 2 to 4 - Project notes](prototypes/008/uc-008-04-02-project-notes.png)
*Figure 008-04-1: Notes oldest first with author and time, and the input to add a note (basic flow, steps 2 to 4).*

![A1 - Empty note](prototypes/008/uc-008-04-a1-invalid-note.png)
*Figure 008-04-2: Empty note: Write a note before sending (alternative flow A1).*

![A3 - Administrator reads the notes](prototypes/008/uc-008-04-a3-admin-read-only.png)
*Figure 008-04-3: Administrators read the notes, marked Read-only, without an input (alternative flow A3).*

## UC-008-05 Auto-approve after review period
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

**Status:** Planned. This use case was added in PA5 after feedback on PA4 and is not implemented in the PA5 application; the code was frozen on 17/12/2026.

**ID:** UC-008-05

**Actors:** Primary: System, run on a schedule. Secondary: none. The Client receives the reminder and the Builder sees the deadline.

**Description:** A builder who submitted a version should not wait forever for a client who never decides. When the client neither approves nor requests changes within 7 days of the latest submission, the system approves that version as if the client had approved it: the held payment is released 90% to the builder and 10% to the platform, and the hosted agent becomes available. The client is reminded 2 days before the deadline.

**Relationships:** Includes UC-005-11 (Approve project), which includes UC-004-06 (Release escrow). Uses the same approval steps as UC-008-02.

**Preconditions:**

1. The project is `SUBMITTED` and its payment is on hold.
2. The review deadline of the latest version has passed: 7 days after the time it was submitted, or after the time a dispute was dismissed (A4).

**Basic Flow:**

1. When a version is submitted (UC-006-09), the system stores its review deadline, 7 days later.
2. The test chat page and the project page show the deadline to both members, for example "Approves automatically on 31 Dec 2026 unless you request changes."
3. From 2 days before the deadline, the system shows the client a reminder on the project list and the test chat page: "This version will be approved and paid automatically in 2 days."
4. A scheduled job runs every hour and finds the `SUBMITTED` projects whose deadline has passed.
5. For each project, the system locks the project and escrow rows and checks again that the project is still `SUBMITTED` and the payment still on hold.
6. The system approves the project as in UC-008-02, steps 4 and 5: it releases the payment (90% to the builder, 10% to the platform), moves the project to `APPROVED`, marks the latest version as approved, closes the open test chat sessions and creates the `ACTIVE` hosted agent.
7. The system records that the approval was automatic. The project page shows both members "Approved automatically after the 7-day review period."
8. The use case ends.

**Alternative Flows:**

- **A1 – The client decides in time** (before step 4).
  1. The client approves (UC-008-02) or requests changes (UC-008-03) before the deadline. The project leaves `SUBMITTED`, so the job does not select it.
  2. The use case ends.
- **A2 – The client acts at the same moment as the job** (at step 5).
  1. The client's approval or change request and the job lock the same project row. Whichever comes second finds the project no longer `SUBMITTED` and does nothing, so the payment is released at most once.
  2. The use case ends.
- **A3 – A violation is reported** (before step 4).
  1. A member reports a violation (UC-007-03) and the project becomes `DISPUTED`. The job does not select disputed projects, so the administrator decides (UC-007-04).
  2. The use case ends.
- **A4 – The dispute is dismissed** (after A3).
  1. The administrator dismisses the report and the project returns to `SUBMITTED`. The system starts a new 7-day review period from the dismissal, so the client keeps a full period to decide.
  2. The use case resumes at step 2.
- **A5 – A newer version is submitted** (before step 4).
  1. After a change request, the builder submits the next version. Its own 7-day deadline replaces the previous one.
  2. The use case resumes at step 2.
- **A6 – A step of the approval fails** (at step 6).
  1. The system rolls back the whole approval for that project, as in UC-008-02 A5, and logs the error. The next run of the job tries again.
  2. The use case ends.

**Postconditions:**

- **Success:** As in UC-008-02: the project is `APPROVED`; the escrow is `RELEASED`; the builder received 90% and the platform 10%; the latest version is `APPROVED`; all test chat sessions are closed; an `ACTIVE` hosted agent exists. The approval is marked as automatic.
- **Failure:** The project, the escrow and the wallets are unchanged.

**Special Requirements:** The review period is 7 days and the reminder starts 2 days before the deadline; both would be configuration values. The approval uses the same single transaction and row locks as UC-008-02, so a manual and an automatic approval can never both release the payment. The reminder is shown in the application only, because AgentForge has no email or notification service.

**Prototype:** None. The use case is planned and has no screen in the PA5 application.

## Traceability
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn

| Use case | API surface | State contract | Events | Automated tests (under `src/`) |
|---|---|---|---|---|
| UC-008-01 | `GET`/`POST /projects/{projectId}/chat/sessions`, `GET`/`POST /projects/{projectId}/chat/sessions/{sessionId}/messages`; `AgentRuntime.answer(mode="TEST")` | Project `SUBMITTED`; session `OPEN` → `CLOSED` | Receives `AgentVersionSubmitted`, `ProjectClosed` (close sessions) | `backend/tests/modules/testchat/test_sessions.py`, `test_messages.py`, `test_events.py`, `test_permissions.py`; `frontend/tests/modules/testchat/TestChatPage.test.tsx` |
| UC-008-02 | `POST /projects/{projectId}/approve` | Project `SUBMITTED` → `APPROVED`; escrow `HELD` → `RELEASED`; version `APPROVED`; deployment `ACTIVE` | `ProjectApproved`, `ProjectClosed` | `backend/tests/modules/testchat/test_project_decisions.py`, `backend/tests/modules/delivery/test_project_approved.py`; `frontend/tests/modules/testchat/ProjectDecisions.test.tsx` |
| UC-008-03 | `POST /projects/{projectId}/request-changes` | Project `SUBMITTED` → `REVISION_REQUESTED`; version `CHANGES_REQUESTED` | `ProjectChangesRequested` | `backend/tests/modules/testchat/test_project_decisions.py`; `frontend/tests/modules/testchat/ProjectDecisions.test.tsx` |
| UC-008-04 | `GET`/`POST /projects/{projectId}/notes` | None | None | `backend/tests/modules/testchat/test_notes.py`, `test_permissions.py`; `frontend/tests/modules/testchat/TestChatPage.test.tsx` |
| UC-008-05 (planned) | None yet; a scheduled job inside the backend, no new endpoint | Project `SUBMITTED` → `APPROVED` after the review deadline (planned, [state-machines.md](../../analysis-and-design/state-machines.md) Section 9) | `ProjectApproved`, `ProjectClosed`, as for UC-008-02 | None; not implemented |
