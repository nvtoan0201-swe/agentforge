# Onboarding PA2 - M2 - Dương Văn Phước

Chào Phước, đây là hướng dẫn riêng cho bạn trong Sprint 2 (PA2). Thông tin chung của nhóm nằm ở [README.md](README.md). Đây là tài liệu nội bộ, không nộp.

Jira site: https://nvtoan0201-1791614271458.atlassian.net (project `AF`)

## 1. Vai trò của bạn

- **Vai trò:** Product / Requirements. Bạn giữ phạm vi tính năng và viết phần sản phẩm trong Project Plan và Vision Document.
- **Backup của bạn:** M5 - Bế Trọng Cường.
- **Bạn là backup của M5** cho phần đọc soát tài liệu.

## 2. Đọc trước khi làm

- Đọc mục **Định hướng sản phẩm** trong [README.md](README.md#định-hướng-sản-phẩm). Đây là nguồn chuẩn duy nhất về sản phẩm.
- Đọc [AGENTS.md](../../AGENTS.md) và [CONTRIBUTING.md](../../CONTRIBUTING.md) nếu chưa đọc.
- Đọc file đề bài `docs/requirements/pa2-2026-assignment.pdf`, phần **A** và **B**.
- Mở `docs/requirements/project-proposal.md` và `docs/requirements/app-survey/` để lấy dữ liệu viết tài liệu. Đừng viết lại từ trí nhớ.

**Quy tắc bổ sung ý tưởng:** bạn chỉ được thêm chi tiết nằm trong 8 nhóm chức năng, không thêm nhóm mới và không đưa vào mục "Ngoài phạm vi". Ý tưởng mới ghi vào mục 5 cuối file này, chỉ đưa vào bài sau khi M1 đồng ý.

## 3. Task Sprint 2 của bạn

| Jira key | Summary | Đầu ra | Reviewer |
|---|---|---|---|
| AF-24 | Write Project Plan - Introduction and Project Overview | Project Plan, mục 1 và 2 | M1 |
| AF-30 | Spec Kit training - M2 | Bằng chứng học Spec Kit | M1 |
| AF-35 | Write Vision Document - Problem Statement and Product Position Statement | Vision Document, mục 2 | M1 |
| AF-37 | Write Vision Document - Product Overview | Vision Document, mục 4 | M1 |
| AF-38 | Write Vision Document - Product Features (non-AI) | Vision Document, mục 5 | M1 |

Bạn cũng là **reviewer** cho các task của M1: **AF-25, AF-26, AF-27, AF-29, AF-45**. Khi được gán review, đọc PR và comment góp ý, đừng tự sửa nội dung của người khác.

Mở Jira xem từng task, ghi lại start và due date. Nếu chưa có due date thì hỏi M1.

## 4. Hướng dẫn từng task

### 4.1 AF-24: Project Plan - Introduction and Project Overview

- **File:** `docs/requirements/pa2/project-plan.md` (M1 tạo khung, bạn điền mục 1 và 2).
- **Mục 1 Introduction:** tổng quan dự án trong vài đoạn ngắn.
- **Mục 2 Project Overview:** mục tiêu, phạm vi, deliverables, giả định. Phạm vi lấy từ Định hướng sản phẩm.
- **Đạt yêu cầu khi:** đúng 8 nhóm chức năng và 2 tính năng AI, không có mục nào trong "Ngoài phạm vi".

### 4.2 AF-30: Spec Kit training

- Xem các video YouTube chính thức của Spec Kit (link do giảng viên gửi).
- Lưu bằng chứng: ảnh chụp hoặc bản tóm tắt ngắn những gì bạn học, tại `docs/management/evidence/speckit-training/` (tên file `speckit-training-phuoc.md` hoặc `.png`).
- **Đạt yêu cầu khi:** bằng chứng cho thấy bạn đã xem hết video và có tóm tắt tự viết.

### 4.3 AF-35: Problem Statement and Product Position Statement

- **File:** `docs/requirements/pa2/vision-document.md`, mục 2 Positioning.
- Dùng đúng hai bảng theo đề bài:
  - Problem Statement: the problem of / affects / the impact of which is / a successful solution would be.
  - Product Position Statement: For / Who / The product name / That / Unlike / Our product.
- Dữ liệu lấy từ app survey và project proposal. Mỗi câu nên bám vào một điểm có trong dữ liệu.
- **Đạt yêu cầu khi:** hai bảng đầy đủ, mỗi ô nói đúng một ý, bám vào khảo sát của nhóm.

### 4.4 AF-37: Product Overview

- **File:** `docs/requirements/pa2/vision-document.md`, mục 4.
- Nội dung: bối cảnh sản phẩm (product perspective), giả định (assumptions), phụ thuộc (dependencies). Ví dụ phụ thuộc: AI provider, Mermaid, nền tảng ví ảo.
- **Đạt yêu cầu khi:** mỗi giả định và phụ thuộc đều ghi rõ, không nêu thứ ngoài phạm vi.

### 4.5 AF-38: Product Features (non-AI)

- **File:** `docs/requirements/pa2/vision-document.md`, mục 5.
- Viết **mỗi feature một đoạn 3–5 câu**: làm gì, vì sao cần, ai hưởng lợi. Không chỉ liệt kê tên.
- Phạm vi: 8 nhóm chức năng, **trừ hai tính năng AI** (AI brief generation và Test chat RAG). Hai tính năng này do M4 viết ở AF-39.
- Tham khảo `docs/onboarding/README.md` mục "8 nhóm chức năng".
- **Đạt yêu cầu khi:** đủ 8 nhóm (trừ AI), mỗi nhóm một đoạn đúng cấu trúc, không có chi tiết ngoài phạm vi.

## 5. Đề xuất bổ sung

<!-- Ghi ý tưởng của bạn ở đây (nằm trong 8 nhóm chức năng). Chỉ đưa vào bài sau khi M1 đồng ý. -->

-

## 6. Quy trình làm một task

1. Kéo task Jira sang **In Progress**.
2. Tạo nhánh theo mẫu `<type>/AF-<id>-<mô-tả>`. Ví dụ:
   - `docs/AF-24-plan-intro-overview`
   - `docs/AF-35-vision-positioning`
   - `docs/AF-38-vision-features`
   - `docs/AF-30-speckit-training`
3. Làm việc và commit có mã Jira, ví dụ `docs: write product overview (AF-37)`.
4. Mở PR vào `main`, **gán M1 làm reviewer**, kéo task sang **In Review**.
5. M5 proofread bằng comment, M1 review và merge.
6. Sửa theo góp ý, rồi comment lại trong PR để M1 biết.
7. Khi M1 merge, kéo task sang **Done**.

Quy tắc:
- Không làm việc khi chưa có task trên Jira.
- **Mở PR chậm nhất một ngày trước hạn của task.**
- Dòng dưới mọi heading của tài liệu nộp bài:

  ```markdown
  > Performed by: Dương Văn Phước | Reviewed by: Nguyễn Văn Toàn | Edited by: _
  ```

  Bạn điền `Performed by`. `Reviewed by` luôn giữ nguyên là Nguyễn Văn Toàn.

## 7. Checklist trước khi mở PR

- [ ] Task Jira đang ở In Progress, nhánh đúng tên `<type>/AF-<id>-...`.
- [ ] Commit có mã Jira.
- [ ] Nội dung bám Định hướng sản phẩm, không có mục nào trong "Ngoài phạm vi".
- [ ] Đã điền `Performed by` và giữ nguyên `Reviewed by`.
- [ ] Đã xem preview Markdown, bảng và Mermaid hiển thị đúng.
- [ ] Đã gán M1 làm reviewer và kéo task sang In Review.

## 8. Hỏi ai khi vướng

- Hỏi trước trong **nhóm chat**.
- Vướng quá **1 ngày** thì báo M1, đừng chờ đến hạn.
- Về đọc soát tiếng Anh và format: hỏi M5.
