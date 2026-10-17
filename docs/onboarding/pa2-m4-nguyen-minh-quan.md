# Onboarding PA2 - M4 - Nguyễn Minh Quân

Chào Quân, đây là hướng dẫn riêng cho bạn trong Sprint 2 (PA2). Thông tin chung của nhóm nằm ở [README.md](README.md). Đây là tài liệu nội bộ, không nộp.

Jira site: https://nvtoan0201-1791614271458.atlassian.net (project `AF`)

## 1. Vai trò của bạn

- **Vai trò:** AI / Technical. Bạn viết phần tính năng AI trong Vision Document và dẫn dắt phần Spec Kit về kỹ thuật.
- **Backup của bạn:** M1 - Nguyễn Văn Toàn. Bạn cũng là backup của M1.

## 2. Đọc trước khi làm

- Đọc mục **Định hướng sản phẩm** trong [README.md](README.md#định-hướng-sản-phẩm). Đây là nguồn chuẩn duy nhất về sản phẩm.
- Đọc [AGENTS.md](../../AGENTS.md), đặc biệt mục 4 (bảo mật) và mục 7 (quy tắc code).
- Đọc đề bài `docs/requirements/pa2-2026-assignment.pdf`, phần **B** và **C**.
- Chỉ đưa vào tài liệu 2 tính năng AI đã chốt: AI brief generation và Knowledge-grounded test chat (RAG). **Không thêm tính năng AI thứ ba.**

**Quy tắc bổ sung ý tưởng:** chỉ thêm chi tiết nằm trong 8 nhóm chức năng, không thêm nhóm mới. Ý tưởng mới ghi vào mục 5 cuối file này, chỉ đưa vào bài sau khi M1 đồng ý.

## 3. Task Sprint 2 của bạn

| Jira key | Summary | Đầu ra | Reviewer | Due |
|---|---|---|---|---|
| AF-28 | Write Spec Kit constitution for AgentForge | `src/.specify/memory/constitution.md` | M1 | 18/10 |
| AF-32 | Spec Kit training - M4 | Bằng chứng học Spec Kit | M1 | 18/10 |
| AF-37 | Write Vision Document - Product Overview | Vision Document, mục 4 | M1 | 18/10 |
| AF-39 | Write Vision Document - AI feature descriptions | Vision Document, mục 5 (2 tính năng AI) | M1 | 18/10 |

Bạn cũng là **reviewer** cho các task khác theo phân công trong Jira. Khi được gán review, đọc PR và comment góp ý.

Deadline của từng task đã được đặt trên Jira (cột Due). Nếu deadline không khớp với lịch, báo M1 trong nhóm chat.

**Lưu ý:** AF-28 phụ thuộc vào việc M1 init Spec Kit (AF-27). Đợi M1 merge PR AF-27 rồi mới bắt đầu.

## 4. Hướng dẫn từng task

### 4.1 AF-28: Spec Kit constitution

- Sau khi repo đã có Spec Kit trong `src/`, mở Claude Code tại thư mục `src/` và chạy `/speckit-constitution`.
- Điền `src/.specify/memory/constitution.md` bằng nguyên tắc của nhóm. Lấy ý từ `AGENTS.md` và `docs/management/team-contract.md`: tiêu chuẩn code, bảo mật (không commit secret), quy trình branch và PR, quy tắc tài liệu.
- Không thêm nguyên tắc mới mà nhóm chưa đồng ý. Viết ngắn, rõ ràng.
- **Đạt yêu cầu khi:** file có đủ nguyên tắc, không có chỗ trống hay chữ "TODO" còn sót lại, và M1 đã review.

### 4.2 AF-32: Spec Kit training

- Xem các video YouTube chính thức của Spec Kit (link do giảng viên gửi).
- Lưu bằng chứng vào `docs/management/evidence/speckit-training/`, ví dụ `speckit-training-quan.md`. Có thể là ảnh chụp hoặc bản tóm tắt bạn tự viết.
- **Đạt yêu cầu khi:** bằng chứng cho thấy bạn đã xem hết video và có tóm tắt tự viết.

### 4.3 AF-39: AI feature descriptions

- **File:** `docs/requirements/pa2/vision-document.md`, mục 5 Product Features. Chỉ viết phần 2 tính năng AI.
- Mỗi tính năng một đoạn **3–5 câu**: làm gì, vì sao cần, ai hưởng lợi.
  - **AI brief generation:** biến mô tả lộn xộn của client thành brief rõ ràng (mục tiêu, tài liệu cần có, câu hỏi mẫu, phạm vi).
  - **Knowledge-grounded test chat (RAG):** agent chọn skill phù hợp với câu hỏi, tìm trong tài liệu client upload rồi mới trả lời, có thể gọi handoff và API actions.
- Đừng nhắc đến cổng thanh toán thật, host agent trên nền tảng, hay fine-tune mô hình. Đó là phần ngoài phạm vi.
- **Đạt yêu cầu khi:** hai đoạn đúng cấu trúc, bám đúng mô tả trong Định hướng sản phẩm.

### 4.4 AF-37: Product Overview

- **File:** `docs/requirements/pa2/vision-document.md`, mục 4.
- Phần bối cảnh sản phẩm (product perspective) lấy từ Định hướng sản phẩm. Phần giả định và phụ thuộc, bạn viết theo góc nhìn kỹ thuật: AI provider, cơ chế chạy agent bằng API key của client, và ví ảo chỉ mô phỏng.
- **Đạt yêu cầu khi:** mỗi giả định và phụ thuộc đều ghi rõ, không nêu thứ ngoài phạm vi.

## 5. Đề xuất bổ sung

<!-- Ghi ý tưởng của bạn ở đây (nằm trong 8 nhóm chức năng). Chỉ đưa vào bài sau khi M1 đồng ý. -->

-

## 6. Quy trình làm một task

1. Kéo task Jira sang **In Progress**.
2. Tạo nhánh theo mẫu `<type>/AF-<id>-<mô-tả>`. Ví dụ:
   - `docs/AF-28-speckit-constitution`
   - `docs/AF-32-speckit-training`
   - `docs/AF-39-vision-ai-features`
3. Làm việc và commit có mã Jira, ví dụ `docs: write AI feature descriptions (AF-39)`.
4. Mở PR vào `main`, **gán M1 làm reviewer**, kéo task sang **In Review**.
5. M5 proofread bằng comment, M1 review và merge.
6. Sửa theo góp ý, rồi comment lại trong PR để M1 biết.
7. Khi M1 merge, kéo task sang **Done**.

Quy tắc:
- Không làm việc khi chưa có task trên Jira.
- **Mở PR chậm nhất một ngày trước hạn của task.**
- Dòng dưới mọi heading của tài liệu nộp bài:

  ```markdown
  > Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: _
  ```

  Bạn điền `Performed by`. `Reviewed by` luôn giữ nguyên là Nguyễn Văn Toàn.

## 7. Checklist trước khi mở PR

- [ ] Task Jira đang ở In Progress, nhánh đúng tên `<type>/AF-<id>-...`.
- [ ] Commit có mã Jira.
- [ ] Không có API key, token hay credential nào trong file hay commit.
- [ ] Chỉ có 2 tính năng AI, không có tính năng AI thứ ba.
- [ ] Đã điền `Performed by` và giữ nguyên `Reviewed by`.
- [ ] Đã gán M1 làm reviewer và kéo task sang In Review.

## 8. Hỏi ai khi vướng

- Hỏi trước trong **nhóm chat**.
- Vướng quá **1 ngày** thì báo M1, đừng chờ đến hạn.
- Về Spec Kit và kỹ thuật: hỏi M1 (đã init) hoặc chính bạn tìm hiểu trước.
