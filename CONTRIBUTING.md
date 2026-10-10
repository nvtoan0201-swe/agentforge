# Contributing to AgentForge

**Course:** CS300 - CSC13002 - Introduction to Software Engineering

These rules apply to every team member and every change, code or documentation.

New members: start with the onboarding guides in [docs/onboarding/](docs/onboarding/README.md) (internal, in Vietnamese).

## 1. Branch Protection and Pull Requests
> Performed by: _ | Reviewed by: _ | Edited by: _

- `main` is protected. **Never push directly to `main`.**
- Every change goes through a pull request (PR) with **at least 1 approving review**.
- The default reviewer of every PR is **M1 - Nguyễn Văn Toàn** (Team Lead). Always request review from M1; M1 reviews and merges all PRs.
- **M5 - Bế Trọng Cường proofreads** every documentation PR: English, formatting, images, Mermaid diagrams and alignment with the product scope. M5 gives feedback as PR comments only; M5 does not approve PRs and does not edit other members' content.
- After you address review or proofreading comments, reply in the PR so M1 knows it is ready for another review.
- Fill in the PR template completely.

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
  > Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _
  ```

  `Reviewed by` is always Nguyễn Văn Toàn (M1). Writers fill in only `Performed by` and `Edited by`.
- Exception: `docs/onboarding/` is internal team guidance written in Vietnamese and does not need this line; all deliverables remain in English.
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
| Sprint meeting screenshots (planning, scrum, review) | `docs/management/sprint-<N>/images/` |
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
