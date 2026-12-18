# AgentForge Development Setup

**Course:** CS300 - CSC13002 - Introduction to Software Engineering
**Project Assignment:** PA3-2026

<!-- This document describes the target setup created by the skeleton task. Update it in the
     same pull request whenever a command, port or variable changes. Never write real secret
     values in this file. -->

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 30/10/2026 | Nguyễn Văn Toàn | chore: establish platform design and foundation |
| 1.1 | 04/11/2026 | Nguyễn Văn Toàn | feat: implement no-code agent configuration and agent runtime |
| 1.2 | 06/11/2026 | Nguyễn Văn Toàn | fix: connect requests and proposals and fix review findings before PA3 |
| 1.3 | 13/11/2026 | Nguyễn Văn Toàn | docs: document AI provider, AI cost and builder preview (ADR-011) |
| 1.4 | 28/11/2026 | Nguyễn Văn Toàn | docs: point the dev setup to the widget demo page (AF-80) |

## 1. Requirements
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Tool | Version | Used for |
|---|---|---|
| Git | any recent | Source control |
| Docker with Docker Compose | Docker Engine 24+ | PostgreSQL with pgvector |
| Python | 3.12 | Backend |
| uv | latest | Python packages and virtual environment |
| Node.js | 22 LTS | Frontend |
| npm | bundled with Node.js | Frontend packages |

## 2. Repository Layout
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

```text
src/
  docker-compose.yml       # PostgreSQL + pgvector
  backend/                 # FastAPI application (see conventions.md)
  frontend/                # React application (see frontend-architecture.md)
  specs/                   # Spec Kit feature folders, one per feature branch
  .specify/                # Spec Kit configuration and constitution
docs/analysis-and-design/api/openapi.yaml   # API contract used by both sides
```

## 3. First Run
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

```bash
# 1. Database
cd src
cp .env.example .env                 # then fill in the values (Section 4)
docker compose up -d db              # PostgreSQL on localhost:5432

# 2. Backend
cd backend
cp .env.example .env
uv sync                              # creates .venv and installs packages
uv run alembic upgrade head          # creates all tables
uv run python scripts/seed.py        # loads the seed data
uv run fastapi dev app/main.py       # http://localhost:8000, Swagger UI at /docs

# 3. Frontend (new terminal)
cd src/frontend
cp .env.example .env.local
npm install
npm run gen:api                      # generates types from openapi.yaml
npm run dev                          # http://localhost:5173
```

The first seed run (or the first document upload, or the first `pytest` run) downloads the embedding model (about 220 MB) into `FASTEMBED_CACHE_DIR`. It is downloaded only once.

Sign in with any seed account from [data-model.md](data-model.md), Section 6, using the `SEED_PASSWORD` from your `.env`.

## 4. Environment Variables
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

Real values live only in the gitignored `.env` files. The `.env.example` files contain only the variable names listed below, with empty values; the Example column shows what to fill in locally. Until the skeleton creates these files, the repository root `.env.example` lists the backend names.

### 4.1 Backend (`src/backend/.env`)
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Variable | Required | Example | Meaning |
|---|---|---|---|
| `APP_ENV` | yes | `development` | `development`, `test` or `production` |
| `DATABASE_URL` | yes | `postgresql+psycopg://agentforge:agentforge@localhost:5432/agentforge` | Main database |
| `TEST_DATABASE_URL` | for tests | `postgresql+psycopg://agentforge:agentforge@localhost:5432/agentforge_test` | Database used by pytest; emptied on every run. Only one run can use it at a time; a second run stops with a message. |
| `JWT_SECRET` | yes | (generate: `python -c "import secrets; print(secrets.token_urlsafe(48))"`) | Signs access tokens |
| `JWT_ACCESS_TTL_MINUTES` | no | `15` | Access token lifetime |
| `JWT_REFRESH_TTL_DAYS` | no | `7` | Refresh token lifetime |
| `FRONTEND_URL` | yes | `http://localhost:5173` | CORS origin and password reset links |
| `AI_MODE` | yes | `fake` | `fake` returns fixed answers; `live` calls the provider |
| `AI_BASE_URL` | when live | `https://opencode.ai/inference/go/openai/v1` | OpenCode Go OpenAI-compatible endpoint. The workspace must allow the Global region for DeepSeek models. |
| `AI_API_KEY` | when live | (from the OpenCode console) | Platform AI key. Never committed, logged or exported. |
| `AI_MODEL` | when live | `deepseek-v4.1-flash` | Chat model |
| `AI_TIMEOUT_SECONDS` | no | `30` | Timeout per model call |
| `AI_MAX_OUTPUT_TOKENS` | no | `800` | Output limit per model call |
| `EMBEDDING_MODEL` | no | `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` | Local embedding model (see ADR-004 in [architecture.md](architecture.md) before changing it) |
| `FASTEMBED_CACHE_DIR` | no | `./.cache/fastembed` | Where the model is downloaded |
| `AI_KEY_ENCRYPTION_KEY` | in production | (generate, see below) | Fernet key that encrypts the AI provider keys builders save for the preview (ADR-011). Generate one with `uv run python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`. Never committed. Changing it makes saved builder keys unreadable. |
| `STORAGE_DIR` | yes | `./storage` | Uploaded files in development |
| `MAX_UPLOAD_MB` | no | `10` | Upload size limit |
| `PUBLIC_APP_URL` | yes | `http://localhost:5173` | Base of the public chat link and of `widget.js` shown to clients |
| `HOSTED_ANSWER_PRICE_CENTS` | no | `5` | Simulated price charged to the client per hosted answer |
| `HOSTED_MAX_DAILY_LIMIT` | no | `1000` | Highest daily message limit a client may set per hosted agent |
| `HOSTED_GLOBAL_DAILY_LIMIT` | no | `1000` | Hosted answers per day for the whole platform; protects the team's real AI budget |
| `NET_ALLOW_PRIVATE_HOSTS` | no | `false` | Only for local tests of live API actions against a mock server; must be `false` in every shared environment |
| `SEED_PASSWORD` | for seed | (choose locally) | Password of all seed accounts |
| `LOG_LEVEL` | no | `INFO` | Backend log level |

### 4.2 Frontend (`src/frontend/.env.local`)
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Variable | Example | Meaning |
|---|---|---|
| `VITE_API_BASE_URL` | `http://localhost:8000` | Backend URL; `http://localhost:4010` for the mock server |

Variables starting with `VITE_` are visible in the browser, so they must never contain secrets.

### 4.3 Docker Compose (`src/.env`)
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Variable | Example | Meaning |
|---|---|---|
| `POSTGRES_USER` | `agentforge` | Database user |
| `POSTGRES_PASSWORD` | (choose locally) | Database password |
| `POSTGRES_DB` | `agentforge` | Database name |

## 5. Ports
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Service | Port |
|---|---|
| Frontend (Vite) | 5173 |
| Backend (FastAPI) | 8000 |
| Mock API (Prism) | 4010 |
| PostgreSQL | 5432 |

## 6. Everyday Commands
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Task | Command (from `src/backend` or `src/frontend`) |
|---|---|
| Run backend tests | `uv run pytest` |
| Lint and format backend | `uv run ruff check . && uv run ruff format .` |
| Type-check backend | `uv run mypy app` |
| New migration | `uv run alembic revision --autogenerate -m "<module>: <change>"` |
| Reset local database | `docker compose down -v && docker compose up -d db`, then migrate and seed again |
| Run frontend tests | `npm test` |
| Lint frontend | `npm run lint` |
| Regenerate API types | `npm run gen:api` |
| Run the mock API | `npm run mock` |

## 7. AI in Development
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

- Keep `AI_MODE=fake` for normal work. The fake model returns three fixed follow-up questions, a fixed brief, and a test chat answer built from the retrieved chunks, so every flow can be tested without a key or cost.
- Switch to `AI_MODE=live` only to try prompts. Each member uses their own key in their own `.env`.
- The builder preview runs on the key that the builder saves in their settings, not on `AI_API_KEY`. In fake mode it answers with the fake model and sends no request. To save a key locally, set `AI_KEY_ENCRYPTION_KEY` first; `NET_ALLOW_PRIVATE_HOSTS=true` allows a local `https` base URL.
- To try a hosted agent locally, sign in as the client of the seeded approved project, open its delivery page and use the link. To try the widget, keep `npm run dev` running and open `http://localhost:5173/widget-demo.html` (`src/frontend/widget-demo.html`). The page stands for a client's website and loads the widget of the seeded agent from source, because the development server has no built `widget.js`.
- Automated tests always force `AI_MODE=fake`; a test that needs the live provider is not allowed.

## 8. Troubleshooting
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Problem | Fix |
|---|---|
| `extension "vector" is not available` | The database container is not the `pgvector/pgvector` image. Recreate it with `docker compose down -v`. |
| `alembic` reports multiple heads | Another branch added a migration. Run `uv run alembic merge heads -m "merge"` and commit the merge file. |
| Frontend gets CORS errors | `FRONTEND_URL` does not match the address in the browser. |
| Signed out after every reload | The refresh cookie is blocked. Open the frontend at `localhost`, not `127.0.0.1`. |
