# Agent Configuration Use Cases

**Course:** CS300 - CSC13002 - Introduction to Software Engineering
**Project Assignment:** PA3-2026

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 10/11/2026 | Nguyễn Minh Quân | docs: write use cases for 006, 008 and 009 (AF-65) |
| 1.1 | 10/11/2026 | Nguyễn Văn Toàn | docs: list AGENT_DOCUMENT_NOT_READY for saving a skill to the library (AF-65) |
| 1.2 | 11/11/2026 | Nguyễn Minh Quân | docs: add prototypes for use cases 006, 008 and 009 (AF-67) |

## Scope
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

This file covers functional group `006`, no-code agent configuration. After a client selects a builder, the builder configures the client's agent through forms. The builder starts from a template, writes instructions and sample answers, adds handoff rules and API actions with mock responses, splits the agent into skills, and reuses skills through a personal library. Both members of the project upload the documents the agent searches. The builder then submits the draft as a numbered version that never changes. The administrator curates the templates. The actors are the Builder, the Client (for documents and for reading versions) and the Administrator. The use-case diagram is in [use-case-model.md](use-case-model.md).

The agent configuration is a declarative JSON document. The platform validates it against a fixed schema and never runs code written by a builder. Three rules apply to every use case below and are not repeated in each one. A user whose session has expired continues through UC-002-03. A user who is blocked during the use case is signed out and sees the blocked message (`USER_BLOCKED`). A user who is not a member of the project sees the "not found" page (`NOT_FOUND`), because the platform does not reveal that the project exists.

## UC-006-01 Start agent from template
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**ID:** UC-006-01

**Actors:** Primary: Builder. Secondary: none.

**Description:** The builder opens the agent of a new project for the first time and fills the empty draft from one of the active templates, or chooses to start from scratch. A template gives the builder ready-made instructions, sample answers, handoff rules, actions and skills that they can then adapt, so a common kind of agent is configured faster.

**Relationships:** None. The templates are maintained by the administrator in UC-006-10.

**Preconditions:**

1. The builder is signed in, approved, and is the builder of the project.
2. The project is `IN_PROGRESS` or `REVISION_REQUESTED`.
3. The agent draft is still blank: no template was used and no change was saved.

**Basic Flow:**

1. The builder opens the project and chooses the **Agent** tab.
2. The system opens the agent editor. The first time the agent is opened, the system creates an empty draft named "Untitled agent". Because the draft is blank, the system shows the **Start from a template** section, with the name and description of every active template and a **Use this template** button on each.
3. The builder reads the templates and clicks **Use this template** on one of them.
4. The system replaces the draft with a copy of the template's configuration, records which template was used, shows "Template loaded", and fills the editor sections (General, Instructions, Sample answers, Hand off to a person, Actions, Skills) with the template's content.
5. The builder continues with UC-006-02 to adapt the content to the client's business.
6. The use case ends.

**Alternative Flows:**

- **A1 – Start from scratch** (at step 3): the builder does not want a template.
  1. The builder clicks **Start from scratch**.
  2. The system hides the template section and shows the empty editor sections.
  3. The use case ends; the builder continues with UC-006-02.
- **A2 – No active template** (at step 2): the administrator has deactivated every template.
  1. The system shows the template section without any template card.
  2. The use case continues at A1.
- **A3 – Template no longer available** (at step 4): the administrator deactivated the chosen template after the list was shown.
  1. The system refuses the template (`NOT_FOUND`) and shows the message in the editor's error panel. The draft is not changed.
  2. The use case resumes at step 2 with the current list of active templates.
- **A4 – Project not editable** (at step 4): the project is no longer `IN_PROGRESS` or `REVISION_REQUESTED` (for example, a version was submitted from another tab, or the project is `DISPUTED`).
  1. The system refuses the change (`PROJECT_INVALID_STATE`) and shows "The agent can be changed only while the project is in progress or a revision was requested." The draft is not changed.
  2. The use case ends.
- **A5 – The client opens the Agent tab** (at step 1): the user is the client of the project.
  1. The system shows only the read-only list of submitted versions, without the draft or the template section (see UC-006-09, A7).
  2. The use case ends.
- **A6 – The agent cannot be loaded** (at step 2): the network or the server fails.
  1. The system shows "We could not load the agent" with the error message.
  2. The builder reloads the page and the use case resumes at step 2, or the use case ends.
- **A7 – Duplicate click** (at step 3): the builder clicks a template button again while the first request is running.
  1. The system disables the buttons while the request runs, so the template is applied once.
  2. The use case resumes at step 4.

**Postconditions:**

- **Success:** The draft holds a copy of the template's configuration and the agent remembers the template it came from. Later edits or deactivation of the template do not change this draft.
- **Failure:** The draft is unchanged.

**Special Requirements:** Builders see only active templates; administrators see all of them. A template never references documents, because documents belong to one project. The template list is available only to approved builders and administrators (`FORBIDDEN` for other users).

**Prototype:**

Screens captured from the running application with the seed data and a test project.

![Step 2 - Start from a template](prototypes/006/uc-006-01-02-choose-template.png)
*Figure 006-01-1: The blank agent of a new project shows the active templates and Start from scratch (basic flow, step 2).*

![Step 4 - Template loaded](prototypes/006/uc-006-01-04-template-loaded.png)
*Figure 006-01-2: After Use this template, the draft is filled from Customer Support Agent and the toast says Template loaded (basic flow, step 4).*

![A1 - Start from scratch](prototypes/006/uc-006-01-a1-start-from-scratch.png)
*Figure 006-01-3: Start from scratch hides the templates and shows the empty sections (alternative flow A1).*

![A5 - Client view](prototypes/006/uc-006-09-a7-client-versions.png)
*Figure 006-01-4: The client opening the Agent tab sees only submitted versions, never the draft (alternative flow A5).*

## UC-006-02 Configure instructions and sample answers
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**ID:** UC-006-02

**Actors:** Primary: Builder. Secondary: none.

**Description:** The builder describes what the agent is and how it should behave: its name, a short description, its instructions and example question–answer pairs. The builder can save an incomplete draft at any time and come back later; the client does not see the draft until a version is submitted.

**Relationships:** None. The same save step is used by UC-006-04, UC-006-05 and UC-006-06.

**Preconditions:**

1. The builder is signed in and is the builder of the project.
2. The project is `IN_PROGRESS` or `REVISION_REQUESTED`.

**Basic Flow:**

1. The builder opens the **Agent** tab of the project.
2. The system shows the agent editor with the current draft, a section menu, the **Ready to submit** panel (Instructions written, Sample answers added, All documents ready) and the list of versions already sent.
3. The builder enters the agent's **Name** (1–80 characters), **Description** (up to 500 characters) and **Agent instructions** (up to 8,000 characters).
4. The builder clicks **Add sample** and enters a question and its answer (each up to 1,000 characters). The builder repeats this for up to 20 pairs and can edit or remove any pair.
5. The builder clicks **Save draft**.
6. The system checks the form, saves the draft, shows "Draft saved" and updates the **Ready to submit** panel.
7. The use case ends.

**Alternative Flows:**

- **A1 – Invalid field in the form** (at step 5): a field is empty where a value is required, too long, or a limit is exceeded (for example, a 21st sample answer).
  1. The system shows the message under the field and does not send the draft.
  2. The use case resumes at step 3.
- **A2 – The server rejects the configuration** (at step 6): the draft does not match the configuration schema.
  1. The system refuses the draft (`AGENT_CONFIG_INVALID`) and shows each problem under its field, using the field path returned by the server, and lists the other problems under **Fix this to continue**. Nothing is saved.
  2. The use case resumes at step 3.
- **A3 – Project not editable** (at step 6): the project is `SUBMITTED`, `APPROVED`, `CANCELLED` or `DISPUTED`.
  1. The system refuses the draft (`PROJECT_INVALID_STATE`) and shows the message. The previous draft is kept.
  2. The use case ends.
- **A4 – Leaving with unsaved changes** (at any step after step 3): the builder clicks a link to another page before saving.
  1. The system asks "Leave without saving?" ("Your changes to the agent are not saved yet.").
  2. If the builder clicks **Stay and save**, the use case resumes at step 5. If the builder clicks **Leave page**, the changes are discarded and the use case ends. Closing the browser tab shows the browser's own warning.
- **A5 – Server or network failure** (at step 6).
  1. The system shows the error message; the edits stay in the form.
  2. The use case resumes at step 5.
- **A6 – Duplicate click** (at step 5).
  1. The system disables **Save draft** and **Submit version** while the request runs, so the draft is saved once.
  2. The use case resumes at step 6.
- **A7 – The client opens the Agent tab** (at step 1).
  1. The system shows the read-only list of submitted versions; the client cannot see or change the draft.
  2. The use case ends.

**Postconditions:**

- **Success:** The draft is saved and can be reopened later. No version is created and the project status does not change.
- **Failure:** The previously saved draft is unchanged.

**Special Requirements:** A draft may be incomplete (for example, without instructions) but must match the schema. Empty instructions are refused only when a version is submitted (UC-006-09). Every limit is checked again on the server; the form checks are only a convenience. Builder content is stored as data and is never executed.

**Prototype:**

Screens captured from the running application with the seed data and a test project.

![Step 3 - General and instructions](prototypes/006/uc-006-02-03-general-and-instructions.png)
*Figure 006-02-1: The builder fills in the name, description and instructions; counters show the limits (basic flow, step 3).*

![Step 4 - Sample answers](prototypes/006/uc-006-02-04-sample-answers.png)
*Figure 006-02-2: Two question–answer pairs added with Add sample answer (basic flow, step 4).*

![Step 6 - Draft saved](prototypes/006/uc-006-02-06-draft-saved.png)
*Figure 006-02-3: Save draft stores the draft, shows Draft saved and updates the Ready to submit panel (basic flow, step 6).*

![A1 - Invalid field](prototypes/006/uc-006-02-a1-field-error.png)
*Figure 006-02-4: An empty name is shown under the field and the draft is not sent (alternative flow A1).*

![A4 - Leave without saving](prototypes/006/uc-006-02-a4-leave-without-saving.png)
*Figure 006-02-5: Leaving with unsaved changes asks Leave without saving? (alternative flow A4).*

## UC-006-03 Upload documents
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**ID:** UC-006-03

**Actors:** Primary: Builder. Secondary: none.

**Description:** The builder uploads the documents the agent will search to answer questions, such as a price list or an FAQ. The platform reads each file in the background and makes its text searchable by meaning, in Vietnamese and in English. The client of the project can follow the same steps to upload their own documents and remove them.

**Relationships:** None. Ready documents are attached to the agent or to a skill in UC-006-02 and UC-006-06.

**Preconditions:**

1. The user is signed in and is the builder (or the client) of the project.
2. The project is not `APPROVED` or `CANCELLED`.

**Basic Flow:**

1. The builder opens the **Documents** tab of the project.
2. The system shows a drop area ("PDF, DOCX, TXT or MD · up to 10 MB each, 20 per project"), the count of files used ("N of 20 files") and the list of documents with their name, size, uploader and status.
3. The builder drops one or more files on the drop area, or clicks **Choose files** and selects them.
4. The system checks each file's type and size, uploads it, shows "Document uploaded" and adds it to the list with the status **Reading**.
5. The system extracts the text of each file, splits it into short passages and indexes them for search, in the background. While any document is still being read, the page asks the server for the latest status every few seconds.
6. The system changes the document's status to **Ready**.
7. The builder can now select the document under **Documents the agent searches** in the agent editor, or under a skill's documents.
8. The use case ends.

**Alternative Flows:**

- **A1 – Unsupported file type** (at step 4): the file is not PDF, DOCX, TXT or MD.
  1. The system does not add the file and lists it under **Some files were not added** with "Only PDF, DOCX, TXT and MD files are allowed." (`UNSUPPORTED_FILE_TYPE`). The other files continue.
  2. The use case resumes at step 3.
- **A2 – File too large** (at step 4): the file is larger than 10 MB.
  1. The system does not add the file and shows "The file is larger than 10 MB." (`FILE_TOO_LARGE`).
  2. The use case resumes at step 3.
- **A3 – Document limit reached** (at step 4): the project already has 20 documents. Removed documents do not count.
  1. The system refuses the file (`AGENT_DOCUMENT_LIMIT`) and shows "The project already has 20 documents."
  2. The builder removes a document (A6) and the use case resumes at step 3, or the use case ends.
- **A4 – Unreadable file** (at step 6): the text cannot be extracted (for example, a broken PDF or an empty file) or the indexing fails.
  1. The system changes the status to **Failed**. A failed document cannot be retried; it can only be removed and uploaded again.
  2. The builder removes it (A6) and the use case resumes at step 3.
- **A5 – Project closed** (at step 4 or A6): the project is `APPROVED` or `CANCELLED`.
  1. The system refuses the change (`PROJECT_INVALID_STATE`) and shows "Documents cannot be changed after the project is approved or cancelled."
  2. The use case ends.
- **A6 – Remove a document** (after step 2).
  1. The builder clicks the remove button of a document.
  2. The system asks "Remove <file name>?" and explains that the agent draft stops using it while submitted versions keep their copy.
  3. The builder clicks **Remove document** (or **Keep document** to cancel).
  4. The system removes the document from the list and from the draft (agent and skills), and shows "<file name> removed". Versions that were already submitted keep the file.
  5. The use case resumes at step 2.
- **A7 – The client removes a document they did not upload** (at A6, step 4).
  1. The system refuses the removal (`NOT_FOUND`) and the document stays. The client can remove only their own uploads; the builder can remove any project document.
  2. The use case resumes at step 2.
- **A8 – The server restarts while documents are being read** (at step 5).
  1. After the restart, the system resumes reading every document that is still **Reading**. A document is never read twice at the same time.
  2. The use case resumes at step 6.
- **A9 – Upload fails because of the network or the server** (at step 4).
  1. The system shows the error message; the file is not added.
  2. The use case resumes at step 3.
- **A10 – The list cannot be loaded** (at step 2).
  1. The system shows "We could not load the documents".
  2. The builder reloads the page and the use case resumes at step 2, or the use case ends.

**Postconditions:**

- **Success:** The document is stored with the status `READY`, its passages are searchable by meaning, and it can be attached to the agent or a skill.
- **Failure:** The file is not stored, or it is stored with the status `FAILED` and cannot be used by the agent.

**Special Requirements:** At most 10 MB per file and 20 documents per project. The file name is cleaned before it is stored, and the storage path is never shown to users. Reading and indexing run in the background, so the upload request returns at once. Passages are about 400 characters long with 80 characters of overlap. The search vectors are computed on the platform, so the documents are not sent to the AI provider for indexing. A removed document is hidden but kept, so submitted versions still work.

**Prototype:**

Screens captured from the running application with the seed data and a test project.

![Step 2 - Documents page](prototypes/006/uc-006-03-02-documents-page.png)
*Figure 006-03-1: The documents page with the drop area and the file count (basic flow, step 2).*

![Step 4 - Reading](prototypes/006/uc-006-03-04-document-reading.png)
*Figure 006-03-2: Three files uploaded; each one is Reading while the text is extracted and indexed (basic flow, steps 4 and 5).*

![Step 6 - Ready](prototypes/006/uc-006-03-06-documents-ready.png)
*Figure 006-03-3: All three documents are Ready to be searched (basic flow, step 6).*

![A1 - Unsupported file type](prototypes/006/uc-006-03-a1-unsupported-type.png)
*Figure 006-03-4: A CSV file is listed under Some files were not added (alternative flow A1).*

![A2 - File too large](prototypes/006/uc-006-03-a2-file-too-large.png)
*Figure 006-03-5: A file over 10 MB is refused (alternative flow A2).*

![A3 - Document limit](prototypes/006/uc-006-03-a3-document-limit.png)
*Figure 006-03-6: With 20 documents, one more is refused: The project already has 20 documents (alternative flow A3).*

![A4 - Unreadable file](prototypes/006/uc-006-03-a4-document-failed.png)
*Figure 006-03-7: A broken PDF ends as Failed and can only be removed (alternative flow A4).*

![A6 - Remove a document](prototypes/006/uc-006-03-a6-remove-document.png)
*Figure 006-03-8: Removing a document asks for confirmation; submitted versions keep their copy (alternative flow A6).*

## UC-006-04 Configure handoff rules
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**ID:** UC-006-04

**Actors:** Primary: Builder. Secondary: none.

**Description:** The builder defines when a person should take over from the agent, for example when a customer asks for medical advice or is upset. Each rule has a condition and the message the agent shows instead of an answer, so the client's staff can follow up.

**Relationships:** None. The rules are applied in UC-008-01 and UC-009-06.

**Preconditions:**

1. The builder is signed in and is the builder of the project.
2. The project is `IN_PROGRESS` or `REVISION_REQUESTED`.

**Basic Flow:**

1. The builder opens the agent editor and goes to the **Hand off to a person** section.
2. The system shows the existing rules and an add button.
3. The builder adds a rule and enters its **Key** (lower-case words joined by hyphens, up to 40 characters, unique in the agent), its **Condition** (1–500 characters, for example "The customer wants a custom cake over $50") and its **Message** (1–500 characters, for example "I'll pass you to Lan to confirm the design.").
4. The builder repeats step 3 for up to 10 rules and can edit or remove any rule.
5. The builder clicks **Save draft**.
6. The system checks the rules, saves the draft and shows "Draft saved".
7. The use case ends.

**Alternative Flows:**

- **A1 – Invalid rule in the form** (at step 5): a field is empty or too long, the key is not lower-case kebab case, two rules share a key, or there are more than 10 rules.
  1. The system shows the message under the field and does not send the draft.
  2. The use case resumes at step 3.
- **A2 – The server rejects the rules** (at step 6).
  1. The system refuses the draft (`AGENT_CONFIG_INVALID`) and shows each problem under its field. Nothing is saved.
  2. The use case resumes at step 3.
- **A3 – Project not editable** (at step 6).
  1. The system refuses the draft (`PROJECT_INVALID_STATE`) and shows the message.
  2. The use case ends.
- **A4 – Unsaved changes, network failure or duplicate click** (at step 5 or 6).
  1. The system behaves as in UC-006-02, A4 to A6.
  2. The use case resumes at step 5 or ends, as described there.

**Postconditions:**

- **Success:** The draft contains the handoff rules.
- **Failure:** The previously saved draft is unchanged.

**Special Requirements:** When the agent answers, the AI only sees each rule's key and condition. If the AI names a rule, the platform replaces the answer with the rule's message and marks the answer as handed off; an unknown rule name is ignored. At most 10 rules per agent.

**Prototype:**

Screens captured from the running application with the seed data and a test project.

![Step 3 - Handoff rules](prototypes/006/uc-006-04-03-handoff-rules.png)
*Figure 006-04-1: A second handoff rule with key, condition (When) and message (basic flow, step 3).*

![A1 - Duplicate key](prototypes/006/uc-006-04-a1-duplicate-key.png)
*Figure 006-04-2: Two rules with the same key: Another handoff rule already uses this key (alternative flow A1).*

## UC-006-05 Configure API actions with mock responses
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**ID:** UC-006-05

**Actors:** Primary: Builder. Secondary: none.

**Description:** The builder lets the agent look up live information from the client's business systems, such as free appointment slots or an order status, without writing code. Each action is described by a form: when to use it, an HTTPS address, the method, the parameters, and a mock response that the test chat returns instead of calling the address.

**Relationships:** None. The actions are used in UC-008-01 (mock response) and UC-009-06 (real call).

**Preconditions:**

1. The builder is signed in and is the builder of the project.
2. The project is `IN_PROGRESS` or `REVISION_REQUESTED`.

**Basic Flow:**

1. The builder opens the agent editor and goes to the **Actions** section (or to the actions of a skill, UC-006-06).
2. The system shows the existing actions and an **Add action** button.
3. The builder clicks **Add action** and enters the **Key** (lower-case kebab case, up to 40 characters, unique), the **Name** (1–80 characters), **When to use** (1–500 characters), the **Method** (`GET` or `POST`) and the **URL** (must start with `https://`, up to 500 characters).
4. The builder adds up to 10 **Parameters**, each with a name (letters, digits and underscores, not starting with a digit, up to 40 characters), a type (`string`, `number` or `boolean`), a description (up to 300 characters) and whether it is required.
5. The builder types the **Mock response**, a JSON value of up to 20 KB.
6. The system shows, under the field, that the test chat returns this JSON instead of calling the URL (at most 20 KB).
7. The builder clicks **Save draft**.
8. The system checks the action, saves the draft and shows "Draft saved".
9. The use case ends.

**Alternative Flows:**

- **A1 – Mock response is not valid JSON** (at step 7).
  1. The system shows "Enter valid JSON" under the **Mock response** field and does not send the draft.
  2. The use case resumes at step 5.
- **A2 – Invalid field in the form** (at step 7): the URL does not start with `https://`, a parameter name is invalid, two actions or two parameters share a key or name, or a limit is exceeded (more than 10 actions for the agent or for one skill, more than 10 parameters).
  1. The system shows the message under the field and does not send the draft.
  2. The use case resumes at step 3.
- **A3 – The server rejects the action** (at step 8): for example, the mock response is larger than 20 KB or the URL has no host.
  1. The system refuses the draft (`AGENT_CONFIG_INVALID`) and shows each problem under its field. Nothing is saved.
  2. The use case resumes at step 3.
- **A4 – Remove an action or a parameter** (after step 2).
  1. The builder clicks the remove button of the action or parameter.
  2. The system removes it from the form.
  3. The use case resumes at step 7.
- **A5 – Project not editable** (at step 8).
  1. The system refuses the draft (`PROJECT_INVALID_STATE`) and shows the message.
  2. The use case ends.
- **A6 – Unsaved changes, network failure or duplicate click** (at step 7 or 8).
  1. The system behaves as in UC-006-02, A4 to A6.
  2. The use case resumes at step 7 or ends, as described there.

**Postconditions:**

- **Success:** The draft contains the actions with their mock responses.
- **Failure:** The previously saved draft is unchanged.

**Special Requirements:** The platform never runs builder code; an action is only data. The AI sees each action's key, description and parameters, never its URL or mock response, and it can only choose among the offered actions; the URL, method and headers always come from the configuration. At most 2 actions are used per question. In the test chat, the mock response is returned and no HTTP request is sent. Hosted agents call the real URL with the outbound rules of the Vision Document, Section 6.3: HTTPS only, private and local addresses blocked on every redirect, at most 2 redirects, a 5-second connect and 10-second read timeout, and a 5 MB response limit.

**Prototype:**

Screens captured from the running application with the seed data and a test project.

![Steps 3 to 6 - API action](prototypes/006/uc-006-05-06-action-valid-json.png)
*Figure 006-05-1: An action with key, name, when to use, method, HTTPS URL, one parameter and a mock response (basic flow, steps 3 to 6).*

![A1 - Invalid JSON](prototypes/006/uc-006-05-a1-invalid-json.png)
*Figure 006-05-2: A mock response that is not valid JSON is refused under the field (alternative flow A1).*

![A2 - URL not HTTPS](prototypes/006/uc-006-05-a2-http-url.png)
*Figure 006-05-3: An http:// URL is refused under the field (alternative flow A2).*

![A3 - Mock response too large](prototypes/006/uc-006-05-a3-mock-too-large.png)
*Figure 006-05-4: A mock response over 20 KB is refused: The mock response must be at most 20 KB (alternative flow A3).*

## UC-006-06 Manage skills
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**ID:** UC-006-06

**Actors:** Primary: Builder. Secondary: none.

**Description:** The builder splits the agent into skills, one for each kind of task (for example "Billing questions" or "Cake orders"). Each skill has a "when to use" description and its own instructions, documents and actions, which are used only when a question matches the skill. This keeps each answer focused and lets the builder reuse a skill in other projects.

**Relationships:** None. A skill can be saved to the library in UC-006-07 and imported in UC-006-08.

**Preconditions:**

1. The builder is signed in and is the builder of the project.
2. The project is `IN_PROGRESS` or `REVISION_REQUESTED`.

**Basic Flow:**

1. The builder opens the agent editor and goes to the **Skills** section.
2. The system shows the existing skills, an add button and **Import from library**.
3. The builder adds a skill and enters its **Key** (lower-case kebab case, up to 40 characters, unique), **Name** (1–80 characters), **When to use** (1–500 characters) and **Skill instructions** (up to 8,000 characters).
4. The builder selects the **Skill documents** among the project's ready documents (UC-006-03).
5. The builder adds the **Skill API actions** as in UC-006-05, steps 3 to 6.
6. The builder repeats steps 3 to 5 for up to 10 skills and can edit or remove any skill.
7. The builder clicks **Save draft**.
8. The system checks the skills, saves the draft and shows "Draft saved".
9. The use case ends.

**Alternative Flows:**

- **A1 – Invalid field in the form** (at step 7): a required field is empty or too long, two skills share a key, or there are more than 10 skills.
  1. The system shows the message under the field and does not send the draft.
  2. The use case resumes at step 3.
- **A2 – The server rejects the skills** (at step 8): for example, a skill points to a document that was removed or belongs to another project.
  1. The system refuses the draft (`AGENT_CONFIG_INVALID`) and shows the problem under the exact field (for example, the first document of the first skill). Nothing is saved.
  2. The use case resumes at step 4.
- **A3 – Remove a skill** (after step 2).
  1. The builder clicks the remove button of the skill.
  2. The system removes the skill and its actions from the form; the project documents stay in the **Documents** tab.
  3. The use case resumes at step 7.
- **A4 – Project not editable** (at step 8).
  1. The system refuses the draft (`PROJECT_INVALID_STATE`) and shows the message.
  2. The use case ends.
- **A5 – Unsaved changes, network failure or duplicate click** (at step 7 or 8).
  1. The system behaves as in UC-006-02, A4 to A6.
  2. The use case resumes at step 7 or ends, as described there.

**Postconditions:**

- **Success:** The draft contains the skills, each with its own instructions, documents and actions.
- **Failure:** The previously saved draft is unchanged.

**Special Requirements:** When an agent has skills, each question is first routed: the AI receives the question and each skill's key, name and "when to use", and picks one skill or none (UC-008-01). Only the selected skill's instructions, documents and actions are added to the agent-level ones. An agent without skills skips this step. At most 10 skills per agent and 10 actions per skill.

**Prototype:**

Screens captured from the running application with the seed data and a test project.

![Steps 3 and 4 - Skill](prototypes/006/uc-006-06-03-skill.png)
*Figure 006-06-1: A skill with key, name, when to use, its own instructions and its own document (basic flow, steps 3 and 4).*

![A1 - Duplicate skill key](prototypes/006/uc-006-06-a1-duplicate-skill-key.png)
*Figure 006-06-2: Two skills with the same key: Another skill already uses this key (alternative flow A1).*

## UC-006-07 Save skill to library
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn

**ID:** UC-006-07

**Actors:** Primary: Builder. Secondary: none.

**Description:** The builder saves a finished skill, with copies of its documents, into a personal skill library, so it can be reused in later projects without typing its instructions, "when to use", documents and actions again. The builder can also review and delete the saved skills.

**Relationships:** None. Saved skills are reused in UC-006-08.

**Preconditions:**

1. The builder is signed in, approved, and is the builder of the project.
2. The agent draft contains the skill to save (UC-006-06).

**Basic Flow:**

1. In the **Skills** section of the agent editor, the builder clicks **Save to library** on a skill.
2. The system saves any unsaved edits of the draft first, as in UC-006-02, step 6.
3. The system copies the skill (when to use, instructions and actions) and a copy of each of its documents into the builder's library, under the skill's name, and shows "“<skill name>” saved to your library".
4. The builder opens **Skill library** from the menu.
5. The system lists the saved skills with their name, the number of sample answers, documents and actions, and the instructions in an expandable block.
6. The use case ends.

**Alternative Flows:**

- **A1 – Name already in the library** (at step 3): the library already has a skill with this name.
  1. The system refuses the copy (`SKILL_NAME_TAKEN`) and shows "Your library already has a skill with this name."
  2. The builder renames the skill in the editor and the use case resumes at step 1.
- **A2 – Skill not in the saved draft** (at step 3): for example, the skill was removed or its key changed in another tab.
  1. The system refuses the copy (`NOT_FOUND`) and shows the message.
  2. The builder reloads the editor and the use case resumes at step 1.
- **A3 – The draft cannot be saved** (at step 2).
  1. The system shows the problems as in UC-006-02, A2 or A5; the skill is not copied.
  2. The use case resumes at step 1 after the builder fixes them.
- **A4 – A document of the skill is not ready** (at step 3): a document of the skill is still being read or has failed.
  1. The system refuses the copy (`AGENT_DOCUMENT_NOT_READY`) and shows "Some documents are still processing or failed. Wait or remove them first."
  2. The builder waits until the document is ready, or removes it from the skill (UC-006-03, A6), and the use case resumes at step 1.
- **A5 – Delete a saved skill** (at step 5).
  1. The builder clicks the delete button of a skill.
  2. The system asks "Delete “<skill name>”?" and explains that projects that already imported the skill keep their own copy and its documents.
  3. The builder confirms.
  4. The system deletes the skill and its document copies from the library and shows "“<skill name>” deleted".
  5. The use case ends.
- **A6 – Empty library** (at step 5).
  1. The system shows "No saved skills yet" and the hint "In the agent editor, use “Save to library” on a skill to reuse it in later projects."
  2. The use case ends.
- **A7 – Another user's skill** (at step 5 or A5): the skill does not belong to the builder.
  1. The system shows the "not found" page (`NOT_FOUND`); other builders' libraries are private.
  2. The use case ends.
- **A8 – A client or a pending builder opens the library** (at step 4).
  1. The system refuses access (`FORBIDDEN` or `BUILDER_NOT_APPROVED`).
  2. The use case ends.

**Postconditions:**

- **Success:** The library holds an independent copy of the skill and of its documents. Later changes to the project draft do not change it.
- **Failure:** The library is unchanged.

**Special Requirements:** The library is personal: only its owner can list, view, import or delete its skills. Skill names are unique within one builder's library.

**Prototype:**

Screens captured from the running application with the seed data and a test project.

![Step 3 - Saved to library](prototypes/006/uc-006-07-03-saved-to-library.png)
*Figure 006-07-1: Save to library copies the skill and its document into the builder's library (basic flow, step 3).*

![Step 5 - Skill library](prototypes/006/uc-006-07-05-skill-library.png)
*Figure 006-07-2: The skill library lists the saved skill (basic flow, step 5).*

![A1 - Name already in the library](prototypes/006/uc-006-07-a1-name-taken.png)
*Figure 006-07-3: Saving the same skill again: Your library already has a skill with this name (alternative flow A1).*

![A5 - Delete a saved skill](prototypes/006/uc-006-07-a5-delete-skill.png)
*Figure 006-07-4: Deleting asks for confirmation; projects that imported the skill keep their copy (alternative flow A5).*

![A6 - Empty library](prototypes/006/uc-006-07-a6-empty-library.png)
*Figure 006-07-5: A builder without saved skills sees No saved skills yet (alternative flow A6).*

## UC-006-08 Import skill from library
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**ID:** UC-006-08

**Actors:** Primary: Builder. Secondary: none.

**Description:** The builder adds a skill from their personal library to the agent of the current project. The skill and copies of its documents are added to the project, so the builder only adapts what is different for this client.

**Relationships:** None. The skills come from UC-006-07.

**Preconditions:**

1. The builder is signed in, approved, and is the builder of the project.
2. The project is `IN_PROGRESS` or `REVISION_REQUESTED`.
3. The builder's library has at least one skill.

**Basic Flow:**

1. In the **Skills** section of the agent editor, the builder opens **Import from library**.
2. The system lists the skills of the builder's library.
3. The builder selects a skill.
4. The system saves any unsaved edits of the draft, copies the skill and its documents into the project, adds the skill to the draft and shows "Skill imported".
5. The system shows the imported skill in the **Skills** section; its documents appear in the **Documents** tab with the status **Ready**.
6. The use case ends.

**Alternative Flows:**

- **A1 – Same skill key already in the draft, or 10 skills already** (at step 4).
  1. The system refuses the import (`AGENT_CONFIG_INVALID`) and shows the reason ("the draft already has a skill with key …" or "an agent can have at most 10 skills").
  2. The builder renames or removes a skill (UC-006-06) and the use case resumes at step 1, or the use case ends.
- **A2 – Too many documents** (at step 4): the copies would bring the project above 20 documents.
  1. The system refuses the import (`AGENT_DOCUMENT_LIMIT`) and shows "The project already has 20 documents."
  2. The builder removes documents (UC-006-03, A6) and the use case resumes at step 1, or the use case ends.
- **A3 – Skill no longer in the library** (at step 4): the builder deleted it in another tab.
  1. The system refuses the import (`NOT_FOUND`) and shows the message.
  2. The use case resumes at step 2.
- **A4 – Project not editable** (at step 4).
  1. The system refuses the import (`PROJECT_INVALID_STATE`) and shows the message.
  2. The use case ends.
- **A5 – Empty library** (at step 2).
  1. The system has no skill to offer.
  2. The use case ends; the builder can save a skill first (UC-006-07).
- **A6 – Duplicate click or network failure** (at step 3 or 4).
  1. The system disables the editor buttons while the request runs, so the skill is imported once; on a network failure it shows the error message and nothing is imported.
  2. The use case resumes at step 1 or ends.

**Postconditions:**

- **Success:** The draft contains the imported skill, and the project has its own copies of the skill's documents. Deleting the skill from the library later does not affect this project.
- **Failure:** The draft and the project documents are unchanged.

**Special Requirements:** Every import is checked against the same limits as a saved draft: unique skill keys, at most 10 skills and at most 20 documents per project.

**Prototype:**

Screens captured from the running application with the seed data and a test project.

![Step 2 - Choose a library skill](prototypes/006/uc-006-08-02-choose-library-skill.png)
*Figure 006-08-1: Import from library lists the builder's saved skills (basic flow, steps 1 to 3).*

![Step 5 - Skill imported](prototypes/006/uc-006-08-05-skill-imported.png)
*Figure 006-08-2: The imported skill appears in the Skills section with its document (basic flow, steps 4 and 5).*

![A1 - Same skill key](prototypes/006/uc-006-08-a1-duplicate-skill.png)
*Figure 006-08-3: Importing the same skill again is refused: the draft already has a skill with this key (alternative flow A1).*

## UC-006-09 Submit agent version
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**ID:** UC-006-09

**Actors:** Primary: Builder. Secondary: none.

**Description:** When the agent is ready, the builder submits the draft as a new numbered version for the client to test. A submitted version can never be changed. If the client requests changes, the builder edits the draft again and submits the next version.

**Relationships:** Includes UC-005-09 (Submit version).

**Preconditions:**

1. The builder is signed in and is the builder of the project.
2. The project is `IN_PROGRESS` or `REVISION_REQUESTED`.

**Basic Flow:**

1. The builder checks the **Ready to submit** panel and clicks **Submit version**.
2. The system checks the form: the instructions are written and every document used by the agent or a skill is ready. It then asks "Submit version N?" and explains that the client will test this version and that a submitted version cannot be changed.
3. The builder clicks **Submit version** in the dialog.
4. The system saves any unsaved edits, checks that the configuration is complete and that every referenced document is ready, and stores version N as an unchangeable copy of the draft.
5. The system moves the project to `SUBMITTED` (UC-005-09) and closes the client's open test chat sessions of older versions.
6. The system shows "Version N submitted" and adds **VN – In review** to the list of versions.
7. The client can now view the version and test it (UC-008-01).
8. The use case ends.

**Alternative Flows:**

- **A1 – The form check fails** (at step 2): the instructions are empty or a used document is not ready.
  1. The system lists the problems under **Fix this to continue** and does not open the dialog.
  2. The use case resumes at step 1 after the builder fixes them.
- **A2 – The builder keeps editing** (at step 3).
  1. The builder clicks **Keep editing**.
  2. The system closes the dialog; nothing is submitted. The use case ends.
- **A3 – The configuration is incomplete** (at step 4): the server finds a problem the form did not catch, for example empty instructions.
  1. The system refuses the submission (`AGENT_CONFIG_INVALID`) and shows each problem under its field. No version is created.
  2. The use case resumes at step 1.
- **A4 – A document is not ready** (at step 4): a referenced document is still being read or has failed.
  1. The system refuses the submission (`AGENT_DOCUMENT_NOT_READY`) and shows "A referenced document is still processing or failed". No version is created.
  2. The builder waits, or removes the document from the agent, and the use case resumes at step 1.
- **A5 – Project in the wrong status** (at step 4): the project is already `SUBMITTED` (for example, submitted from another tab), or it is `APPROVED`, `CANCELLED` or `DISPUTED`.
  1. The system refuses the submission (`PROJECT_INVALID_STATE`). No version is created.
  2. The use case ends.
- **A6 – Duplicate click** (at step 3).
  1. The system disables the buttons while the request runs. A second request that still arrives finds the project already `SUBMITTED` and is refused as in A5, so only one version is created.
  2. The use case resumes at step 6.
- **A7 – The client views a submitted version** (after step 7).
  1. The client opens the **Agent** tab.
  2. The system shows the list of submitted versions with their number, date and status (In review, Changes, Approved), but not the draft.
  3. The client opens a version.
  4. The system shows that version's configuration read-only.
  5. The use case ends.
- **A8 – Any step of the submission fails** (at step 4 or 5).
  1. The system rolls back the whole submission: no version is stored and the project status does not change. It shows the error message.
  2. The use case resumes at step 1.

**Postconditions:**

- **Success:** Version N is stored with the status `SUBMITTED` and never changes; the project is `SUBMITTED`; older open test chat sessions are closed.
- **Failure:** No version is created and the project status is unchanged.

**Special Requirements:** Storing the version, moving the project to `SUBMITTED` and closing the old sessions happen in one transaction. Every version stays retrievable by its number. The version status changes only as a side effect of the project: `CHANGES_REQUESTED` when the client requests changes (UC-008-03) and `APPROVED` when the project is approved (UC-008-02 or UC-007-04).

**Prototype:**

Screens captured from the running application with the seed data and a test project.

![Step 2 - Confirm submission](prototypes/006/uc-006-09-02-confirm-submit.png)
*Figure 006-09-1: Submit version 1? explains that a submitted version cannot be changed (basic flow, steps 1 to 3).*

![Step 6 - Version submitted](prototypes/006/uc-006-09-06-version-submitted.png)
*Figure 006-09-2: Version 1 submitted; V1 is In review in the version list (basic flow, step 6).*

![A1 - Form check fails](prototypes/006/uc-006-09-a1-fix-before-submit.png)
*Figure 006-09-3: Without instructions, Fix this to continue lists the problem and no dialog opens (alternative flow A1).*

![A7 - Client views a version](prototypes/006/uc-006-09-a7-client-versions.png)
*Figure 006-09-4: The client sees the submitted version read-only, with the list of versions (alternative flow A7).*

## UC-006-10 Manage templates
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**ID:** UC-006-10

**Actors:** Primary: Administrator. Secondary: none.

**Description:** The administrator curates the templates builders start from: creates a template, edits it, and deactivates a template that should no longer be offered. A deactivated template is hidden from builders but kept, so agents already started from it are not affected.

**Relationships:** None. Active templates are offered in UC-006-01.

**Preconditions:**

1. The administrator is signed in.

**Basic Flow:**

1. The administrator opens **Templates** in the administration menu.
2. The system lists every template, active and inactive, with its name, description and whether it is on.
3. The administrator clicks **New template**.
4. The system shows the template form: **Name** (1–80 characters), **Description** (up to 500 characters) and the agent configuration, with the same fields and limits as the agent editor.
5. The administrator fills in the form and saves it.
6. The system checks the form and the configuration, checks that no other template has the same name, saves the template as active and shows it in the list.
7. The use case ends.

**Alternative Flows:**

- **A1 – Edit a template** (at step 3).
  1. The administrator opens an existing template, changes its name, description or configuration, and saves it.
  2. The system applies the same checks as in step 6 and saves the changes. Agents already started from the template keep their own copy.
  3. The use case ends.
- **A2 – Deactivate or reactivate a template** (at step 3).
  1. The administrator turns a template off (or back on).
  2. The system saves the new state. An inactive template is no longer offered to builders in UC-006-01; agents that already used it are unchanged.
  3. The use case ends.
- **A3 – Invalid field** (at step 6): the name is empty or too long, or the description is too long.
  1. The system refuses the template (`VALIDATION_FAILED`) and shows each problem under its field.
  2. The use case resumes at step 5.
- **A4 – Invalid configuration** (at step 6): the configuration does not match the schema (for example, an action URL with `http://`), or it references documents.
  1. The system refuses the template (`AGENT_CONFIG_INVALID`) and shows each problem under its field, including "templates cannot reference documents".
  2. The use case resumes at step 5.
- **A5 – Name already used** (at step 6).
  1. The system refuses the template (`TEMPLATE_NAME_TAKEN`) and shows "A template with this name already exists" under the name.
  2. The use case resumes at step 5.
- **A6 – Template not found** (at A1 or A2): the template ID is unknown.
  1. The system shows the "not found" page (`NOT_FOUND`).
  2. The use case ends.
- **A7 – A user who is not an administrator** (at step 1).
  1. The system refuses access (`FORBIDDEN`).
  2. The use case ends.
- **A8 – Duplicate click or network failure** (at step 5).
  1. The system disables the save button while the request runs, so the template is saved once; on a network failure it shows the error message and keeps the form.
  2. The use case resumes at step 5.

**Postconditions:**

- **Success:** The template is stored (or updated) and, when active, offered to approved builders.
- **Failure:** The template list is unchanged.

**Special Requirements:** Templates are never deleted, only deactivated. Template names are unique. The template screens belong to the administration pages (feature 007) but use the agent configuration endpoints of this group.

**Prototype:**

Screens captured from the running application with the seed data and a test project.

![Step 2 - Template list](prototypes/006/uc-006-10-02-template-list.png)
*Figure 006-10-1: Administration › Templates lists every template with its on/off switch (basic flow, step 2).*

![Step 4 - New template form](prototypes/006/uc-006-10-04-new-template-form.png)
*Figure 006-10-2: The New template form with name, description and the configuration sections (basic flow, steps 3 to 5).*

![Step 6 - Template created](prototypes/006/uc-006-10-06-template-created.png)
*Figure 006-10-3: The new template is saved and shown in the list (basic flow, step 6).*

![A1 - Edit a template](prototypes/006/uc-006-10-a1-edit-template.png)
*Figure 006-10-4: Edit opens the same form for an existing template (alternative flow A1).*

![A2 - Deactivate a template](prototypes/006/uc-006-10-a2-template-deactivated.png)
*Figure 006-10-5: The switch turns the template off; builders no longer see it (alternative flow A2).*

![A3 - Invalid field](prototypes/006/uc-006-10-a3-invalid-field.png)
*Figure 006-10-6: An empty template name is refused under the field (alternative flow A3).*

![A5 - Name already used](prototypes/006/uc-006-10-a5-name-taken.png)
*Figure 006-10-7: A template with this name already exists (alternative flow A5).*

## Traceability
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Use case | API surface | State contract | Events | Test cases |
|---|---|---|---|---|
| UC-006-01 | `GET /templates`, `GET /projects/{projectId}/agent`, `PUT /projects/{projectId}/agent/draft` (`templateId`) | Project `IN_PROGRESS` or `REVISION_REQUESTED` | None | `TC-006-005` to `TC-006-009`, `TC-006-014`, `TC-006-051` |
| UC-006-02 | `GET /projects/{projectId}/agent`, `PUT /projects/{projectId}/agent/draft` (`config`) | Project `IN_PROGRESS` or `REVISION_REQUESTED` | None | `TC-006-001`, `TC-006-010` to `TC-006-013`, `TC-006-015`, `TC-006-047`, `TC-006-048` |
| UC-006-03 | `GET`/`POST /projects/{projectId}/documents`, `DELETE /projects/{projectId}/documents/{documentId}` | Document `PROCESSING` → `READY` or `FAILED`; project not `APPROVED` or `CANCELLED` | None | `TC-006-020` to `TC-006-026`, `TC-006-053`, `TC-006-055` |
| UC-006-04 | `PUT /projects/{projectId}/agent/draft` (`handoffRules`) | Project `IN_PROGRESS` or `REVISION_REQUESTED` | None | `TC-006-001`, `TC-006-004`, `TC-006-039`, `TC-006-047` |
| UC-006-05 | `PUT /projects/{projectId}/agent/draft` (`apiActions`) | Project `IN_PROGRESS` or `REVISION_REQUESTED` | None | `TC-006-002`, `TC-006-003`, `TC-006-004`, `TC-006-036` to `TC-006-038`, `TC-006-043`, `TC-006-049` |
| UC-006-06 | `PUT /projects/{projectId}/agent/draft` (`skills`) | Project `IN_PROGRESS` or `REVISION_REQUESTED` | None | `TC-006-004`, `TC-006-012`, `TC-006-034`, `TC-006-041` |
| UC-006-07 | `POST /skills`, `GET /skills`, `GET`/`DELETE /skills/{skillId}` | None | None | `TC-006-027`, `TC-006-028`, `TC-006-032`, `TC-006-054` |
| UC-006-08 | `POST /projects/{projectId}/agent/skills/import` | Project `IN_PROGRESS` or `REVISION_REQUESTED` | None | `TC-006-029` to `TC-006-032` |
| UC-006-09 | `POST /projects/{projectId}/agent/submit`, `GET /projects/{projectId}/agent/versions/{versionNo}` | Project `IN_PROGRESS` or `REVISION_REQUESTED` → `SUBMITTED`; version `SUBMITTED`; older chat sessions `CLOSED` | `AgentVersionSubmitted` | `TC-006-016` to `TC-006-019`, `TC-006-045`, `TC-006-050`, `TC-006-052` |
| UC-006-10 | `GET /templates?includeInactive=true`, `POST /templates`, `PATCH /templates/{templateId}` | Template active or inactive | None | `TC-006-005` to `TC-006-008`, `TC-006-014` |
