# Onboarding PA2 - M5 - Bế Trọng Cường

Chào Cường, đây là hướng dẫn riêng cho bạn trong Sprint 2 (PA2). Thông tin chung của nhóm nằm ở [README.md](README.md). Đây là tài liệu nội bộ, không nộp.

Jira site: https://nvtoan0201-1791614271458.atlassian.net (project `AF`)

## 1. Vai trò của bạn

- **Vai trò:** Documentation / QA. Bạn giữ chuẩn tài liệu, viết biên bản họp, proofread mọi tài liệu nộp bài và xuất PDF.
- **Backup của bạn:** M3 - Nguyễn Thế Phát. Bạn cũng là backup của M2.

## 2. Đọc trước khi làm

- Đọc mục **Định hướng sản phẩm** trong [README.md](README.md#định-hướng-sản-phẩm).
- Đọc đề bài `docs/requirements/pa2-2026-assignment.pdf`, đặc biệt mục **D** (AI Usage Report và Weekly Report) và phần Submission Guidelines.
- Đọc mẫu biên bản trong `docs/management/templates/` và biên bản Sprint 1 trong `docs/management/sprint-1/` để giữ đúng format.

**Bạn là người proofread, không phải người duyệt.** M1 duyệt và merge mọi PR. Khi proofread, nếu thấy ai tự thêm tính năng chưa được M1 đồng ý thì comment nhắc.

## 3. Task Sprint 2 của bạn

| Jira key | Summary | Đầu ra | Reviewer | Due |
|---|---|---|---|---|
| AF-33 | Spec Kit training - M5 | Bằng chứng học Spec Kit | M1 | 18/10 |
| AF-34 | Write Vision Document - Introduction and references | Vision Document, mục 1 | M1 | 18/10 |
| AF-42 | AI Usage Report for Sprint 2 | Báo cáo sử dụng AI | M1 | 19/10 |
| AF-43 | Weekly Report - Sprint 2 minutes and Jira screenshots | Biên bản họp và ảnh Jira | M1 | 19/10 |
| AF-44 | Proofread all PA2 documents and export to PDF | Các file PDF | M1 | 20/10 |

Lưu ý: AF-34 do bạn viết nên **M2 proofread** thay vì bạn. Các task còn lại bạn proofread bằng comment trong PR.

Deadline của từng task đã được đặt trên Jira (cột Due). Nếu deadline không khớp với lịch, báo M1 trong nhóm chat.

## 4. Hướng dẫn và nội dung soạn sẵn

Phần dưới đây là bản nháp để bạn sửa lại bằng lời của mình. Mọi chi tiết chưa có căn cứ được đánh dấu **❓ Cần M1 xác nhận**.

### 4.1 AF-33: Spec Kit training

- Xem các video YouTube chính thức của Spec Kit (link do giảng viên gửi). ❓ Cần M1 gửi link.
- Lưu bằng chứng vào `docs/management/evidence/speckit-training/`, ví dụ `speckit-training-cuong.md`.
- **Đạt yêu cầu khi:** bằng chứng cho thấy đã xem hết video và có tóm tắt tự viết.

### 4.2 AF-34: Vision Document - Introduction and references

- **File:** `docs/requirements/pa2/vision-document.md`, mục 1. ❓ Cần M1 xác nhận ai tạo file khung.
- **Purpose (nháp):**

  > This document describes the vision of AgentForge, a web marketplace where clients hire builders to create custom AI agents. It defines the problem, the target users, the product features and the non-functional requirements. It is the baseline for the Project Plan and for the later stages of the project.

- **References (nháp, danh sách để điền):**
  1. Đề bài PA2 (`docs/requirements/pa2-2026-assignment.pdf`).
  2. Project Proposal PA1 (`docs/requirements/project-proposal.md`).
  3. App Survey PA1 (`docs/requirements/app-survey/app-survey.md`).
  4. Team contract (`docs/management/team-contract.md`).
- Không dùng nội dung của template RUP về pha Inception, Elaboration, Construction. Dự án dùng Scrum.
- **Đạt yêu cầu khi:** mục đích rõ ràng, mọi tài liệu tham khảo có tên và đường dẫn đúng.

### 4.3 AF-42: AI Usage Report

- ❓ Cần M1 xác nhận: nhóm có dùng AI trong Sprint 2 không. Đây là thông tin bạn không được đoán.
- **Nếu có:** tạo bảng log với các cột sau, mỗi lần dùng một dòng:

  | Ngày | Công cụ | Mục đích | Phần tài liệu bị ảnh hưởng | Người dùng |
  |---|---|---|---|---|

- **Nếu không có:** ghi rõ "No AI tools were used in Sprint 2" ở đầu báo cáo.
- Làm theo guideline AI của nhóm. ❓ Cần M1 gửi guideline nếu chưa có.
- **Đạt yêu cầu khi:** log đầy đủ, không đoán, không để trống.

### 4.4 AF-43: Weekly Report

- **Biên bản** cho ba buổi: Sprint 2 Planning, Scrum meetings, Sprint Review. Làm theo file WeeklyReports. ❓ Cần M1 gửi file này.
- **Khung biên bản cho mỗi buổi:**
  - Thời gian, địa điểm (online hoặc offline), người tham gia.
  - Nội dung chính, mỗi ý một dòng.
  - Quyết định, ghi rõ ai quyết định.
  - Việc cần làm tiếp, có người phụ trách và hạn.
- **Ảnh Jira:** chụp board cho thấy phân công và tiến độ Sprint 2. Lưu trong `docs/management/sprint-2/`, PNG dưới 1 MB, không lộ thông tin cá nhân. ❓ Cần M1 xác nhận thư mục này.
- **Đạt yêu cầu khi:** đủ 3 buổi, có ảnh Jira đúng phân công, đúng format.

### 4.5 AF-44: Proofread and export PDF

- **Checklist soát từng file** (comment trong PR, không tự sửa):
  - Tiếng Anh rõ ràng, ít lỗi chính tả.
  - Dòng `Performed by / Reviewed by / Edited by` có dưới mọi heading.
  - Bảng và Mermaid hiển thị đúng trên preview.
  - Ảnh có chú thích, đường dẫn đúng.
  - Nội dung bám Định hướng sản phẩm, không có mục nào trong "Ngoài phạm vi".
  - Không còn dấu ❓ hay chữ TODO.
- Khi M1 đã merge bản cuối, xuất PDF từ Markdown cho từng file. Làm như task AF-22 của PA1.
- **Đạt yêu cầu khi:** mọi PR đã có comment proofread, PDF mở được và hiển thị đúng.

## 5. Câu hỏi đang chờ M1

- Nhóm có dùng AI trong Sprint 2 không? (AF-42)
- Guideline AI và file WeeklyReports: gửi cho bạn ở đâu?
- Thư mục `docs/management/sprint-2/` có được dùng không?
- Ai tạo file khung `docs/requirements/pa2/vision-document.md`?

## 6. Đề xuất bổ sung

<!-- Ghi ý tưởng của bạn ở đây. Chỉ đưa vào bài sau khi M1 đồng ý. -->

-

## 7. Quy trình làm một task

1. Kéo task Jira sang **In Progress**.
2. Tạo nhánh theo mẫu `<type>/AF-<id>-<mô-tả>`. Ví dụ:
   - `docs/AF-33-speckit-training`
   - `docs/AF-34-vision-introduction`
   - `docs/AF-42-ai-usage-report`
   - `docs/AF-43-weekly-report`
   - `docs/AF-44-proofread-export`
3. Làm việc và commit có mã Jira, ví dụ `docs: add AI usage report (AF-42)`.
4. Mở PR vào `main`, **gán M1 làm reviewer**, kéo task sang **In Review**.
5. M5 (bạn) proofread các PR khác bằng comment. M1 review và merge PR của bạn.
6. Sửa theo góp ý, rồi comment lại trong PR để M1 biết.
7. Khi M1 merge, kéo task sang **Done**.

Quy tắc:
- Không làm việc khi chưa có task trên Jira.
- **Mở PR chậm nhất một ngày trước hạn của task.**
- Dòng dưới mọi heading của tài liệu nộp bài:

  ```markdown
  > Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _
  ```

  Bạn điền `Performed by` cho phần bạn viết. `Reviewed by` luôn giữ nguyên là Nguyễn Văn Toàn.

## 8. Checklist trước khi mở PR

- [ ] Task Jira đang ở In Progress, nhánh đúng tên `<type>/AF-<id>-...`.
- [ ] Commit có mã Jira.
- [ ] Biên bản và log AI không có chỗ đoán hay để trống.
- [ ] Không còn dấu ❓ trong file.
- [ ] Đã điền `Performed by` và giữ nguyên `Reviewed by`.
- [ ] Đã gán M1 làm reviewer và kéo task sang In Review.

## 9. Hỏi ai khi vướng

- Hỏi trước trong **nhóm chat**.
- Vướng quá **1 ngày** thì báo M1, đừng chờ đến hạn.
- Về nội dung sản phẩm: hỏi M2.
