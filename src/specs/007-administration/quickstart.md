# Quickstart: Validate Marketplace Administration (007)

## Prerequisites

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- Local setup from `docs/analysis-and-design/dev-setup.md` (Docker database, `src/backend/.env`, `src/frontend/.env.local`).
- Latest `main` with the 007 branches merged, then:

```bash
cd src/backend
uv run alembic upgrade head
uv run python scripts/seed.py
uv run fastapi dev app/main.py      # http://localhost:8000/docs
cd ../frontend && npm run dev       # http://localhost:5173
```

Seed accounts: `admin@agentforge.test`, `client1@`, `client2@`, `builder1@`, `builder2@`, `builder3@` (`PENDING`), password `SEED_PASSWORD`.

## Automated Checks

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

```bash
cd src/backend && uv run ruff check . && uv run ruff format --check . && uv run mypy app && uv run pytest
cd src/frontend && npx tsc -b && npx eslint . && npx vitest run && npx vite build
```

Expected: all pass, including `tests/modules/admin/` (forbidden cases for every `/admin/*` endpoint, double resolve, concurrent resolve, concurrent report).

## Manual Scenarios

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn

| # | Steps | Expected result | Spec |
|---|---|---|---|
| 1 | Sign in as admin, open `/admin/builders`, Pending tab, approve `builder3` and confirm | Profile moves to Approved; `builder3` can open `/requests` | US1 |
| 2 | Open `/admin/users`, search `client2`, block and confirm; in another browser `client2` reloads | `client2` is signed out with the blocked message and cannot sign in; unblock restores access | US2 |
| 3 | As `client2`, open the in-progress project, Report tab, choose a reason and write 20+ characters | Report created; project shows `DISPUTED`; a second report is refused | US3 |
| 4 | As admin, open `/admin/reports`, open the report, choose Refund, write a note, confirm | Report `RESOLVED (REFUND)`; project `CANCELLED`; `client2` wallet +150,000 cents; resolving again is refused | US4 |
| 5 | The seed has no other open project with a submitted version, so make one: as `client1` publish a request, as `builder1` send a proposal, as `client1` select it (top up the wallet first if needed), as `builder1` submit the agent; then report it as in 3 and resolve with Release | Builder +90%, platform +10%; project `APPROVED` | US4 |
| 6 | Open `/admin/transactions`, filter by `ESCROW_REFUND` and by `client2` | Only the matching lines, newest first | US5 |
| 7 | Open `/admin/templates`, create a template, deactivate it; as `builder1` start a new agent | Deactivated template is not offered; existing agents unchanged | US6 |

Scenario 1 → 3 → 4 → 2 is also the PA3 demo video script (`docs/onboarding/code/007-admin.md` Section 7.6).
