# Data Model: Knowledge-grounded Test Chat and Approval

See [design baseline §3.5](../../../docs/analysis-and-design/data-model.md#35-testchat). Use the shared UUID, timestamp and constraint naming conventions.

## chat_sessions
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Column | Type | Constraint |
|---|---|---|
| id | uuid | Primary key |
| project_id | uuid | Required, references projects |
| agent_version_id | uuid | Required, references agent_versions |
| client_id | uuid | Required, references users |
| message_count | integer | Required, defaults to 0, between 0 and 50 |
| status | text | Required, OPEN or CLOSED |
| created_at, updated_at | timestamptz | Required |

Index project and creation time. The stored version is immutable. Closing a session preserves all history.

## chat_messages
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Column | Type | Constraint |
|---|---|---|
| id | uuid | Primary key |
| session_id | uuid | Required, references chat_sessions |
| role | text | Required, USER or AGENT |
| content | text | Required, USER length 1–2,000 |
| skill_key | text | Nullable |
| citations | jsonb | Nullable, document ID, file name, chunk index and excerpt |
| actions | jsonb | Nullable, action key and mock response |
| handoff | boolean | Required, defaults to false |
| created_at | timestamptz | Required |

Index session and creation time. Map absent arrays to empty arrays in the response. Limit displayed citation excerpts to 300 characters as required by OpenAPI.

## project_notes
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Column | Type | Constraint |
|---|---|---|
| id | uuid | Primary key |
| project_id | uuid | Required, references projects |
| author_id | uuid | Required, references users |
| content | text | Required, length 1–2,000 |
| created_at | timestamptz | Required |

Index project and creation time. Notes are append-only and include revision feedback.
