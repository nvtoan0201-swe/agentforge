# AgentForge Module Design

**Course:** CS300 - CSC13002 - Introduction to Software Engineering
**Project Assignment:** PA3-2026

<!-- This document defines module boundaries, ownership, dependencies and the interfaces
     between modules. Changing an interface or event here requires a pull request reviewed
     by the owner of every module that uses it. -->

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 30/10/2026 | Nguyễn Văn Toàn | chore: establish platform design and foundation |
| 1.1 | 02/11/2026 | Dương Văn Phước | docs: define project version tracking for feature 005 |
| 1.2 | 06/11/2026 | Nguyễn Văn Toàn | fix: connect requests and proposals and fix review findings before PA3 |
| 1.3 | 06/11/2026 | Nguyễn Văn Toàn | refactor: share closed project statuses, trace ID and test render helpers |
| 1.4 | 10/11/2026 | Nguyễn Văn Toàn | feat: add violation_reports table and builder/user admin endpoints (AF-55) |
| 1.5 | 13/11/2026 | Nguyễn Văn Toàn | docs: document AI provider, AI cost and builder preview (ADR-011) |
| 1.6 | 24/11/2026 | Nguyễn Minh Quân | docs: add Spec Kit spec, plan and tasks for 009 delivery and reviews (AF-75) |
| 1.7 | 27/11/2026 | Nguyễn Văn Toàn | feat: add test chat sessions, approval and project notes (AF-76) |

## 1. Purpose
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

AgentForge is built as a modular monolith (see [architecture.md](architecture.md), ADR-001). This document divides the system into modules, names the owner of each module, and defines the only ways in which modules may depend on each other. When every member follows these rules, each module can be built, tested and merged independently.

## 2. Ownership Rules
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

1. **Vertical ownership.** Each module is a full-stack slice: its database tables, backend folder, endpoints and frontend folder. The owner builds all layers of the module, so every member works on frontend, backend and database code.
2. **Private tables.** Only the owning module reads or writes its tables. Other modules call its service interface instead. Foreign keys to another module's table are allowed for integrity, but code must not join across modules to read data.
3. **Public interface.** Each module exposes a small service interface (Section 5). Anything not listed there is private and may change without notice.
4. **No cycles.** Dependencies follow Section 4. A module that needs to notify a module it must not call publishes a domain event (Section 6).
5. **Contract changes by pull request.** Changing a public interface, an event, a table used by a foreign key or an endpoint used by another module's frontend requires a pull request reviewed by the owners of the affected modules.
6. **Stubs while waiting.** If a needed module is not ready, write a stub that implements the interface with fixed data and keep coding. Remove the stub when the real module is merged.

## 3. Modules and Owners
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

The specialised AI work (AI gateway, agent runtime, retrieval and the exported runner) has one owner, M4. The two largest modules are shared by two members: `agents` (lead M3, with M4) and `delivery` (lead M5, with M4), because the hosted agents added by ADR-007 in [architecture.md](architecture.md) belong to `delivery`.

| Module | Functional group (Vision §) | Owner | Co-owner | Tables owned | Endpoint prefixes |
|---|---|---|---|---|---|
| `shared` | Platform foundation | M1 | M4 (`shared/ai`, `shared/net.py`) | — | — |
| `accounts` | Accounts & Profiles (5.1) | M3 | — | `users`, `refresh_tokens`, `password_reset_tokens`, `builder_profiles` | `/auth`, `/users`, `/builders` |
| `requests` | AI-assisted Request Posting (5.2, 5.9) | M2 | — | `requests` | `/requests` (except proposals) |
| `proposals` | Proposals & Builder Selection (5.2) | M2 | — | `proposals`, `projects` | `/requests/{id}/proposals`, `/proposals`, `/projects` (core) |
| `agents` | Agent Configuration (5.3) and the agent runtime used by 5.4, 5.6 and 5.10 | M3 | M4 (documents, indexing, runtime) | `agent_templates`, `agents`, `agent_versions`, `documents`, `document_chunks`, `library_skills`, `builder_ai_keys` | `/templates`, `/projects/{id}/agent`, `/projects/{id}/documents`, `/skills`, `/builders/me/ai-key` |
| `testchat` | Test Chat & Approval (5.4, 5.10) | M4 | — | `chat_sessions`, `chat_messages`, `project_notes` | `/projects/{id}/chat`, `/projects/{id}/approve`, `/projects/{id}/request-changes`, `/projects/{id}/notes` |
| `wallet` | Wallet & Escrow (5.5) | M1 | — | `wallets`, `transactions`, `escrows` | `/wallet` |
| `delivery` | Delivery & Reviews (5.6), including hosted agents | M5 | M4 (hosted chat, runner template) | `deployments`, `visitor_conversations`, `visitor_messages`, `reviews` | `/projects/{id}/deployment`, `/projects/{id}/package`, `/projects/{id}/reviews`, `/users/{id}/reviews`, `/public/agents` |
| `admin` | Administration (5.7) | M5 | — | `violation_reports` | `/admin`, `/projects/{id}/reports` |

All endpoint prefixes are relative to `/api/v1`.

**Frontend shared code** (`frontend/src/shared`: API client, auth state, layout, design system components) is owned by M3. **Backend shared code** (`backend/app/shared`: configuration, database, auth dependencies, errors, storage) is owned by M1, except `shared/ai` and `shared/net.py` (safe outbound HTTP for live API actions), which are owned by M4.

### 3.1 Use Cases per Module
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

<!-- Features 002-005 use the fixed IDs in ../requirements/use-cases/. The remaining rows keep working names until their feature use cases are written. -->

| Module | Use cases |
|---|---|
| `accounts` | `UC-002-01` Register, `UC-002-02` Sign in, `UC-002-04` Rotate session, `UC-002-05` Sign out, `UC-002-06` and `UC-002-07` Reset password, `UC-002-08` Maintain account, `UC-002-09` and `UC-002-12` Manage builder profile and approval, `UC-002-10` View builder profile, `UC-002-11` Change account status |
| `requests` | `UC-003-01` Create request, `UC-003-02` Answer AI questions, `UC-003-03` Edit draft, `UC-003-04` Publish request, `UC-003-05` through `UC-003-07` Browse and view requests, `UC-003-08` Cancel request, `UC-003-09` Assign request |
| `proposals` | `UC-005-01` Submit proposal, `UC-005-04` Withdraw proposal, `UC-005-03` Compare proposals, `UC-005-05` Select builder, `UC-005-06` through `UC-005-13` Manage projects and disputes, `UC-005-14` Handle request cancellation |
| `agents` | Start agent from template, Configure instructions and sample answers, Upload documents, Configure handoff rules, Configure API actions with mock responses, Manage skills, Save skill to library, Import skill from library, Submit agent version, Manage templates (admin), Manage own AI provider key, Preview the draft with own AI key |
| `testchat` | Test agent in chat, Approve agent, Request changes, Write project note |
| `wallet` | `UC-004-01` Create wallet, `UC-004-02` Top up, `UC-004-03` and `UC-004-04` View wallet and history, `UC-004-05` through `UC-004-07` Hold, release and refund escrow, `UC-004-08` and `UC-004-09` Check and charge hosted answers, `UC-004-10` List all transactions |
| `delivery` | View hosted agent (link and widget code), Pause or resume hosted agent, Change hosted agent settings, Rotate public key, View visitor conversations and usage, Chat with hosted agent (visitor), Download agent package, Write review, View reviews |
| `admin` | Approve or reject builder, Block or unblock user, Report violation, Resolve report, View all transactions |

## 4. Dependency Rules
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

An arrow from A to B means that A may call the public interface of B. Calls in any other direction are not allowed. Every module may use `shared`.

```mermaid
flowchart TD
    admin --> accounts
    admin --> proposals
    admin --> wallet
    delivery --> agents
    delivery --> proposals
    delivery --> accounts
    delivery --> wallet
    testchat --> agents
    testchat --> proposals
    agents --> proposals
    agents --> accounts
    proposals --> requests
    proposals --> wallet
    proposals --> accounts
    requests --> accounts
    wallet --> accounts
```

*Figure 4.1: Allowed dependencies between business modules.*

Notes:

- `proposals` owns the `projects` table because selecting a builder creates the project. It is the only module that changes a project's status. Other modules ask it to do so through `ProjectService`.
- `wallet` never calls `proposals`. Escrow operations are called only by `proposals`, inside the same database transaction as the project status change. `testchat` and `admin` change escrow only through `ProjectService`.
- `admin` has no business logic of its own except violation reports. Approving builders, blocking users and resolving held funds are performed by calling the owning modules.
- Template management screens are built by M5 in the admin frontend, but the template endpoints and tables belong to `agents`.
- The agent runtime (skill selection, retrieval, answer generation, handoff and actions) lives in `agents`, built on `shared/ai/agent_core.py` ([architecture.md](architecture.md), Section 5.1), so `testchat` (mode `TEST`) and `delivery` (mode `LIVE`) use the same code. Neither module calls the AI gateway for answers on its own.
- `delivery` charges hosted answers through `wallet.UsageService`. It never touches wallet tables.

## 5. Public Service Interfaces
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

Each interface is a Python class in `backend/app/modules/<module>/service.py`. Other modules import only these classes and the data classes they return, never repositories or ORM models. Signatures below use Python type hints. Errors are raised as `AppError` with the codes listed in [api-conventions.md](api-conventions.md).

Every method that writes data accepts the caller's database session (`db`), so that a cross-module operation runs in one transaction. The session parameter is omitted below for brevity.

### 5.1 accounts
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

```python
class UserSummary:          # returned to other modules
    id: UUID
    display_name: str
    role: Literal["CLIENT", "BUILDER", "ADMIN"]
    status: Literal["ACTIVE", "BLOCKED"]

class UserService:
    def get_user(user_id: UUID) -> UserSummary                     # NOT_FOUND
    def get_users(user_ids: list[UUID]) -> dict[UUID, UserSummary]
    def get_me(user_id: UUID) -> MeOut                             # called by admin after block and unblock
    def list_users(role: str | None, status: str | None, q: str | None,
                   page: int, page_size: int) -> Page[UserAccount]  # called by admin; fields of the Me schema
    def block_user(user_id: UUID) -> None                          # called by admin
    def unblock_user(user_id: UUID) -> None                        # called by admin

class BuilderService:
    def require_approved_builder(user_id: UUID) -> None            # BUILDER_NOT_APPROVED
    def get_builder_card(user_id: UUID) -> BuilderCard             # name, headline, skills, rating
    def get_builder_cards(user_ids: list[UUID]) -> dict[UUID, BuilderCard]
    def list_builders(approval_status: str, page: int, page_size: int) -> Page[BuilderCard]
    def list_builder_profiles(approval_status: str | None, page: int,
                              page_size: int) -> Page[BuilderProfileOut]  # called by admin
    def get_profile_for_viewer(viewer: CurrentUser, user_id: UUID) -> BuilderProfileOut
        # NOT_FOUND unless approved, own profile or an admin viewer; admin calls it after approve and reject
    def set_approval(user_id: UUID, approved: bool) -> None        # called by admin; CONFLICT when rejecting a non-PENDING profile
    def record_rating(builder_id: UUID, rating: int) -> None       # called by delivery
```

### 5.2 requests
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

```python
class RequestSummary:
    id: UUID
    client_id: UUID
    status: Literal["DRAFT", "PUBLISHED", "ASSIGNED", "CANCELLED"]
    title: str | None
    budget_cents: int | None
    deadline: date | None
    brief: Brief | None

class PublishedRequestSummary:
    id: UUID
    client_id: UUID
    title: str
    budget_cents: int
    deadline: date
    brief: Brief

class RequestService:
    def get_request(request_id: UUID) -> RequestSummary            # NOT_FOUND
    def require_published(request_id: UUID) -> PublishedRequestSummary  # locks the row; REQUEST_NOT_PUBLISHED
    def mark_assigned(request_id: UUID, builder_id: UUID) -> None  # caller already holds the request lock; PUBLISHED -> ASSIGNED
    def add_proposal(request_id: UUID) -> None                     # locks the row; proposal_count + 1; REQUEST_NOT_PUBLISHED
    def remove_proposal(request_id: UUID) -> None                  # locks the row; proposal_count - 1 on withdrawal; REQUEST_NOT_PUBLISHED
```

`requests` cannot ask `proposals` how many proposals a request has or who was selected, so `proposals` reports both through these methods. `withdraw` locks the request before the proposal, in the same order as `select`.

### 5.3 proposals
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M2 - Dương Văn Phước, M1 - Nguyễn Văn Toàn

```python
class ProjectSummary:
    id: UUID
    request_id: UUID
    client_id: UUID
    builder_id: UUID
    price_cents: int
    status: Literal["IN_PROGRESS", "SUBMITTED", "REVISION_REQUESTED",
                    "APPROVED", "CANCELLED", "DISPUTED"]
    revision_count: int

CLOSED_PROJECT_STATUSES = ("APPROVED", "CANCELLED")              # a project in these states never changes again

class ProjectService:
    def get_project(project_id: UUID, lock: bool = False) -> ProjectSummary  # NOT_FOUND
        # lock: the project row stays locked until the caller's transaction ends (testchat)
    def require_member(project_id: UUID, user_id: UUID) -> ProjectSummary
        # NOT_FOUND for client or builder non-members; admin-authorized routes use get_project
    def get_project_titles(project_ids: list[UUID]) -> dict[UUID, str]
        # called by admin; request title or "Untitled request", unknown ids left out
    def mark_submitted(project_id: UUID) -> None                   # called by agents
    def request_changes(project_id: UUID) -> None                  # called by testchat; REVISION_LIMIT_REACHED
    def approve(project_id: UUID) -> None                          # called by testchat; releases escrow
    def open_dispute(project_id: UUID) -> None                     # called by admin
    def resolve_dispute(project_id: UUID, outcome: Literal["RELEASE", "REFUND", "DISMISS"]) -> None
        # called by admin; RELEASE requires a submitted version before the dispute
```

`mark_submitted` locks the project row, validates its source state and increments `projects.latest_version_no` exactly once when changing the status to `SUBMITTED`. The calling agents service inserts the corresponding immutable version in the same transaction and rolls everything back on failure. Repeating the call while the project is already `SUBMITTED` is invalid and cannot increment the counter. This preserves the existing method signature and avoids a dependency from proposals to agents.

All status methods raise `PROJECT_INVALID_STATE` when the transition is not allowed by [state-machines.md](state-machines.md).

### 5.4 agents
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn, M4 - Nguyễn Minh Quân

```python
class AgentVersion:
    id: UUID
    project_id: UUID
    version_no: int
    config: AgentConfig          # validated JSON, see data-model.md section 5
    submitted_at: datetime

class AgentService:
    def get_latest_version(project_id: UUID) -> AgentVersion       # AGENT_NO_VERSION
    def get_version(project_id: UUID, version_no: int) -> AgentVersion
    def get_version_numbers(version_ids: list[UUID]) -> dict[UUID, int]
        # called by testchat; unknown ids left out
    def get_document_files(version_id: UUID) -> list[DocumentFile] # name + bytes, for the package
    def get_knowledge_chunks(version_id: UUID) -> list[IndexedChunk]
        # documentId, fileName, chunkIndex, content, embedding; for knowledge/index.json of the package

class KnowledgeService:
    def search(version_id: UUID, query: str, skill_key: str | None, top_k: int = 8) -> list[Chunk]

class AgentAnswer:
    content: str
    skill_key: str | None
    citations: list[Citation]          # documentId, fileName, chunkIndex, excerpt
    actions: list[ActionUse]           # actionKey, response (mock in TEST, real in LIVE), ok
    handoff_key: str | None
    prompt_tokens: int | None          # summed over all model calls of the answer; None when the
    completion_tokens: int | None      # provider reports no usage (architecture.md section 5.3)

class AgentRuntime:
    def answer(version_id: UUID, history: list[Turn], question: str,
               mode: Literal["TEST", "LIVE"]) -> AgentAnswer
        # Steps, prompt and JSON protocol: architecture.md section 5.1 (shared/ai/agent_core.py).
        # At most 2 actions per question.
        # TEST: actions return mockResponse, no HTTP call.
        # LIVE: actions call the HTTPS URL through shared/net.py (Vision 6.3 rules);
        #       a failed action is reported to the model as unavailable, not raised.
        # AI_PROVIDER_ERROR, AI_PROVIDER_TIMEOUT
```

### 5.5 testchat
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

`testchat` exposes no interface to other modules. It only consumes `agents` (including `AgentRuntime` in `TEST` mode) and `proposals`.

### 5.6 wallet
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

```python
class EscrowService:
    def hold(project_id: UUID, client_id: UUID, builder_id: UUID, amount_cents: int) -> UUID
        # debits the client wallet; WALLET_INSUFFICIENT_BALANCE
    def release(project_id: UUID) -> None
        # 90% to builder, 10% to the platform wallet; ESCROW_NOT_HELD
    def refund(project_id: UUID) -> None
        # full amount back to the client; ESCROW_NOT_HELD

class TransactionFilter:
    user_id: UUID | None
    project_id: UUID | None
    type: Literal[
        "TOPUP", "ESCROW_HOLD", "ESCROW_RELEASE", "PLATFORM_FEE",
        "ESCROW_REFUND", "USAGE_CHARGE", "USAGE_REVENUE"
    ] | None

class WalletService:
    def list_all_transactions(filters: TransactionFilter, page: int, page_size: int) -> Page[Transaction]
        # called by admin

class UsageService:
    def can_pay(client_id: UUID, amount_cents: int) -> bool       # read-only check before a hosted answer
    def charge_answer(client_id: UUID, project_id: UUID, amount_cents: int) -> None
        # client USAGE_CHARGE -amount, platform USAGE_REVENUE +amount; WALLET_INSUFFICIENT_BALANCE
```

### 5.7 delivery and admin
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

`delivery` and `admin` expose no interface to other modules.

## 6. Domain Events
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

Events let a module react to something that happened in a module it is not allowed to call. In the MVP, events are dispatched **synchronously in the same process and the same database transaction** through `shared.events` (`publish(event)` and `subscribe(EventType, handler)`). If a handler fails, the whole transaction is rolled back.

| Event | Published by | Payload | Subscribers | Reaction |
|---|---|---|---|---|
| `UserRegistered` | `accounts` | `user_id`, `role` | `wallet` | Create an empty wallet. |
| `RequestCancelled` | `requests` | `request_id` | `proposals` | Reject the request's `SUBMITTED` proposals. |
| `AgentVersionSubmitted` | `agents` | `project_id`, `version_id`, `version_no` | `testchat` | Close the project's `OPEN` chat sessions of older versions. (`agents` calls `ProjectService.mark_submitted` directly, not through this event.) |
| `ProjectApproved` | `proposals` | `project_id`, `client_id`, `builder_id` | `agents`, then `delivery` | `agents` marks the latest version `APPROVED`; `delivery` creates an `ACTIVE` deployment and allows package download and reviews. |
| `ProjectChangesRequested` | `proposals` | `project_id`, `revision_count` | `agents` | Mark the latest agent version `CHANGES_REQUESTED`. |
| `ProjectClosed` | `proposals` | `project_id`, `outcome` (`APPROVED` or `CANCELLED`) | `testchat` | Close open chat sessions. |

Event classes live in `backend/app/shared/events.py` so that publishers and subscribers depend only on `shared`.

## 7. Cross-Module Transactions
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

The Vision Document requires that no wallet or escrow transaction is lost, partial or duplicated, and that every project and escrow transition is atomic (Section 6.5). The following operations therefore run in **one** database transaction, opened by the module that receives the HTTP request:

| Operation | Starting module | Steps in the same transaction |
|---|---|---|
| Select builder | `proposals` | Lock request row → create and flush the project row → `EscrowService.hold` → `RequestService.mark_assigned` → accept the proposal and reject the others |
| Approve agent | `testchat` | `ProjectService.approve`, which calls `EscrowService.release` and publishes `ProjectApproved` and `ProjectClosed` |
| Cancel project | `proposals` | Check no version was submitted → `EscrowService.refund` → project `CANCELLED` → publish `ProjectClosed` |
| Resolve report | `admin` | `ProjectService.resolve_dispute`, which calls `EscrowService.release` or `refund` → report `RESOLVED` |
| Answer a hosted message | `delivery` | (after the model has answered, outside the transaction) lock the deployment row and check the daily limits → `UsageService.charge_answer` → insert the visitor and agent messages → increase the counters |

The model call of a hosted answer is made **before** the transaction opens, so no row stays locked while the AI provider is working. If the charge then fails because the balance is too low, the answer is discarded and the visitor sees the "temporarily unavailable" message.

Rows that are changed by these operations (`projects`, `escrows`, `wallets`, `deployments`) are locked with `SELECT ... FOR UPDATE` to prevent two concurrent requests from releasing or refunding the same escrow.

## 8. Folder Layout per Module
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

```text
src/backend/app/modules/<module>/
  router.py        # endpoints; calls service only
  service.py       # business logic and the public interface (Section 5)
  repository.py    # queries on the module's own tables
  models.py        # SQLAlchemy models of the module's tables
  schemas.py       # Pydantic request and response models
  errors.py        # module error codes
  events.py        # event handlers registered by this module (optional)
src/backend/tests/modules/<module>/

src/frontend/src/modules/<module>/
  pages/           # route components
  components/      # components used only by this module
  api.ts           # TanStack Query hooks calling the shared API client
  routes.tsx       # route definitions registered in the app router
```

Each module registers itself with **one line** in `backend/app/main.py` (router) and one line in `frontend/src/app/router.tsx` (routes), so parallel work rarely conflicts.

## 9. Build Order
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Step | Work | Owner | Can start when |
|---|---|---|---|
| 1 | Skeleton: `shared`, database, auth dependencies, error handler, frontend shell and design system base, plus the shared contact points listed in [conventions.md](conventions.md), Section 6.1 | M1 (backend), M3 (frontend) | Design documents are approved |
| 2 | `accounts` (Sprint 3 functional group) | M3 | Step 1 |
| 3 | `shared/ai` with fake mode, `requests` | M4, M2 | Step 1; `accounts` can be stubbed |
| 4 | `wallet`, `proposals` | M1, M2 | Step 1; `requests` can be stubbed |
| 5 | `agents` (with `AgentRuntime`), `testchat`, `delivery` (package, reviews), `admin` | M3 + M4, M4, M5, M5 | Step 1; dependencies can be stubbed |
| 6 | `delivery` hosted agents: deployment settings, public chat page, widget, usage charging, `shared/net.py` for live actions | M5 + M4 | `AgentRuntime` and `UsageService` exist (or are stubbed) |

Steps 2 to 5 can overlap because every dependency can be replaced by a stub of its interface.
