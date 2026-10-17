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

**Quy tắc bổ sung ý tưởng:** bạn chỉ được thêm chi tiết nằm trong 8 nhóm chức năng, không thêm nhóm mới và không đưa vào mục "Ngoài phạm vi". Ý tưởng mới ghi vào mục 6 cuối file này, chỉ đưa vào bài sau khi M1 đồng ý.

## 3. Task Sprint 2 của bạn

| Jira key | Summary | Đầu ra | Reviewer | Due |
|---|---|---|---|---|
| AF-24 | Write Project Plan - Introduction and Project Overview | Project Plan, mục 1 và 2 | M1 | 18/10 |
| AF-30 | Spec Kit training - M2 | Bằng chứng học Spec Kit | M1 | 18/10 |
| AF-35 | Write Vision Document - Problem Statement and Product Position Statement | Vision Document, mục 2 | M1 | 18/10 |
| AF-38 | Write Vision Document - Product Features (non-AI) | Vision Document, mục 5 | M1 | 19/10 |

Bạn cũng là **reviewer** cho các task của M1: **AF-25, AF-26, AF-27, AF-29, AF-45**. Khi được gán review, đọc PR và comment góp ý, đừng tự sửa nội dung của người khác.

Deadline của từng task đã được đặt trên Jira (cột Due). Nếu deadline không khớp với lịch, báo M1 trong nhóm chat.

## 4. Hướng dẫn và nội dung soạn sẵn

Phần dưới đây là bản nháp để bạn sửa lại bằng lời của mình. Mọi con số hoặc chi tiết chưa có căn cứ được đánh dấu **❓ Cần M1 xác nhận**.

### 4.1 AF-24: Project Plan - Introduction and Project Overview

- **File:** `docs/requirements/pa2/project-plan.md` (M1 tạo khung, bạn điền mục 1 và 2). ❓ Cần M1 xác nhận thư mục `docs/requirements/pa2/` và ai tạo file khung.
- **Mục 1 Introduction:** nháp đoạn mở đầu:

  > AgentForge is a web marketplace where clients hire builders to create custom AI agents. This project plan describes how the AgentForge team will plan, schedule and deliver the project during the CS300 course, following the Scrum process across five sprints.

- **Mục 2 Project Overview** gồm 4 phần con:
  - **Goals:** nháp 3 mục tiêu. ❓ Cần M1 xác nhận số lượng và nội dung mục tiêu.
    1. Let clients describe a need and receive a structured brief.
    2. Let builders configure agents with forms, skills and versioning.
    3. Make requirements, testing, payment release and delivery one visible workflow.
  - **Scope:** liệt kê 8 nhóm chức năng và 2 tính năng AI đúng như Định hướng sản phẩm. Thêm một đoạn "Out of scope" với các mục trong danh sách Ngoài phạm vi.
  - **Deliverables:** các tài liệu PA2 đến PA5 (Project Plan, Vision Document, Spec Kit artifacts, báo cáo sprint, bản demo).
  - **Assumptions:** nháp 3 giả định. ❓ Cần M1 xác nhận.
    1. Payments are simulated; no real payment gateway is used.
    2. Agents run on the client's own environment with the client's own AI provider API key.
    3. The MVP covers text-based agents for individual clients.
- **Đạt yêu cầu khi:** đúng 8 nhóm chức năng và 2 tính năng AI, không có mục nào trong "Out of scope".

### 4.2 AF-30: Spec Kit training

- Xem các video YouTube chính thức của Spec Kit (link do giảng viên gửi). ❓ Cần M1 gửi link.
- Lưu bằng chứng: ảnh chụp hoặc bản tóm tắt ngắn những gì bạn học, tại `docs/management/evidence/speckit-training/` (tên file `speckit-training-phuoc.md` hoặc `.png`).
- Gợi ý cấu trúc bản tóm tắt: video nào, học được gì, áp dụng vào dự án thế nào.
- **Đạt yêu cầu khi:** bằng chứng cho thấy bạn đã xem hết video và có tóm tắt tự viết.

### 4.3 AF-35: Problem Statement and Product Position Statement

- **File:** `docs/requirements/pa2/vision-document.md`, mục 2 Positioning. ❓ Cần M1 xác nhận ai tạo file khung.
- Dữ liệu lấy từ `project-proposal.md` mục 1 và 2.1. Mỗi ô trong bảng nên bám vào một điểm có trong dữ liệu.
- **Nháp Problem Statement:**

  | Mục | Nội dung nháp |
  |---|---|
  | The problem of | Clients without technical experience cannot turn a business need into a clear requirement or find a builder for it. |
  | affects | Small businesses and shops that need a custom text-based chatbot or agent. |
  | the impact of which is | Clients cannot check the delivered agent against their requirements before payment, and builders lack clear briefs and a feedback process. |
  | a successful solution would be | A marketplace that turns the need into a structured brief, lets the client test and approve the agent, and releases payment only after approval. |

- **Nháp Product Position Statement:**

  | Mục | Nội dung nháp |
  |---|---|
  | For | Small businesses and shops (clients). |
  | Who | Need a custom AI agent but cannot specify or build it themselves. |
  | The product name | AgentForge. |
  | That | Generates structured briefs, matches clients with builders, and tests agents before approval. |
  | Unlike | Hiring a freelancer through a general job board, where requirements, testing and payment are handled informally. |
  | Our product | Keeps the whole workflow in one place, with simulated escrow and versioned agent configuration. |

- **Đạt yêu cầu khi:** hai bảng đầy đủ, mỗi ô nói đúng một ý, bám vào dữ liệu của nhóm.

### 4.4 AF-38: Product Features (non-AI)

- **File:** `docs/requirements/pa2/vision-document.md`, mục 5.
- Viết **mỗi feature một đoạn 3–5 câu**: làm gì, vì sao cần, ai hưởng lợi. Không chỉ liệt kê tên.
- Phạm vi: 8 nhóm chức năng, **trừ hai tính năng AI** (AI brief generation và Test chat RAG). Hai tính năng này do M4 viết ở AF-39.
- Mỗi đoạn theo khung: *Feature* (câu 1: làm gì), *Why* (câu 2: vì sao cần), *Who benefits* (câu 3: ai hưởng lợi), phần còn lại là chi tiết.
- Nháp mẫu cho nhóm 3 (Proposals & Builder Selection), để bạn tham khảo cách viết:

  > Proposals & Builder Selection lets builders review open requests and send a price proposal for each one. Clients need this because it lets them compare several offers before choosing one builder. Builders and clients both benefit, since the selection step creates a clear agreement before any payment is held.

- ❓ Cần M1 xác nhận: số feature trong mỗi nhóm (mặc định 1 đoạn cho mỗi nhóm, có thể tách thêm).
- **Đạt yêu cầu khi:** đủ 8 nhóm (trừ AI), mỗi nhóm một đoạn đúng cấu trúc, không có chi tiết ngoài phạm vi.

## 5. Câu hỏi đang chờ M1

- Thư mục `docs/requirements/pa2/` và file khung: ai tạo?
- Mục tiêu và giả định trong Project Overview: nháp ở 4.1 có được chốt không?
- Số feature cho mỗi nhóm trong Product Features.

## 6. Đề xuất bổ sung

<!-- Ghi ý tưởng của bạn ở đây (nằm trong 8 nhóm chức năng). Chỉ đưa vào bài sau khi M1 đồng ý. -->

-

## 7. Quy trình làm một task

1. Kéo task Jira sang **In Progress**.
2. Tạo nhánh theo mẫu `<type>/AF-<id>-<mô-tả>`. Ví dụ:
   - `docs/AF-24-plan-intro-overview`
   - `docs/AF-35-vision-positioning`
   - `docs/AF-38-vision-features`
   - `docs/AF-30-speckit-training`
3. Làm việc và commit có mã Jira, ví dụ `docs: write product features (AF-38)`.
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

## 8. Checklist trước khi mở PR

- [ ] Task Jira đang ở In Progress, nhánh đúng tên `<type>/AF-<id>-...`.
- [ ] Commit có mã Jira.
- [ ] Nội dung bám Định hướng sản phẩm, không có mục nào trong "Ngoài phạm vi".
- [ ] Không còn dấu ❓ trong file.
- [ ] Đã điền `Performed by` và giữ nguyên `Reviewed by`.
- [ ] Đã xem preview Markdown, bảng và Mermaid hiển thị đúng.
- [ ] Đã gán M1 làm reviewer và kéo task sang In Review.

## 9. Hỏi ai khi vướng

- Hỏi trước trong **nhóm chat**.
- Vướng quá **1 ngày** thì báo M1, đừng chờ đến hạn.
- Về đọc soát tiếng Anh và format: hỏi M5.
