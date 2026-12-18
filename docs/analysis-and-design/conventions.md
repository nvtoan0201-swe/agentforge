# AgentForge Coding Conventions

**Course:** CS300 - CSC13002 - Introduction to Software Engineering
**Project Assignment:** PA3-2026

<!-- These conventions extend the Spec Kit constitution (src/.specify/memory/constitution.md).
     When they conflict, the constitution wins and this file is corrected. -->

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 30/10/2026 | Nguyễn Văn Toàn | chore: establish platform design and foundation |

## 1. Backend Structure
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

```text
src/backend/
  pyproject.toml
  alembic.ini
  migrations/                 # Alembic versions (one shared history)
  scripts/seed.py
  app/
    main.py                   # creates FastAPI app, registers module routers (one line each)
    shared/                   # owner M1 (ai/: M4)
      config.py               # Settings loaded from environment variables (pydantic-settings)
      db.py                   # engine, session dependency, Base model
      auth.py                 # get_current_user, require_roles, require_approved_builder
      errors.py               # AppError and the global exception handlers
      events.py               # domain event classes, publish/subscribe
      pagination.py           # Page[T], page parameters
      storage.py              # Storage interface + local disk implementation
      ai/                     # ChatModel, Embedder, fake implementations, prompts helpers,
                              # agent_core.py (agent logic shared with the exported runner)
      net.py                  # safe outbound HTTP client for live API actions (Vision 6.3)
      rate_limit.py           # in-memory rate limits (api-conventions.md section 7)
      logging.py
    modules/
      accounts/  requests/  proposals/  agents/  testchat/  wallet/  delivery/  admin/
        router.py  service.py  repository.py  models.py  schemas.py  errors.py  seed.py
  tests/
    conftest.py               # test database, client, auth_headers()
    shared/
    modules/<module>/
```

### 1.1 Layers
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Layer | Does | Does not |
|---|---|---|
| `router.py` | Declares endpoints, auth dependencies and Pydantic schemas; calls the service; returns `{"data": …}` | Query the database, contain business rules |
| `service.py` | Business rules, ownership checks, state transitions, calls to other modules' services, transactions | Know about HTTP requests or responses |
| `repository.py` | SQLAlchemy queries on the module's own tables | Touch other modules' tables |
| `models.py` | SQLAlchemy models of the module's tables | Import other modules' models |
| `schemas.py` | Pydantic request and response models with `camelCase` aliases | Contain logic |

A module may import from another module **only** `service.py` classes and the data classes they return.

## 2. Naming
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Item | Python | TypeScript |
|---|---|---|
| Files | `snake_case.py` | Components `PascalCase.tsx`; other files `camelCase.ts` |
| Classes, components, types | `PascalCase` | `PascalCase` |
| Functions, variables | `snake_case` | `camelCase` |
| Constants | `UPPER_SNAKE_CASE` | `UPPER_SNAKE_CASE` |
| Booleans | `is_`, `has_`, `can_` prefix | `is`, `has`, `can` prefix |
| Pydantic schemas | `<Thing>Create`, `<Thing>Update`, `<Thing>Out` | — |
| Query hooks | — | `use<Thing>`, `use<Action><Thing>` (`useSubmitProposal`) |
| Error codes | `<MODULE>_<PROBLEM>` upper case | same string |

Names describe the domain: `select_builder`, `hold_escrow`, `submit_version`, not `process`, `handle` or `do_action`.

## 3. Code Rules
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

- Validate every input with Pydantic on the server side, including JSON stored in `jsonb` columns.
- Raise `AppError` with a code from [api-conventions.md](api-conventions.md). Never return an error body by hand, and never swallow an exception.
- Use `with db.begin():` (or the session dependency's transaction) for any operation that changes more than one row.
- Use `SELECT … FOR UPDATE` on rows whose status or balance is checked and then changed.
- Read configuration only from `shared/config.py`; never call `os.environ` elsewhere.
- Never log passwords, tokens, API keys, full document text or full prompts. Log IDs instead.
- No `print`, `console.log`, commented-out code or unused code in commits.
- Keep functions short (about 30 lines). Split long services into private helper functions.
- Use only the packages in [architecture.md](architecture.md), Section 4.4. Do not add a new library without asking M1 in the pull request description; explain why it is needed. Do not add an agent or LLM framework (ADR-008).
- Python is formatted by `ruff format` and checked by `ruff check` and `mypy`. TypeScript is formatted by Prettier and checked by ESLint and `tsc --noEmit`.

## 4. Testing
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Level | Tool | What is tested | Minimum |
|---|---|---|---|
| Unit | pytest | Service rules and state transitions, with other modules replaced by stubs | Every transition in [state-machines.md](state-machines.md) and every business error code of the module |
| API | pytest + httpx `TestClient` | Endpoints against the test database | One success case and the main error cases per endpoint, including a permission check |
| Contract | pytest | Responses match `openapi.yaml` (compared with FastAPI's generated schema) | Run in the shared test suite |
| Frontend | Vitest + React Testing Library + MSW | Pages and forms | Main success flow and one server error per page |

- Tests never call the live AI provider (`AI_MODE=fake`) and never depend on the order in which they run.
- Tests never send live API-action calls to the internet. `shared/net.py` has its own tests for every blocked address range, redirect, timeout and size limit, using a local test server.
- Each test creates the data it needs with factory helpers; it does not rely on the seed data.
- A failing test is fixed or reported, never deleted or weakened to make it pass.

## 5. Git Workflow
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Rule | Detail |
|---|---|
| Branches | One branch per Jira task: `<type>/AF-<id>-<short-description>` (`feat/AF-60-accounts-sign-in`) |
| Types | `feat`, `fix`, `docs`, `refactor`, `test`, `chore` |
| Commits | Conventional Commits with the Jira key: `feat: add sign-in endpoint (AF-60)` |
| Pull requests | Into `main` only; never push to `main` directly |
| Reviewers | M1 for other members' pull requests, M2 for M1's. In addition, the owner of any other module whose code, contract or migration is touched. |
| Merging | M1 merges after approval and green tests |
| Size | Small and frequent: open a pull request at least every 2–3 days of work to avoid large conflicts |
| Spec Kit | Each feature branch keeps its Spec Kit folder `src/specs/<NNN>-<feature>/` in the same pull request as the code |

Pull requests that touch these paths always need the named reviewer:

| Path | Reviewer |
|---|---|
| `src/backend/app/shared/**` (except `ai/`) | M1 |
| `src/backend/app/shared/ai/**`, `src/backend/app/shared/net.py` | M4 |
| `src/frontend/src/widget/**` | M5 |
| `src/frontend/src/shared/**`, `tailwind.config.ts` | M3 |
| `docs/analysis-and-design/api/openapi.yaml` | Owners of the changed endpoints and of the frontend modules that call them |
| `src/backend/migrations/**` | Owner of the module whose tables change |
| `src/.specify/memory/constitution.md` | M1 and the whole team |

## 6. Parallel Work
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

Five members code at the same time. A feature branch should only add or change files inside its own module, so that two branches rarely touch the same file.

### 6.1 Prepared by the Skeleton
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

The skeleton creates every file that several modules would otherwise edit, so later features only fill in their own folders:

| Shared contact point | Prepared in the skeleton | What a feature does later |
|---|---|---|
| `backend/app/main.py` | All 8 module routers are registered, each from an empty `router.py` | Adds endpoints to its own `router.py` |
| `frontend/src/app/router.tsx` | All 8 module `routes.tsx` files are registered, each with placeholder pages for the routes in [frontend-architecture.md](frontend-architecture.md), Section 3 | Replaces its own placeholder pages |
| Side menu in `AppLayout` | One entry for every route, by role | Nothing |
| `shared/events.py` | All event classes of [modules.md](modules.md), Section 6, and `publish` / `subscribe` | Publishes or subscribes in its own `events.py` |
| `scripts/seed.py` | Calls `modules/<module>/seed.py` of every module in dependency order; each starts as an empty function | Fills in its own `seed.py` |
| `shared/api/schema.d.ts` | Generated from the complete `openapi.yaml` | Regenerates only when the contract changes |
| Module service stubs | Each `service.py` exposes its public interface from [modules.md](modules.md), Section 5, returning fixed data | Replaces its own stub with the real code |

### 6.2 Rules While Coding
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Situation | Rule |
|---|---|
| A needed module is not merged yet | Call its stub interface (backend) or the Prism mock (`npm run mock`, frontend). Never copy its code or read its tables. |
| A page needs data of another module | Call that module's endpoint from your own `api.ts`. Link to another module's page by URL; never import its components. |
| A shared component, helper or event is missing | Open a small separate pull request into `shared/` and ask its owner to review it, then use it. |
| The contract (`openapi.yaml`), an interface or an event must change | Open a contract pull request first, reviewed by every module that uses it; code against it after it is merged. |
| New tables or columns | Only in your own module's migration. Pull `main` before the pull request, run `alembic upgrade head` on an empty database, and merge heads if needed. |
| Long-running work | Merge to `main` at least every 2–3 days, even if the feature is incomplete, as long as tests pass and unfinished pages stay behind placeholders. |

## 7. Definition of Done for a Coding Task
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

- [ ] The change matches the Jira task, the use-case specification and the Spec Kit `spec.md`.
- [ ] Endpoints, fields and error codes match `openapi.yaml` and [api-conventions.md](api-conventions.md).
- [ ] Permissions follow [auth-and-permissions.md](auth-and-permissions.md); a test covers the forbidden case.
- [ ] Status changes follow [state-machines.md](state-machines.md).
- [ ] The module uses only the public interfaces of other modules ([modules.md](modules.md)).
- [ ] Migrations run on an empty database, and the seed script still works.
- [ ] Backend and frontend tests, lint and type checks pass locally; the results are written in the pull request.
- [ ] No secrets, personal data or debug output are committed.
- [ ] The pull request has the Jira key, the reviewers listed above, and screenshots for UI changes.
- [ ] The Jira task status is updated.
