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
- Đọc `docs/requirements/project-proposal.md` mục 4 (AI Feature), đây là nguồn chính cho mục 4.3.
- Chỉ đưa vào tài liệu 2 tính năng AI đã chốt: AI brief generation và Knowledge-grounded test chat (RAG). **Không thêm tính năng AI thứ ba.**

**Quy tắc bổ sung ý tưởng:** chỉ thêm chi tiết nằm trong 8 nhóm chức năng, không thêm nhóm mới. Ý tưởng mới ghi vào mục 6 cuối file này, chỉ đưa vào bài sau khi M1 đồng ý.

## 3. Task Sprint 2 của bạn

| Jira key | Summary | Deliverable | Reviewer | Due |
|---|---|---|---|---|
| AF-28 | Write Spec Kit constitution for AgentForge | `src/.specify/memory/constitution.md` | M1 | 18/10 |
| AF-32 | Spec Kit training - M4 | Evidence of Spec Kit training | M1 | 18/10 |
| AF-37 | Write Vision Document - Product Overview | Vision Document, section 4 | M1 | 18/10 |
| AF-39 | Write Vision Document - AI feature descriptions | Vision Document, section 5 (the two AI features) | M1 | 18/10 |

Bạn cũng là **reviewer** cho các task khác theo phân công trong Jira. Khi được gán review, đọc PR và comment góp ý.

Deadline của từng task đã được đặt trên Jira (cột Due). Nếu deadline không khớp với lịch, báo M1 trong nhóm chat.

**Lưu ý:** AF-28 phụ thuộc vào việc M1 init Spec Kit (AF-27). AF-27 đã merge, bạn có thể bắt đầu.

## 4. Hướng dẫn và nội dung soạn sẵn

Phần dưới đây là bản nháp để bạn sửa lại bằng lời của mình. Mọi con số hoặc chi tiết chưa có căn cứ được đánh dấu **❓ Cần M1 xác nhận**.

### 4.1 AF-28: Spec Kit constitution

- Sau khi repo đã có Spec Kit trong `src/`, mở Claude Code tại thư mục `src/` và chạy `/speckit-constitution`.
- Điền `src/.specify/memory/constitution.md` bằng nguyên tắc của nhóm. Nguồn: `AGENTS.md` và `docs/management/team-contract.md`.
- **Nhóm nguyên tắc** (M1 đã chốt):
  1. **Code quality:** theo style có sẵn, hàm nhỏ, tên rõ nghĩa, không dead code, không debug print.
  2. **Security:** không commit secret, chỉ giữ tên biến trong `.env.example`, validate input ở server, outbound HTTP chỉ https.
  3. **Testing:** mọi feature hoặc bug fix đều có test; chạy test trước khi báo xong việc.
  4. **Git workflow:** mọi thay đổi qua PR, `main` không push trực tiếp, branch đặt theo `<type>/AF-<id>-<mô-tả>`, commit có Jira key.
  5. **Documentation:** tài liệu nộp bài viết tiếng Anh, Markdown, diagram bằng Mermaid, có dòng `Performed by / Reviewed by / Edited by`.
- Không thêm nguyên tắc mới mà nhóm chưa đồng ý. Viết ngắn, rõ ràng.
- **Đạt yêu cầu khi:** file có đủ nguyên tắc, không còn chữ "TODO" hay ô trống, và M1 đã review.

### 4.2 AF-32: Spec Kit training

- Xem video hướng dẫn chính thức của Spec Kit: https://learn.microsoft.com/en-us/training/modules/spec-driven-development-github-spec-kit-greenfield-intro/
- Lưu bằng chứng vào `docs/management/evidence/speckit-training/`, ví dụ `speckit-training-quan.md`. Có thể là ảnh chụp hoặc bản tóm tắt bạn tự viết.
- **Đạt yêu cầu khi:** bằng chứng cho thấy bạn đã xem hết video và có tóm tắt tự viết.

### 4.3 AF-39: AI feature descriptions

- **File:** `docs/requirements/pa2/vision-document.md`, mục 5.9 và 5.10. Chỉ viết phần 2 tính năng AI. Nháp nằm ở mục 4.3 của hướng dẫn này, bạn viết lại bằng lời của mình.
- Mỗi tính năng một đoạn **3–5 câu**: làm gì, vì sao cần, ai hưởng lợi.
- **Nháp AI brief generation** (bạn sửa lại bằng lời của mình):

  > AI brief generation turns a client's rough description into a structured project brief. The AI asks two or three follow-up questions and then drafts the brief with goals, required documents, sample questions and scope. Clients need it because they often cannot write clear requirements, and builders need a clear brief before they send a proposal. The client can edit the brief, set a budget and deadline, and then publish the request.

- **Nháp Knowledge-grounded test chat (RAG)** (bạn sửa lại bằng lời của mình):

  > The knowledge-grounded test chat lets a client try the latest version of an agent before approving it. For each question, the agent selects the skill that matches the topic, searches the documents the client uploaded, and answers only from what it finds. It can also trigger a human handoff or an API action when the rules say so. Clients benefit because they can check answers against their own documents, and builders get clear feedback before a revision.

- Đừng nhắc đến cổng thanh toán thật, host agent trên nền tảng, hay fine-tune mô hình. Đó là phần ngoài phạm vi.
- **Đạt yêu cầu khi:** hai đoạn đúng cấu trúc, bám đúng mô tả trong Định hướng sản phẩm.

### 4.4 AF-37: Product Overview

- **File:** `docs/requirements/pa2/vision-document.md`, mục 4. Nháp nằm ở mục 4.4 của hướng dẫn này.
- **Product perspective (nháp):** AgentForge là một web marketplace độc lập. Nó không chạy agent của client; agent được tải về và chạy trong môi trường của client.
- **Assumptions (đã chốt):**
  1. Thanh toán và ví là mô phỏng, không có cổng thanh toán thật.
  2. Client có API key của AI provider để chạy agent đã tải về.
  3. MVP chỉ hỗ trợ agent dạng văn bản cho từng client cá nhân.
- **Dependencies (đã chốt):**
  1. AI provider bên ngoài cho brief generation và test chat.
  2. Trình duyệt web hiện đại cho cả client và builder.
  3. Runtime Python trên máy client để chạy agent đã tải về.
- **Đạt yêu cầu khi:** mỗi giả định và phụ thuộc đều ghi rõ, không nêu thứ ngoài phạm vi.

## Prompt mẫu

Dán prompt vào Claude Code (hoặc AI bạn đang dùng) khi đang ở nhánh của task. Mỗi prompt đã có sẵn ràng buộc. Chỉ thay phần trong `<...>` nếu có.

### AF-28: Spec Kit constitution

```text
Read AGENTS.md and docs/management/team-contract.md first.

Task: fill src/.specify/memory/constitution.md for the AgentForge team. Run the Spec Kit constitution step in src/ and then write the principles below in English.

Principles (group and rules):
1. Code quality: follow the existing style; small functions with clear names; no dead code; no debug prints.
2. Security: never commit secrets; keep only variable names in .env.example; validate input on the server; outbound HTTP only over https.
3. Testing: every feature or bug fix has tests; run the tests before reporting a task done.
4. Git workflow: all changes go through a pull request; main is never pushed directly; branch name <type>/AF-<id>-<short-description>; commit messages carry the Jira key.
5. Documentation: English Markdown; Mermaid for diagrams; each section has a "Performed by / Reviewed by / Edited by" line.

Rules:
- Do not add a principle that is not in this list. If you think one is missing, put it under "Suggestions (not applied)" in your reply, not in the file.
- Short sentences. No "TODO" or blank placeholders left in the file.
- Do not commit or push.

Output: the file content, then one line saying which principles you wrote.
```

### AF-39: AI feature descriptions

```text
Read AGENTS.md and the "Định hướng sản phẩm" section of docs/onboarding/README.md first.

Task: write section 5 Product Features in docs/requirements/pa2/vision-document.md for the two AI features only, under the headings "AI Brief Generation" and "Knowledge-Grounded Test Chat (RAG)".
Start from the two drafts in my onboarding guide, section 4.3.

Rules:
- Exactly two features. Do not write a third AI feature.
- One paragraph per feature, 3 to 5 sentences: what it does, why it is needed, who benefits.
- Use only behavior that is in the product scope. Do not mention a real payment gateway, hosting agents on the platform, or fine-tuning.
- English. Keep "> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: _" under each heading.
- Do not change other sections. Do not commit or push.

Output: the two sections, then a list of anything you were unsure about.
```

### AF-37: Product Overview

```text
Read AGENTS.md and the "Định hướng sản phẩm" section of docs/onboarding/README.md first.

Task: write section 4 Product Overview in docs/requirements/pa2/vision-document.md, with subsections 4.1 Product Perspective and 4.2 Assumptions and Dependencies.
Start from the draft in my onboarding guide, section 4.4.

Rules:
- Product perspective: AgentForge is an independent web marketplace and does not run the agents. The client runs the downloaded agent in their own environment.
- Assumptions: exactly the three agreed ones (simulated payments, client's own AI provider API key, MVP for text-based agents for individual clients).
- Dependencies: the external AI provider, the web browser, and the Python runtime on the client's machine.
- English. Keep "> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: _" under every heading.
- Do not add anything outside the scope. Do not commit or push.

Output: the section only.
```

## 5. Câu hỏi đang chờ M1

Không có. Nếu gặp chỗ chưa rõ khi viết, hỏi M1 trong nhóm chat.

## 6. Đề xuất bổ sung

<!-- Ghi ý tưởng của bạn ở đây (nằm trong 8 nhóm chức năng). Chỉ đưa vào bài sau khi M1 đồng ý. -->

-

## 7. Quy trình làm một task

1. Kiểm tra task Jira đang ở **To Do**.
2. Tạo nhánh theo mẫu `<type>/AF-<id>-<mô-tả>`. Ví dụ:
   - `docs/AF-28-speckit-constitution`
   - `docs/AF-32-speckit-training`
   - `docs/AF-37-vision-product-overview`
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

## 8. Checklist trước khi mở PR

- [ ] Task Jira đã có trên Jira, nhánh đúng tên `<type>/AF-<id>-...`.
- [ ] Commit có mã Jira.
- [ ] Không có API key, token hay credential nào trong file hay commit.
- [ ] Chỉ có 2 tính năng AI, không có tính năng AI thứ ba.
- [ ] Không còn dấu ❓ trong file.
- [ ] Đã điền `Performed by` và giữ nguyên `Reviewed by`.
- [ ] Đã gán M1 làm reviewer và kéo task sang In Review.

## 9. Hỏi ai khi vướng

- Hỏi trước trong **nhóm chat**.
- Vướng quá **1 ngày** thì báo M1, đừng chờ đến hạn.
- Về Spec Kit và kỹ thuật: hỏi M1 (đã init) hoặc chính bạn tìm hiểu trước.
