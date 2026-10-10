# Contributing to AgentForge

**Course:** CS300 - CSC13002 - Introduction to Software Engineering

These rules apply to every team member and every change, code or documentation.

## 1. Branch Protection and Pull Requests
> Performed by: _ | Reviewed by: _ | Edited by: _

- `main` is protected. **Never push directly to `main`.**
- Every change goes through a pull request (PR) with **at least 1 approving review**.
- The PR reviewer is the person written in the `Reviewed by` field of the document or task.
- Fill in the PR template completely; the Team Lead (M1) merges approved PRs.

## 2. Branch Naming
> Performed by: _ | Reviewed by: _ | Edited by: _

One Jira task = one branch. Branch from the latest `main`:

```text
<type>/AF-<id>-<short-desc>
```

| Type | Use for |
|---|---|
| `feat` | New feature or new document content |
| `fix` | Bug fix or correction |
| `docs` | Documentation changes |
| `chore` | Repo setup, tooling, configuration |
| `test` | Test plans, test cases, automated tests |

Examples: `docs/AF-12-app-survey`, `feat/AF-30-agent-test-chat`, `chore/AF-1-repo-setup`.

## 3. Commit Messages
> Performed by: _ | Reviewed by: _ | Edited by: _

Use [Conventional Commits](https://www.conventionalcommits.org/) and include the Jira key at the end:

```text
<type>: <short imperative description> (AF-<id>)
```

Examples:

```text
docs: add BotGigs survey (AF-12)
chore: set up repository skeleton (AF-1)
fix: correct use case numbering (AF-21)
```

## 4. Jira Rules
> Performed by: _ | Reviewed by: _ | Edited by: _

These rules come from the course and are graded:

- **Every task is logged** in Jira (project key `AF`), including documentation and meetings.
- **Exactly one assignee** per task.
- **Create and assign the task BEFORE work starts.**
- **Mark a task Done only when it is actually done** (merged / submitted).
- **Never create, assign and close a task all at once afterward** to backfill work.
- One sprint per Project Assignment (PA1 = Sprint 1).

## 5. Document Rules
> Performed by: _ | Reviewed by: _ | Edited by: _

- All documents are written in **English** and in **Markdown**, and exported to **PDF** at submission (see the README).
- Immediately after **every** section heading (`##`, `###`), the first line must be:

  ```markdown
  > Performed by: _ | Reviewed by: _ | Edited by: _
  ```

- Start new documents from [docs/templates/section-template.md](docs/templates/section-template.md).
- Draw diagrams in **Mermaid** whenever possible, so they can be versioned and reviewed as text.
- Store images next to the document that uses them (e.g. `docs/requirements/app-survey/screenshots/`), and give every image a caption.

## 6. Secrets and Credentials
> Performed by: _ | Reviewed by: _ | Edited by: _

- **Never commit API keys, secrets, passwords or credentials.**
- Put real values in a local `.env` file (gitignored). Keep `.env.example` updated with variable names only.
- If a secret is committed by mistake, tell the Team Lead immediately and rotate the secret; removing it in a later commit is not enough.

## 7. Images and Screenshots
> Performed by: _ | Reviewed by: _ | Edited by: _

Store every image in the folder that matches its type:

| Image type | Folder |
|---|---|
| App survey screenshots (per app) | `docs/requirements/app-survey/screenshots/project-hunter/`, `docs/requirements/app-survey/screenshots/agent-ai/` |
| Weekly report Jira screenshots | `docs/management/weekly-reports/images/` |
| Meeting screenshots | `docs/management/meeting-notes/images/` |
| AI account evidence | `docs/management/evidence/ai-accounts/` |
| Jira board evidence | `docs/management/evidence/jira/` |
| Git log evidence | `docs/management/evidence/git/` |

Naming rules:

- File names are **lowercase with hyphens**; add a **numbered prefix when order matters** (e.g. `01-homepage.png`, `ai-account-nguyen-van-toan.png`, `week1-jira-board.png`).
- Use **PNG** for screenshots and keep each image **under 1 MB**; crop or compress larger images.

Embed images with a **relative path** and a caption line directly below the image:

```markdown
![alt text](screenshots/project-hunter/01-homepage.png)

*Figure 1: short description of what the screen shows and how the feature works.*
```

Never include screenshots that show **passwords, API keys or personal data**.
