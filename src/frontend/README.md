# AgentForge Frontend

React + TypeScript + Vite single-page app ([frontend-architecture.md](../../docs/analysis-and-design/frontend-architecture.md)).

The skeleton (feature 001) contains the app shell (router, layouts, auth state, API client generated from the contract), a placeholder page for every route, and the design system: tokens, Tailwind config and the `shared/ui` components of §7.

## Run

```bash
cd src/frontend
npm install
cp .env.example .env.local   # set VITE_API_BASE_URL
npm run gen:api    # types from docs/analysis-and-design/api/openapi.yaml
npm run dev        # http://localhost:5173; the design system page is at /dev/ui
npm run mock       # Prism mock API on port 4010
npm run lint       # ESLint, Prettier and tsc
npm test           # Vitest
npm run build      # type-check and production build (app + dist/widget.js)
```

Requires Node.js 22 LTS ([dev-setup.md](../../docs/analysis-and-design/dev-setup.md)).

## Design system

| What                                                                           | Where                                                                      |
| ------------------------------------------------------------------------------ | -------------------------------------------------------------------------- |
| Colour, shadow and font tokens (light + dark)                                  | `src/styles/globals.css` (CSS variables)                                   |
| Tailwind names for the tokens                                                  | `tailwind.config.ts`                                                       |
| Components                                                                     | `src/shared/ui/` — import from `@/shared/ui`                               |
| Status → colour map, money and date formatting, server errors on forms, `cn()` | `src/shared/lib/status.ts`, `money.ts`, `dates.ts`, `forms.ts`, `utils.ts` |
| Reference page with every component                                            | `src/app/DesignSystemPage.tsx`                                             |

Rules:

- Use only the token colour names (`bg-surface-raised`, `text-ink-muted`, `bg-forge`, …). The default Tailwind palette is removed on purpose.
- Spacing uses Tailwind's default 4px scale: token `space-5` (24px) is `p-6`, `space-7` (48px) is `p-12`. The config comment lists the mapping; `p-space-5` also works.
- Build pages from the five patterns before composing your own: `List` (toolbar, loading, empty, error, pagination), `Detail` (facts, sections, side column), `Form` (error summary, sections, actions), `Wizard` (ordered steps) and `Chat` (test chat, public chat page, widget).
- Statuses only through `<StatusBadge status="IN_PROGRESS" />`. Money only through `<MoneyText cents={…} />` and `<MoneyInput />`, always integer cents.
- Dark theme: set `data-theme="dark"` on `<html>`.
- `shared/ui` is owned by M3. Changes go through a pull request reviewed by M3. New shadcn/ui components are added with `npx shadcn@latest add <name>` (see `components.json`) and then restyled with the tokens.

## Screens and the design boards

Every screen is built from a design board in [`docs/analysis-and-design/ui-design/`](../../docs/analysis-and-design/ui-design/README.md), and must match it. That guide lists which board belongs to which route and page file, how the board styles are organised (`src/styles/board.css`, `board-app.css` and one stylesheet next to each page), how to build a new screen and compare it with its board, and which parts of the boards still wait for an API. `scripts/ui-port/` has the tools that turn a board into a stylesheet and a JSX draft. The Rules above still hold for components in `shared/ui`; the board decides how a screen looks.
