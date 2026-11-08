# Onboarding PA3 - M5 - Bế Trọng Cường

Chào Cường, đây là hướng dẫn riêng cho bạn trong Sprint 3 (PA3), 08/11 – 11/11/2026. Quy ước chung của cả nhóm (vị trí file, danh sách use case, mẫu đặc tả, cách làm prototype, quy trình PR) nằm ở [pa3-common.md](pa3-common.md). **Đọc file đó trước.** Đây là tài liệu nội bộ, không nộp.

## 1. Vai trò của bạn

- **Vai trò:** Documentation / QA. Bạn viết `Changes.md`, đặc tả use case cho 004, 005, 007, biên bản họp, AI Usage Report, và là người proofread, xuất PDF cuối cùng.
- Bạn có nhiều task nhất (5), nhưng ba task báo cáo làm rải rác suốt sprint. Phần nặng nhất là **AF-64** (29 use case, trong đó 13 use case System viết ngắn).
- **Proofread mọi PR tài liệu** bằng comment trong PR (lỗi tiếng Anh, thiếu dòng `Performed by`, bảng, Mermaid lỗi).

## 2. Task của bạn

| Jira | Việc | Kết quả | Reviewer | Start | Due |
|---|---|---|---|---|---|
| AF-64 | Đặc tả use case 004, 005, 007 | `docs/requirements/use-cases/004-wallet.md`, `005-proposals.md`, `007-admin.md` | M1 | 08/11 | 10/11 |
| AF-61 | Changes.md | `docs/requirements/pa3/Changes.md` | M1 | 09/11 | 10/11 |
| AF-69 | AI Usage Report Sprint 3 | `docs/management/sprint-3/ai-usage-report.md` | M1 | 08/11 | 11/11 |
| AF-70 | Weekly Report: biên bản Sprint 3 và ảnh Jira | `docs/management/sprint-3/sprint-planning.md`, `scrum-meetings.md`, `sprint-review.md`, `images/` | M1 | 08/11 | 11/11 |
| AF-71 | Proofread và xuất PDF | Thư mục PDF giao cho M1 | M1 | 11/11 | 11/11 |

## 3. AF-64: Đặc tả use case 004, 005, 007

### Đọc trước

- [pa3-common.md](pa3-common.md) mục 3 (UC-004-01 đến UC-005-14, UC-007-01 đến UC-007-05) và mục 4.
- Mẫu: [docs/templates/use-case-specification.md](../templates/use-case-specification.md).
- File hiện có `docs/requirements/use-cases/004-wallet.md`, `005-proposals.md` đang ở dạng bảng: viết lại theo mẫu PA3, **giữ ID**, giữ bảng Traceability. `007-admin.md` là file mới.
- Nguồn: [code/004-wallet.md](code/004-wallet.md), [code/005-proposals.md](code/005-proposals.md), [code/007-admin.md](code/007-admin.md) (user story trong "Prompt Specify" là nguồn chính cho 007); `openapi.yaml` các path `/wallet...`, `/requests/{id}/proposals`, `/proposals/...`, `/projects...`, `/admin/...`; `state-machines.md` mục 4 (project, `DISPUTED`) và mục 8; `modules.md` mục 7 (giao dịch liên module); `sequence-diagrams.md` mục 6 (xử lý báo cáo).
- Code đã merge: `src/backend/app/modules/wallet/`, `proposals/`. 007 chưa có code, dựa vào tài liệu và `src/specs/007-administration/spec.md` sau khi M4 merge.
- Board: `Wallet`, `SendProposal`, `MyProposals`, `CompareProposals`, `MyProjects`, `Project`, `AdminBuilders`, `AdminUsers`, `Report`, `AdminReports`, `AdminTransactions`.

### Làm thế nào

1. Nhánh `docs/AF-64-use-cases-004-005-007`. Làm 005 trước (nhiều use case người dùng nhất), rồi 007, cuối cùng 004 (đa số là System).
2. Mỗi file chạy prompt mẫu 8.1 một lần, rồi đọc lại từng flow.
3. Lưu ý đã chốt trong `pa3-common.md`:
   - UC-005-12 đổi tên thành **Open dispute** (System, included by UC-007-03), để không trùng UC-007-03 Report violation.
   - UC-004-05 đến UC-004-10, UC-005-09 đến UC-005-14 là System. Viết ngắn, ghi rõ "Included by UC-...".
4. Viết kỹ phần tiền: giữ tiền, giải ngân 90/10, hoàn tiền, bấm hai lần chỉ áp dụng một lần, hai admin xử lý cùng lúc. Số liệu lấy từ `data-model.md` và `modules.md`, không tự tính.

### Đạt yêu cầu khi

- 29 use case (004: 10, 005: 14, 007: 5), đúng ID, đủ trường, alternative flow đủ nhánh.
- Mục Prototype để trống, giữ comment (M3 điền ở AF-66).

## 4. AF-61: Changes.md

### Đọc trước

- Đề bài mục A và B: **không có `Changes.md` thì mất điểm cả hai phần.** Một file duy nhất, mỗi tài liệu được sửa là một mục riêng.
- Danh sách thay đổi mà M1 (Project Plan, AF-60) và M2 (Vision Document, AF-59) gửi bạn **trước tối 09/11**.

### Làm thế nào

1. Nhánh `docs/AF-61-changes`. Tạo `docs/requirements/pa3/Changes.md`.
2. Kiểm tra lại danh sách bằng diff thật, đừng chỉ tin danh sách:

   ```bash
   git diff --no-index docs/requirements/pa2/project-plan.md docs/requirements/pa3/project-plan.md
   git diff --no-index docs/requirements/pa2/vision-document.md docs/requirements/pa3/vision-document.md
   ```

3. Chạy prompt mẫu 8.2.
4. Nếu M1 hoặc M2 sửa thêm sau khi bạn viết, cập nhật lại trước khi proofread (AF-71).

### Đạt yêu cầu khi

- Mỗi thay đổi trong diff đều có một dòng: mục nào, đổi gì, vì sao. Không có dòng nào không có trong diff.
- Ghi rõ lý do chung: nhóm sửa mà không chờ feedback của TA, để hoàn thiện yêu cầu của PA3 và cập nhật lịch.

## 5. AF-69: AI Usage Report

- Làm giống PA2: xem `docs/management/sprint-2/ai-usage-report.md` và `docs/requirements/ai-usage-guidelines.pdf` mục 5.
- Mọi thành viên gửi ghi chú dùng AI cho bạn **trước tối 10/11** (đã ghi trong `pa3-common.md` mục 7). Nhắc trong Scrum 1 và Scrum 2.
- Mỗi mục đủ trường: tool, phiên bản, nền tảng; thời gian; prompt; mục đích; phần AI tạo; phần tự làm và cách kiểm tra; ảnh hoặc lịch sử chat. Ảnh lưu ở `docs/management/evidence/ai-usage/ai-usage-pa3-m<n>-<số>.png`.
- **Không đoán** giá trị nào. Thiếu thì hỏi lại người đó.
- Nhánh `docs/AF-69-ai-usage-pa3`, prompt mẫu 8.3.

## 6. AF-70: Weekly Report

- File `docs/management/sprint-3/sprint-planning.md` **đã có** (M1 soạn). Bạn điền phần còn TODO: điểm danh, nền tảng họp, tóm tắt cuộc họp, ảnh Jira.
- Tạo `scrum-meetings.md` (Scrum 1 ngày 09/11, Scrum 2 ngày 10/11) và `sprint-review.md` (11/11) từ mẫu ở `docs/management/templates/`. Xem bản Sprint 2 để làm theo.
- Mỗi buổi chụp board Jira (sprint **Sprint 3 (PA3)**), lưu `docs/management/sprint-3/images/2026-11-<ngày>-jira-board.png`.
- Trạng thái task lấy từ Jira và lịch sử merge trên GitHub, không ghi theo trí nhớ.
- Nhánh `docs/AF-70-sprint-3-reports`, prompt mẫu 8.4. Có thể mở PR sau mỗi buổi họp, không cần đợi cuối sprint.

## 7. AF-71: Proofread và xuất PDF

- Sáng 11/11, khi M1 đã merge bản cuối, proofread lại toàn bộ tài liệu nộp: `docs/requirements/pa3/*.md`, `docs/requirements/use-cases/*.md`, `docs/management/sprint-3/*.md`, `src/specs/007-administration/*.md`.
- Kiểm tra: dòng `Performed by` dưới mọi heading, Mermaid render, ảnh hiện đúng, link không gãy, không còn `TODO:`.
- Xuất PDF từng file như PA2 (AF-44). Mermaid và ảnh phải hiện trong PDF. Giao thư mục PDF cho M1 trước **trưa 11/11**.

## 8. Prompt mẫu

### 8.1 Đặc tả use case (AF-64)

```text
Read AGENTS.md, docs/onboarding/pa3-common.md (Sections 3 and 4) and docs/templates/use-case-specification.md first.

Task: <rewrite docs/requirements/use-cases/004-wallet.md | rewrite 005-proposals.md | create 007-admin.md> in the PA3 format of the template. Keep every existing use-case ID and the Traceability table.
Use cases, with exact IDs, names, actors and relationships: the <004 | 005 | 007> rows of docs/onboarding/pa3-common.md Section 3. UC-005-12 is renamed "Open dispute" and is a System use case included by UC-007-03.

Sources, in priority order (the design documents win when sources disagree):
- the current content of the file itself (004, 005)
- docs/analysis-and-design/api/openapi.yaml: <the /wallet paths | the /requests/{id}/proposals, /proposals and /projects paths | the admin tag and POST /projects/{id}/reports>
- docs/analysis-and-design/state-machines.md (Sections 4 and 8), data-model.md, modules.md (Section 7), sequence-diagrams.md (Section 6), api-conventions.md, auth-and-permissions.md
- docs/onboarding/code/<004-wallet.md | 005-proposals.md | 007-admin.md (the user stories in "Prompt Specify")>
- the merged code in src/backend/app/modules/<wallet | proposals>/ ; for 007, src/specs/007-administration/spec.md if it exists
- the boards <Wallet | SendProposal, MyProposals, CompareProposals, MyProjects, Project | AdminBuilders, AdminUsers, Report, AdminReports, AdminTransactions> in docs/analysis-and-design/ui-design/boards/

Rules:
- English, Markdown. Under every ## heading put "> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường".
- Basic flow: numbered steps alternating actor and system, describing what the user sees. No table or function names in the flow.
- Alternative flows: every branch, not only common ones. For each step ask: invalid input, no permission, wrong project state, insufficient balance, duplicate click, two users acting at the same time. Name them A1, A2, ... with start step and end.
- Money rules (escrow hold, 90/10 release, refund, applied exactly once) and every error code and state must come from the sources. If a detail is missing, write "TODO:".
- System use cases are short and say which use case includes them.
- Leave the Prototype block as the template's HTML comment.
- Do not edit other files. Do not commit or push.

Output: the file, then a list of every TODO and every disagreement between sources.
```

### 8.2 Changes.md (AF-61)

```text
Read AGENTS.md and docs/requirements/pa3-2026-assignment.pdf Sections A and B first.

Task: create docs/requirements/pa3/Changes.md listing every change between the PA2 and PA3 versions of the Project Plan and the Vision Document.
Inputs:
- git diff --no-index docs/requirements/pa2/project-plan.md docs/requirements/pa3/project-plan.md
- git diff --no-index docs/requirements/pa2/vision-document.md docs/requirements/pa3/vision-document.md
- the change lists from M1 and M2: <paste them here>

Structure:
- A short introduction: the team revised both documents without waiting for TA feedback, to complete what PA3 Sections A and B ask and to update the schedule and other information.
- "## 1. Project Plan" and "## 2. Vision Document". In each, a table: Section | Change | Reason. One row per change found in the diff.
Rules:
- Every row must match a real change in the diff; every change in the diff must have a row. Flag any mismatch with the change lists.
- English. Under every ## heading put "> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường".
- Do not edit other files. Do not commit or push.
```

### 8.3 AI Usage Report (AF-69)

```text
Read AGENTS.md, docs/requirements/ai-usage-guidelines.pdf Section 5 and docs/management/sprint-2/ai-usage-report.md first.

Task: write docs/management/sprint-3/ai-usage-report.md for Sprint 3 (PA3), 08/11/2026 - 11/11/2026, in the same structure as the Sprint 2 report.
Input: the AI usage notes the members sent me: <paste them>. Screenshots are in docs/management/evidence/ai-usage/ai-usage-pa3-*.png.
For each use of AI, one entry with: tool name, version and platform; access time; prompts used (as the member wrote them); purpose; content generated by AI; content done independently and how it was checked; screenshot or chat history path.
Rules:
- Never fill a missing value by guessing. Write "TODO: ask M<n>" instead and list all TODOs at the end.
- English. Under every ## heading put "> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường".
- Do not commit or push.
```

### 8.4 Biên bản họp (AF-70)

```text
Read AGENTS.md, the templates in docs/management/templates/ and the Sprint 2 minutes in docs/management/sprint-2/ first.

Task: write docs/management/sprint-3/<scrum-meetings.md | sprint-review.md> for Sprint 3 (PA3), following the template exactly.
Inputs: my meeting notes <paste>, the Jira board screenshot docs/management/sprint-3/images/<file>.png, and the task list in docs/management/sprint-3/sprint-planning.md (AF-54 to AF-72).
Rules:
- Task status comes only from my notes and the screenshot. If something is unclear, write "TODO:".
- English. Under every ## and ### heading put "> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường".
- Embed the screenshot with a caption line "*Figure N: ...*".
- Do not commit or push.
```

## 9. Checklist riêng

- [ ] 004, 005, 007 đủ 29 use case, giữ ID, UC-005-12 đã đổi tên.
- [ ] `Changes.md` khớp diff thật của cả hai tài liệu.
- [ ] Đã nhận ghi chú AI của đủ 5 người; không có giá trị đoán.
- [ ] Đủ ba biên bản và ảnh Jira của mỗi buổi.
- [ ] PDF giao M1 trước trưa 11/11.
- [ ] Checklist chung ở [pa3-common.md](pa3-common.md) mục 8.
