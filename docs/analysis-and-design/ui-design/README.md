# UI design: boards and how to build from them

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

This folder holds the approved screen designs of AgentForge and the rules for turning them into code. The boards are the source of truth for how the app looks. When code and a board disagree, the code is wrong. Do not restyle a screen, invent a layout, or "improve" a board. Build it the way it is drawn, and ask before deviating.

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 08/11/2026 | Nguyễn Văn Toàn | feat: rebuild frontend screens from the approved design boards |
| 1.1 | 27/11/2026 | Nguyễn Thế Phát | feat: implement public chat page and embeddable widget (AF-80) |
| 1.2 | 28/11/2026 | Dương Văn Phước | fix: align delivery controls with design review (AF-78) |
| 1.3 | 28/11/2026 | Nguyễn Văn Toàn | docs: mark the TestChat screen done with a 1440 px screenshot (AF-77) |

## 1. What is here

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

`boards/` has one `<Name>.dc.html` file per screen, plus `Brand` and `Tilo` (the fox mascot sheet), and `Main` and `Demo` (the landing page). Each board is plain HTML and CSS at 1440 px wide and can be opened in a browser. Class names in a board are the class names used in `src/frontend/src/styles/board.css` and in the per-page stylesheets, so you can search a class and find both sides. The boards refer to fox images as `./mascot/fox-*.png`; the same images are in `src/frontend/public/mascot/`.

`previews/` has a PNG of every board at 1000 px wide. Look at the preview first, then read the board's HTML for exact spacing, colours and copy.

The tools that turned boards into stylesheets are in `src/frontend/scripts/ui-port/`.

## 2. Board to route to code

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

Paths are under `src/frontend/src/`. "Done" means the page was built from the board and compared against it. "Partial" means the layout matches but some board content has no API yet (listed in section 7). "Todo" means the page is still a placeholder.

| Board                                                                      | Route                                                                                          | Page file                                                                                           | Status  |
| -------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- | ------- |
| Main, Demo                                                                 | `/`                                                                                            | `modules/accounts/pages/LandingPage.tsx`, `landing.css`, `components/HeroDemo.tsx`                  | Done    |
| Auth                                                                       | `/sign-in`, `/register`                                                                        | `modules/accounts/pages/SignInPage.tsx`, `RegisterPage.tsx`, `components/AuthShell.tsx`, `auth.css` | Done    |
| Forgot                                                                     | `/forgot-password`, `/reset-password`                                                          | `modules/accounts/pages/ForgotPasswordPage.tsx`, `ResetPasswordPage.tsx`, `forgot.css`              | Done    |
| MyRequests, Feed (builder view)                                            | `/requests`                                                                                    | `modules/requests/pages/RequestListPage.tsx`, `request-list.css`                                    | Done    |
| NewRequest                                                                 | `/requests/new`                                                                                | `modules/requests/pages/NewRequestPage.tsx`, `new-request.css`                                      | Done    |
| RequestDetail                                                              | `/requests/:id`                                                                                | `modules/requests/pages/RequestDetailPage.tsx`, `request-detail.css`                                | Done    |
| CompareProposals                                                           | `/requests/:id/proposals`                                                                      | `modules/proposals/pages/CompareProposalsPage.tsx`, `compare.css`                                   | Done    |
| SendProposal                                                               | `/requests/:id/propose`                                                                        | `modules/proposals/pages/SubmitProposalPage.tsx`                                                    | Done    |
| MyProposals                                                                | `/proposals`                                                                                   | `modules/proposals/pages/MyProposalsPage.tsx`, `my-proposals.css`                                   | Done    |
| MyProjects                                                                 | `/projects`                                                                                    | `modules/proposals/pages/ProjectListPage.tsx`, `project-list.css`                                   | Done    |
| Project                                                                    | `/projects/:id`                                                                                | `modules/proposals/pages/ProjectOverviewPage.tsx`, `project.css`                                    | Done    |
| Documents                                                                  | `/projects/:id/documents`                                                                      | `modules/agents/pages/ProjectDocumentsPage.tsx`, `documents.css`                                    | Done    |
| Editor                                                                     | `/projects/:id/agent`                                                                          | `modules/agents/pages/AgentEditorPage.tsx`, `editor.css`                                            | Done    |
| SkillLibrary                                                               | `/skills`                                                                                      | `modules/agents/pages/SkillLibraryPage.tsx`, `skill-library.css`                                    | Done    |
| Wallet                                                                     | `/wallet`                                                                                      | `modules/wallet/pages/WalletPage.tsx`, `wallet.css`                                                 | Done    |
| Account                                                                    | `/account`                                                                                     | `modules/accounts/pages/AccountPage.tsx`, `account.css`                                             | Partial |
| BuilderProfileEdit                                                         | `/builder/profile`                                                                             | `modules/accounts/pages/BuilderProfileEditPage.tsx`, `account.css`                                  | Partial |
| BuilderPublic                                                              | `/builders/:userId`                                                                            | `modules/accounts/pages/BuilderProfilePage.tsx`, `builder-public.css`                               | Partial |
| Delivery                                                                   | `/projects/:id/delivery`                                                                       | `modules/delivery/pages/DeliveryPage.tsx`                                                           | Partial |
| TestChat                                                                   | `/projects/:id/chat`                                                                           | `modules/testchat/pages/TestChatPage.tsx`                                                           | Done    |
| Report                                                                     | `/projects/:id/report`                                                                         | `modules/admin/pages/ReportViolationPage.tsx`                                                       | Todo    |
| PublicChat                                                                 | `/a/:publicKey`                                                                                | `modules/delivery/pages/PublicChatPage.tsx`, `public-chat.css`                                      | Done    |
| AdminBuilders, AdminUsers, AdminReports, AdminTemplates, AdminTransactions | `/admin/builders`, `/admin/users`, `/admin/reports`, `/admin/templates`, `/admin/transactions` | `modules/admin/pages/*.tsx`                                                                         | Todo    |

## 3. How the styles are organised

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

Everything that comes from a board lives under the `.af` class, which `AppLayout`, `PublicLayout` and the landing page put on their root element. That keeps board rules from touching the rest of the app.

`src/styles/globals.css` holds the design tokens and the fox animations. `src/styles/board.css` holds the rules that two or more boards share: the shell with its dark side menu and top bar, `pc`, `pgh`, `card`, `li`, `bdg` badges, `tabs2`, `seg`, `chip`, `kv`, `ftip` (the fox with a speech bubble), `fldx`, `inpx` and so on. `src/styles/board-app.css` adds what only a real app needs on top of the boards: real inputs in the top bar, the avatar menu, and the phone layout (the boards are only drawn at 1440 px). The three files must be imported in this order in `main.tsx`, before any page code, because the order fixes the cascade layers. Do not reorder them.

Rules that belong to one board only go in a `.css` file next to its page, scoped as `.af .pg-<boardname>` and wrapped in `@layer components`. The page puts `className="pg-<boardname>"` on its `<main>`. Keyframe names in these files are prefixed `bd-` so two pages never share one. Rules that must beat the shared Tailwind field styles (for example input height on the auth screens) sit outside the layer on purpose.

The Tailwind class `.grid` clashes with the board class of the same name, so the project list uses `.pj-grid`. Check for this before adding a new board class that is also a Tailwind utility name.

## 4. Building blocks

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

Build a screen from the pieces in `shared/ui` first. `screen.tsx` has `ScreenHeader` (title, fact pills, fox tip, actions), `Tip` and `FoxStack` (the fox with a bubble), `Badge` and `StatusPill` (status to board badge colour), `FactPill`, `ScreenTabs`, `Cents` (money with faded cents), `Avatar` and the small name helpers. `page.tsx` has `Page` and `PageHeader`, which render the board's `pc` and `pgh` structure and are used by the simple pages. `mascot.tsx` has `Mascot` and its moods (idle, thinking, building, waiting, happy, oops, sleeping, pointing, hero), each with its own idle motion.

The shell is `app/layouts/AppLayout.tsx` and its menu is `app/layouts/menu.ts`. The menu matches the boards: it lists only the main areas, while Account, Builder profile and Wallet are in the avatar menu and "New request" is the main button on My requests. Sign-in, register and password reset use `PublicLayout` with `AuthShell` or `CenterShell`. The landing page has its own header and sits outside both layouts.

Data comes from the existing hooks in each module's `api.ts`. A page changes how data is shown, never what the API returns. If a board shows a value the API does not have, follow section 7.

## 5. Building a new screen from a board

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

Open `previews/<Name>.png` and `boards/<Name>.dc.html` side by side. Run `scripts/ui-port` (see its README) to get `$OUT/pages/<Name>.css` and a JSX draft, copy the CSS next to the page as `<name>.css`, import it in the page, and put `pg-<name>` on `<main>`. Replace the board's sample text with real data, keep every class, element order and inline style that affects the look, and use the shared components for headers, badges, tips and avatars. Keep the accessibility the old page had: real headings, labelled fields, form names and button names that the tests look for. Where a board has no heading (the sign-in card, for instance) add a visually hidden `h1`.

Then compare. The pages were checked by mocking the API in the browser, taking a 1440 px screenshot of the page and placing it beside the board's preview. Do the same for new pages. Expect differences in sample data, the live fonts, and the search hint ("Enter" instead of "Ctrl K"). Anything else, such as spacing, colour, radius, shadow, fox pose, or element order, is a bug.

Finish with `npx tsc -b`, `npx eslint .`, `npx prettier --check .`, `npx vitest run` and `npx vite build`, all from `src/frontend`. Update the tests to the new markup rather than weakening them, and add a test for any new behaviour.

## 6. Things that went wrong before

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

A page stylesheet imported before the global ones loses to the shared rules, so imports in `main.tsx` stay as they are. Fox images need explicit width and height, or they collapse inside flex rows. Board rules such as `.stat span` also hit nested spans, so a money value split into spans may shrink; add an override in the page file. Tests that look for money as one string fail when the amount is split into dollars and faded cents, so assert on the card's text content. Non-null assertions are forbidden by ESLint; use a fallback value. A form that sits in a board card still needs its `aria-label`, because tests find forms by name.

Use the fox as the only mascot. Do not draw other mascots or variants of one. The fox poses in `public/mascot/` are the full set.

## 7. Board content without an API yet

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

These parts of the boards are not in the app because the API has nothing behind them. Add them when the field or endpoint exists, in the position the board shows, and do not fake them with a button that does nothing.

On Account: the notification switches, language choice, shop name, "Verified" mark and photo upload. On the public builder profile: starting price, usual delivery time, "agents live" and "replies in" facts, and the "Invite to a request" button. On the builder profile editor: starting price, and the portfolio list with live and delivered badges. On the top bar: the notification bell and the "Ctrl K" shortcut. Side menu counters (the numbers beside Projects and Find work) are also not wired.

The Todo rows of section 2 have no API at all yet. When their feature is built, take the layout from the board, show the real data, and update the table above.

### Delivery layout (AF-78, R11)

> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

The three usage cards show today's answers and daily limit, total answers, and total charged with the price per answer. When a delivery issue exists, show it directly below the page header. Resume occupies the same header action as Pause when the agent is paused.

Place the collapsible **Deployment settings** inside **Put it on your website**, with share-key rotation and its confirmation there. In **Latest conversations**, selecting a relative timestamp opens the transcript below the list. The handoff filter stays with the list heading. Omit weekly figures and first-question previews because the API does not provide them. M1 and M3 approved these placements in [PR #107](https://github.com/nvtoan0201-swe/agentforge/pull/107).

## 8. Ownership and review

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

`src/shared/ui` is owned by M3, and changes to it go through a pull request reviewed by M3, as in the frontend README. Board files and previews in this folder change only when the design changes; if you change one, say so in the pull request and update the code to match in the same pull request.
