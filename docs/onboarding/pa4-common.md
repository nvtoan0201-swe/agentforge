# PA4 - Quy ước chung cho cả nhóm

File này gom những điều **mọi người** cần thống nhất trong Sprint 4 (PA4): chia việc, lịch, file nằm ở đâu, cách chạy Spec Kit song song, cách viết tài liệu kiến trúc. Hướng dẫn riêng của từng người link về đây. Đây là tài liệu nội bộ, không nộp.

- Đề bài: `docs/requirements/pa4-2026-assignment.pdf` (mục A đến F, 90 điểm).
- Jira: https://nvtoan0201-1791614271458.atlassian.net, sprint **Sprint 4 (PA4)**, task **AF-74 đến AF-91**.
- Hướng dẫn code: [code/008-testchat.md](code/008-testchat.md), [code/009-delivery.md](code/009-delivery.md), quy trình chung ở [code/README.md](code/README.md), Spec Kit ở [spec-kit.md](spec-kit.md).

## 1. Đề bài cần gì và ai làm

| Mục | Nội dung | Điểm | Jira | Người làm |
|---|---|---|---|---|
| A | Sửa use-case spec theo feedback PA3 của TA và cho khớp code; **bắt buộc `Changes.md`**, thiếu là 0 điểm | 5 | AF-85, AF-86 | M4, M5 |
| B | Tech stack + C4 Level 1 (System Context) có giải thích | 20 | AF-82 | M5 |
| C | C4 Level 2 (Container) + Level 3 (Component) cho **cả backend và frontend**, mô tả từng container và component | 25 | AF-83 | M2 |
| D | Deployment diagram, mô tả từng node | 5 | AF-84 | M2 |
| E | 2 nhóm chức năng bằng Spec Kit, end-to-end: **008 Test Chat & Approval**, **009 Delivery & Reviews**; nộp video, source, artifact Spec Kit và test sinh ra | 30 | AF-74 đến AF-81, AF-87 | M1, M2, M3, M4 |
| F | AI Usage Report + Weekly Report (Planning, Scrum, Review, ảnh Jira) | 5 | AF-88, AF-89 | M5 |
| Nộp | Proofread, PDF, git log, zip `PA4-Group10.zip` | | AF-90, AF-91 | M5, M1 |

**Cảnh báo của đề:** sơ đồ kiến trúc (C, D) **phải khớp code lúc nộp**, lệch là bị trừ điểm. Vì vậy C và D chốt sau khi code freeze.

Phần A: TA **chưa gửi** feedback PA3 (24/11). Vẫn phải làm `Changes.md`: ghi những thay đổi để use case 008, 009 khớp code (AF-85), cộng feedback của TA nếu kịp đến.

## 2. Bảng task

| Jira | Việc | Người | Reviewer | Start | Due |
|---|---|---|---|---|---|
| AF-74 | Spec Kit 008 (spec, plan, tasks) | M1 | M2 | 24/11 | **24/11 tối** |
| AF-75 | Spec Kit 009 (spec, plan, tasks) | M4 | M1 | 24/11 | **24/11 tối** |
| AF-76 | 008 backend | M1 | M2 | 25/11 | 25/11 |
| AF-77 | 008 frontend `/projects/:id/chat` | M3 | M1 | 25/11 | 25/11 |
| AF-78 | 009 quản lý hosted agent, review, trang Delivery (BE + FE) | M2 | M1 | 25/11 | 25/11 |
| AF-79 | 009 chat công khai, action thật, trừ tiền, hạn mức, token | M4 | M1 | 25/11 | 25/11 |
| AF-80 | 009 trang `/a/:publicKey` và `widget.js` | M3 | M1 | 25/11 | **26/11 trưa** |
| AF-81 | 009 tải gói zip | M1 | M2 | 25/11 | **26/11 trưa** |
| AF-82 | Tech stack + C4 Level 1, tạo khung file kiến trúc | M5 | M1 | 24/11 | 25/11 |
| AF-83 | C4 Level 2 + Level 3 (backend, frontend) | M2 | M1 | 25/11 | 26/11 |
| AF-84 | Deployment diagram | M2 | M1 | 26/11 | 26/11 |
| AF-85 | Cập nhật use case 008, 009 cho khớp code | M4 | M1 | 26/11 | 26/11 |
| AF-86 | `Changes.md` + feedback TA | M5 | M1 | 26/11 | 26/11 |
| AF-87 | Video demo 008, 009 | M1 | M2 | 26/11 | 26/11 |
| AF-88 | AI Usage Report | M5 | M1 | 24/11 | 26/11 |
| AF-89 | Weekly Report (biên bản, ảnh Jira) | M5 | M1 | 24/11 | 26/11 |
| AF-90 | Proofread, xuất PDF | M5 | M1 | 26/11 | 26/11 |
| AF-91 | Git log, đóng gói, nộp | M1 | M2 | 26/11 | 26/11 |

## 3. Lịch và thứ tự phụ thuộc

Sprint chạy **24/11 – 26/11/2026** (thứ Ba đến thứ Năm), nộp **tối 26/11**. Chỉ có 3 ngày nên ai xong phần nào mở PR ngay, không gom cuối ngày.

| Mốc | Phải merge xong | Ai đang chờ |
|---|---|---|
| 24/11 tối | AF-74, AF-75 (Spec Kit 008, 009); khung file `software-architecture.md` của AF-82 | Mọi người code theo `tasks.md`; M2 viết vào khung |
| 25/11 trưa | PR đầu của AF-78: migration và model `delivery`, handler `ProjectApproved` | AF-79, AF-81 dựa vào bảng `deployments` |
| 25/11 tối | AF-76, AF-77, AF-78, AF-79, AF-82. **Mọi người gửi ghi chú dùng AI cho M5** | M2 vẽ L2/L3 theo code; M1 thử luồng demo |
| **26/11 12:00 - code freeze** | AF-80, AF-81. Sau giờ này chỉ merge sửa lỗi | M1 quay video; M2 chốt C, D; M4 chụp app thật |
| 26/11 17:00 | AF-83, AF-84, AF-85, AF-86, AF-87 | M5 proofread, xuất PDF |
| 26/11 tối | AF-88, AF-89, AF-90, rồi AF-91 nộp bài | |

Họp: **Sprint Planning 24/11**, **Scrum 1 sáng 25/11**, **Scrum 2 sáng 26/11**, **Sprint Review tối 26/11**. Mỗi buổi chụp board Jira (M5).

## 4. File nằm ở đâu

| Nội dung | File | Người làm |
|---|---|---|
| Spec Kit 008 | `src/specs/008-test-chat-approval/` | M1 |
| Spec Kit 009 | `src/specs/009-delivery-reviews/` | M4 |
| Code 008 | `src/backend/app/modules/testchat/`, `src/frontend/src/modules/testchat/` và test của chúng | M1, M3 |
| Code 009 | `src/backend/app/modules/delivery/`, `src/frontend/src/modules/delivery/`, `src/frontend/src/widget/` và test | M1, M2, M3, M4 |
| Tài liệu kiến trúc PA4 | `docs/analysis-and-design/software-architecture.md` (một file, mỗi người một mục) | M5 (mục 1, 2), M2 (mục 3 đến 6) |
| Use case 008, 009 | `docs/requirements/use-cases/008-testchat.md`, `009-delivery.md` | M4 |
| Changes.md | `docs/requirements/pa4/Changes.md` | M5 |
| Biên bản, báo cáo | `docs/management/sprint-4/` (ảnh Jira ở `images/`) | M5 |
| Ảnh dùng AI | `docs/management/evidence/ai-usage/ai-usage-pa4-m<n>-<số>.png` | Mọi người |

`architecture.md` là tài liệu thiết kế gốc, **không** phải bài nộp mục B–D. Bài nộp là `software-architecture.md`, được phép link sang `architecture.md` để xem ADR và chi tiết.

## 5. Spec Kit cho hai feature song song

- Mỗi feature một thư mục, một nhánh. Luôn đặt `SPECIFY_FEATURE_DIRECTORY=specs/<thư-mục>` ở đầu prompt để Spec Kit không ghi nhầm thư mục.
- Chạy theo thứ tự: `/speckit-specify` → `/speckit-clarify` (nếu có `[NEEDS CLARIFICATION]`) → `/speckit-plan` → `/speckit-tasks` → `/speckit-analyze`. Sửa mọi lỗi CRITICAL và HIGH.
- `tasks.md` chia thành **các phase có mã Jira trong tiêu đề**, mỗi phase của đúng một người (prompt mẫu trong file của M1 và M4). Task không được sửa file thuộc phase khác.
- **Không chạy `/speckit-implement` cho cả feature.** Mỗi người implement phase của mình, ví dụ: `/speckit-implement Only the phase "AF-77 ..." in specs/008-test-chat-approval/tasks.md`. Xong task nào thì tick `[X]` task đó trong `tasks.md` cùng PR.
- **Test do Spec Kit sinh ra phải nộp** (đề bài mục E). Giữ test trong `backend/tests/modules/<module>/` và `frontend/src/modules/<module>/`. Chưa cần tinh chỉnh (PA5 làm), nhưng phải pass. Test fail thì sửa code hoặc báo M1, không xóa test.
- Muốn đổi `spec.md` hay `plan.md` sau khi đã merge: mở PR nhỏ, báo người viết Spec Kit của feature đó.

## 6. Tài liệu kiến trúc (B, C, D)

Một file `docs/analysis-and-design/software-architecture.md`, khung do M5 tạo tối 24/11:

| Mục | Nội dung | Người |
|---|---|---|
| 1. Tech Stack | Bảng theo lớp: frontend, backend, database, AI, auth, storage, hạ tầng, công cụ; mỗi dòng có phiên bản và lý do | M5 |
| 2. System Context (C4 L1) | Sơ đồ + giải thích từng actor và hệ thống ngoài | M5 |
| 3. Container (C4 L2) | Sơ đồ + mô tả từng container: trách nhiệm, công nghệ, giao tiếp | M2 |
| 4. Component - Backend (C4 L3) | Sơ đồ + mô tả từng component | M2 |
| 5. Component - Frontend (C4 L3) | Sơ đồ + mô tả từng component | M2 |
| 6. Deployment | Sơ đồ + mô tả từng node | M2 |

Quy ước vẽ:

- Mermaid `flowchart`, **không** dùng cú pháp `C4Context` thử nghiệm. Mỗi node ghi theo kiểu C4: `["<b>Tên</b><br/>[Loại: công nghệ]<br/>Mô tả ngắn"]`, ví dụ `API["<b>API Application</b><br/>[Container: Python 3.12, FastAPI]<br/>REST API /api/v1, business modules"]`.
- Mỗi mũi tên có nhãn: làm gì + giao thức, ví dụ `-->|"Reads and writes<br/>[SQL over TCP 5432]"|`.
- Người dùng: `(["..."])`; hệ thống ngoài: dùng `classDef external` màu xám; ranh giới hệ thống: `subgraph`.
- Mỗi sơ đồ có caption `*Figure N: ...*` và một bảng mô tả bên dưới.
- **Tên trong sơ đồ phải là tên thật trong code**: tên thư mục module, tên file, tên service. Ai đọc sơ đồ rồi mở `src/` phải tìm thấy.

## 7. Dòng Performed by và reviewer

Giống PA3 ([pa3-common.md](pa3-common.md) mục 6). Dưới mọi heading `##`, `###` của tài liệu nộp:

```markdown
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường
```

Reviewer là M1; phần M1 làm thì reviewer là M2. Sửa phần người khác thì thêm tên vào `Edited by`.

## 8. Quy trình một task

1. Kéo task Jira sang **In Progress**.
2. Lấy code mới nhất, tạo nhánh: `git switch main && git pull && git switch -c <type>/AF-<id>-<mo-ta-ngan>`.
3. Mở Claude Code (hoặc AI bạn dùng) ở `src/` cho code và Spec Kit, ở thư mục gốc repo cho tài liệu. Dán prompt mẫu trong file của bạn.
4. **Đọc lại kết quả AI.** Chạy được, test pass rồi mới mở PR.
5. Commit có mã Jira: `feat: add hosted agent settings endpoint (AF-78)`.
6. Mở PR vào `main`, gán reviewer theo bảng mục 2, kéo task sang **In Review**.
7. Sửa theo comment, M1 merge, kéo task sang **Done**.

**Ghi lại việc dùng AI ngay khi dùng** (tool, model, giờ, prompt, mục đích, phần AI làm, phần bạn tự sửa, ảnh chụp) và gửi M5 **trước tối 25/11** (phần làm ngày 26/11 gửi trước 17:00 26/11).

## 9. Checklist chung trước khi mở PR

- [ ] Nhánh đúng `<type>/AF-<id>-...`, commit có `(AF-<id>)`.
- [ ] Code: `uv run ruff check . && uv run ruff format --check . && uv run mypy app && uv run pytest` (backend), `npm run lint && npm test` (frontend) pass; dán kết quả vào PR. UI kèm ảnh chụp.
- [ ] Chỉ sửa file thuộc phase của mình trong `tasks.md`; đã tick các task đã làm.
- [ ] Màn hình khớp board (`docs/analysis-and-design/ui-design/README.md`).
- [ ] Tài liệu: tiếng Anh, Markdown, dòng `Performed by` dưới mọi heading, Mermaid hiển thị đúng trên GitHub.
- [ ] Không có secret, API key, `.env`, dữ liệu cá nhân trong code, ảnh, video.
- [ ] Đã gửi ghi chú dùng AI cho M5.
