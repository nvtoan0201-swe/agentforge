# AgentForge Software Architecture

**Course:** CS300 - CSC13002 - Introduction to Software Engineering

**Project Assignment:** PA5-2026

**Architecture snapshot:** 17 December 2026, `main` at `fe9e26b`. The snapshot carries forward the module and deployment views from PA4, after features 008 (Test Chat & Approval) and 009 (Delivery & Reviews) were merged. The [PA5 test report](../test/test-report.md) documents later fixes and regression runs.

AgentForge is a web marketplace where clients hire builders to configure custom AI agents. This document covers the technology stack, system context, containers, components and deployment of the whole system, from the PA1 features to the PA4 features. It builds on the [architecture baseline](architecture.md) and the [final Vision Document](../requirements/pa5/vision-document.md).

Section 1 lists the technologies, Section 2 places AgentForge among its users and external systems, Sections 3 to 5 zoom into its containers and components, and Section 6 maps the containers to the infrastructure that runs them.

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 25/11/2026 | Bế Trọng Cường | docs: add software architecture stack and system context (AF-82) |
| 1.1 | 27/11/2026 | Dương Văn Phước | docs: describe C4 containers and components (AF-83) |
| 1.2 | 27/11/2026 | Dương Văn Phước | docs: map AgentForge containers to AWS deployment nodes (AF-84) |
| 1.3 | 28/11/2026 | Nguyễn Văn Toàn | docs: update architecture snapshot and scope to merged PA4 code (AF-82) |
| 1.4 | 28/11/2026 | Nguyễn Văn Toàn | docs: align tech stack with hosted chat, widget and agent package (AF-82) |
| 1.5 | 28/11/2026 | Nguyễn Văn Toàn | docs: show implemented delivery flows in the system context diagram (AF-82) |
| 1.6 | 28/11/2026 | Nguyễn Văn Toàn | docs: describe implemented visitor, action and package interactions (AF-82) |
| 1.7 | 28/11/2026 | Dương Văn Phước | docs: align C4 diagrams with public chat and runtime (AF-83) |
| 1.8 | 28/11/2026 | Dương Văn Phước | docs: update AWS deployment paths and production assumptions (AF-84) |
| 1.9 | 28/11/2026 | Nguyễn Văn Toàn | docs: add delivery management, reviews and package to the backend components (AF-83) |
| 1.10 | 28/11/2026 | Nguyễn Văn Toàn | docs: describe the deployment, review and package components (AF-83) |
| 1.11 | 28/11/2026 | Nguyễn Văn Toàn | docs: add the delivery page to the frontend components (AF-83) |
| 1.12 | 28/11/2026 | Nguyễn Văn Toàn | docs: replace the deployment TODO with the container-to-node mapping (AF-84) |
| 1.13 | 28/11/2026 | Nguyễn Văn Toàn | docs: credit M1 edits on the container, component and deployment sections (AF-83) |
| 1.14 | 28/11/2026 | Nguyễn Văn Toàn | docs: use the C4 label style of Figure 1 in the container, component and deployment diagrams (AF-83) |
| 1.15 | 28/11/2026 | Nguyễn Văn Toàn | docs: record the deployed revision, uvicorn port and AI mode (AF-84) |
| 1.16 | 17/12/2026 | Nguyễn Văn Toàn | docs: finalize architecture and API contract for PA5 (AF-106) |
| 1.17 | 24/12/2026 | Nguyễn Thế Phát | docs: move AuthProvider to AuthLayout and document anonymous public chat route (AF-122) |

## 1. Tech Stack
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường, M1 - Nguyễn Văn Toàn

AgentForge uses a React single-page application and a FastAPI modular monolith. The backend owns business rules and transactions. PostgreSQL stores business records and document vectors. The frontend never calls AI providers directly.

The table reports resolved package versions from [`package-lock.json`](../../src/frontend/package-lock.json) and [`uv.lock`](../../src/backend/uv.lock). Their allowed ranges are declared in [`package.json`](../../src/frontend/package.json) and [`pyproject.toml`](../../src/backend/pyproject.toml). Runtime constraints and the database image tag come from those manifests and [`docker-compose.yml`](../../src/docker-compose.yml). A service or model identifier is not a package version; unpinned tools are identified explicitly.

| Layer | Technology | Version or identifier | Used for | Why this choice / decision reference |
|---|---|---|---|---|
| Frontend | React, TypeScript, Vite | React `19.3.1`; TypeScript `5.9.3`; Vite `8.3.5`; Node.js `>=22` | Builds and serves the browser application for clients, builders and administrators, and the public chat page `/a/:publicKey` for visitors. | Typed SPA with a separate Python API; see [ADR-002](architecture.md#adr-002-react-and-fastapi). |
| Website widget | Plain TypeScript bundle | Built by the same Vite version as a second entry, `dist/widget.js` | A one-line script that a client adds to their website; it shows a chat button and opens the public chat page in an iframe. | No React, imports or API calls, so it stays small; the chat itself runs in the iframe, separated from the host page; see [frontend architecture](frontend-architecture.md). |
| Frontend navigation and state | React Router, TanStack Query | `8.5.1`; `5.105.0` | Routes, protected layouts, server data caching, loading and error states. | Shared patterns for module screens; see [frontend architecture](frontend-architecture.md). |
| Frontend forms | React Hook Form, Zod | `7.91.0`; `4.6.7` | Agent configuration forms and field validation. | Supports structured no-code configuration; see [technology baseline](architecture.md#41-frontend). Server validation remains authoritative. |
| Frontend design system | Tailwind CSS, shadcn/ui source components, Radix UI | Tailwind `4.3.3`; Radix `1.8.1`; shadcn/ui components are repository source, with no separate runtime version | Shared styling and interactive UI primitives. | The team owns component code in `shared/ui`; see [ADR-010](architecture.md#adr-010-shadcnui-for-design-system-components). |
| API contract | OpenAPI, openapi-typescript, openapi-fetch | OpenAPI `3.1`; `7.13.0`; `0.17.0` | Defines `/api/v1` and generates typed frontend requests and responses. | Keeps the SPA and backend aligned; see [API conventions](api-conventions.md) and [contract](api/openapi.yaml). |
| Backend | Python, FastAPI, Pydantic | Python `>=3.12,<3.13`; FastAPI `0.162.0`; Pydantic `2.14.1` | REST endpoints, validated schemas and business services in one modular backend. | Shares Python agent logic and keeps module ownership explicit; see [ADR-001](architecture.md#adr-001-modular-monolith) and [ADR-002](architecture.md#adr-002-react-and-fastapi). |
| Database access | SQLAlchemy, Alembic, psycopg | `2.1.6`; `1.20.1`; `3.3.6` | ORM queries, schema migrations and PostgreSQL connections. | Explicit transactions support wallet and escrow consistency; see [data model](data-model.md) and [ADR-006](architecture.md#adr-006-money-as-integer-cents). |
| Database | PostgreSQL, pgvector | Image `pgvector/pgvector:pg16` (PostgreSQL 16); Python pgvector adapter `0.5.1` | Business records, JSON agent configurations and vector similarity search. | Stores relational data and embeddings together; see [ADR-004](architecture.md#adr-004-local-embedding-model-and-pgvector). The image tag does not pin the server extension's exact version. |
| AI chat | OpenCode Go, DeepSeek, OpenAI-compatible Python client | Model `deepseek-v4.1-flash`; `openai` SDK `3.41.0` | Platform brief generation, client test chat and hosted answers to visitors, all through the same gateway. | Provider configuration is centralized; see [ADR-003](architecture.md#adr-003-deepseek-v41-flash-through-opencode-go). The model is configured through `AI_MODEL`, not bundled locally. |
| Builder AI preview | Builder-selected OpenAI-compatible provider, Fernet encryption | Provider/model selected by builder; `cryptography` `50.0.2` | Runs draft previews with the builder's own key; encrypts the saved key on the backend. | Keeps preview costs with the builder; see [ADR-011](architecture.md#adr-011-builders-preview-agents-with-their-own-ai-key). The API returns only a masked key hint. |
| AI embeddings and runtime | fastembed, local multilingual model, custom agent core | fastembed `0.9.1`; `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`, 384 dimensions; core versioned with source | Embeds document chunks locally, retrieves relevant knowledge and runs the skill/action protocol. | Local embeddings need no provider key; one custom core can serve multiple callers. See [ADR-004](architecture.md#adr-004-local-embedding-model-and-pgvector), [ADR-008](architecture.md#adr-008-own-agent-runtime-without-an-agent-framework) and [ADR-009](architecture.md#adr-009-api-actions-through-a-json-protocol). |
| Authentication | PyJWT, refresh cookie, Argon2 | PyJWT `2.15.1`; argon2-cffi `25.1.0`; access token 15 minutes and refresh token 7 days by default | Backend sign-in, password hashing and token refresh. | Short access tokens and rotating HttpOnly refresh cookies; see [ADR-005](architecture.md#adr-005-jwt-access-token-with-refresh-cookie) and [authentication design](auth-and-permissions.md). No external identity service is required. |
| File storage and parsing | LocalDiskStorage, pypdf, python-docx | Storage implementation versioned with source; pypdf `6.21.4`; python-docx `1.2.0` | Saves uploaded files under `STORAGE_DIR` and extracts knowledge text. | A storage interface allows replacement later; see [components baseline](architecture.md#3-components). S3 is not the implemented upload storage backend. |
| Outbound HTTP | httpx, shared URL validation | httpx `0.28.1`; `shared/net.py` versioned with source | AI HTTPS requests, validation of builder provider URLs, and `call_action`, which executes LIVE business API actions for hosted agents. | Centralizes outbound restrictions; see [AI integration](architecture.md#5-ai-integration) and [ADR-009](architecture.md#adr-009-api-actions-through-a-json-protocol). Only `https` is allowed, private and local addresses are blocked, connections time out after 5 s (10 s for reading), and responses over 5 MB are rejected. |
| Exported agent package | Python program `run_agent.py` with openai, fastembed, numpy, httpx, python-dotenv | Python `>=3.10`; openai `3.41.0`; fastembed `0.9.1`; httpx `0.28.1`; python-dotenv `1.2.4`, pinned in the package's `requirements.txt` | Lets a client run an approved agent on their own machine from the downloaded ZIP. | Generated by `delivery/package/builder.py` from the same agent core as the platform; it reads provider keys only from the client's own `.env`. See [exported package](architecture.md#52-exported-package). |
| Hosting entry and compute | Amazon CloudFront, EC2, nginx, uvicorn, systemd | Managed CloudFront; EC2 `t4g.small`, Amazon Linux 2023, arm64; nginx, uvicorn and systemd come from the operating system and the backend lock file | CloudFront serves HTTPS and forwards requests to EC2; nginx serves the SPA and `widget.js` and proxies `/api` to uvicorn. | One application host fits the modular monolith; see Section 6. |
| Release storage and administration | Amazon S3, AWS Systems Manager (SSM), IAM role | Managed services; no package version | Stores release bundles and installation scripts; administers EC2 through SSM. | Administration without opening SSH; see Section 6. |
| Development environment | Docker Compose, uv, npm | Database image `pgvector/pgvector:pg16`; tool versions not pinned in the cited manifests | Local database startup and reproducible dependency installation from lock files. | Consistent developer environments; see [development setup](dev-setup.md). The checked-in Compose file defines the database service only. |
| Workflow | Git, GitHub, Jira, Spec Kit | Git/Spec Kit versions not pinned; GitHub/Jira are managed services | Source review, AF task tracking and spec-driven feature artifacts. | Fits module ownership and the team workflow; see [conventions](conventions.md). Spec Kit artifacts are kept in `src/specs/`, one folder per feature. |
| Quality tools | pytest, Vitest, React Testing Library, Ruff, mypy, ESLint, Prettier | pytest `9.2.0`; Vitest `5.0.5`; Testing Library React `16.3.3`; Ruff `0.17.3`; mypy `2.4.1`; ESLint `10.13.0`; Prettier `3.9.10` | Backend/frontend tests, static checks and formatting. | Uses the existing Python and Vite toolchains; see [conventions](conventions.md). |

The AI rows have three callers of one agent core. `AgentRuntime` answers in TEST mode for the builder's preview and the client's test chat, where actions return their mock responses. It answers in LIVE mode for hosted visitors, where `call_action` calls the real business API. The exported package runs the same core outside the platform.

## 2. System Context (C4 Level 1)
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường, M1 - Nguyễn Văn Toàn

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
    business["<b>Business APIs</b><br/>[External System]<br/>Builder-configured LIVE actions"]
    website["<b>Client's website</b><br/>[External System]<br/>Embeds the AgentForge widget"]
    runner["<b>Self-hosted agent</b><br/>[External System: client machine]<br/>Optional runner from the exported ZIP"]
    clientAI["<b>Client's AI provider</b><br/>[External System: OpenAI-compatible API]<br/>Client-funded self-hosted answers"]

    client -->|"Creates requests, pays into escrow, test-chats and approves,<br/>manages the hosted agent and downloads its package<br/>[HTTPS / JSON]"| af
    builder -->|"Sends proposals, configures agents and previews drafts<br/>[HTTPS / JSON]"| af
    admin -->|"Manages accounts, builders and reports<br/>[HTTPS / JSON]"| af
    af -->|"Generates briefs, test chat and hosted answers<br/>[HTTPS / chat completions JSON]"| platformAI
    af -->|"Previews drafts with the builder's saved key<br/>[HTTPS / chat completions JSON]"| builderAI
    visitor -->|"Chats through the public link<br/>[HTTPS / JSON]"| af
    visitor -->|"Opens the embedded chat<br/>[HTTPS / browser]"| website
    website -->|"Browser loads widget.js and the chat iframe<br/>[HTTPS / JavaScript and HTML]"| af
    af -->|"Executes LIVE actions<br/>[HTTPS / configured request]"| business
    client -->|"Installs and runs the optional package<br/>[Local filesystem / Python CLI]"| runner
    runner -->|"Generates answers with the client's own key<br/>[HTTPS / chat completions JSON]"| clientAI
    runner -->|"Executes configured actions<br/>[HTTPS / configured request]"| business

    classDef person fill:#e7f0ff,stroke:#315b8a,color:#142c47
    classDef system fill:#dcefe5,stroke:#27704a,color:#123b25,stroke-width:2px
    classDef external fill:#eeeeee,stroke:#777777,color:#222222
    class client,builder,admin,visitor person
    class af system
    class platformAI,builderAI,business,website,clientAI external
    class runner external
    style runner stroke-dasharray: 6 4
```

*Figure 1: AgentForge system context, its users and external dependencies. Every arrow is implemented in the current source. The dashed self-hosted box marks an optional environment that runs outside AgentForge, on the client's machine.*

AgentForge is shown as one software system. Its React application, backend, database, local embeddings and file storage stay inside that boundary and are expanded in Level 2. Registered clients, builders and administrators use its web interface. The AI gateway separates platform credentials, used for briefs, test chat and hosted answers, from builder credentials, used only for draft preview. After approval, anonymous visitors chat with the hosted agent through a public link or a widget on the client's website, and the client's wallet pays for each answer. An optional downloaded runner executes outside the platform and uses the client's own provider key. Neither a real payment gateway nor an email service is an external dependency in this architecture; payments use the internal simulated wallet.

| Element | Type | Description | Interaction with AgentForge |
|---|---|---|---|
| Client | Person | A customer who commissions an agent and owns the resulting project. | Creates requests, compares proposals, pays into escrow from the simulated wallet, test-chats with the agent, approves it or requests changes, manages the hosted agent and reviews the builder over HTTPS/JSON. Downloads the optional agent package as a ZIP. |
| Builder | Person | A provider who proposes solutions and configures an agent through forms. | Sends proposals, edits draft instructions/skills/documents/actions, submits versions and previews a draft over HTTPS/JSON. Preview uses the builder's saved AI credentials. |
| Administrator | Person | A platform operator responsible for moderation and administration. | Uses authenticated HTTPS/JSON endpoints to manage users, builder applications, templates and reports. |
| Visitor | Person | A client's customer without an AgentForge account. | Sends questions through the public chat page `/a/:publicKey` or the embedded widget over HTTPS/JSON. The conversation is identified by an `X-Conversation-Token` header, not a cookie, and each answer is charged to the client's wallet. |
| Platform AI provider | External system | The configured OpenCode Go chat endpoint, with `deepseek-v4.1-flash` as the design baseline model. | AgentForge sends server-side HTTPS chat completion requests through `shared/ai` for briefs, test chat and hosted answers. `AI_MODE=fake` provides deterministic local/test responses without external calls. |
| Builder's AI provider | External system | An OpenAI-compatible provider and model selected by the builder. It may be the same vendor as the platform provider, but uses separate credentials. | The backend decrypts the saved key only for preview and sends HTTPS chat completion requests. Draft preview uses TEST mode, so configured actions return mock responses. See [ADR-011](architecture.md#adr-011-builders-preview-agents-with-their-own-ai-key). |
| Business APIs | External system | HTTPS endpoints configured by builders for agent actions. | The hosted agent calls these endpoints in LIVE mode through `shared/net.py` `call_action`. Preview and test chat use TEST mode, so their actions return mock responses and no business API request is made. |
| Client's website | External system | A site owned and operated outside AgentForge. | Its visitors' browsers load AgentForge's `widget.js` and the public chat iframe over HTTPS. The client can limit the widget to an allowed list of website origins. AgentForge does not host the client's website. |
| Self-hosted agent | External system | An optional Python runner installed from an exported agent ZIP on the client's machine. | The client downloads the approved version's configuration and knowledge index as a ZIP over HTTPS. The runner then executes independently; it is not a second AgentForge backend and needs no connection to the platform. |
| Client's AI provider | External system | The provider configured locally by the client for the optional runner. | No direct AgentForge call. The self-hosted runner uses the client's own key from its local `.env` for HTTPS completions. Platform and builder keys are never included in the export. |

The relationships in Figure 1 can be traced in the source: `agents/preview_service.py` for draft preview, `testchat/service.py` for test chat, `delivery/public_router.py` and `delivery/chat_service.py` for hosted answers and charging, `shared/net.py` for LIVE actions, `delivery/package/builder.py` for the exported ZIP, and `frontend/src/widget/widget.ts` for the website widget. Hosting the approved agent on the platform follows [ADR-007](architecture.md#adr-007-host-approved-agents-on-the-platform), and the runtime and export rules follow the [AI integration design](architecture.md#5-ai-integration).

## 3. Container (C4 Level 2)
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M1 - Nguyễn Văn Toàn, M3 - Nguyễn Thế Phát

Sections 3–5 describe the implementation on `main` after features 008 and 009 were merged. The marketplace and public chat share a React bundle. The widget runs on the client’s website and opens the public chat in an iframe.

```mermaid
flowchart TB
    users(["<b>Client · Builder · Administrator</b><br/>[Person]<br/>Registered marketplace users"])
    visitor(["<b>Visitor</b><br/>[Person]<br/>Client's customer; no account"])
    subgraph platform["AgentForge system boundary"]
        spa["<b>Marketplace SPA</b><br/>[Container: React, TypeScript]<br/>Marketplace screens and public chat at /a/:publicKey"]
        widget["<b>widget.js</b><br/>[Container: TypeScript bundle]<br/>Chat launcher for client websites"]
        api["<b>API application</b><br/>[Container: Python 3.12, FastAPI]<br/>REST API /api/v1 and business modules"]
        db[("<b>Database</b><br/>[Container: PostgreSQL 16, pgvector]<br/>Business data and document vectors")]
        files[("<b>File storage</b><br/>[Container: local filesystem]<br/>Uploaded documents")]
    end
    platformAI["<b>Platform AI provider</b><br/>[External System: OpenCode Go / DeepSeek]"]
    builderAI["<b>Builder's AI provider</b><br/>[External System: OpenAI-compatible API]"]
    business["<b>Business APIs</b><br/>[External System]<br/>Builder-configured LIVE actions"]
    users -->|Use marketplace screens · browser UI| spa
    visitor -->|"Open public link · HTTPS /a/:publicKey"| spa
    visitor -->|"Open widget on client website · browser UI"| widget
    widget -->|"Load /a/:publicKey in iframe · HTTPS"| spa
    spa -->|"Marketplace requests · HTTPS JSON /api/v1"| api
    spa -->|"Public chat · HTTPS JSON /api/v1/public/agents<br/>X-Conversation-Token for messages · cookie-free"| api
    api -->|Query and transact · SQL / TCP 5432| db
    api -->|Save and read uploads · filesystem I/O| files
    api -->|Generate briefs and answer chats · HTTPS| platformAI
    api -->|Run configured LIVE actions · HTTPS| business
    api -->|Preview a draft · HTTPS| builderAI
    classDef person fill:#e7f0ff,stroke:#315b8a,color:#142c47
    classDef container fill:#dcefe5,stroke:#27704a,color:#123b25
    classDef component fill:#f3f8f5,stroke:#27704a,color:#123b25
    classDef external fill:#eeeeee,stroke:#777777,color:#222222
    class users,visitor person
    class spa,widget,api,db,files container
    class platformAI,builderAI,business external
```

*Figure 2: AgentForge containers and external services for the marketplace, public chat and embedded chat.*

| Container or browser entry | Responsibility and communication |
|---|---|
| Marketplace SPA | React Router selects screens and TanStack Query manages server data. The SPA calls FastAPI under `/api/v1` over HTTPS (443 in production). Protected calls carry a bearer access token. Authentication requests can send the HttpOnly refresh cookie. Vite serves the app on port 5173 in development. |
| Public chat page (same SPA) | The anonymous route `/a/:publicKey` renders outside `AuthProvider` and calls `/api/v1/public/agents` endpoints over HTTPS. Public requests omit cookies and never trigger `/api/v1/auth/refresh`. Conversation history and message requests carry `X-Conversation-Token`, issued when the visitor starts a conversation. |
| Widget script | Vite builds `widget.js` separately from the React app. On the client’s website it opens the public page in an iframe and passes the parent origin for the server’s allowed-origin check. |
| API application | A single Python 3.12 process exposes FastAPI routers and owns authorization, business transactions, document processing and outbound AI calls. Live chat-completion requests use HTTPS and a server-side provider key. Brief generation, test chat and hosted chat use the platform AI configuration. Draft preview uses the builder's key. TEST actions return configured mock responses. LIVE actions can call the configured business API over HTTPS. |
| Database | PostgreSQL stores accounts, projects, financial records, versioned agent configurations, deployment records and document chunks. SQLAlchemy connects through psycopg using database credentials. The pgvector extension supports similarity queries on the same connection. |
| File storage | `LocalDiskStorage` reads and writes uploaded bytes under `STORAGE_DIR` with the API process's filesystem permissions. The database holds metadata and searchable chunks. This store has no network port. |

Sources for the browser and API boundaries are the [Vite entries](../../src/frontend/vite.config.ts), [delivery routes](../../src/frontend/src/modules/delivery/routes.tsx), [HTTP client](../../src/frontend/src/shared/api/client.ts), [database configuration](../../src/docker-compose.yml) and [storage adapter](../../src/backend/app/shared/storage.py). Figure 4 traces both provider calls.

## 4. Component - Backend (C4 Level 3)
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M1 - Nguyễn Văn Toàn

All eight modules run in the same API process. Figure 3 follows representative dependencies across module boundaries. For example, approval releases escrow and publishes an event. Delivery handles that event in the same database session and pins the latest submitted version to the deployment.

```mermaid
flowchart TB
    entry["<b>main.py</b><br/>[Component: FastAPI]<br/>Composition root"]
    subgraph modules["Business modules · app/modules"]
        accounts["<b>accounts</b><br/>[Component: Python module]<br/>Identity and profiles"]
        requests["<b>requests</b><br/>[Component: Python module]<br/>Project briefs"]
        proposals["<b>proposals</b><br/>[Component: Python module]<br/>Proposals and project lifecycle"]
        wallet["<b>wallet</b><br/>[Component: Python module]<br/>Ledger and escrow"]
        agents["<b>agents</b><br/>[Component: Python module]<br/>Versions and knowledge"]
        admin["<b>admin</b><br/>[Component: Python module]<br/>Moderation"]
        testchat["<b>testchat</b><br/>[Component: Python module]<br/>Test sessions and decisions"]
        delivery["<b>delivery/router.py</b><br/>[Component: FastAPI router]<br/>DeploymentService, ReviewService, approval handler"]
    end
    publicRouter["<b>delivery/public_router.py</b><br/>[Component: FastAPI router]<br/>Public agent and conversation endpoints"]
    chatService["<b>VisitorChatService</b><br/>[Component: delivery/chat_service.py]<br/>Hosted answers and charging"]
    packageRouter["<b>delivery/package_router.py</b><br/>[Component: FastAPI router]<br/>build_package ZIP download"]
    runtime["<b>AgentRuntime</b><br/>[Component: agents/service.py]<br/>Runs a version in TEST or LIVE mode"]
    usage["<b>UsageService</b><br/>[Component: wallet/service.py]<br/>Charges hosted answers"]
    net["<b>call_action</b><br/>[Component: shared/net.py]<br/>Guarded outbound HTTPS"]
    business["<b>Business API</b><br/>[External System]"]
    events["<b>Event dispatcher</b><br/>[Component: shared/events.py]<br/>In-process domain events"]
    entry -->|Mounts every router and registers event handlers · Python| modules
    proposals -->|Checks published request · Python| requests
    proposals -->|Holds or releases escrow · Python| wallet
    proposals -->|Publishes ProjectApproved · Python| events
    events -->|Dispatches to create_deployment · Python| delivery
    delivery -->|Gets latest submitted version · Python| agents
    admin -->|Manages users and builders · Python| accounts
    testchat -->|Delegates client approval · Python| proposals
    testchat -->|Runs submitted version in TEST mode · Python| runtime
    delivery -->|Checks project membership via ProjectService · Python| proposals
    delivery -->|Updates builder rating via UserService.record_rating · Python| accounts
    delivery -->|Includes public routes · Python| publicRouter
    delivery -->|Includes package route · Python| packageRouter
    packageRouter -->|Reads approved version and documents · Python| agents
    publicRouter -->|Starts conversations and handles messages · Python| chatService
    chatService -->|Answers with deployed version in LIVE mode · Python| runtime
    chatService -->|"Charges stored replies via charge_answer · Python"| usage
    runtime -->|"Executes configured action via call_action · Python"| net
    net -->|Calls configured endpoint · HTTPS| business
    classDef person fill:#e7f0ff,stroke:#315b8a,color:#142c47
    classDef container fill:#dcefe5,stroke:#27704a,color:#123b25
    classDef component fill:#f3f8f5,stroke:#27704a,color:#123b25
    classDef external fill:#eeeeee,stroke:#777777,color:#222222
    class entry,accounts,requests,proposals,wallet,agents,admin,testchat,delivery,publicRouter,chatService,packageRouter,runtime,usage,net,events component
    class business external
```

*Figure 3: FastAPI module composition and dependencies for project approval, test chat, hosted agent management, reviews, hosted chat, package download and administration.*

```mermaid
flowchart TB
    requests["<b>requests/service.py</b><br/>[Component: Python]<br/>Brief generation"]
    preview["<b>agents/preview_service.py</b><br/>[Component: Python]<br/>Builder preview and credentials"]
    testchat["<b>testchat/service.py</b><br/>[Component: Python]<br/>Client test chat"]
    hosted["<b>delivery/chat_service.py</b><br/>[Component: Python]<br/>Hosted visitor chat"]
    net["<b>shared/net.py</b><br/>[Component: httpx]<br/>URL validation and LIVE action HTTP client"]
    business["<b>Business API</b><br/>[External System]"]
    runtime["<b>AgentRuntime</b><br/>[Component: Python]<br/>Binds model and callbacks"]
    core["<b>agent_core.answer_question</b><br/>[Component: Python]<br/>Skill, answer, action or handoff"]
    model["<b>ChatModel</b><br/>[Component: openai SDK]<br/>LiveChatModel or FakeChatModel"]
    provider["<b>AI provider</b><br/>[External System]<br/>Platform or builder"]
    knowledge["<b>KnowledgeService</b><br/>[Component: Python]<br/>Scope search to agent and selected skill"]
    embed["<b>FastEmbedEmbedder</b><br/>[Component: fastembed]<br/>Local query embedding"]
    repo["<b>agents/repository.py</b><br/>[Component: SQLAlchemy]<br/>Retrieve nearest chunks"]
    db[("<b>Database</b><br/>[Container: PostgreSQL 16, pgvector]")]
    preview -->|Validates provider URL · Python| net
    preview -->|Runs draft with builder model · Python| runtime
    testchat -->|Uses submitted version and platform model in TEST mode · Python| runtime
    hosted -->|Uses pinned version and platform model in LIVE mode · Python| runtime
    runtime -->|Supplies LIVE action callback · Python| net
    net -->|Calls configured action endpoint · HTTPS| business
    runtime -->|Calls answer_question · Python| core
    core -->|Invokes supplied search callback · Python| knowledge
    knowledge -->|Embeds query · Python| embed
    knowledge -->|Calls search_chunks · Python| repo
    repo -->|Orders chunks by cosine distance · SQL| db
    core -->|Requests model completion · Python| model
    requests -->|Requests questions or brief · Python| model
    model -->|Live adapter sends completion · HTTPS| provider
    classDef person fill:#e7f0ff,stroke:#315b8a,color:#142c47
    classDef container fill:#dcefe5,stroke:#27704a,color:#123b25
    classDef component fill:#f3f8f5,stroke:#27704a,color:#123b25
    classDef external fill:#eeeeee,stroke:#777777,color:#222222
    class requests,preview,testchat,hosted,net,runtime,core,model,knowledge,embed,repo component
    class db container
    class business,provider external
```

*Figure 4: Brief generation calls the platform chat gateway directly. Builder preview, client test chat and hosted chat use the shared agent runtime.*

| Component | Responsibility and relationships |
|---|---|
| [main.py](../../src/backend/app/main.py) | Mounts each module router under `/api/v1`, registers event handlers and resumes interrupted document processing at startup. |
| accounts | Owns identity, roles and builder profiles. Shared authentication resolves the current user for protected endpoints. |
| [requests](../../src/backend/app/modules/requests/service.py) | Turns client input into follow-up questions and a structured brief through the shared chat gateway. Exposes request state to proposals. |
| [proposals](../../src/backend/app/modules/proposals/service.py) | Checks request eligibility, manages proposals and projects, calls escrow operations and publishes lifecycle events. |
| [wallet](../../src/backend/app/modules/wallet/service.py) | Owns balances and ledger transactions. `EscrowService` holds, releases or refunds project funds. `UsageService` checks funds and charges the Client wallet when the hosted reply is stored. |
| agents | Owns templates, drafts, versions, skills, documents and previews. [Document processing](../../src/backend/app/modules/agents/document_service.py) reads uploads, embeds chunks and persists them. |
| [testchat](../../src/backend/app/modules/testchat/service.py) | Manages client test-chat sessions and messages. Test answers run in TEST mode against the version recorded on the session. Project decisions delegate to proposals. |
| [delivery event handler](../../src/backend/app/modules/delivery/events.py) | Subscribes to `ProjectApproved`, looks up the version through `AgentService` and inserts a deployment if missing. |
| [DeploymentService and ReviewService](../../src/backend/app/modules/delivery/service.py) | Serve the client's hosted agent management behind `delivery/router.py`: read the deployment, change status, welcome message, allowed origins and daily limit, rotate the share key, and list visitor conversations with a handoff filter. Each call first checks project membership through `ProjectService` and answers not found to anyone but the client. `ReviewService` stores one review per member of an approved project and updates the builder's rating through `UserService.record_rating`. |
| [Package router](../../src/backend/app/modules/delivery/package_router.py) and [builder](../../src/backend/app/modules/delivery/package/builder.py) | Let the client of an approved project download a ZIP with `agent.json`, the knowledge index, `run_agent.py`, `requirements.txt`, `.env.example` and a README. The builder reads the approved version and its documents through `AgentService` and never includes platform keys. |
| [Public router](../../src/backend/app/modules/delivery/public_router.py) and [VisitorChatService](../../src/backend/app/modules/delivery/chat_service.py) | Expose anonymous agent lookup, conversation creation, history and replies. The service checks access, availability and usage, calls the pinned version in LIVE mode, and stores the exchange and wallet charge together. |
| [LIVE action client](../../src/backend/app/shared/net.py) | `call_action` sends a configured HTTPS request with destination validation, timeouts and response-size limits. |
| [admin](../../src/backend/app/modules/admin/service.py) | Coordinates user and builder administration through accounts services. Other admin routers cover reports and transaction inspection. |
| Shared infrastructure | `auth.py` and `rate_limit.py` support protected and rate-limited operations. `events.py` dispatches in-process notifications, `db.py` supplies database sessions, and `storage.py` accesses files. Builder key management uses `crypto.py` for encryption and `net.py` for URL validation. |
| [Preview service](../../src/backend/app/modules/agents/preview_service.py) and [AgentRuntime](../../src/backend/app/modules/agents/service.py) | Preview constructs a model with the builder's credentials. The runtime passes the configuration, history, search callback and action executor to the core. TEST uses mock responses. LIVE uses `call_action` when the runtime requests an external action. |
| [agent_core](../../src/backend/app/shared/ai/agent_core.py) and [gateway](../../src/backend/app/shared/ai/__init__.py) | The core uses the supplied model and callbacks to select a skill, retrieve context and answer or request an action or handoff. The live adapter calls an OpenAI-compatible endpoint. The fake adapter runs locally. |
| KnowledgeService, embedder and [repository](../../src/backend/app/modules/agents/repository.py) | Search combines agent-level and selected-skill document IDs, embeds the question locally, then ranks eligible chunks in pgvector. Returned chunks supply the context and citation references for the answer. |

## 5. Component - Frontend (C4 Level 3)
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M1 - Nguyễn Văn Toàn, M3 - Nguyễn Thế Phát

The SPA composes route lists from the eight feature folders. The test-chat and delivery screens illustrate the usual path from a rendered page to typed HTTP requests. The public chat route and the widget illustrate two distinct browser entry points.

```mermaid
flowchart TB
    subgraph spa["Marketplace SPA · React / TypeScript"]
        app["<b>app/App.tsx</b><br/>[Component: React]<br/>QueryClient, RouterProvider and Toaster"]
        router["<b>app/router.tsx</b><br/>[Component: React Router]<br/>Layouts, AuthLayout and module routes"]
        auth["<b>shared/auth</b><br/>[Component: React context]<br/>AuthProvider, RequireRole and session"]
        pages["<b>modules/*/pages</b><br/>[Component: React]<br/>Feature screens, including DeliveryPage"]
        publicPage["<b>PublicChatPage</b><br/>[Component: React]<br/>Anonymous route /a/:publicKey"]
        publicApi["<b>delivery/publicApi.ts</b><br/>[Component: TanStack Query]<br/>Public chat hooks"]
        publicClient["<b>shared/api/publicClient.ts</b><br/>[Component: openapi-fetch]<br/>Cookie-free typed HTTP client"]
        hooks["<b>testchat/api.ts</b><br/>[Component: TanStack Query]<br/>Test chat hooks"]
        deliveryApi["<b>delivery/api.ts</b><br/>[Component: TanStack Query]<br/>Deployment, conversation and review hooks, downloadPackage"]
        ui["<b>shared/ui</b><br/>[Component: React]<br/>Screen components"]
        client["<b>shared/api/client.ts</b><br/>[Component: openapi-fetch]<br/>Typed HTTP client"]
    end
    backend["<b>API application</b><br/>[Container: FastAPI]<br/>/api/v1"]
    widget["<b>widget.js</b><br/>[Container: TypeScript bundle]<br/>Built from widget/widget.ts"]
    app -->|Builds route tree · React Router| router
    router -->|Mounts AuthProvider in AuthLayout · React| auth
    router -->|Renders module screens via route lists · React| pages
    router -->|Registers anonymous route outside AuthLayout · React Router| publicPage
    widget -->|"Opens public route in iframe · HTTPS"| publicPage
    publicPage -->|Uses public chat hooks · TypeScript| publicApi
    publicApi -->|Sends conversation token for message requests · TypeScript| publicClient
    publicClient -->|"Calls /api/v1/public/agents without cookies · HTTPS JSON"| backend
    pages -->|Test chat calls hooks · TypeScript| hooks
    pages -->|Render shared controls · React| ui
    pages -->|DeliveryPage calls hooks · TypeScript| deliveryApi
    hooks -->|Calls typed endpoints · TypeScript| client
    deliveryApi -->|Calls typed endpoints, downloads the ZIP as a blob · TypeScript| client
    client -->|Reads or updates session · TypeScript| auth
    client -->|Sends requests · HTTPS / JSON| backend
    classDef person fill:#e7f0ff,stroke:#315b8a,color:#142c47
    classDef container fill:#dcefe5,stroke:#27704a,color:#123b25
    classDef component fill:#f3f8f5,stroke:#27704a,color:#123b25
    classDef external fill:#eeeeee,stroke:#777777,color:#222222
    class app,router,auth,pages,publicPage,publicApi,publicClient,hooks,deliveryApi,ui,client component
    class backend,widget container
```

*Figure 5: Browser-side composition for authenticated test chat and hosted agent management, and for anonymous public chat, including the widget iframe and separate API clients.*

| Component | Responsibility and relationships |
|---|---|
| [App](../../src/frontend/src/app/App.tsx) and query client | Sets up TanStack Query caching, browser routing and the shared notification component. |
| [Router and layouts](../../src/frontend/src/app/router.tsx) | Combines anonymous, public, app and bare routes from the feature modules. `AuthLayout` mounts `AuthProvider` around non-anonymous routes, keeping `/a/:publicKey` outside `AuthProvider` so it never calls `/api/v1/auth/refresh`. `PublicLayout` and `AppLayout` provide their respective page shells, and role guards limit access to protected screens. |
| [shared/auth](../../src/frontend/src/shared/auth) | AuthProvider exposes session state, RequireRole gates routes, and the session module holds the access token used by the API client. |
| [shared/api](../../src/frontend/src/shared/api/client.ts) | Uses OpenAPI-generated types for requests, attaches the token to protected requests and retries once after refresh on token expiry. |
| [shared/ui](../../src/frontend/src/shared/ui) | Supplies reusable screen controls and notifications to the app and its pages. |
| [Feature modules](../../src/frontend/src/modules) | Accounts handles identity screens, requests handles briefs, proposals handles proposals and projects, and wallet displays balances and transactions. Agents provides builder screens, admin provides moderation screens, and testchat provides the project chat and approval UI. Delivery provides the client's hosted agent page at `/projects/:id/delivery` and the visitor chat at `/a/:publicKey`. |
| [Test-chat hooks](../../src/frontend/src/modules/testchat/api.ts) | The screen uses TanStack Query for projects, sessions, messages and project notes. Mutations update or invalidate cached views after changes to sessions, messages and project decisions. |
| [DeliveryPage](../../src/frontend/src/modules/delivery/pages/DeliveryPage.tsx) and [delivery hooks](../../src/frontend/src/modules/delivery/api.ts) | The client sees the share card with link and widget code, usage cards, settings, visitor conversations and the review form; the builder sees only the review form. The hooks read and update the deployment, rotate the key, page conversations, write reviews, and `downloadPackage` saves the ZIP under the name from `Content-Disposition`. |
| [PublicChatPage](../../src/frontend/src/modules/delivery/pages/PublicChatPage.tsx) | Mounts at `/a/:publicKey` as an anonymous route outside both the app layout and `AuthProvider`, rendering visitor chat for both links and iframe embeds. |
| [Public chat hooks](../../src/frontend/src/modules/delivery/publicApi.ts) and [public API client](../../src/frontend/src/shared/api/publicClient.ts) | Fetch the public agent, start a conversation, and read or send messages using the conversation token. The public API client omits cookies and uses the OpenAPI types. |
| [Widget entry](../../src/frontend/src/widget/widget.ts) | Built separately by Vite as `widget.js`. It creates the launcher and embeds the public route in an iframe. The page inside the iframe makes public API calls. |

## 6. Deployment
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M1 - Nguyễn Văn Toàn

The browser runs the SPA. CloudFront receives its HTTPS requests and forwards them to a single EC2 origin in Sydney (`ap-southeast-2`). On that host, nginx serves the frontend build and forwards API requests to FastAPI. Each container of Section 3 is placed on the node that runs it: the SPA and `widget.js` in the browser, the API application and file storage on the EC2 host, and the database in a Docker container on the same host. The running deployment was installed from `main` (`893c7c5`) on 28 November 2026 and uses `AI_MODE=fake`, so production makes no calls to an external model.

```mermaid
flowchart TB
    subgraph device["User device · browser"]
        browser["<b>Marketplace SPA</b><br/>[Container: React, TypeScript]<br/>App and public chat at /a/:publicKey"]
        widget["<b>widget.js</b><br/>[Container: TypeScript bundle]<br/>Runs on the client's website"]
    end
    subgraph cdn["Amazon CloudFront · CDN"]
        edge["<b>HTTPS entry point</b><br/>Forwards to the origin"]
    end
    subgraph ec2["Amazon EC2 · t4g.small · Amazon Linux 2023"]
        nginx["<b>nginx</b><br/>Serves dist/ and proxies /api"]
        api["<b>API application</b><br/>[Container: FastAPI on uvicorn]<br/>Managed by systemd"]
        disk[("<b>File storage</b><br/>[Container: local filesystem]<br/>STORAGE_DIR on disk")]
        subgraph docker["Docker container on the EC2 host"]
            db[("<b>Database</b><br/>[Container: PostgreSQL 16, pgvector]")]
        end
        ops["<b>Host administration</b><br/>SSM agent and release installation"]
    end
    subgraph releases["Amazon S3"]
        artifacts["Release bundles and installation scripts"]
    end
    subgraph management["AWS Systems Manager"]
        commands["Run Command"]
    end
    subgraph providers["External AI services"]
        ai["Platform or builder-selected AI provider"]
    end
    subgraph business["External business service"]
        action["Builder-configured action endpoint"]
    end
    widget -->|"Fetch widget.js · HTTPS 443"| edge
    widget -->|"Open public chat iframe · HTTPS"| browser
    browser -->|"Fetch page and assets, call API · HTTPS 443"| edge
    edge -->|"Forward origin requests · HTTP 80"| nginx
    nginx -->|"Proxy /api · HTTP 127.0.0.1:8000"| api
    api -->|"Read and write records and vectors · TCP 5432"| db
    api -->|"Read and write uploads · local file I/O"| disk
    api -.->|"When using an external model · HTTPS 443"| ai
    api -->|"Execute configured LIVE action · HTTPS"| action
    ops -->|"Download release with instance role · HTTPS 443"| artifacts
    ops -->|"Receive admin commands via outbound channel · HTTPS 443"| commands
    classDef container fill:#dcefe5,stroke:#27704a,color:#123b25
    classDef external fill:#eeeeee,stroke:#777777,color:#222222
    class browser,widget,api,disk,db container
    class ai,action external
```

*Figure 6: AWS deployment nodes and application paths. The dashed AI path applies when an external model is selected.*

| Node and hardware or service | Deployed components and responsibility | Connections |
|---|---|---|
| User device · browser | Runs the SPA and public chat. On client websites, `widget.js` opens the public chat page in an iframe. | Fetches frontend assets and sends API requests to CloudFront over HTTPS 443. |
| CDN · Amazon CloudFront | Provides the public HTTPS endpoint for both assets and API traffic. | Forwards to nginx on HTTP 80. The EC2 security group restricts origin ingress to CloudFront. |
| Application host · EC2 t4g.small, arm64, Amazon Linux 2023, 20 GB gp3 | nginx serves the frontend build. systemd supervises uvicorn. The API stores uploaded files under `STORAGE_DIR` on local disk. | nginx proxies `/api` to Uvicorn on `127.0.0.1:8000` over loopback HTTP. Local file I/O uses no network port. |
| Database · Docker on the same EC2 host | Runs the `pgvector/pgvector:pg16` image for relational data and vector search. | The API connects using PostgreSQL over TCP 5432. The production database port is bound to loopback. |
| Release storage · Amazon S3 | Stores versioned release packages and installation scripts. | The EC2 host downloads artifacts over HTTPS 443 using its IAM role. |
| Administration · AWS Systems Manager | Runs installation and administration commands on EC2 through the SSM agent. | The host establishes an outbound management channel over HTTPS 443. SSH ingress is closed. |
| External AI providers | Supply completions when the backend selects an external model. Platform brief generation, test chat and hosted chat respect `AI_MODE`. The `fake` platform adapter answers locally. Builder preview uses the builder-configured provider. | Conditional outbound HTTPS 443 from the API. |
| External business APIs | Supply the endpoints invoked by `shared/net.py` `call_action` when a hosted agent requests a LIVE action. | Outbound HTTPS from the API, typically port 443. |

**Final demo.** The PA5 demo runs on the development setup below with `AI_MODE=live`, so that the AI brief, the test chat and the hosted answers call the platform AI provider. The EC2 deployment above keeps `AI_MODE=fake`.

**Development.** Docker Compose starts PostgreSQL with pgvector on port 5432. Developers run the API with `uv run fastapi dev app/main.py` on port 8000 and the Vite server with `npm run dev` on port 5173. The browser sends requests directly to the local API. See the [development setup](dev-setup.md), [Vite entries](../../src/frontend/vite.config.ts), [storage adapter](../../src/backend/app/shared/storage.py) and [agent runtime](../../src/backend/app/modules/agents/service.py).
