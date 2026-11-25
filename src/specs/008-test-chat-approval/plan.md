# Implementation Plan: Knowledge-grounded Test Chat and Approval

**Branch**: `docs/AF-74-speckit-008` | **Date**: 2026-11-25 | **Spec**: [spec.md](spec.md)

## Summary
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

Implement the eight existing Test Chat and Approval API operations over three new tables and wire the existing TestChat route. Project state, escrow and agent response generation stay with their current owners.

## Technical Context
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

Use FastAPI, SQLAlchemy, Alembic, PostgreSQL and pytest in the backend, and React, TypeScript, the shared API client, Zod and Vitest in the frontend. No new dependencies or routes outside the approved contract. The runtime is called in TEST mode and tests use the fake provider.

## Constitution Check
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Area | Plan |
|---|---|
| Scope and reproducibility | Build the established 008 flow only. Use the frozen OpenAPI contract and the versioned test agent. |
| Backend layering and ownership | Router validates and authorizes. Service orchestrates. Repository queries only testchat-owned tables. Use Agents services for version and runtime, and ProjectService for membership, state and the project response. |
| Frontend | Existing route and shared UI/API. Preserve the board layout. Record the layout decision for session navigation and Notes before AF-77 changes the screen. |
| Transactions | Collect a plain history and end the testchat read transaction before invoking the runtime. Revalidate under locks in the write transaction. Use one transaction for a transition, related events and the revision note. |
| Verification | Cover success, forbidden and not-found paths, provider failures and overlapping writes. Use PostgreSQL and the fake model. Verify the frontend against the board and error cases. |

## Project Structure
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Jira | Files |
|---|---|
| AF-76 | `backend/app/modules/testchat/`, one Alembic migration, migration model registration, and `backend/tests/modules/testchat/` |
| AF-77 | `frontend/src/modules/testchat/` and `frontend/tests/modules/testchat/` |

Existing router and event registration in `backend/app/main.py` load the testchat module. Preserve this entry point. Keep the scope of any cross-module interface adjustment under its owner's review.

## Backend Design
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

- Open sessions using the currently submitted version and verify that opening cannot race with project closure or submission; see [R1](research.md#r1---session-start-and-domain-events).
- Check membership and session state, snapshot history, then call `AgentRuntime.answer` in TEST mode outside the testchat transactions. On return, reload the session with a row lock, repeat the status and capacity checks, and atomically save the two messages plus the new count. See [R2](research.md#r2---message-transaction-boundaries).
- Delegate approve and request changes to `ProjectService`. Include the revision note in the same transaction as the state change. Existing Agents subscribers update the latest version when a project is approved or changes are requested. Subscribe to version submission and project closure to manage test sessions.
- Enforce client-only chat and transitions. Notes can be read or written by members and read by administrators. Map note authors from the client and builder summaries returned by ProjectService.detail. This keeps the testchat dependencies limited to Agents and Proposals.

## Frontend Design
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

Extend the placeholder at `/projects/:id/chat` using the [board](../../../docs/analysis-and-design/ui-design/boards/TestChat.dc.html), [preview](../../../docs/analysis-and-design/ui-design/previews/TestChat.png), shared UI and `board.css`. Scope the page stylesheet to `.af .pg-testchat`. Reuse the confirmation dialog, show remaining questions and revisions, expose cited excerpts and answer metadata, and navigate to Delivery after approval. Use the actual API fields for version, counters, escrow amount and handoff. See [R3](research.md#r3---board-and-test-discovery).

## Phase Outputs
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

[Research](research.md), [data model](data-model.md), [API contract](contracts/testchat-api.md), [quickstart](quickstart.md) and [task breakdown](tasks.md). The [design baseline](../../../docs/analysis-and-design/README.md) and [constitution](../../.specify/memory/constitution.md) govern implementation.
