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

| Jira key | Summary | Deliverable | Reviewer | Due |
|---|---|---|---|---|
| AF-24 | Write Project Plan - Introduction and Project Overview | Project Plan, sections 1 and 2 | M1 | 18/10 |
| AF-30 | Spec Kit training - M2 | Evidence of Spec Kit training | M1 | 18/10 |
| AF-35 | Write Vision Document - Problem Statement and Product Position Statement | Vision Document, section 2 | M1 | 18/10 |
| AF-38 | Write Vision Document - Product Features (non-AI) | Vision Document, section 5 | M1 | 19/10 |

Bạn cũng là **reviewer** cho các task của M1: **AF-25, AF-26, AF-27, AF-29, AF-45, AF-47**. Khi được gán review, đọc PR và comment góp ý, đừng tự sửa nội dung của người khác.

Deadline của từng task đã được đặt trên Jira (cột Due). Nếu deadline không khớp với lịch, báo M1 trong nhóm chat.

## 4. Hướng dẫn và nội dung soạn sẵn

Phần dưới đây là bản nháp để bạn sửa lại bằng lời của mình. Mọi con số hoặc chi tiết chưa có căn cứ được đánh dấu **❓ Cần M1 xác nhận**.

### 4.1 AF-24: Project Plan - Introduction and Project Overview

- **File:** `docs/requirements/pa2/project-plan.md`. Bạn tự tạo file khi có nội dung đầu tiên, ghi dòng `Performed by` dưới mỗi heading. Viết mục 1 và 2 theo nháp dưới đây, bằng lời của bạn.
- **Mục 1 Introduction:** nháp đoạn mở đầu:

  > AgentForge is a web marketplace where clients hire builders to create custom AI agents. This project plan describes how the AgentForge team will plan, schedule and deliver the project during the CS300 course, following the Scrum process across five sprints.

- **Mục 2 Project Overview** gồm 4 phần con:
  - **Goals:** 3 mục tiêu đã được M1 chốt. Nháp:
    1. Let clients describe a need and receive a structured brief.
    2. Let builders configure agents with forms, skills and versioning.
    3. Make requirements, testing, payment release and delivery one visible workflow.
  - **Scope:** liệt kê 8 nhóm chức năng và 2 tính năng AI đúng như Định hướng sản phẩm. Thêm một đoạn "Out of scope" với các mục trong danh sách Ngoài phạm vi.
  - **Deliverables:** các tài liệu PA2 đến PA5 (Project Plan, Vision Document, Spec Kit artifacts, báo cáo sprint, bản demo).
  - **Assumptions:** 3 giả định đã được M1 chốt. Nháp:
    1. Payments are simulated; no real payment gateway is used.
    2. Agents run on the client's own environment with the client's own AI provider API key.
    3. The MVP covers text-based agents for individual clients.
- **Đạt yêu cầu khi:** đúng 8 nhóm chức năng và 2 tính năng AI, không có mục nào trong "Out of scope".

### 4.2 AF-30: Spec Kit training

- Xem video hướng dẫn chính thức của Spec Kit: https://learn.microsoft.com/en-us/training/modules/spec-driven-development-github-spec-kit-greenfield-intro/
- Lưu bằng chứng: ảnh chụp hoặc bản tóm tắt ngắn những gì bạn học, tại `docs/management/evidence/speckit-training/` (tên file `speckit-training-phuoc.md` hoặc `.png`).
- Gợi ý cấu trúc bản tóm tắt: video nào, học được gì, áp dụng vào dự án thế nào.
- **Đạt yêu cầu khi:** bằng chứng cho thấy bạn đã xem hết video và có tóm tắt tự viết.

### 4.3 AF-35: Problem Statement and Product Position Statement

- **File:** `docs/requirements/pa2/vision-document.md`, mục 2 Positioning. Nháp hai bảng nằm ở mục 4.3 của hướng dẫn này.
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

- Mỗi nhóm một đoạn. Nháp cho 8 nhóm (bạn viết lại bằng lời của mình):

  - **Accounts & Profiles:** Users sign up, sign in and choose a role as client or builder. Builders complete a profile with skills, past projects and a rating score, and wait for administrator approval before they can take work. Clients need this to judge a builder before choosing one, and administrators need it to control who can work on the platform.
  - **AI-assisted Request Posting (phần không phải AI):** The client reviews and edits the generated brief, sets a budget and a deadline, and publishes the request. Clients need this step to control what builders see, and builders benefit from a request that is complete before they apply. (Phần AI brief generation do M4 viết ở AF-39.)
  - **Proposals & Builder Selection:** Builders browse open requests and send a proposal with a price for each one. The client compares the proposals and selects one builder. This gives clients a fair way to compare offers before they commit money, and builders can apply to requests that match their skills.
  - **Agent Configuration (no-code):** Builders start from a template and fill in forms for instructions, sample answers, uploaded documents, human handoff rules and API actions, with a mock response mode for testing. They group capabilities into skills, each with a name, a "when to use" description, its own instructions, documents and actions, and save skills to a personal library. Every submission is saved as a new version, so builders can build agents without code and clients can trace each change.
  - **Test Chat & Approval:** The client tests the latest submitted version in a chat with a message limit, then approves it or asks for changes, up to two revision requests. A project discussion panel is used for written comments instead of a real-time chat. This gives clients control over acceptance and gives builders clear, limited feedback.
  - **Wallet & Escrow (simulated):** Each user has a simulated wallet topped up with demo money. When the client selects a builder, the agreed amount is held in escrow. On approval, 90% goes to the builder and 10% is the platform fee. If the project is cancelled before submission, the held amount is returned, and a transaction history shows every movement.
  - **Delivery & Reviews:** After approval, the client downloads the agent as a zip package with `agent.json`, the knowledge files, a run script, the requirements file, an environment example and a README. The client runs it with their own API key. Both sides then rate each other and leave a short comment, which later users rely on when they choose.
  - **Administration:** Administrators approve or block builders, manage templates, review violation reports and decide on funds held in escrow when a report needs intervention. They can inspect all transactions. This keeps the marketplace safe and fair for clients and builders.
- **Đạt yêu cầu khi:** đủ 8 nhóm (trừ AI), mỗi nhóm một đoạn đúng cấu trúc, không có chi tiết ngoài phạm vi.

## Prompt mẫu

Dán prompt vào Claude Code (hoặc AI bạn đang dùng) khi đang ở nhánh của task. Mỗi prompt đã có sẵn ràng buộc. Chỉ thay phần trong `<...>` nếu có.

### AF-24: Project Plan - Introduction and Project Overview

```text
Read AGENTS.md and the "Định hướng sản phẩm" section of docs/onboarding/README.md first.

Task: write sections 1 (Introduction) and 2 (Project Overview: goals, scope, deliverables, assumptions) in docs/requirements/pa2/project-plan.md.
Sources: docs/requirements/project-proposal.md (sections 1 and 2) and the product scope in docs/onboarding/README.md.
Start from the drafts in my onboarding guide and rewrite them in clear English.

Rules:
- English, Markdown. Put "> Performed by: Dương Văn Phước | Reviewed by: Nguyễn Văn Toàn | Edited by: _" directly under every ## and ### heading. Do not change the reviewer name.
- Scope is exactly the 8 functional groups and the 2 AI features. List the out-of-scope items as out of scope, and add nothing else.
- Use 3 goals and 3 assumptions.
- If a fact is not in the sources, write "TODO:" and do not guess.
- Do not change other sections. Do not commit or push.

Output: the two sections, then a list of TODO items.
```

### AF-35: Problem Statement and Product Position Statement

```text
Read AGENTS.md and the "Định hướng sản phẩm" section of docs/onboarding/README.md first.

Task: write section 2 Positioning in docs/requirements/pa2/vision-document.md, with two tables.
- Problem Statement: columns "Item" and "Description", rows: The problem of / affects / the impact of which is / a successful solution would be.
- Product Position Statement: columns "Item" and "Description", rows: For / Who / The product name / That / Unlike / Our product.
Sources: docs/requirements/project-proposal.md sections 1 and 2.1, and docs/requirements/app-survey/app-survey.md. Start from the draft tables in my onboarding guide.

Rules:
- English only. Keep the line "> Performed by: Dương Văn Phước | Reviewed by: Nguyễn Văn Toàn | Edited by: _" under every heading.
- Each cell states one idea and must be supported by a source. If not, write "TODO:".
- Do not change other sections. Do not commit or push.

Output: the section only, then a list of TODO items.
```

### AF-38: Product Features (non-AI)

```text
Read AGENTS.md and the "Định hướng sản phẩm" section of docs/onboarding/README.md first.

Task: write section 5 Product Features in docs/requirements/pa2/vision-document.md for the 7 functional groups that are not AI: Accounts & Profiles, Proposals & Builder Selection, Agent Configuration (no-code), Test Chat & Approval, Wallet & Escrow (simulated), Delivery & Reviews, Administration. For group 2, cover only the non-AI part: reviewing the brief, setting budget and deadline, and publishing.
Do NOT write AI brief generation or the knowledge-grounded test chat. Those belong to another member.

Sources: docs/requirements/project-proposal.md section 3, and the product scope in docs/onboarding/README.md. Start from the drafts in my onboarding guide.

Rules:
- One paragraph per feature, 3 to 5 sentences: what it does, why it is needed, who benefits. Do not write a bare list of names.
- English. Keep "> Performed by: Dương Văn Phước | Reviewed by: Nguyễn Văn Toàn | Edited by: _" under every heading.
- Do not add features outside the 8 groups. Do not mention anything in "Out of scope".
- If a detail is not in the sources, write "TODO:".
- Do not commit or push.

Output: the section only, then a list of TODO items.
```

## 5. Câu hỏi đang chờ M1

Không có. Các điểm chung đã được M1 chốt. Nếu gặp chỗ chưa rõ khi viết, hỏi M1 trong nhóm chat.

## 6. Đề xuất bổ sung

<!-- Ghi ý tưởng của bạn ở đây (nằm trong 8 nhóm chức năng). Chỉ đưa vào bài sau khi M1 đồng ý. -->

-

## 7. Quy trình làm một task

1. Kiểm tra task Jira đang ở **To Do**.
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

- [ ] Task Jira đã có trên Jira, nhánh đúng tên `<type>/AF-<id>-...`.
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
