# Request Posting Use Cases

## Scope
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

This document defines feature `003`: a client turns a free-form need into an AI-assisted brief, reviews it and publishes a request. Proposal submission and builder selection belong to feature `005`.

## Actors and Rules
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

| Actor | Responsibility |
|---|---|
| Client | Creates, edits, publishes and cancels requests. |
| Approved Builder | Browses published requests and reads request detail. |
| Administrator | Views all requests through the documented API. |
| AI gateway | Produces follow-up questions and a structured brief through the fake or live chat model. |
| Proposals module | Reacts to `RequestCancelled`; `requests` never calls `proposals`. |

AI output is untrusted input. Follow-up output is `{"questions": list[str]}` with two or three nonempty questions; the requests module validates it and maps each string to a `FollowUpItem` with `answer = null`. Brief output is `{"suggestedTitle": str, "brief": Brief}` and both parts are validated before storage. On initial creation, the AI call completes before the request row is inserted, so a provider failure creates no orphan request and the frontend retries with the description it retained. When generating a brief for an existing draft, a provider failure leaves the stored request and previously entered answers unchanged.

## Use Cases
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

| ID | Actor | Trigger | Preconditions | Successful outcome | Failure and alternative flow |
|---|---|---|---|---|---|
| UC-003-01 Create request | Client | Submits a 20–5,000 character description | Caller is a client | AI returns 2–3 validated unanswered follow-up items and a `DRAFT` request is stored | Invalid length returns `VALIDATION_FAILED`; AI failure creates no request row and the frontend retains the entered description |
| UC-003-02 Answer questions | Client owner | Supplies answers to all follow-up items | Request is `DRAFT`; every question has an answer | AI generates a validated brief and suggested title; request remains `DRAFT` | Missing answers return `REQUEST_QUESTIONS_UNANSWERED`; invalid AI JSON returns `AI_PROVIDER_ERROR` |
| UC-003-03 Edit draft | Client owner | Changes title, brief, budget or deadline | Request is `DRAFT` | Changes are stored after validation | Editing a published or assigned request returns `REQUEST_NOT_EDITABLE` |
| UC-003-04 Publish request | Client owner | Publishes a complete draft | Title, brief, positive budget and future deadline are present | Status becomes `PUBLISHED` and `published_at` is set | Missing fields return `REQUEST_INCOMPLETE` |
| UC-003-05 Browse requests | Approved Builder or Administrator | Opens the request list | Caller has the required role | Builder sees `PUBLISHED` requests; administrator sees all | Unapproved builder returns `BUILDER_NOT_APPROVED` |
| UC-003-06 View own requests | Client | Opens the request list | Caller is an authenticated client | Client sees only their requests | Requests owned by another client are not exposed |
| UC-003-07 Open request detail | Owner, approved builder or administrator | Opens a request | Access rules below hold | Brief and status are shown according to role | Builder cannot read a non-published request unless assigned; inaccessible request returns `NOT_FOUND` |
| UC-003-08 Cancel request | Client owner | Cancels a draft or published request | Request is `DRAFT` or `PUBLISHED` | Status becomes `CANCELLED` and `RequestCancelled` is published once | Assigned or terminal requests cannot be cancelled |
| UC-003-09 Assign request | Proposals module | Client selects a builder | Request is `PUBLISHED` | `RequestService.mark_assigned` changes `PUBLISHED` to `ASSIGNED` and stores the selected builder inside the caller's transaction | Invalid source state returns `REQUEST_NOT_PUBLISHED` |
| UC-003-10 Recover from AI failure | Client owner | Retries after timeout or invalid provider output | The client retains the form state; when a request already exists, its stored data remains unchanged | The same workflow resumes without losing entered or previously stored data | Repeated provider failure leaves the client able to retry |

## Traceability
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

| Use case | API surface | State contract | Events | Test cases |
|---|---|---|---|---|
| UC-003-01, UC-003-02 | `POST /requests`, `POST /requests/{id}/answers` | `DRAFT` remains editable | None | `TC-003-001` through `TC-003-006` |
| UC-003-03, UC-003-04 | `PATCH /requests/{id}`, `POST /requests/{id}/publish` | `DRAFT` to `PUBLISHED` | None | `TC-003-007` through `TC-003-011` |
| UC-003-05, UC-003-06, UC-003-07 | `GET /requests`, `GET /requests/{id}` | Visibility follows request status and role | None | `TC-003-013` through `TC-003-017` |
| UC-003-08 | `POST /requests/{id}/cancel` | `DRAFT` or `PUBLISHED` to `CANCELLED` | `RequestCancelled` | `TC-003-012`, `TC-003-018` |
| UC-003-09 | `RequestService.mark_assigned` | `PUBLISHED` to `ASSIGNED` | None | `TC-003-019`, fixture transaction tests |
| UC-003-10 | AI-backed endpoints | `DRAFT` preserved after failure | None | `TC-003-005`, `TC-003-006`, `TC-003-020` |
