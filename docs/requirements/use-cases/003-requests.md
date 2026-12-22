# Request Posting Use Cases

**Course:** CS300 - CSC13002 - Introduction to Software Engineering

**Project Assignment:** PA5-2026

<!-- AF-63. IDs and names follow docs/onboarding/pa3-common.md Section 3. -->

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 30/10/2026 | Nguyễn Văn Toàn | chore: establish platform design and foundation |
| 1.1 | 06/11/2026 | Nguyễn Văn Toàn | fix: connect requests and proposals and fix review findings before PA3 |
| 1.2 | 11/11/2026 | Dương Văn Phước | docs: expand accounts and request use-case specifications (AF-63) |
| 1.3 | 11/11/2026 | Nguyễn Thế Phát | docs: add UI prototype screenshots for 002-005 and 007 use cases (AF-66) |
| 1.4 | 21/12/2026 | Nguyễn Minh Quân | docs: add the JSON repair, agent-only brief and offline failure rules to 003 (AF-105) |

## Scope
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

This document specifies the 10 fixed request-posting use cases in the PA3 format. Client owns and publishes requests; an approved Builder browses published work; Administrator can inspect requests; AI Provider is the supporting external actor. Internal assignment is included by group 005. The model is [use-case-model.md](use-case-model.md), and prototype images are reserved for M3 under AF-66.

Sources are the [API contract](../../analysis-and-design/api/openapi.yaml), [permissions](../../analysis-and-design/auth-and-permissions.md), [state machines](../../analysis-and-design/state-machines.md), [data model](../../analysis-and-design/data-model.md) and merged requests implementation. The NewRequest, MyRequests, Feed and RequestDetail boards guide the visible flow; board-only features without API support are not new requirements.

AI output is untrusted. Questions must be two or three nonempty strings; the suggested title and structured brief must pass schema validation before persistence. Initial question-generation failure saves no new request, while failed brief generation preserves the existing saved draft. Unsaved local answers and fields are not assumed to survive a page reload. All protected operations also enforce authentication; failed session restoration requires Sign in and blocked accounts are refused.

## UC-003-01 Create request
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M3 - Nguyễn Thế Phát

**ID:** UC-003-01

**Actors:** Primary: Client. Secondary: AI Provider.

**Description:** The Client describes the agent they need and receives targeted follow-up questions. In the complete posting scenario, answering those questions is included before the brief can be prepared.

**Relationships:** Includes UC-003-02 (Answer AI questions). Extended by UC-003-10 (Recover from AI failure).

**Preconditions:**

1. The Client is signed in with an active account.

**Basic Flow:**

1. The Client opens New request.
2. The system shows the need-description input and the waiting brief panel.
3. The Client enters their business need and sends it.
4. The system validates the description and asks the AI Provider for follow-up questions.
5. The AI Provider returns two or three questions; the system validates them, saves a DRAFT request and displays the questions.
6. The Client continues through UC-003-02 to answer them and obtain a draft brief.
7. The use case ends.

**Alternative Flows:**

- **A1 – Invalid description** (at step 4): the trimmed description is shorter than 20 or longer than 5,000 characters.
  1. The system shows `VALIDATION_FAILED` or the corresponding field validation, keeps the entered description and creates no request.
  2. The use case resumes at step 3.

- **A2 – Provider timeout or unavailability** (at step 5): the AI Provider times out or fails.
  1. The system shows `AI_PROVIDER_TIMEOUT` or `AI_PROVIDER_ERROR`, creates no request through the failed AI result and offers UC-003-10.
  2. The use case ends.

- **A3 – Invalid question output** (at step 5): the provider returns invalid JSON, an invalid question count, an empty question or a non-text item.
  1. The system rejects the output as `AI_PROVIDER_ERROR`; it stores no incomplete request and offers UC-003-10.
  2. The use case ends.

- **A4 – Leave before answering** (at step 6): the Client leaves after the DRAFT was created.
  1. The saved request stays DRAFT and is not published. Unsaved answers are not assumed to persist; the Client can locate the draft through UC-003-06.
  2. The use case ends.

- **A5 – Change the original description** (at step 6): the Client chooses to replace the initial need.
  1. The existing screen cancels the earlier draft before creating a replacement, because its old questions no longer match. If cancellation fails, no replacement is started; if subsequent AI creation fails, the old request remains cancelled and the new description remains available to retry.
  2. The use case ends.

- **A6 – Session expired or unavailable** (at step 4): the protected operation cannot authenticate the User.
  1. For `TOKEN_EXPIRED`, the system attempts UC-002-03 once and repeats the operation only if renewal succeeds.
  2. For `UNAUTHENTICATED` or `AUTH_REFRESH_INVALID`, the system clears the session and opens Sign in; for `USER_BLOCKED`, it also shows the blocked-account message. The actor must authenticate again before restarting this use case.
  3. The use case ends.

- **A7 – Wrong role** (at step 4): the account role does not permit the requested operation.
  1. The system refuses the operation with `FORBIDDEN` and shows an access error; it does not perform a mutation.
  2. The use case ends.

- **A8 – Rate limit reached** (at step 4): the endpoint refuses another attempt with `RATE_LIMITED`.
  1. The system shows the limit message. The actor waits before explicitly retrying; the interface does not loop automatically.
  2. The use case ends.

- **A9 – Repeated submit or uncertain creation** (at step 3): the Client submits while creation is pending or loses the creation response.
  1. The interface disables concurrent sends. If no result was received, the Client checks their own requests before explicitly retrying; creation has no promised idempotency key, so a transport retry can create another draft.
  2. The use case ends.

- **A10 – Network or server failure** (at step 5): the request creation fails or no response arrives.
  1. The system displays the network error or the documented `INTERNAL_ERROR` at the point of failure, without claiming success.
  2. If the outcome of a submitted mutation is unknown, the actor reloads the relevant resource to reconcile its saved state before explicitly retrying; a lost response does not prove rollback.
  3. The use case ends.

**Postconditions:**

- **Success:** A DRAFT with validated follow-up questions exists; after the included answering case succeeds it has a generated brief. No request is automatically published.
- **Failure:** Validation or AI-generation failure before initial creation creates no draft. Abandoning a successfully saved draft leaves it available; an unknown network result must be reconciled.

**Special Requirements:** Description: 20–5,000 characters. Follow-up questions: 2–3 nonempty text questions. AI operations: 20 requests/minute/user and the configured provider timeout, default 30 seconds. Draft creation and AI output validation precede publication.

**Prototype:**

Screens captured from the running application.

![Step 2 - Empty New request screen](prototypes/003/uc-003-01-02-new-request-empty.png)
*Figure 003-01-1: The New request wizard showing the chat prompt on the left and the waiting Brief summary panel on the right (basic flow, step 2).*

![Step 5 - Follow-up questions generated](prototypes/003/uc-003-01-05-follow-up-questions.png)
*Figure 003-01-2: After submitting the business need, the system saves a `DRAFT` request and displays the AI follow-up questions in Step 2 of 3 (basic flow, step 5).*

![A1 - Description shorter than 20 characters](prototypes/003/uc-003-01-a1-short-description.png)
*Figure 003-01-3: A description shorter than 20 characters shows inline validation below the message box without creating a request (alternative flow A1).*

![A2 - AI provider failure while generating questions](prototypes/003/uc-003-01-a2-ai-provider-error.png)
*Figure 003-01-4: When the AI provider fails during question generation (`AI_PROVIDER_ERROR`), no request is saved and Try again invokes UC-003-10 (alternative flow A2).*

## UC-003-02 Answer AI questions
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M3 - Nguyễn Thế Phát, M4 - Nguyễn Minh Quân

**ID:** UC-003-02

**Actors:** Primary: Client. Secondary: AI Provider.

**Description:** The Client answers the follow-up questions so the AI Provider can draft a structured brief. The Client reviews that output and retains control over editing and publication.

**Relationships:** Included by UC-003-01 (Create request). Extended by UC-003-10 (Recover from AI failure).

**Preconditions:**

1. The Client owns an existing DRAFT request with two or three follow-up questions.

**Basic Flow:**

1. The Client continues from UC-003-01 on the saved draft's AI questions.
2. The system shows the saved questions and any previously saved answers.
3. The Client supplies an answer to every question and sends the complete set.
4. The system validates the answers and asks the AI Provider for a suggested title and structured brief.
5. The AI Provider returns its result; the system validates and saves the answers and brief while keeping the request DRAFT.
6. The system displays the brief for Client review and editing, with the publication controls.
7. The use case ends.

**Alternative Flows:**

- **A1 – Missing answer** (at step 4): one or more questions are unanswered or the answer count does not match the saved questions.
  1. The system returns `REQUEST_QUESTIONS_UNANSWERED` for the business-rule failure; a structurally invalid answer list returns `VALIDATION_FAILED`. Previously stored answers and brief remain unchanged.
  2. The use case resumes at step 3.

- **A2 – Answer too long** (at step 4): an answer exceeds 1,000 characters.
  1. The system shows `VALIDATION_FAILED` or a field validation and does not save the submitted answer set.
  2. The use case resumes at step 3.

- **A3 – Provider failure** (at step 5): the AI Provider fails or exceeds its timeout.
  1. The system returns `AI_PROVIDER_ERROR` or `AI_PROVIDER_TIMEOUT`; saved answers and any earlier brief remain unchanged. The Client may use UC-003-10 with locally retained answers.
  2. The use case ends.

- **A4 – Malformed brief** (at step 5): the reply is not one complete JSON object, or the suggested title or structured brief fails schema validation.
  1. If the reply is not one complete JSON object (for example, it was cut off before its closing brace), the system asks the AI Provider once to return it as valid JSON and validates that answer instead.
  2. If the result still fails, the system rejects the entire AI result with `AI_PROVIDER_ERROR` and preserves the previous stored draft.
  3. The use case ends.

- **A5 – Regenerate an existing brief** (at step 3): the Client resubmits answers while the request is still DRAFT.
  1. On success, the system replaces the saved answers and brief. It fills a suggested title only if the current title is empty, preserving a nonempty Client-edited title.
  2. The use case ends.

- **A6 – Request state changes during generation** (at step 5): the draft was published, assigned or cancelled before the result could be saved.
  1. The system rechecks ownership and state, returns `REQUEST_NOT_EDITABLE` for a no-longer-editable owned request, and does not overwrite its newer state.
  2. The use case ends.

- **A7 – Request absent or not owned** (at step 2): the request does not exist or belongs to another Client.
  1. The system shows `NOT_FOUND` without exposing the draft.
  2. The use case ends.

- **A8 – Leave before completion** (at step 3): the Client leaves with unanswered questions or while waiting.
  1. Unsubmitted answers are not saved. An already sent generation may complete; the Client reloads the saved draft to check the result before retrying.
  2. The use case ends.

- **A9 – Session expired or unavailable** (at step 4): the protected operation cannot authenticate the User.
  1. For `TOKEN_EXPIRED`, the system attempts UC-002-03 once and repeats the operation only if renewal succeeds.
  2. For `UNAUTHENTICATED` or `AUTH_REFRESH_INVALID`, the system clears the session and opens Sign in; for `USER_BLOCKED`, it also shows the blocked-account message. The actor must authenticate again before restarting this use case.
  3. The use case ends.

- **A10 – Wrong role** (at step 4): the account role does not permit the requested operation.
  1. The system refuses the operation with `FORBIDDEN` and shows an access error; it does not perform a mutation.
  2. The use case ends.

- **A11 – Rate limit reached** (at step 4): the endpoint refuses another attempt with `RATE_LIMITED`.
  1. The system shows the limit message. The actor waits before explicitly retrying; the interface does not loop automatically.
  2. The use case ends.

- **A12 – Network or server failure** (at step 5): the brief generation fails or no response arrives.
  1. The system displays the network error or the documented `INTERNAL_ERROR` at the point of failure, without claiming success.
  2. If the browser is offline, the request fails at once and the screen shows its error; it does not wait for the connection to come back.
  3. If the outcome of a submitted mutation is unknown, the actor reloads the relevant resource to reconcile its saved state before explicitly retrying; a lost response does not prove rollback.
  4. The use case ends.

**Postconditions:**

- **Success:** The saved answers and validated brief belong to the same request, which remains DRAFT and awaits review/publication.
- **Failure:** Rejected input or AI output does not partially replace saved answers or the prior brief; an unknown transport result requires reloading.

**Special Requirements:** Each answer is at most 1,000 characters. The brief contains a goal, required documents, sample questions, scope and exclusions. The brief covers only the AI agent: other software the need asks for, such as a mobile app, a website or a payment system, goes under exclusions and is not promised in the title, goal, scope or required documents. AI output is untrusted and must satisfy the same schema as edited briefs. No automatic publication occurs.

**Prototype:**

Screens captured from the running application.

![Step 3 - Answering follow-up questions](prototypes/003/uc-003-02-03-answering-questions.png)
*Figure 003-02-1: Answering the first follow-up question records it in the chat log and Brief panel before prompting the second question (basic flow, step 3).*

![Step 6 - Generated brief ready for review](prototypes/003/uc-003-02-06-generated-brief-ready.png)
*Figure 003-02-2: After all follow-up answers are submitted, the validated structured brief, suggested title, budget, and deadline open for editing and publication (basic flow, step 6).*

![A1 - Empty answer rejected](prototypes/003/uc-003-02-a1-empty-answer.png)
*Figure 003-02-3: Attempting to send a blank follow-up answer shows `Answer this question.` without calling brief generation (alternative flow A1).*

## UC-003-03 Edit draft
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M3 - Nguyễn Thế Phát

**ID:** UC-003-03

**Actors:** Primary: Client. Secondary: none.

**Description:** The Client adjusts a draft brief and project constraints before builders can price the work. Editing a published request is prohibited to protect the quoted scope.

**Relationships:** None.

**Preconditions:**

1. The Client is signed in and owns a DRAFT request.

**Basic Flow:**

1. The Client opens their draft and chooses Edit brief, or edits the generated brief in New request.
2. The system displays the editable title, brief, budget and deadline.
3. The Client changes the supported fields and chooses Save draft or the draft editor's Save action.
4. The system validates and saves the changes and confirms the saved draft.
5. The use case ends.

**Alternative Flows:**

- **A1 – Invalid or empty change** (at step 4): the change has no fields, invalid text/list lengths, a nonpositive budget, an invalid date or an explicitly null brief.
  1. The system shows `VALIDATION_FAILED` and saves none of the submitted change.
  2. The use case resumes at step 3.

- **A2 – Clear optional draft fields** (at step 3): the Client clears title, budget or deadline while saving an incomplete draft.
  1. The system may store null for these fields; the request remains DRAFT and cannot be published until they are completed. The brief itself cannot be cleared to null.
  2. The use case ends.

- **A3 – Deadline no longer future** (at step 4): a provided deadline is earlier than tomorrow in UTC.
  1. The system returns `VALIDATION_FAILED`; the Client selects a valid future deadline.
  2. The use case resumes at step 3.

- **A4 – Published or terminal request** (at step 4): the owned request is no longer DRAFT, including a change from another tab.
  1. The system returns `REQUEST_NOT_EDITABLE`, keeps the current stored request and requires a reload. A published request must be cancelled and replaced rather than edited.
  2. The use case ends.

- **A5 – Missing or unrelated request** (at step 2): the request is absent or not owned by the Client.
  1. The system displays `NOT_FOUND`.
  2. The use case ends.

- **A6 – Stop editing or concurrent edits** (at step 3): the Client discards local edits, or another tab saves while this form is open.
  1. Unsubmitted edits are discarded. The current contract has no per-edit version precondition; separate valid saves are serialized and a later save may replace earlier fields. The Client reloads to reconcile changes.
  2. The use case ends.

- **A7 – Session expired or unavailable** (at step 4): the protected operation cannot authenticate the User.
  1. For `TOKEN_EXPIRED`, the system attempts UC-002-03 once and repeats the operation only if renewal succeeds.
  2. For `UNAUTHENTICATED` or `AUTH_REFRESH_INVALID`, the system clears the session and opens Sign in; for `USER_BLOCKED`, it also shows the blocked-account message. The actor must authenticate again before restarting this use case.
  3. The use case ends.

- **A8 – Wrong role** (at step 4): the account role does not permit the requested operation.
  1. The system refuses the operation with `FORBIDDEN` and shows an access error; it does not perform a mutation.
  2. The use case ends.

- **A9 – Network or server failure** (at step 4): the draft save fails or no response arrives.
  1. The system displays the network error or the documented `INTERNAL_ERROR` at the point of failure, without claiming success.
  2. If the outcome of a submitted mutation is unknown, the actor reloads the relevant resource to reconcile its saved state before explicitly retrying; a lost response does not prove rollback.
  3. The use case ends.

**Postconditions:**

- **Success:** The permitted fields are saved and the request remains DRAFT.
- **Failure:** Invalid or unauthorized changes are not saved; loss of a response does not undo a committed draft update.

**Special Requirements:** A non-null title is 1–120 characters. Budget is a positive integer number of cents, or null in a draft. Deadline is at least tomorrow in UTC when supplied. Brief goal is 1–2,000 characters, scope 1–3,000, sample questions 1–20, and each list entry at most 300 characters; other brief lists have at most 20 entries.

**Prototype:**

Screens captured from the running application.

![Step 2 - Edit draft form](prototypes/003/uc-003-03-02-edit-draft-form.png)
*Figure 003-03-1: Choosing Edit brief on a `DRAFT` request opens the editable title, budget, deadline, goal, scope, documents, sample questions, and exclusions (basic flow, step 2).*

![Step 4 - Draft changes saved](prototypes/003/uc-003-03-04-draft-saved.png)
*Figure 003-03-2: Saving valid draft edits keeps the request in `DRAFT` status and displays the Draft saved confirmation toast (basic flow, step 4).*

![A1 - Invalid draft fields and past deadline](prototypes/003/uc-003-03-a1-validation-errors.png)
*Figure 003-03-3: Clearing a required brief field or selecting a past deadline highlights the invalid inputs without saving (alternative flows A1 and A3).*

## UC-003-04 Publish request
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M3 - Nguyễn Thế Phát

**ID:** UC-003-04

**Actors:** Primary: Client. Secondary: none.

**Description:** The Client publishes a reviewed and complete draft so approved builders can assess it. Publication freezes the request description and quoted constraints.

**Relationships:** None.

**Preconditions:**

1. The Client is signed in and owns a DRAFT request.
2. The success path has a title, complete brief, positive budget and future deadline.

**Basic Flow:**

1. The Client reviews the draft and chooses Publish request.
2. In New request, the system first saves the edited draft; from request detail it uses the already saved draft.
3. The system validates completeness and the current editable state.
4. The system publishes the request and shows its PUBLISHED state on the detail screen.
5. The use case ends.

**Alternative Flows:**

- **A1 – Incomplete draft** (at step 3): the title, complete brief, positive budget or future deadline is missing.
  1. The system returns `REQUEST_INCOMPLETE` or shows the corresponding form errors before submission. The draft remains unpublished; the Client completes it through UC-003-03.
  2. The use case ends.

- **A2 – Draft save fails** (at step 2): the preliminary save in New request fails validation or cannot be confirmed.
  1. The system shows the save error and does not start publication. The Client reconciles the draft before retrying.
  2. The use case ends.

- **A3 – No longer editable or repeated publication** (at step 3): the request has already been published, assigned or cancelled.
  1. The system returns `REQUEST_NOT_EDITABLE`; a repeated click does not create another request or publish it twice. The Client reloads the current state.
  2. The use case ends.

- **A4 – Missing or unrelated request** (at step 3): the request is absent or not owned by the Client.
  1. The system displays `NOT_FOUND` and does not publish anything.
  2. The use case ends.

- **A5 – Client leaves while publishing** (at step 4): the Client navigates away after sending the operation.
  1. Publication may already complete. The Client checks My requests before repeating the action.
  2. The use case ends.

- **A6 – Session expired or unavailable** (at step 3): the protected operation cannot authenticate the User.
  1. For `TOKEN_EXPIRED`, the system attempts UC-002-03 once and repeats the operation only if renewal succeeds.
  2. For `UNAUTHENTICATED` or `AUTH_REFRESH_INVALID`, the system clears the session and opens Sign in; for `USER_BLOCKED`, it also shows the blocked-account message. The actor must authenticate again before restarting this use case.
  3. The use case ends.

- **A7 – Wrong role** (at step 3): the account role does not permit the requested operation.
  1. The system refuses the operation with `FORBIDDEN` and shows an access error; it does not perform a mutation.
  2. The use case ends.

- **A8 – Network or server failure** (at step 4): the publication fails or no response arrives.
  1. The system displays the network error or the documented `INTERNAL_ERROR` at the point of failure, without claiming success.
  2. If the outcome of a submitted mutation is unknown, the actor reloads the relevant resource to reconcile its saved state before explicitly retrying; a lost response does not prove rollback.
  3. The use case ends.

**Postconditions:**

- **Success:** The same request is PUBLISHED with its publication time recorded and can be browsed by approved builders.
- **Failure:** Rejected publication does not change the request to PUBLISHED. A successful preliminary draft save may remain even if publication fails.

**Special Requirements:** Title, brief, positive budget and a deadline at least tomorrow in UTC are rechecked server-side. Publication does not choose a builder or hold money.

**Prototype:**

Screens captured from the running application.

![Step 4 - Request published on detail page](prototypes/003/uc-003-04-04-request-published.png)
*Figure 003-04-1: Publishing a complete draft transitions the request to `Published`, freezes the brief, and displays the Request published toast (basic flow, step 4).*

![A1 - Incomplete draft refused on publish](prototypes/003/uc-003-04-a1-incomplete-draft.png)
*Figure 003-04-2: Attempting to publish a draft that is missing its budget returns `REQUEST_INCOMPLETE` and leaves the request in `Draft` status (alternative flow A1).*

![A3 - Request no longer editable](prototypes/003/uc-003-04-a3-not-editable.png)
*Figure 003-04-3: Repeating publication after the request was already published or closed in another tab displays `REQUEST_NOT_EDITABLE` (alternative flow A3).*

## UC-003-05 Browse requests
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M3 - Nguyễn Thế Phát

**ID:** UC-003-05

**Actors:** Primary: Builder or Administrator. Secondary: none.

**Description:** The approved Builder finds published work using the request feed. The Administrator can inspect requests across statuses for oversight.

**Relationships:** None.

**Preconditions:**

1. The actor is signed in and active. A Builder requires an APPROVED profile.

**Basic Flow:**

1. The actor opens the request feed.
2. The system displays permitted requests with titles, briefs, budgets, deadlines and proposal counts.
3. The actor changes a supported filter, sort order or page.
4. The system validates the query and shows the matching page and total count.
5. The actor selects an item to continue through UC-003-07.
6. The use case ends.

**Alternative Flows:**

- **A1 – Unapproved Builder** (at step 2): the Builder is pending, rejected or has no profile.
  1. The system returns `BUILDER_NOT_APPROVED` and exposes no request feed.
  2. The use case ends.

- **A2 – No results** (at step 4): no visible request matches the filters or the selected page is empty.
  1. The system shows an empty result with filter controls; the actor may change filters.
  2. The use case resumes at step 3.

- **A3 – Invalid filter or page** (at step 4): a query value is malformed, a budget bound is negative, minimum budget exceeds maximum, or a sort/page value is unsupported.
  1. The system returns `VALIDATION_FAILED` and lets the actor correct the query.
  2. The use case resumes at step 3.

- **A4 – Builder requests a hidden status** (at step 4): the approved Builder supplies a status other than PUBLISHED.
  1. The result is empty rather than exposing requests in that status; the actor changes the filter.
  2. The use case resumes at step 3.

- **A5 – Client uses the request-list route** (at step 2): a Client opens the shared list route.
  1. The system applies UC-003-06 and returns only that Client's own requests; it does not expose the Builder/Admin feed.
  2. The use case ends.

- **A6 – Session expired or unavailable** (at step 2): the protected operation cannot authenticate the User.
  1. For `TOKEN_EXPIRED`, the system attempts UC-002-03 once and repeats the operation only if renewal succeeds.
  2. For `UNAUTHENTICATED` or `AUTH_REFRESH_INVALID`, the system clears the session and opens Sign in; for `USER_BLOCKED`, it also shows the blocked-account message. The actor must authenticate again before restarting this use case.
  3. The use case ends.

- **A7 – Rate limit reached** (at step 4): the endpoint refuses another attempt with `RATE_LIMITED`.
  1. The system shows the limit message. The actor waits before explicitly retrying; the interface does not loop automatically.
  2. The use case ends.

- **A8 – Network or server failure** (at step 4): the request-list load fails or no response arrives.
  1. The system displays the network error or the documented `INTERNAL_ERROR` at the point of failure, without claiming success.
  2. If the outcome of a submitted mutation is unknown, the actor reloads the relevant resource to reconcile its saved state before explicitly retrying; a lost response does not prove rollback.
  3. The use case ends.

**Postconditions:**

- **Success:** The actor sees a permitted page of requests; no request is modified.
- **Failure:** No out-of-scope requests are exposed; failed query attempts modify no request.

**Special Requirements:** Filters are keyword, status, minimum/maximum budget and deadline-before, with documented sort fields only. Page numbers start at 1; page size defaults to 20 and is at most 100. Keyword length is at most 100 characters. Board-only matching scores, saved jobs and unsupported filter chips are not promised.

**Prototype:**

Screens captured from the running application.

![Step 2 - Approved builder request feed](prototypes/003/uc-003-05-02-builder-feed.png)
*Figure 003-05-1: The Find work feed showing published requests with budgets, deadlines, proposal counts, and quick brief preview (basic flow, step 2).*

![Step 4 - Filtered request feed](prototypes/003/uc-003-05-04-filtered-feed.png)
*Figure 003-05-2: Applying keyword and minimum-budget filters updates the open-request count and matching results (basic flow, step 4).*

![A1 - Unapproved builder blocked from feed](prototypes/003/uc-003-05-a1-builder-not-approved.png)
*Figure 003-05-3: A pending builder opening Find work sees `Your builder profile is not approved yet` instead of the feed (alternative flow A1).*

![A2 - Empty filtered feed](prototypes/003/uc-003-05-a2-no-results.png)
*Figure 003-05-4: When no published request matches the query, the feed shows the empty state while keeping filter controls available (alternative flow A2).*

## UC-003-06 View own requests
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M3 - Nguyễn Thế Phát

**ID:** UC-003-06

**Actors:** Primary: Client. Secondary: none.

**Description:** The Client lists their own requests to resume drafts and track publication or assignment. Other clients' requests are never included.

**Relationships:** None.

**Preconditions:**

1. The Client is signed in and active.

**Basic Flow:**

1. The Client opens My requests.
2. The system displays only that Client's requests and their current statuses.
3. The Client selects supported filters, sorting or another page.
4. The system shows the matching own-request page and total.
5. The Client opens an item through UC-003-07 or chooses New request to start UC-003-01.
6. The use case ends.

**Alternative Flows:**

- **A1 – No requests or no filter matches** (at step 4): the Client has no requests or no own request matches the filters.
  1. The system shows the empty state and offers changing filters or creating a request.
  2. The use case ends.

- **A2 – Invalid query** (at step 4): the Client supplies invalid pagination, filters or an inverted budget range.
  1. The system shows `VALIDATION_FAILED` without returning another Client's data.
  2. The use case resumes at step 3.

- **A3 – Tampered ownership filter** (at step 4): the Client attempts to list someone else's requests.
  1. Ownership is derived from the authenticated Client, not a supplied owner identity; the system returns only the Client's permitted data.
  2. The use case ends.

- **A4 – Session expired or unavailable** (at step 2): the protected operation cannot authenticate the User.
  1. For `TOKEN_EXPIRED`, the system attempts UC-002-03 once and repeats the operation only if renewal succeeds.
  2. For `UNAUTHENTICATED` or `AUTH_REFRESH_INVALID`, the system clears the session and opens Sign in; for `USER_BLOCKED`, it also shows the blocked-account message. The actor must authenticate again before restarting this use case.
  3. The use case ends.

- **A5 – Wrong role** (at step 2): the account role does not permit the requested operation.
  1. The system refuses the operation with `FORBIDDEN` and shows an access error; it does not perform a mutation.
  2. The use case ends.

- **A6 – Rate limit reached** (at step 4): the endpoint refuses another attempt with `RATE_LIMITED`.
  1. The system shows the limit message. The actor waits before explicitly retrying; the interface does not loop automatically.
  2. The use case ends.

- **A7 – Network or server failure** (at step 4): the own-request list load fails or no response arrives.
  1. The system displays the network error or the documented `INTERNAL_ERROR` at the point of failure, without claiming success.
  2. If the outcome of a submitted mutation is unknown, the actor reloads the relevant resource to reconcile its saved state before explicitly retrying; a lost response does not prove rollback.
  3. The use case ends.

**Postconditions:**

- **Success:** The Client sees their matching requests without modifying them.
- **Failure:** No other Client's private request list is exposed.

**Special Requirements:** The same supported filter and pagination bounds as UC-003-05 apply, including page size 20 by default and at most 100. Saving a draft does not publish it.

**Prototype:**

Screens captured from the running application.

![Step 2 - Client My requests list](prototypes/003/uc-003-06-02-my-requests-list.png)
*Figure 003-06-1: My requests listing only the signed-in Client's own requests across `Published`, `Draft`, `Assigned`, and `Cancelled` states (basic flow, step 2).*

![Step 4 - Filtered Drafts tab](prototypes/003/uc-003-06-04-filtered-drafts.png)
*Figure 003-06-2: Selecting the Drafts tab filters the list to unpublished drafts owned by the Client (basic flow, step 4).*

![A1 - Empty My requests state](prototypes/003/uc-003-06-a1-empty-requests.png)
*Figure 003-06-3: When the Client has no matching requests, the empty state offers creating a new request (alternative flow A1).*

## UC-003-07 Open request detail
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M3 - Nguyễn Thế Phát

**ID:** UC-003-07

**Actors:** Primary: Client, Builder or Administrator. Secondary: none.

**Description:** The actor opens a permitted request to read its brief and current state. Available actions depend on the actor and state, rather than merely on which buttons were previously visible.

**Relationships:** None.

**Preconditions:**

1. The actor is signed in and active. A Builder requires approval.
2. The success path is an owning Client, an approved Builder viewing a published or assigned-to-them request, or an Administrator.

**Basic Flow:**

1. The actor selects a request or opens its internal detail link.
2. The system checks visibility and loads the current request.
3. The system shows the brief, title, budget, deadline, proposal count and current status with the actions permitted for this actor.
4. The actor reads it and chooses an available follow-on action or returns to the list.
5. The use case ends.

**Alternative Flows:**

- **A1 – Missing or inaccessible request** (at step 2): the request is absent, belongs to another Client, or is not visible to this Builder.
  1. The system displays `NOT_FOUND`, not the hidden request's content.
  2. The use case ends.

- **A2 – Unapproved Builder** (at step 2): the Builder has no approved profile.
  1. The system returns `BUILDER_NOT_APPROVED` before showing the request.
  2. The use case ends.

- **A3 – Assigned Builder follows an old link** (at step 2): the approved Builder was selected for this request and it is ASSIGNED.
  1. The system still permits that Builder to read the request, but not to treat it as open for a new proposal.
  2. The use case resumes at step 3.

- **A4 – Malformed identifier** (at step 2): the detail identifier is not a valid UUID.
  1. The system shows `VALIDATION_FAILED`.
  2. The use case ends.

- **A5 – Status changed after the page loaded** (at step 4): another permitted operation changes the request while the actor is viewing it.
  1. The next mutation rechecks current state and permissions. The actor reloads if an action is refused; a stale button does not authorize a state change.
  2. The use case ends.

- **A6 – Session expired or unavailable** (at step 2): the protected operation cannot authenticate the User.
  1. For `TOKEN_EXPIRED`, the system attempts UC-002-03 once and repeats the operation only if renewal succeeds.
  2. For `UNAUTHENTICATED` or `AUTH_REFRESH_INVALID`, the system clears the session and opens Sign in; for `USER_BLOCKED`, it also shows the blocked-account message. The actor must authenticate again before restarting this use case.
  3. The use case ends.

- **A7 – Network or server failure** (at step 2): the request-detail load fails or no response arrives.
  1. The system displays the network error or the documented `INTERNAL_ERROR` at the point of failure, without claiming success.
  2. If the outcome of a submitted mutation is unknown, the actor reloads the relevant resource to reconcile its saved state before explicitly retrying; a lost response does not prove rollback.
  3. The use case ends.

**Postconditions:**

- **Success:** The permitted current request is displayed read-only; any subsequent mutation follows its own use case.
- **Failure:** Inaccessible request content is not disclosed and viewing changes no request state.

**Special Requirements:** Clients see only their own details; approved Builders see published requests or the request assigned to them; Administrators may inspect all. Money is not held simply by viewing or proposing.

**Prototype:**

Screens captured from the running application.

![Step 3 - Published request detail for an approved builder](prototypes/003/uc-003-07-03-builder-request-detail.png)
*Figure 003-07-1: An approved builder viewing a `Published` request sees its structured brief, budget, deadline, and Send proposal action (basic flow, step 3).*

![A1 - Missing or inaccessible request](prototypes/003/uc-003-07-a1-request-not-found.png)
*Figure 003-07-2: Opening a missing or hidden request displays `Request not found` (`NOT_FOUND`) without exposing any content (alternative flow A1).*

![A3 - Assigned builder viewing an assigned request](prototypes/003/uc-003-07-a3-assigned-request-detail.png)
*Figure 003-07-3: The assigned builder following an existing link can still read the `Builder hired` request without a new Send proposal action (alternative flow A3).*

## UC-003-08 Cancel request
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M3 - Nguyễn Thế Phát

**ID:** UC-003-08

**Actors:** Primary: Client. Secondary: none.

**Description:** The Client cancels an unassigned draft or published request that they no longer want to commission. Open proposals are rejected as part of handling the cancellation.

**Relationships:** Includes UC-005-14 (Handle request cancellation).

**Preconditions:**

1. The Client is signed in and owns a request in DRAFT or PUBLISHED.

**Basic Flow:**

1. The Client opens their request and chooses Cancel request.
2. The system shows the cancellation confirmation.
3. The Client confirms Cancel request.
4. The system rechecks ownership and state, cancels the request and includes UC-005-14 to reject its open proposals.
5. The system shows the CANCELLED state and removes actions that require an open request.
6. The use case ends.

**Alternative Flows:**

- **A1 – Keep the request** (at step 3): the Client chooses Keep request or closes the confirmation.
  1. The system closes the confirmation and changes nothing.
  2. The use case ends.

- **A2 – Assigned, cancelled or concurrently changed request** (at step 4): the request is no longer DRAFT or PUBLISHED.
  1. The system returns `REQUEST_NOT_EDITABLE`. A repeated cancellation does not publish another cancellation event; the Client reloads the current state.
  2. The use case ends.

- **A3 – Request absent or not owned** (at step 4): the request is missing or belongs to another Client.
  1. The system shows `NOT_FOUND` and changes nothing.
  2. The use case ends.

- **A4 – Proposal cancellation handling fails** (at step 4): the included operation cannot complete.
  1. The system does not confirm successful cancellation; the shared transaction rolls back the request and proposal changes.
  2. The use case ends.

- **A5 – Session expired or unavailable** (at step 4): the protected operation cannot authenticate the User.
  1. For `TOKEN_EXPIRED`, the system attempts UC-002-03 once and repeats the operation only if renewal succeeds.
  2. For `UNAUTHENTICATED` or `AUTH_REFRESH_INVALID`, the system clears the session and opens Sign in; for `USER_BLOCKED`, it also shows the blocked-account message. The actor must authenticate again before restarting this use case.
  3. The use case ends.

- **A6 – Wrong role** (at step 4): the account role does not permit the requested operation.
  1. The system refuses the operation with `FORBIDDEN` and shows an access error; it does not perform a mutation.
  2. The use case ends.

- **A7 – Repeated confirmation** (at step 3): the Client clicks confirm while cancellation is pending.
  1. The confirmation is disabled while pending. If a later separate request reaches an already-cancelled request, it follows A2.
  2. The use case ends.

- **A8 – Network or server failure** (at step 4): the request cancellation fails or no response arrives.
  1. The system displays the network error or the documented `INTERNAL_ERROR` at the point of failure, without claiming success.
  2. If the outcome of a submitted mutation is unknown, the actor reloads the relevant resource to reconcile its saved state before explicitly retrying; a lost response does not prove rollback.
  3. The use case ends.

**Postconditions:**

- **Success:** The request is CANCELLED and previously submitted open proposals for it are REJECTED.
- **Failure:** A rejected or rolled-back cancellation leaves the previously committed request/proposal states intact; a lost response requires reloading.

**Special Requirements:** An ASSIGNED request must use the project lifecycle rules instead. Request cancellation does not refund project escrow because this use case applies before assignment. Successful cancellation publishes RequestCancelled once.

**Prototype:**

Screens captured from the running application.

![Step 2 - Cancel request confirmation dialog](prototypes/003/uc-003-08-02-cancel-confirm-dialog.png)
*Figure 003-08-1: Clicking Cancel request opens the confirmation dialog warning that open proposals will be rejected (basic flow, step 2; alternative flow A1).*

![Step 5 - Cancelled request detail](prototypes/003/uc-003-08-05-request-cancelled.png)
*Figure 003-08-2: Confirming cancellation updates the status to `Cancelled`, removes open-request actions, and displays the Request cancelled toast (basic flow, step 5).*

![A2 - Request already assigned and no longer cancellable](prototypes/003/uc-003-08-a2-cancel-not-editable.png)
*Figure 003-08-3: When the request was already assigned or closed concurrently, cancellation fails with `REQUEST_NOT_EDITABLE` (alternative flow A2).*

## UC-003-09 Assign request
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M3 - Nguyễn Thế Phát

**ID:** UC-003-09

**Actors:** Primary: System, invoked by UC-005-05. Secondary: none.

**Description:** This internal behavior records the assignment resulting from a Client selecting one builder. It runs within the same selection transaction as proposal acceptance and holding escrow.

**Relationships:** Included by UC-005-05 (Select builder).

**Preconditions:**

1. The parent selection has authorized the request-owning Client and a submitted proposal.
2. For success, the request remains PUBLISHED and the selected Builder is known to the parent.

**Basic Flow:**

1. The system receives the selected request and Builder from UC-005-05.
2. The system checks that the request is still PUBLISHED.
3. The system changes the request to ASSIGNED and records the selected Builder as part of the parent transaction.
4. The system returns control to UC-005-05.
5. The use case ends.

**Alternative Flows:**

- **A1 – Request missing** (at step 2): the request no longer exists.
  1. The system returns `NOT_FOUND` and the parent selection does not commit.
  2. The use case ends.

- **A2 – Request no longer published** (at step 2): another selection or cancellation has changed the request.
  1. The system returns `REQUEST_NOT_PUBLISHED`; the parent rolls back its tentative selection and escrow changes.
  2. The use case ends.

- **A3 – Another part of selection fails** (at step 3): proposal acceptance, project creation or escrow holding fails.
  1. The entire parent transaction rolls back, including request assignment. The Client receives the parent's documented error rather than a partially assigned request.
  2. The use case ends.

- **A4 – Unauthorized direct attempt** (at step 1): a caller attempts to bypass the parent selection.
  1. There is no standalone public assignment endpoint; parent authorization and ownership checks must succeed before this internal behavior runs.
  2. The use case ends.

**Postconditions:**

- **Success:** The request is ASSIGNED to the selected Builder only when the complete parent selection transaction commits.
- **Failure:** Any failed selection leaves no partially committed assignment and does not create a second project or escrow hold.

**Special Requirements:** The requests module does not select a proposal itself. Only UC-005-05 coordinates selection, escrow and assignment; repeated selection is refused by the current state.

**Prototype:**

No screen of its own; it runs inside UC-005-05 (see the prototype there).

## UC-003-10 Recover from AI failure
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M3 - Nguyễn Thế Phát, M4 - Nguyễn Minh Quân

**ID:** UC-003-10

**Actors:** Primary: Client. Secondary: AI Provider.

**Description:** The Client recovers from failed AI questioning or brief generation without treating malformed output as a usable result. Recovery reuses retained local input or the existing saved draft as appropriate.

**Relationships:** Extends UC-003-01 (Create request) and UC-003-02 (Answer AI questions) at the AI-result failure point, when the provider fails, times out or returns invalid output.

**Preconditions:**

1. UC-003-01 or UC-003-02 has reported an AI failure.
2. The Client is signed in and has retained the relevant input; regenerating a brief additionally requires ownership of a still-editable draft.

**Basic Flow:**

1. The Client reads the AI error and chooses Retry.
2. The system keeps the relevant description or answers available and checks which generation stage failed.
3. The system repeats the failed generation operation with the retained input.
4. The AI Provider returns a valid result; the system validates it before saving and showing the questions or brief.
5. The Client resumes UC-003-01 after question creation or UC-003-02 after brief generation.
6. The use case ends.

**Alternative Flows:**

- **A1 – Provider fails again** (at step 4): the retry again fails, times out or returns invalid output.
  1. The system shows `AI_PROVIDER_ERROR` or `AI_PROVIDER_TIMEOUT`, preserves the previously committed state, and allows another explicit retry or leaving the draft. It does not retry indefinitely.
  2. The use case ends.

- **A2 – Client edits retained input** (at step 1): the Client changes the description or answers before retrying.
  1. The system validates the replacement input through the original operation. Replacing a description that already has a saved draft follows UC-003-01's cancel-and-replace alternative.
  2. The use case ends.

- **A3 – Draft no longer editable** (at step 3): the existing draft has been published, assigned or cancelled.
  1. The system returns `REQUEST_NOT_EDITABLE`; the Client reloads rather than overwriting its state.
  2. The use case ends.

- **A4 – Draft missing or not owned** (at step 3): the request is absent or inaccessible.
  1. The system shows `NOT_FOUND`; no existing draft is modified.
  2. The use case ends.

- **A5 – Local input lost** (at step 2): the Client reloaded or closed the page before retaining unsaved input.
  1. The system does not claim that unsaved fields were recovered. The Client reopens an owned saved draft or re-enters the description/answers.
  2. The use case ends.

- **A6 – Cancel recovery** (at step 1): the Client chooses not to retry.
  1. The system leaves previously saved draft content unchanged; leaving does not publish it.
  2. The use case ends.

- **A7 – Session expired or unavailable** (at step 3): the protected operation cannot authenticate the User.
  1. For `TOKEN_EXPIRED`, the system attempts UC-002-03 once and repeats the operation only if renewal succeeds.
  2. For `UNAUTHENTICATED` or `AUTH_REFRESH_INVALID`, the system clears the session and opens Sign in; for `USER_BLOCKED`, it also shows the blocked-account message. The actor must authenticate again before restarting this use case.
  3. The use case ends.

- **A8 – Wrong role** (at step 3): the account role does not permit the requested operation.
  1. The system refuses the operation with `FORBIDDEN` and shows an access error; it does not perform a mutation.
  2. The use case ends.

- **A9 – Rate limit reached** (at step 3): the endpoint refuses another attempt with `RATE_LIMITED`.
  1. The system shows the limit message. The actor waits before explicitly retrying; the interface does not loop automatically.
  2. The use case ends.

- **A10 – Network or server failure** (at step 4): the AI retry fails or no response arrives.
  1. The system displays the network error or the documented `INTERNAL_ERROR` at the point of failure, without claiming success.
  2. If the browser is offline, the request fails at once and the screen shows its error; it does not wait for the connection to come back.
  3. If the outcome of a submitted mutation is unknown, the actor reloads the relevant resource to reconcile its saved state before explicitly retrying; a lost response does not prove rollback.
  4. The use case ends.

**Postconditions:**

- **Success:** A validated result is saved by the original operation; the Client resumes its workflow with no automatic publication.
- **Failure:** For a failed initial AI creation no draft is saved by that failed call. For a failed brief regeneration the existing draft and prior saved answers/brief remain unchanged; transport uncertainty is reconciled before another creation.

**Special Requirements:** Recovery is explicit, follows the same input, state, rate and timeout limits as the original operation, and promises no idempotency for request creation. Unsaved browser input is not a server-side draft backup.

**Prototype:**

Screens captured from the running application.

![Step 1 - AI brief generation failure with Try again](prototypes/003/uc-003-10-01-brief-ai-error-retry.png)
*Figure 003-10-1: When brief generation times out (`AI_PROVIDER_TIMEOUT`), the retained follow-up answers stay in the chat and Try again offers explicit recovery (basic flow, steps 1–2).*

![Step 4 - Recovered structured brief after retry](prototypes/003/uc-003-10-04-recovered-brief.png)
*Figure 003-10-2: Clicking Try again repeats brief generation with the retained answers and opens the validated draft brief without auto-publishing (basic flow, steps 4–5).*

## Source Notes and Pending Decisions
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

The fixed catalog names UC-003-02 **Answer AI questions**; its earlier short table used Answer questions. The ID is unchanged. AI Provider is external; the internal AI gateway and the proposals module are not additional human actors.

- Create request includes answering the questions in the complete posting scenario. The API creates a saved DRAFT before those answers exist; leaving at that point is an explicit alternative, not a claim that the draft was never created.
- The contract permits brief regeneration on a still-editable draft and validates the result before saving. There is no idempotency key for initial request creation, no automatic publication and no promise that unsaved browser input survives closing or reloading the page.
- The merged NewRequest page replaces an edited initial description by cancelling the previous draft and creating another; the draft PATCH fields do not include the original description. Existing saved draft details can be read through RequestDetail. These specifications do not promise an unimplemented resume wizard.
- Feed sample cards contain matching, saving and other board-only controls beyond the documented request-list query. Supported filters are limited to the API contract; the design's [board/API rule](../../analysis-and-design/ui-design/README.md#7-board-content-without-an-api-yet) applies. Prototype screenshots are reserved for AF-66; no code or board changes are part of AF-63.

## Traceability
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

| Use case | API surface | State contract | Events | Test cases |
|---|---|---|---|---|
| UC-003-01, UC-003-02 | `POST /requests`, `POST /requests/{id}/answers` | `DRAFT` remains editable | None | `TC-003-001` through `TC-003-006` |
| UC-003-03, UC-003-04 | `PATCH /requests/{id}`, `POST /requests/{id}/publish` | `DRAFT` to `PUBLISHED` | None | `TC-003-007` through `TC-003-011` |
| UC-003-05, UC-003-06, UC-003-07 | `GET /requests`, `GET /requests/{id}` | Visibility follows request status and role | None | `TC-003-013` through `TC-003-017` |
| UC-003-08 | `POST /requests/{id}/cancel` | `DRAFT` or `PUBLISHED` to `CANCELLED` | `RequestCancelled` | `TC-003-012`, `TC-003-018` |
| UC-003-09 | `RequestService.mark_assigned` | `PUBLISHED` to `ASSIGNED` | None | `TC-003-019`, fixture transaction tests |
| UC-003-10 | AI-backed endpoints | `DRAFT` preserved after failure | None | `TC-003-005`, `TC-003-006`, `TC-003-020` |
