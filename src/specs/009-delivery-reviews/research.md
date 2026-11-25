# Research: Hosted Agents, Package Download and Reviews (009)

Each decision below was checked against the design documents and the code merged on `main` on 2026-11-24 (commit `c7db664`), and revised on 2026-11-25 after M1's review of pull request #95 (R2, R4, R9 and R11 rewritten; R13 to R16 added). Where a document and the code disagree, the decision says which one is followed and why.

## R1. Redirects of live API actions

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Decision**: the HTTP client for live actions in `shared/net.py` does not follow redirects. A 3xx answer counts as a failed action (`{"error": "unavailable"}` for the model).
- **Rationale**: the Prompt Plan and `code/009-delivery.md` 9.3 ask for "no redirects", and the required test lists "redirect" among the blocked cases. `architecture.md` Section 5 and Vision Document 6.3 allow at most 2 redirects with every target checked. Refusing all redirects satisfies the Vision rule (no unchecked target is ever reached) and removes the redirect-target check entirely. The builder-preview client already uses `follow_redirects=False`.
- **Alternatives considered**: follow up to 2 redirects and check each target; more code and a wider attack surface for no demonstrated need. **For M1**: if the team prefers the documented "at most 2 redirects", only `shared/net.py` changes; the spec and tasks stay the same.

## R2. Transactions of a visitor message

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Decision**: `POST /public/agents/{publicKey}/conversations/{conversationId}/messages` does not use the request-wide session of `get_db`, and **no database transaction is open while the model or a live action runs**. The service works in four steps; each database step is a short `shared.db.session_scope()` that is committed or closed before the next step starts:
  1. **Checks** (read only): the six checks of FR-013 in order. When check 4, 5 or 6 fails, a separate short unit writes `last_issue` and `last_issue_at` and commits, then the request raises `DEPLOYMENT_UNAVAILABLE`. The step returns plain values (deployment ID, public key, client ID, version ID, conversation ID, the last 10 turns), not ORM rows bound to an open session.
  2. **Answer**: `AgentRuntime.answer(mode="LIVE")` receives no request session. It loads the version configuration in its own short unit and closes it; each document search inside `agent_core` opens another short unit, reads the chunks into plain values and closes it before the next model call. Model calls and live actions therefore always run with no transaction open (a read-only SQLAlchemy session would otherwise open one at its first query and keep it until it is closed).
  3. **Charge** (one transaction): lock the deployment row and then the conversation row (`SELECT ... FOR UPDATE`), take the platform-wide lock of R3, and check again everything that can change during inference: the deployment's `public_key` is still the one of the request (a rotation makes the answer invalid), `status` is `ACTIVE`, the conversation's origin is still allowed by the current `allowed_origins`, `message_count < 50`, the agent's daily limit and the global daily limit. Then `UsageService.charge_answer`, which checks the balance again under the wallet lock. Only then insert the USER and AGENT messages, increase the counters and the conversation's `message_count`, set `handoff_requested`, clear `last_issue`, and commit.
  4. **Discard**: if any check of step 3 fails or `charge_answer` raises `WALLET_INSUFFICIENT_BALANCE`, the transaction is rolled back, so the ledger, the messages and every counter stay exactly as before. A failed daily limit, global limit or balance is then recorded as `last_issue` in a separate short unit. The visitor gets the same answer as for a failed check in step 1: `DEPLOYMENT_NOT_FOUND` after a rotation, `CONVERSATION_MESSAGE_LIMIT` for a full conversation, `DEPLOYMENT_UNAVAILABLE` otherwise.
- **Rationale**: `session_scope` rolls back everything on an exception (`shared/db.py`), so a `last_issue` written in the same transaction as the error would be lost. A transaction left open during inference is forbidden by `sequence-diagrams.md` Section 7 and the "Lỗi hay gặp" list of the guide, even when it holds no row lock. During the seconds the model works, the client can pause the agent, rotate the key or change the origins, and another request of the same conversation can be answered. Without re-checking those conditions under lock, two requests starting at 49 messages could both be stored (51 messages), and an answer could be charged after a pause or a rotation. Lock order is always deployment, conversation, platform lock, wallets (inside `charge_answer`), so two requests cannot deadlock.
- **Alternatives considered**: write `last_issue` and return a normal response instead of raising (breaks the 409 contract of `openapi.yaml`); keep a read-only session open during inference (holds a transaction open; rejected in review); re-check only the daily limits (misses pause, rotation, origin changes and the 50-message race; rejected in review).

## R3. Global daily limit under concurrency

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Decision**: today's platform total is the sum of `answers_today` over deployments whose `usage_date` is today (UTC). In the charge transaction, after locking the deployment row, the service takes a PostgreSQL transaction-level advisory lock on one fixed key (`pg_advisory_xact_lock`) before re-reading that sum. The lock is released at commit or rollback.
- **Rationale**: the per-agent limit is safe with the row lock alone, but two different agents could both pass a global re-check at the same moment. One advisory lock serialises only the few milliseconds of the charge step, needs no new table, and keeps `HOSTED_GLOBAL_DAILY_LIMIT` exact, which matters because it protects the team's real AI budget.
- **Alternatives considered**: a platform counter row (a new table that the data model does not list); accepting a small overshoot (simpler, but the limit would no longer be exact).

## R4. Outbound validation of hosted and exported actions

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Decision**: `shared/net.py` gets a strict check for API actions, `require_public_action_url(url) -> list[address]`, separate from the existing `require_public_https_url`:
  - https only, a host name, no user name or password;
  - the host is resolved once and **every** resolved address must be global. The check has no development override: `NET_ALLOW_PRIVATE_HOSTS` keeps its current meaning for the builder-preview base URL only and never relaxes an action call;
  - the call connects to one of the checked addresses, sending the original host name as `Host` and as the TLS server name (httpx `sni_hostname` request extension). After the connection, the peer address reported by the socket (`network_stream` extra `server_addr`) is compared with the checked address, and any difference stops the call before the request is sent;
  - no redirects (R1), 5 s connect and 10 s read timeouts, the body read in chunks and stopped at 5 MB; the result passed to the model is cut to 4,000 characters by `agent_core`.
- The exported runner copies exactly this function and its constants into `run_agent.py` (no override exists there either), so hosted and exported actions follow the same rules.
- **Rationale**: Vision Document 6.3 asks for protection against SSRF and DNS rebinding on the first request and every redirect target. `require_public_https_url` returns early when `NET_ALLOW_PRIVATE_HOSTS` is true (`shared/net.py`), so reusing it would let a development setting open private addresses to hosted agents. Checking a name and then letting the HTTP library resolve it again leaves a rebinding window; pinning the connection and verifying the peer closes it without a new library (httpx is already installed, `architecture.md` Section 4.2).
- **Alternatives considered**: reuse `require_public_https_url` (inherits the override; rejected in review); resolve and check only (rebinding window remains); a proxy service (new infrastructure).
- **Tests**: with `NET_ALLOW_PRIVATE_HOSTS=true`, an action to `localhost`, `10.0.0.1` or `169.254.169.254` is still refused; a resolver that answers a public address at check time and a private one at connection time cannot reach the private one; the runner's copy passes the same cases.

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

- **Decision**: `delivery/events.py` subscribes to `ProjectApproved`. The handler calls `AgentService.get_latest_version(project_id)` and inserts one `ACTIVE` deployment bound to that version, with the project's `client_id`, a new key from `secrets.token_urlsafe(16)[:22]` prefixed with `agt_`, the default welcome message and a daily limit of `min(200, HOSTED_MAX_DAILY_LIMIT)` (R15). A unique index on `project_id` makes a repeated event harmless (the handler does nothing if a row exists).
- **Rationale**: `ProjectService._approve` publishes `ProjectApproved` for both the client's approval and an administrator's release (checked in `proposals/service.py`), so one handler covers both paths. `modules.md` Section 6 orders the subscribers `agents` first, then `delivery`; registration in `app.main` keeps that order so the version is already `APPROVED`. If the handler fails, the whole approval rolls back.
- **Alternatives considered**: create the deployment lazily on the first `GET /deployment`; this leaves the public link missing until the client opens the page and breaks "created automatically when the project is approved".

## R9. Public API client in the frontend

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Decision**: the credential-free client lives in the shared API module. `frontend/src/shared/api/publicClient.ts` exports `publicApi`, an `openapi-fetch` client (`createClient<paths>`) with the generated types of `shared/api/schema`, `baseUrl: apiBaseUrl()`, `credentials: "omit"`, no access token and no refresh, which turns error bodies into `ApiError` with the existing helper of `shared/api/errors.ts`. The delivery hooks that use it (`usePublicAgent`, `useStartConversation`, `useVisitorMessages`, `useSendVisitorMessage`) stay in the delivery module, in `frontend/src/modules/delivery/publicApi.ts`. The conversation ID and token are stored in `localStorage` under a key that contains the public key (`frontend/src/modules/delivery/publicStorage.ts`).
- **Rationale**: constitution VIII requires calls through the shared API module with the generated types; `frontend-architecture.md` 3.1 and `auth-and-permissions.md` 4.1 require that the public page sends no `Authorization` header and no cookie. Keeping both clients in `shared/api` puts all transport rules in one reviewed place (owner M3), while the hooks remain part of the feature.
- **Alternatives considered**: a client created inside the delivery module (first version of this plan; rejected in review); hand-written `fetch` calls (lose the generated types); the shared authenticated client (sends the user's token).

## R10. Location of frontend tests

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Decision**: frontend tests go in `frontend/tests/modules/delivery/` (one file per page) and `frontend/tests/widget/`.
- **Rationale**: prompt 6.1 and `pa4-common.md` Section 5 say "next to each page" (`frontend/src/modules/delivery/`), but `vite.config.ts` runs only `tests/**/*.test.{ts,tsx}`, so tests placed next to the page would never run. Every other module keeps its tests under `frontend/tests/modules/<module>/`. **For M1**: `pa4-common.md` Section 5 may need the same correction.
- **Alternatives considered**: change the Vitest `include` (a shared config change outside `delivery`).

## R11. Delivery board and the API

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Decision**: follow `ui-design/README.md` Section 7 ("Board content without an API yet"). Board content that `openapi.yaml` does not return is **not** shown and is not replaced by other values:
  - the weekly figures of the three stat cards ("Answers this week", "Handed to Lan", "Cost this week") and the fox tip "Your agent answered 312 questions this week!";
  - the first-question text of each conversation row (`VisitorConversation` has no such field).
- Supported data stays where the board shows it: the status badge, the website fact, Pause agent, Download package, the widget code and the link with Copy, the conversation list (time and handoff badge), and the review block.
- Data the API returns but the board does not place (today's answers and daily limit, total answers, total charged, price per answer, `lastIssue`, the settings form, rotate key, resume, the messages of one conversation) needs a layout decision. **Open item for M1 and M3, to be agreed before T022 and T023 start**: this plan proposes to show them with board classes in the place of the related board part (usage values in the stat-card row, settings and rotate key in the "Put it on your website" card, the issue message under the header, Resume in place of Pause). No layout change is built until it is agreed and recorded in `ui-design/README.md`.
- **Rationale**: the README forbids faking board content and asks to add real data "in the position the board shows"; it does not let a feature plan rearrange a board on its own. M1 asked in the review to coordinate any layout change before implementation.
- **Alternatives considered**: relabel the weekly cards as daily and total counters without agreement (first version of this plan; rejected in review); add weekly counters to the API (a contract change outside this feature).

## R12. Seed data

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Decision**: `delivery/seed.py` creates the deployment of the seeded `APPROVED` project (`agentforge:project:client1-builder2`) directly, with a fixed public key (`agt_` + the unpadded base64url of the 16 bytes of `uuid5(NAMESPACE_URL, "agentforge:deployment:client1-builder2")`), and one finished visitor conversation with a handoff, so the delivery page and the public link can be demonstrated after `scripts/seed.py`. It is idempotent.
- **Rationale**: the seed approves the project without publishing `ProjectApproved`, so the handler of R8 does not run during seeding.
- **Alternatives considered**: publish the event from the proposals seed (changes another module's seed).

## R13. Price of a hosted answer

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Decision**: the existing fee policy applies unchanged (`architecture.md` Section 5.3, `data-model.md` Section 3.6). Each **successful** hosted answer charges the client's simulated wallet exactly `HOSTED_ANSWER_PRICE_CENTS` (default 5 cents) as `USAGE_CHARGE`, and the platform wallet receives the same amount as `USAGE_REVENUE`. The builder receives no share of usage charges. The 90/10 split applies only to the escrow release when a project is approved, never to hosted answers. A discarded answer (R2 step 4) and a refused question charge nothing.
- **Rationale**: restated by M1 in the review of pull request #95; it is the policy that `UsageService.charge_answer` already implements.
- **Alternatives considered**: none.

## R14. Runner dependencies for Python 3.10

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Decision**: the exported package promises Python 3.10 or newer (Vision Document 6.4), so the package's `requirements.txt` does **not** copy the backend versions from `uv.lock`. The backend is locked to Python 3.12 (`requires-python = ">=3.12,<3.13"` in `pyproject.toml`), and its `numpy==2.5.4` has only `cp312` wheels in the lock and needs Python 3.12 or newer. AF-81 chooses, for `openai`, `fastembed`, `numpy`, `httpx` and `python-dotenv`, versions whose published metadata supports Python 3.10, keeps them in `backend/app/modules/delivery/package/templates/requirements.txt`, and proves them with a test that creates a Python 3.10 environment (`uv venv --python 3.10`), installs the file and runs `run_agent.py --question` with the fake model.
- The files copied into the runner (`shared/ai/protocol.py`, `shared/ai/agent_core.py` and the action rules of `shared/net.py`) already parse as Python 3.10 (checked on 2026-11-25 with `ast.parse(..., feature_version=(3, 10))`); the same test keeps it that way.
- **Rationale**: a package that cannot be installed on the promised Python version breaks the package contract, whatever runs on the platform. M1 raised this in the review; the first version of this plan had listed it only as a low finding.
- **Alternatives considered**: raise the promise to Python 3.12 (a change of the Vision Document); copy the `uv.lock` versions (cannot install on 3.10).
- **Dependency**: the runner copies the outbound rules of R4, so T027 (AF-79) must be merged before T055 and T057 (AF-81).

## R15. Bounds of the daily message limit

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Decision**: a client may set `dailyMessageLimit` from 1 to `min(HOSTED_MAX_DAILY_LIMIT, 1000)`. `openapi.yaml` caps the field at 1,000, and the platform setting `HOSTED_MAX_DAILY_LIMIT` (default 1,000) may lower that ceiling. A value above the configured maximum returns `VALIDATION_FAILED` on `dailyMessageLimit`. A new deployment starts with `min(200, HOSTED_MAX_DAILY_LIMIT)`. The frontend form keeps the contract range 1 to 1,000 and shows the server's message when the configured maximum is lower.
- **Rationale**: `data-model.md` 3.7 defines the column as "1 to `HOSTED_MAX_DAILY_LIMIT`"; the first version of this plan used only the fixed contract range.
- **Alternatives considered**: expose the configured maximum to the frontend (a contract change).

## R16. What the API returns about actions

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Decision**: `VisitorMessage` in `openapi.yaml` has `id`, `role`, `content`, `citations`, `handoff` and `createdAt` and **no** `actions` field, so neither the client's conversation endpoint nor the public endpoints return actions. The action metadata `[{actionKey, ok}]` is stored in `visitor_messages.actions` and is checked by persistence tests that read the row directly. No response body of a live action is ever stored.
- **Rationale**: constitution VIII: the backend returns exactly what the contract describes. The first version of this plan asserted `actions` in an API response.
- **Alternatives considered**: add `actions` to the contract (no screen needs it).
