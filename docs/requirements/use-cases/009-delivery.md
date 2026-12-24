# Delivery and Reviews Use Cases

**Course:** CS300 - CSC13002 - Introduction to Software Engineering
**Project Assignment:** PA4-2026 (revised PA3 specification)

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 10/11/2026 | Nguyễn Minh Quân | docs: write use cases for 006, 008 and 009 (AF-65) |
| 1.1 | 11/11/2026 | Nguyễn Minh Quân | docs: add prototypes for use cases 006, 008 and 009 (AF-67) |
| 1.2 | 27/11/2026 | Nguyễn Minh Quân | docs: align use cases 008 and 009 with the merged public chat and test chat page (AF-85) |
| 1.3 | 27/11/2026 | Nguyễn Minh Quân | docs: replace public chat prototypes with screenshots of the running app (AF-85) |
| 1.4 | 28/11/2026 | Nguyễn Minh Quân | docs: align use cases 008 and 009 with test chat, delivery management and package code (AF-85) |
| 1.5 | 28/11/2026 | Nguyễn Minh Quân | docs: replace 008 and 009 prototypes with screenshots of the running app (AF-85) |
| 1.6 | 28/11/2026 | Nguyễn Văn Toàn | docs: retake the returning-customer and conversation figures with the dental agent (AF-85) |
| 1.7 | 28/11/2026 | Bế Trọng Cường | docs: proofread PA4 documents and export submission PDFs (AF-90) |
| 1.8 | 24/12/2026 | Nguyễn Văn Toàn | docs: add the planned agent update use case UC-009-10 (AF-120) |

## Scope
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn

This file covers functional group `009`, delivery and reviews. When a project is approved (UC-008-02), the platform hosts the approved agent. The client shares it with their own customers through a public chat link or a one-line website widget, controls it (pause, settings, key), follows its usage and conversations, and pays for each answer from the simulated wallet. As an option, the client downloads the agent as a package and runs it with their own AI key. Both members can then rate each other. The actors are the Client, the Builder, the Customer (the client's customer, who is not signed in) and, as a secondary actor, the AI Provider. The use-case diagram is in [use-case-model.md](use-case-model.md).

UC-009-10 (updating an approved agent) was added in PA5 as a planned use case and is not implemented in the PA5 application.

Three rules apply to every signed-in use case below and are not repeated in each one. A user whose session has expired continues through UC-002-03. A user who is blocked during the use case is signed out and sees the blocked message (`USER_BLOCKED`). A user who is not a member of the project sees the "not found" page (`NOT_FOUND`). The hosted agent pages (UC-009-01 to UC-009-05) are for the client only; the builder of the project gets `NOT_FOUND` for them.

## UC-009-01 View hosted agent
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**ID:** UC-009-01

**Actors:** Primary: Client. Secondary: none.

**Description:** After approval, the client opens the delivery page of the project to get what they need to share the agent: a public chat link to send to customers and a one-line widget code to paste into their website. The page also tells the client whether the agent is answering, and if not, why.

**Relationships:** None. The hosted agent is created by UC-008-02 (or by an administrator's release in UC-007-04).

**Preconditions:**

1. The client is signed in and is the client of the project.
2. The project is `APPROVED`, so its hosted agent exists.

**Basic Flow:**

1. The client opens the **Delivery** tab of the project (the system opens it automatically right after approval).
2. The system shows the hosted agent: its status (**Live** or **Paused**) and allowed websites in the header, the **Pause agent** and **Download package** buttons, the usage cards with the price of one answer (UC-009-05), the widget code under **Put it on your website**, the public link under **Or share this link**, the **Deployment settings** (UC-009-03, UC-009-04), the latest conversations and the review part (UC-009-08).
3. The client clicks **Copy** next to the widget code.
4. The system copies the one-line `<script>` code to the clipboard and shows "Copied to clipboard."
5. The client pastes the code into their website, before `</body>`, in any website builder that accepts custom HTML. A round chat button now appears on their website (UC-009-06).
6. The use case ends.

**Alternative Flows:**

- **A1 – Share the link instead** (at step 3).
  1. The client clicks **Copy** next to the public link.
  2. The system copies the link to the clipboard and shows "Copied to clipboard."
  3. The client sends the link to customers by any channel. Anyone who opens it gets a full-page chat (UC-009-06). The use case ends.
- **A2 – The agent has a problem** (at step 2): the last answer attempt failed because the client's wallet could not pay, the agent's daily limit was reached, or the platform's daily limit was reached.
  1. Under the header, the system shows "Last delivery issue:" with "Insufficient wallet balance", "Daily answer limit reached" or "Platform limit reached".
  2. The client tops up the wallet (UC-004-02), raises the daily limit (UC-009-03), or waits for the next day (UTC). The issue disappears after the next successful answer. The use case ends.
- **A3 – Project not approved** (at step 1).
  1. The system shows "Delivery not found" and "Delivery is available after project approval."; the API answers `NOT_FOUND`, since there is no hosted agent before approval.
  2. The use case ends.
- **A4 – The builder opens the Delivery tab** (at step 1).
  1. The system shows only the review part of the page (UC-009-08); the hosted agent, its link, usage and conversations are hidden, and the API answers `NOT_FOUND` to the builder.
  2. The use case ends.
- **A5 – Copy fails** (at step 4 or A1, step 2): the browser does not allow access to the clipboard.
  1. The system shows "Copy failed. Select the text and copy it manually."
  2. The client selects and copies the text by hand. The use case resumes at step 5 or A1, step 3.

**Postconditions:**

- **Success:** The client has the link or the widget code. Nothing is changed on the platform.
- **Failure:** Nothing is changed.

**Special Requirements:** The public link has the form `https://<platform>/a/agt_…`; the key has 22 random characters (about 130 bits), so other agents cannot be guessed. The widget is added with exactly one line, `<script src="https://<platform>/widget.js" data-agent="agt_…" async></script>`, and no other change to the website. The link works in every supported browser without signing in.

**Prototype:**

Screenshots of the running app, taken on 28/11/2026 on a local installation with the seed data. The seeded agent's conversations come from earlier local tests with the development AI model, which repeats its only document passage in every answer.

![Step 2 - Delivery page](prototypes/009/uc-009-01-02-delivery-page.png)
*Figure 009-01-1: The hosted agent with its status, usage cards, widget code, public link, latest conversations and review part (basic flow, step 2).*

![Step 4 - Widget code copied](prototypes/009/uc-009-01-04-widget-code-copied.png)
*Figure 009-01-2: The widget code is copied and the page shows Copied to clipboard (basic flow, steps 3 and 4).*

![Step 5 - Widget on the website](prototypes/009/uc-009-06-02-widget-chat.png)
*Figure 009-01-3: The chat button and window on the client's website after pasting the code (basic flow, step 5).*

![A1 - Share the link](prototypes/009/uc-009-01-a1-link-copied.png)
*Figure 009-01-4: The public link is copied and the page shows Copied to clipboard (alternative flow A1).*

![A2 - Out of credit](prototypes/009/uc-009-01-a2-out-of-credit.png)
*Figure 009-01-5: Last delivery issue: Insufficient wallet balance (alternative flow A2).*

![A2 - Daily limit](prototypes/009/uc-009-01-a2-daily-limit.png)
*Figure 009-01-6: Last delivery issue: Daily answer limit reached (alternative flow A2).*

![A4 - Builder view](prototypes/009/uc-009-01-a4-builder-view.png)
*Figure 009-01-7: The builder sees only the review part of the page (alternative flow A4).*

## UC-009-02 Pause or resume hosted agent
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**ID:** UC-009-02

**Actors:** Primary: Client. Secondary: none.

**Description:** The client can stop the hosted agent from answering at any time, for example while they update their business information or if the link leaked, and start it again later. While the agent is paused, nothing is charged.

**Relationships:** None.

**Preconditions:**

1. The client is signed in and is the client of the project.
2. The project is `APPROVED`.

**Basic Flow:**

1. On the **Delivery** page of an active agent, the client clicks **Pause agent**.
2. The system changes the agent's status to `PAUSED`, shows the badge **Paused**, and the button becomes **Resume agent**.
3. From now on, customers who open the link or the widget, and customers already in a conversation, see "This assistant is temporarily unavailable." (UC-009-06, A2 and A8).
4. Later, the client clicks **Resume agent**.
5. The system changes the status back to `ACTIVE` and shows the badge **Live**. Customers can chat again with the same link and widget code.
6. The use case ends.

**Alternative Flows:**

- **A1 – The client does not resume** (at step 4).
  1. The agent stays paused.
  2. The use case ends.
- **A2 – Invalid request** (at step 2 or 5).
  1. The system refuses the change (`VALIDATION_FAILED`) and shows the message; the status is unchanged.
  2. The use case resumes at step 1 or 4.
- **A3 – Duplicate click or network failure** (at step 1 or 4).
  1. The button is disabled while the request runs; sending the same status twice leaves the agent in that status. On a network failure the system shows the error message and the status is unchanged.
  2. The use case resumes at step 1 or 4.
- **A4 – Project not approved** (at step 1).
  1. The system shows the "not found" page (`NOT_FOUND`).
  2. The use case ends.

**Postconditions:**

- **Success:** The hosted agent is `PAUSED` or `ACTIVE` as the client chose. The link and widget code are unchanged.
- **Failure:** The status is unchanged.

**Special Requirements:** A paused agent answers no message and charges nothing. Running out of credit or reaching a daily limit does not change the status; it only makes the agent temporarily unavailable (UC-009-01, A2).

**Prototype:**

Screenshots of the running app, taken on 28/11/2026 on a local installation with the seed data.

![Step 1 - Pause agent](prototypes/009/uc-009-01-02-delivery-page.png)
*Figure 009-02-1: An active agent, marked Live, with the Pause agent button (basic flow, step 1).*

![Step 2 - Agent paused](prototypes/009/uc-009-02-02-agent-paused.png)
*Figure 009-02-2: The agent is Paused and the button becomes Resume agent (basic flow, steps 2 and 4).*

![Step 3 - What customers see](prototypes/009/uc-009-06-a8-paused-during-chat.png)
*Figure 009-02-3: Customers see This assistant is temporarily unavailable (basic flow, step 3).*

## UC-009-03 Change hosted agent settings
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**ID:** UC-009-03

**Actors:** Primary: Client. Secondary: none.

**Description:** The client adapts how the hosted agent greets customers, which websites may show the widget, and how many answers it may give per day, which also caps the daily cost.

**Relationships:** None.

**Preconditions:**

1. The client is signed in and is the client of the project.
2. The project is `APPROVED`.

**Basic Flow:**

1. On the **Delivery** page, the client opens **Deployment settings** under the share card.
2. The system shows the current **Welcome message**, **Daily answer limit** and **Allowed website origins (one per line)**.
3. The client changes the welcome message (1–300 characters).
4. The client adds or removes allowed websites, up to 10, one per line, each written as `https://` followed by the host name and an optional port (for example `https://shop.example.com`). The list restricts only the widget; the public link works everywhere. An empty list means any website may show the widget.
5. The client sets the daily answer limit, from 1 to the platform maximum (`HOSTED_MAX_DAILY_LIMIT`, never above 1,000). A new hosted agent starts at 200, or at the platform maximum when that is lower.
6. The client clicks **Save settings**.
7. The system checks the values, saves them and shows "Settings saved." New customers see the new welcome message; the new limits apply to the next message.
8. The use case ends.

**Alternative Flows:**

- **A1 – Invalid value** (at step 7): the welcome message is empty or longer than 300 characters; a website does not start with `https://`, contains a path or is not a valid host; there are more than 10 websites; or the daily limit is below 1, above 1,000 or above the platform maximum.
  1. The system refuses the change and shows each problem under its field; the server answers `VALIDATION_FAILED` (for a limit above the platform maximum, "Maximum is <n>."). Nothing is saved.
  2. The use case resumes at step 3.
- **A2 – Duplicate click or network failure** (at step 6).
  1. The save button is disabled while the request runs; on a network failure the system shows the error message and keeps the form.
  2. The use case resumes at step 6.
- **A3 – Project not approved** (at step 1).
  1. The system shows the "not found" page (`NOT_FOUND`).
  2. The use case ends.

**Postconditions:**

- **Success:** The new welcome message, allowed websites and daily limit are stored and used by the next customer messages.
- **Failure:** The previous settings are kept.

**Special Requirements:** The allowed-websites check is best effort, because the website origin is reported by the browser script; the daily limits, the per-conversation limit and the rate limits are the real protection against overspending.

**Prototype:**

Screenshots of the running app, taken on 28/11/2026 on a local installation with the seed data.

![Step 2 - Settings](prototypes/009/uc-009-03-02-settings.png)
*Figure 009-03-1: Deployment settings opened with the welcome message, daily answer limit and allowed website origins (basic flow, steps 2 to 6).*

![Step 7 - Settings saved](prototypes/009/uc-009-03-07-settings-saved.png)
*Figure 009-03-2: Settings saved; Answers today now shows the new limit of 400 (basic flow, step 7).*

![A1 - Invalid value](prototypes/009/uc-009-03-a1-invalid-settings.png)
*Figure 009-03-3: A website with http:// and a path, and a limit of 1,500, are refused under their fields (alternative flow A1).*

## UC-009-04 Rotate public key
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**ID:** UC-009-04

**Actors:** Primary: Client. Secondary: none.

**Description:** If the link or the widget code is used where the client does not want it, the client replaces the agent's public key. The old link and widget code stop working at once, and the client shares the new ones.

**Relationships:** None.

**Preconditions:**

1. The client is signed in and is the client of the project.
2. The project is `APPROVED`.

**Basic Flow:**

1. In **Deployment settings** on the **Delivery** page, the client clicks **Rotate share key**. The system asks "Replace the share key?" and warns that the old chat link and embedded widget will stop working; the client clicks **Replace key**.
2. The system creates a new random public key and shows the new link and the new widget code.
3. From this moment, the old link and the old widget code no longer work: customers who use them see that the agent was not found (UC-009-06, A1).
4. The client copies the new link or widget code (UC-009-01, steps 3 to 5) and replaces the old one on their website.
5. The use case ends.

**Alternative Flows:**

- **A1 – Network failure** (at step 2).
  1. The system shows the error message; the old key keeps working.
  2. The use case resumes at step 1.
- **A2 – Duplicate click** (at step 1).
  1. The **Replace key** button is disabled while the request runs. If two requests still arrive, each one replaces the key, and only the last key shown works.
  2. The use case resumes at step 2.
- **A3 – Project not approved** (at step 1).
  1. The system shows the "not found" page (`NOT_FOUND`).
  2. The use case ends.
- **A4 – The client cancels** (at step 1).
  1. The client closes the dialog.
  2. Nothing changes; the old key keeps working. The use case ends.

**Postconditions:**

- **Success:** The hosted agent has a new public key; the old key is unknown to the platform. The status, settings, usage and stored conversations are unchanged.
- **Failure:** The old key is still valid.

**Special Requirements:** The old key must stop working immediately (Vision Document, Section 6.3). The new key has the same format and randomness as the first one.

**Prototype:**

Screenshots of the running app, taken on 28/11/2026 on a local installation with the seed data.

![Step 2 - New public key](prototypes/009/uc-009-04-02-new-public-key.png)
*Figure 009-04-1: After Replace key, the widget code and link use the new key; the old ones stopped working (basic flow, steps 1 to 3).*

![Step 3 - Old link](prototypes/009/uc-009-06-a1-agent-not-found.png)
*Figure 009-04-2: A customer using the old link sees that the assistant was not found (basic flow, step 3).*

## UC-009-05 View visitor conversations and usage
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**ID:** UC-009-05

**Actors:** Primary: Client. Secondary: none.

**Description:** The client follows how the hosted agent is used: how many answers it gave, how much they cost, and what customers asked. The client can list only the conversations where a handoff rule fired, so their staff can follow up with those customers.

**Relationships:** None.

**Preconditions:**

1. The client is signed in and is the client of the project.
2. The project is `APPROVED`.

**Basic Flow:**

1. The client opens the **Delivery** page of the project.
2. The system shows three usage cards: **Answers today** against the daily limit (for example "12 / 200"), **Total answers**, and **Total charged** with the price per answer.
3. The system shows **Latest conversations**, the conversation with the most recent message first, 20 per page. Each row shows how long ago the last message was sent (for example "5 min ago") and a badge, **Handed off** or **Answered**. The API also returns the channel, the website and the number of customer messages of each conversation; the page does not show them.
4. The client clicks the time of one conversation.
5. The system shows its messages in order below the list, each marked **Visitor** or **Agent**. The API also returns the sources and the handoff mark of each answer; the page shows only the text.
6. The use case ends.

**Alternative Flows:**

- **A1 – Only handed-off conversations** (at step 3).
  1. The client ticks **Handed off only**.
  2. The system lists only the conversations where a handoff rule fired, from the first page, and closes any open conversation.
  3. The use case resumes at step 4.
- **A2 – More conversations than one page** (at step 3).
  1. The client moves to the next page; the API accepts at most 100 per page.
  2. The use case resumes at step 3.
- **A3 – No conversations yet** (at step 3).
  1. The system shows "No conversations yet."
  2. The use case ends.
- **A4 – Conversation of another agent** (at step 4): the conversation ID does not belong to this project.
  1. The system shows the "not found" page (`NOT_FOUND`).
  2. The use case ends.
- **A5 – The builder or an administrator tries to read the conversations** (at step 1).
  1. The system refuses access (`NOT_FOUND`). Visitor conversations contain the client's customers' questions, and no listed task of the builder or the administrator needs them.
  2. The use case ends.

**Postconditions:**

- **Success:** The client has seen the usage and conversations. Nothing is changed.
- **Failure:** Nothing is changed.

**Special Requirements:** Customers are anonymous: no name, email or IP address is stored. For live actions, only whether each action succeeded is stored, never the response body. The usage counters are those updated in UC-009-06; "answers today" restarts at 0 each day (UTC).

**Prototype:**

Screenshots of the running app, taken on 28/11/2026 on a local installation with the seed data. Figure 009-05-1 shows the seeded agent's conversations, which come from earlier local tests with the development AI model; that model repeats its only document passage in every answer. Figure 009-05-2 is a conversation with the dental clinic agent approved in UC-008-02.

![Steps 2 and 3 - Usage and conversations](prototypes/009/uc-009-05-02-usage-and-conversations.png)
*Figure 009-05-1: Answers today, total answers and total charged, and the latest conversations with the time of the last message and a Handed off or Answered badge (basic flow, steps 2 and 3).*

![Step 5 - Conversation messages](prototypes/009/uc-009-05-05-conversation-messages.png)
*Figure 009-05-2: One conversation opened below the list, with its Visitor and Agent messages in order (basic flow, steps 4 and 5).*

![A1 - Handed-off conversations](prototypes/009/uc-009-05-a1-handed-off-filter.png)
*Figure 009-05-3: Handed off only lists the conversations that need a follow-up (alternative flow A1).*

![A3 - No conversations yet](prototypes/009/uc-009-05-a3-no-conversations.png)
*Figure 009-05-4: A new agent without conversations: No conversations yet (alternative flow A3).*

## UC-009-06 Chat with hosted agent
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**ID:** UC-009-06

**Actors:** Primary: Customer. Secondary: AI Provider.

**Description:** A customer of the client chats with the approved agent through the public link or the widget on the client's website, without signing in. The agent answers with the same steps as the test chat (skill routing, document search, grounded answer, handoff), but its API actions call the builder-configured HTTPS addresses for real. Each answer is charged to the client's simulated wallet; the customer never pays and never sees why the agent is unavailable.

**Relationships:** Includes UC-004-08 (Check hosted-answer payment) and UC-004-09 (Charge hosted answer).

**Preconditions:**

1. The project is `APPROVED` and its hosted agent exists (UC-008-02).
2. The customer has the public link, or visits a website where the client pasted the widget code (UC-009-01).

**Basic Flow:**

1. The customer opens the public link, or clicks the round chat button that the widget shows in the bottom-right corner of the client's website.
2. The system shows the agent's name, description and welcome message (for example "Hi! Ask me about cakes, hours or delivery."). Inside the widget, the header with the name and description is hidden.
3. If this browser already has a conversation with this agent, the system shows its earlier messages (A4); otherwise it shows only the welcome message.
4. The customer types a question (1–2,000 characters) and sends it. If this browser has no conversation with the agent yet, the system first starts one: it records the channel (link or widget) and, for the widget, the website the widget runs on, and keeps the conversation ID and secret token in the browser's local storage for this agent, so a page reload continues the same conversation. A conversation allows 50 customer messages.
5. The system checks, in this order, that the agent is active, that the website of a widget conversation is still allowed, that the conversation has fewer than 50 customer messages, that the agent's daily limit and the platform's daily limit are not reached, and that the client's wallet can pay one answer (UC-004-08).
6. The system answers the question with the steps of UC-008-01, steps 7 to 11: it routes the question to a skill with the AI Provider, searches the version's documents for the 8 closest passages, and asks the AI Provider for an answer grounded in the configuration, those passages and the last 10 turns of the conversation.
7. The AI Provider returns the answer and the passages it used.
8. The system locks the agent and the conversation and checks again everything that can change while the AI is answering: the public key, the status, the website, the 50-message limit and the two daily limits. It then charges the client's wallet the price of one answer and credits the same amount to the platform (UC-004-09), saves the question and the answer with the number of prompt and completion tokens the answer used, and increases the agent's counters (answers today, total answers, total charged). It clears any earlier problem shown to the client.
9. The system shows the answer with a small "Source: <file name>" note for each document used (one note per file).
10. The customer asks the next question (the use case resumes at step 4) or leaves.
11. The use case ends.

**Alternative Flows:**

- **A1 – Unknown or replaced key** (at step 2, 3 or 4): the key in the link or widget does not exist, for example because the client rotated it (UC-009-04).
  1. The system shows "Assistant not found" and "This chat link does not exist or is no longer available." (`DEPLOYMENT_NOT_FOUND`).
  2. The use case ends.
- **A2 – Agent unavailable when the chat opens** (at step 2): the agent is paused, the client's wallet cannot pay one answer, or a daily limit is reached.
  1. The system shows only the neutral message "This assistant is temporarily unavailable." and disables the input, so no conversation is started. The reason is shown only to the client (UC-009-01, A2).
  2. The use case ends.
- **A3 – Website not allowed** (at step 4): the widget runs on a website that is not in the client's allowed list, and that list is not empty.
  1. The system refuses to start the conversation (`DEPLOYMENT_ORIGIN_NOT_ALLOWED`), shows "This assistant cannot be used on this website." and disables the input. The public link is never restricted by this list.
  2. The use case ends.
- **A4 – Returning customer** (at step 3): the browser already holds a conversation for this agent.
  1. The system shows the earlier messages of that conversation and continues it.
  2. If the stored token is wrong or the conversation no longer exists (`CONVERSATION_NOT_FOUND`), the system forgets it and the next question starts a new conversation. When this happens while a question is being sent, the system starts a new conversation and sends the question again. The use case resumes at step 4.
- **A5 – Empty or too long question** (at step 4).
  1. The send button stays disabled while the input is empty, and the input accepts at most 2,000 characters. A request that still breaks these rules is refused (`VALIDATION_FAILED`); nothing is sent or charged.
  2. The use case resumes at step 4.
- **A6 – Too many requests per minute** (at step 4): more than 10 messages per minute in this conversation, or more than 30 requests per minute from the same IP address to start a conversation or send a message.
  1. The system refuses the request (`RATE_LIMITED`), shows "Too many requests. Please try again later." and keeps the question in the input. Nothing is charged.
  2. The use case resumes at step 4 after a short wait.
- **A7 – 50-message limit reached** (at step 5).
  1. The system refuses the question (`CONVERSATION_MESSAGE_LIMIT`), shows "This conversation reached the 50-message limit." with a **Start a new conversation** button, and keeps the question in the input.
  2. The customer clicks the button; the next question starts a new conversation. The use case resumes at step 4.
- **A8 – The client paused the agent or removed the website during the conversation** (at step 5): the agent is paused, or this is a widget conversation and the client removed its website from a non-empty allowed list (UC-009-03).
  1. The system shows the neutral message "This assistant is temporarily unavailable." (`DEPLOYMENT_UNAVAILABLE`) and disables the input. Nothing is charged or stored.
  2. The use case ends.
- **A9 – The agent's daily limit is reached** (at step 5).
  1. The system shows the same neutral message (`DEPLOYMENT_UNAVAILABLE`) and records the problem "daily limit" for the client.
  2. The use case ends. The agent answers again the next day (UTC), or at once if the client raises the limit (UC-009-03).
- **A10 – The platform's daily limit is reached** (at step 5): the platform answered its maximum number of hosted messages today.
  1. The system shows the same neutral message (`DEPLOYMENT_UNAVAILABLE`) and records the problem "platform limit" for the client.
  2. The use case ends.
- **A11 – The client's wallet cannot pay** (at step 5): the balance is lower than the price of one answer (UC-004-08).
  1. The system shows the same neutral message (`DEPLOYMENT_UNAVAILABLE`), calls no AI and records the problem "out of credit" for the client.
  2. The use case ends. The agent answers again after the client tops up (UC-004-02).
- **A12 – The AI asks to call an API action** (at step 7): instead of an answer, the AI Provider asks for one of the offered actions with parameters.
  1. The system checks that the action is one of the offered actions and that the parameters match its list, as in UC-008-01, A8 and A9.
  2. The system calls the builder-configured HTTPS address with the configured method: parameters go in the query for `GET` and in a JSON body for `POST`.
  3. The system adds the response, cut to 4,000 characters, to the conversation and asks the AI Provider again (step 6). After 2 actions, it asks once more without offering any action.
  4. The use case resumes at step 7.
- **A13 – The action call fails or is blocked** (at A12, step 2): the address is not HTTPS, resolves to a private, loopback or link-local address, answers with a redirect, does not connect within 5 seconds, does not answer within 10 seconds, returns more than 5 MB, or returns an error status.
  1. The system does not raise an error to the customer. It tells the AI Provider that the action is unavailable.
  2. The AI Provider answers without that information (for example, it says it cannot check the order status right now). The use case resumes at step 8.
- **A14 – Not in the documents, no skill matches, or the question tries to change the rules** (at step 6 or 7).
  1. The system behaves as in UC-008-01, A5, A7 and A11: the agent says it does not have the information, answers without a skill, or keeps following its configuration.
  2. The use case resumes at step 8.
- **A15 – A handoff rule applies** (at step 7).
  1. The system replaces the answer with the rule's message, shows the note "Handed off to a person" under it, marks the answer as handed off and marks the conversation as needing a follow-up, so the client finds it with the handed-off filter (UC-009-05, A1).
  2. The use case resumes at step 8; the handed-off answer is charged like any other answer.
- **A16 – AI provider error or timeout** (at step 6 or 7): the provider fails, returns invalid JSON twice, or does not answer within 30 seconds after one retry.
  1. The system shows "The AI service is not available. Please try again." (`AI_PROVIDER_ERROR`) or "The AI service took too long. Please try again." (`AI_PROVIDER_TIMEOUT`) and keeps the question in the input. Nothing is charged, stored or counted.
  2. The use case resumes at step 4.
- **A17 – Something changed while the AI was answering** (at step 8): between step 5 and step 8, the client rotated the key, paused the agent or removed the website from the allowed list; another message of the same conversation reached the 50-message limit; other conversations reached a daily limit; or the client's balance dropped below the price of one answer.
  1. The system discards the answer: nothing is charged, stored or counted. The customer sees the same result as when that check fails at step 5: "Assistant not found" for a rotated key (A1), the 50-message limit for a full conversation (A7), and the neutral message "This assistant is temporarily unavailable." in every other case. For a daily limit or the balance, the problem is recorded for the client.
  2. The use case ends.
- **A18 – Duplicate send** (at step 4).
  1. The send button is disabled while the answer is being prepared, so the question is sent once. Each saved answer is charged exactly once.
  2. The use case resumes at step 5.
- **A19 – Network failure** (at step 2 or 4).
  1. If the agent cannot be loaded, the system shows "Could not load assistant" with a **Try again** button. If a question cannot be sent, the system shows "Could not reach the server. Please check your connection." and keeps the question in the input. Nothing is charged.
  2. The use case resumes at step 2 or step 4.

**Postconditions:**

- **Success:** The question and the answer, with the token counts of the answer, are stored in the conversation without any personal data of the customer. The client's wallet was charged exactly the price of one answer and the platform received the same amount; both movements are in the transaction history. The agent's counters increased by one and the earlier problem, if any, was cleared.
- **Failure:** Nothing is charged, nothing is stored and the counters are unchanged. When the cause is the client's wallet or a limit, the problem is recorded for the client.

**Special Requirements:**

- **Payment:** one answer costs `HOSTED_ANSWER_PRICE_CENTS` (5 cents by default). The builder receives no share of usage charges; the 90/10 split applies only to the release of the held payment on approval (UC-008-02). The final check, the charge, the saved messages and the counters are applied in one transaction after the AI has answered, with the agent and conversation rows locked and one platform-wide lock for the platform's daily limit. No database transaction is open while the AI or an action runs, and no answer is charged twice.
- **Outbound calls:** every live action is checked more strictly than Vision Document Section 6.3 requires: HTTPS only; the host name is resolved and private, loopback and link-local addresses are blocked, with no development setting that relaxes this; the connection goes only to the checked address, which is verified again before the request is sent; no redirect is followed; 5-second connect and 10-second read timeouts; 5 MB response limit. The URL, method and headers always come from the configuration, never from the AI. At most 2 actions per question.
- **Protection of the public page:** the key has about 130 bits of randomness; each conversation has its own 256-bit token, kept in the browser's local storage, of which only a hash is stored on the platform; rate limits of 10 messages per minute per conversation and 30 per minute per IP address; 50 customer messages per conversation; the agent's daily limit and the platform's daily limit. The public page sends no cookies or sign-in header, so it can never act as the client, and it never shows the client's account data, wallet balance or other conversations.
- **Neutral message:** whatever the reason the agent is unavailable (paused, out of credit, daily or platform limit), customers see the same message; the reason is shown only to the client.
- **Performance:** platform processing finishes in under 10 seconds per question, not counting the AI provider's and the external APIs' response time.

**Prototype:**

Figures 009-06-1 to 009-06-10 and 009-06-12 are screenshots of the running app, taken on 27 and 28/11/2026 on a local installation with the seed data. They were taken with the development AI model, which answers with the first document passage it receives and applies a handoff rule only when the question contains a `[handoff:<key>]` marker; this is why that marker is visible in Figure 009-06-12. Figures 009-06-3, 009-06-6, 009-06-7, 009-06-8, 009-06-10 and 009-06-12 use the agent approved in UC-008-02, whose only document is a short clinic FAQ. Figures 009-06-11 and 009-06-13 are from the approved `PublicChat` design board, because the development model cannot produce these states; they were made on a copy of the board, outside the repository, by changing its text or adding blocks with the board's own styles.

![Step 2 - Public link](prototypes/009/uc-009-06-02-public-link.png)
*Figure 009-06-1: The public link opens a full-page chat with the agent's name, description and welcome message (basic flow, steps 1 to 3).*

![Steps 1 to 3 - Widget chat](prototypes/009/uc-009-06-02-widget-chat.png)
*Figure 009-06-2: The widget opened on the client's website; inside the widget the header is hidden and the chat starts with the welcome message (basic flow, steps 1 to 3).*

![Step 9 - Answer with source](prototypes/009/uc-009-06-09-answer-with-source.png)
*Figure 009-06-3: The answer with a Source note for the document used (basic flow, step 9).*

![A1 - Unknown or replaced key](prototypes/009/uc-009-06-a1-agent-not-found.png)
*Figure 009-06-4: Assistant not found (alternative flow A1).*

![A2 - Agent unavailable](prototypes/009/uc-009-06-a2-temporarily-unavailable.png)
*Figure 009-06-5: The neutral message This assistant is temporarily unavailable and a disabled input; the reason is shown only to the client (alternative flow A2; also A9 to A11 and A17).*

![A3 - Website not allowed](prototypes/009/uc-009-06-a3-website-not-allowed.png)
*Figure 009-06-6: The widget on a website that is not in the allowed list: the first question is refused with This assistant cannot be used on this website, and the input is disabled (alternative flow A3).*

![A4 - Returning customer](prototypes/009/uc-009-06-a4-returning-customer.png)
*Figure 009-06-7: After a page reload, the earlier messages of the conversation are shown again (alternative flow A4).*

![A6 - Too many requests](prototypes/009/uc-009-06-a6-rate-limited.png)
*Figure 009-06-8: Too many requests. Please try again later; the question stays in the input (alternative flow A6).*

![A7 - 50-message limit](prototypes/009/uc-009-06-a7-conversation-limit.png)
*Figure 009-06-9: The conversation reached 50 messages; the question stays in the input and the customer can start a new conversation (alternative flow A7).*

![A8 - Paused during the conversation](prototypes/009/uc-009-06-a8-paused-during-chat.png)
*Figure 009-06-10: The client paused the agent during the conversation; the next question gets the neutral message and the input is disabled (alternative flow A8).*

![A13 - Action call fails](prototypes/009/uc-009-06-a13-action-unavailable.png)
*Figure 009-06-11: The order-status action is unavailable, so the agent answers without it (alternative flow A13).*

![A15 - Handoff](prototypes/009/uc-009-06-a15-handoff.png)
*Figure 009-06-12: The handoff message replaces the answer, with the note Handed off to a person (alternative flow A15).*

![A16 - AI provider error](prototypes/009/uc-009-06-a16-ai-error.png)
*Figure 009-06-13: The AI service is not available; nothing is charged (alternative flow A16).*

## UC-009-07 Download agent package
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**ID:** UC-009-07

**Actors:** Primary: Client. Secondary: none.

**Description:** As an option to the hosted agent, the client downloads the approved agent as a ZIP package and runs it on their own computer with their own AI provider key, without any connection to AgentForge.

**Relationships:** None.

**Preconditions:**

1. The client is signed in and is the client of the project.
2. The project is `APPROVED`.

**Basic Flow:**

1. In the header of the **Delivery** page, the client clicks **Download package**.
2. The system builds a ZIP file of the approved version, named after the agent in lowercase words joined by hyphens and the version number (for example `clinic-booking-assistant-v2.zip`), and the browser downloads it. The package is built on request and is not stored on the platform.
3. The ZIP contains `agent.json` (the approved configuration), `knowledge/` (the original documents and a search index), `run_agent.py`, `requirements.txt`, `.env.example` and `README.md`.
4. The client follows `README.md`: installs Python 3.10 or later and the listed packages, copies `.env.example` to `.env` and fills in their own AI provider address, key and model.
5. The client runs `python run_agent.py` and chats with the agent in the terminal, or runs `python run_agent.py --question "…"` to get one answer.
6. The use case ends.

**Alternative Flows:**

- **A1 – Project not approved** (at step 2).
  1. The system refuses the download (`PACKAGE_NOT_AVAILABLE`, "The project is not approved yet."). The Delivery page itself is not shown before approval (UC-009-01, A3).
  2. The use case ends.
- **A2 – The builder tries to download** (at step 1).
  1. The builder's Delivery page has no **Download package** button. A request from the builder is refused (`NOT_FOUND`); the package is for the client only.
  2. The use case ends.
- **A3 – Download fails** (at step 2): network or server error.
  1. The system shows the error message under the tabs.
  2. The use case resumes at step 1.

**Postconditions:**

- **Success:** The client has a self-contained package of the approved version. Nothing is changed on the platform, and the hosted agent keeps working.
- **Failure:** No file is downloaded.

**Special Requirements:** The package never contains the platform's AI key; `.env.example` contains variable names only. The runner answers with the same agent core as the platform, and its live actions follow the same outbound rules (UC-009-06). It needs no connection to AgentForge after download.

**Prototype:**

Screenshots of the running app, taken on 28/11/2026 on a local installation with the seed data.

![Step 1 - Download package](prototypes/009/uc-009-01-02-delivery-page.png)
*Figure 009-07-1: The Download package button on the Delivery page (basic flow, step 1). The download itself and running the package happen outside the platform.*

## UC-009-08 Write review
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**ID:** UC-009-08

**Actors:** Primary: Client, Builder. Secondary: none.

**Description:** After an approved project, the client rates the builder and the builder rates the client, with one to five stars and an optional comment. Reviews give builders feedback and help future clients and builders choose whom to work with.

**Relationships:** None. Reviews are shown in UC-009-09.

**Preconditions:**

1. The user is signed in and is the client or the builder of the project.
2. The project is `APPROVED`.
3. The user has not reviewed this project yet.

**Basic Flow:**

1. On the **Delivery** page, the member sees "How was working with <name>?" and clicks **Write a review**.
2. The member chooses a rating from 1 to 5 stars and may write a comment (up to 1,000 characters).
3. The member clicks **Submit review**.
4. The system saves the review about the other member of the project. The page shows "Your rating: <n>/5" and lists the reviews of the project with the reviewer, the rating and the comment.
5. A client's review of the builder updates the builder's average rating and number of reviews; a builder's review of the client changes no rating. The review appears in the reviews of the reviewed user (UC-009-09).
6. The use case ends.

**Alternative Flows:**

- **A1 – Missing or invalid rating, or comment too long** (at step 3).
  1. **Submit review** stays disabled until a rating is chosen, and the comment box accepts at most 1,000 characters. A request that still breaks these rules is refused (`VALIDATION_FAILED`); nothing is saved.
  2. The use case resumes at step 2.
- **A2 – Already reviewed** (at step 4).
  1. The system refuses the review (`REVIEW_ALREADY_SUBMITTED`) and shows "You already reviewed this project."
  2. The use case ends.
- **A3 – Project not approved** (at step 4).
  1. The Delivery page is not shown before approval (UC-009-01, A3). A request that still arrives is refused (`PACKAGE_NOT_AVAILABLE`, "The project is not approved yet.").
  2. The use case ends.
- **A4 – Duplicate click or network failure** (at step 3).
  1. The button is disabled while the request runs. A second request that still arrives is refused as in A2, so only one review is stored. On a network failure, the system shows the error message and keeps the form.
  2. The use case resumes at step 4 or step 3.

**Postconditions:**

- **Success:** One review by this member about the other member is stored for the project.
- **Failure:** No review is stored.

**Special Requirements:** Each member can review a project once. The contract has no endpoint to edit or delete a review.

**Prototype:**

Screenshots of the running app, taken on 28/11/2026 on a local installation with the seed data. Figure 009-08-3 is from the approved `Delivery` design board, because the page hides the form once the member has reviewed, so the error is reached only by a second request; it was made on a copy of the board, outside the repository, by changing its text.

![Step 2 - Write a review](prototypes/009/uc-009-08-02-write-review.png)
*Figure 009-08-1: The client chooses five stars and writes a comment about the builder (basic flow, steps 1 to 3).*

![Step 4 - Review saved](prototypes/009/uc-009-08-04-review-saved.png)
*Figure 009-08-2: The review is saved: Your rating: 5/5, and the reviews of the project are listed (basic flow, steps 4 and 5).*

![A2 - Already reviewed](prototypes/009/uc-009-08-a2-already-reviewed.png)
*Figure 009-08-3: You already reviewed this project (alternative flow A2).*

## UC-009-09 View reviews
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**ID:** UC-009-09

**Actors:** Primary: User (Client, Builder or Administrator). Secondary: none.

**Description:** Any signed-in user reads the reviews a user has received, for example a client checking a builder before choosing a proposal. Project members can also read the reviews written in their project.

**Relationships:** None. The builder profile page is UC-002-10.

**Preconditions:**

1. The user is signed in.

**Basic Flow:**

1. The user opens a builder's public profile (for example from a proposal).
2. The system shows the profile (UC-002-10) with the average rating ("Rated <n> by clients") and number of reviews, and the reviews received, newest first, each with the reviewer, the stars, the comment and the date, 10 per page on the profile (the API returns 20 per page by default).
3. The user reads the reviews.
4. The use case ends.

**Alternative Flows:**

- **A1 – More reviews than one page** (at step 2).
  1. The user moves to the next page (at most 100 per page).
  2. The use case resumes at step 2.
- **A2 – No reviews yet** (at step 2).
  1. The system shows the profile with "No reviews yet".
  2. The use case ends.
- **A3 – Unknown user** (at step 1).
  1. The system shows the "not found" page (`NOT_FOUND`).
  2. The use case ends.
- **A4 – Reviews of one project** (at step 1): a member or an administrator opens the reviews of a project.
  1. The system lists the reviews written in that project (by the client and by the builder), newest first. Members see them in the review part of the Delivery page (UC-009-08).
  2. The use case ends. A user who is not a member and not an administrator sees the "not found" page (`NOT_FOUND`).

**Postconditions:**

- **Success:** The user has read the reviews. Nothing is changed.
- **Failure:** Nothing is changed.

**Special Requirements:** Reviews of a user are public to every signed-in user; reviews of a project are visible to its members and to administrators.

**Prototype:**

Screenshots of the running app, taken on 28/11/2026 on a local installation with the seed data.

![Step 2 - Builder reviews](prototypes/009/uc-009-09-02-builder-reviews.png)
*Figure 009-09-1: The builder's profile with the average rating (5.0, 1 review) and the reviews received, newest first (basic flow, step 2).*

![A2 - No reviews yet](prototypes/009/uc-009-09-a2-no-reviews.png)
*Figure 009-09-2: An approved builder without reviews: No reviews yet (alternative flow A2).*

## UC-009-10 Update approved agent
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

**Status:** Planned. This use case was added in PA5 after feedback on PA4 and is not implemented in the PA5 application; the code was frozen on 17/12/2026.

**ID:** UC-009-10

**Actors:** Primary: Client. Secondary: Builder.

**Description:** After approval, the client's business changes: new prices, new opening hours, a new question customers keep asking. The client asks the builder of the project for an update at no extra cost. The builder changes the agent and submits a new version, and the client tests it and approves it. Until then, the hosted agent keeps answering customers with the previous approved version, so the update never interrupts the public link or the widget.

**Relationships:** The builder's part uses UC-006-02 (Configure instructions and sample answers) and UC-006-09 (Submit agent version); the client's test uses UC-008-01 (Test agent in chat). No escrow is held and no payment is released.

**Preconditions:**

1. The client is signed in and is the client of the project.
2. The project is `APPROVED` and has a hosted agent.
3. The project has no update in progress.

**Basic Flow:**

1. On the project's **Delivery** page, the client clicks **Request an update**.
2. The system asks what should change. The client writes it (1–2,000 characters) and confirms.
3. The system opens an update on the project, saves the request as a project note and shows "Update requested. The current version stays live until you approve the new one."
4. The builder opens the agent editor. The draft starts from the approved version, and the builder can edit it and its documents (UC-006-02).
5. The builder submits the new version (UC-006-09). The system gives it the next version number and opens test chat for it.
6. The client tests the new version in test chat (UC-008-01). Customers still chat with the previous approved version (UC-009-06).
7. The client clicks **Approve update** and confirms. The confirmation states that no payment is made.
8. The system marks the new version as approved, switches the hosted agent to it and closes the update. The public link, the widget code and the usage counters stay the same.
9. The system shows "Update approved. Your customers now chat with version N." The use case ends.

**Alternative Flows:**

- **A1 – The client cancels the request** (at step 2, or before the builder submits at step 5).
  1. The client closes the dialog or clicks **Cancel update**. The system closes the update and keeps the draft for later. The hosted agent is unchanged.
  2. The use case ends.
- **A2 – The new version is not good enough** (at step 7).
  1. The client writes what should still change and sends it back, as in UC-008-03. The update returns to the builder.
  2. The use case resumes at step 4.
- **A3 – The client keeps the current version** (at step 7).
  1. The client clicks **Keep current version**. The system closes the update. The submitted version stays in the history but is never served.
  2. The use case ends.
- **A4 – An update is already in progress** (at step 1).
  1. The system shows the open update instead of the **Request an update** button. A second request is refused (`PROJECT_INVALID_STATE`).
  2. The use case ends.
- **A5 – The builder opens the Delivery page** (at step 1).
  1. The system does not show the update controls; the builder sees only the review panel, as today. An update request from the builder is refused (`FORBIDDEN`).
  2. The use case ends.
- **A6 – Duplicate click on Approve update** (at step 7).
  1. The button is disabled while the request runs. A second request finds no open update and is refused, so the hosted agent switches once.
  2. The use case resumes at step 9.

**Postconditions:**

- **Success:** The new version is `APPROVED` and the hosted agent serves it; the previous version stays in the history; the request and any feedback are project notes; no wallet changed.
- **Failure:** The hosted agent still serves the previous approved version and no wallet changed.

**Special Requirements:** An update is free: no escrow, no release and no platform fee. Approved version configurations never change; an update always creates a new version. The switch of the hosted agent and the version status change happen in one transaction, so a customer is answered by exactly one approved version at any time. The downloaded package (UC-009-07) contains the version the hosted agent serves. Reviews (UC-009-08) are not reopened by an update.

**Prototype:** None. The use case is planned and has no screen in the PA5 application.

## Traceability
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn

| Use case | API surface | State contract | Events | Automated tests (under `src/`) |
|---|---|---|---|---|
| UC-009-01 | `GET /projects/{projectId}/deployment` | Project `APPROVED`; deployment `ACTIVE` or `PAUSED`; `lastIssue` | Deployment created on `ProjectApproved` | `backend/tests/modules/delivery/test_deployment_api.py`, `test_project_approved.py`; `frontend/tests/modules/delivery/DeliveryPage.test.tsx` |
| UC-009-02 | `PATCH /projects/{projectId}/deployment` (`status`) | Deployment `ACTIVE` ↔ `PAUSED` | None | `backend/tests/modules/delivery/test_deployment_api.py`; `frontend/tests/modules/delivery/DeliveryPage.test.tsx` |
| UC-009-03 | `PATCH /projects/{projectId}/deployment` (`welcomeMessage`, `allowedOrigins`, `dailyMessageLimit`) | None | None | `backend/tests/modules/delivery/test_deployment_api.py`; `frontend/tests/modules/delivery/DeliveryPage.test.tsx` |
| UC-009-04 | `POST /projects/{projectId}/deployment/rotate-key` | Status unchanged; new public key | None | `backend/tests/modules/delivery/test_deployment_api.py`, `test_public_agent_api.py`; `frontend/tests/modules/delivery/DeliveryPage.test.tsx` |
| UC-009-05 | `GET /projects/{projectId}/deployment`, `GET /projects/{projectId}/deployment/conversations`, `GET /projects/{projectId}/deployment/conversations/{conversationId}/messages` | None | None | `backend/tests/modules/delivery/test_conversations_api.py`; `frontend/tests/modules/delivery/DeliveryPage.test.tsx` |
| UC-009-06 | `GET /public/agents/{publicKey}`, `POST /public/agents/{publicKey}/conversations`, `GET`/`POST /public/agents/{publicKey}/conversations/{conversationId}/messages`; `AgentRuntime.answer(mode="LIVE")`; `UsageService.can_pay`, `charge_answer` | Deployment `ACTIVE`; `lastIssue` `OUT_OF_CREDIT`, `DAILY_LIMIT`, `GLOBAL_LIMIT` | None | `backend/tests/modules/delivery/test_public_agent_api.py`, `test_visitor_messages_api.py`, `test_charge_concurrency.py`, `backend/tests/shared/test_net.py`; `frontend/tests/modules/delivery/PublicChatPage.test.tsx`, `frontend/tests/widget/widget.test.ts` |
| UC-009-07 | `GET /projects/{projectId}/package` | Project `APPROVED` | None | `backend/tests/modules/delivery/test_package.py` |
| UC-009-08 | `POST /projects/{projectId}/reviews` | Project `APPROVED` | None | `backend/tests/modules/delivery/test_reviews_api.py`; `frontend/tests/modules/delivery/DeliveryPage.test.tsx` |
| UC-009-09 | `GET /users/{userId}/reviews`, `GET /projects/{projectId}/reviews` | None | None | `backend/tests/modules/delivery/test_reviews_api.py` |
| UC-009-10 (planned) | None yet; would add update request, approval and cancellation endpoints under `/projects/{projectId}/deployment` | Project stays `APPROVED`; new version `SUBMITTED` → `APPROVED`; deployment serves the latest approved version (planned, [state-machines.md](../../analysis-and-design/state-machines.md) Section 9) | None | None; not implemented |
