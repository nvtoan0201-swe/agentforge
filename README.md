# AgentForge

**Course:** CS300 - CSC13002 - Introduction to Software Engineering
**Project Assignment:** PA1-2026 (working name: AgentForge)

AgentForge is a web marketplace where clients hire builders to create custom AI agents. Clients describe their needs and AI turns them into a structured project brief. Builders send proposals, and the client picks one and deposits payment into a simulated platform wallet. The builder configures the agent without coding (instructions, sample answers, uploaded documents, human handoff rules, API actions with mock responses) and can split it into reusable skills saved in a personal skill library. Clients test the agent in a knowledge-grounded chat, approve it or request changes, and payment is then released to the builder. Approved agents run on the platform: the client shares them with their own customers through a public chat link or a one-line website widget, and each answer is charged to the client's simulated wallet. Clients can also download a ready-to-run package and run it themselves with their own API key.

**New team members:** start with the onboarding guides in [docs/onboarding/](docs/onboarding/README.md).

## Team
> Performed by: _ | Reviewed by: _ | Edited by: _

| Member | Name | Role | Primary responsibilities | Tech area | Backup |
|---|---|---|---|---|---|
| M1 | Nguyễn Văn Toàn | Team Lead / Scrum Master | Lead sprint meetings, manage Jira and repo, merge and submit deliverables | Architecture, DevOps | M4 |
| M2 | Dương Văn Phước | Product / Requirements | Write proposal and use cases, own feature scope | Backend (marketplace) | M5 |
| M3 | Nguyễn Thế Phát | UI/UX | Lead app survey and UI design, define UI/UX patterns | Frontend | M2 |
| M4 | Nguyễn Minh Quân | AI / Technical | Design AI features, agent runtime, tech stack decisions | AI, agent runtime | M1 |
| M5 | Bế Trọng Cường | Documentation / QA | Doc standards, review all docs, PDF export, test plan | Testing | M3 |

All members work as full-stack engineers; roles define who leads each area.

## Process
> Performed by: _ | Reviewed by: _ | Edited by: _

- Methodology: Scrum, one sprint per Project Assignment (PA1 = Sprint 1).
- Jira project key: `AF`.

## Links
> Performed by: _ | Reviewed by: _ | Edited by: _

| Resource | Link |
|---|---|
| Jira board | _TBD_ |
| Figma (UI design) | _TBD_ |
| Team chat | _TBD_ |
| Shared drive | _TBD_ |
| Course page | _TBD_ |

## Folder Structure
> Performed by: _ | Reviewed by: _ | Edited by: _

```text
.
├── src/                          Application source code (from later sprints)
├── docs/
│   ├── onboarding/           Internal onboarding guides per member (Vietnamese, not submitted)
│   ├── management/
│   │   ├── team-contract.md      Team contract (8 required sections + signatures)
│   │   ├── sprint-1/             Sprint 1 documents: sprint-planning.md, scrum-meetings.md, sprint-review.md, images/
│   │   ├── templates/            Templates for the three sprint documents (copy for each sprint)
│   │   └── evidence/             Graded evidence: ai-accounts/, jira/, git/
│   ├── requirements/
│   │   ├── project-proposal.md   Project proposal (PA1)
│   │   └── app-survey/           Survey of similar apps
│   │       └── screenshots/      Screenshots per app: project-hunter/, agent-ai/
│   ├── analysis-and-design/      Use cases, diagrams, architecture (later PAs)
│   ├── test/                     Test plan and test cases (later PAs)
│   └── templates/                Reusable document templates
├── submissions/                  Final exported PDFs and zips, one folder per PA
├── .github/                      Pull request and issue templates
├── .env.example                  Environment variable names (no real values)
├── CONTRIBUTING.md               Branching, commit, Jira, review and image rules
└── README.md
```

## Installation and Running

Follow these steps in order to install AgentForge and run it on your own machine. When you finish, the database, the backend and the frontend are all running, and you can sign in with a demo account. If you need more detail on any setting, see the [development setup guide](docs/analysis-and-design/dev-setup.md).

### Step 1: Install the tools

Install these tools first, then check each one in a terminal:

| Tool | Version | Check with |
|---|---|---|
| Git | any recent | `git --version` |
| Docker Desktop (or Docker Engine with Docker Compose) | Docker 24+ | `docker compose version` |
| Python | 3.12 | `python3 --version` |
| [uv](https://docs.astral.sh/uv/getting-started/installation/) | latest | `uv --version` |
| Node.js (npm is included) | 22 LTS | `node --version` |

Make sure Docker is running before you continue.

### Step 2: Get the code

```bash
git clone https://github.com/nvtoan0201-swe/agentforge.git
cd agentforge
```

All later commands start from this `agentforge` folder.

### Step 3: Start the database

The database is PostgreSQL with the pgvector extension, run in Docker. Copy the example settings file:

```bash
cd src
cp .env.example .env
```

Open `src/.env` and fill in the three values. You can pick any password:

```dotenv
POSTGRES_USER=agentforge
POSTGRES_PASSWORD=change-me
POSTGRES_DB=agentforge
```

Start the database, which listens on `localhost:5432`:

```bash
docker compose up -d db
docker compose ps        # the db service should show "healthy"
```

### Step 4: Set up the backend

Copy the backend settings file:

```bash
cd backend               # now in src/backend
cp .env.example .env
```

Open `src/backend/.env` and fill in the values below. Replace `change-me` with the database password from Step 3, and replace the two `<...>` values with your own:

```dotenv
APP_ENV=development
FRONTEND_URL=http://localhost:5173
PUBLIC_APP_URL=http://localhost:5173
LOG_LEVEL=INFO

DATABASE_URL=postgresql+psycopg://agentforge:change-me@localhost:5432/agentforge
TEST_DATABASE_URL=postgresql+psycopg://agentforge:change-me@localhost:5432/agentforge_test

JWT_SECRET=<a long random string>
AI_MODE=fake
STORAGE_DIR=./storage
FASTEMBED_CACHE_DIR=./.cache/fastembed
SEED_PASSWORD=<password for the demo accounts>
```

To create a random `JWT_SECRET`, run `python3 -c "import secrets; print(secrets.token_urlsafe(48))"` and paste the result. Leave the other variables in the file empty; they have defaults.

`AI_MODE=fake` makes the AI features return fixed answers, so you do not need an AI provider key. To use a real model, set `AI_MODE=live` and fill in `AI_BASE_URL`, `AI_API_KEY` and `AI_MODEL` (see Section 4.1 of the setup guide). Never commit `.env` files.

Install the packages, create the tables and load the demo data:

```bash
uv sync                          # creates .venv and installs the Python packages
uv run alembic upgrade head      # creates all database tables
uv run python scripts/seed.py    # loads demo accounts, projects and agents
```

The first seed run downloads a local embedding model (about 220 MB), so it can take a few minutes. It is downloaded only once.

### Step 5: Run the backend

```bash
uv run fastapi dev app/main.py
```

The API runs at `http://localhost:8000`. Open `http://localhost:8000/docs` to see the Swagger UI. Keep this terminal open.

### Step 6: Set up and run the frontend

Open a **new terminal** in the `agentforge` folder:

```bash
cd src/frontend
cp .env.example .env.local
```

Open `src/frontend/.env.local` and set the backend address:

```dotenv
VITE_API_BASE_URL=http://localhost:8000
```

Install the packages and start the app:

```bash
npm install
npm run gen:api                  # generates API types from the OpenAPI contract
npm run dev
```

Open `http://localhost:5173` in the browser. Use `localhost`, not `127.0.0.1`, otherwise the sign-in cookie is blocked and you are signed out on every reload.

### Step 7: Sign in with a demo account

Every demo account uses the `SEED_PASSWORD` you set in Step 4:

| Role | Email |
|---|---|
| Admin | `admin@agentforge.test` |
| Client | `client1@agentforge.test`, `client2@agentforge.test` |
| Builder (approved) | `builder1@agentforge.test`, `builder2@agentforge.test` |
| Builder (waiting for approval) | `builder3@agentforge.test` |

`client1` already has an approved project with a hosted agent; its delivery page shows the public chat link. To try the website widget, keep `npm run dev` running and open `http://localhost:5173/widget-demo.html`.

### Next time you run the app

You only need Steps 1 to 4 once. Next time, start the three parts again:

```bash
cd src && docker compose up -d db                      # database
cd src/backend && uv run fastapi dev app/main.py       # backend, first terminal
cd src/frontend && npm run dev                         # frontend, second terminal
```

After you pull new code, run `uv sync` and `uv run alembic upgrade head` in `src/backend`, and `npm install` and `npm run gen:api` in `src/frontend`, before starting.

### Running the tests

The backend tests need the database running and `TEST_DATABASE_URL` set; they create the test database by themselves.

| Task | Command |
|---|---|
| Backend tests | `cd src/backend && uv run pytest` |
| Backend lint and type check | `cd src/backend && uv run ruff check . && uv run mypy app` |
| Frontend tests | `cd src/frontend && npm test` |
| Frontend lint and type check | `cd src/frontend && npm run lint` |
| Frontend production build | `cd src/frontend && npm run build` |

### Common problems

| Problem | Fix |
|---|---|
| `docker compose up` says `set POSTGRES_USER in src/.env` | `src/.env` is missing or empty. Repeat Step 3. |
| `extension "vector" is not available` | The database is not the pgvector image. In `src/`, run `docker compose down -v && docker compose up -d db`, then the migration and seed again. |
| Backend cannot connect to the database | The user, password or database name in `DATABASE_URL` does not match `src/.env`, or Docker is not running. |
| Port 5432, 8000 or 5173 is already in use | Stop the other program using that port (for example a local PostgreSQL). |
| Frontend shows CORS errors | `FRONTEND_URL` in `src/backend/.env` does not match the address in the browser. |
| Signed out after every reload | Open the app at `http://localhost:5173`, not `127.0.0.1`. |
| You want a clean database | In `src/`, run `docker compose down -v && docker compose up -d db`, then repeat the migration and seed commands of Step 4. |

## Quick Start for Contributors
> Performed by: _ | Reviewed by: _ | Edited by: _

1. Read [CONTRIBUTING.md](CONTRIBUTING.md) before your first change.
2. Make sure your Jira task exists and is assigned to you **before** starting work.
3. Create a branch `<type>/AF-<id>-<short-desc>` from `main`, e.g. `docs/AF-12-app-survey`.
4. Start new documents from [docs/templates/section-template.md](docs/templates/section-template.md). Keep `Reviewed by: Nguyễn Văn Toàn` and fill in `Performed by` and `Edited by` under every heading.
5. Open a pull request and request review from M1 (Nguyễn Văn Toàn). M5 proofreads via PR comments; M1 reviews and merges.

## Spec Kit
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

Spec Kit is configured in `src/` for all 41 project-local integrations supported by version 1.2.2, including Claude Code, Codex, GitHub Copilot, Cursor, Gemini CLI and OpenCode. Start your agent in `src/`. Hermes uses a separate per-user installation.

See the [Spec Kit setup guide](docs/onboarding/spec-kit.md) for commands, shared-skill limitations and Hermes setup. From the repository root, verify the configuration with `uv run scripts/setup-speckit.py --check`.

## Exporting Markdown to PDF
> Performed by: _ | Reviewed by: _ | Edited by: _

All documents are written in Markdown and exported to PDF for submission. Diagrams use Mermaid, so use an exporter that renders Mermaid:

**Option A - VS Code "Markdown PDF" (yzane.markdown-pdf)**
1. Install the extension.
2. Open the `.md` file, open the Command Palette (`Ctrl+Shift+P`) and run `Markdown PDF: Export (pdf)`.
3. Mermaid blocks are rendered automatically (check that `markdown-pdf.mermaidServer` is reachable if diagrams appear as code).

**Option B - VS Code "Markdown Preview Enhanced" (shd101wyy.markdown-preview-enhanced)**
1. Install the extension and open the preview (`Ctrl+K V`).
2. Right-click in the preview and choose `Chrome (Puppeteer) > PDF` (requires Chrome/Chromium installed).
3. Verify that all Mermaid diagrams and images render before exporting.

Place final PDFs in `submissions/PA<n>/` (for example `submissions/PA1/`), not next to the source files.
