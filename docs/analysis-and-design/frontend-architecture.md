# AgentForge Frontend Architecture

**Course:** CS300 - CSC13002 - Introduction to Software Engineering
**Project Assignment:** PA3-2026

<!-- M3 owns frontend/src/shared and the design system. Module owners own their folder under
     frontend/src/modules. Changes to shared code go through a pull request reviewed by M3. -->

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 30/10/2026 | Nguyễn Văn Toàn | chore: establish platform design and foundation |
| 1.1 | 04/11/2026 | Nguyễn Văn Toàn | feat: implement no-code agent configuration and agent runtime |
| 1.2 | 24/12/2026 | Nguyễn Thế Phát | fix: keep public chat routes outside AuthProvider (AF-122) |

## 1. Overview
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

The frontend is a React single-page application written in TypeScript and built with Vite (see [architecture.md](architecture.md), Section 4.1). It is organised by module, matching the backend modules, so that each owner builds the screens of their module in their own folder.

## 2. Folder Structure
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn, M3 - Nguyễn Thế Phát

```text
src/frontend/
  index.html
  vite.config.ts
  package.json
  .env.example
  src/
    main.tsx                 # mounts <App/>
    widget/
      widget.ts              # separate build entry -> dist/widget.js (no React, < 10 KB)
    app/
      App.tsx                # providers: QueryClient, Router, Toaster
      router.tsx             # collects routes from every module; mounts AuthProvider in AuthLayout around non-anonymous routes
      layouts/               # PublicLayout, AppLayout (top bar + side menu by role)
    shared/
      api/
        schema.d.ts          # GENERATED from openapi.yaml, never edited by hand
        client.ts            # openapi-fetch client: base URL, token, refresh, error mapping
        errors.ts            # ApiError class and helpers
      auth/
        AuthProvider.tsx     # current user, accessToken in memory, signIn/signOut
        RequireRole.tsx      # route guard by role and builder approval
      ui/                    # design system components (generated with shadcn/ui, owned by M3)
      lib/
        money.ts             # formatCents(150000) -> "$1,500.00"
        dates.ts             # formatDate, formatDateTime in the user's time zone
        forms.ts             # applyServerErrors(form, apiError)
      hooks/
    modules/
      accounts/  requests/  proposals/  agents/  testchat/  wallet/  delivery/  admin/
        pages/               # one component per route
        components/          # components used only by this module
        api.ts               # TanStack Query hooks for the module's endpoints
        routes.tsx           # route objects exported to app/router.tsx
        schemas.ts           # Zod schemas for the module's forms
  tests/
```

Rules:

1. A module never imports from another module. Shared code moves to `shared/` by pull request.
2. A module links to another module's screen only through its URL (Section 3).
3. All HTTP calls go through `shared/api/client.ts`. Components never call `fetch` directly.
4. `schema.d.ts` is regenerated with `npm run gen:api` whenever `openapi.yaml` changes.

## 3. Routes
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Path | Page | Module | Access |
|---|---|---|---|
| `/` | Landing page | accounts | Public |
| `/sign-in`, `/register` | Sign in, register | accounts | Guest |
| `/forgot-password`, `/reset-password` | Password reset | accounts | Guest |
| `/account` | Own account settings | accounts | Signed in |
| `/builder/profile` | Edit own builder profile | accounts | Builder |
| `/builders/:userId` | Builder profile with reviews (reads `GET /users/{userId}/reviews`; the list stays empty until `delivery` is merged) | accounts | Signed in |
| `/requests` | Client: my requests. Builder: browse published requests | requests | Client, approved builder |
| `/requests/new` | Describe need, answer questions | requests | Client |
| `/requests/:id` | Request details; brief editor while `DRAFT` | requests | Client (own), approved builder |
| `/requests/:id/proposals` | Compare proposals and select a builder | proposals | Client (own) |
| `/requests/:id/propose` | Send a proposal | proposals | Approved builder |
| `/proposals` | My proposals | proposals | Builder |
| `/projects` | My projects | proposals | Client, builder |
| `/projects/:id` | Project overview: status, actions and links to the project pages below | proposals | Member |
| `/projects/:id/agent` | No-code agent editor for the builder; read-only list of submitted versions for the client (`?version=N` opens one) | agents | Member |
| `/projects/:id/documents` | Project documents | agents | Member |
| `/projects/:id/chat` | Test chat, approve, request changes, project notes | testchat | Member (chat, approve and request changes: client) |
| `/projects/:id/delivery` | Hosted agent: share link, copy widget code, pause or resume, settings, usage, visitor conversations; download package; write review | delivery | Member, after approval (hosted agent: client only) |
| `/projects/:id/report` | Report a violation | admin | Member |
| `/a/:publicKey` | Public chat page for visitors; also shown inside the widget iframe (`?embed=1` hides the page header) | delivery | Public, no login |
| `/skills` | Personal skill library | agents | Builder |
| `/wallet` | Balance, top-up, history | wallet | Client, builder |
| `/admin/builders` | Builder approvals | admin | Admin |
| `/admin/users` | Block or unblock users | admin | Admin |
| `/admin/reports` | Violation reports | admin | Admin |
| `/admin/templates` | Agent templates | admin (calls `agents` endpoints) | Admin |
| `/admin/transactions` | All transactions | admin | Admin |

The project overview page (`/projects/:id`) shows tabs that link to the agent, documents, chat, delivery and report pages of other modules. Each tab is a plain link, so the overview does not depend on those modules' code.

### 3.1 Public Chat Page and Widget
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn, M3 - Nguyễn Thế Phát

The client only copies one of two things from `/projects/:id/delivery`:

- **Link:** `https://<frontend>/a/agt_…`. Anyone who opens it gets a full-page chat.
- **Widget code:** `<script src="https://<frontend>/widget.js" data-agent="agt_…" async></script>`, pasted before `</body>` in any website builder that allows custom HTML.

`widget.js` is built from `src/widget/widget.ts` as a second Vite entry. It draws a round chat button in the bottom-right corner; when clicked, it opens an iframe with `/a/:publicKey?embed=1&origin=<page origin>`. All chat logic lives in the public page, so the widget itself has no API calls and no dependencies, and the client's website needs no other change.

The public page mounts as an anonymous route outside `AuthProvider` (so it never triggers `/api/v1/auth/refresh`) and uses its own small API client without the `Authorization` header or cookies. It stores the conversation ID and token in `localStorage` per `publicKey`, so a reload continues the same conversation. It shows citations as small "Source: file name" notes, and the neutral message from [api-conventions.md](api-conventions.md) when the agent is unavailable.

## 4. State Management
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Kind of state | Where it lives |
|---|---|
| Data from the server | TanStack Query cache. Query keys start with the module name: `["requests", "list", filters]`, `["projects", id]`. |
| Signed-in user and access token | `AuthProvider` context, in memory only |
| Form state | React Hook Form with a Zod schema per form |
| UI state (open dialog, selected tab) | Local `useState` in the component |
| Filters and pagination | URL query parameters, so that pages can be shared and reloaded |

No global store (Redux, Zustand) is used. After a mutation, the module invalidates its own query keys. When a mutation changes another module's data (for example, approving a project changes the wallet), the module also invalidates that module's top-level key (`["wallet"]`). This is the only cross-module coupling allowed, and it is listed in the module's `api.ts`.

## 5. Calling the API
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

```ts
// modules/requests/api.ts
import { api } from "@/shared/api/client";

export function useRequest(id: string) {
  return useQuery({
    queryKey: ["requests", id],
    queryFn: () => api.GET("/api/v1/requests/{requestId}", { params: { path: { requestId: id } } }),
  });
}
```

The shared client:

- Adds `Authorization: Bearer <accessToken>` to every request.
- Unwraps `{ data }` and returns `{ data, meta }` for lists.
- On `TOKEN_EXPIRED`, calls `/auth/refresh` once (shared by all concurrent requests) and repeats the request.
- Converts error bodies to an `ApiError` with `code`, `message`, `details` and `traceId`, and applies the default behaviour from [api-conventions.md](api-conventions.md), Section 6.
- Uses `credentials: "include"` only for `/auth/*` endpoints, so the refresh cookie is sent.

## 6. Working Before the Backend Is Ready
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

1. Run the mock server: `npm run mock`, which starts Prism on port 4010 from `docs/analysis-and-design/api/openapi.yaml` using the examples in the contract.
2. Set `VITE_API_BASE_URL=http://localhost:4010` in `src/frontend/.env.local`.
3. Build the screen against the mock. When the backend endpoint is merged, switch back to `http://localhost:8000` and test again.

## 7. Design System
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

The design system is defined by M3 from the UI prototypes of the use-case specifications. Tokens live in `tailwind.config.ts`; components live in `shared/ui`. Components with complex behaviour (dialogs, selects, tabs, toasts) are generated with shadcn/ui on Radix UI primitives, icons come from lucide-react and toasts from sonner ([architecture.md](architecture.md), ADR-010).

| Group | Components (first version) |
|---|---|
| Layout | `Page`, `PageHeader`, `Card`, `Tabs`, `EmptyState` |
| Forms | `TextField`, `TextArea`, `Select`, `TagInput`, `MoneyInput`, `DateInput`, `FileDrop`, `FormError` |
| Actions | `Button` (primary, secondary, danger, ghost), `ConfirmDialog` |
| Data | `Table`, `Pagination`, `StatusBadge`, `MoneyText`, `Rating` |
| Feedback | `Toast`, `Spinner`, `Skeleton`, `ErrorState` |

Rules:

- Each project, request, proposal and escrow status has one colour in `StatusBadge`, defined once.
- Pages are responsive from 360 px wide. The agent editor and document management are designed for desktop first; browsing requests, proposals and project status must work on mobile (Vision Document, Section 6.4).
- Every form field has a visible label, and every icon button has an `aria-label`.
- All user-facing text is in English.

## 8. Testing
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

- Vitest and React Testing Library for components and pages, with the API mocked by MSW handlers generated from the contract examples.
- Each page has at least one test for the main success flow and one for a server error.
- Tests run with `npm test` and must pass before a pull request is merged.
