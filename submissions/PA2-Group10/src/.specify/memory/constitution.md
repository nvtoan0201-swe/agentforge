# AgentForge Constitution

## Core Principles

> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: Nguyễn Minh Quân

### I. Code Quality

> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: Nguyễn Minh Quân

- Code MUST follow the existing style and patterns of the codebase before new ones are introduced.
- Functions MUST be small and have clear, descriptive names.
- Committed code MUST NOT contain dead code or debug prints.

Rationale: consistent, readable code is easier for every team member to review and maintain.

### II. Security

> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: Nguyễn Minh Quân

- Secrets such as API keys, passwords, tokens and credentials MUST NEVER be committed.
- Real values MUST live in the gitignored `.env` file; `.env.example` MUST contain variable names only.
- All user input MUST be validated on the server side.
- Outbound HTTP calls MUST use `https` only.

Rationale: a leaked key or unchecked input puts the platform and its clients at risk.

### III. Testing

> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: Nguyễn Minh Quân

- Every feature and every bug fix MUST include new or updated tests.
- The existing tests MUST be run before a task is reported as done, and the result MUST be
  reported honestly.

Rationale: tests catch regressions before review and show the reviewer that the change works.

### IV. Git Workflow

> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: Nguyễn Minh Quân

- Every change MUST go through a pull request; `main` MUST NOT be pushed to directly.
- Branch names MUST follow `<type>/AF-<id>-<short-description>`.
- Commit messages MUST carry the Jira key, for example `docs: write product overview (AF-37)`.

Rationale: pull requests give every change a review, and the Jira key links each change to its task.

### V. Documentation

> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: Nguyễn Minh Quân

- Documents MUST be written in English and in Markdown.
- Diagrams MUST be drawn in Mermaid wherever possible.
- Every section heading MUST be followed by a "Performed by / Reviewed by / Edited by" line.

Rationale: the course requires English Markdown deliverables, and the attribution line shows who
wrote, reviewed and edited each section.

### VI. Modular Architecture

> Performed by: Nguyễn Văn Toàn | Reviewed by: Dương Văn Phước | Edited by: Nguyễn Văn Toàn

- The backend MUST be a modular monolith with the modules listed in
  `docs/analysis-and-design/modules.md`: `accounts`, `requests`, `proposals`, `agents`, `testchat`,
  `wallet`, `delivery`, `admin`, plus `shared`.
- A module MUST read and write only its own tables. It MUST call another module only through that
  module's public service interface, and only in the directions allowed by `modules.md`.
- A feature MUST place its code only in the folders of the module it belongs to
  (`src/backend/app/modules/<module>/`, `src/frontend/src/modules/<module>/`). Changes to `shared`
  code or another module MUST be listed in the plan and reviewed by that code's owner.
- Operations that move money or change a project's status MUST run in one database transaction.

Rationale: strict boundaries let each member build a module in parallel without editing or
breaking another member's code.

### VII. Technology Stack

> Performed by: Nguyễn Văn Toàn | Reviewed by: Dương Văn Phước | Edited by: Nguyễn Văn Toàn

- Backend: Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2, Alembic, PostgreSQL 16 with pgvector,
  pytest. Frontend: React, TypeScript, Vite, React Router, TanStack Query, React Hook Form, Zod,
  Tailwind CSS, Vitest.
- AI calls MUST go through `shared/ai` (OpenCode Go, `deepseek-v4.1-flash`); embeddings MUST use the
  local fastembed model. Automated tests MUST run with `AI_MODE=fake`.
- Agent answers MUST be produced by `agents.AgentRuntime`: `TEST` mode (test chat) uses mock action
  responses only; `LIVE` mode (hosted agents) sends outbound calls only through `shared/net.py`.
- A new library, framework or service MUST NOT be added without the team's approval in the pull
  request.

Rationale: one agreed stack keeps generated plans consistent across features; the reasons are
recorded as ADRs in `docs/analysis-and-design/architecture.md`.

### VIII. API Contract

> Performed by: Nguyễn Văn Toàn | Reviewed by: Dương Văn Phước | Edited by: Nguyễn Văn Toàn

- `docs/analysis-and-design/api/openapi.yaml` is the single source of truth for endpoints. A feature
  MUST implement the endpoints exactly as specified; a new or changed endpoint MUST be added to the
  contract in the same pull request and reviewed by the owners of the modules that use it.
- Every endpoint MUST follow `docs/analysis-and-design/api-conventions.md`: `/api/v1` prefix,
  `camelCase` JSON, the `data`/`meta` envelope, integer cents for money, and the shared error format
  with the listed error codes.

Rationale: a fixed contract lets the frontend and backend of different modules be built at the
same time.

### IX. Data

> Performed by: Nguyễn Văn Toàn | Reviewed by: Dương Văn Phước | Edited by: Nguyễn Văn Toàn

- Tables and columns MUST follow `docs/analysis-and-design/data-model.md`. Schema changes MUST be
  made with Alembic migrations, and only by the module that owns the tables.
- Money MUST be stored as integer cents. Submitted agent versions and wallet transactions MUST
  never be updated or deleted.
- Status changes MUST follow `docs/analysis-and-design/state-machines.md` and be performed only by
  the owner module of the object.

Rationale: the Vision Document requires no lost or duplicated payments and immutable, auditable
agent versions.

### X. Authentication and Authorization

> Performed by: Nguyễn Văn Toàn | Reviewed by: Dương Văn Phước | Edited by: Nguyễn Văn Toàn

- Authentication MUST use the JWT access token and refresh cookie defined in
  `docs/analysis-and-design/auth-and-permissions.md`.
- Every non-public endpoint MUST declare a role dependency from `shared/auth.py`, and every service
  MUST check ownership or project membership as listed in the permission matrix.
- Resources the user may not access MUST be reported as `NOT_FOUND`.
- Endpoints without login MUST live under `/api/v1/public/` and MUST be protected by unguessable keys,
  conversation tokens, rate limits and the daily limits in `auth-and-permissions.md`.

Rationale: one authentication mechanism and one permission matrix prevent modules from applying
different security rules.

## Governance

> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: Nguyễn Minh Quân

- This constitution sets the core rules for all AgentForge work. `AGENTS.md` in the repository root
  is the runtime guidance file and gives the detailed rules behind each principle.
- Amendments MUST be proposed in a pull request linked to a Jira task, reviewed by the task's
  reviewer (M1, or M2 for M1's own tasks), agreed by the team and merged by M1.
- Versions follow semantic versioning: MAJOR for removing or redefining a principle, MINOR for
  adding a principle or section, PATCH for wording fixes.
- Every pull request review MUST check that the change follows these principles, and the reviewer
  MUST request changes when a principle is not met.

**Version**: 1.1.0 | **Ratified**: 2026-10-18 | **Last Amended**: 2026-10-23
