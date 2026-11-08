# AGENTS.md

Rules for AI coding agents (Claude Code, GitHub Copilot, Cursor, Codex, etc.) and human contributors working in this repository. Read this file before making any change.

## 1. Project context

- **Course:** CS300 - CSC13002 - Introduction to Software Engineering
- **Project:** AgentForge, a web marketplace where clients hire builders to create custom AI agents.
- **Actors:** Client, Builder, Admin.
- **Core flow:** client describes a need → AI generates a project brief → builders send proposals → client picks a builder and deposits payment into a platform wallet (escrow) → builder configures the agent → client test-chats and approves or requests changes → payment is released to the builder → the platform hosts the approved agent, and the client shares it with their own customers through a public chat link or a one-line website widget, paying per answer from the simulated wallet (optionally, the client downloads the agent and runs it themselves).
- **Agent configuration (no-code):** builder starts from a template and fills in forms: instructions, sample answers, uploaded documents, human handoff rules, API actions (with a mock response mode). An agent can be split into skills; each skill is a capability for one kind of task (name, "when to use", its own instructions, documents and actions), loaded only when a question is relevant. Builders save skills to a personal library to reuse in later projects. The whole configuration is stored as JSON, and every submission is a new version.
- **AI features:** AI brief generation; knowledge-grounded test chat (RAG) that picks the matching skill, searches the client's uploaded documents before answering, and can trigger handoff and API actions.
- **Out of scope:** real payment gateways, custom code plugins from builders, real-time chat, source code export, a store of ready-made agents, model fine-tuning.
- **Product scope reference:** the "Định hướng sản phẩm" section of `docs/onboarding/README.md` is the single source of truth for the 8 functional groups and the 2 AI features.
- **Process:** Scrum. Tasks are tracked in Jira with the key `AF`.

If a request conflicts with the scope above, stop and ask instead of expanding the scope.

- **Design baseline:** before writing code, read `docs/analysis-and-design/README.md`. Architecture, modules, data model, API contract, permissions and state machines are fixed there and summarised in principles VI–X of the Spec Kit constitution (`src/.specify/memory/constitution.md`).

## 2. Repository structure

```
src/                       # application source code: backend/, frontend/, specs/ (Spec Kit features), .specify/
docs/
  onboarding/              # internal onboarding guides per member (Vietnamese)
  management/              # team contract, sprint documents, evidence
  requirements/            # proposal, app survey, use cases, specs
  analysis-and-design/     # architecture, modules, data model, API contract, conventions
  test/                    # test plans, test cases, test reports
  templates/               # document templates
submissions/               # exported PDFs and zip files per assignment
.github/                   # PR and issue templates
```

- Put files in the folder that matches their purpose. Do not create new top-level folders without asking.
- Documentation never goes in `src/`; code never goes in `docs/`.

## 3. Git workflow

- **Never push directly to `main`.** All changes go through a pull request with at least one approving review.
- **Do not commit or push unless the user explicitly asks.** Prepare changes and show a summary instead.
- **Branch name:** `<type>/AF-<id>-<short-description>`, e.g. `feat/AF-21-wallet-escrow`, `docs/AF-12-app-survey`.
- **Types:** `feat`, `fix`, `docs`, `refactor`, `test`, `chore`.
- **Commit message:** Conventional Commits with the Jira key, e.g. `feat: add wallet balance endpoint (AF-21)`.
- One branch per Jira task. Keep each PR focused on that task.
- If no Jira key is given, ask for it instead of inventing one.
- Every PR must request review from its reviewer: M1 (Nguyễn Văn Toàn) for other members' tasks, and M2 (Dương Văn Phước) for M1's tasks. M1 merges every PR. M5 proofreads via PR comments.

## 4. Security

- **Never commit API keys, passwords, tokens, or credentials.** Use `.env` (gitignored) and keep only variable names in `.env.example`.
- Never print secret values in logs, docs, screenshots, or test fixtures.
- The platform's AI provider key is used only by the backend (brief generation, test chat and hosted agents). Never send it to the browser and never put it in exported agent packages; exported agents read keys from the client's own `.env`.
- Outbound HTTP calls made on behalf of agents must allow only `https`, block private and local addresses, and use timeouts and response size limits.
- If you find a secret already committed, stop and tell the user. Do not try to rewrite history yourself.

## 5. Documentation rules

- All documents are written in **English** and in **Markdown**.
- Exception: docs/onboarding/ is internal team guidance and is written in Vietnamese; all deliverables remain in English. Files in `docs/onboarding/` do not need the Performed by / Reviewed by / Edited by line.
- Diagrams use **Mermaid** whenever possible.
- Directly under **every** section heading (`##`, `###`), the first line must be:
  ```
  > Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _
  ```
  Reviewed by is the reviewer of the section's Jira task. The default is Nguyễn Văn Toàn (M1, Team Lead). For tasks owned by M1, the reviewer is Dương Văn Phước (M2). Fill Performed by and Edited by only with names the user gives you. Never remove this line.
- Write clearly and concisely. Prefer short paragraphs; describe features in sentences, not bare bullet lists of names.
- Do not invent facts, numbers, references, or features about other products. If something is unknown, leave a `TODO:` note.
- Guidance for writers goes in HTML comments (`<!-- -->`) so it does not render.

## 6. Images and screenshots

- Store images next to the document that uses them, in a dedicated folder (e.g. `screenshots/`, `images/`, `evidence/`).
- File names: lowercase, hyphens, numbered prefix when order matters (e.g. `01-homepage.png`).
- PNG for screenshots, each file under 1 MB.
- Embed with a relative path and a caption line:
  ```markdown
  ![Homepage](screenshots/project-hunter/01-homepage.png)
  *Figure 1: What the screen shows and how the feature works.*
  ```
- Never include passwords, API keys, or personal data in screenshots.

## 7. Coding rules

- Follow the existing style and patterns in the codebase before introducing new ones.
- Do not add a new framework, library, or service without asking first. If you need one, explain why and what it replaces.
- Keep functions small and names descriptive. Avoid clever code; prefer readable code.
- No dead code, commented-out blocks, or debug prints in committed changes.
- Handle errors explicitly and return clear messages; never swallow exceptions silently.
- Validate all user input on the server side.
- Configuration comes from environment variables, not hardcoded values.
- Agent configurations are JSON files validated against a schema; never execute builder-provided code.
- **Frontend screens must match the design boards exactly.** Before building or changing any screen in `src/frontend`, read `docs/analysis-and-design/ui-design/README.md`, then the board and preview for that screen. Do not redesign, restyle or reorder a board; if the board and the API disagree, follow section 7 of that guide and ask.

## 8. Testing

- Add or update tests for every feature or bug fix.
- Run the existing tests before declaring a task done, and report the result honestly. If tests cannot be run, say so.
- Do not delete or weaken a failing test to make it pass; fix the cause or report it.
- Test plans, test cases, and test reports go in `docs/test/`.

## 9. How AI agents should work here

- **Understand before changing:** read the relevant files first. Do not guess file contents or paths.
- **Stay in scope:** change only what the task needs. Do not refactor, rename, or reformat unrelated code or documents.
- **Ask when unclear:** if requirements are ambiguous, the change is large, or it is hard to reverse (deleting files, changing the database schema, changing public APIs), ask before acting.
- **Be honest:** never claim something works without running it. Clearly mark anything unfinished, assumed, or untested.
- **Summarize at the end:** list the files you changed and why, any commands you ran, and anything the user must do next (e.g. fill in `.env`, review a section).
- **Respect ownership:** do not overwrite another member's section or work in progress unless asked.

## 10. Definition of done

A task is done only when:

- [ ] The change matches the Jira task and stays within project scope
- [ ] Code builds and tests pass (or the reason they cannot run is stated)
- [ ] Documents follow the rules in section 5
- [ ] No secrets or personal data are included
- [ ] A PR is opened with the Jira key, and a reviewer is assigned
- [ ] The Jira task status is updated to reflect the real progress
