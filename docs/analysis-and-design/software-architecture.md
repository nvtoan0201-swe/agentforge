# AgentForge Software Architecture

**Course:** CS300 - CSC13002 - Introduction to Software Engineering

**Project Assignment:** PA4-2026

**Architecture snapshot:** 25 November 2026, source baseline `d8853c5` on `main`

AgentForge is a web marketplace where clients hire builders to configure custom AI agents. This document covers the technology stack, system context, containers, components and deployment for the PA4 architecture submission. It builds on the [architecture baseline](architecture.md) and the [Vision Document](../requirements/pa3/vision-document.md).

Sections 1 and 2 cover AF-82. Sections 3 to 6 reserve the structure for AF-83 and AF-84. This snapshot distinguishes implemented services from PA4 delivery flows that still have placeholder code. It must be updated after those features are merged.

## 1. Tech Stack
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

AgentForge uses a React single-page application and a FastAPI modular monolith. The backend owns business rules and transactions. PostgreSQL stores business records and document vectors. The frontend never calls AI providers directly.

The table reports resolved package versions from [`package-lock.json`](../../src/frontend/package-lock.json) and [`uv.lock`](../../src/backend/uv.lock). Their allowed ranges are declared in [`package.json`](../../src/frontend/package.json) and [`pyproject.toml`](../../src/backend/pyproject.toml). Runtime constraints and the database image tag come from those manifests and [`docker-compose.yml`](../../src/docker-compose.yml). A service or model identifier is not a package version; unpinned tools are identified explicitly.

| Layer | Technology | Version or identifier | Used for | Why this choice / decision reference |
|---|---|---|---|---|
| Frontend | React, TypeScript, Vite | React `19.3.1`; TypeScript `5.9.3`; Vite `8.3.5`; Node.js `>=22` | Builds and serves the browser application for clients, builders and administrators. | Typed SPA with a separate Python API; see [ADR-002](architecture.md#adr-002-react-and-fastapi). |
| Frontend navigation and state | React Router, TanStack Query | `8.5.1`; `5.105.0` | Routes, protected layouts, server data caching, loading and error states. | Shared patterns for module screens; see [frontend architecture](frontend-architecture.md). |
| Frontend forms | React Hook Form, Zod | `7.91.0`; `4.6.7` | Agent configuration forms and field validation. | Supports structured no-code configuration; see [technology baseline](architecture.md#41-frontend). Server validation remains authoritative. |
| Frontend design system | Tailwind CSS, shadcn/ui source components, Radix UI | Tailwind `4.3.3`; Radix `1.8.1`; shadcn/ui components are repository source, with no separate runtime version | Shared styling and interactive UI primitives. | The team owns component code in `shared/ui`; see [ADR-010](architecture.md#adr-010-shadcnui-for-design-system-components). |
| API contract | OpenAPI, openapi-typescript, openapi-fetch | OpenAPI `3.1`; `7.13.0`; `0.17.0` | Defines `/api/v1` and generates typed frontend requests and responses. | Keeps the SPA and backend aligned; see [API conventions](api-conventions.md) and [contract](api/openapi.yaml). |
| Backend | Python, FastAPI, Pydantic | Python `>=3.12,<3.13`; FastAPI `0.162.0`; Pydantic `2.14.1` | REST endpoints, validated schemas and business services in one modular backend. | Shares Python agent logic and keeps module ownership explicit; see [ADR-001](architecture.md#adr-001-modular-monolith) and [ADR-002](architecture.md#adr-002-react-and-fastapi). |
| Database access | SQLAlchemy, Alembic, psycopg | `2.1.6`; `1.20.1`; `3.3.6` | ORM queries, schema migrations and PostgreSQL connections. | Explicit transactions support wallet and escrow consistency; see [data model](data-model.md) and [ADR-006](architecture.md#adr-006-money-as-integer-cents). |
| Database | PostgreSQL, pgvector | Image `pgvector/pgvector:pg16` (PostgreSQL 16); Python pgvector adapter `0.5.1` | Business records, JSON agent configurations and vector similarity search. | Stores relational data and embeddings together; see [ADR-004](architecture.md#adr-004-local-embedding-model-and-pgvector). The image tag does not pin the server extension's exact version. |
| AI chat | OpenCode Go, DeepSeek, OpenAI-compatible Python client | Model `deepseek-v4.1-flash`; `openai` SDK `3.41.0` | Platform brief generation; planned client test chat and hosted answers use the same gateway. | Provider configuration is centralized; see [ADR-003](architecture.md#adr-003-deepseek-v41-flash-through-opencode-go). The model is configured through `AI_MODEL`, not bundled locally. |
| Builder AI preview | Builder-selected OpenAI-compatible provider, Fernet encryption | Provider/model selected by builder; `cryptography` `50.0.2` | Runs draft previews with the builder's own key; encrypts the saved key on the backend. | Keeps preview costs with the builder; see [ADR-011](architecture.md#adr-011-builders-preview-agents-with-their-own-ai-key). The API returns only a masked key hint. |
| AI embeddings and runtime | fastembed, local multilingual model, custom agent core | fastembed `0.9.1`; `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`, 384 dimensions; core versioned with source | Embeds document chunks locally, retrieves relevant knowledge and runs the skill/action protocol. | Local embeddings need no provider key; one custom core can serve multiple callers. See [ADR-004](architecture.md#adr-004-local-embedding-model-and-pgvector), [ADR-008](architecture.md#adr-008-own-agent-runtime-without-an-agent-framework) and [ADR-009](architecture.md#adr-009-api-actions-through-a-json-protocol). |
| Authentication | PyJWT, refresh cookie, Argon2 | PyJWT `2.15.1`; argon2-cffi `25.1.0`; access token 15 minutes and refresh token 7 days by default | Backend sign-in, password hashing and token refresh. | Short access tokens and rotating HttpOnly refresh cookies; see [ADR-005](architecture.md#adr-005-jwt-access-token-with-refresh-cookie) and [authentication design](auth-and-permissions.md). No external identity service is required. |
| File storage and parsing | LocalDiskStorage, pypdf, python-docx | Storage implementation versioned with source; pypdf `6.21.4`; python-docx `1.2.0` | Saves uploaded files under `STORAGE_DIR` and extracts knowledge text. | A storage interface allows replacement later; see [components baseline](architecture.md#3-components). S3 is not the implemented upload storage backend. |
| Outbound HTTP | httpx, shared URL validation | httpx `0.28.1`; `shared/net.py` versioned with source | AI HTTPS requests and validation of builder provider URLs. LIVE business API execution is pending feature 009. | Centralizes outbound restrictions; see [AI integration](architecture.md#5-ai-integration) and [ADR-011](architecture.md#adr-011-builders-preview-agents-with-their-own-ai-key). The existing URL check rejects non-HTTPS and non-public destinations. |
| Hosting entry and compute | Amazon CloudFront, EC2, nginx, uvicorn, systemd | Managed CloudFront; documented EC2 `t4g.small`, Amazon Linux 2023, arm64; nginx/uvicorn/systemd deployment versions not pinned here | Documented hosting baseline: CloudFront forwards requests to EC2; nginx serves the SPA and proxies the API to uvicorn. | Uses one application host for the modular monolith; see [deployment baseline](../onboarding/pa4-m2-duong-van-phuoc.md#5-af-84-deployment-diagram). This is documented infrastructure, not a live deployment verification. |
| Release storage and administration | Amazon S3, AWS Systems Manager (SSM), IAM role | Managed services; no package version | Stores release bundles and installation scripts; administers EC2 through SSM. | Matches the documented AWS setup without opening SSH; see [PA4 hosting guidance](../onboarding/pa4-m2-duong-van-phuoc.md). Confirm the deployed revision in Section 6. |
| Development environment | Docker Compose, uv, npm | Database image `pgvector/pgvector:pg16`; tool versions not pinned in the cited manifests | Local database startup and reproducible dependency installation from lock files. | Consistent developer environments; see [development setup](dev-setup.md). The checked-in Compose file defines the database service only. |
| Workflow | Git, GitHub, Jira, Spec Kit | Git/Spec Kit versions not pinned; GitHub/Jira are managed services | Source review, AF task tracking and spec-driven feature artifacts. | Fits module ownership and the team workflow; see [conventions](conventions.md) and [Spec Kit guidance](../onboarding/spec-kit.md). |
| Quality tools | pytest, Vitest, React Testing Library, Ruff, mypy, ESLint, Prettier | pytest `9.2.0`; Vitest `5.0.5`; Testing Library React `16.3.3`; Ruff `0.17.3`; mypy `2.4.1`; ESLint `10.13.0`; Prettier `3.9.10` | Backend/frontend tests, static checks and formatting. | Uses the existing Python and Vite toolchains; see [conventions](conventions.md). |

The hosting entries describe the team's recorded AWS baseline. They do not establish which PA4 features are deployed. At this source snapshot, `testchat` and `delivery` services are placeholders, `widget.ts` exports no implementation, and `AgentRuntime` raises `NotImplementedError` for LIVE mode. These are planned PA4 capabilities, not completed services.

## 2. System Context (C4 Level 1)
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

```mermaid
flowchart TB
    client(["<b>Client</b><br/>[Person]<br/>Commissions and evaluates agents"])
    builder(["<b>Builder</b><br/>[Person]<br/>Configures and previews agents"])
    admin(["<b>Administrator</b><br/>[Person]<br/>Moderates users and platform activity"])
    visitor(["<b>Visitor</b><br/>[Person]<br/>Client's customer; no account"])

    subgraph boundary["AgentForge system boundary"]
        af["<b>AgentForge</b><br/>[Software System]<br/>AI agent marketplace and runtime"]
    end

    platformAI["<b>Platform AI provider</b><br/>[External System: OpenCode Go / DeepSeek]<br/>Platform-funded chat completions"]
    builderAI["<b>Builder's AI provider</b><br/>[External System: OpenAI-compatible API]<br/>Builder-funded draft previews"]
    business["<b>Business APIs</b><br/>[External System]<br/>Builder-configured LIVE actions; planned"]
    website["<b>Client's website</b><br/>[External System]<br/>Embeds AgentForge widget; planned"]
    runner["<b>Self-hosted agent</b><br/>[External System: client machine]<br/>Optional exported ZIP runner; planned"]
    clientAI["<b>Client's AI provider</b><br/>[External System: OpenAI-compatible API]<br/>Client-funded self-hosted answers; planned"]

    client -->|"Creates requests, manages projects and wallet<br/>[HTTPS / JSON]"| af
    builder -->|"Sends proposals, configures agents and previews drafts<br/>[HTTPS / JSON]"| af
    admin -->|"Manages accounts, builders and reports<br/>[HTTPS / JSON]"| af
    af -->|"Generates briefs; later test and hosted answers<br/>[HTTPS / chat completions JSON]"| platformAI
    af -->|"Previews drafts with the builder's saved key<br/>[HTTPS / chat completions JSON]"| builderAI
    visitor -.->|"Planned: chats through a public link<br/>[HTTPS / JSON]"| af
    visitor -.->|"Planned: opens embedded chat<br/>[HTTPS / browser]"| website
    website -.->|"Planned: browser loads widget.js and chat iframe<br/>[HTTPS / JavaScript and HTML]"| af
    af -.->|"Planned: executes LIVE actions<br/>[HTTPS / configured request]"| business
    af -.->|"Planned: delivers ZIP to client's environment<br/>[HTTPS / ZIP download]"| runner
    client -.->|"Planned: installs and runs optional package<br/>[Local filesystem / Python CLI]"| runner
    runner -.->|"Planned: generates answers with client's own key<br/>[HTTPS / chat completions JSON]"| clientAI
    runner -.->|"Planned: executes configured actions<br/>[HTTPS / configured request]"| business

    classDef person fill:#e7f0ff,stroke:#315b8a,color:#142c47
    classDef system fill:#dcefe5,stroke:#27704a,color:#123b25,stroke-width:2px
    classDef external fill:#eeeeee,stroke:#777777,color:#222222
    class client,builder,admin,visitor person
    class af system
    class platformAI,builderAI,business,website,clientAI external
    class runner external
    style runner stroke-dasharray: 6 4
```

*Figure 1: AgentForge system context, its users and external dependencies. Solid arrows show implemented relationships at the source baseline. Dashed arrows show planned PA4 relationships; the dashed self-hosted box also marks an optional execution environment outside AgentForge.*

AgentForge is shown as one software system. Its React application, backend, database, local embeddings and file storage stay inside that boundary and are expanded in Level 2. Registered clients, builders and administrators use its web interface. The implemented AI gateway separates platform credentials for brief generation from builder credentials for draft preview. Planned delivery flows allow anonymous visitors to chat through a public link or a widget on the client's website. An optional downloaded runner executes outside the platform and uses the client's own provider key. Neither a real payment gateway nor an email service is an external dependency in this architecture; payments use the internal simulated wallet.

| Element | Type | Description | Interaction with AgentForge |
|---|---|---|---|
| Client | Person | A customer who commissions an agent and owns the resulting project. | Creates requests, compares proposals and manages the simulated wallet over HTTPS/JSON. Test chat, approval and delivery are planned PA4 flows at this snapshot. |
| Builder | Person | A provider who proposes solutions and configures an agent through forms. | Sends proposals, edits draft instructions/skills/documents/actions, submits versions and previews a draft over HTTPS/JSON. Preview uses the builder's saved AI credentials. |
| Administrator | Person | A platform operator responsible for moderation and administration. | Uses authenticated HTTPS/JSON endpoints to manage users, builder applications, templates and reports. |
| Visitor | Person | A client's customer without an AgentForge account. | Planned: sends questions through the public chat page or embedded widget over HTTPS/JSON. Hosted conversation controls and wallet charging belong to delivery feature 009. |
| Platform AI provider | External system | The configured OpenCode Go chat endpoint, with `deepseek-v4.1-flash` as the design baseline model. | AgentForge sends server-side HTTPS chat completion requests through `shared/ai` for briefs. Test chat and hosted calls are planned consumers of the same gateway. `AI_MODE=fake` provides deterministic local/test responses without external calls. |
| Builder's AI provider | External system | An OpenAI-compatible provider and model selected by the builder. It may be the same vendor as the platform provider, but uses separate credentials. | The backend decrypts the saved key only for preview and sends HTTPS chat completion requests. Draft preview uses TEST mode, so configured actions return mock responses. See [ADR-011](architecture.md#adr-011-builders-preview-agents-with-their-own-ai-key). |
| Business APIs | External system | HTTPS endpoints configured by builders for agent actions. | Planned: LIVE hosted runtime calls these endpoints. At this snapshot actions in TEST mode use mock responses and no business API request is made. |
| Client's website | External system | A site owned and operated outside AgentForge. | Planned: its visitor's browser loads AgentForge's widget script and public chat iframe over HTTPS. AgentForge does not host the client's website. |
| Self-hosted agent | External system | An optional Python runner installed from an exported agent ZIP on the client's machine. | Planned: AgentForge supplies a versioned configuration and knowledge package by HTTPS download. The runner then executes independently; it is not a second AgentForge backend or a required live connection to the platform. |
| Client's AI provider | External system | The provider configured locally by the client for the optional runner. | No direct AgentForge call. Planned: the self-hosted runner uses the client's own key for HTTPS completions. Platform and builder keys are excluded from the export. |

The distinction between current and planned relationships is based on `agents/preview_service.py`, `agents/service.py`, `shared/ai`, `shared/net.py`, the placeholder `testchat` and `delivery` modules, and `frontend/src/widget/widget.ts`. The planned public chat, ZIP and action relationships follow [ADR-007](architecture.md#adr-007-host-approved-agents-on-the-platform) and the [runtime/export design](architecture.md#5-ai-integration). Before final submission, reconcile the diagram with merged feature 008/009 code and remove planned labels only for verified implementations.

## 3. Container (C4 Level 2)
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Sections 3–5 describe the merged implementation at `feaeec0` (26 November 2026). In Figure 2, the public chat URL opens a page in the marketplace SPA. The widget has its own build entry. Its intended visitor interaction is described below.

```mermaid
flowchart TB
    users["Client · Builder · Admin<br/>People"]
    visitor["Visitor<br/>Person"]
    subgraph platform["AgentForge"]
        spa["Marketplace SPA<br/>Container · React / TypeScript"]
        widget["widget.js<br/>Browser script · Vite entry stub"]
        api["API application<br/>Container · FastAPI / Python"]
        db[("Business data and vectors<br/>PostgreSQL 16 / pgvector")]
        files[("Uploaded documents<br/>Local filesystem")]
    end
    platformAI["Platform AI provider<br/>OpenCode Go / DeepSeek"]
    builderAI["Builder's AI provider<br/>OpenAI-compatible endpoint"]
    users -->|Use marketplace screens · browser UI| spa
    visitor -->|Open public route · browser navigation| spa
    spa -->|Read and update resources · HTTPS / JSON| api
    api -->|Query and transact · SQL / TCP 5432| db
    api -->|Save and read uploads · filesystem I/O| files
    api -->|Generate questions and briefs · HTTPS| platformAI
    api -->|Preview a draft · HTTPS| builderAI
```

*Figure 2: AgentForge containers and external AI providers. Each arrow represents an available interaction at the section baseline.*

| Container or browser entry | Responsibility and communication |
|---|---|
| Marketplace SPA | React Router selects screens and TanStack Query manages server data. The SPA calls FastAPI under `/api/v1` over HTTPS (443 in production). Protected calls carry a bearer access token. Authentication requests can send the HttpOnly refresh cookie. Vite serves the app on port 5173 in development. |
| Public chat page (same SPA) | The bare route `/a/:publicKey` renders a placeholder without a role guard. The design calls for an anonymous client of the public chat API. The current page makes no such request. |
| Widget script | Vite builds `widget.js` separately from the React app. The intended host is the client's website, where the script will open the public page in an iframe. The merged entry exports an empty module. |
| API application | A single Python 3.12 process exposes FastAPI routers and owns authorization, business transactions, document processing and outbound AI calls. Live chat-completion requests use HTTPS and a server-side provider key. Brief generation uses the platform key and draft preview uses the builder's key. TEST actions return configured mock responses. Calling an external business API in LIVE mode is pending. |
| Database | PostgreSQL stores accounts, projects, financial records, versioned agent configurations, deployment records and document chunks. SQLAlchemy connects through psycopg using database credentials. The pgvector extension supports similarity queries on the same connection. |
| File storage | `LocalDiskStorage` reads and writes uploaded bytes under `STORAGE_DIR` with the API process's filesystem permissions. The database holds metadata and searchable chunks. This store has no network port. |

Sources for the browser and API boundaries are the [Vite entries](../../src/frontend/vite.config.ts), [delivery routes](../../src/frontend/src/modules/delivery/routes.tsx), [HTTP client](../../src/frontend/src/shared/api/client.ts), [database configuration](../../src/docker-compose.yml) and [storage adapter](../../src/backend/app/shared/storage.py). Figure 4 traces both provider calls.

## 4. Component - Backend (C4 Level 3)
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

All eight modules run in the same API process. Figure 3 follows representative dependencies across module boundaries. For example, approval releases escrow and publishes an event. Delivery handles that event in the same database session and pins the latest submitted version to the deployment.

```mermaid
flowchart TB
    entry["main.py<br/>FastAPI composition root"]
    accounts["accounts · identity"]
    requests["requests · project briefs"]
    proposals["proposals · project lifecycle"]
    wallet["wallet · ledger and escrow"]
    agents["agents · versions and knowledge"]
    admin["admin · moderation"]
    testchat["testchat · router stub"]
    delivery["delivery · deployment creation"]
    events["shared/events.py · event dispatcher"]
    entry -->|Mounts routers and registers handlers · Python| accounts & requests & proposals & wallet & agents & admin & testchat & delivery
    proposals -->|Checks published request · Python| requests
    proposals -->|Holds or releases escrow · Python| wallet
    proposals -->|Publishes ProjectApproved · Python| events
    events -->|Dispatches to create_deployment · Python| delivery
    delivery -->|Gets latest submitted version · Python| agents
    admin -->|Manages users and builders · Python| accounts
```

*Figure 3: FastAPI module composition and the cross-module calls involved in project selection, approval and administration.*

```mermaid
flowchart TB
    requests["requests/service.py<br/>Brief generation"]
    preview["agents/preview_service.py<br/>Builder preview and credentials"]
    net["shared/net.py<br/>Public HTTPS URL validation"]
    runtime["AgentRuntime<br/>Binds model and callbacks"]
    core["agent_core.answer_question<br/>Skill, answer, action or handoff"]
    model["ChatModel<br/>LiveChatModel or FakeChatModel"]
    provider["Configured provider<br/>Platform or builder"]
    knowledge["KnowledgeService<br/>Scope search to agent and selected skill"]
    embed["FastEmbedEmbedder<br/>Local query embedding"]
    repo["agents/repository.py<br/>Retrieve nearest chunks"]
    db[("PostgreSQL / pgvector")]
    preview -->|Validates provider URL · Python| net
    preview -->|Runs draft with builder model · Python| runtime
    runtime -->|Calls answer_question · Python| core
    core -->|Invokes supplied search callback · Python| knowledge
    knowledge -->|Embeds query · Python| embed
    knowledge -->|Calls search_chunks · Python| repo
    repo -->|Orders chunks by cosine distance · SQL| db
    core -->|Requests model completion · Python| model
    requests -->|Requests questions or brief · Python| model
    model -->|Live adapter sends completion · HTTPS| provider
```

*Figure 4: Two AI entry points. Brief generation calls the platform model directly. Builder preview supplies its own model and knowledge-search callback to the runtime.*

| Component | Responsibility and relationships |
|---|---|
| [main.py](../../src/backend/app/main.py) | Mounts each module router under `/api/v1`, registers event handlers and resumes interrupted document processing at startup. |
| accounts | Owns identity, roles and builder profiles. Shared authentication resolves the current user for protected endpoints. |
| [requests](../../src/backend/app/modules/requests/service.py) | Turns client input into follow-up questions and a structured brief through the shared chat gateway. Exposes request state to proposals. |
| [proposals](../../src/backend/app/modules/proposals/service.py) | Checks request eligibility, manages proposals and projects, calls escrow operations and publishes lifecycle events. |
| [wallet](../../src/backend/app/modules/wallet/service.py) | Owns balances and ledger transactions. `EscrowService` holds, releases or refunds project funds. `UsageService` can check funds and charge for an answer. The merged delivery module has no hosted-answer caller yet. |
| agents | Owns templates, drafts, versions, skills, documents and previews. [Document processing](../../src/backend/app/modules/agents/document_service.py) reads uploads, embeds chunks and persists them. |
| [testchat router](../../src/backend/app/modules/testchat/router.py) | Registered with FastAPI, with no test-chat endpoints at this revision. The runtime supports TEST answers for a submitted version, but there is no HTTP path from this router to that method. |
| [delivery event handler](../../src/backend/app/modules/delivery/events.py) | Subscribes to `ProjectApproved`, looks up the version through `AgentService` and inserts a deployment if missing. Its router has no public chat endpoints. |
| [admin](../../src/backend/app/modules/admin/service.py) | Coordinates user and builder administration through accounts services. Other admin routers cover reports and transaction inspection. |
| Shared infrastructure | `auth.py` and `rate_limit.py` support protected and rate-limited operations. `events.py` dispatches in-process notifications, `db.py` supplies database sessions, and `storage.py` accesses files. Builder key management uses `crypto.py` for encryption and `net.py` for URL validation. |
| [Preview service](../../src/backend/app/modules/agents/preview_service.py) and [AgentRuntime](../../src/backend/app/modules/agents/service.py) | Preview constructs a model with the builder's credentials. The runtime passes the configuration, history, search callback and mock action executor to the core. Its LIVE entry raises `NotImplementedError`. |
| [agent_core](../../src/backend/app/shared/ai/agent_core.py) and [gateway](../../src/backend/app/shared/ai/__init__.py) | The core uses the supplied model and callbacks to select a skill, retrieve context and answer or request an action or handoff. The live adapter calls an OpenAI-compatible endpoint. The fake adapter runs locally. |
| KnowledgeService, embedder and [repository](../../src/backend/app/modules/agents/repository.py) | Search combines agent-level and selected-skill document IDs, embeds the question locally, then ranks eligible chunks in pgvector. Returned chunks supply the context and citation references for the answer. |

## 5. Component - Frontend (C4 Level 3)
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

The SPA composes route lists from the eight feature folders. The test-chat screen illustrates the usual path from a rendered page to typed HTTP requests. The public chat route and the widget illustrate two distinct browser entry points.

```mermaid
flowchart TB
    subgraph spa["Marketplace SPA · React / TypeScript"]
        app["app/App.tsx<br/>Providers and router"]
        router["app/router.tsx<br/>Layouts and module routes"]
        auth["shared/auth<br/>AuthProvider, RequireRole and session"]
        pages["modules/*/pages<br/>Feature screens"]
        publicPage["delivery/pages/PublicChatPage<br/>Bare route"]
        hooks["testchat/api.ts<br/>TanStack Query hooks"]
        ui["shared/ui<br/>Screen components"]
        client["shared/api/client.ts<br/>Typed HTTP client"]
    end
    backend["FastAPI · /api/v1"]
    widget["widget/widget.ts<br/>Separate Vite entry · stub"]
    app -->|Builds route tree · React Router| router
    app -->|Mounts AuthProvider · React| auth
    router -->|Renders module screens via route lists · React| pages
    router -->|Registers bare delivery route · React Router| publicPage
    publicPage -->|Renders PlaceholderPage · React| ui
    pages -->|Test chat calls hooks · TypeScript| hooks
    pages -->|Render shared controls · React| ui
    hooks -->|Calls typed endpoints · TypeScript| client
    client -->|Reads or updates session · TypeScript| auth
    client -->|Sends requests · HTTPS / JSON| backend
```

*Figure 5: Browser-side composition, illustrated by test chat. The widget is a separate build entry with no runtime connection at this revision.*

| Component | Responsibility and relationships |
|---|---|
| [App](../../src/frontend/src/app/App.tsx) and query client | Sets up TanStack Query caching, authentication, browser routing and the shared notification component. |
| [Router and layouts](../../src/frontend/src/app/router.tsx) | Combines public, app and bare routes from the feature modules. PublicLayout and AppLayout provide their respective page shells. Role guards limit access to protected screens. |
| [shared/auth](../../src/frontend/src/shared/auth) | AuthProvider exposes session state, RequireRole gates routes, and the session module holds the access token used by the API client. |
| [shared/api](../../src/frontend/src/shared/api/client.ts) | Uses OpenAPI-generated types for requests, attaches the token to protected requests and retries once after refresh on token expiry. |
| [shared/ui](../../src/frontend/src/shared/ui) | Supplies reusable screen controls, notifications and placeholder views to the app and its pages. |
| [Feature modules](../../src/frontend/src/modules) | Accounts handles identity screens, requests handles briefs, proposals handles proposals and projects, and wallet displays balances and transactions. Agents provides builder screens, admin provides moderation screens, and testchat provides the project chat and approval UI. Delivery registers the handoff and visitor routes. |
| [Test-chat hooks](../../src/frontend/src/modules/testchat/api.ts) | The screen uses TanStack Query for projects, sessions, messages and project notes. Mutations update or invalidate cached views. Requests for chat sessions target the contract even though the backend testchat router is still empty. |
| [PublicChatPage](../../src/frontend/src/modules/delivery/pages/PublicChatPage.tsx) | Mounts at `/a/:publicKey` outside the app layout and renders the shared placeholder. Anonymous chat requests remain pending. |
| [Widget entry](../../src/frontend/src/widget/widget.ts) | Built separately by Vite as `widget.js`. It currently mounts no React component, opens no iframe and issues no HTTP call. |

## 6. Deployment
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

TODO: AF-84.

<!-- Add a Mermaid deployment diagram mapping Section 3 containers to actual infrastructure nodes. Describe hardware/cloud services, deployed components and inter-node protocols. Verify the deployed revision and AWS setup rather than assuming the source snapshot is live. -->
