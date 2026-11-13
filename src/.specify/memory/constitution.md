# AgentForge Constitution

## Core Principles

> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: _

### I. Code Quality

> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: _

- Code MUST follow the existing style and patterns of the codebase before new ones are introduced.
- Functions MUST be small and have clear, descriptive names.
- Committed code MUST NOT contain dead code or debug prints.

Rationale: consistent, readable code is easier for every team member to review and maintain.

### II. Security

> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: _

- Secrets such as API keys, passwords, tokens and credentials MUST NEVER be committed.
- Real values MUST live in the gitignored `.env` file; `.env.example` MUST contain variable names only.
- All user input MUST be validated on the server side.
- Outbound HTTP calls MUST use `https` only.
- Secrets that users give the platform, such as a builder's AI provider key, MUST be stored
  encrypted through `shared/crypto.py`, MUST NEVER be returned by the API, logged or exported, and
  MAY be shown only as their last four characters (ADR-011).

Rationale: a leaked key or unchecked input puts the platform and its clients at risk.

### III. Testing

> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: _

- Every feature and every bug fix MUST include new or updated tests.
- The existing tests MUST be run before a task is reported as done, and the result MUST be
  reported honestly.

Rationale: tests catch regressions before review and show the reviewer that the change works.

### IV. Git Workflow

> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: _

- Every change MUST go through a pull request; `main` MUST NOT be pushed to directly.
- Branch names MUST follow `<type>/AF-<id>-<short-description>`.
- Commit messages MUST carry the Jira key, for example `docs: write product overview (AF-37)`.

Rationale: pull requests give every change a review, and the Jira key links each change to its task.

### V. Documentation

> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: _

- Documents MUST be written in English and in Markdown.
- Diagrams MUST be drawn in Mermaid wherever possible.
- Every section heading MUST be followed by a "Performed by / Reviewed by / Edited by" line.

Rationale: the course requires English Markdown deliverables, and the attribution line shows who
wrote, reviewed and edited each section.

### VI. Architecture

> Performed by: Nguyễn Văn Toàn | Reviewed by: Dương Văn Phước | Edited by: _

- The backend MUST be one modular monolith with the modules `accounts`, `requests`, `proposals`,
  `agents`, `testchat`, `wallet`, `delivery` and `admin`, plus `shared`, as defined in
  `docs/analysis-and-design/modules.md`.
- A module MUST read and write only its own tables, and MUST call another module only through the
  public service interface listed in `modules.md`, following the allowed dependency directions.
  Repositories and ORM models of another module MUST NOT be imported.
- A module that must notify a module it may not call MUST publish a domain event from
  `shared/events.py` instead.
- Code MUST stay inside the owning module's folders (`backend/app/modules/<module>/`,
  `frontend/src/modules/<module>/`); changes to `shared/`, another module or a public interface
  MUST be reviewed by the owner of that code.
- All AI provider calls MUST go through the AI gateway in `shared/ai`, and all live API-action
  calls MUST go through `shared/net.py`. `agents.AgentRuntime`, built on `shared/ai/agent_core.py`,
  is the only platform code that answers agent questions, for the builder preview, the test chat
  and hosted agents; the exported runner reuses the same `agent_core.py`. The builder preview MUST
  use the builder's own key (`get_builder_chat_model`); the test chat and hosted agents MUST use
  the platform's key (`get_chat_model`).

Rationale: clear module boundaries let five members build, test and merge their modules in
parallel without breaking each other's code.

### VII. Technology Stack

> Performed by: Nguyễn Văn Toàn | Reviewed by: Dương Văn Phước | Edited by: _

- The stack MUST be the one recorded in `docs/analysis-and-design/architecture.md`, Section 4:
  React, TypeScript, Vite, React Router, TanStack Query, React Hook Form with Zod and Tailwind CSS
  on the frontend; Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2, Alembic and PostgreSQL 16 with
  pgvector on the backend; uv and npm as package managers. The supporting packages MUST be the ones
  listed in Section 4.4 of that document.
- The agent runtime MUST be the team's own code in `shared/ai/agent_core.py`; agent and LLM
  frameworks such as LangChain or LlamaIndex MUST NOT be used (ADR-008).
- A new framework, library or external service MUST NOT be added without M1's agreement in the
  pull request, which states why it is needed and what it replaces.
- A change to a decision recorded in an ADR MUST be made as a new or updated ADR first.

Rationale: one agreed stack keeps generated plans and code consistent across members and avoids
dependencies nobody has reviewed.

### VIII. API Contract

> Performed by: Nguyễn Văn Toàn | Reviewed by: Dương Văn Phước | Edited by: _

- The API is contract-first: an endpoint MUST be added to
  `docs/analysis-and-design/api/openapi.yaml` and reviewed before it is implemented, and the
  backend MUST return exactly what the contract describes.
- Endpoints, response envelopes, error format, error codes, pagination and rate limits MUST follow
  `docs/analysis-and-design/api-conventions.md`. Errors MUST be raised as `AppError` with a listed
  code, never built by hand.
- The frontend MUST call the API only through the shared client with types generated from
  `openapi.yaml`.

Rationale: a reviewed contract lets frontend and backend work start at the same time and keeps
field names and error handling identical on both sides.

### IX. Data

> Performed by: Nguyễn Văn Toàn | Reviewed by: Dương Văn Phước | Edited by: _

- Tables, columns, keys and statuses MUST follow `docs/analysis-and-design/data-model.md`, and
  status changes MUST follow `docs/analysis-and-design/state-machines.md`, performed only by the
  owning module.
- Alembic MUST be the only way the schema changes; each module writes migrations only for its own
  tables, and a merged migration MUST NOT be edited.
- Money MUST be stored and sent as integer cents. Every wallet, escrow or usage change, and every
  cross-module operation in `modules.md`, Section 7, MUST run in one database transaction, with
  `SELECT ... FOR UPDATE` on the rows whose status or balance is checked and then changed.
- Agent configurations MUST be stored as JSON validated against the agent configuration schema,
  and submitted versions MUST be immutable. Builder-provided code MUST NEVER be executed.

Rationale: the Vision Document requires that no wallet or escrow transaction is lost, partial or
duplicated, and that every status change is atomic.

### X. Authentication and Authorization

> Performed by: Nguyễn Văn Toàn | Reviewed by: Dương Văn Phước | Edited by: _

- Sign-in, tokens and password reset MUST follow `docs/analysis-and-design/auth-and-permissions.md`:
  short-lived JWT access tokens kept in memory and rotating refresh tokens in an HttpOnly cookie.
- Every endpoint that is not under `/api/v1/public/` MUST declare an auth dependency from
  `shared/auth.py`, and every service MUST check ownership or project membership according to the
  permission matrix.
- Public endpoints for hosted agents MUST be protected by unguessable keys, conversation tokens,
  rate limits and daily limits, as described in `auth-and-permissions.md`, Section 4.1.
- Every endpoint MUST have a test for its forbidden case.

Rationale: the backend is the only place where permissions can be enforced; hiding buttons in the
frontend is a convenience, not a protection.

## Governance

> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: Nguyễn Văn Toàn

- This constitution sets the core rules for all AgentForge work. `AGENTS.md` in the repository root
  is the runtime guidance file and gives the detailed rules behind each principle. The design
  documents in `docs/analysis-and-design/` give the detailed rules behind principles VI–X; when a
  design document and this constitution conflict, this constitution wins and the document is
  corrected.
- Amendments MUST be proposed in a pull request linked to a Jira task, reviewed by the task's
  reviewer (M1, or M2 for M1's own tasks), agreed by the team and merged by M1.
- Versions follow semantic versioning: MAJOR for removing or redefining a principle, MINOR for
  adding a principle or section, PATCH for wording fixes.
- Every pull request review MUST check that the change follows these principles, and the reviewer
  MUST request changes when a principle is not met.

**Version**: 1.2.0 | **Ratified**: 2026-10-18 | **Last Amended**: 2026-11-13
