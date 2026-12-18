# PA3 AI Usage Report for Sprint 3

**Project:** AgentForge

**Assignment:** PA3, Section F

**Jira task:** AF-69

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 14/11/2026 | Bế Trọng Cường | docs: add Sprint 3 AI usage report (AF-69) |
| 1.1 | 14/11/2026 | Bế Trọng Cường | docs: add M3 AI usage evidence (AF-69) |

## AI Usage Notes
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

All five team members recorded AI use. The entries below preserve the members’ wording from the [completed Sprint 3 form](https://docs.google.com/document/d/1kXNrEebyhfmNtPa2hc03LF6i0is6RJSzM3IFxCXR1uQ/edit). Some entries are missing the tool version or platform, or independent verification details.

### M1  Nguyễn Văn Toàn
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

**Entry 1**

**Jira task and work item**

> AF - 56

**Access date and time**

> 10/11/2026, 15:30

**Tool, version and platform**

> chatgpt

**Purpose of use**

> Code backend

**Prompt**

````text
Stack: FastAPI, SQLAlchemy 2 (sync Session), Pydantic v2, PostgreSQL, pytest. Mỗi module có router.py / service.py / repository.py / schemas.py. Response bọc trong {"data": ...}, list có {"data": [...], "meta": PageMeta}.
Tôi cần làm 4 endpoint trong module admin, chỉ được sửa app/modules/admin/ và tests/modules/admin/. Đây là openapi:

/api/v1/projects/{projectId}/reports  POST  reportViolation
  "Members. Errors: VALIDATION_FAILED, REPORT_ALREADY_OPEN, PROJECT_INVALID_STATE."
  body ReportInput → 201 {data: ViolationReport}; 400, 404, 409
/api/v1/admin/reports  GET  adminListReports
  query: page, pageSize, status (OPEN|RESOLVED) → 200 {data: ViolationReport[], meta}; 403
/api/v1/admin/reports/{reportId}/resolve  POST  adminResolveReport
  "Errors: VALIDATION_FAILED, REPORT_ALREADY_RESOLVED, ESCROW_NOT_HELD."
  body ResolveInput → 200 {data: ViolationReport}; 400, 403, 404, 409
/api/v1/admin/transactions  GET  adminListTransactions  "All wallet transactions, newest first"
  query: page, pageSize, type (TransactionType), userId, projectId → 200 {data: Transaction[], meta}; 403

Liệt kê các file và hàm cần viết (router, service, repository, schemas), mỗi hàm một dòng mô tả. Chưa viết code.
````

**AI output and portions used**

> Implement plan, Tham khảo router.py, service.py, repository.py, schemas.py

**Evidence**

![M1 entry 1 evidence](../evidence/ai-usage/ai-usage-pa3-m1-01.png)

### M2  Dương Văn Phước
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

**Entry 1**

**Jira task and work item**

> AF - 59

**Access date and time**

> 9/11/2026 - 14:56

**Tool, version and platform**

> Gemini

**Purpose of use**

> Hỗ trợ rà soát phạm vi, hỗ trợ việc viết, kiểm tra các chức năng trong vision document

**Prompt**

````text
Tôi đang viết Vision Document với nền tảng để khách hàng (Client) thuê người xây dựng (Builder) tạo AI agent theo yêu cầu. Admin quản lý nền tảng.

Tôi cần hỗ trợ riêng phần yêu cầu chức năng “AI hỗ trợ tạo project brief”. Nghiệp vụ đã chốt:
Client nhập mô tả nhu cầu.
AI hỏi thêm để làm rõ yêu cầu.
Client trả lời các câu hỏi.
AI tạo bản brief có cấu trúc từ thông tin Client cung cấp.
Client có thể xem và chỉnh sửa bản brief trước khi đăng yêu cầu.
Bản nháp chưa được công khai; Client phải chủ động chọn đăng.

Chỉ viết bản nháp cho phần này để tôi chỉnh sửa và đưa vào Vision Document.
````

**AI output and portions used**

> Khách hàng chỉ cần nhập ý tưởng ban đầu, AI sẽ hỏi thêm chi tiết để tự động viết thành một bản mô tả dự án hoàn chỉnh. Bản này ban đầu là nháp (chỉ khách hàng thấy), khách có thể tự sửa lại rồi mới quyết định nhấn nút đăng bài.

**Independent work, edits and verification**

> Giới hạn chỉnh sửa ở trạng thái DRAFT, trên các trường được hỗ trợ và phải qua kiểm tra hợp lệ. Yêu cầu đã đăng không được sửa trực tiếp.
> Bổ sung điều kiện: có tiêu đề, brief đầy đủ, ngân sách hợp lệ và hạn tương lai; sau đó chuyển DRAFT -\> PUBLISHED để Builder đã được duyệt có thể xem.
> Bổ sung xử lý AI timeout hoặc trả kết quả không hợp lệ: thông báo lỗi, không tự đăng yêu cầu và giữ bản nháp đã lưu để sửa hoặc thử lại

**Evidence**

![M2 entry 1 evidence](../evidence/ai-usage/ai-usage-pa3-m2-01.png)

**Entry 2**

**Jira task and work item**

> AF - 62

**Access date and time**

> 11/11/2026 - 23:37

**Tool, version and platform**

> Gemini

**Purpose of use**

> Vẽ một phần sơ đồ use case

**Prompt**

````text
AgentForge là nền tảng để Client thuê Builder xây dựng AI agent, có Admin quản lý. AI Provider là dịch vụ AI bên ngoài được hệ thống gọi để hỗ trợ tạo yêu cầu.

Tôi đang làm use-case diagram và cần hỗ trợ riêng ba use case sau:
UC-003-01 Create request: Client mô tả nhu cầu, hệ thống gọi AI Provider để tạo câu hỏi làm rõ.
UC-003-02 Answer AI questions: Client trả lời câu hỏi, hệ thống gọi AI Provider để tạo bản brief.
UC-003-10 Recover from AI failure: Client thử lại khi AI gặp lỗi hoặc hết thời gian chờ.

Quan hệ đã chốt:
Create request include Answer AI questions.
Recover from AI failure extend Create request và Answer AI questions tại điểm AI thất bại.
Client là actor chính; AI Provider là actor hỗ trợ bên ngoài.

Hãy giúp tôi viết một sơ đồ Mermaid flowchart LR cho đúng ba use case này, đặt chúng trong ranh giới hệ thống AgentForge.
````

**AI output and portions used**

> Bản vẽ thể hiện 3 hành động chính của khách hàng khi dùng AI: Bắt đầu tạo yêu cầu, trả lời các câu hỏi của AI, và cách hệ thống cho phép làm lại nếu AI đột ngột bị lỗi.

**Evidence**

![M2 entry 2 evidence](../evidence/ai-usage/ai-usage-pa3-m2-02.png)

**Entry 3**

**Jira task and work item**

> AF - 63

**Access date and time**

> 11/11/2026 - 20:48

**Tool, version and platform**

> Gemini

**Purpose of use**

> Luồng cho một use case?

**Prompt**

````text
AgentForge là nền tảng để Client thuê Builder xây dựng AI agent, có Admin quản lý. Guest là người chưa đăng nhập.

Tôi đang viết UC-002-02 Sign in và cần hỗ trợ riêng Basic Flow và một số Alternative Flows. Quy tắc đã chốt:
- Guest đăng nhập bằng email và mật khẩu.
- Thông tin hợp lệ và tài khoản được phép hoạt động: hệ thống tạo phiên đăng nhập và mở trang phù hợp với vai trò.
- Thiếu hoặc sai định dạng đầu vào: VALIDATION_FAILED.
- Email không tồn tại hoặc sai mật khẩu: cùng trả AUTH_INVALID_CREDENTIALS, không tiết lộ email có tồn tại hay không.
- Sai năm lần trong 15 phút: khóa đăng nhập 15 phút. Trong thời gian khóa, tiếp tục trả AUTH_INVALID_CREDENTIALS kể cả khi nhập đúng mật khẩu.
- Tài khoản bị Admin chặn không được đăng nhập; nếu mật khẩu đúng và không đang bị khóa tạm thời thì trả USER_BLOCKED.

Hãy viết:
1. Basic Flow, đánh số từng bước và phân biệt hành động của Guest với phản hồi hệ thống.
2. Alternative Flows cho các trường hợp lỗi nêu trên, chỉ rõ nhánh phát sinh ở bước nào và cách kết thúc hoặc quay lại luồng chính.
````

**AI output and portions used**

> Trình bày luồng đăng nhập thành công và cách hệ thống xử lý khi có lỗi: báo lỗi nếu nhập thiếu/sai (nhưng giấu không cho biết email đó có tồn tại hay không), khóa tài khoản 15 phút nếu nhập sai 5 lần, và chặn đăng nhập nếu tài khoản đã bị Admin cấm.

**Independent work, edits and verification**

> Bổ sung bước Guest mở trang Sign in và hệ thống hiển thị form.
> Gộp thành bước nghiệp vụ: hệ thống xác thực thông tin, kiểm tra trạng thái và tạo phiên. Chi tiết bộ đếm, thời gian khóa đưa vào Special Requirements.
> Giữ lỗi chung AUTH\_INVALID\_CREDENTIALS cho email không tồn tại, sai mật khẩu và khóa tạm thời. Kiểm tra thêm các nhánh giới hạn truy cập, gửi lặp, bỏ dở và lỗi mạng/server.

**Evidence**

![M2 entry 3 evidence](../evidence/ai-usage/ai-usage-pa3-m2-03.png)

### M3  Nguyễn Thế Phát
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

**Entry 1**

**Jira task and work item**

> AF-57 — Frontend 007: Xây dựng các trang /admin/builders, /admin/users, /admin/transactions trong src/frontend/src/modules/admin/

**Access date and time**

> 09/11/2026, 21:30

**Tool, version and platform**

> Google Antigravity (Model: Gemini, IDE v2.24.0), ứng dụng Desktop IDE trên macOS

**Purpose of use**

> Hỗ trợ chuyển đổi các UI design board (AdminBuilders.dc.html, AdminUsers.dc.html, AdminTransactions.dc.html) sang component React + TypeScript, viết TanStack Query hooks gọi API admin và sinh bộ unit test Vitest cho 3 trang.

**Prompt**

````text
SPECIFY_FEATURE_DIRECTORY=specs/007-administration

Read AGENTS.md, docs/analysis-and-design/ui-design/README.md (all sections), docs/onboarding/code/007-admin.md and src/specs/007-administration/plan.md first.

/speckit-implement only the tasks in the phase titled "AF-57: Frontend — Admin Builders, Users, Transactions" in src/specs/007-administration/tasks.md. Do not implement other phases.

Build AdminBuildersPage, AdminUsersPage, and AdminTransactionsPage in src/frontend/src/modules/admin/pages/ from the boards docs/analysis-and-design/ui-design/boards/AdminBuilders.dc.html, AdminUsers.dc.html, AdminTransactions.dc.html and their previews in docs/analysis-and-design/ui-design/previews/.
- Match each board exactly: keep every class, element order and inline style that affects the look. Put each page stylesheet next to the page as admin-builders.css, admin-users.css, admin-transactions.css, scoped .af .pg-<board> inside @layer components, and put className="pg-<board>" on <main>.
- Use src/frontend/src/shared/ui (screen.tsx, page.tsx, mascot.tsx) for headers, badges, tips and avatars. No new libraries, no new colours.
- Data comes from hooks in src/frontend/src/modules/admin/api.ts (query keys starting with "admin") that call the endpoints of docs/analysis-and-design/api/openapi.yaml (tag admin: /admin/builders, /admin/builders/{userId}/approve, /admin/builders/{userId}/reject, /admin/users, /admin/users/{userId}/block, /admin/users/{userId}/unblock, /admin/transactions). Never fake data the API does not return; follow ui-design/README.md Section 7 instead.
- Approve, reject, block, and unblock actions must open a confirmation dialog before calling the mutation.
- Keep accessible headings, labelled fields and named forms and buttons.
- Add tests in src/frontend/tests/modules/admin/ (AdminBuildersPage.test.tsx, AdminUsersPage.test.tsx, AdminTransactionsPage.test.tsx) and update src/frontend/tests/app/router.test.tsx for render, main actions and error states.
- Tick each finished AF-57 task in src/specs/007-administration/tasks.md.
Then run from src/frontend: npx tsc -b, npx eslint ., npx prettier --check ., npx vitest run, npx vite build. Report the results honestly. Do not commit or push.
````

**AI output and portions used**

> AI tạo code cho 3 trang (AdminBuildersPage.tsx, AdminUsersPage.tsx, AdminTransactionsPage.tsx), 3 file CSS (admin-builders.css, admin-users.css, admin-transactions.css), các hook gọi API trong src/frontend/src/modules/admin/api.ts, và 3 file test (AdminBuildersPage.test.tsx, AdminUsersPage.test.tsx, AdminTransactionsPage.test.tsx). Đã dùng phần cấu trúc JSX/CSS, các hook TanStack Query và bộ khung test; lược bỏ các đoạn dữ liệu tĩnh trong HTML board để nối với dữ liệu động từ API/mock

**Independent work, edits and verification**

> - Tự rà soát giao diện ở độ phân giải 1440px đối chiếu với ảnh mẫu trong docs/analysis-and-design/ui-design/previews/ (AdminBuilders.png, AdminUsers.png, AdminTransactions.png).
> - Kiểm tra hộp thoại xác nhận (confirmation dialog) khi bấm Approve/Reject builder và Block/Unblock user, kiểm tra phân trang và bộ lọc.
> - Phối hợp với M1 sửa cách đếm tổng số dòng (total count across pages) và cách lọc PLATFORM\_FEE cho phí dịch vụ (1dce481).
> - Chạy kiểm tra npx tsc -b, npx eslint ., npx prettier --check ., npx vitest run, npx vite build trong src/frontend/ đều pass 100%.

![M3 entry 1 evidence](../evidence/ai-usage/ai-usage-pa3-m3-01.png)

*Figure 1: AI usage evidence for AF-57, Administration builders, users and transactions.*

**Entry 2**

**Jira task and work item**

> AF-58 — Frontend 007: Xây dựng các trang /admin/reports, /projects/:id/report, /admin/templates trong src/frontend/src/modules/admin/

**Access date and time**

> 10/11/2026, 08:30

**Tool, version and platform**

> Google Antigravity (Model: Gemini, IDE v2.24.0), ứng dụng Desktop IDE trên macOS

**Purpose of use**

> Hỗ trợ xây dựng 3 trang (AdminReportsPage, ReportViolationPage, AdminTemplatesPage), các component phức tạp (ResolvePanel, TemplateForm), Zod schemas kiểm tra cấu hình agent/template, API hooks và unit test tương ứng

**Prompt**

````text
SPECIFY_FEATURE_DIRECTORY=specs/007-administration

Read AGENTS.md, docs/analysis-and-design/ui-design/README.md (all sections), docs/onboarding/code/007-admin.md and src/specs/007-administration/plan.md first.

/speckit-implement only the tasks in the phase titled "AF-58: Frontend — Admin Reports, Report Form, Admin Templates" in src/specs/007-administration/tasks.md. Do not implement other phases.

Build AdminReportsPage, ReportViolationPage, and AdminTemplatesPage in src/frontend/src/modules/admin/pages/ (plus supporting components ResolvePanel.tsx and TemplateForm.tsx in src/frontend/src/modules/admin/components/) from the boards docs/analysis-and-design/ui-design/boards/AdminReports.dc.html, Report.dc.html, AdminTemplates.dc.html and their previews in docs/analysis-and-design/ui-design/previews/.
- Match each board exactly: keep every class, element order and inline style that affects the look. Put each page stylesheet next to the page as admin-reports.css, report.css, admin-templates.css, scoped .af .pg-<board> inside @layer components, and put className="pg-<board>" on <main>.
- Use src/frontend/src/shared/ui (screen.tsx, page.tsx, mascot.tsx) for headers, badges, tips and avatars. No new libraries, no new colours.
- Implement API hooks and Zod schemas in src/frontend/src/modules/admin/ (reportsApi.ts, templatesApi.ts, schemas.ts) calling the endpoints in docs/analysis-and-design/api/openapi.yaml (POST /projects/{projectId}/reports, GET /admin/reports, POST /admin/reports/{reportId}/resolve, GET/POST /templates, PATCH/DELETE /templates/{templateId}).
- Surface API error codes in the right places: REPORT_ALREADY_OPEN, REPORT_ALREADY_RESOLVED, ESCROW_NOT_HELD, and map AGENT_CONFIG_INVALID field errors onto the template form fields.
- Resolving a report (release or refund) must require a confirmation dialog.
- Add tests in src/frontend/tests/modules/admin/ (AdminReportsPage.test.tsx, ReportViolationPage.test.tsx, AdminTemplatesPage.test.tsx) and update router.test.tsx.
- Tick each finished AF-58 task in src/specs/007-administration/tasks.md.
Then run from src/frontend: npx tsc -b, npx eslint ., npx prettier --check ., npx vitest run, npx vite build. Report the results honestly. Do not commit or push.
````

**AI output and portions used**

> AI sinh code cho AdminReportsPage.tsx, ReportViolationPage.tsx, AdminTemplatesPage.tsx, ResolvePanel.tsx, TemplateForm.tsx, các file CSS (admin-reports.css, report.css, admin-templates.css), reportsApi.ts, templatesApi.ts, schemas.ts và 3 file test (AdminReportsPage.test.tsx, ReportViolationPage.test.tsx, AdminTemplatesPage.test.tsx). Đã dùng cấu trúc component, logic xử lý form và unit test; chỉnh sửa lại phần ánh xạ mã lỗi API vào từng trường của form.

**Independent work, edits and verification**

> - Tự kiểm tra chi tiết luồng tạo báo cáo vi phạm (REPORT\_ALREADY\_OPEN, PROJECT\_INVALID\_STATE), luồng Admin giải quyết tranh chấp hoàn tiền Client hoặc giải ngân 90/10 cho Builder (REPORT\_ALREADY\_RESOLVED, ESCROW\_NOT\_HELD), và luồng thêm/sửa/bật/tắt template (AGENT\_CONFIG\_INVALID).
> - Phối hợp với M1 giữ nguyên documentIds của agent và skills khi lưu chỉnh sửa template (1dce481).
> - Chạy toàn bộ bộ kiểm thử tsc, eslint, prettier, vitest run và vite build đều pass.

![M3 entry 2 evidence](../evidence/ai-usage/ai-usage-pa3-m3-02.png)

*Figure 2: AI usage evidence for AF-58, Administration reports and templates.*

**Entry 3**

**Jira task and work item**

> AF-66 — Chụp ảnh màn hình UI Prototype và cập nhật mục Prototype cho 5 tài liệu đặc tả use case: 002-accounts.md, 003-requests.md, 004-wallet.md, 005-proposals.md, 007-administration.md

**Access date and time**

> 10/11/2026, 20h00

**Tool, version and platform**

> Google Antigravity (Model: Gemini, IDE v2.24.0), ứng dụng Desktop IDE trên macOS

**Purpose of use**

> Hỗ trợ điều chỉnh trạng thái trên bản copy của các UI design board cho các nhánh Alternative Flow khó tái hiện trực tiếp (rate limit, token hết hạn, tranh chấp đồng thời...), chụp ảnh màn hình chuẩn kích thước dưới 1 MB và điền đường dẫn ảnh kèm caption Figure vào mục #### Prototype của 5 file use case.

**Prompt**

````text
Read AGENTS.md, docs/onboarding/pa3-common.md (Sections 3 and 5), and docs/onboarding/pa3-m3-nguyen-the-phat.md (Sections 4 and 5.2) first.

Task: Complete Jira task AF-66 — generate and embed UI prototype screenshots for all use cases in:
- docs/requirements/use-cases/002-accounts.md (images in docs/requirements/use-cases/prototypes/002/)
- docs/requirements/use-cases/003-requests.md (images in docs/requirements/use-cases/prototypes/003/)
- docs/requirements/use-cases/004-wallet.md (images in docs/requirements/use-cases/prototypes/004/)
- docs/requirements/use-cases/005-proposals.md (images in docs/requirements/use-cases/prototypes/005/)
- docs/requirements/use-cases/007-administration.md (images in docs/requirements/use-cases/prototypes/007/)

Rules:
- For each user-facing use case, capture PNG screenshots (< 1 MB each, named uc-<nnn>-<xx>-<step-or-alt>-<slug>.png) covering the basic flow screens and every alternative flow (A1, A2, ...) that displays a distinct UI state, using the running app and temporary copies of the approved boards in docs/analysis-and-design/ui-design/boards/<Board>.dc.html (keeping existing board CSS, classes, fonts, and colours).
- Ensure error messages, banners, and form states match the exact wording and error codes in each use case's Basic Flow and Alternative Flows.
- For System use cases (such as UC-002-04, UC-003-09, UC-004-01, UC-004-05..10, UC-005-09..11, UC-005-13..14), write "No screen of its own; it runs inside UC-..." referencing the including use case.
- Edit ONLY the "#### Prototype" section of each of the five markdown files, embedding each image with a relative path and a sequential "*Figure N: ...*" caption line. Do not modify any other specification text written by other team members. Do not commit or push.
````

**AI output and portions used**

> AI hỗ trợ tạo các trạng thái giao diện cho từng bước Basic Flow / Alternative Flow từ ứng dụng và các design board tương ứng, lưu 115 ảnh PNG vào docs/requirements/use-cases/prototypes/002/, 003/, 004/, 005/, 007/ và chèn đoạn Markdown nhúng ảnh + chú thích \*Figure N: ...\* (hoặc câu "No screen of its own; it runs inside UC-..." cho các System use case) vào mục #### Prototype trong 5 file đặc tả. Đã dùng toàn bộ phần liên kết ảnh và caption sau khi rà soát.

**Independent work, edits and verification**

> Tự đối chiếu từng ảnh chụp với nội dung từng bước trong Basic Flow và từng nhánh A1, A2, ... trong Alternative Flows của 5 file 002-accounts.md, 003-requests.md, 004-wallet.md, 005-proposals.md, 007-administration.md.
> - Kiểm tra toàn bộ 115 file ảnh PNG đảm bảo kích thước mỗi file \< 1 MB, tên file đúng quy ước chữ thường nối gạch ngang (uc-\<nnn\>-\<xx\>-\<step\>-\<mo-ta\>.png), không chứa thông tin nhạy cảm hay API key thật.
> - Kiểm tra git diff để chắc chắn chỉ sửa mục #### Prototype, không làm thay đổi nội dung đặc tả của M2 và M5.

![M3 entry 3 evidence](../evidence/ai-usage/ai-usage-pa3-m3-03.png)

*Figure 3: AI usage evidence for AF-66, Use-case prototype screenshots.*

### M4  Nguyễn Minh Quân
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

**Entry 1**

**Jira task and work item**

> AF-54 – Chạy Spec Kit cho chức năng 007 Administration (spec, plan, tasks, analyze) trong src/specs/007-administration/

**Access date and time**

> 08/11/2026, 21:56

**Tool, version and platform**

> Claude Code (extension VS Code), model Claude Opus 5.5 , Spec Kit 1.2.2 , Windows 11 Pro

**Purpose of use**

> Sinh bộ đặc tả Spec Kit cho 007 để M1, M2, M3 code song song: user story và yêu cầu chức năng, kế hoạch kỹ thuật bám tài liệu thiết kế, danh sách task chia đúng 4 task Jira AF-55 đến AF-58.

**Prompt**

````text
Trong docs/onboarding/code/007-admin.md (nguyên văn: 6 user story về duyệt builder, khóa user, template, báo vi phạm, xử lý báo cáo, xem giao dịch; quy tắc "mỗi quyết định tiền chỉ áp dụng một lần") → /speckit-plan với Prompt Plan của 007-admin.md. Hãy chạy speckit và cho tôi biết workflow.
````

**AI output and portions used**

> AI sinh 8 file: spec.md (6 user story, 26 yêu cầu chức năng, 8 tiêu chí thành công), plan.md, research.md, data-model.md, contracts/admin-api.md, quickstart.md, tasks.md (49 task), checklists/requirements.md. Khi đối chiếu với code đã merge, AI phát hiện 2 chỗ interface còn thiếu (R1: ProjectSummary chưa có title; R2: BuilderService chưa trả BuilderProfile).

**Independent work, edits and verification**

> Quyết định cách xử lý R1, R2 (tách thành PR Setup riêng, M2 và M3 review). Bạn duyệt để bỏ quy tắc tự thêm. Đối chiếu với openapi.yaml/state-machines.md ra sao, có sửa gì không.

**Evidence**

![M4 entry 1 evidence](../evidence/ai-usage/ai-usage-pa3-m4-01.png)

### M5  Bế Trọng Cường
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

**Entry 1**

**Jira task and work item**

> AF-61 (viết docs/requirements/pa3/Changes.md) và AF-64 (đặc tả use case 004 Wallet, 005 Proposals, 007 Administration theo mẫu PA3)

**Access date and time**

> 10/11/2026, 08:13 – 08:32 và 10:56 – 10:57 (giờ Việt Nam)

**Tool, version and platform**

> OpenCode desktop 2.0.32 (Open Code) trên Windows 11 Home (build 26200); model nemotron-3.5-super-vl-free (đọc ảnh chụp Jira) và deepseek-v4.1-flash-free (provider opencode)

**Purpose of use**

> Nhờ AI đọc ảnh chụp hai ticket Jira AF-61 và AF-64, viết Changes.md và ba file đặc tả use case theo mẫu PA3, rồi tạo branch, commit, push và mở pull request.

**Prompt**

````text
làm giúp tui / có đi cứ mở PR xong chở review để sửa là được / commit lên did / CHECK REVIEW
````

**AI output and portions used**

> AI tạo docs/requirements/pa3/Changes.md (mục 1 Project Plan theo diff PA2 → PA3, mục 2 Vision Document để trống vì AF-59 chưa merge), viết lại 004-wallet.md (10 use case) và 005-proposals.md (14 use case), tạo mới 007-administration.md (5 use case); sau đó tạo 2 branch, commit, push và mở PR #74, #75. Đã dùng cả 4 file và phần tạo PR; giữ nguyên ID use case và bảng Traceability.

**Independent work, edits and verification**

> Tự chụp hai ticket Jira để chốt phạm vi; đọc lại từng basic flow và alternative flow, đối chiếu với openapi.yaml, state-machines.md, data-model.md, modules.md; kiểm tra Changes.md khớp từng dòng với git diff --no-index của project-plan.md và vision-document.md; kiểm tra lại hai PR đã được M1 merge ngày 10/11 và các file đã có trên main.

**Evidence**

> PR #74 https://github.com/nvtoan0201-swe/agentforge/pull/74 (AF-61) và PR #75 https://github.com/nvtoan0201-swe/agentforge/pull/75 (AF-64);

![M5 entry 1 evidence](../evidence/ai-usage/ai-usage-pa3-m5-01.png)

**Entry 2**

**Jira task and work item**

> Feature 003 – Requests (AI-assisted request posting), PR #60; không có mã AF riêng

**Access date and time**

> 03/11/2026, 11:05 – 04/11/2026, 00:18 (giờ Việt Nam)

**Tool, version and platform**

> OpenCode desktop 2.0.32 (Open Code) trên Windows 11 Home (build 26200); model deepseek-v4.1-flash-free (provider opencode)

**Purpose of use**

> Nhờ AI đọc code scaffold và tài liệu thiết kế của feature 003 (Requests) trên GitHub rồi implement module requests backend, migration, ba trang frontend và test.

**Prompt**

````text
xem rep trên github tui làm 003 bạn xem và làm cho tui / tiếp tục suy luận (kèm 1 ảnh chụp)
````

**AI output and portions used**

> AI đọc docs/onboarding/code/003-requests.md, use case 003, openapi.yaml, data-model.md, modules.md, state-machines.md, sequence-diagrams.md rồi viết module requests backend (models, repository, service, router, schemas, prompts, seed), migration 0002\_create\_requests, test backend (api, service, seed) và frontend (NewRequestPage, RequestListPage, RequestDetailPage, api.ts, schemas.ts, router.test.tsx). Đã dùng toàn bộ phần code này.

**Independent work, edits and verification**

> Tự chụp màn hình repo để chốt yêu cầu; đọc lại code theo cấu trúc module 002; chạy py -m compileall cho các file mới để kiểm tra cú pháp; commit a935b7d trên nhánh feat/requests-ai-assisted-posting, merge qua PR #60 ngày 04/11/2026.

**Evidence**

> PR #60 https://github.com/nvtoan0201-swe/agentforge/pull/60;

![M5 entry 2 evidence](../evidence/ai-usage/ai-usage-pa3-m5-02.png)
