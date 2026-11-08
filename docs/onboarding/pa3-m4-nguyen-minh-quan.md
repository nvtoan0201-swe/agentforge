# Onboarding PA3 - M4 - Nguyễn Minh Quân

Chào Quân, đây là hướng dẫn riêng cho bạn trong Sprint 3 (PA3), 08/11 – 11/11/2026. Quy ước chung của cả nhóm (vị trí file, danh sách use case, mẫu đặc tả, cách làm prototype, quy trình PR) nằm ở [pa3-common.md](pa3-common.md). **Đọc file đó trước.** Đây là tài liệu nội bộ, không nộp.

## 1. Vai trò của bạn

- **Vai trò:** AI / Technical. Bạn chạy Spec Kit cho 007 (cả nhóm code theo kết quả của bạn) và viết phần use case cho ba nhóm AI và agent: 006, 008, 009.
- **Bạn là người mở đường:** AF-54 phải merge **trước trưa 09/11**. M1, M2, M3 cần `tasks.md` để code 007.

## 2. Task của bạn

| Jira | Việc | Kết quả | Reviewer | Start | Due |
|---|---|---|---|---|---|
| AF-54 | Spec Kit cho 007 | `src/specs/007-administration/` (spec, plan, tasks) | M1 | 08/11 | **09/11 trưa** |
| AF-65 | Đặc tả use case 006, 008, 009 | `docs/requirements/use-cases/006-agents.md`, `008-testchat.md`, `009-delivery.md` | M1 | 09/11 | 10/11 |
| AF-67 | Prototype cho use case 006, 008, 009 | Ảnh trong `docs/requirements/use-cases/prototypes/006/`, `008/`, `009/` | M1 | 10/11 | 11/11 |

## 3. AF-54: Spec Kit cho 007 Administration

### Đọc trước

1. [spec-kit.md](spec-kit.md): cách gọi lệnh Spec Kit trong agent bạn dùng.
2. [code/007-admin.md](code/007-admin.md): **toàn bộ**. Prompt Specify và Prompt Plan đã viết sẵn ở đó, bạn dùng nguyên văn.
3. `src/.specify/memory/constitution.md`: nguyên tắc I–X.
4. `docs/analysis-and-design/ui-design/README.md` mục 2 và 5: các trang admin phải làm theo board `AdminBuilders`, `AdminUsers`, `AdminReports`, `AdminTemplates`, `AdminTransactions`, `Report`.

### Làm thế nào

1. Tạo nhánh `docs/AF-54-speckit-007`, mở Claude Code **ở thư mục `src/`**.
2. Chạy `/speckit-specify` với **Prompt Specify** trong `code/007-admin.md`. Kiểm tra `specs/007-administration/spec.md` có đủ 6 user story và quy tắc "mỗi quyết định tiền chỉ áp dụng một lần".
3. Nếu agent hỏi `[NEEDS CLARIFICATION]`, chạy `/speckit-clarify`. Câu trả lời lấy từ tài liệu thiết kế. Không chắc thì hỏi M1, đừng đoán.
4. Chạy `/speckit-plan` với **Prompt Plan** trong `code/007-admin.md`, **thêm** đoạn trong prompt mẫu 3.1 bên dưới để frontend theo board.
5. Chạy `/speckit-tasks` với prompt mẫu 3.2. Mục đích là chia `tasks.md` thành bốn nhóm khớp bốn task Jira, để bốn người làm song song không đụng nhau.
6. Chạy `/speckit-analyze`. Sửa mọi lỗi mức CRITICAL và HIGH.
7. Commit cả thư mục `src/specs/007-administration/`, mở PR, báo nhóm chat ngay khi M1 merge.

**Không chạy `/speckit-implement`** trong task này. Mỗi người tự implement phần của mình.

### Đạt yêu cầu khi

- `spec.md`, `plan.md`, `tasks.md` (và `research.md`, `data-model.md`, `contracts/`, `quickstart.md` nếu Spec Kit sinh ra) nằm trong `src/specs/007-administration/`.
- Plan không mâu thuẫn tài liệu thiết kế: 10 endpoint đúng `openapi.yaml`, chỉ một bảng mới `violation_reports`, `admin` không đọc bảng của module khác.
- `tasks.md` có đúng bốn nhóm theo bốn task Jira, mỗi task có đường dẫn file cụ thể.

## 4. AF-65: Đặc tả use case 006, 008, 009

### Đọc trước

- [pa3-common.md](pa3-common.md) mục 3 (ID UC-006-01 đến UC-009-09) và mục 4 (mẫu).
- Mẫu: [docs/templates/use-case-specification.md](../templates/use-case-specification.md). Ví dụ cách viết basic và alternative flow: xem file của M2 hoặc M5 khi họ mở PR.
- **006:** [code/006-agents.md](code/006-agents.md); `docs/analysis-and-design/state-machines.md` (agent version); `openapi.yaml` các path `/templates`, `/projects/{id}/agent...`, `/projects/{id}/documents...`, `/skills...`. Code thật ở `src/backend/app/modules/agents/` và `src/frontend/src/modules/agents/`.
- **008:** [code/008-testchat.md](code/008-testchat.md); `openapi.yaml` các path `/projects/{id}/chat/...`, `/approve`, `/request-changes`, `/notes`; `state-machines.md` mục project (`SUBMITTED`, `REVISION_REQUESTED`, `APPROVED`).
- **009:** chưa có file hướng dẫn code. Dùng `docs/analysis-and-design/modules.md` mục 3 (dòng `delivery`), mục 7 (Answer a hosted message), `openapi.yaml` các path `/projects/{id}/deployment...`, `/projects/{id}/package`, `/reviews`, `/public/agents/...`, `data-model.md` (bảng `deployments`, `visitor_conversations`, `visitor_messages`, `reviews`), và Vision Document mục 5.6.
- Board: `Editor`, `Documents`, `SkillLibrary`, `AdminTemplates`, `TestChat`, `Delivery`, `PublicChat`, `BuilderPublic`.

### Làm thế nào

1. Nhánh `docs/AF-65-use-cases-006-008-009`. Tạo ba file mới theo mẫu.
2. Mỗi file chạy prompt mẫu 4.1 một lần (đổi số nhóm và danh sách nguồn).
3. Với 008-01 (test chat RAG) và 009-06 (khách chat với agent host), viết kỹ phần AI: chọn skill, tìm tài liệu, không tìm thấy thì trả lời thế nào, handoff, API action ở chế độ mock và live, lỗi AI Provider, hết lượt chat, hết tiền trong ví. Đây là hai tính năng AI của đồ án, giảng viên sẽ đọc kỹ.
4. Đối chiếu từng mã lỗi với `openapi.yaml`. Không có trong contract thì không viết.

### Đạt yêu cầu khi

- Đủ 23 use case (006: 10, 008: 4, 009: 9), đúng ID và tên trong `pa3-common.md` mục 3.
- Mỗi use case đủ các trường, alternative flow đủ nhánh lỗi, có Relationships khớp bảng mục 3.
- Mục Prototype để trống, giữ comment (bạn điền ở AF-67).

## 5. AF-67: Prototype cho 006, 008, 009

Đọc [pa3-common.md](pa3-common.md) mục 5 trước.

- **006** đã code xong: chạy app (lệnh ở [code/README.md](code/README.md), mục Lệnh hay dùng), đăng nhập `builder1@agentforge.test`, vào project đang làm, chụp từng bước. Trạng thái lỗi (JSON sai, tài liệu quá lớn, quá 20 tài liệu) tạo bằng cách làm sai thật trên app.
- **008, 009** chưa có code: dùng board `TestChat`, `Delivery`, `PublicChat`. Trạng thái không có trên board (hết lượt chat, agent đang tạm dừng, ví hết tiền, AI lỗi) thì copy board ra thư mục tạm **ngoài repo**, sửa chữ hoặc thêm khối thông báo bằng class có sẵn của board, rồi chụp.
- Nhánh `docs/AF-67-prototypes-006-008-009`, lấy `main` mới nhất (đã có đặc tả của bạn), thêm ảnh và điền mục Prototype trong ba file.
- **Đạt yêu cầu khi:** mọi use case có màn hình đều có ảnh cho basic flow và từng alternative flow có màn hình khác; use case System có câu "No screen of its own...".

## 6. Prompt mẫu

### 3.1 Thêm vào Prompt Plan (AF-54)

```text
Additional constraints for the frontend:
- Every admin page and the report page must match its approved design board exactly:
  docs/analysis-and-design/ui-design/boards/AdminBuilders, AdminUsers, AdminReports, AdminTemplates, AdminTransactions and Report (.dc.html),
  previews in docs/analysis-and-design/ui-design/previews/. Follow docs/analysis-and-design/ui-design/README.md Sections 3 to 6.
- Reuse src/frontend/src/shared/ui (screen.tsx, page.tsx, mascot.tsx) and src/styles/board.css. One page stylesheet per board next to the page, scoped as .af .pg-<board>.
- The placeholder pages already exist in src/frontend/src/modules/admin/pages/. Replace them; do not create new routes.
```

### 3.2 Prompt cho /speckit-tasks (AF-54)

```text
SPECIFY_FEATURE_DIRECTORY=specs/007-administration

Generate tasks.md for this plan. Four people implement it in parallel, so group the tasks into exactly these four phases after any shared setup, and put the Jira key in each phase title:
1. "AF-55 Backend: violation_reports and user/builder admin" - migration "admin: create violation_reports", GET /admin/builders, POST approve/reject, GET /admin/users, POST block/unblock, with their tests (guide sections 7.1 and 7.2).
2. "AF-56 Backend: reports and transactions" - POST /projects/{id}/reports, GET /admin/reports, POST /admin/reports/{id}/resolve, GET /admin/transactions, with their tests, including the concurrency and double-resolve tests (guide section 7.3).
3. "AF-57 Frontend: builders, users, transactions" - /admin/builders, /admin/users, /admin/transactions built from their boards, with tests (guide section 7.4).
4. "AF-58 Frontend: reports, report form, templates" - /admin/reports, /projects/:id/report, /admin/templates built from their boards, with tests (guide section 7.5).
Each task names the exact file it touches. A task must not touch a file owned by another phase, except the admin router registration, which belongs to phase 1.
Mark tasks that can run in parallel with [P].
```

### 4.1 Đặc tả use case (AF-65)

```text
Read AGENTS.md, docs/onboarding/pa3-common.md (Sections 3 and 4) and docs/templates/use-case-specification.md first.

Task: write docs/requirements/use-cases/<006-agents | 008-testchat | 009-delivery>.md following the template exactly.
Use cases to write, with these exact IDs, names, actors and relationships: the <006 | 008 | 009> rows of the table in docs/onboarding/pa3-common.md Section 3. Do not add, remove or renumber use cases.

Sources, in priority order (the design documents win when sources disagree):
- docs/analysis-and-design/api/openapi.yaml: <list the paths for this group>
- docs/analysis-and-design/state-machines.md, data-model.md, modules.md, api-conventions.md, auth-and-permissions.md
- <docs/onboarding/code/006-agents.md | 008-testchat.md | (009 has no guide)>
- the merged code in src/backend/app/modules/<agents | testchat | delivery>/ and src/frontend/src/modules/<...>/ (only for 006)
- the design boards <Editor, Documents, SkillLibrary, AdminTemplates | TestChat | Delivery, PublicChat, BuilderPublic> in docs/analysis-and-design/ui-design/boards/
- docs/requirements/pa2/vision-document.md Sections 5.3, 5.4, 5.6, 5.10

Rules:
- English, Markdown. Directly under every ## heading put "> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân".
- Basic flow: numbered steps that alternate between the actor and the system, written as what the user sees and does. No table names or Python function names in the flow.
- Alternative flows: list every branch, not only common ones. For each basic-flow step ask: invalid input, missing permission, wrong project state, limit reached, AI provider or network failure, duplicate click. Name them A1, A2, ... with the step where they start and where they end.
- Every error code, state name and limit must exist in the sources. If a detail is missing, write "TODO:" instead of guessing.
- System use cases (actor "System") are short and say which use case includes them.
- Leave the Prototype block as the template's HTML comment.
- Keep a Traceability table at the end.
- Do not edit any other file. Do not commit or push.

Output: the file, then a list of every TODO and every place where the sources disagreed.
```

### 5.1 Sửa board thành trạng thái khác (AF-67)

```text
I copied docs/analysis-and-design/ui-design/boards/<Board>.dc.html to /tmp/proto/<Board>-<state>.html.
Edit only that copy so it shows this state: <for example "the test chat limit is reached: the input is disabled and an info message says the client has used all test messages for this version">.
Use only classes and components that already exist in the board's own CSS. Do not add new colours, fonts or layout. Change the text to match the use case UC-<NNN-XX> alternative flow <A?> in docs/requirements/use-cases/<file>.md.
```

## 7. Checklist riêng

- [ ] AF-54 đã merge trước khi M1, M2, M3 bắt đầu code; đã báo nhóm chat.
- [ ] `tasks.md` chia đúng bốn nhóm AF-55 đến AF-58.
- [ ] Ba file use case đủ 23 use case, đúng ID.
- [ ] Ảnh prototype đúng tên, dưới 1 MB, có caption.
- [ ] Checklist chung ở [pa3-common.md](pa3-common.md) mục 8.
