# AgentForge Software Architecture

**Course:** CS300 - CSC13002 - Introduction to Software Engineering

**Project Assignment:** PA4-2026

**Architecture snapshot:** 28 November 2026, `main` after features 008 (Test Chat & Approval) and 009 (Delivery & Reviews) were merged

AgentForge is a web marketplace where clients hire builders to configure custom AI agents. This document covers the technology stack, system context, containers, components and deployment of the whole system, from the PA1 features to the PA4 features. It builds on the [architecture baseline](architecture.md) and the [Vision Document](../requirements/pa3/vision-document.md).

Section 1 lists the technologies, Section 2 places AgentForge among its users and external systems, Sections 3 to 5 zoom into its containers and components, and Section 6 maps the containers to the infrastructure that runs them.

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
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

TODO: AF-83.

<!-- Add a Mermaid container diagram and caption, followed by a table describing each container's responsibility, services, technology and communication protocols. Use the merged implementation at code freeze. -->

## 4. Component - Backend (C4 Level 3)
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

TODO: AF-83.

<!-- Add a Mermaid diagram of the main backend components for representative features. Describe each component's responsibility and relationships, using actual module and service names. -->

## 5. Component - Frontend (C4 Level 3)
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

TODO: AF-83.

<!-- Add a Mermaid diagram of the main frontend components for representative features. Explain responsibilities, route/page composition, API access and relationships. -->

## 6. Deployment
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

The browser runs the SPA. CloudFront receives its HTTPS requests and forwards them to a single EC2 origin in Sydney (`ap-southeast-2`). On that host, nginx serves the frontend build and forwards API requests to FastAPI. The application paths shown below follow source revision `7314c62`.

TODO: Confirm the revision running in production, the Uvicorn loopback port and production `AI_MODE`.

```mermaid
flowchart TB
    subgraph device["User device · browser"]
        browser["<b>Marketplace SPA</b><br/>React app and public chat at /a/:publicKey"]
        widget["<b>widget.js</b><br/>Runs on the client's website"]
    end
    subgraph cdn["Amazon CloudFront · CDN"]
        edge["<b>HTTPS entry point</b><br/>Forwards to the origin"]
    end
    subgraph ec2["Amazon EC2 · t4g.small · Amazon Linux 2023"]
        nginx["<b>nginx</b><br/>Serves dist/ and proxies /api"]
        api["<b>API application</b><br/>FastAPI on uvicorn, managed by systemd"]
        disk[("<b>File storage</b><br/>STORAGE_DIR on disk")]
        subgraph docker["Docker container on the EC2 host"]
            db[("<b>Database</b><br/>PostgreSQL 16 and pgvector")]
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
    nginx -->|"Proxy /api · HTTP on loopback"| api
    api -->|"Read and write records and vectors · TCP 5432"| db
    api -->|"Read and write uploads · local file I/O"| disk
    api -.->|"When using an external model · HTTPS 443"| ai
    api -->|"Execute configured LIVE action · HTTPS"| action
    ops -->|"Download release with instance role · HTTPS 443"| artifacts
    ops -->|"Receive admin commands via outbound channel · HTTPS 443"| commands
    classDef external fill:#eee,stroke:#555,color:#111
    class ai,action external
```

*Figure 6: AWS deployment nodes and application paths. The dashed AI path applies when an external model is selected.*

| Node and hardware or service | Deployed components and responsibility | Connections |
|---|---|---|
| User device · browser | Runs the SPA and public chat. On client websites, `widget.js` opens the public chat page in an iframe. | Fetches frontend assets and sends API requests to CloudFront over HTTPS 443. |
| CDN · Amazon CloudFront | Provides the public HTTPS endpoint for both assets and API traffic. | Forwards to nginx on HTTP 80. The EC2 security group restricts origin ingress to CloudFront. |
| Application host · EC2 t4g.small, arm64, Amazon Linux 2023, 20 GB gp3 | nginx serves the frontend build. systemd supervises uvicorn. The API stores uploaded files under `STORAGE_DIR` on local disk. | nginx proxies `/api` to Uvicorn over loopback HTTP. Local file I/O uses no network port. |
| Database · Docker on the same EC2 host | Runs the `pgvector/pgvector:pg16` image for relational data and vector search. | The API connects using PostgreSQL over TCP 5432. The production database port is bound to loopback. |
| Release storage · Amazon S3 | Stores versioned release packages and installation scripts. | The EC2 host downloads artifacts over HTTPS 443 using its IAM role. |
| Administration · AWS Systems Manager | Runs installation and administration commands on EC2 through the SSM agent. | The host establishes an outbound management channel over HTTPS 443. SSH ingress is closed. |
| External AI providers | Supply completions when the backend selects an external model. Platform brief generation, test chat and hosted chat respect `AI_MODE`. The `fake` platform adapter answers locally. Builder preview uses the builder-configured provider. | Conditional outbound HTTPS 443 from the API. |
| External business APIs | Supply the endpoints invoked by `shared/net.py` `call_action` when a hosted agent requests a LIVE action. | Outbound HTTPS from the API, typically port 443. |

**Development.** Docker Compose starts PostgreSQL with pgvector on port 5432. Developers run the API with `uv run fastapi dev app/main.py` on port 8000 and the Vite server with `npm run dev` on port 5173. The browser sends requests directly to the local API. See the [development setup](dev-setup.md), [Vite entries](../../src/frontend/vite.config.ts), [storage adapter](../../src/backend/app/shared/storage.py) and [agent runtime](../../src/backend/app/modules/agents/service.py).
