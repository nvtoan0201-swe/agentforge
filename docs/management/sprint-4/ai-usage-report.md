# PA4 AI Usage Report - Sprint 4

**Course:** CS300 - CSC13002 - Introduction to Software Engineering  
**Project assignment:** PA4-2026  
**Project:** AgentForge  
**Team:** M1-M5  
**Sprint:** 24-26 November 2026  
**Jira task:** AF-88  
**Report date:** 28 November 2026

## Declaration
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

Five members supplied seven substantive AI-use entries in the [Sprint 4 declaration form](https://docs.google.com/document/d/1sb6mjBPBcKq-Z4ztKXHTlDCokoOM27Nj/edit). The prompts below reproduce the submitted wording and paragraph breaks in plain-text blocks; the descriptive fields are translated and condensed into English. The form's third M2 table is an unfilled template and is not counted as an entry. The seven attached screenshots are stored in `docs/management/evidence/ai-usage/`.

The records follow the seven fields in section 5B of the [AI Usage Guidelines](../../requirements/ai-usage-guidelines.pdf). A submitted entry is not proof that every described check was independently rerun. Gaps and inconsistencies are listed under **Items for review**. The English compilation, source comparison and formatting for this PR used OpenAI Codex on 28 November 2026; M5's independent check of this compiled report is not recorded here.

## AI Usage Notes
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

| Member | Substantive entries | Tasks recorded |
|---|---:|---|
| M1 - Nguyễn Văn Toàn | 1 | AF-81; recorded date is outside Sprint 4 |
| M2 - Dương Văn Phước | 2 | AF-78 |
| M3 - Nguyễn Thế Phát | 2 | AF-77, AF-80 |
| M4 - Nguyễn Minh Quân | 1 | AF-75 |
| M5 - Bế Trọng Cường | 1 | AF-82 |

### M1 - Nguyễn Văn Toàn
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: Dương Văn Phước | Edited by: M5 - Bế Trọng Cường

**Entry 1: Package export guidance (AF-81)**

- **Tool, version, and platform:** ChatGPT web app. TODO: ask M1 for the model/version.
- **Access time:** 26/10/2026, 15:00.
- **Purpose:** Asked for guidance on the project package export endpoint and its tests.
- **Prompt as submitted:**

````text
Viết endpoint GET /projects/{id}/package trả về file zip gồm run_agent.py (CLI chạy agent từ config JSON và chunk tài liệu), README, requirements.txt, .env.example. Không đưa API key của platform vào zip. Outbound call chỉ cho https và chặn IP private. Kèm test.
````

- **AI output and part used:** The assistant suggested an implementation approach; M1 states that the guidance was used to rewrite the feature for the team's codebase.
- **Independent work, edits, and validation:** M1 states that the suggestion was adapted to the current codebase. TODO: ask M1 for a separate test or validation result.
- **Screenshot or chat history:** [ai-usage-pa4-m1-01.png](../evidence/ai-usage/ai-usage-pa4-m1-01.png). M1's submitted chat screenshot shows the prompt and part of the assistant's response.
- **Record note:** The form records **26/10/2026, 15:00**, which falls outside Sprint 4 (24–26/11/2026). The date must be confirmed before this entry can be treated as in-sprint usage.

### M2 - Dương Văn Phước
> Performed by: M2 - Dương Văn Phước | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

**Entry 1: Deployment test case suggestions (AF-78)**

- **Tool, version, and platform:** Gemini Neon. TODO: ask M2 for the exact model version and platform.
- **Access time:** 24/11/2026 - 16:35.
- **Purpose:** Asked Gemini for two test cases covering repeat approval and preservation of the approved agent version.
- **Prompt as submitted:**

````text
Tôi đang viết test case cho luồng duyệt dự án. Khi Client duyệt dự án, hệ thống tạo đúng một deployment và gắn nó với phiên bản agent được duyệt. Nếu yêu cầu duyệt được gửi lại, hệ thống vẫn chỉ có một deployment. Nếu Builder tạo phiên bản mới sau đó, deployment tiếp tục dùng phiên bản đã duyệt.
Hãy viết hai test case cho hai tình huống trên. Mỗi test case gồm điều kiện ban đầu, thao tác và kết quả mong đợi.
````

- **AI output and part used:** The form records TC-01 on repeat approval: the normal approval endpoint rejects a second request after the project leaves SUBMITTED. It also records a backend event-replay test intended to confirm that one deployment with the same public key remains.
- **Independent work, edits, and validation:** For TC-02, M2 describes using the deployment's saved `agent_version_id` for the displayed version and hosted chat. M2 identifies an invalid assumption in the AI example: a Builder cannot create v1.1 after APPROVED through the normal flow. The form suggests constructing a newer version as test data to verify that Delivery and hosted chat still use v1.0; it does not record that this proposed check was run.
- **Screenshot or chat history:** [ai-usage-pa4-m2-01.png](../evidence/ai-usage/ai-usage-pa4-m2-01.png). M2's submitted Gemini screenshot shows the prompt and proposed TC-01/TC-02.

**Entry 2: Delivery acceptance criteria (AF-78)**

- **Tool, version, and platform:** Gemini Neon. TODO: ask M2 for the exact model version and platform.
- **Access time:** 24/11/2026. TODO: ask M2 for the access hour.
- **Purpose:** Asked Gemini for four Given–When–Then acceptance criteria for the R11 Delivery layout.
- **Prompt as submitted:**

````text
Tôi cần viết tiêu chí nghiệm thu cho bố cục R11 của trang Delivery. Ba thẻ thống kê hiển thị số câu trả lời hôm nay so với giới hạn ngày, tổng số câu trả lời và tổng phí kèm đơn giá. Cảnh báo, nếu có, nằm ngay dưới tiêu đề. Deployment settings nằm trong thẻ Put it on your website. Khi Client bấm vào mốc thời gian của một hội thoại, nội dung hội thoại hiện bên dưới danh sách.
Hãy viết bốn tiêu chí nghiệm thu ngắn theo dạng Given–When–Then, mỗi tiêu chí kiểm tra một điểm trên.
````

- **AI output and part used:** The submitted notes describe four criteria: three usage/cost cards, the most recent deployment incident directly under the page header when present, Deployment settings within the 'Put it on your website' card, and conversation details below the list after selecting a timestamp. The notes add a price per answer, an incident-free hidden state, expandable settings, and a small relative timestamp with a full date/time on hover after M1's review.
- **Independent work, edits, and validation:** TODO: ask M2. The notes mention M1's review and interface changes but do not separate M2's own validation steps or results.
- **Screenshot or chat history:** [ai-usage-pa4-m2-02.png](../evidence/ai-usage/ai-usage-pa4-m2-02.png). M2's submitted Gemini screenshot shows part of the prompt and the four suggested criteria; the full prompt is in the form.
- **Record note:** The form records the date but no access hour.

### M3 - Nguyễn Thế Phát
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

**Entry 1: Test chat and approval frontend (AF-77)**

- **Tool, version, and platform:** Google Antigravity (Model: Orchestrator Gemini 4 Neon).
- **Access time:** 25/11/2026, 19h20.
- **Purpose:** Used Spec Kit's `/speckit-implement` to request the AF-77 frontend phase: TestChatPage, API hooks and schemas, conversation/decision/notes components, and Vitest tests.
- **Prompt as submitted:**

````text
SPECIFY_FEATURE_DIRECTORY=specs/008-test-chat-approval

Read AGENTS.md, docs/analysis-and-design/ui-design/README.md (Sections 2 to 7), docs/onboarding/code/008-testchat.md (Sections 8.0 and 8.5), docs/analysis-and-design/api/openapi.yaml (tag testchat), docs/analysis-and-design/api-conventions.md, and src/specs/008-test-chat-approval/plan.md first.

/speckit-implement Only the phase "Phase 2 — AF-77 Frontend: /projects/:id/chat" (tasks T021 to T028) in src/specs/008-test-chat-approval/tasks.md. Do not implement other phases or edit backend files.

Requirements:
- Replace the placeholder in src/frontend/src/modules/testchat/pages/TestChatPage.tsx and style it in testchat.css (scoped .af .pg-testchat inside @layer components) so it matches docs/analysis-and-design/ui-design/boards/TestChat.dc.html and previews/TestChat.png exactly in layout, order, text, colour and spacing. Use only src/frontend/src/shared/ui and src/styles/board.css; do not add libraries.
- Implement OpenAPI-aligned hooks and Zod schemas in src/frontend/src/modules/testchat/api.ts and schemas.ts.
- Build TestConversation.tsx (no version, empty history, pending reply, read-only closed session, 50-message limit, AI error without counting the turn, rate limit; expandable Sources citations, skill badge, mock action result, handoff indicator), ProjectDecisions.tsx (Approve and Request changes with shared ConfirmDialog, remaining revisions counter, redirect to /projects/:id/delivery on approval), and ProjectNotes.tsx (oldest-first paginated notes; Builder sees only the Notes tab without chat or decision controls).
- Write Vitest + MSW tests in src/frontend/tests/modules/testchat/TestChatPage.test.tsx and ProjectDecisions.test.tsx covering all states and role restrictions.
- Tick completed tasks in src/specs/008-test-chat-approval/tasks.md.
Then run from src/frontend: npx tsc -b, npx eslint ., npx prettier --check ., npx vitest run, npx vite build. Report results honestly. Do not commit or push.
````

- **AI output and part used:** M3 reports that AI generated the Phase 2 implementation for T021–T027: API and schema modules, routes, TestChatPage and scoped CSS, three components, two test files, and task checkboxes. M3 reports retaining the component structure, TanStack Query hooks, scoped CSS, and MSW tests after reviewing error display and Builder/Client access.
- **Independent work, edits, and validation:** M3 reports comparing page states and role restrictions with the tasks and TestChat board; running `npx tsc -b`, `npx eslint .`, `npx prettier --check .`, `npx vitest run`, and `npx vite build` successfully in `src/frontend`; and checking a 1440 px screenshot against the preview. The form says M1 later helped align the decision buttons and close T028 in PR #110. These are member-reported checks, not rerun for this report.
- **Screenshot or chat history:** [ai-usage-pa4-m3-01.png](../evidence/ai-usage/ai-usage-pa4-m3-01.png). M3's submitted Antigravity screenshot shows an AI-generated AF-77 PR summary. The original prompt and full implementation history are not visible.

**Entry 2: Public chat and widget frontend (AF-80)**

- **Tool, version, and platform:** Google Antigravity (Model: Orchestrator Gemini 4 Neon).
- **Access time:** 26/11/2026, 22h45.
- **Purpose:** Used Spec Kit's `/speckit-implement` to request the AF-80 public chat page, credential-free public client, standalone widget, and tests.
- **Prompt as submitted:**

````text
SPECIFY_FEATURE_DIRECTORY=specs/009-delivery-reviews

Read AGENTS.md, docs/analysis-and-design/frontend-architecture.md (Section 3.1), docs/analysis-and-design/auth-and-permissions.md (Sections 3.4 and 4.1), docs/analysis-and-design/ui-design/README.md (Sections 2 to 7), docs/onboarding/code/009-delivery.md (Section 9.7), docs/analysis-and-design/api/openapi.yaml (/public/agents paths), and src/specs/009-delivery-reviews/plan.md first.

/speckit-implement Only the phase "Phase 3: AF-80 Public chat page and widget" (tasks T043 to T050) in src/specs/009-delivery-reviews/tasks.md. Do not implement other phases or modify files owned by AF-78, AF-79, or AF-81.

Requirements:
- Create src/frontend/src/shared/api/publicClient.ts exporting publicApi (openapi-fetch client with credentials: "omit", no Authorization header, no token refresh, mapping errors to ApiError), src/frontend/src/modules/delivery/publicApi.ts hooks, and publicStorage.ts (localStorage per publicKey wrapped in try/catch for private windows).
- Build src/frontend/src/modules/delivery/pages/PublicChatPage.tsx and public-chat.css (scoped .af .pg-publicchat) matching docs/analysis-and-design/ui-design/boards/PublicChat.dc.html and previews/PublicChat.png exactly: hide header when ?embed=1, pass parentOrigin and channel=WIDGET (or LINK when opened directly), display "Source: <file name>", and handle DEPLOYMENT_UNAVAILABLE ("This assistant is temporarily unavailable."), DEPLOYMENT_NOT_FOUND, CONVERSATION_MESSAGE_LIMIT (offer new conversation), and CONVERSATION_NOT_FOUND (clear localStorage and start a new conversation).
- Implement src/frontend/src/widget/widget.ts with zero imports and zero API calls: read data-agent from its own <script> tag, derive app origin from script src, render a fixed bottom-right round chat button styled inline with a unique prefix matching the PublicChat board colours, and toggle an iframe to /a/<publicKey>?embed=1&origin=<encoded location.origin>.
- Write Vitest tests in src/frontend/tests/modules/delivery/PublicChatPage.test.tsx (MSW) and src/frontend/tests/widget/widget.test.ts (jsdom), update router.test.tsx, update docs/analysis-and-design/ui-design/README.md, and tick completed tasks in src/specs/009-delivery-reviews/tasks.md.
Then run from src/frontend: npx tsc -b, npx eslint ., npx prettier --check ., npx vitest run, npx vite build (verify dist/widget.js is generated). Report results honestly. Do not commit or push.
````

- **AI output and part used:** M3 reports that AI generated the Phase 3 T043–T049 client, storage, page, widget, tests, router test changes, UI status update, and task checkboxes. M3 reports retaining the implementation after checking public request isolation, localStorage restoration, error states, embedding, and the widget build.
- **Independent work, edits, and validation:** M3 reports checking in DevTools that public-agent requests use `credentials: "omit"` and no Authorization header; testing incognito reload, the named error states, and embed mode; and running TypeScript, ESLint, Prettier, Vitest, and Vite build. The form says `dist/widget.js` worked on an external HTML page and M1 later added a widget demo in PR #111. These are member-reported checks, not rerun for this report.
- **Screenshot or chat history:** [ai-usage-pa4-m3-02.png](../evidence/ai-usage/ai-usage-pa4-m3-02.png). M3's submitted Antigravity screenshot shows an AI-generated AF-80 PR summary. The original prompt and full implementation history are not visible.

### M4 - Nguyễn Minh Quân
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

**Entry 1: Delivery Spec Kit artifacts (AF-75)**

- **Tool, version, and platform:** Claude Code (VS Code extension). TODO: ask M4 for the version and operating system.
- **Access time:** 24/11/2026, 21:12.
- **Purpose:** Asked Claude Code to plan, task, and analyze the 009 Delivery feature from the team guides.
- **Prompt as submitted:**

````text
hãy bắt đầu AF-75 thật chỉ chu, /speckit-plan với tài nguyên "Prompt Plan" trong 009-delivery.md cộng với docs/onboarding/pa4-m4-nguyen-minh-quan.md<br>5. /speckit-tasks với nguyên văn nội dung trong pa4-m4-nguyen-minh-quan.md, sau đó /speckit-analyze
````

- **AI output and part used:** M4 reports that AI generated `src/specs/009-delivery-reviews/` with 8 user stories, 34 functional requirements, 8 success criteria, 12 research decisions, and 58 tasks across four phases, and changed `data-model.md` and `modules.md`.
- **Independent work, edits, and validation:** M4 reports approving five changes after analysis, reviewing the result before committing, and opening a PR. The form does not describe an independent test result.
- **Screenshot or chat history:** [ai-usage-pa4-m4-01.png](../evidence/ai-usage/ai-usage-pa4-m4-01.png). M4's submitted screenshot shows a PR summary. The original Claude Code prompt and full chat history are not visible.

### M5 - Bế Trọng Cường
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

**Entry 1: Tech stack and C4 System Context (AF-82)**

- **Tool, version, and platform:** OpenAI Codex desktop app on Windows. TODO: ask M5 for the app and model versions.
- **Access time:** 25/11/2026 (UTC+7). The form says the exact hour is not remembered; TODO: ask M5 whether a chat history can confirm it.
- **Purpose:** Asked Codex to draft the six-part PA4 architecture file, complete Tech Stack and C4 Level 1, and prepare a commit and PR.
- **Prompt as submitted:**

````text
Prompt 1 (kèm ảnh Jira AF-82): - Tạo `docs/analysis-and-design/software-architecture.md` với khung đầy đủ các phần. - Viết **Phần 1: Tech stack**. - Viết **Phần 2: C4 Level 1**, gồm sơ đồ Mermaid và giải thích. | Prompt 2: comit đi | Prompt 3: tạo PR đi
````

- **AI output and part used:** M5 reports that Codex created the six-part Markdown file, completed Parts 1 and 2 with a technology table, Mermaid context diagram, caption, and actor/external-system explanations; left Parts 3–6 as TODOs for AF-83/AF-84; and created commit `61d23be` and PR #97.
- **Independent work, edits, and validation:** M5 supplied the Jira task and requested the commit and PR. The form says Codex checked manifests, code, Mermaid rendering, links, headings, and whitespace. It records no independent edit or validation by M5, and no application test because the change was documentation only. It does not confirm the later review or merge outcome.
- **Screenshot or chat history:** [ai-usage-pa4-m5-01.png](../evidence/ai-usage/ai-usage-pa4-m5-01.png). M5's submitted Codex screenshot shows the initial request and part of the response.
- **Record note:** The form gives 25/11/2026 (UTC+7) but no access hour or confirmed app/model version.

## Items for review
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

- **TODO: ask M1** to confirm the access date (the source says 26 October, outside the 24-26 November sprint), the model/version, and the independent test or validation result. No date has been silently changed.
- **TODO: ask M2** for the exact model/platform on both entries, the access hour and independent validation for entry 2, and fuller evidence where the screenshot omits part of the prompt.
- **TODO: ask M3** for chat screenshots or history showing the prompts and AI responses. The submitted Antigravity images show AI-generated PR summaries, with no original prompt visible.
- **TODO: ask M4** for the Claude Code version, operating system, and chat screenshot or history showing the prompt and response.
- **TODO: ask M5** for the access hour and app/model versions of the AF-82 session, and to verify this AI-assisted translation and compilation before course submission.
- Check the member-reported implementation and test claims against their PRs and build logs before course submission.

## Evidence files
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

The screenshots below come from the submitted declaration form. All seven PNGs are kept at their original resolution and are under 1 MB. Each caption states what the image shows.

![M1 package export guidance](../evidence/ai-usage/ai-usage-pa4-m1-01.png)

*Figure 1: M1's submitted chat screenshot shows the package-export prompt and part of the assistant's response.*

![M2 deployment test cases](../evidence/ai-usage/ai-usage-pa4-m2-01.png)

*Figure 2: M2's submitted Gemini screenshot shows the prompt and proposed TC-01/TC-02.*

![M2 Delivery acceptance criteria](../evidence/ai-usage/ai-usage-pa4-m2-02.png)

*Figure 3: M2's submitted Gemini screenshot shows part of the prompt and the four suggested criteria. The full prompt is recorded in the form.*

![M3 AF-77 AI-generated PR summary](../evidence/ai-usage/ai-usage-pa4-m3-01.png)

*Figure 4: M3's submitted Antigravity screenshot shows an AI-generated AF-77 PR summary. The original prompt and full implementation history are not visible.*

![M3 AF-80 AI-generated PR summary](../evidence/ai-usage/ai-usage-pa4-m3-02.png)

*Figure 5: M3's submitted Antigravity screenshot shows an AI-generated AF-80 PR summary. The original prompt and full implementation history are not visible.*

![M4 AF-75 PR summary](../evidence/ai-usage/ai-usage-pa4-m4-01.png)

*Figure 6: M4's submitted screenshot shows an AF-75 PR summary. The original Claude Code prompt and full chat history are not visible.*

![M5 AF-82 Codex request and response](../evidence/ai-usage/ai-usage-pa4-m5-01.png)

*Figure 7: M5's submitted Codex screenshot shows the initial architecture request and part of the response.*
