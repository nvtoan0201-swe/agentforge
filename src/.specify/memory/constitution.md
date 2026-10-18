# AgentForge Constitution

## Core Principles

> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: _

### I. Code Quality

> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: _

- Code MUST follow the existing style and patterns of the codebase before new ones are introduced.
- Functions MUST be small and have clear, descriptive names.
- Committed code MUST NOT contain dead code or debug prints.

Rationale: consistent, readable code is easier for every team member to review and maintain.

### II. Security

> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: _

- Secrets such as API keys, passwords, tokens and credentials MUST NEVER be committed.
- Real values MUST live in the gitignored `.env` file; `.env.example` MUST contain variable names only.
- All user input MUST be validated on the server side.
- Outbound HTTP calls MUST use `https` only.

Rationale: a leaked key or unchecked input puts the platform and its clients at risk.

### III. Testing

> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: _

- Every feature and every bug fix MUST include new or updated tests.
- The existing tests MUST be run before a task is reported as done, and the result MUST be
  reported honestly.

Rationale: tests catch regressions before review and show the reviewer that the change works.

### IV. Git Workflow

> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: _

- Every change MUST go through a pull request; `main` MUST NOT be pushed to directly.
- Branch names MUST follow `<type>/AF-<id>-<short-description>`.
- Commit messages MUST carry the Jira key, for example `docs: write product overview (AF-37)`.

Rationale: pull requests give every change a review, and the Jira key links each change to its task.

### V. Documentation

> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: _

- Documents MUST be written in English and in Markdown.
- Diagrams MUST be drawn in Mermaid wherever possible.
- Every section heading MUST be followed by a "Performed by / Reviewed by / Edited by" line.

Rationale: the course requires English Markdown deliverables, and the attribution line shows who
wrote, reviewed and edited each section.

## Governance

> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: _

- This constitution sets the core rules for all AgentForge work. `AGENTS.md` in the repository root
  is the runtime guidance file and gives the detailed rules behind each principle.
- Amendments MUST be proposed in a pull request linked to a Jira task, reviewed by the task's
  reviewer (M1, or M2 for M1's own tasks), agreed by the team and merged by M1.
- Versions follow semantic versioning: MAJOR for removing or redefining a principle, MINOR for
  adding a principle or section, PATCH for wording fixes.
- Every pull request review MUST check that the change follows these principles, and the reviewer
  MUST request changes when a principle is not met.

**Version**: 1.0.0 | **Ratified**: 2026-10-18 | **Last Amended**: 2026-10-18
