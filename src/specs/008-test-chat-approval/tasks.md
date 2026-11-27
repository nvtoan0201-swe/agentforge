# Tasks: Knowledge-grounded Test Chat and Approval

**Input**: [spec](spec.md), [plan](plan.md), [research](research.md), [data model](data-model.md), [API contract](contracts/testchat-api.md).

`[P]` marks tasks that can run independently within a phase once their prerequisites are available. All paths are relative to `src/`.

## Phase 1 — AF-76 Backend: test chat, approval and notes
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

**Goal**: Deliver the eight contract operations, event handling and tests.

### Tests
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

- [X] T001 [P] [US1] Test opening on the latest version, listing sessions, opening before submission and missing version in `backend/tests/modules/testchat/test_sessions.py`.
- [X] T002 [P] [US2] Test chronological message exchange, exact citation, skill, mock action and handoff fields, a grounded no-answer response, unchanged client wallet balance, and no stored messages or increment on provider error or timeout in `backend/tests/modules/testchat/test_messages.py`.
- [X] T003 [US3] Test the 51st question, a closed session, the 20/minute AI limit, closure during inference and two requests starting at count 49 in `backend/tests/modules/testchat/test_messages.py` after T002.
- [X] T004 [P] [US3] Test new version and project approval or cancellation events, including readable closed history and project isolation, in `backend/tests/modules/testchat/test_events.py`.
- [X] T005 [P] [US4] Test project and version approval, escrow release and 90/10 movements, a rejected repeat, an invalid state and an escrow that is not held in `backend/tests/modules/testchat/test_project_decisions.py`.
- [X] T006 [US5] Test feedback validation, two revision and version transitions, the rejected third request with no added note, and state and note atomicity in `backend/tests/modules/testchat/test_project_decisions.py` after T005.
- [X] T007 [P] [US6] Test oldest-first pagination, author summaries, immutable API surface, member writes, admin reads and forbidden admin writes in `backend/tests/modules/testchat/test_notes.py`.
- [X] T008 [P] Test wrong role, cross-project session IDs, outsider `NOT_FOUND` and unauthenticated requests for the protected operations in `backend/tests/modules/testchat/test_permissions.py`.
- [X] T009 [P] Add shared test project/submission setup using existing proposal and agent helpers in `backend/tests/modules/testchat/conftest.py`.

### Implementation
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

- [X] T010 [P] Define the three SQLAlchemy models and their indexes and constraints in `backend/app/modules/testchat/models.py`. Confirm the existing import in `backend/migrations/env.py`.
- [X] T011 [P] Add reversible migration `testchat: create chat and notes` on the current Alembic head in `backend/migrations/versions/2026_11_25_0000-<revision>_testchat_create_chat_and_notes.py`. Confirm migration and model parity.
- [X] T012 [P] Define contract request/response types and error mappings in `backend/app/modules/testchat/schemas.py` and `backend/app/modules/testchat/errors.py`.
- [X] T013 Introduce project-scoped session access, locked session reload, ordered messages, paginated notes and bulk session closing in `backend/app/modules/testchat/repository.py`.
- [X] T014 [US1] Implement version-pinned open and list flows with project/member checks in `backend/app/modules/testchat/service.py`. Resolve project serialization and the Agents version-read interface as described in R1 before implementation.
- [X] T015 [US2] [US3] Implement list and send with a plain history snapshot, TEST runtime outside the testchat transactions, locked revalidation and atomic persistence in `backend/app/modules/testchat/service.py`. Confirm the runtime read boundary in R2 with the Agents owner.
- [X] T016 [US4] [US5] Coordinate project approval and revision changes through ProjectService and insert the revision note in the same transaction in `backend/app/modules/testchat/service.py`.
- [X] T017 [US6] Implement member note creation, admin-aware paginated reads and author mapping in `backend/app/modules/testchat/service.py`.
- [X] T018 [P] [US3] Subscribe to AgentVersionSubmitted and ProjectClosed in `backend/app/modules/testchat/events.py`. Keep existing registration in `backend/app/main.py`.
- [X] T019 Wire all eight endpoint handlers with role dependencies, the existing route registration, envelopes, pagination and rate limit in `backend/app/modules/testchat/router.py`. Ensure the send route releases the authentication read transaction before inference.
- [X] T020 Run migration upgrade and downgrade on a test database, `uv run alembic check`, and the backend lint, type check and pytest suite. Record results and address failures before review.

## Phase 2 — AF-77 Frontend: /projects/:id/chat
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: M3 - Nguyễn Thế Phát

**Goal**: Put the Test Chat and Approval flow on the existing route. Develop against the fixed API contract and verify again against the AF-76 backend.

### Tests
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: M3 - Nguyễn Thế Phát

- [X] T021 [P] [US1] [US2] [US3] Cover no version, empty history, pending, closed, limit-reached, AI-error and rate-limited states, plus source and answer metadata, in `frontend/tests/modules/testchat/TestChatPage.test.tsx`.
- [X] T022 [P] [US4] [US5] [US6] Cover confirmation, revision input and note history, notes-role restrictions and Delivery navigation after approval in `frontend/tests/modules/testchat/ProjectDecisions.test.tsx`.

### Implementation
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: M3 - Nguyễn Thế Phát

- [X] T023 [P] Define OpenAPI-aligned chat, decision and notes hooks and schemas using the shared client in `frontend/src/modules/testchat/api.ts` and `frontend/src/modules/testchat/schemas.ts`.
- [X] T024 [US1] [US2] [US3] Replace the placeholder in `frontend/src/modules/testchat/pages/TestChatPage.tsx` and apply the scoped board stylesheet in `frontend/src/modules/testchat/pages/testchat.css`. Resolve R3 before placing session controls or the Notes interaction.
- [X] T025 [US2] Render the conversation, sources, skill, action and handoff indicators and composer states in `frontend/src/modules/testchat/components/TestConversation.tsx`.
- [X] T026 [US4] [US5] Use shared confirmation UI for approval and revision feedback, show revisions left and redirect on approval in `frontend/src/modules/testchat/components/ProjectDecisions.tsx`.
- [X] T027 [US6] Build oldest-first note history, pagination and member input in `frontend/src/modules/testchat/components/ProjectNotes.tsx`.
- [ ] T028 Run frontend lint, Vitest and build, compare the 1440 px route screenshot with the board, and walk through the feature against the AF-76 API.
