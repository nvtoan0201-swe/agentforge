# AgentForge Analysis and Design

**Course:** CS300 - CSC13002 - Introduction to Software Engineering
**Project Assignment:** PA3-2026

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 30/10/2026 | Nguyễn Văn Toàn | chore: establish platform design and foundation |

## Documents
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

These documents are the design baseline that every member follows before and while coding. Read them in this order:

| # | Document | Content |
|---|---|---|
| 1 | [architecture.md](architecture.md) | Components, technology stack, AI integration, architecture decision records |
| 2 | [modules.md](modules.md) | Modules, owners, dependency rules, public interfaces, events, cross-module transactions |
| 3 | [data-model.md](data-model.md) | ERD, tables, agent configuration schema, migrations, seed data |
| 4 | [api-conventions.md](api-conventions.md) | Response envelope, error format, error codes, pagination, rate limits |
| 5 | [api/openapi.yaml](api/openapi.yaml) | Endpoint contract (OpenAPI 3.1) |
| 6 | [auth-and-permissions.md](auth-and-permissions.md) | Sign-in, tokens, password reset, permission matrix |
| 7 | [state-machines.md](state-machines.md) | Statuses, transitions and who may trigger them |
| 8 | [sequence-diagrams.md](sequence-diagrams.md) | Flows that cross module boundaries |
| 9 | [frontend-architecture.md](frontend-architecture.md) | Frontend folders, routes, state, API client, design system |
| 10 | [dev-setup.md](dev-setup.md) | Local setup, environment variables, ports, commands |
| 11 | [conventions.md](conventions.md) | Code structure, naming, testing, Git workflow, definition of done |

The core rules from these documents are also recorded as principles VI–X of the Spec Kit constitution (`src/.specify/memory/constitution.md`), so that every `/speckit.plan` follows them.

A change to any of these documents is made by pull request and reviewed by the owners of the affected modules (see [conventions.md](conventions.md), Section 5).
