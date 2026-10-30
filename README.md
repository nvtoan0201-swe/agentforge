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
