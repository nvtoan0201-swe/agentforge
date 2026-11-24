# Contract: Delivery API (009)

**Source of truth**: `docs/analysis-and-design/api/openapi.yaml`, tags `delivery` and `public`. This file lists what 009 implements and the errors each endpoint must return; when it disagrees with `openapi.yaml`, `openapi.yaml` wins. All paths are under `/api/v1`. Envelopes, pagination and the error body follow `api-conventions.md`.

## Endpoints

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| # | Method and path | Auth | Request | Success | Errors | Phase |
|---|---|---|---|---|---|---|
| 1 | `GET /projects/{projectId}/deployment` | client of the project (research R7) | none | 200 `{data: Deployment}` | 404 `NOT_FOUND` (not the client, or not approved) | AF-78 |
| 2 | `PATCH /projects/{projectId}/deployment` | client | `DeploymentUpdate` {`status`, `welcomeMessage` 1–300, `allowedOrigins` ≤ 10 matching `^https://[a-z0-9.-]+(:[0-9]+)?$`, `dailyMessageLimit` 1–1,000} | 200 `{data: Deployment}` | 400 `VALIDATION_FAILED`; 404 | AF-78 |
| 3 | `POST /projects/{projectId}/deployment/rotate-key` | client | none | 200 `{data: Deployment}` with the new key | 404 | AF-78 |
| 4 | `GET /projects/{projectId}/deployment/conversations` | client | `page`, `pageSize`, `handoffRequested` | 200 `{data: VisitorConversation[], meta}`, newest first | 404 | AF-78 |
| 5 | `GET /projects/{projectId}/deployment/conversations/{conversationId}/messages` | client | none | 200 `{data: VisitorMessage[]}` in order | 404 | AF-78 |
| 6 | `GET /public/agents/{publicKey}` | public | none | 200 `{data: PublicAgent}` (`available` hides the reason) | 404 `DEPLOYMENT_NOT_FOUND` | AF-79 |
| 7 | `POST /public/agents/{publicKey}/conversations` | public; 30/min per IP | `ConversationStart` {`channel`, `parentOrigin`} | 201 `{data: ConversationStarted}` {`conversationId`, `conversationToken`, `messageLimit` 50} | 403 `DEPLOYMENT_ORIGIN_NOT_ALLOWED`; 404 `DEPLOYMENT_NOT_FOUND`; 409 `DEPLOYMENT_UNAVAILABLE`; 429 `RATE_LIMITED` | AF-79 |
| 8 | `GET /public/agents/{publicKey}/conversations/{conversationId}/messages` | header `X-Conversation-Token` | none | 200 `{data: VisitorMessage[]}` | 404 `DEPLOYMENT_NOT_FOUND`, `CONVERSATION_NOT_FOUND` | AF-79 |
| 9 | `POST /public/agents/{publicKey}/conversations/{conversationId}/messages` | header `X-Conversation-Token`; 10/min per conversation, 30/min per IP | {`content` 1–2,000} | 201 `{data: VisitorMessage}` (the AGENT message) | 400 `VALIDATION_FAILED`; 404 `DEPLOYMENT_NOT_FOUND`, `CONVERSATION_NOT_FOUND`; 409 `CONVERSATION_MESSAGE_LIMIT`, `DEPLOYMENT_UNAVAILABLE`; 429 `RATE_LIMITED`; 502 `AI_PROVIDER_ERROR`; 504 `AI_PROVIDER_TIMEOUT` | AF-79 |
| 10 | `GET /projects/{projectId}/package` | client of the project | none | 200 `application/zip`, `Content-Disposition: attachment; filename="<agent-name>-v<n>.zip"` | 404 `NOT_FOUND`; 409 `PACKAGE_NOT_AVAILABLE` | AF-81 |
| 11 | `GET /projects/{projectId}/reviews` | member or administrator | none | 200 `{data: Review[]}` | 404 | AF-78 |
| 12 | `POST /projects/{projectId}/reviews` | member | `ReviewInput` {`rating` 1–5, `comment` ≤ 1,000 or null} | 201 `{data: Review}` | 400 `VALIDATION_FAILED`; 404; 409 `PACKAGE_NOT_AVAILABLE` (project not approved), `REVIEW_ALREADY_SUBMITTED` | AF-78 |
| 13 | `GET /users/{userId}/reviews` | any signed-in user | `page`, `pageSize` | 200 `{data: Review[], meta}`, newest first | 404 | AF-78 |

Public endpoints (6 to 9) have no auth dependency, ignore any `Authorization` header and set no cookie (`auth-and-permissions.md` 4.1). They resolve the deployment with a `get_deployment_by_public_key` dependency and, for 8 and 9, the conversation with `get_visitor_conversation`, which compares the SHA-256 of `X-Conversation-Token` with `token_hash` and raises `CONVERSATION_NOT_FOUND` on any mismatch. A paused deployment still answers endpoint 6 (`available: false`) and endpoint 8 (history), and refuses 7 and 9 with `DEPLOYMENT_UNAVAILABLE`.

`Deployment.chatUrl` is `<PUBLIC_APP_URL>/a/<publicKey>`; `widgetSnippet` is `<script src="<PUBLIC_APP_URL>/widget.js" data-agent="<publicKey>" async></script>`; `answersToday` is 0 when `usage_date` is not today (UTC).

## Order of checks for endpoint 9

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| # | Check | Error | Sets `last_issue` |
|---|---|---|---|
| 1 | Deployment `ACTIVE` | `DEPLOYMENT_UNAVAILABLE` | no |
| 2 | Origin allowed: a `WIDGET` conversation's `parent_origin` is in `allowed_origins`; an empty list and `LINK` conversations always pass | `DEPLOYMENT_UNAVAILABLE` | no |
| 3 | Conversation `message_count < 50` | `CONVERSATION_MESSAGE_LIMIT` | no |
| 4 | `answers_today < daily_message_limit` | `DEPLOYMENT_UNAVAILABLE` | `DAILY_LIMIT` |
| 5 | Platform answers today `< HOSTED_GLOBAL_DAILY_LIMIT` | `DEPLOYMENT_UNAVAILABLE` | `GLOBAL_LIMIT` |
| 6 | `UsageService.can_pay(client, HOSTED_ANSWER_PRICE_CENTS)` | `DEPLOYMENT_UNAVAILABLE` | `OUT_OF_CREDIT` |

Then the model call and the charge transaction of research R2. Checks 4 and 5 are repeated under the locks; `charge_answer` repeats check 6 under the wallet lock.

## Service interfaces called (Python)

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Every method takes the caller's `db` session and does not commit.

```python
# proposals (modules.md 5.3)
ProjectService.require_member(db, project_id, user_id) -> ProjectSummary   # NOT_FOUND
ProjectService.get_project(db, project_id) -> ProjectSummary

# agents (modules.md 5.4)
AgentService.get_latest_version(db, project_id) -> AgentVersion             # AGENT_NO_VERSION
AgentService.get_version(db, project_id, version_no) -> AgentVersion
AgentService.get_document_files(db, version_id) -> list[DocumentFile]
AgentService.get_knowledge_chunks(db, version_id) -> list[IndexedChunk]     # new, research R6, AF-81
AgentRuntime.answer(db, version_id, history, question, mode="LIVE") -> AgentAnswer
    # AgentAnswer gains prompt_tokens: int | None, completion_tokens: int | None (research R5, AF-79)
    # AI_PROVIDER_ERROR, AI_PROVIDER_TIMEOUT

# wallet (modules.md 5.6)
UsageService.can_pay(db, client_id, amount_cents) -> bool
UsageService.charge_answer(db, client_id, project_id, amount_cents) -> None  # WALLET_INSUFFICIENT_BALANCE

# accounts (modules.md 5.1)
UserService.get_users(db, user_ids) -> dict[UUID, UserSummary]
UserService.record_rating(db, builder_id, rating) -> None
```

## Shared code changed by this feature

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

```python
# shared/ai/protocol.py (research R5)
@dataclass(frozen=True)
class ChatResult:
    content: str
    data: dict[str, Any] | None = None
    prompt_tokens: int | None = None        # new
    completion_tokens: int | None = None    # new

# shared/net.py (research R1, R4)
class ActionCallFailed(Exception): ...     # any refused or failed call; reported to the model as unavailable
def call_action(method: Literal["GET", "POST"], url: str, parameters: dict[str, Any]) -> Any
    # https only, host resolved once and every address public, connection pinned to the checked
    # address, no redirects, 5 s connect and 10 s read timeouts, body stopped at 5 MB;
    # GET sends parameters as query string, POST as JSON body; returns the parsed JSON or the text
```

## Frontend contract

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Route | Page | Board | Data |
|---|---|---|---|
| `/projects/:id/delivery` | `DeliveryPage.tsx` (replaces the placeholder) | `Delivery` | endpoints 1 to 5, 10 to 12 through `delivery/api.ts` (shared client) |
| `/a/:publicKey` (`?embed=1&origin=…`) | `PublicChatPage.tsx` (replaces the placeholder) | `PublicChat` | endpoints 6 to 9 through `delivery/publicApi.ts` (own client, research R9) |
| `/builders/:userId` (existing) | `BuilderProfilePage.tsx` of `accounts` | `BuilderPublic` | endpoint 13; already wired, only filled once the endpoint exists |
| `dist/widget.js` | `src/widget/widget.ts` | none | no API call; opens an iframe on `/a/:publicKey?embed=1&origin=<page origin>` |
