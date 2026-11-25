# Implementation Plan: Hosted Agents, Package Download and Reviews

**Branch**: `docs/AF-75-speckit-009` (implementation branches: `feat/AF-78-…` to `feat/AF-81-…`) | **Date**: 2026-11-24 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/009-delivery-reviews/spec.md`

## Summary

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Feature 009 fills the `delivery` module: four tables, thirteen endpoints, two pages and the widget script. When a project is approved, a `ProjectApproved` handler creates a hosted agent (deployment). The client manages it on `/projects/:id/delivery`; visitors chat with it on `/a/:publicKey` or through `widget.js`; every answer is charged once to the client's simulated wallet through `UsageService`. The client can download the approved agent as a ZIP package that runs on its own, and both members can review each other.

Three small changes outside `delivery` are part of the feature, each reviewed by its owner: the live-action HTTP client in `shared/net.py`, `LIVE` mode and token counts in `agents.AgentRuntime` and `shared/ai`, and one new `AgentService.get_knowledge_chunks` method for the package index (research R4 to R6). The hard parts are the visitor message (six checks in a fixed order, the model called with no transaction open, then one locked transaction that charges exactly once; research R2 and R3) and a package that runs without the platform.

## Technical Context

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**Language/Version**: Python 3.12 (backend and exported runner, which must also run on Python 3.10+); TypeScript with React 19 (frontend and widget)

**Primary Dependencies**: FastAPI, Pydantic v2, SQLAlchemy 2, Alembic, httpx (live actions), openai (AI gateway), fastembed and numpy (runner); React Router, TanStack Query, React Hook Form with Zod, openapi-fetch, Tailwind CSS and the board styles. No new package (constitution VII); the runner's `requirements.txt` lists `openai`, `fastembed`, `numpy`, `httpx`, `python-dotenv` with versions that install on Python 3.10, chosen separately from `uv.lock` (research R14).

**Storage**: PostgreSQL 16; new tables `deployments`, `visitor_conversations`, `visitor_messages`, `reviews` ([data-model.md](data-model.md)); package files built in memory from stored documents, never written to disk

**Testing**: pytest with the test database and the fake model, including two-session concurrency tests; a package test that creates a Python 3.10 environment with `uv venv --python 3.10`, installs the package's `requirements.txt` and runs `run_agent.py --question` with the fake model; tests that change the deployment, its key or its origins while a stubbed model is answering; Vitest, React Testing Library and MSW for the pages and the widget

**Target Platform**: Web application (modular monolith backend, single-page frontend with a second build entry for `widget.js`), local Docker database

**Project Type**: Web application (`src/backend` + `src/frontend`)

**Performance Goals**: platform processing of a visitor answer under 10 s excluding the AI provider and external APIs (Vision 6.2); no row lock held while the model or a live action runs

**Constraints**: contract-first (`openapi.yaml`, tags `delivery` and `public`); `delivery` reads and writes only its four tables; every charge in one transaction with row locks; public endpoints without cookies or `Authorization`; live actions https-only, public addresses only, no redirects, 5 s connect, 10 s read, 5 MB; the platform AI key never reaches the browser, a log or the package; pages match the Delivery and PublicChat boards at 1440 px and work from 360 px

**Scale/Scope**: 13 endpoints, 4 tables, 2 pages, 1 widget script, 8 user stories, 35 functional requirements, 4 implementation phases (AF-78 to AF-81)

## Constitution Check

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

*GATE: Must pass before Phase 0 research. Re-checked after Phase 1 design.*

| Principle | Gate | Pre-design | Post-design |
|---|---|---|---|
| I. Code Quality | Follow the merged modules (`wallet`, `admin`): router → service → repository; small functions | Pass | Pass |
| II. Security | Server-side validation of every body, query and header; no secrets; https-only outbound calls; platform key never exported or logged | Pass | Pass (R1, R4, R5; FR-026, FR-034) |
| III. Testing | A test for every rule of "Test bắt buộc", every error code and every forbidden case; concurrency tests for the daily limit and the charge | Pass | Pass ([quickstart.md](quickstart.md)) |
| IV. Git Workflow | One branch and pull request per Jira task (AF-78 to AF-81), Jira key in every commit | Pass | Pass |
| V. Documentation | English Markdown, Mermaid, attribution line under every heading | Pass | Pass |
| VI. Architecture | `delivery` calls only `proposals`, `agents`, `wallet`, `accounts` services; never reads their tables; AI calls through `shared/ai`, live actions through `shared/net.py`; hosted answers through `AgentRuntime` with the platform key | Pass | **Pass with prerequisite**: one new method `AgentService.get_knowledge_chunks` (R6), reviewed by M3; `modules.md` 5.4 already lists it (updated in this pull request) |
| VII. Technology Stack | No new library; runner packages from `architecture.md` 4.4 | Pass | Pass |
| VIII. API Contract | Exactly the 13 endpoints and schemas of `openapi.yaml`; errors through `AppError`; the public page uses the credential-free `publicApi` exported by `shared/api/publicClient.ts` with the generated types | Pass | Pass ([contracts/delivery-api.md](contracts/delivery-api.md), R9) |
| IX. Data | Migration `delivery: create deployments, conversations and reviews`; statuses from `state-machines.md` 7; integer cents; charge in one transaction with `FOR UPDATE` | Pass | Pass ([data-model.md](data-model.md); two token columns added to `data-model.md` 3.7 in this pull request) |
| X. Auth | Auth dependency on every non-public route; public routes protected by key, conversation token, rate limits and daily limits; forbidden test per endpoint | Pass | Pass (R7) |

No violation needs justification, so Complexity Tracking is empty.

## Project Structure

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

### Documentation (this feature)

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

```text
specs/009-delivery-reviews/
├── spec.md
├── plan.md                    # this file
├── research.md                # R1–R12 decisions
├── data-model.md              # the four tables and the services read through
├── quickstart.md              # validation guide and demo script
├── contracts/delivery-api.md  # the 13 endpoints, check order and called interfaces
├── checklists/requirements.md
└── tasks.md                   # created by /speckit-tasks
```

### Source Code (repository root: `src/`)

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

```text
backend/
├── app/modules/delivery/
│   ├── models.py              # AF-78: Deployment, VisitorConversation, VisitorMessage, Review
│   ├── repository.py          # AF-78: deployments, management lists, reviews
│   ├── schemas.py             # AF-78 creates; AF-79 and AF-81 append their schemas
│   ├── router.py              # AF-78: endpoints 1–5, 11–13; includes public_router and package_router
│   ├── service.py             # AF-78: DeploymentService, ReviewService
│   ├── events.py              # AF-78: ProjectApproved handler
│   ├── seed.py                # AF-78: seeded deployment and conversation (R12)
│   ├── errors.py              # exists
│   ├── public_router.py       # AF-79: endpoints 6–9
│   ├── public_deps.py         # AF-79: get_deployment_by_public_key, get_visitor_conversation
│   ├── chat_service.py        # AF-79: VisitorChatService (checks, answer, charge)
│   ├── chat_repository.py     # AF-79: lock, counters, message inserts, platform total
│   ├── package_router.py      # AF-81: endpoint 10
│   └── package/
│       ├── builder.py         # AF-81: ZIP assembly
│       ├── runner_cli.py      # AF-81: command-line wrapper of run_agent.py
│       └── templates/         # AF-81: README.md, .env.example, requirements.txt
├── app/modules/agents/service.py     # AF-79: AgentRuntime LIVE + tokens; AF-81: get_knowledge_chunks (R6)
├── app/modules/agents/repository.py  # AF-81: chunk query for a version
├── app/shared/net.py                 # AF-79: require_public_action_url, call_action (R1, R4)
├── app/shared/ai/{protocol,live,fake,agent_core}.py  # AF-79: token counts and log line (R5)
├── migrations/versions/<date>-<rev>_delivery_create_deployments_conversations_and_reviews.py  # AF-78
└── tests/
    ├── modules/delivery/
    │   ├── conftest.py                    # AF-78: approved project and deployment fixtures
    │   ├── test_tables.py                 # AF-78
    │   ├── test_project_approved.py       # AF-78
    │   ├── test_deployment_api.py         # AF-78
    │   ├── test_conversations_api.py      # AF-78
    │   ├── test_reviews_api.py            # AF-78
    │   ├── test_public_agent_api.py       # AF-79
    │   ├── test_visitor_messages_api.py   # AF-79: six checks, charge, discard
    │   ├── test_charge_concurrency.py     # AF-79
    │   └── test_package.py                # AF-81
    ├── modules/agents/test_runtime_live.py  # AF-79
    ├── shared/test_net.py                   # AF-79 (extends the existing file)
    └── shared/ai/test_token_usage.py        # AF-79

frontend/
├── src/modules/delivery/
│   ├── api.ts                 # AF-78: management, package and review hooks (shared client)
│   ├── schemas.ts             # AF-78: Zod for settings and review forms
│   ├── components/            # AF-78: ShareCard, UsageCards, SettingsForm, ConversationList, ReviewForm
│   ├── pages/DeliveryPage.tsx + delivery.css        # AF-78 (board Delivery)
│   ├── publicApi.ts           # AF-80: hooks of the public page, using shared/api/publicClient.ts (R9)
│   ├── publicStorage.ts       # AF-80: conversation id and token per public key
│   └── pages/PublicChatPage.tsx + public-chat.css   # AF-80 (board PublicChat)
├── src/shared/api/publicClient.ts  # AF-80: credential-free openapi-fetch client (R9), reviewed by M3
├── src/widget/widget.ts       # AF-80
└── tests/
    ├── modules/delivery/DeliveryPage.test.tsx     # AF-78 (R10)
    ├── modules/delivery/PublicChatPage.test.tsx   # AF-80
    └── widget/widget.test.ts                      # AF-80
```

**Structure Decision**: web application with the existing modular layout. Each phase owns its own files; the shared ones are `delivery/router.py` and `delivery/schemas.py` (AF-78 creates them, AF-79 and AF-81 append one include line or their schemas, as prompt 6.2 allows) and `agents/service.py` (AF-79 and AF-81 edit different classes, research R6). Documentation edits outside `specs/`: `data-model.md` 3.7 (token columns) and `modules.md` 5.4 (`get_knowledge_chunks`, token fields of `AgentAnswer`) in this pull request; `architecture.md` 5.3 (measured costs) in AF-79. Reviews besides M1: M3 for the `agents` interface (`get_knowledge_chunks`, `AgentRuntime` LIVE mode and the token fields of `AgentAnswer`) and for `shared/api/publicClient.ts`; M5, owner of `delivery` in `modules.md` Section 3, for the delivery data contract ([data-model.md](data-model.md), [contracts/delivery-api.md](contracts/delivery-api.md)) and for proofreading these documents.

## Implementation Approach

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

1. **AF-78 first (merge before noon 25/11):** migration and models, `ProjectApproved` handler, router registration and seed. AF-79 and AF-81 build on these tables. Then the management endpoints, reviews and the delivery page. The page is built with `src/frontend/scripts/ui-port` from the Delivery board. Board content without API data is left out, and API data the board does not place waits for the layout agreement of M1 and M3 (research R11).
2. **AF-79 hosted chat:** `shared/net.py` `require_public_action_url` (no development override) and `call_action` with a pinned, verified connection (R4); `AgentRuntime.answer(mode="LIVE")` uses it as the action executor and reports a failure to the model as `{"error": "unavailable"}`; token counts through the gateway; then the public endpoints with the steps of research R2 (no transaction open during inference; deployment and conversation locked and every changeable condition re-checked before the charge) and the platform lock of R3. Rate limits use the existing `limit_per_ip(PUBLIC_CHAT_PER_IP)` and `limit_per_conversation(PUBLIC_CHAT_PER_CONVERSATION)`.
3. **AF-80 public page and widget:** `publicApi` in `shared/api/publicClient.ts` and the delivery hooks that use it (R9), then the page from the PublicChat board; `?embed=1` hides the header; `widget.ts` adds the button and the iframe and has no imports.
4. **AF-81 package (after T027 of AF-79 is merged, research R14):** `get_knowledge_chunks` in `agents`, then the builder that writes `agent.json`, `knowledge/` (files and `index.json`), `run_agent.py` (concatenated from `protocol.py`, `agent_core.py`, the URL rules of `net.py` and `runner_cli.py`), `requirements.txt` with Python 3.10 versions, `.env.example` and `README.md`.

Testing follows "Test bắt buộc" of `docs/onboarding/code/009-delivery.md`: one deployment per approval; each of the six checks with its code and `last_issue`; a successful answer moves exactly the price and stores two messages with tokens; model failure and late charge failure store nothing; two concurrent messages with one answer left give one answer; wrong token and rotated key; `shared/net.py` blocks `http://`, `localhost`, `10.x`, `169.254.169.254`, redirects and bodies over 5 MB; package refused before approval, six items, no key, runner answers with the fake model; second review refused and builder average updated; builder and strangers cannot see the hosted agent or conversations.

## Complexity Tracking

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

No constitution violations.
