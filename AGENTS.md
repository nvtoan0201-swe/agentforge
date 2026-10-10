# AGENTS.md

Rules for AI coding agents (Claude Code, GitHub Copilot, Cursor, Codex, etc.) and human contributors working in this repository. Read this file before making any change.

## 1. Project context

- **Course:** CS300 - CSC13002 - Introduction to Software Engineering
- **Project:** AgentForge, a web marketplace where clients hire builders to create custom AI agents.
- **Actors:** Client, Builder, Admin.
- **Core flow:** client posts a request → AI generates a project brief → builders send proposals → client picks a builder and pays into a platform wallet → builder configures the agent (instructions, sample answers, documents, handoff rules, API actions) → client test-chats and approves → payment is released → client downloads the agent as a ready-to-run package.
- **Out of scope:** hosting agents on the platform, real payment gateways, custom code plugins from builders.
- **Process:** Scrum. Tasks are tracked in Jira with the key `AF`.

If a request conflicts with the scope above, stop and ask instead of expanding the scope.

## 2. Repository structure

```
src/                       # application source code
docs/
  management/              # team contract, meeting notes, weekly reports, evidence
  requirements/            # proposal, app survey, use cases, specs
  analysis-and-design/     # architecture, diagrams, UI design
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

## 4. Security

- **Never commit API keys, passwords, tokens, or credentials.** Use `.env` (gitignored) and keep only variable names in `.env.example`.
- Never print secret values in logs, docs, screenshots, or test fixtures.
- Never hardcode the platform's AI provider key in exported agent packages; exported agents read keys from the client's own `.env`.
- Outbound HTTP calls made on behalf of agents must allow only `https`, block private and local addresses, and use timeouts and response size limits.
- If you find a secret already committed, stop and tell the user. Do not try to rewrite history yourself.

## 5. Documentation rules

- All documents are written in **English** and in **Markdown**.
- Diagrams use **Mermaid** whenever possible.
- Directly under **every** section heading (`##`, `###`), the first line must be:
  ```
  > Performed by: _ | Reviewed by: _ | Edited by: _
  ```
  Do not remove or fill in this line with names unless the user tells you who did the work.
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
