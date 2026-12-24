# PA5 AI Usage Report - Sprint 5

**Course:** CS300 - CSC13002 - Introduction to Software Engineering\
**Project assignment:** PA5-2026\
**Project:** AgentForge, Group 10\
**Sprint:** Sprint 5, 14–19 December 2026\
**Jira:** AF-108\
**Report date:** 24 December 2026

## Revision History
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 24 December 2026 | Bế Trọng Cường | Compile the Sprint 5 declarations and link the available evidence. |

## Declaration
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

All five members declared AI use for PA5. This report follows section 5B of the [AI Usage Guidelines](../../requirements/ai-usage-guidelines.pdf). The prompts are reproduced as submitted. The descriptive entries summarize the members' accounts in English. The original sprint ended on 19 December. The AF-103 and AF-109 entries document work done during PA5 finalization on the dates shown.

## AI Usage Notes
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

| Member | Declared tool | Entries | Jira tasks |
|---|---|---:|---|
| M1 - Nguyễn Văn Toàn | Claude Code | 1 | AF-97 |
| M2 - Dương Văn Phước | Gemini | 1 | AF-103 |
| M3 - Nguyễn Thế Phát | Antigravity | 2 | AF-101, AF-98 |
| M4 - Nguyễn Minh Quân | Claude Code | 1 | AF-95, AF-99 |
| M5 - Bế Trọng Cường | OpenAI Codex | 2 | AF-93, AF-109 |

### M1 - Nguyễn Văn Toàn
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M5 - Bế Trọng Cường

**Agent version test design (AF-97)**

- **Tool, version, and platform** — Claude Code. The declaration does not specify a model version or host platform.
- **Access time** — 17 December 2026, 13:00.
- **Purpose** — Draft manual test cases for submitting an agent version and review the existing automated tests.
- **Prompt as submitted**

````text
Tạo docs/test/test-cases/006-agents.md theo template ở pa5-common §5:  review test có sẵn, ≥12 case kết thúc ở UC-006-09.
````

- **AI output and part used** — Claude Code drafted the review table and about 12 cases. M1 retained the structure and most of the steps and removed duplicate cases.
- **Independent work, edits, and validation** — M1 checked the expected results against use case 006 and the OpenAPI contract, corrected error codes and the Hire button label, and reports that the cases passed in Run 1 on a clean database.
- **Available evidence** — [PR #125](https://github.com/nvtoan0201-swe/agentforge/pull/125) records the design and [PR #129](https://github.com/nvtoan0201-swe/agentforge/pull/129) records Run 1. The declaration supplies the prompt text.

### M2 - Dương Văn Phước
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

**Reflective report SDLC feedback (AF-103)**

- **Tool, version, and platform** — Gemini, as declared by M2. The declaration does not specify a version or platform.
- **Access time** — 22 December 2026, 17:56, during PA5 finalization.
- **Purpose** — Suggest causes and improvements for dependencies, late merges, and evidence collection for the SDLC feedback section.
- **Prompt as submitted**

````text
[Tôi đang viết phần SDLC Feedback trong Reflective Report. Trong quá trình thực hiện, nhóm gặp một số khó khăn:
Một số thành viên phải chờ module của thành viên khác hoàn thành mới có thể triển khai công việc.
Một số chức năng được merge sau thời hạn code freeze, làm giảm thời gian kiểm thử.
Việc thu thập minh chứng và cập nhật trạng thái Jira đôi khi chậm hơn tiến độ thực tế.
Hãy giúp tôi phân tích nguyên nhân và đề xuất giải pháp cải thiện cho từng vấn đề. Trình bày ngắn gọn bằng tiếng Anh theo cấu trúc Problem – Impact – Suggested Improvement, phù hợp với quy mô một đồ án sinh viên.
````

- **AI output and part used** — The draft suggested early API agreement, smaller PRs with time for testing, and collecting evidence as part of the Definition of Done. M2 used those topics to structure the feedback.
- **Independent work, edits, and validation** — M2 checked Sprint Review records, Jira and GitHub. He removed unsupported explanations, added examples involving AF-78 to AF-81 and Sprint 2, and adjusted the freeze proposal to fit the team's sprint length.
- **Available evidence** — [Submitted AI conversation screenshot](../evidence/ai-usage/ai-usage-pa5-m2-01.png) shows part of the prompt and the draft response. The declaration supplies the full prompt.

### M3 - Nguyễn Thế Phát
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

**Delivery test design (AF-101)**

- **Tool, version, and platform** — Antigravity. The declaration does not specify a model version or platform.
- **Access time** — 15 December 2026, 14:40.
- **Purpose** — Review the Spec Kit tests for Delivery and the widget, then draft manual cases centered on UC-009-06.
- **Prompt as submitted**

````text
Read AGENTS.md, docs/onboarding/pa5-common.md Sections 5 to 7, docs/requirements/use-cases/009-delivery.md, src/specs/009-delivery-reviews/spec.md and tasks.md, and every test under src/backend/tests/modules/delivery/, src/frontend/tests/modules/delivery/ and src/frontend/tests/widget/.
Create docs/test/test-cases/009-delivery.md following the template in pa5-common.md Section 5 exactly.
1. "Review of Generated Tests": one row per automated test generated from tasks.md, stating what it validates. Mark "Refined" only when the expected result contradicts spec.md, the use case or docs/analysis-and-design/api/openapi.yaml. Do not change test code.
2. "Test Cases": at least 12 manual functional test cases centred on UC-009-06, including every case listed in docs/onboarding/pa5-m3-nguyen-the-phat.md Section 4 (AF-101). Use the APPROVED seed project from docs/analysis-and-design/data-model.md Section 6. Expected results must be observable on screen or in the wallet.
3. Leave "Test Execution" with only the ID column filled.
English. Performed by "M3 - Nguyễn Thế Phát", reviewer "M1 - Nguyễn Văn Toàn". Mark anything not verifiable from the code as TODO.
````

- **AI output and part used** — Antigravity drafted a review of 63 automated tests (45 backend, 16 frontend Delivery and 2 widget tests, all marked Kept) and 18 manual cases (TC-009-01 to TC-009-18). M3 used the draft in the Delivery design PR.
- **Independent work, edits, and validation** — M3 checked the PA5 instructions and each case, checked the attribution fields, opened the PR for M1 and applied review feedback.
- **Available evidence** — [PR #117](https://github.com/nvtoan0201-swe/agentforge/pull/117) (commit `3d50ec3`) and [PR #118](https://github.com/nvtoan0201-swe/agentforge/pull/118) record the design and review changes. The declaration supplies the prompt text.

**Administration test design (AF-98)**

- **Tool, version, and platform** — Antigravity. The declaration does not specify a model version or platform.
- **Access time** — 16 December 2026, 22:03.
- **Purpose** — Draft manual Administration cases, review the existing automated tests and draft the PR description.
- **Prompt as submitted**

````text
Read AGENTS.md, docs/onboarding/pa5-common.md Sections 5 to 7, docs/requirements/use-cases/007-administration.md, docs/requirements/use-cases/006-agents.md (UC-006-10), src/specs/007-administration/spec.md and tasks.md, docs/analysis-and-design/api/openapi.yaml, docs/analysis-and-design/data-model.md Section 6, and every test under src/backend/tests/modules/admin/ and src/frontend/tests/modules/admin/.

Create docs/test/test-cases/007-admin.md following the template in pa5-common.md Section 5 exactly.
1. "Review of Generated Tests": one row per automated test definition under backend/tests/modules/admin/ (59 pytest functions) and frontend/tests/modules/admin/ (30 Vitest definitions / 32 runs), stating what each validates and flagging any documentation/spec mismatch without changing test code.
2. "Test Cases": at least 12 manual functional test cases (25 cases TC-007-01 to TC-007-25) covering every mandatory case in docs/onboarding/pa5-m3-nguyen-the-phat.md Section 4 (AF-98): approve pending builder3, reject a newly registered builder and verify re-submission to pending, 409 CONFLICT rejecting approved builder, search/filter users, block/unblock client2 (kicking active session while keeping IN_PROGRESS project), create/edit/toggle templates visible to builders on a blank draft, file violation reports (validation, duplicate REPORT_ALREADY_OPEN, non-member 404, approved project 409), resolve reports with Release without version (blocked), Dismiss, Refund ($1,500), Release (90/10 on $1,000), duplicate resolve blocked (409 REPORT_ALREADY_RESOLVED), filter admin transactions by type/user/project, non-admin 403 guards, mobile 390x844 layout, and 1440px board parity. No manual DB edits.
3. Leave "Test Execution" with only the ID column filled.
English. Performed by "M3 - Nguyễn Thế Phát", reviewer "M1 - Nguyễn Văn Toàn". Do not commit or push.
````

- **AI output and part used** — Antigravity drafted the review of 89 test definitions (59 backend and 30 frontend) and 25 manual cases. M3 used the review structure and cases. The draft identified an omitted error code in the API documentation and a test name broader than its assertions.
- **Independent work, edits, and validation** — M3 checked refund and release amounts, checked where the template action is visible, placed TC-007-08 after the project setup case and applied M1's feedback.
- **Available evidence** — [PR #121](https://github.com/nvtoan0201-swe/agentforge/pull/121) (commit `26c0938`) and [PR #124](https://github.com/nvtoan0201-swe/agentforge/pull/124) record the design and review changes. The declaration supplies the prompt text.

### M4 - Nguyễn Minh Quân
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

**AI brief and RAG test chat design (AF-95 and AF-99)**

- **Tool, version, and platform** — Claude Code, Claude Opus 5.5, VS Code extension on Windows 11.
- **Access time** — 16 December 2026, 22:04.
- **Purpose** — Draft manual cases for the two AI features and propose a test agent configuration.
- **Prompt as submitted**

````text
Hãy soạn cho t 18 case cho 003, 17 case cho UC-008-01 và đề xuất cấu hình Agent dùng để test cho t
````

- **AI output and part used** — Claude Code drafted 18 AI brief cases for 003, 17 test chat cases for UC-008-01, and an agent configuration. M4 reviewed and used the cases and configuration.
- **Independent work, edits, and validation** — M4 reports reviewing and approving the cases and configuration before committing them and opening PRs. M1 merged both designs.
- **Available evidence** — [PR #119](https://github.com/nvtoan0201-swe/agentforge/pull/119) and [PR #120](https://github.com/nvtoan0201-swe/agentforge/pull/120) record the designs. The declaration supplies the prompt text.

### M5 - Bế Trọng Cường
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

**PA5 test plan (AF-93)**

- **Tool, version, and platform** — OpenAI Codex desktop app on Windows. M5 reports GPT-6.3 Astra for drafting and GPT-6.2 Sol for creating the PR.
- **Access time** — 19 December 2026 (Vietnam time). Start time not recorded. The declaration records 15:16 as the commit time.
- **Purpose** — Turn the Jira request into a PA5 test plan aligned with the sprint guide and the team's test case designs.
- **Prompt as submitted**

````text
“chạy task này” (kèm ảnh Jira AF-93)
“commit push rồi tạo PR cho Toàn review đi”
````

- **AI output and part used** — Codex prepared the eight-section Markdown plan in PR #140, covering eight workstreams, two AI features, 155 planned cases, test environment, schedule, entry and exit criteria, and defect handling.
- **Independent work, edits, and validation** — M5 supplied the Jira request and asked for M1 review. The session compared the plan with PA5 Section A and team documents and checked the count, assignments, Markdown and references. The worktree lacked Vitest and uv for application test execution.
- **Available evidence** — [PR #140](https://github.com/nvtoan0201-swe/agentforge/pull/140) (commit `2e2a6fb`) records the resulting plan. The declaration supplies the prompt excerpts.

**Sprint 5 meeting records (AF-109)**

- **Tool, version, and platform** — OpenAI Codex desktop app on Windows. The exact model variant was not recorded in the declaration.
- **Access time** — 24 December 2026 (Vietnam time), during PA5 finalization. Start time not recorded.
- **Purpose** — Review the meeting records and apply corrections confirmed by M5 before review.
- **Prompt as submitted**

````text
“báo cáo ổn chưa” (kèm AF-109-Sprint-5.zip)
“9h tối nha, sửa giờ họp Review 19/12 thành 21h giúp tui.”
“Rà lại bản AF-109 cuối giúp tui coi giờ đã ổn để gửi Toàn duyệt chưa.”
````

- **AI output and part used** — Codex updated the Planning, Scrum and Review Markdown files in the working ZIP and checked the four figures, internal links, and archive contents.
- **Independent work, edits, and validation** — M5 confirmed the meeting details, test progress and actions, the intended 25 December submission date, and the corrected Review time of 21:00. The Scrum board statuses are described as shown in the supplied figures.
- **Available evidence** — [Codex chat excerpt](../evidence/ai-usage/ai-usage-pa5-m5-af109-chat.md) records the prompt and the resulting correction.

## Evidence and report preparation
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

The submitted form contains one screenshot, linked below. The AF-109 excerpt preserves a short exchange from the Codex session. The other entries cite the submitted prompt text and the corresponding work on GitHub. Those PRs document deliverables and review activity. Full AI conversation records and additional screenshots were not supplied for those entries.

![Prompt excerpt and draft SDLC feedback submitted by M2](../evidence/ai-usage/ai-usage-pa5-m2-01.png)

*Figure 1. The screenshot shows the opening of M2's prompt and the AI draft for the reflective report.*

OpenAI Codex desktop on Windows also assisted with compiling and formatting AF-108 on 24 December 2026. M5 supplied the Jira requirements and the member declarations. The session retained the submitted prompts, checked the records against the sprint reports, and verified the Markdown links and evidence paths. [Compilation request excerpt](../evidence/ai-usage/ai-usage-pa5-m5-af109-chat.md#af-108-compilation).
