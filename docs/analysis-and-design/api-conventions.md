# AgentForge API Conventions

**Course:** CS300 - CSC13002 - Introduction to Software Engineering
**Project Assignment:** PA3-2026

<!-- Every endpoint in api/openapi.yaml follows these rules. A module may add business error
     codes with its own prefix by pull request; it may not change the shared rules. -->

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 30/10/2026 | Nguyễn Văn Toàn | chore: establish platform design and foundation |
| 1.1 | 06/11/2026 | Nguyễn Văn Toàn | fix: connect requests and proposals and fix review findings before PA3 |
| 1.2 | 13/11/2026 | Nguyễn Văn Toàn | docs: document AI provider, AI cost and builder preview (ADR-011) |

## 1. General Rules
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

The API is **contract-first**: an endpoint is added to [api/openapi.yaml](api/openapi.yaml) and reviewed before it is implemented. The backend must return exactly what the contract describes, and the frontend generates its types from the contract.

| Concern | Rule | Example |
|---|---|---|
| Base path | `/api/v1` | `/api/v1/requests` |
| Resource names | Plural nouns, `kebab-case` | `/api/v1/builders/{userId}` |
| Nested resources | At most one level of nesting | `/api/v1/requests/{requestId}/proposals` |
| Actions | `POST` on a verb sub-path when the action is not create, update or delete | `POST /api/v1/projects/{projectId}/approve` |
| Methods | `GET` read, `POST` create or action, `PATCH` partial update, `PUT` full replace, `DELETE` remove | |
| JSON fields | `camelCase` | `budgetCents`, `createdAt` |
| IDs | UUID strings | `"3f6c1a9e-…"` |
| Date and time | ISO 8601 in UTC with `Z` | `"2026-10-23T08:00:00Z"` |
| Date only | `YYYY-MM-DD` | `"2026-11-30"` |
| Money | Integer cents in a field ending with `Cents`; the currency is always USD | `"priceCents": 150000` |
| Enumerations | Upper-case strings | `"status": "PUBLISHED"` |
| Empty values | `null` for a missing value; `[]` for an empty list. Fields are never omitted. | |
| Authentication | `Authorization: Bearer <accessToken>` on every endpoint except those marked public | |
| Public endpoints | Under `/api/v1/public/*`, used by visitors of hosted agents. No login; identified by the agent's `publicKey` and, for an existing conversation, the header `X-Conversation-Token`. | `/api/v1/public/agents/agt_8Kd…/conversations` |
| Content type | `application/json; charset=utf-8`, except file upload and package download | |
| File upload | `multipart/form-data` with the field `file` | |

## 2. Successful Responses
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

A single object is wrapped in `data`:

```json
{
  "data": {
    "id": "3f6c1a9e-6c3b-4b8e-9a51-1f2d7a0c9b11",
    "title": "Clinic booking assistant",
    "status": "PUBLISHED"
  }
}
```

A list is wrapped in `data` with pagination information in `meta`:

```json
{
  "data": [ { "id": "…" }, { "id": "…" } ],
  "meta": { "page": 1, "pageSize": 20, "totalItems": 57, "totalPages": 3 }
}
```

| Status | When |
|---|---|
| `200 OK` | Read, update or action that returns a body |
| `201 Created` | A resource was created; the body contains it |
| `204 No Content` | Success without a body (sign-out, delete) |

## 3. Pagination, Sorting and Filtering
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Parameter | Rule |
|---|---|
| `page` | Starts at 1. Default 1. |
| `pageSize` | Default 20, maximum 100 |
| `sort` | Field name, with `-` for descending: `sort=-createdAt`. Each list endpoint documents the fields it accepts. |
| Filters | One query parameter per field: `status=PUBLISHED&minBudgetCents=10000` |
| Search | `q` for keyword search where supported |

## 4. Error Format
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

Every error, from every module, uses this body:

```json
{
  "error": {
    "code": "VALIDATION_FAILED",
    "message": "Some fields are invalid.",
    "details": [
      { "field": "budgetCents", "issue": "must be greater than 0" }
    ],
    "traceId": "9d2f6c0a4b1e"
  }
}
```

| Field | Meaning |
|---|---|
| `code` | Stable machine-readable code from Section 5. The frontend decides what to do from this field, never from `message`. |
| `message` | One English sentence that can be shown to the user as is. It never contains stack traces, SQL or secrets. |
| `details` | Field-level problems for validation errors; otherwise `[]`. `field` uses the JSON path with `camelCase` names (`skills[0].whenToUse`). |
| `traceId` | ID of the request in the server log, for debugging |

The backend raises `AppError(code, message, status, details)` from `shared/errors.py`. A global handler converts `AppError`, Pydantic validation errors and unexpected exceptions into this format. Unexpected exceptions are logged with their stack trace and returned as `INTERNAL_ERROR`.

## 5. Error Codes
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

### 5.1 Common Codes
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| HTTP | Code | Meaning | Default message |
|---|---|---|---|
| 400 | `VALIDATION_FAILED` | Body, query or path parameters are invalid | Some fields are invalid. |
| 401 | `UNAUTHENTICATED` | Missing or invalid access token | Please sign in to continue. |
| 401 | `TOKEN_EXPIRED` | Access token has expired; the client should call `/auth/refresh` | Your session has expired. |
| 403 | `FORBIDDEN` | The user's role or ownership does not allow the action | You do not have permission to do this. |
| 404 | `NOT_FOUND` | Route or resource does not exist, or the user may not see it | The item was not found. |
| 409 | `CONFLICT` | Generic conflict not covered by a business code | The item was changed by someone else. Please reload. |
| 413 | `FILE_TOO_LARGE` | Upload larger than 10 MB | The file is larger than 10 MB. |
| 415 | `UNSUPPORTED_FILE_TYPE` | Upload type is not allowed | Only PDF, DOCX, TXT and MD files are allowed. |
| 429 | `RATE_LIMITED` | Too many requests | Too many requests. Please try again later. |
| 500 | `INTERNAL_ERROR` | Unexpected server error | Something went wrong. Please try again. |
| 502 | `AI_PROVIDER_ERROR` | The AI provider failed or returned an invalid answer | The AI service is not available. Please try again. |
| 504 | `AI_PROVIDER_TIMEOUT` | The AI provider did not answer within 30 seconds | The AI service took too long. Please try again. |
| 400 | `AI_KEY_REJECTED` | The builder's own AI provider refused the call (wrong key, unknown model, no credit or rate limit), or the saved base URL is no longer allowed | Your AI provider rejected the request. Check your key, base URL, model and credit. |

A resource that exists but belongs to another user returns `404 NOT_FOUND`, not `403`, so that IDs cannot be probed.

### 5.2 Business Codes by Module
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

Each module uses its own prefix. A new code is added to this table in the same pull request that introduces it.

| Module | HTTP | Code | Meaning |
|---|---|---|---|
| accounts | 401 | `AUTH_INVALID_CREDENTIALS` | Wrong email or password |
| accounts | 401 | `AUTH_REFRESH_INVALID` | Refresh token missing, expired, revoked or reused |
| accounts | 400 | `AUTH_RESET_TOKEN_INVALID` | Password reset token is wrong, used or expired |
| accounts | 409 | `AUTH_EMAIL_TAKEN` | Email is already registered |
| accounts | 403 | `USER_BLOCKED` | The account has been blocked by an administrator |
| accounts | 403 | `BUILDER_NOT_APPROVED` | The builder profile is not approved yet |
| accounts | 409 | `BUILDER_PROFILE_EXISTS` | Profile already created; use update |
| requests | 409 | `REQUEST_NOT_EDITABLE` | Only `DRAFT` requests can be edited |
| requests | 409 | `REQUEST_NOT_PUBLISHED` | The request is not open for proposals |
| requests | 409 | `REQUEST_INCOMPLETE` | Title, brief, budget or deadline is missing |
| requests | 409 | `REQUEST_QUESTIONS_UNANSWERED` | The brief cannot be generated before all follow-up questions are answered |
| proposals | 409 | `PROPOSAL_ALREADY_SUBMITTED` | The builder already has a proposal for this request |
| proposals | 409 | `PROPOSAL_NOT_ACTIVE` | The proposal was withdrawn, accepted or rejected |
| proposals | 409 | `PROJECT_INVALID_STATE` | The action is not allowed in the project's current status |
| proposals | 409 | `PROJECT_ALREADY_SUBMITTED` | The project cannot be cancelled after a version was submitted |
| agents | 400 | `AGENT_CONFIG_INVALID` | The configuration does not match the schema; see `details` |
| agents | 409 | `AGENT_DOCUMENT_LIMIT` | The project already has 20 documents |
| agents | 409 | `AGENT_DOCUMENT_NOT_READY` | A referenced document is still processing or failed |
| agents | 409 | `AGENT_DOCUMENT_IN_USE` | The document is used by a submitted version and cannot be removed from it |
| agents | 404 | `AGENT_NO_VERSION` | No version has been submitted yet |
| agents | 409 | `AI_KEY_MISSING` | The builder has not saved an AI provider key, so the preview cannot run |
| agents | 409 | `SKILL_NAME_TAKEN` | The builder's library already has a skill with this name |
| agents | 409 | `TEMPLATE_NAME_TAKEN` | A template with this name already exists |
| testchat | 409 | `CHAT_MESSAGE_LIMIT` | The session reached 50 messages; start a new session |
| testchat | 409 | `CHAT_SESSION_CLOSED` | The session is closed because a newer version exists or the project ended |
| testchat | 409 | `REVISION_LIMIT_REACHED` | Two revision requests were already used |
| wallet | 409 | `WALLET_INSUFFICIENT_BALANCE` | The client's balance is lower than the amount to hold |
| wallet | 409 | `ESCROW_NOT_HELD` | The escrow was already released or refunded |
| delivery | 409 | `PACKAGE_NOT_AVAILABLE` | The project is not approved yet |
| delivery | 409 | `REVIEW_ALREADY_SUBMITTED` | The user already reviewed this project |
| admin | 409 | `REPORT_ALREADY_OPEN` | The project already has an open report |
| admin | 409 | `REPORT_ALREADY_RESOLVED` | The report was already resolved |
| delivery | 404 | `DEPLOYMENT_NOT_FOUND` | Unknown or rotated public key |
| delivery | 409 | `DEPLOYMENT_UNAVAILABLE` | Paused, out of credit, or a daily limit was reached. Visitors always see the same neutral message ("This assistant is temporarily unavailable."); the exact reason is shown only to the client. |
| delivery | 403 | `DEPLOYMENT_ORIGIN_NOT_ALLOWED` | The widget runs on a website not listed in `allowedOrigins` |
| delivery | 404 | `CONVERSATION_NOT_FOUND` | Wrong conversation ID or token |
| delivery | 409 | `CONVERSATION_MESSAGE_LIMIT` | The visitor conversation reached 50 messages; the page offers to start a new one |

## 6. Frontend Handling of Errors
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

The shared API client handles errors the same way on every screen:

| Code | Frontend behaviour |
|---|---|
| `TOKEN_EXPIRED` | Call `/auth/refresh` once, then repeat the request. If the refresh fails, go to the sign-in page. |
| `UNAUTHENTICATED`, `AUTH_REFRESH_INVALID` | Clear the session and go to the sign-in page. |
| `VALIDATION_FAILED` | Show each `details` item under its form field. |
| `USER_BLOCKED` | Sign out and show the message. |
| `NOT_FOUND` | Show the "not found" page. |
| Any other code | The screen shows `message` where the work failed: next to the action for a mutation (form error or alert), in `ErrorState` or the `List` error for a query. Only a background query whose screen has no place for the error sets `meta: TOAST_ON_ERROR` and is shown in a toast. Modules may handle specific codes themselves (for example, offering a top-up link on `WALLET_INSUFFICIENT_BALANCE`). |

## 7. Rate Limits
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

Limits are counted in memory per process in the MVP, which is enough for a single backend instance.

| Endpoint group | Limit |
|---|---|
| `POST /auth/login`, `/auth/register`, `/auth/forgot-password` | 10 requests per minute per IP address |
| AI endpoints (`/requests` generation, chat messages, agent preview) | 20 requests per minute per user |
| Public hosted chat (`POST /public/agents/*`) | 10 messages per minute per conversation and 30 per minute per IP address; the daily limits of the deployment and of the platform also apply |
| All other endpoints | 300 requests per minute per user |

## 8. Versioning and Compatibility
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

- Adding an optional request field, a response field, an endpoint or an error code is a compatible change.
- Removing or renaming a field, changing a type or changing the meaning of a status is a breaking change. During the course it is allowed only by a pull request approved by the owners of every module that uses the endpoint.
- `/api/v2` is not planned for the MVP.
