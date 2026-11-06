# Agent Configuration Test Plan

## Scope and Evidence
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

This plan covers feature `006`: templates, the agent draft and submitted versions, project documents and their processing, knowledge search, the skill library, the agent runtime and the event handlers of the `agents` module. Automated tests use `AI_MODE=fake` and the deterministic fake embedder, except the semantic search cases, which use the real multilingual embedding model of ADR-004. No test sends a live API-action call.

Evidence is the output of `uv run pytest` (`backend/tests/modules/agents/`, `backend/tests/shared/ai/test_agent_core.py`) and `npm test` (`frontend/tests/modules/agents/`).

## Test Data and Preconditions
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Alias | Source | Required initial state |
|---|---|---|
| `client_owner` | Accounts stub | Client member of every stub project |
| `client_other` | Accounts stub | Client who is not a member of the project |
| `builder_approved` | Accounts stub | Builder member of every stub project, profile `APPROVED` |
| `builder_pending` | Accounts stub | Builder with profile `PENDING` |
| `admin` | Accounts stub | Active administrator |
| `project` | Proposals stub, new UUID per test | `IN_PROGRESS` unless the test sets another status |
| `document.ready` | Scenario fixture | `READY` project document with one chunk per text |
| `document.processing` | Scenario fixture | `PROCESSING` project document without chunks |
| `library_skill` | Scenario fixture | Skill in `builder_approved`'s library, optionally with documents |

Until features 002 and 005 replace their stubs, every project ID resolves to an `IN_PROGRESS` project between `client_owner` and `builder_approved`; tests that need another status patch `ProjectService.get_project`.

## Test Cases
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| ID | Level | Given | When | Then |
|---|---|---|---|---|
| TC-006-001 | Unit | A configuration breaks one limit of data-model.md Section 5 (name length, instructions over 8,000 characters, more than 20 sample answers, 10 handoff rules, 10 actions, 10 skills, `whenToUse` length, unknown field) | It is validated | Validation fails and names the field |
| TC-006-002 | Unit | An action URL is `http://`, `ftp://`, relative or has no host | The configuration is validated | The `url` field is rejected |
| TC-006-003 | Unit | A mock response is 20 KB, then larger than 20 KB | The configuration is validated | The first is accepted, the second is rejected |
| TC-006-004 | Unit | Two handoff rules, actions, skills or parameters share a key or name | The configuration is validated | The list field reports the duplicate |
| TC-006-005 | API | An administrator and an approved builder | Templates are created, one is deactivated, and both users list templates | The builder sees only active templates; the administrator sees all with `includeInactive` |
| TC-006-006 | Security | A client and a pending builder | Each lists templates | `FORBIDDEN` and `BUILDER_NOT_APPROVED` |
| TC-006-007 | API | A template exists | Another template is created or renamed with the same name in any case | `TEMPLATE_NAME_TAKEN` |
| TC-006-008 | API | A template configuration has an `http://` URL or references a document | The administrator saves it | `AGENT_CONFIG_INVALID` with the field path |
| TC-006-009 | API | The project has no agent row | The builder, the client and an administrator open the agent | One agent row with an empty draft is created; the client receives `draftConfig = null` |
| TC-006-010 | Security | `client_other` is not a member | They open the agent or a version | `NOT_FOUND` |
| TC-006-011 | API | The builder edits the draft | The draft is saved | The stored draft equals the sent configuration |
| TC-006-012 | API | The draft has a duplicate skill key, or references an unknown, deleted or other-project document | The draft is saved | `AGENT_CONFIG_INVALID` with a path such as `config.skills[0].documentIds[0]` |
| TC-006-013 | Security | The client is a member | They save the draft or submit | `FORBIDDEN` |
| TC-006-014 | API | An active and an inactive template exist | The builder starts from each, or sends both `templateId` and `config` | The draft becomes the active template's configuration; the inactive one is `NOT_FOUND`; both fields are `VALIDATION_FAILED` |
| TC-006-015 | API | The project is `SUBMITTED`, `APPROVED`, `CANCELLED` or `DISPUTED` | The builder saves or submits | `PROJECT_INVALID_STATE`; no version is created |
| TC-006-016 | API/Event | A valid draft | The builder submits, then submits again during `REVISION_REQUESTED` | Versions 1 and 2 are `SUBMITTED`; `mark_submitted` and `AgentVersionSubmitted` run once each; version 1 keeps its configuration |
| TC-006-017 | API | The draft has empty instructions | The builder submits | `AGENT_CONFIG_INVALID` on `config.instructions` |
| TC-006-018 | API | A referenced document is `PROCESSING` or `FAILED` | The builder submits | `AGENT_DOCUMENT_NOT_READY`; no version is created |
| TC-006-019 | Transaction | `mark_submitted` raises | The builder submits | The version insert and `latest_version_no` are rolled back |
| TC-006-020 | API | A member uploads a TXT and a PDF | The background task runs | Each starts `PROCESSING`, then becomes `READY` with chunks; the file name is sanitised |
| TC-006-021 | API | A broken PDF, a broken DOCX, an empty file, or a failing embedder | The background task runs | The document becomes `FAILED` without chunks |
| TC-006-022 | API | A file has an unsupported extension, or is larger than the limit | It is uploaded | `UNSUPPORTED_FILE_TYPE` or `FILE_TOO_LARGE`; a file of exactly the limit is accepted |
| TC-006-023 | API | The project has 19 live documents and one deleted document | Two more are uploaded | The first is accepted, the second is `AGENT_DOCUMENT_LIMIT` |
| TC-006-024 | Security | An administrator and `client_other` | They upload or list documents | `FORBIDDEN` and `NOT_FOUND` |
| TC-006-025 | API | A document is used by the agent and a skill | The builder deletes it | It is soft deleted, its file is kept, it leaves the draft and the list; deleting again is `NOT_FOUND` |
| TC-006-026 | Security | The builder and the client each uploaded a document | The client deletes both | Only their own upload is deleted; the other returns `NOT_FOUND` |
| TC-006-027 | API | A draft skill has a `READY` document | The builder saves it to the library | The skill and a copy of the document, its file and its chunks are stored in the library |
| TC-006-028 | API | The library has a skill with the same name, the key is unknown, or a document is processing | The builder saves the skill | `SKILL_NAME_TAKEN`, `NOT_FOUND` or `AGENT_DOCUMENT_NOT_READY` |
| TC-006-029 | API | A library skill with a document | The builder imports it, then deletes the library skill | The draft gets the skill with a project copy of the document; after deletion the copy stays and the library files are removed |
| TC-006-030 | API | The draft has the same key, or 10 skills | The builder imports a skill | `AGENT_CONFIG_INVALID` on `config.skills` |
| TC-006-031 | API | The import would make 21 project documents | The builder imports | `AGENT_DOCUMENT_LIMIT`; nothing is copied |
| TC-006-032 | Security | Another builder | They read or delete a library skill | `NOT_FOUND` |
| TC-006-033 | Unit | `agent_core.py` | Its imports are inspected | Only the standard library and `protocol.py` are imported |
| TC-006-034 | Unit | A configuration without skills, then with skills | A question is answered | Without skills there is no routing call; with skills the selected skill's instructions, documents and actions are used; unknown keys count as none |
| TC-006-035 | Unit | The answer prompt is built | It is inspected | The parts follow architecture.md Section 5.1; chunks are `K1`–`K8`; only the last 10 turns are sent; no URL or mock response is shown |
| TC-006-036 | Unit | The model asks for a valid action | The question is answered | The executor runs once and the result goes back to the model |
| TC-006-037 | Unit | The model asks for an unknown action or wrong parameters | The question is answered | The executor does not run; the error is reported to the model |
| TC-006-038 | Unit | The model keeps asking for actions | The question is answered | Actions stop after 2; the last step offers none; a further action breaks the protocol |
| TC-006-039 | Unit | The model names a handoff rule, or an unknown one | The question is answered | A known rule replaces the answer with its message; an unknown one is ignored |
| TC-006-040 | Unit | The model cites `K2`, `K9` and a number | The question is answered | Only `K2` becomes a citation |
| TC-006-041 | Integration | A version with agent and skill documents | `KnowledgeService.search` runs with and without the skill | Only the version's agent documents, plus the selected skill's, are searched; `top_k` is respected |
| TC-006-042 | Integration | Documents with Vietnamese and English passages, real embedding model | A Vietnamese and an English question are searched | Each returns the passage with the same meaning first |
| TC-006-043 | Integration | A version with a document and an action without parameters | `AgentRuntime.answer` runs in `TEST` mode with the fake model | The mock response is used, the citation names the document, and the handoff message is returned; `LIVE` raises `NotImplementedError`; a protocol error becomes `AI_PROVIDER_ERROR` |
| TC-006-044 | Integration | A version references a soft-deleted document | `get_document_files` runs | The file is still returned; `get_latest_version` without versions is `AGENT_NO_VERSION` |
| TC-006-045 | Event | The latest version is `SUBMITTED` or `CHANGES_REQUESTED` | `ProjectChangesRequested` or `ProjectApproved` is published | Only the latest version changes to `CHANGES_REQUESTED` or `APPROVED`; a version in another state raises `PROJECT_INVALID_STATE` |
| TC-006-046 | Seed | Empty database | The seed runs twice | Two templates, a draft agent for the `IN_PROGRESS` project and an `APPROVED` version with a `READY` document for the `APPROVED` project exist once |
| TC-006-047 | Frontend | The builder edits instructions, documents and a handoff rule | They save the draft | The request body matches the form; a success toast appears |
| TC-006-048 | Frontend | The server returns `AGENT_CONFIG_INVALID` | The draft is saved | The issue appears under its field |
| TC-006-049 | Frontend | A mock response is not valid JSON | The draft is saved | The field shows an error and nothing is sent |
| TC-006-050 | Frontend | A valid draft, or one without instructions | The builder submits | A confirmation precedes the request; without instructions no request is sent |
| TC-006-051 | Frontend | A blank agent | The builder picks a template | The draft is replaced with the template |
| TC-006-052 | Frontend | The client opens the agent page | It loads | The submitted versions are shown read-only, without edit buttons |
| TC-006-053 | Frontend | The documents page | A file is uploaded, an `.exe` is chosen, or the server refuses a file | The upload is sent as multipart and the status is polled until `Ready`; the `.exe` is refused locally; the server message is shown |
| TC-006-054 | Frontend | The skill library | Skills load, one is deleted, or loading fails | The list, the empty state and the error state with the trace ID are shown |
| TC-006-055 | API | A project is `APPROVED` or `CANCELLED` | A member uploads or deletes a document | Both return `PROJECT_INVALID_STATE`; the existing document is not deleted |
