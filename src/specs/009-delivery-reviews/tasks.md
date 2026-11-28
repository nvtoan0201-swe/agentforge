---
description: "Task list for feature 009: hosted agents, package download and reviews"
---

<!-- Generated with /speckit-tasks from plan.md, spec.md, research.md, data-model.md, contracts/ and quickstart.md (AF-75). -->

# Tasks: Hosted Agents, Package Download and Reviews

**Input**: Design documents from `specs/009-delivery-reviews/`

**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/delivery-api.md](contracts/delivery-api.md), [quickstart.md](quickstart.md)

**Tests**: required. The PA4 assignment asks for the generated tests, and `docs/onboarding/code/009-delivery.md` lists the mandatory cases ("Test bắt buộc"). In every phase a test task comes before the code it covers, uses the fake model (`AI_MODE=fake`) and must fail before that code exists.

## Format: `[ID] [P?] [Story] Description`

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **[P]**: can run in parallel with the other [P] tasks of the same group (different files, no dependency on an unfinished task).
- **[USn]**: the user story of [spec.md](spec.md) the task serves.
- Paths are relative to `src/` unless they start with `docs/`. Implement one phase with `/speckit-implement Only the phase "AF-7x ..." in specs/009-delivery-reviews/tasks.md`, and tick `[X]` in the same pull request.

## File Ownership

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Phase | Owner | Files only this phase touches |
|---|---|---|
| AF-78 | M2 | migration `delivery: create deployments, conversations and reviews`; `backend/app/modules/delivery/{models,repository,service,events,seed}.py`; `backend/tests/modules/delivery/{conftest,test_tables,test_project_approved,test_seed,test_deployment_api,test_conversations_api,test_reviews_api}.py`; `frontend/src/modules/delivery/{api,schemas}.ts`, `components/*`, `pages/DeliveryPage.tsx`, `pages/delivery.css`; `frontend/tests/modules/delivery/DeliveryPage.test.tsx` |
| AF-79 | M4 | `backend/app/shared/net.py`; `backend/app/shared/ai/{protocol,fake,live,agent_core}.py`; `backend/app/modules/agents/service.py` (class `AgentRuntime` and dataclass `AgentAnswer` only); `backend/app/modules/delivery/{public_router,public_deps,chat_service,chat_repository}.py`; `backend/tests/shared/test_net.py`; `backend/tests/shared/ai/test_token_usage.py`; `backend/tests/modules/agents/test_runtime_live.py`; `backend/tests/modules/delivery/{test_public_agent_api,test_visitor_messages_api,test_charge_concurrency}.py`; `docs/analysis-and-design/architecture.md` Section 5.3 |
| AF-80 | M3 | `frontend/src/shared/api/publicClient.ts`; `frontend/src/modules/delivery/{publicApi,publicStorage}.ts`, `pages/PublicChatPage.tsx`, `pages/public-chat.css`; `frontend/src/widget/widget.ts`; `frontend/tests/modules/delivery/PublicChatPage.test.tsx`; `frontend/tests/widget/widget.test.ts`; `docs/analysis-and-design/ui-design/README.md` (Delivery and PublicChat rows) |
| AF-81 | M1 | `backend/app/modules/agents/service.py` (class `AgentService` and dataclass `IndexedChunk` only); `backend/app/modules/agents/repository.py`; `backend/app/modules/delivery/package_router.py`, `package/*`; `backend/tests/modules/agents/test_knowledge_chunks.py`; `backend/tests/modules/delivery/test_package.py` |

Shared files: `backend/app/modules/delivery/router.py` and `schemas.py` are created by AF-78; AF-79 and AF-81 only append their include line or their schemas. `backend/app/modules/agents/service.py` is edited by AF-79 and AF-81 in different classes (research R6); the later pull request rebases on the earlier one. `modules.md` 5.4 and `data-model.md` 3.7 were already updated in the AF-75 pull request. Reviews besides M1: M3 for every task that changes `agents` (T032, T053, T054) or `frontend/src/shared/api/` (T045); M5, owner of `delivery`, for the data contract tasks (T005, T006, T013, T036).

## Phase 1: AF-78 Deployment management, reviews and the delivery page

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

**Goal**: approving a project creates its hosted agent; the client manages it, reads visitor conversations and both members review each other on `/projects/:id/delivery` (US1, US2, US3, US7).

**Independent test**: approve the seeded submitted project, open Delivery as the client: one active agent with link and widget code; change the settings, rotate the key, write a review; as the builder, only the review part is visible.

**First pull request (T001 to T009, merge before noon 25/11)**: these tasks are mergeable on their own; AF-79 and AF-81 build on the tables. `app/main.py` already includes `delivery/router.py` and calls `delivery/events.py` `register_handlers()` after `agents`, so no change is needed there.

### Tests for the tables and the approval handler

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

- [X] T001 [US1] Create fixtures in `backend/tests/modules/delivery/conftest.py`: an approved project with an `APPROVED` version (through `ProjectService` and the agents seed helpers, never by writing other modules' tables), its deployment, the client, the builder and a stranger with auth headers, and a helper that reads committed rows; reuse the helpers of `backend/tests/conftest.py`.
- [X] T002 [P] [US1] Write `backend/tests/modules/delivery/test_tables.py`: after `alembic upgrade head` the four tables exist; inserting a second deployment for the same `project_id`, a duplicate `public_key`, a duplicate `token_hash` or a second review with the same `(project_id, reviewer_id)` fails; `status` outside `ACTIVE`/`PAUSED`, `channel` outside `LINK`/`WIDGET`, `role` outside `USER`/`AGENT`, `rating` outside 1–5 and `last_issue` outside `OUT_OF_CREDIT`/`DAILY_LIMIT`/`GLOBAL_LIMIT` are rejected; `prompt_tokens` and `completion_tokens` accept null.
- [X] T003 [P] [US1] Write `backend/tests/modules/delivery/test_project_approved.py`: `ProjectService.approve` creates exactly one `ACTIVE` deployment bound to the latest version and the project's client, with a key matching `^agt_[A-Za-z0-9_-]{22}$`, welcome message "Hi! How can I help you?", `daily_message_limit` 200 and empty `allowed_origins`; with `HOSTED_MAX_DAILY_LIMIT=50` the new deployment starts at 50 (research R15); an administrator's `resolve_dispute(..., "RELEASE")` does the same; publishing `ProjectApproved` twice leaves one row; a handler failure rolls back the approval.
- [X] T004 [P] [US1] Write `backend/tests/modules/delivery/test_seed.py`: running the seed twice creates one deployment for project `uuid5(NAMESPACE_URL, "agentforge:project:client1-builder2")` and one conversation with `handoff_requested = true`.

### Implementation of the tables and the approval handler

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

- [X] T005 [US1] Create the migration `backend/migrations/versions/<date>-<rev>_delivery_create_deployments_conversations_and_reviews.py` with message "delivery: create deployments, conversations and reviews": `deployments` (`project_id` unique; `public_key` unique; `status` "`CHECK (status IN ('ACTIVE','PAUSED'))`"; `welcome_message` "1 to 300 characters"; `allowed_origins text[]` "Up to 10"; `daily_message_limit`, `answers_today`, `usage_date date`, `total_answers`, `total_charged_cents bigint`; `last_issue` "`CHECK (last_issue IN ('OUT_OF_CREDIT','DAILY_LIMIT','GLOBAL_LIMIT'))` or null", `last_issue_at`), `visitor_conversations` (`token_hash` unique, `channel` "`CHECK (channel IN ('LINK','WIDGET'))`", `parent_origin` nullable, `message_count`, `handoff_requested`, `last_message_at`; index `(deployment_id, last_message_at DESC)`), `visitor_messages` (`role` "`CHECK (role IN ('USER','AGENT'))`", `content`, `skill_key`, `citations jsonb`, `actions jsonb`, `handoff`, `charged_cents bigint` nullable, `prompt_tokens int` nullable, `completion_tokens int` nullable; index `(conversation_id, created_at)`), `reviews` (`rating` "`CHECK (rating BETWEEN 1 AND 5)`", `comment` "Null or up to 1,000 characters", unique `(project_id, reviewer_id)`, index `(reviewee_id, created_at DESC)`); every foreign key indexed; `created_at`/`updated_at` per data-model.md Section 1; a working `downgrade`.
- [X] T006 [US1] Write the four SQLAlchemy models in `backend/app/modules/delivery/models.py` matching T005 exactly (`alembic check` reports no drift).
- [X] T007 [US1] Add deployment queries to `backend/app/modules/delivery/repository.py`: `insert_deployment_if_missing(project_id, ...)` (no-op when a row exists), `get_deployment_by_project(project_id, for_update=False)`, `get_deployment_by_public_key(public_key)`.
- [X] T008 [US1] Implement the `ProjectApproved` handler in `backend/app/modules/delivery/events.py` (`register_handlers` subscribes it): `AgentService.get_latest_version`, then `insert_deployment_if_missing` with `public_key = "agt_" + secrets.token_urlsafe(16)`, the client from the event, defaults of T003 (research R8).
- [X] T009 [US1] Implement `backend/app/modules/delivery/seed.py` (research R12): the deployment of the seeded approved project with the key `agt_` + the unpadded base64url of the 16 bytes of `uuid5(NAMESPACE_URL, "agentforge:deployment:client1-builder2")` (22 characters, matching `^agt_[A-Za-z0-9_-]{22}$`), and one finished `WIDGET` conversation from `https://lansbakery.vn` with one question, one answer and one handoff answer; idempotent; run T002 to T004.

### Tests for management and reviews

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

- [X] T010 [P] [US2] Write `backend/tests/modules/delivery/test_deployment_api.py` for endpoints 1–3 of the contract: the client gets the `Deployment` with `chatUrl` "`<PUBLIC_APP_URL>/a/<publicKey>`", the one-line `widgetSnippet`, `answerPriceCents` from `HOSTED_ANSWER_PRICE_CENTS` and `answersToday` 0 when `usage_date` is not today; the builder, an administrator and a stranger get `NOT_FOUND`; before approval `NOT_FOUND`; `PATCH` accepts `status`, `welcomeMessage` "1–300", `allowedOrigins` "≤ 10 matching `^https://[a-z0-9.-]+(:[0-9]+)?$`", `dailyMessageLimit` "1 to `min(HOSTED_MAX_DAILY_LIMIT, 1000)`" and returns `VALIDATION_FAILED` with the field for each violation; with `HOSTED_MAX_DAILY_LIMIT=50`, 50 is accepted and 51 returns `VALIDATION_FAILED` on `dailyMessageLimit` (research R15); pausing keeps counters and `last_issue`; `rotate-key` returns a new key and `get_deployment_by_public_key(old)` returns nothing.
- [X] T011 [P] [US3] Write `backend/tests/modules/delivery/test_conversations_api.py` for endpoints 4–5: newest first by `last_message_at`; default page size 20, maximum 100; `handoffRequested=true` filter; messages in order with citations and `handoff`, and **no** `actions` field in the response (`VisitorMessage` in `openapi.yaml`, research R16); reading the stored rows directly shows `actions` as `[{actionKey, ok}]` only; a conversation of another deployment returns `NOT_FOUND`; the builder and a stranger get `NOT_FOUND`.
- [X] T012 [P] [US7] Write `backend/tests/modules/delivery/test_reviews_api.py` for endpoints 11–13: the client reviews the builder and `UserService.record_rating` updates `ratingAvg` and `ratingCount`; the builder reviews the client and no builder rating changes; a second review returns `REVIEW_ALREADY_SUBMITTED`; a review on a non-approved project returns `PACKAGE_NOT_AVAILABLE`; rating outside 1–5 or comment over 1,000 characters returns `VALIDATION_FAILED`; a stranger gets `NOT_FOUND`; an administrator can list project reviews; `GET /users/{id}/reviews` is newest first, paged, and `NOT_FOUND` for an unknown user; every review endpoint called without a token returns 401 `UNAUTHENTICATED` (forbidden case, constitution X).

### Implementation of management and reviews

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

- [X] T013 [US2] Create `backend/app/modules/delivery/schemas.py` with `DeploymentOut`, `DeploymentUpdate`, `VisitorConversationOut`, `VisitorMessageOut`, `ReviewInput`, `ReviewOut`, matching the `openapi.yaml` schemas `Deployment`, `DeploymentUpdate`, `VisitorConversation`, `VisitorMessage`, `ReviewInput`, `Review` field by field (camelCase aliases).
- [X] T014 [US3] Add the management and review queries to `backend/app/modules/delivery/repository.py`: update and rotate a deployment, page conversations with the handoff filter, list messages of a conversation of a given deployment, insert a review (unique violation surfaced), list reviews of a project and page reviews of a reviewee.
- [X] T015 [US2] Implement `DeploymentService` in `backend/app/modules/delivery/service.py`: `get`, `update`, `rotate_key`, `list_conversations`, `list_messages`, each starting with `ProjectService.require_member` and `client_id == user.id`, otherwise `NOT_FOUND` (research R7); `update` rejects a `dailyMessageLimit` above `min(HOSTED_MAX_DAILY_LIMIT, 1000)` with `VALIDATION_FAILED` (research R15).
- [X] T016 [US7] Implement `ReviewService` in `backend/app/modules/delivery/service.py`: project must be `APPROVED` (`PACKAGE_NOT_AVAILABLE`), reviewee is the other member, duplicate maps to `REVIEW_ALREADY_SUBMITTED`, a client review calls `UserService.record_rating` in the same transaction; names through `UserService.get_users`.
- [X] T017 [US2] Add endpoints 1–5 and 11–13 of the contract to `backend/app/modules/delivery/router.py` with `get_current_user`; run T010 to T012.

### Tests for the delivery page

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

M1 and M3 approved the Delivery layout in [PR #107](https://github.com/nvtoan0201-swe/agentforge/pull/107). The agreed placements are recorded in the UI design guide, section 7.

- [X] T018 [US1] Write `frontend/tests/modules/delivery/DeliveryPage.test.tsx` with MSW: the client sees status, link and widget code with copy buttons, no weekly figures and no first-question preview (research R11), the usage values and the last-issue message in the place agreed for R11, the conversation list with the handoff filter and one opened conversation; pause/resume toggles the button; the settings form shows `VALIDATION_FAILED` details under each field; rotate asks for confirmation; Download package requests endpoint 10; the review form sends 1–5 stars and shows `REVIEW_ALREADY_SUBMITTED`; the builder sees only the review part; `NOT_FOUND` shows the not-found state.

### Implementation of the delivery page

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

- [X] T019 [P] [US1] Add hooks to `frontend/src/modules/delivery/api.ts` with the shared client: `useDeployment`, `useUpdateDeployment`, `useRotateKey`, `useConversations`, `useConversationMessages`, `useProjectReviews`, `useWriteReview`, and `downloadPackage` (blob download with the file name of `Content-Disposition`).
- [X] T020 [P] [US2] Add Zod schemas to `frontend/src/modules/delivery/schemas.ts` for the settings form (welcome 1–300, up to 10 origins matching `^https://[a-z0-9.-]+(:[0-9]+)?$`, limit 1–1,000) and the review form (rating 1–5, comment ≤ 1,000).
- [X] T021 [P] [US1] Generate `frontend/src/modules/delivery/pages/delivery.css` from the Delivery board with `frontend/scripts/ui-port`, scoped `.af .pg-delivery` inside `@layer components`.
- [X] T022 [P] [US1] Create the components in `frontend/src/modules/delivery/components/`: `ShareCard.tsx` (widget code and link with copy, rotate key with `ConfirmDialog`), `UsageCards.tsx` (three stat cards and the last-issue message), `SettingsForm.tsx`, `ConversationList.tsx` (list, handoff filter, messages of the selected conversation), `ReviewForm.tsx`; board classes only. Board content without API data is left out; `UsageCards`, `SettingsForm`, rotate key, Resume and the last-issue message are placed only as agreed by M1 and M3 for research R11 (agreement recorded on the pull request before this task starts).
- [X] T023 [US1] Replace `frontend/src/modules/delivery/pages/DeliveryPage.tsx` with the page of the Delivery board (`className="pg-delivery"` on `<main>`): header with status badge, Pause/Resume and Download package; client sees all components, builder sees only `ReviewForm`; take a 1440 px screenshot of the page with mocked data next to `docs/analysis-and-design/ui-design/previews/Delivery.png` and attach both to the pull request (`ui-design/README.md` Section 5); run T018, `npx tsc -b`, `npx eslint .`, `npx prettier --check .`, `npx vitest run`, and the backend checks of [quickstart.md](quickstart.md).

## Phase 2: AF-79 Hosted chat backend

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**Goal**: visitors get grounded answers through the public endpoints, live actions call real https APIs safely, and each answer is charged exactly once with its token counts (US4, US5, US8).

**Independent test**: with the seeded deployment, start a conversation and send a question through the public API: one answer, client −5 cents, platform +5 cents, two messages with token counts; drain the client's wallet and ask again: `DEPLOYMENT_UNAVAILABLE` and `last_issue = OUT_OF_CREDIT`.

**Depends on**: T005 to T009 merged. T024 to T032 (shared code) can start at once.

### Tests for the shared changes

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- [X] T024 [P] [US4] Extend `backend/tests/shared/test_net.py` for `require_public_action_url` and `call_action`: `http://`, `localhost`, `10.0.0.1`, `169.254.169.254` and a name resolving to a private address raise `ActionCallError` before any connection, **also with `NET_ALLOW_PRIVATE_HOSTS=true`** (the override never applies to actions, research R4); a resolver that returns a public address at check time and a private one afterwards cannot make the call reach the private address; a connection whose peer address differs from the checked one is stopped before the request is sent; a 3xx answer is refused (research R1); a body over 5 MB is cut off and refused; connect and read timeouts raise `ActionCallError`; the connection goes to the checked address with the original `Host` and SNI (research R4); `GET` sends parameters as query, `POST` as JSON. No network: a fake `httpcore` network backend sits under the real pinned transport, so the pinning and the peer check are exercised (an httpx mock transport would replace them).
- [X] T025 [P] [US8] Write `backend/tests/shared/ai/test_token_usage.py`: `FakeChatModel` returns fixed token counts; `LiveChatModel` with a stub client reads `response.usage`, adds the counts of the JSON-repair call, keeps `None` when usage is missing, and logs one line per call with task and counts but no message text on the platform key and none on a builder key; `agent_core.answer_question` sums all calls (routing, two actions, final step) and returns `None` when any call has no count.
- [X] T026 [P] [US4] Write `backend/tests/modules/agents/test_runtime_live.py`: `AgentRuntime.answer(mode="LIVE")` runs actions through `call_action` (patched), reports `ActionCallError` to the model as `{"error": "unavailable"}`, stores `ActionUse(ok=False)`, and returns `prompt_tokens`/`completion_tokens`; `mode="TEST"` still returns mock responses with no call; in `LIVE` mode no database transaction is open during any model call or action call (a stub model and a stub executor assert that no connection of the test engine is in a transaction), and the configuration and each document search use their own short units (research R2).

### Implementation of the shared changes

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- [X] T027 [US4] Add `ActionCallError`, `require_public_action_url(url)` and `call_action(method, url, parameters)` to `backend/app/shared/net.py` (research R1, R4): a strict check with no `NET_ALLOW_PRIVATE_HOSTS` override (the existing `require_public_https_url` keeps the override for the builder preview only), connect to a checked address with `sni_hostname`, verify the connected peer address (`network_stream` `server_addr`) before sending, `follow_redirects=False`, 5 s connect and 10 s read timeouts, stream at most 5 MB, return parsed JSON or text; reviewed by M1.
- [X] T028 [P] [US8] Add `prompt_tokens: int | None = None` and `completion_tokens: int | None = None` to `ChatResult` in `backend/app/shared/ai/protocol.py` (standard library only).
- [X] T029 [P] [US8] Return fixed token counts from `FakeChatModel` in `backend/app/shared/ai/fake.py`.
- [X] T030 [US8] Read `response.usage` in `backend/app/shared/ai/live.py`, sum the repair call into the same `ChatResult`, and log one line per call on the platform key only (one `logger.info` line "AI call: task=<task> prompt_tokens=<n> completion_tokens=<n>"; the counts are in the message because the log format does not print `extra` fields; no content).
- [X] T031 [US8] Sum token counts over all calls of one answer in `backend/app/shared/ai/agent_core.py` and expose them on `AgentReply` (standard library only, still runnable inside `run_agent.py`).
- [X] T032 [US4] Implement `LIVE` mode in `AgentRuntime` and add `prompt_tokens`/`completion_tokens` to `AgentAnswer` in `backend/app/modules/agents/service.py`: a `_live_action` executor calling `call_action` with the action's configured method and URL, mapping `ActionCallError` to `ActionOutcome(ok=False, response={"error": "unavailable"})`; the platform model (`get_chat_model`); in `LIVE` mode the runtime takes no request session: it loads the version configuration in its own `session_scope()` and closes it, and the search callback opens and closes a short unit for each search, so no transaction is open while the model or an action runs (research R2); run T024 to T026; reviewed by M3.

### Tests for the public endpoints

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- [X] T033 [P] [US4] Write `backend/tests/modules/delivery/test_public_agent_api.py` for endpoints 6–8: the card with `available` false when paused, out of credit or over a daily limit, never the reason; unknown or rotated key → `DEPLOYMENT_NOT_FOUND`; start conversation returns id, token and `messageLimit` 50, stores only the SHA-256 of the token, records `channel` and `parentOrigin`; widget origin not in a non-empty list → `DEPLOYMENT_ORIGIN_NOT_ALLOWED`; `LINK` always allowed; paused → `DEPLOYMENT_UNAVAILABLE`; history with the right token, `CONVERSATION_NOT_FOUND` with a wrong one; an `Authorization` header changes nothing and no cookie is set; the 31st request per minute from one IP → `RATE_LIMITED`.
- [X] T034 [P] [US5] Write `backend/tests/modules/delivery/test_visitor_messages_api.py` for endpoint 9: each of the six checks in order (paused; origin; 50 messages → `CONVERSATION_MESSAGE_LIMIT`; daily limit → `DAILY_LIMIT`; `HOSTED_GLOBAL_DAILY_LIMIT` → `GLOBAL_LIMIT`; `can_pay` false → `OUT_OF_CREDIT`) with the right code and the right `last_issue`, and none for the first three; a success debits exactly `HOSTED_ANSWER_PRICE_CENTS`, credits `USAGE_REVENUE`, stores USER and AGENT rows (AGENT with `charged_cents` and token counts), updates counters and `last_message_at`, clears `last_issue`; a handoff sets `handoff_requested`; after an answer that used a live action, the AGENT row stores `actions` as `[{actionKey, ok}]` only and no response body (FR-009); `answers_today` restarts when `usage_date` is yesterday; model error or timeout stores and charges nothing; draining the wallet after the checks makes the charge fail, discards the answer and records `OUT_OF_CREDIT`; the 11th message per minute in one conversation → `RATE_LIMITED`.
- [X] T035 [P] [US5] Write `backend/tests/modules/delivery/test_charge_concurrency.py` with two sessions: two messages at once when one answer is left today → exactly one answer and one charge; two agents at once when one answer is left platform-wide → exactly one (research R3); two messages of the same conversation at once when it has 49 visitor messages → exactly one stored, the other `CONVERSATION_MESSAGE_LIMIT`; while a stubbed model is answering, another session pauses the agent, rotates the key, or removes the conversation's origin from a non-empty `allowedOrigins` → the answer is discarded with `DEPLOYMENT_UNAVAILABLE`, `DEPLOYMENT_NOT_FOUND` and `DEPLOYMENT_UNAVAILABLE` respectively, and the ledger, the messages, `answers_today`, `total_answers`, `total_charged_cents` and `message_count` are exactly as before; after all runs of the file, the client's total `USAGE_CHARGE`, the number of stored AGENT rows times `HOSTED_ANSWER_PRICE_CENTS`, and the platform's total `USAGE_REVENUE` are equal (SC-001).

### Implementation of the public endpoints

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- [X] T036 [US4] Append `PublicAgentOut`, `ConversationStartInput`, `ConversationStartedOut` and `VisitorMessageInput` (content 1–2,000) to `backend/app/modules/delivery/schemas.py`, matching `PublicAgent`, `ConversationStart`, `ConversationStarted` of `openapi.yaml`.
- [X] T037 [US4] Create `backend/app/modules/delivery/public_deps.py`: `get_deployment_by_public_key` (`DEPLOYMENT_NOT_FOUND`) and `get_visitor_conversation` (SHA-256 of `X-Conversation-Token` compared with `hmac.compare_digest`, `CONVERSATION_NOT_FOUND`).
- [X] T038 [US5] Create `backend/app/modules/delivery/chat_repository.py`: lock a deployment row, platform answers today (sum of `answers_today` where `usage_date` is today), `pg_advisory_xact_lock` on one fixed key, insert a conversation, insert the USER and AGENT messages, update counters and `last_issue`.
- [X] T039 [US5] Implement `VisitorChatService` in `backend/app/modules/delivery/chat_service.py` with the four steps of research R2: (1) checks in the order of the contract in a short read unit that returns plain values, writing `last_issue` in its own short unit for checks 4–6; (2) `AgentRuntime.answer(mode="LIVE")` with the last 10 turns and **no transaction open**; (3) one transaction that locks the deployment row, then the conversation row, takes the platform lock, re-checks a to g of the contract (key still current, `ACTIVE`, origin, `message_count < 50`, agent and platform daily limits, `UsageService.charge_answer`), stores both messages with tokens and updates the counters; (4) any failed re-check rolls the transaction back, writes `last_issue` for e to g in its own short unit, and raises the code of the contract table.
- [X] T040 [US4] Create `backend/app/modules/delivery/public_router.py` with endpoints 6–9 under `/public/agents`, no auth dependency, `limit_per_ip(PUBLIC_CHAT_PER_IP)` on 7 and 9 and `limit_per_conversation(PUBLIC_CHAT_PER_CONVERSATION)` on 9; endpoint 9 opens its own units through `VisitorChatService` instead of `get_db`.
- [X] T041 [US4] Append `router.include_router(public_router.router)` to `backend/app/modules/delivery/router.py`; run T033 to T035 and `backend/tests/shared/test_route_auth.py`.
- [ ] T042 [US8] Measure 20–30 hosted answers with `AI_MODE=live` (questions with an action, a handoff and Vietnamese text), record for each answer its platform processing time (request time minus the time spent in model and action calls) and check that the maximum is under 10 s (SC-005); add the average and maximum tokens and cost per answer, and the maximum processing time, to the table of `docs/analysis-and-design/architecture.md` Section 5.3 and remove the `TODO (AF-79)` line; if no live key is available, tell M1 before the evening of 25/11 and keep the estimate. Run the backend checks of [quickstart.md](quickstart.md).

## Phase 3: AF-80 Public chat page and widget

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M3 - Nguyễn Thế Phát

**Goal**: visitors chat on `/a/:publicKey` or through the one-line widget on any website, without the client's session (US4, US1).

**Independent test**: with MSW (or the Prism mock), open `/a/agt_…`, ask a question, reload and see the history; open a static page with the widget `<script>` and see the button and the embedded chat without header.

**Depends on**: the contract only; can start at once with MSW and switch to the real backend after T041.

### Tests

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M3 - Nguyễn Thế Phát

- [X] T043 [P] [US4] Write `frontend/tests/modules/delivery/PublicChatPage.test.tsx` with MSW: name and welcome message; the first question starts a conversation and stores id and token in `localStorage` under a key containing the public key; a reload loads the history with `X-Conversation-Token`; answers show "Source: <file name>"; `DEPLOYMENT_UNAVAILABLE` shows "This assistant is temporarily unavailable."; `CONVERSATION_MESSAGE_LIMIT` offers a new conversation; `CONVERSATION_NOT_FOUND` starts a new one; `DEPLOYMENT_NOT_FOUND` shows the not-found state; requests carry no `Authorization` header and use `credentials: "omit"` even when a user is signed in; `?embed=1&origin=https://shop.example` hides the header and starts a `WIDGET` conversation with that `parentOrigin`.
- [X] T044 [P] [US1] Write `frontend/tests/widget/widget.test.ts`: loading the script with `data-agent="agt_…"` adds one round button at the bottom right; clicking it opens an iframe on `/a/agt_…?embed=1&origin=<page origin>` and clicking again closes it; the script makes no network request.

### Implementation

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M3 - Nguyễn Thế Phát

- [X] T045 [P] [US4] Create `frontend/src/shared/api/publicClient.ts` exporting `publicApi`: `createClient<paths>` from `openapi-fetch` with `apiBaseUrl()`, `credentials: "omit"`, no token and no refresh, errors turned into `ApiError` (research R9), reviewed by M3; then create `frontend/src/modules/delivery/publicApi.ts` with the hooks `usePublicAgent`, `useStartConversation`, `useVisitorMessages`, `useSendVisitorMessage` that use `publicApi`.
- [X] T046 [P] [US4] Create `frontend/src/modules/delivery/publicStorage.ts`: read, save and clear `{conversationId, conversationToken}` per public key in `localStorage`, wrapped in try/catch so private windows still work.
- [X] T047 [P] [US4] Generate `frontend/src/modules/delivery/pages/public-chat.css` from the PublicChat board with `frontend/scripts/ui-port`, scoped `.af .pg-publicchat`.
- [X] T048 [US4] Replace `frontend/src/modules/delivery/pages/PublicChatPage.tsx` with the PublicChat board: header (hidden with `embed=1`), messages, source notes, input, neutral unavailable message, new-conversation offer; take a 1440 px screenshot next to `docs/analysis-and-design/ui-design/previews/PublicChat.png` and attach both to the pull request (`ui-design/README.md` Section 5).
- [X] T049 [US1] Replace `frontend/src/widget/widget.ts`: read `data-agent` from its own `<script>`, add the round button bottom right, toggle an iframe on `<app origin>/a/<key>?embed=1&origin=<location.origin>`; no imports, no API call.
- [ ] T050 [US1] Mark the Delivery and PublicChat rows as Done in `docs/analysis-and-design/ui-design/README.md` Section 2 after AF-78 has merged, and record in Section 7 the placements agreed for research R11; run T043, T044, `npx tsc -b`, `npx eslint .`, `npx prettier --check .`, `npx vitest run` and `npx vite build` (must produce `dist/widget.js`).

## Phase 4: AF-81 Agent package

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**Goal**: the client of an approved project downloads a ZIP that runs the agent with their own key and no platform connection (US6).

**Independent test**: download the package of the seeded approved project, unzip it, run `run_agent.py --question "…"` with the fake model: it answers; the ZIP has six items and no key.

**Depends on**: T005 to T009 merged (deployment not needed, only project and version), and **T027 merged**, because the runner copies the outbound action rules of `shared/net.py` (research R4, R14); T031 too if `agent_core.py` changes land first (the package copies the current file).

### Tests

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- [X] T051 [P] [US6] Write `backend/tests/modules/agents/test_knowledge_chunks.py`: `AgentService.get_knowledge_chunks(version_id)` returns every chunk of the version's agent-level and skill documents with file name, index, content and a 384-value embedding, and nothing from other projects or removed documents of other versions.
- [X] T052 [P] [US6] Write `backend/tests/modules/delivery/test_package.py`: a non-approved project → `PACKAGE_NOT_AVAILABLE`; the builder and a stranger → `NOT_FOUND`; the ZIP is named "`<agent-name>-v<n>.zip`" and contains exactly `agent.json`, `knowledge/`, `run_agent.py`, `requirements.txt`, `.env.example`, `README.md`; `agent.json` equals the version's configuration; `knowledge/index.json` has every chunk and the embedding model name; `requirements.txt` pins `openai`, `fastembed`, `numpy`, `httpx`, `python-dotenv` at versions that support Python 3.10 (not the `uv.lock` versions, research R14); `.env.example` lists only `AI_BASE_URL`, `AI_API_KEY`, `AI_MODEL` without values; no file contains the values of `AI_API_KEY`, `JWT_SECRET` or `AI_KEY_ENCRYPTION_KEY`; unzipped into a temporary folder, a Python 3.10 environment created with `uv venv --python 3.10` installs `requirements.txt` and runs `python run_agent.py --question "When are you open?"` with the fake model, which exits 0 and prints an answer; the copied files parse with `ast.parse(..., feature_version=(3, 10))`; the runner's copy of `require_public_action_url` refuses `localhost` and `10.0.0.1`.

### Implementation

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- [X] T053 [US6] Add the chunk query of a version's documents to `backend/app/modules/agents/repository.py`.
- [X] T054 [US6] Add `IndexedChunk` and `AgentService.get_knowledge_chunks` to `backend/app/modules/agents/service.py` (research R6); run T051; reviewed by M3.
- [X] T055 [P] [US6] Create `backend/app/modules/delivery/package/runner_cli.py`: terminal chat and `--question`, `.env` loading, search over `knowledge/index.json` with fastembed and numpy, live actions through the copies of `require_public_action_url` and `call_action` from `shared/net.py` (no override), standard `ChatModel` on the client's provider.
- [X] T056 [P] [US6] Create `backend/app/modules/delivery/package/templates/README.md`, `.env.example` and `requirements.txt` as described in `architecture.md` Section 5.2 (README in plain English: Python 3.10 or newer, install, `.env`, both run modes); `requirements.txt` pins versions of the five runner packages whose published metadata supports Python 3.10 (research R14).
- [X] T057 [US6] Create `backend/app/modules/delivery/package/builder.py`: build the ZIP in memory with `agent.json`, the version's files and `index.json` in `knowledge/`, `run_agent.py` assembled from `shared/ai/protocol.py`, `shared/ai/agent_core.py`, `require_public_action_url`, `call_action` and their constants from `shared/net.py`, and `runner_cli.py` with the internal imports removed, and the three templates.
- [X] T058 [US6] Create `backend/app/modules/delivery/package_router.py` with endpoint 10 (`get_current_user`, client only, `APPROVED` only, `Content-Disposition` attachment), and append `router.include_router(package_router.router)` to `backend/app/modules/delivery/router.py`; run T052 and the backend checks of [quickstart.md](quickstart.md).

## Dependencies & Execution Order

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

```mermaid
flowchart LR
    A1["AF-78 T001–T009<br/>tables, handler, seed"] --> A2["AF-78 T010–T023<br/>management, reviews, page"]
    A1 --> B2["AF-79 T033–T042<br/>public endpoints"]
    B1["AF-79 T024–T032<br/>net.py, tokens, LIVE"] --> B2
    A1 --> D1["AF-81 T051–T058<br/>package"]
    B1 -->|"T027 net.py rules, agent_core.py copied"| D1
    C1["AF-80 T043–T050<br/>public page, widget"] -. "real API after T041" .-> B2
```

*Figure 1: Order of work. Solid arrows must be merged first; dotted arrows only affect the final check.*

- **25/11 noon**: AF-78 T001–T009 merged (pa4-common.md Section 3).
- **25/11 evening**: AF-78, AF-79 merged.
- **26/11 noon (code freeze)**: AF-80, AF-81 merged.
- Within a phase, tests come before the code they cover; tasks on the same file run one after the other.

## Parallel Examples

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

```text
# AF-78: T002, T003, T004 together after T001; T010, T011, T012 together; T019–T022 together, then T023
# AF-79: T024, T025, T026 together; T028 and T029 together; T033, T034, T035 together
# AF-80: T043 and T044 together; T045, T046, T047 together
# AF-81: T051 and T052 together; T055 and T056 together
# Across phases: AF-79 T024–T032 and AF-80 start on 24/11 evening, before AF-78 T001–T009 merge
```

## Implementation Strategy

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **MVP for the demo**: AF-78 T001–T017 and AF-79 give a hosted agent that answers and charges (US1, US4, US5); the delivery page and the public page make it visible.
- **Increments**: settings and conversations (US2, US3), reviews (US7), the package (US6). Each phase has its own independent test above.
- **Totals**: 58 tasks: AF-78 23, AF-79 19, AF-80 8, AF-81 8. By story: US1 17, US2 5, US3 2, US4 14, US5 4, US6 8, US7 2, US8 6 (the review form of US7 is built inside the US1 page tasks T018, T022 and T023).
