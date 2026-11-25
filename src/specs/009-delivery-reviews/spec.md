# Feature Specification: Hosted Agents, Package Download and Reviews

**Feature Branch**: `docs/AF-75-speckit-009`

**Created**: 2026-11-24

**Status**: Draft

**Input**: User description: "Hosted agents, package download and reviews. After approval the client needs the agent to work for their own customers without writing code, and must stay in control of what it costs. The platform hosts the approved version and charges each answer to the client's simulated wallet." (full prompt: `docs/onboarding/code/009-delivery.md`, Prompt Specify)

## User Scenarios & Testing *(mandatory)*

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

The stories keep the numbering of the feature description, so that the plan and the tasks can refer to them as US1 to US8. Priorities follow what the PA4 demonstration needs first: a visitor who gets a charged answer (US4, US5) cannot be shown without the hosted agent of US1.

### User Story 1 - See the hosted agent and share it (Priority: P1)

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

As soon as a project is approved, the platform hosts its approved agent version. The client opens the project's delivery page and sees the hosted agent: its status, a public chat link and a one-line widget code, each with a copy button. The client sends the link to customers or pastes the widget code into their website.

**Why this priority**: every other story of this feature works on the hosted agent; without it the approved agent cannot reach anyone.

**Independent Test**: approve a submitted project as its client; open the delivery page and see the agent as active with a link and a widget code; open the link in a private browser window and see the agent's name and welcome message.

**Acceptance Scenarios**:

1. **Given** a project the client has just approved, **When** the client opens its delivery page, **Then** the page shows one active hosted agent with a public link, a widget code and the price of one answer.
2. **Given** an administrator resolves a dispute by releasing the payment, **When** the project becomes approved, **Then** a hosted agent is created exactly as after a client approval.
3. **Given** a project that is not approved yet, **When** its client opens the delivery page, **Then** no hosted agent exists and the page says so.
4. **Given** the builder of an approved project, **When** the builder opens the delivery page, **Then** the builder sees only the review part, never the hosted agent, its link, its usage or its conversations.
5. **Given** the client clicks a copy button, **When** the copy succeeds, **Then** the link or the widget code is in the clipboard and the page confirms it.

---

### User Story 2 - Control the hosted agent (Priority: P2)

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

The client pauses and resumes the hosted agent, changes its welcome message, the website origins allowed to show the widget and its daily message limit, and replaces its public key so that a leaked link or widget code stops working at once.

**Why this priority**: the client must be able to stop spending at any time, but the default settings already let the agent work, so the demonstration can start without this story.

**Independent Test**: pause the agent and ask a question through the link (the visitor sees the neutral unavailable message); resume and ask again (an answer arrives); rotate the key and reload the old link (the agent is not found); the new link works.

**Acceptance Scenarios**:

1. **Given** an active agent, **When** the client pauses it, **Then** new and open visitor conversations get the neutral unavailable message and nothing is charged.
2. **Given** a paused agent, **When** the client resumes it, **Then** visitors can chat again with the same link and widget code.
3. **Given** the settings form, **When** the client saves a welcome message of 1 to 300 characters, up to 10 allowed origins in the form `https://host` or `https://host:port`, and a daily limit from 1 to the platform maximum, **Then** the new values are stored and used from the next visitor message.
4. **Given** an invalid value (an empty or too long welcome message, an origin with `http://` or a path, more than 10 origins, a limit of 0 or above the maximum), **When** the client saves, **Then** each problem is shown next to its field and nothing is stored.
5. **Given** an agent with key A, **When** the client rotates the key, **Then** the agent gets a new key B, the page shows the new link and widget code, and any request with key A is answered as an unknown agent.
6. **Given** an empty list of allowed origins, **When** the widget runs on any website, **Then** the conversation is allowed.

---

### User Story 3 - Follow usage and read visitor conversations (Priority: P2)

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

The client sees how many answers the agent gave today against the daily limit, the total answers and the total amount charged, and the last problem that stopped an answer (out of credit, daily limit or platform limit) with its time. The client reads visitor conversations, newest first, and can list only those where a handoff rule fired, so their staff can follow up.

**Why this priority**: it gives the client control of cost and service quality, and explains why visitors are told the agent is unavailable.

**Independent Test**: after three answered visitor questions, the usage shows 3 answers today and 3 times the price charged; a conversation with a handoff appears under the handoff filter and opens with its messages; the builder of the same project cannot open the list.

**Acceptance Scenarios**:

1. **Given** answered visitor questions, **When** the client opens the delivery page, **Then** answers today, total answers, total charged and the price of one answer match the charges in the client's transaction history.
2. **Given** a visitor question refused because the client's wallet could not pay, **When** the client opens the page, **Then** the last issue shows "out of credit" with its time; after the next successful answer it is cleared.
3. **Given** several conversations, **When** the client opens the list, **Then** they appear newest first, 20 per page by default, each with its channel (link or widget), the reporting website, the number of visitor messages, the handoff flag and the time of the last message.
4. **Given** the handoff filter is on, **When** the list loads, **Then** only conversations where a handoff rule fired are listed.
5. **Given** a conversation, **When** the client opens it, **Then** its messages appear in order with their sources and handoff marks, and without the response bodies of live actions.
6. **Given** the builder of the project, an administrator or any other user, **When** they request the conversation list or a conversation, **Then** they get the not-found answer.

---

### User Story 4 - A visitor chats with the hosted agent (Priority: P1)

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

A customer of the client, who has no account, opens the public link or clicks the widget's chat button on the client's website. The chat shows the agent's name and welcome message and starts a conversation. The visitor asks questions; the agent answers from the client's documents with source notes, may call the builder's configured API actions for real, and may hand the conversation to a person. A page reload continues the same conversation.

**Why this priority**: this is the value the client paid for: an agent their customers can use without any code.

**Independent Test**: open the public link of the seed agent in a private window, ask a question covered by its document, and receive an answer with a source note; reload the page and see the same conversation; ask a question that triggers a handoff rule and receive the handoff message.

**Acceptance Scenarios**:

1. **Given** an active agent, **When** a visitor opens its link, **Then** the page shows the agent's name, description and welcome message without asking anyone to sign in.
2. **Given** the visitor's first question, **When** it is sent, **Then** a conversation exists for this browser and the answer is shown with a "Source: file name" note for each passage it used.
3. **Given** a conversation in progress, **When** the visitor reloads the page, **Then** the earlier messages are shown and the next question continues the same conversation.
4. **Given** a question that needs a live API action, **When** the agent decides to call it, **Then** the platform calls the configured `https` address with the validated parameters and the answer uses its result.
5. **Given** a live action whose address is not public `https`, redirects, times out or returns too much data, **When** the agent calls it, **Then** the call is refused or stopped, the agent is told the action is unavailable, and it answers without it.
6. **Given** a question matched by a handoff rule, **When** the agent answers, **Then** the visitor sees the rule's message, and the conversation is marked as needing a follow-up for the client.
7. **Given** a conversation with 50 visitor messages, **When** the visitor sends another, **Then** it is refused and the page offers to start a new conversation.
8. **Given** an unknown or replaced key, **When** a visitor opens the link, **Then** the page says the agent was not found.
9. **Given** the widget on a website that is not in a non-empty allowed list, **When** a visitor opens the chat, **Then** the conversation is refused.
10. **Given** a wrong conversation token, **When** someone tries to read or continue that conversation, **Then** it is answered as not found and no message is revealed.

---

### User Story 5 - Pay per answer and see why the agent is unavailable (Priority: P1)

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Every answer the hosted agent gives is charged to the client's simulated wallet at a fixed price, and the same amount is recorded as platform revenue. When the agent is paused, the client cannot pay, or a daily limit is reached, the visitor only sees "This assistant is temporarily unavailable." and the client sees the exact reason on the delivery page.

**Why this priority**: charging exactly once is a money rule of the Vision Document; a lost or double charge is a defect even in a demonstration.

**Independent Test**: note the client's balance, get one visitor answer and check that the balance dropped by exactly the price and that the platform received the same amount; set the client's balance below the price and ask again: the visitor sees the neutral message and the client sees "out of credit".

**Acceptance Scenarios**:

1. **Given** a successful answer, **When** it is shown to the visitor, **Then** the client's wallet was charged exactly the price of one answer, the platform received the same amount, and both movements are in the transaction history.
2. **Given** the AI provider fails or times out, **When** the visitor asks, **Then** nothing is charged, no message is stored and the counters do not change.
3. **Given** the client's balance, a daily limit, the agent's status, its key or its allowed origins change, or another answer fills the conversation, while the model is answering, **When** the answer is about to be stored, **Then** it is discarded, the ledger, the messages and the counters are unchanged, the visitor gets the same answer as for that check before the model call, and the client sees the reason when it is a limit or the balance.
4. **Given** two questions sent at the same moment when only one answer is left in the daily limit, or when the conversation already has 49 visitor messages, **When** both are processed, **Then** exactly one is answered and charged.
5. **Given** the agent is paused, the conversation is from a website that is not allowed, the conversation is full, the agent's daily limit is reached, the platform's daily limit is reached, or the wallet cannot pay, **When** a visitor asks, **Then** the checks run in this order, the first failing one decides the answer, and only the last three record a reason for the client.
6. **Given** a visitor double-clicks send, **When** the same question arrives twice, **Then** each stored answer is charged once and no answer is charged twice.

---

### User Story 6 - Download the agent package (Priority: P3)

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

As an option to the hosted agent, the client downloads the approved agent as a ZIP package and runs it on their own computer with their own AI provider key, without any connection to the platform.

**Why this priority**: the hosted agent already gives the client a working agent; the package is for clients who want to run it themselves.

**Independent Test**: as the client of an approved project, download the package, unzip it, install the listed packages, write a key into `.env` and run the runner with one question; it answers. As the client of an unapproved project, the download is refused.

**Acceptance Scenarios**:

1. **Given** an approved project, **When** its client downloads the package, **Then** the ZIP is named after the agent and version and contains exactly `agent.json`, `knowledge/`, `run_agent.py`, `requirements.txt`, `.env.example` and `README.md`.
2. **Given** a project that is not approved, **When** its client asks for the package, **Then** the download is refused with "the project is not approved yet".
3. **Given** the package, **When** its files are inspected, **Then** no platform key or other secret is present and `.env.example` lists variable names only.
4. **Given** the unzipped package on Python 3.10 and a key in `.env`, **When** its requirements are installed and the runner is asked one question, **Then** it answers with the same agent logic as the platform, and its live actions follow the same outbound rules.
5. **Given** the builder of the project or any other user, **When** they ask for the package, **Then** they get the not-found answer.

---

### User Story 7 - Rate the other member and read reviews (Priority: P2)

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

After an approved project, the client rates the builder and the builder rates the client, from 1 to 5 stars with an optional comment, once each. Every signed-in user can read the reviews a user received; members and administrators can read the reviews of a project.

**Why this priority**: reviews help future clients choose builders; the marketplace works without them for one project, but builder ratings shown on profiles come only from here.

**Independent Test**: as the client of an approved project, rate the builder 5 with a comment; the builder's profile shows the review and the new average; a second review by the client on the same project is refused.

**Acceptance Scenarios**:

1. **Given** an approved project, **When** the client submits 1 to 5 stars and a comment of up to 1,000 characters, **Then** the review about the builder is stored and the builder's average rating and review count are updated.
2. **Given** an approved project, **When** the builder rates the client, **Then** the review about the client is stored; no builder rating changes.
3. **Given** a member who already reviewed the project, **When** they submit again, **Then** the review is refused as already submitted.
4. **Given** a project that is not approved, **When** a member submits a review, **Then** it is refused because the project is not approved yet.
5. **Given** a rating outside 1 to 5 or a comment over 1,000 characters, **When** it is submitted, **Then** each problem is shown next to its field.
6. **Given** a user with reviews, **When** any signed-in user opens that user's reviews, **Then** they appear newest first, 20 per page by default, with reviewer, stars, comment and date.

---

### User Story 8 - Record the token cost of hosted answers (Priority: P2)

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

For every hosted answer, the platform records how many prompt and completion tokens the AI provider used, summed over all model calls of that answer, so the team can compare the price of one answer with its real model cost. Every model call made with the platform key also writes one log line with the task and the token counts, without any message content.

**Why this priority**: it answers the PA2 feedback on AI cost and is needed to finish the cost table of the architecture document, but visitors and clients do not see it.

**Independent Test**: get one visitor answer with the fake model; the stored agent message carries the fixed token counts of the fake model summed over its calls, and the log has one line per call with the task and the counts.

**Acceptance Scenarios**:

1. **Given** an answer that needed a routing call, two answer steps and one action, **When** it is stored, **Then** its prompt and completion tokens are the sums over those calls.
2. **Given** a provider that does not report token usage, **When** an answer is stored, **Then** the token fields are empty instead of zero, and the answer is still charged normally.
3. **Given** any model call on the platform key, **When** it finishes, **Then** one log line records the task and the token counts, and no question, answer or document text.

---

### Edge Cases

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- The daily counter belongs to a calendar day in UTC: the first answer after midnight UTC starts from zero again, even if the last issue was "daily limit".
- The platform's global daily limit is shared by all hosted agents; when it is reached, every agent becomes temporarily unavailable until the next UTC day and each client sees "platform limit".
- Pausing does not change the counters or the last issue; resuming does not clear the last issue either. It is cleared only by the next successful answer.
- A visitor whose browser storage was cleared starts a new conversation; the old one stays readable by the client.
- A visitor keeps an open page while the client rotates the key: the next message is answered as an unknown agent.
- The model asks for an action that is not offered, or with wrong parameters: the action is not called and the model is told so, as in the test chat.
- A live action answers with a redirect: the redirect is not followed and the action counts as unavailable.
- A live action answers with more than 5 MB: reading stops and the action counts as unavailable; the part already read is not used.
- The approved version references a document that was later removed from the project: the hosted agent and the package still use the version's own copy.
- The client changes the daily limit below today's answers: the agent is unavailable for the rest of the day and the reason is "daily limit".
- A visitor sends a question while the previous one is still being answered: the second is processed on its own and, if answered, charged once.
- The project price and the answer price are both integer cents; the answer price may be zero in development, in which case no money moves but the answer and the counters are still recorded.

## Requirements *(mandatory)*

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

### Functional Requirements

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**Hosted agent and access**

- **FR-001**: When a project becomes approved (by the client or by an administrator's release), the system MUST create exactly one hosted agent for it, active, bound to the approved version, with a new public key made of the prefix `agt_` and 22 random URL-safe characters.
- **FR-002**: The hosted agent, its link, widget code, settings, usage and visitor conversations MUST be visible only to the client of the project; the builder, administrators and other users MUST get the not-found answer.
- **FR-003**: The system MUST give the client a public link of the form `<public app address>/a/<public key>` and a widget code that is exactly one `<script>` line carrying the public key.

**Client controls**

- **FR-004**: The client MUST be able to pause and resume the hosted agent; pausing MUST stop answers for new and open conversations.
- **FR-005**: The client MUST be able to set the welcome message (1 to 300 characters, default "Hi! How can I help you?"), up to 10 allowed origins written as `https://host` with an optional port (they restrict only where the widget may run; the public link is never restricted, and an empty list allows every website), and a daily message limit from 1 to the platform maximum, a platform setting that is at most 1,000 and may be lower (a new agent starts at 200, or at the platform maximum when that is lower).
- **FR-006**: The client MUST be able to replace the public key; the old key MUST stop working for every request from that moment.

**Usage and conversations**

- **FR-007**: The system MUST show the client the answers given today against the daily limit, the total answers, the total amount charged, the price of one answer, and the last issue (out of credit, daily limit or platform limit) with its time.
- **FR-008**: The system MUST list visitor conversations newest first, paged (20 by default, at most 100), with an optional filter for conversations where a handoff rule fired, and MUST show the messages of one conversation in order.
- **FR-009**: The system MUST NOT store the name, email or network address of visitors, and MUST NOT store the response body of a live action; it stores only whether each action succeeded.

**Visitor chat**

- **FR-010**: Anyone with the public key MUST be able to read the agent's name, description, welcome message and whether it is available, without signing in; the reason for being unavailable MUST NOT be revealed.
- **FR-011**: Starting a conversation MUST record its channel (link or widget) and, for the widget, the website origin it reports, and MUST return a conversation identifier and a secret conversation token that the browser keeps; only a hash of the token is stored.
- **FR-012**: Reading or continuing a conversation MUST require its token; a wrong token MUST be answered as conversation not found.
- **FR-013**: Before answering, the system MUST check, in this order: the agent is active; the origin is allowed; the conversation has fewer than 50 visitor messages; today's answers are below the agent's daily limit; the platform's answers today are below the global daily limit; the client's wallet can pay one answer. The first failing check decides the result. The last three checks MUST also record the reason for the client.
- **FR-014**: When the agent is paused, the origin is not allowed (at message time), a daily limit is reached or the wallet cannot pay, the visitor MUST see only "This assistant is temporarily unavailable."; a full conversation MUST be reported as such so that the page can offer a new one.
- **FR-015**: Answers MUST be produced by the platform's agent runtime with the approved version: skill routing, document search, grounded answer with sources, handoff rules, and live API actions (at most 2 per question).
- **FR-016**: Live API actions MUST call only the configured `https` address, after checking that every address it resolves to is public, and MUST connect only to an address that passed this check; no development setting may relax these rules for hosted or exported actions. They MUST NOT follow redirects, MUST use connect and read timeouts, MUST stop reading after 5 MB, and MUST report a failure to the model as "unavailable" instead of raising an error to the visitor.
- **FR-017**: When a handoff rule fires, the visitor MUST see the rule's message and the conversation MUST be marked as needing a follow-up.
- **FR-018**: The system MUST limit public chat to 10 messages per minute per conversation and 30 requests per minute per network address.

**Charging** (fee policy of `architecture.md` Section 5.3 and `data-model.md` Section 3.6)

- **FR-019**: The model and the live actions MUST run while no database transaction is open, before any money moves or any row is locked. After the model has answered, the system MUST, in one all-or-nothing step: check again that the public key is still current, that the agent is active, that the conversation's origin is still allowed, that the conversation has fewer than 50 visitor messages, that both daily limits are not reached and that the wallet can pay; then charge the client the price of one answer and credit the platform the same amount, store the visitor message and the agent message (with the amount charged and the token counts), increase the counters and clear the last issue.
- **FR-020**: If any check of that step fails (the key was rotated, the agent was paused, the origin was removed, the conversation became full, a limit was reached or the balance became too low while the model was answering), the answer MUST be discarded and the ledger, the messages and every counter MUST stay exactly as before. A daily limit, the platform limit or the balance MUST be recorded as the reason for the client; the visitor MUST see the same answer as when that check fails before the model call.
- **FR-021**: An answer MUST be charged exactly once. Concurrent questions MUST NOT exceed the agent's daily limit, the platform's daily limit or the 50-message limit of a conversation, and MUST NOT charge twice.
- **FR-022**: If the AI provider fails or times out, nothing MUST be charged or stored, and the visitor MUST see the provider error message of the platform.
- **FR-035**: Each successful hosted answer MUST charge the client's simulated wallet exactly the configured answer price (5 cents by default) and credit the platform the same amount. The builder MUST receive no share of it; the 90/10 split applies only to the escrow release when a project is approved.

**Token usage**

- **FR-023**: For each hosted answer, the system MUST store the prompt and completion tokens summed over all model calls of that answer; when the provider does not report usage, the values MUST stay empty.
- **FR-024**: Every model call made with the platform key MUST write one log line with the task and the token counts and MUST NOT log any prompt or answer text.

**Package**

- **FR-025**: The client of an approved project MUST be able to download a ZIP package of the approved version containing `agent.json`, `knowledge/` (the version's documents and a search index with the embedding model name), `run_agent.py`, `requirements.txt`, `.env.example` and `README.md`; for any other project status the download MUST be refused as "package not available".
- **FR-026**: The package MUST NOT contain the platform's AI key or any other secret; `.env.example` MUST list only `AI_BASE_URL`, `AI_API_KEY` and `AI_MODEL`.
- **FR-027**: `run_agent.py` MUST install and run on Python 3.10 or newer with the versions listed in the package's `requirements.txt` (which therefore cannot be the platform's own versions when those need a newer Python), answer with the same agent logic as the platform, and apply the same outbound rules to live actions.

**Reviews**

- **FR-028**: In an approved project, the client MUST be able to review the builder and the builder MUST be able to review the client, once each, with a rating from 1 to 5 and an optional comment of up to 1,000 characters.
- **FR-029**: A second review by the same member on the same project MUST be refused as already submitted; a review on a project that is not approved MUST be refused.
- **FR-030**: A client's review of the builder MUST update the builder's average rating and review count in the same step as the review is stored.
- **FR-031**: Every signed-in user MUST be able to list the reviews a user received, newest first and paged; members and administrators MUST be able to list the reviews of a project.

**Interface and secrets**

- **FR-032**: The delivery page MUST follow the approved Delivery board and the public chat page the approved PublicChat board. Board content the API does not return (the weekly figures and the first-question preview of the Delivery board) MUST NOT be shown or replaced by other values, and any place given to API data the board does not draw MUST be agreed with M1 and M3 before it is built (`ui-design/README.md` Section 7); the widget MUST open the public chat page in an embedded frame with its header hidden.
- **FR-033**: The public chat page MUST NOT send the signed-in user's credentials or cookies, so it can never act as the client even when the client opens their own link.
- **FR-034**: The platform's AI key MUST never be sent to the browser, written to a log or put in a package.

### Key Entities *(include if feature involves data)*

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Hosted agent (deployment)**: one per approved project; the approved version it serves, the client whose wallet pays, the public key, status (active or paused), welcome message, allowed origins, daily limit, today's answers and the day they count, total answers, total charged, last issue and its time.
- **Visitor conversation**: one chat started from the link or the widget; its hosted agent, the hash of its token, channel, reported origin, number of visitor messages, whether a handoff fired, time of the last message.
- **Visitor message**: one question or answer in a conversation; role (visitor or agent), text, the skill used, sources, which actions were used and whether they succeeded, handoff flag, amount charged (on answers) and the prompt and completion tokens (on answers).
- **Review**: one rating by a member of an approved project about the other member; rating, optional comment, date; at most one per member per project.
- **Agent package**: not stored; built on request from the approved version and its documents.

## Success Criteria *(mandatory)*

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

### Measurable Outcomes

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **SC-001**: Across a test run of at least 100 visitor answers, including concurrent ones, the client's total charges equal exactly the number of stored agent answers times the answer price, and the platform's usage revenue equals the same amount.
- **SC-002**: In 100% of the failure cases listed in FR-013, FR-020 and FR-022, no money moves and no message is stored.
- **SC-003**: A client can go from approving a project to having a working chat on their own website in under 5 minutes, by copying one line.
- **SC-004**: After a key rotation, 100% of requests with the old key are refused from the next request on.
- **SC-005**: Platform processing of a visitor answer (all checks, document search and storing) takes under 10 seconds, not counting the AI provider and the external API response times.
- **SC-006**: Visitors see the exact reason for unavailability in 0% of cases; the client sees it in 100% of the cases where FR-013 records one.
- **SC-007**: The downloaded package answers a question on a machine with no connection to the platform, using only its own files and the client's key.
- **SC-008**: Every stored hosted answer of a provider that reports usage has its token counts, so the average and maximum cost per answer can be computed from stored data.

## Assumptions

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- The fee policy is unchanged by this feature: the client pays the answer price per successful answer, the platform receives it, and the builder's 90% comes only from the escrow release on approval.
- One cent of simulated credit stands for one real US cent when the answer price is compared with the model cost (architecture.md, Section 5.3); the default price is 5 cents per answer.
- The platform maximum for the daily limit and the global daily limit are platform settings with the default 1,000; the maximum for the daily limit can only lower the contract ceiling of 1,000. The starting daily limit of a new hosted agent is 200, or the platform maximum when that is lower.
- The allowed-origins check is best effort, because the origin is reported by the browser script; the daily limits, the conversation limit and the rate limits are the real protection against overspending.
- Hosted answers use the platform's AI key; the builder's own key from the agent preview is never used for visitors.
- The hosted agent always serves the version approved with the project; a later version is not possible because an approved project cannot change.
- Reviews exist only for approved projects; a cancelled project has no reviews.
- The test chat, approval and dispute resolution of features 008 and 007 already publish the approval event used by FR-001.
