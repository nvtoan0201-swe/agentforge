# Quickstart: Validate Hosted Agents, Package Download and Reviews (009)

## Prerequisites

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- Local setup from `docs/analysis-and-design/dev-setup.md` (Docker database, `src/backend/.env`, `src/frontend/.env.local`).
- Latest `main` with the four 009 branches merged (AF-78 to AF-81), then:

```bash
cd src/backend
uv sync
uv run alembic upgrade head
uv run python scripts/seed.py
uv run fastapi dev app/main.py      # http://localhost:8000/docs
cd ../frontend && npm install && npm run dev       # http://localhost:5173
```

Seed accounts: `client1@agentforge.test` owns the seeded approved project with a hosted agent (research R12); `builder2@agentforge.test` is its builder. Password: `SEED_PASSWORD` from `.env`. `AI_MODE=fake` is enough for every scenario except the token measurement of scenario 10.

## Automated checks

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

```bash
cd src/backend && uv run ruff check . && uv run ruff format --check . && uv run mypy app && uv run pytest
cd src/frontend && npx tsc -b && npx eslint . && npx prettier --check . && npx vitest run && npx vite build
```

Expected: all pass, including `backend/tests/modules/delivery/` (every rule of "Test bắt buộc" in `docs/onboarding/code/009-delivery.md`), `backend/tests/shared/test_net.py`, `backend/tests/shared/ai/`, `frontend/tests/modules/delivery/` and `frontend/tests/widget/`. `npx vite build` must produce `dist/widget.js`.

## Manual scenarios

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| # | Steps | Expected result | Spec |
|---|---|---|---|
| 1 | Sign in as `client1`, open the approved project, tab Delivery | Active agent, link `…/a/agt_…`, widget code, the usage values in the place agreed for research R11, conversation list; no weekly figures | US1 |
| 2 | Copy the link, open it in a private window, ask a question covered by the seed document | Answer with a "Source: file name" note; reload keeps the conversation | US4 |
| 3 | Back as `client1`, reload Delivery | Answers today and total answers +1, total charged +5 cents; the client's wallet shows one usage charge of 5 cents, the platform one usage revenue of 5 cents, the builder nothing | US3, US5 |
| 4 | Ask a question that triggers the seed handoff rule | The handoff message; the conversation appears under the handoff filter | US3, US4 |
| 5 | Pause the agent; ask again in the private window; resume and ask again | First: "This assistant is temporarily unavailable."; second: an answer | US2, US5 |
| 6 | Set the daily limit to today's answers; ask again | Visitor sees the neutral message; client sees "daily limit" with its time | US3, US5 |
| 7 | Rotate the key; reload the old link | "Agent not found"; the new link works | US2 |
| 8 | Click Download package; unzip; in a Python 3.10 environment `pip install -r requirements.txt`; fill `.env`; `python run_agent.py --question "…"` | Six items in the ZIP, no platform key; the install succeeds on Python 3.10 and the runner answers | US6 |
| 9 | Write a 5-star review as `client1`; open `builder2`'s public profile | Review listed, rating and count updated; a second review is refused | US7 |
| 10 | With `AI_MODE=live` and a platform key, ask 20 to 30 varied questions; read `prompt_tokens` and `completion_tokens` of the AGENT messages | Average and maximum cost per answer computed and added to `architecture.md` Section 5.3 (AF-79) | US8 |
| 11 | Open a static HTML file outside the repository containing the widget `<script>` line | Round button bottom right; the chat opens in the frame without the page header | US1, US4 |

Scenarios 1 → 2 → 3 → 5 → 7 → 8 → 9 are the 009 part of the PA4 demo video (AF-87).
