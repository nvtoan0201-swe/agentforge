# Spec Kit Training - Evidence Summary

**Task:** AF-33 - PA2: Spec Kit training
**Author:** M5 - Bế Trọng Cường
**Date:** 2026-10-18
**Reviewer:** M1 - Nguyễn Văn Toàn

## Tutorials Completed

| # | Tutorial | Channel | Link |
|---|----------|---------|------|
| 1 | The ONLY guide you'll need for GitHub Spec Kit | Den (GitHub maintainer) | https://www.youtube.com/watch?v=a9eR1xsfvHg |
| 2 | Up & Running with GitHub Spec Kit #1 - Intro & Setup | Net Ninja | https://www.youtube.com/watch?v=61K-2VRaC6s |
| 3 | Up & Running with GitHub Spec Kit #5 - The /plan Command | Net Ninja | https://www.youtube.com/watch?v=V_0DYM5943A |
| 4 | Up & Running with GitHub Spec Kit #9 - Adding More Features | Net Ninja | https://www.youtube.com/watch?v=H991whTqNA |

## What I Learned

### What is Spec Kit

Spec Kit is an open-source toolkit by GitHub for Spec-Driven Development (SDD). It provides a structured workflow for AI coding agents (GitHub Copilot, Claude Code, Gemini CLI) where the specification is the single source of truth that drives implementation, checklists, and task breakdowns.

### The Spec Kit Workflow

The SDD process has clear phases with checkpoints, each producing a Markdown artifact:

| Phase | Command | Output | Purpose |
|-------|---------|--------|---------|
| 1 | `/speckit-constitution` | `constitution.md` | Project-wide binding principles (code quality, testing, security) |
| 2 | `/speckit-specify` | `spec.md` | What and why — requirements, user stories, acceptance scenarios |
| 3 | `/speckit-plan` | `plan.md` | How — tech stack, architecture, data flow, dependencies |
| 4 | `/speckit-tasks` | `tasks.md` | Actionable, self-contained work items |
| 5 | `/speckit-implement` | Code under `src/` | Execute the tasks |
| 6 | `/speckit-converge` | Convergence report | Cross-artifact consistency and coverage analysis |

### Key Principles

1. **Spec before build** — write the specification before writing code
2. **Single source of truth** — the spec drives all downstream artifacts
3. **Human steering** — the developer steers; the AI agent does the bulk of the writing
4. **Validation gates** — each phase must be validated before moving to the next
5. **Plain Markdown** — artifacts are version-controlled, human-editable Markdown files

### How It Applies to AgentForge

The existing `docs/requirements/spec-kit-sample/` folder demonstrates the first two phases:
- `constitution.md` — AgentForge's binding principles (8 articles covering product scope, spec-before-build, test-first, security, no-code configuration, simulated money, AI features, simplicity)
- `specs/001-ai-brief-generation/spec.md` — feature spec for AI-Assisted Request Posting with user stories, acceptance scenarios, and functional requirements

The remaining phases (plan, tasks, implement, converge) would be applied when the team is ready to move from specification to implementation.

## Evidence

Screenshots of completed tutorial progress are stored alongside this document in the same folder.
