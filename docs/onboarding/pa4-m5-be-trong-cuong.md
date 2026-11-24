# Onboarding PA4 - M5 - Bế Trọng Cường

Chào Cường, đây là hướng dẫn riêng cho bạn trong Sprint 4 (PA4), 24/11 – 26/11/2026. Quy ước chung (chia việc, lịch, file, quy ước vẽ sơ đồ) nằm ở [pa4-common.md](pa4-common.md). **Đọc file đó trước.** Đây là tài liệu nội bộ, không nộp.

## 1. Vai trò của bạn

- **Vai trò:** Documentation / QA. Bạn mở phần kiến trúc (tech stack, C4 Level 1, khung file cho cả nhóm), viết `Changes.md`, biên bản họp, AI Usage Report, và là người proofread, xuất PDF cuối cùng.
- **Khung file kiến trúc phải merge tối 24/11** để M2 viết vào mục 3 đến 6.

## 2. Task của bạn

| Jira | Việc | Kết quả | Reviewer | Start | Due |
|---|---|---|---|---|---|
| AF-82 | Tech stack + C4 Level 1, khung file | `docs/analysis-and-design/software-architecture.md` mục 1, 2 | M1 | 24/11 | 25/11 |
| AF-86 | `Changes.md` + feedback TA | `docs/requirements/pa4/Changes.md` | M1 | 26/11 | 26/11 |
| AF-88 | AI Usage Report | `docs/management/sprint-4/ai-usage-report.md` | M1 | 24/11 | 26/11 |
| AF-89 | Biên bản Sprint 4 + ảnh Jira | `docs/management/sprint-4/` | M1 | 24/11 | 26/11 |
| AF-90 | Proofread, xuất PDF | Thư mục PDF giao M1 | M1 | 26/11 | 26/11 |

## 3. AF-82: Tech stack và C4 Level 1 (20 điểm)

### Đọc trước

- Đề bài mục B. [pa4-common.md](pa4-common.md) mục 6 (quy ước vẽ).
- `docs/analysis-and-design/architecture.md` mục 2 (sơ đồ System Context cũ), 4 (tech stack), 5.3, ADR-002 đến ADR-011.
- Phiên bản thật: `src/backend/pyproject.toml`, `src/frontend/package.json`, `src/docker-compose.yml`.

### Làm thế nào

1. **Tối 24/11 - PR khung:** nhánh `docs/AF-82-architecture-context`. Tạo `docs/analysis-and-design/software-architecture.md` với tiêu đề, đoạn giới thiệu và **đủ 6 mục** của [pa4-common.md](pa4-common.md) mục 6. Mục 1, 2 dòng Performed by ghi tên bạn; mục 3 đến 6 ghi `M2 - Dương Văn Phước`, nội dung tạm là `TODO: AF-83` / `TODO: AF-84`. Mở PR, nhắn M1 merge ngay.
2. **25/11 - PR nội dung:** nhánh mới từ `main`, chạy prompt 8.1.
   - **Mục 1 Tech Stack:** bảng theo lớp: Frontend, Backend, Database, AI (model chat, embedding), Authentication (PyJWT access token + refresh cookie, mật khẩu băm bằng argon2), File storage, Outbound HTTP, Hosting (AWS CloudFront, EC2, S3, SSM), Công cụ (Docker Compose, uv, npm, Spec Kit, GitHub, Jira). Mỗi dòng: công nghệ, phiên bản (lấy trong file cấu hình), dùng để làm gì, vì sao chọn (link ADR).
   - **Mục 2 System Context:** sơ đồ một hộp **AgentForge**; người: Client, Builder, Administrator, Visitor (khách của client); hệ thống ngoài: AI provider của nền tảng (OpenCode Go, DeepSeek), AI provider riêng của builder (preview, ADR-011), business API mà builder cấu hình (action LIVE), website của client (nơi gắn widget), agent tự chạy trên máy client (gói zip, nét đứt). Mỗi mũi tên ghi việc + giao thức. Dưới sơ đồ: một đoạn tổng quan, rồi bảng mỗi actor/hệ thống một dòng.
3. Đối chiếu với code: không có gửi email, không có cổng thanh toán thật (ví ảo), nên **không** vẽ hai hệ thống đó.

### Đạt yêu cầu khi

- Phiên bản trong bảng khớp file cấu hình.
- Sơ đồ L1 chỉ có một hộp hệ thống, đủ người và hệ thống ngoài, mũi tên có nhãn, có caption và giải thích.

## 4. AF-86: Changes.md

- TA **chưa gửi** feedback PA3 (24/11). Hỏi M1 sáng 26/11; nếu có thì sửa theo feedback (hỏi M1 chia ai sửa file nào).
- Nhánh `docs/AF-86-pa4-changes`. Tạo `docs/requirements/pa4/Changes.md`, **một file** cho cả bài nộp, mỗi tài liệu được sửa một mục: `008-testchat.md`, `009-delivery.md` (từ danh sách của M4, AF-85), các file use case khác nếu sửa theo feedback, `architecture.md` mục 5.3 (bảng so giá của M4), `data-model.md` (hai cột token).
- Mỗi mục một bảng: Section | Change | Reason. Mỗi dòng phải khớp `git diff` thật giữa bản PA3 và bản hiện tại (prompt 8.2).
- **Thiếu `Changes.md` thì mục A được 0 điểm.** Merge trước 17:00 26/11.

## 5. AF-89: Biên bản Sprint 4

- `docs/management/sprint-4/sprint-planning.md` **đã có bản nháp** (M1 soạn). Bạn điền phần TODO: điểm danh, giờ họp, nền tảng, ảnh.
- Tạo `scrum-meetings.md` (Scrum 1 sáng 25/11, Scrum 2 sáng 26/11) và `sprint-review.md` (tối 26/11) theo mẫu `docs/management/templates/` và bản Sprint 3.
- Mỗi buổi chụp board Jira sprint **Sprint 4 (PA4)**, lưu `docs/management/sprint-4/images/2026-11-<ngày>-jira-board.png`. Đề bài yêu cầu ảnh Jira **thể hiện người được giao và tiến độ**.
- Trạng thái lấy từ Jira và lịch sử merge GitHub, không ghi theo trí nhớ. Prompt 8.4. Mở PR sau mỗi buổi họp.

## 6. AF-88: AI Usage Report

- Nhắc cả nhóm gửi ghi chú dùng AI **trước tối 25/11** (phần làm 26/11 gửi trước 17:00 26/11). Ảnh ở `docs/management/evidence/ai-usage/ai-usage-pa4-m<n>-<số>.png`.
- Làm giống Sprint 3: `docs/management/sprint-3/ai-usage-report.md`, `docs/requirements/ai-usage-guidelines.pdf` mục 5. Prompt 8.3.
- Ghi cả việc dùng Spec Kit (lệnh nào, ai chạy) vì đó là dùng AI.

## 7. AF-90: Proofread và xuất PDF

- Chiều 26/11, sau khi M1 merge bản cuối. Tài liệu nộp: `docs/analysis-and-design/software-architecture.md`, `docs/requirements/pa4/Changes.md`, `docs/requirements/use-cases/008-testchat.md`, `009-delivery.md` (và file use case khác nếu sửa), `docs/management/sprint-4/*.md`, `src/specs/008-*/*.md`, `src/specs/009-*/*.md`.
- Kiểm tra: dòng `Performed by` dưới mọi heading, Mermaid render (đặc biệt các sơ đồ C4 dài), ảnh hiện, link không gãy, không còn `TODO:`.
- Xuất PDF như PA3 (AF-71). Giao thư mục PDF cho M1 trước **20:00 26/11**.

## 8. Prompt mẫu

### 8.1 Tech stack và System Context (AF-82)

```text
Read AGENTS.md and docs/onboarding/pa4-common.md Section 6 first.

Task: write Sections 1 and 2 of docs/analysis-and-design/software-architecture.md (keep the skeleton, headings and Performed by lines; mine is "> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường").
- Section 1 Tech Stack: a table by layer (frontend, backend, database, AI chat model, embeddings, authentication, file storage, outbound HTTP, hosting, development tools). Columns: technology, version, used for, why (link the ADR in architecture.md Section 7). Take versions from src/backend/pyproject.toml, src/frontend/package.json and src/docker-compose.yml.
- Section 2 System Context: a C4 Level 1 diagram in a Mermaid flowchart with C4-style labels (not the experimental C4 syntax): one box for AgentForge; people Client, Builder, Administrator and Visitor; external systems: the platform AI provider, the builder's own AI provider, the business APIs configured by builders, the client's website that embeds the widget, and the self-hosted agent package (dashed). Label every arrow with what it does and the protocol. Then an overview paragraph and a table: element, type (person or external system), description, interaction with AgentForge.

Sources: docs/analysis-and-design/architecture.md Sections 2, 4, 5 and 7, docs/requirements/pa3/vision-document.md, and the code in src/ (the code wins).
Rules: only elements that exist in the code (there is no email service and no real payment gateway). English, short sentences. Caption "*Figure N: ...*" under each diagram. Do not edit other files. Do not commit or push.
```

### 8.2 Changes.md (AF-86)

```text
Read AGENTS.md and docs/requirements/pa4-2026-assignment.pdf Section A first.

Task: create docs/requirements/pa4/Changes.md listing every change since the PA3 submission to the revised documents.
Inputs:
- git diff <PA3 submission commit>..main -- docs/requirements/use-cases/ docs/analysis-and-design/architecture.md docs/analysis-and-design/data-model.md
- the change list from M4 (AF-85): <paste>
- the TA feedback on PA3, if any: <paste or "none received">

Structure:
- A short introduction: what was revised and why (TA feedback if received; alignment with the features implemented in PA4).
- One "## N. <document>" section per revised document, each with a table: Section | Change | Reason.
Rules:
- Every row must match a real change in the diff; every change in the diff must have a row. Flag any mismatch with the change list.
- English. Under every ## heading put "> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường".
- Do not edit other files. Do not commit or push.
```

Commit nộp PA3: hỏi M1 (commit cuối dùng để đóng gói PA3).

### 8.3 AI Usage Report (AF-88)

```text
Read AGENTS.md, docs/requirements/ai-usage-guidelines.pdf Section 5 and docs/management/sprint-3/ai-usage-report.md first.

Task: write docs/management/sprint-4/ai-usage-report.md for Sprint 4 (PA4), 24/11/2026 - 26/11/2026, in the same structure as the Sprint 3 report.
Input: the AI usage notes the members sent me: <paste them>. Screenshots are in docs/management/evidence/ai-usage/ai-usage-pa4-*.png.
For each use of AI, one entry with: tool name, version and platform; access time; prompts used (as the member wrote them); purpose; content generated by AI; content done independently and how it was checked; screenshot or chat history path.
Rules:
- Never fill a missing value by guessing. Write "TODO: ask M<n>" instead and list all TODOs at the end.
- English. Under every ## heading put "> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường".
- Do not commit or push.
```

### 8.4 Biên bản họp (AF-89)

```text
Read AGENTS.md, the templates in docs/management/templates/ and the Sprint 3 minutes in docs/management/sprint-3/ first.

Task: write docs/management/sprint-4/<scrum-meetings.md | sprint-review.md> for Sprint 4 (PA4), following the template exactly.
Inputs: my meeting notes <paste>, the Jira board screenshot docs/management/sprint-4/images/<file>.png, and the task list in docs/management/sprint-4/sprint-planning.md (AF-74 to AF-91).
Rules:
- Task status comes only from my notes and the screenshot. If something is unclear, write "TODO:".
- English. Under every ## and ### heading put "> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường".
- Embed the screenshot with a caption line "*Figure N: ...*".
- Do not commit or push.
```

## 9. Checklist riêng

- [ ] Khung `software-architecture.md` merge tối 24/11, đã báo M2.
- [ ] Mục 1, 2 có phiên bản đúng, sơ đồ L1 có giải thích.
- [ ] `Changes.md` có mặt và khớp diff thật.
- [ ] Đã nhận ghi chú AI của đủ 5 người; không có giá trị đoán.
- [ ] Đủ ba biên bản họp còn lại và ảnh Jira của mỗi buổi.
- [ ] PDF giao M1 trước 20:00 26/11.
- [ ] Checklist chung ở [pa4-common.md](pa4-common.md) mục 9.
