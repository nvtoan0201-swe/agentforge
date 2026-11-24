# Research: Hosted Agents, Package Download and Reviews (009)

Each decision below was checked against the design documents and the code merged on `main` on 2026-11-24 (commit `c7db664`). Where a document and the code disagree, the decision says which one is followed and why.

## R1. Redirects of live API actions

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Decision**: the HTTP client for live actions in `shared/net.py` does not follow redirects. A 3xx answer counts as a failed action (`{"error": "unavailable"}` for the model).
- **Rationale**: the Prompt Plan and `code/009-delivery.md` 9.3 ask for "no redirects", and the required test lists "redirect" among the blocked cases. `architecture.md` Section 5 and Vision Document 6.3 allow at most 2 redirects with every target checked. Refusing all redirects satisfies the Vision rule (no unchecked target is ever reached) and removes the redirect-target check entirely. The builder-preview client already uses `follow_redirects=False`.
- **Alternatives considered**: follow up to 2 redirects and check each target; more code and a wider attack surface for no demonstrated need. **For M1**: if the team prefers the documented "at most 2 redirects", only `shared/net.py` changes; the spec and tasks stay the same.

## R2. Transactions of a visitor message

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Decision**: `POST /public/agents/{publicKey}/conversations/{conversationId}/messages` does not use the request-wide session of `get_db`. Its service opens three short units with `shared.db.session_scope()`:
  1. **Checks** (read only, no locks): the six checks of FR-013 in order. When check 4, 5 or 6 fails, a separate short unit writes `last_issue` and `last_issue_at` and commits, then the request raises `DEPLOYMENT_UNAVAILABLE`.
  2. **Answer**: `AgentRuntime.answer(mode="LIVE")` with a read-only session for the version and the document search. No row is locked and nothing is written, so no lock is held while the model and the live actions run.
  3. **Charge** (one transaction): lock the deployment row (`SELECT ... FOR UPDATE`), take the platform-wide lock of R3, re-check checks 4 and 5, `UsageService.charge_answer`, insert the USER and AGENT messages, update the counters and the conversation, clear `last_issue`, commit. If the re-check fails or `charge_answer` raises `WALLET_INSUFFICIENT_BALANCE`, roll back, record `last_issue` in a separate short unit, and raise `DEPLOYMENT_UNAVAILABLE`.
- **Rationale**: `session_scope` rolls back everything on an exception (`shared/db.py`), so a `last_issue` written in the same transaction as the error would be lost. A request-wide transaction would also stay open during the model call, which `sequence-diagrams.md` Section 7 and the "Lỗi hay gặp" list forbid. Lock order is always deployment row, platform lock, wallets (inside `charge_answer`), so two requests cannot deadlock.
- **Alternatives considered**: write `last_issue` and return a normal response instead of raising; this breaks the error contract of `openapi.yaml` (409 `DEPLOYMENT_UNAVAILABLE`).

## R3. Global daily limit under concurrency

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Decision**: today's platform total is the sum of `answers_today` over deployments whose `usage_date` is today (UTC). In the charge transaction, after locking the deployment row, the service takes a PostgreSQL transaction-level advisory lock on one fixed key (`pg_advisory_xact_lock`) before re-reading that sum. The lock is released at commit or rollback.
- **Rationale**: the per-agent limit is safe with the row lock alone, but two different agents could both pass a global re-check at the same moment. One advisory lock serialises only the few milliseconds of the charge step, needs no new table, and keeps `HOSTED_GLOBAL_DAILY_LIMIT` exact, which matters because it protects the team's real AI budget.
- **Alternatives considered**: a platform counter row (a new table that the data model does not list); accepting a small overshoot (simpler, but the limit would no longer be exact).

## R4. DNS resolution and the connection of a live action

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Decision**: `shared/net.py` resolves the host once, rejects the call if any address is not global (`require_public_https_url` already does this), and then connects to the checked address, sending the original host name as `Host` and as the TLS server name (httpx `sni_hostname` request extension). Timeouts: 5 s connect, 10 s read. The body is read in chunks and the call stops at 5 MB. The result passed to the model is cut to 4,000 characters by `agent_core`.
- **Rationale**: Vision Document 6.3 asks for protection against SSRF and DNS rebinding. Checking a name and then letting the HTTP library resolve it again leaves a window in which the name can point to a private address. Pinning the checked address closes it without a new library (httpx is already installed, `architecture.md` Section 4.2).
- **Alternatives considered**: resolve and check only (rebinding window remains); a proxy service (new infrastructure).

## R5. Token usage through the AI gateway

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Decision**:
  - `ChatResult` in `shared/ai/protocol.py` gets `prompt_tokens: int | None = None` and `completion_tokens: int | None = None`.
  - `LiveChatModel.complete` reads `response.usage` of every provider call and adds the counts of the JSON-repair call, if any, to the same result. When the provider sends no usage, the fields stay `None`.
  - `FakeChatModel` returns fixed counts, so tests can check the sums.
  - `agent_core.answer_question` adds the counts of all calls of one answer (routing, answer steps, final step) into `AgentReply`; a `None` in any call makes the total `None`, so an incomplete count is never stored as a real one.
  - `AgentAnswer` in `agents/service.py` carries `prompt_tokens` and `completion_tokens`.
  - `LiveChatModel` writes one log line per provider call on the platform key (task, prompt and completion tokens, no text). Calls on a builder's key (`credentials` given) are not logged, because the platform does not pay for them.
- **Rationale**: `protocol.py` and `agent_core.py` must keep importing only the standard library, because they are copied into `run_agent.py`; optional integer fields keep that true and do not break the exported runner. Summing in `agent_core` is the only place that sees every call of one answer.
- **Alternatives considered**: summing in `delivery` (it cannot see the individual calls); storing per-call rows (no table for it in the data model).

## R6. Missing interface for the package index

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Decision**: add one method to the public interface of `agents`: `AgentService.get_knowledge_chunks(db, version_id) -> list[IndexedChunk]`, where `IndexedChunk` has `document_id`, `file_name`, `chunk_index`, `content` and `embedding`. The task is in phase AF-81 and is reviewed by M3, the owner of `agents`. `modules.md` Section 5.4 already lists the method, together with the token fields of `AgentAnswer` (research R5): both were added in the AF-75 pull request, so that the interface is agreed before AF-79 and AF-81 implement it.
- **Rationale**: `knowledge/index.json` needs every chunk with its vector (`architecture.md` Section 5.2), and `delivery` may not read `document_chunks` (constitution VI). `AgentService.get_document_files` returns only the original files. Computing the vectors again in `delivery` would copy the chunking rules of `agents` and could produce an index that differs from the one the hosted agent uses.
- **Alternatives considered**: re-embed in `delivery` (duplicated logic, slower downloads); read `document_chunks` directly (breaks constitution VI).
- **Shared file**: `agents/service.py` is therefore edited by two phases: AF-79 changes `AgentRuntime` (LIVE mode, token counts) and AF-81 adds `get_knowledge_chunks` to `AgentService`. The two changes are in different classes; the second pull request rebases on the first.

## R7. Who may see the hosted agent

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Decision**: the five management endpoints and the package endpoint use `get_current_user`, then `ProjectService.require_member`, then require `project.client_id == user.id`. Any other caller (the builder, an administrator, a stranger) gets `NOT_FOUND`. The deployment endpoints also return `NOT_FOUND` before approval.
- **Rationale**: `openapi.yaml` lists only 200 and 404 (plus 400 and 409 where relevant) for these endpoints, never 403, and `api-conventions.md` 5.1 says resources a user may not see return `NOT_FOUND`. `auth-and-permissions.md` 3.3 gives these actions to the client only; administrators have no listed task that needs visitor conversations.
- **Alternatives considered**: `require_roles("CLIENT")`; it would answer 403 to builders, which the contract does not list.

## R8. Creating the deployment on approval

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Decision**: `delivery/events.py` subscribes to `ProjectApproved`. The handler calls `AgentService.get_latest_version(project_id)` and inserts one `ACTIVE` deployment bound to that version, with the project's `client_id`, a new key from `secrets.token_urlsafe(16)[:22]` prefixed with `agt_`, the default welcome message and a daily limit of 200. A unique index on `project_id` makes a repeated event harmless (the handler does nothing if a row exists).
- **Rationale**: `ProjectService._approve` publishes `ProjectApproved` for both the client's approval and an administrator's release (checked in `proposals/service.py`), so one handler covers both paths. `modules.md` Section 6 orders the subscribers `agents` first, then `delivery`; registration in `app.main` keeps that order so the version is already `APPROVED`. If the handler fails, the whole approval rolls back.
- **Alternatives considered**: create the deployment lazily on the first `GET /deployment`; this leaves the public link missing until the client opens the page and breaks "created automatically when the project is approved".

## R9. Public API client in the frontend

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Decision**: `frontend/src/modules/delivery/publicApi.ts` creates its own `openapi-fetch` client (`createClient<paths>`) with the generated types of `shared/api/schema`, `credentials: "omit"`, no access token and no refresh. It turns error bodies into `ApiError` with the existing helper of `shared/api/errors.ts`. The conversation ID and token are stored in `localStorage` under a key that contains the public key.
- **Rationale**: constitution VIII requires the API to be called with the generated types, and `frontend-architecture.md` 3.1 requires a client without `Authorization` or cookies. A second instance of the same generated client meets both. The shared `apiFetch` would attach the signed-in user's token, which `auth-and-permissions.md` 4.1 forbids on the public page.
- **Alternatives considered**: hand-written `fetch` calls (lose the generated types); the shared client (sends the user's token).

## R10. Location of frontend tests

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Decision**: frontend tests go in `frontend/tests/modules/delivery/` (one file per page) and `frontend/tests/widget/`.
- **Rationale**: prompt 6.1 and `pa4-common.md` Section 5 say "next to each page" (`frontend/src/modules/delivery/`), but `vite.config.ts` runs only `tests/**/*.test.{ts,tsx}`, so tests placed next to the page would never run. Every other module keeps its tests under `frontend/tests/modules/<module>/`. **For M1**: `pa4-common.md` Section 5 may need the same correction.
- **Alternatives considered**: change the Vitest `include` (a shared config change outside `delivery`).

## R11. Delivery board and the API

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Decision**: the page keeps the board's layout and shows only API data, following `ui-design/README.md` Sections 4 and 7:
  - the three stat cards show "Answers today" (with the daily limit), "Total answers" and "Total charged", because `Deployment` has no weekly figures;
  - a conversation row shows channel, website, message count, handoff badge and time, because `VisitorConversation` has no first-question text;
  - the controls the board does not draw (resume, settings form, rotate key with `ConfirmDialog`, last-issue message) are built from board classes in the position of the related board part: resume replaces "Pause agent", the settings form and the rotate button sit in the "Put it on your website" card, the issue message sits under the header.
- **Rationale**: the README forbids showing values the API does not return and asks to place real controls where the board shows the related content.
- **Alternatives considered**: add weekly counters to the API (a contract change outside this feature).

## R12. Seed data

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Decision**: `delivery/seed.py` creates the deployment of the seeded `APPROVED` project (`agentforge:project:client1-builder2`) directly, with a fixed public key derived from the seed key, and one finished visitor conversation with a handoff, so the delivery page and the public link can be demonstrated after `scripts/seed.py`. It is idempotent.
- **Rationale**: the seed approves the project without publishing `ProjectApproved`, so the handler of R8 does not run during seeding.
- **Alternatives considered**: publish the event from the proposals seed (changes another module's seed).
