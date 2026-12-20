# Request Posting Test Plan

## Revision History
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 30/10/2026 | Nguyễn Văn Toàn | chore: establish platform design and foundation |
| 1.1 | 04/11/2026 | Nguyễn Văn Toàn | fix: address PR #60 review findings in request posting |

## Scope and Evidence
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

This plan covers AI-assisted drafting, validation, publishing, visibility, cancellation and the public request-service interface for feature `003`. Automated tests use `AI_MODE=fake`; live-provider verification is a separate manual check and does not replace deterministic tests.

## Test Data and Preconditions
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Alias | Source | Required initial state |
|---|---|---|
| `client_owner` | Shared seed fixture | Active client who owns the request |
| `client_other` | Shared seed fixture | Active client who owns no matching request |
| `builder_approved` | Shared seed fixture | Builder with profile `APPROVED` |
| `builder_pending` | Shared seed fixture | Builder with profile `PENDING` |
| `admin` | Shared seed fixture | Active administrator |
| `request.draft` | Scenario fixture | `DRAFT` with a description and unanswered questions |
| `request.published_a` | Shared or scenario fixture | `PUBLISHED` with a complete brief |
| `request.published_b` | Scenario fixture | `PUBLISHED` with known budget and title |
| `request.assigned` | Scenario fixture | `ASSIGNED` request owned by `client_owner` |

Tests must obtain request and user IDs from fixture helpers. The test clock controls the "at least tomorrow" deadline rule.

## Test Cases
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| ID | Level | Given | When | Then |
|---|---|---|---|---|
| TC-003-001 | API | A client submits a valid 20-character description | Creates a request | Response is `DRAFT`; fake AI returns two or three unanswered questions |
| TC-003-002 | API | Descriptions contain 19, 20, 5,000 and 5,001 characters | Each request is created | Only lengths 20 through 5,000 are accepted |
| TC-003-003 | API | A request has unanswered follow-up items | Client submits answers with one null | Response is `REQUEST_QUESTIONS_UNANSWERED`; request remains unchanged |
| TC-003-004 | API | Every follow-up item has a nonempty answer and title is empty | Client submits answers | Fake AI returns `suggestedTitle` and a valid `brief`; title is populated and status remains `DRAFT` |
| TC-003-005 | Unit/API | Fake model returns malformed JSON | Client answers questions | Response is `AI_PROVIDER_ERROR`; stored description and answers remain available |
| TC-003-006 | Unit/API | Fake gateway raises timeout | Client generates a brief | Response is `AI_PROVIDER_TIMEOUT`; draft data is preserved for retry |
| TC-003-007 | API | Request is `DRAFT` | Owner updates title, brief, budget and future deadline | All valid values are stored |
| TC-003-008 | API | Request is `PUBLISHED` | Owner edits it | Response is `REQUEST_NOT_EDITABLE`; published fields do not change |
| TC-003-009 | API | Draft has budget but no title | Owner publishes | Response is `REQUEST_INCOMPLETE`; status remains `DRAFT` |
| TC-003-010 | API | Draft has a deadline equal to today in UTC | Owner publishes | Request is rejected as incomplete or validation-failed according to the OpenAPI contract |
| TC-003-011 | API | Draft has title, brief, positive budget and future deadline | Owner publishes | Status is `PUBLISHED`; `published_at` is set once |
| TC-003-012 | Event/API | A draft and a published request are owned by the client | Owner cancels each | Both become `CANCELLED`; each successful cancellation publishes one `RequestCancelled` |
| TC-003-013 | API | Published requests have budgets and searchable titles | Builder queries with keyword, min/max budget and pagination | Only matching `PUBLISHED` requests are returned in documented order |
| TC-003-014 | Security | An approved builder and a pending builder exist | Each lists requests | Approved builder sees published requests; pending builder is rejected |
| TC-003-015 | API | A client owns requests and another client owns others | First client lists requests | Only first client's requests are returned |
| TC-003-016 | Security | Request is `DRAFT`, `PUBLISHED` or `ASSIGNED` | Builders and administrators open detail | Builder sees only `PUBLISHED` or an assigned request; inaccessible records return `NOT_FOUND` |
| TC-003-017 | API | Request belongs to another client | Admin and unrelated client open it | Admin can read it; unrelated client receives `NOT_FOUND` |
| TC-003-018 | Unit/Integration | Request module publishes `RequestCancelled` | Proposals handler is registered | Submitted proposals for the request become `REJECTED`; no module import bypasses the event |
| TC-003-019 | Unit | Request is `PUBLISHED` | `RequestService.mark_assigned` runs in a caller transaction | Status becomes `ASSIGNED`; source state errors return `REQUEST_NOT_PUBLISHED` |
| TC-003-020 | Frontend | Wizard is at any step | Fake AI is delayed, fails once and then succeeds | Spinner and disabled action appear; retry preserves entered content |
| TC-003-021 | Security/API | AI endpoints exceed the documented per-IP or per-user limit | Client repeats calls | Response is `RATE_LIMITED`; no partial request or brief is stored |
| TC-003-022 | API | The client is creating the first draft and the provider fails before returning questions | Client submits the description | Error is returned and request count is unchanged; retrying the same description succeeds without a duplicate row |
| TC-003-023 | API | A draft has a client-edited title | The client successfully regenerates the brief | New brief and answers are saved while the edited title remains unchanged |
| TC-003-024 | API | Brief has an empty goal or scope, or zero sample questions | Client publishes the draft | Response is `REQUEST_INCOMPLETE`; request remains `DRAFT` |
| TC-003-025 | API | List query has `minBudgetCents` greater than `maxBudgetCents` | Client requests the list | Response is `VALIDATION_FAILED` and no query executes against the database |
| TC-003-026 | API | A draft owner sends an empty update body | `PATCH /requests/{id}` runs | Response is `VALIDATION_FAILED`; request is unchanged |
| TC-003-027 | Concurrency | A client publishes one request while another transaction cancels it | Both operations lock the request row and run concurrently | Exactly one transition commits; `RequestCancelled` is published only if cancellation wins, never twice |
| TC-003-028 | Unit | Draft is missing budget, deadline or brief | Caller reads it through `get_request` | Optional summary fields are null without a type violation; `require_published` rejects the draft with `REQUEST_NOT_PUBLISHED` |
| TC-003-029 | Concurrency | A draft's follow-up questions are being answered | The AI generates the brief | No row lock is held during the AI call; the draft is locked and checked again only to save the result |
| TC-003-030 | Concurrency | The draft is cancelled in another transaction while the AI generates the brief | The brief is saved | Response is `REQUEST_NOT_EDITABLE`; the cancelled request keeps no brief |
| TC-003-031 | API | A draft has a title, budget and deadline | Owner sends `PATCH` with `null` for each | All three are cleared; a `null` brief or an unknown field returns `VALIDATION_FAILED` |
| TC-003-032 | API | A request belongs to a client unknown to `accounts` | Admin lists requests | The list still returns `200`; the request shows the client ID with a placeholder name |
| TC-003-033 | API | A client owns a published request and a newer draft | Client lists with `sort=-createdAt` | The newer draft comes first |
| TC-003-034 | API/Database | Published requests exist | Builder searches with `q` containing `_` or `%` | Characters are not treated as patterns; the full-text query can use `ix_requests_search` |
| TC-003-035 | Frontend | The wizard created a draft | Client goes back, changes the description and continues | The old draft is cancelled before the new one is created |
| TC-003-036 | Frontend | The brief was generated and edited | Client goes back to the questions and continues without changing answers | The brief is not regenerated and the edits are kept |
