# Onboarding - M2 - Dương Văn Phước

Chào Phước, đây là hướng dẫn riêng cho bạn trong Sprint 1 (PA1, 10/10 – 17/10/2026). Thông tin chung của nhóm nằm ở [README.md](README.md).

## 1. Vai trò của bạn

- **Vai trò:** Product / Requirements. Bạn giữ phạm vi tính năng của sản phẩm: viết proposal, sau này viết use case.
- **Mảng kỹ thuật dẫn dắt lâu dài:** Backend (marketplace): tài khoản, yêu cầu, báo giá, ví và escrow.
- **Người backup cho bạn:** M5 - Bế Trọng Cường. Bạn cũng là backup của M3.

## 2. Đọc trước khi làm

Đọc kỹ mục **Định hướng sản phẩm** trong [README.md](README.md#định-hướng-sản-phẩm). Đây là nguồn chuẩn duy nhất về sản phẩm.

Phần liên quan trực tiếp đến bạn:

- Key Features phải dùng **đúng 8 nhóm chức năng**, theo đúng thứ tự và tên tiếng Anh trong README.
- Nhóm 4 (Agent Configuration) có **skill và thư viện skill dùng lại**. Đây là điểm nổi bật, phải nêu rõ.
- Mục AI Feature là của M4. Các nhóm 2 (AI brief) và 5 (Test Chat) phải mô tả khớp với M4.
- Không đưa bất cứ mục nào trong "Ngoài phạm vi" vào bài, kể cả trong phần so sánh.

**Quy tắc bổ sung ý tưởng:** bạn được đề xuất thêm chi tiết nằm trong 8 nhóm chức năng, nhưng không thêm nhóm mới. Ghi đề xuất ở mục 8 cuối file này hoặc nhắn M1, chỉ đưa vào bài sau khi M1 đồng ý.

## 3. Task Sprint 1 của bạn

Mã Jira do Jira tự đánh. Bạn tự xem trên Jira và điền vào cột Jira key.

| Jira key | Summary | Start | Due |
|---|---|---|---|
| AF-__ | Register AI coding account and capture evidence | 10/10 | 12/10 |
| AF-__ | Write Project Proposal: introduction, target users, key features | 11/10 | 13/10 |
| AF-__ | Write App Survey comparison | 14/10 | 15/10 |

Nhớ: mở PR chậm nhất **một ngày trước hạn** của task.

## 4. Hướng dẫn từng task

### 4.1 Register AI coding account and capture evidence

- Đăng ký GitHub Student Developer Pack bằng email trường `@clc.fitus.edu.vn`, kích hoạt GitHub Copilot.
- Chụp ảnh thấy username và gói sinh viên đang hoạt động. Che thông tin nhạy cảm.
- Lưu tại `docs/management/evidence/ai-accounts/ai-account-duong-van-phuoc.png` (PNG, dưới 1 MB).
- **Đạt yêu cầu khi:** ảnh nhìn rõ username và gói sinh viên đang active, không lộ thông tin cá nhân, đúng tên file và thư mục.

### 4.2 Write Project Proposal: introduction, target users, key features

- **File:** `docs/requirements/project-proposal.md`.
- **Mục bạn viết:** `1. Introduction`, `2. Target Users and Environments` (2.1, 2.2), `3. Key Features`.
- **Không đụng vào** mục `4. AI Feature` (của M4). Nhưng hãy trao đổi với M4 để nhóm 2 và nhóm 5 trong Key Features khớp với phần AI Feature.
- **Introduction:** 2–4 đoạn. Nêu vấn đề (doanh nghiệp nhỏ khó thuê người làm AI agent, khó kiểm tra trước khi trả tiền), AgentForge là gì, luồng chính, và giá trị cho client, builder, nền tảng.
- **Target Users:** Client (doanh nghiệp nhỏ, cửa hàng cần chatbot/agent), Builder (freelancer biết làm agent), Admin. Điền bảng có sẵn và thêm một đoạn ngắn cho mỗi nhóm.
- **Environments:** web chạy trên trình duyệt desktop và mobile.
- **Key Features:** đúng 8 nhóm chức năng, mỗi nhóm một mục `### 3.x <tên nhóm>`, mỗi nhóm một đoạn 2–3 câu nói nó làm gì và vì sao có ích. Đề bài **cấm chỉ liệt kê tên tính năng**. Nhóm 4 phải nhắc tới skill và thư viện skill dùng lại như một điểm nổi bật.
- Ghi chú hướng dẫn cũ trong file (ví dụ "8-10 groups" và tên nhóm mẫu) đã lỗi thời. Làm theo 8 nhóm trong README.
- **Đạt yêu cầu khi:** đủ 3 mục, đúng 8 nhóm theo thứ tự, mỗi nhóm là đoạn văn 2–3 câu, không có gì ngoài phạm vi, mọi heading có dòng `Performed by / Reviewed by / Edited by`.

### 4.3 Write App Survey comparison

- **File:** `docs/requirements/app-survey/app-survey.md`.
- **Làm sau khi M3 và M4 xong ảnh và chú thích**, vì phần so sánh dựa trên khảo sát của họ.
- **Mục bạn viết:** bảng so sánh ở đầu mục `3. Comparison` (3 cột Project Hunter / Agent.ai / AgentForge), `3.1 Common Features`, `3.2 What Our App Does Differently or Better`. Mục 3.3 là của M3.
- **Ý chính về khác biệt:**
  - Project Hunter có marketplace nhưng việc build diễn ra bên ngoài nền tảng.
  - Agent.ai có công cụ build nhưng không có luồng thuê làm theo yêu cầu.
  - AgentForge gộp cả hai: build trên khung chuẩn, chat thử trước khi trả tiền, giữ tiền đến khi duyệt, tải về tự chạy, và builder đóng gói agent thành các skill tái sử dụng được giữa nhiều dự án.
- Dùng ghi chú của M4 về việc Agent.ai có cơ chế tương tự skill hay không. Chưa có ghi chú thì hỏi M4, đừng tự đoán.
- **Đạt yêu cầu khi:** bảng so sánh có các tiêu chí rõ ràng, thông tin về 2 app khớp với ảnh và chú thích trong file, phần khác biệt nêu đủ các ý chính ở trên.

## 5. Prompt mẫu

Dán prompt vào Claude Code hoặc Copilot Chat đang mở trong repo, trên nhánh của task. Đọc kỹ kết quả trước khi giữ lại.

### 5.1 Register AI coding account and capture evidence

Đưa ảnh vào chat (hoặc để ảnh trong repo đúng đường dẫn) rồi mới chạy prompt.

```text
Read AGENTS.md and the 'Định hướng sản phẩm' section of docs/onboarding/README.md first. Stay within that product scope.

Task: check my AI account evidence screenshot before I open a PR. The image is attached, or it is at docs/management/evidence/ai-accounts/ai-account-duong-van-phuoc.png.

Check that:
- my GitHub username is visible;
- the GitHub Student Developer Pack is shown as active and GitHub Copilot is enabled;
- no sensitive data is visible (personal email, phone number, password, token, address);
- the file name, folder, format (PNG) and size (under 1 MB) follow AGENTS.md section 6.

Constraints:
- Describe only what you can actually see in the image. Do not invent anything.
- Do not edit, rename or create any file. Do not commit or push.
- If any Markdown file is involved, keep the line "> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _" under every heading and do not change the reviewer name.
- If you think something should be added, put it under a final heading 'Suggestions (not applied)' in your reply instead of adding it to the content.

Output: a short pass/fail checklist, one line per item, in clear, simple English.

List anything you were unsure about as TODO items.
```

> Nếu dùng ChatGPT/Claude bản web: dán mục "Định hướng sản phẩm" trong docs/onboarding/README.md vào trước prompt, vì AI web không đọc được repo.

### 5.2 Write Project Proposal: introduction, target users, key features

```text
Read AGENTS.md and the 'Định hướng sản phẩm' section of docs/onboarding/README.md first. Stay within that product scope.

Task: write these sections of docs/requirements/project-proposal.md:
- "## 1. Introduction"
- "## 2. Target Users and Environments" with "### 2.1 Target Users" and "### 2.2 Environments"
- "## 3. Key Features"
Do not change "## 4. AI Feature"; another member writes it.

Content:
- Introduction: 2-4 paragraphs. Explain the problem (small businesses find it hard to hire someone to build an AI agent and to check it before paying), what AgentForge is, the main flow, and the value for clients, builders and the platform.
- Target Users: fill in the table for Client (small businesses and shops that need a chatbot or agent), Builder (freelancers who can build agents) and Administrator, then add one short paragraph per group.
- Environments: a web application used in desktop and mobile browsers.
- Key Features: exactly the 8 functional groups from the product scope, in the same order and with the same English names, one "### 3.x <group name>" subsection each. Each group is one paragraph of 2-3 sentences saying what it does and why it is useful. Do not just list feature names. In the Agent Configuration group, highlight skills and the reusable personal skill library as a key strength.
- The older guidance comments in the file (for example "8-10 groups" and the sample group names) are outdated. Follow the product scope instead.

Constraints:
- Use only the 8 functional groups, the 2 AI features and the scope defined in that section, including skills and the skill library in group 4. Do not add new functional groups.
- Do not include anything from the out-of-scope list: hosting or running agents on the platform, real payment gateways, custom code plugins from builders, real-time chat, source code export, a store of ready-made agents, model fine-tuning.
- Do not invent facts, numbers, statistics or references. If something is unknown, leave a TODO note.
- Keep the line "> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _" directly under every ## and ### heading. Do not change the reviewer name.
- Do not commit or push.
- If you think something should be added, put it under a final heading 'Suggestions (not applied)' in your reply instead of adding it to the content.

Output format: clear, simple academic English. Introduction about 250-400 words. Each functional group 2-3 sentences. No marketing language.

List anything you were unsure about as TODO items.
```

> Nếu dùng ChatGPT/Claude bản web: dán mục "Định hướng sản phẩm" trong docs/onboarding/README.md vào trước prompt, vì AI web không đọc được repo.

### 5.3 Write App Survey comparison

Chạy prompt sau khi M3 và M4 đã xong ảnh và chú thích. Dán ghi chú của M4 về skill vào chỗ `<paste M4's note here>`.

```text
Read AGENTS.md and the 'Định hướng sản phẩm' section of docs/onboarding/README.md first. Stay within that product scope.

Task: in docs/requirements/app-survey/app-survey.md, write:
- the comparison table directly under "## 3. Comparison", with three columns: Project Hunter, Agent.ai, AgentForge;
- "### 3.1 Common Features";
- "### 3.2 What Our App Does Differently or Better".
Do not change "### 3.3 UI/UX Patterns We Will Adopt" or sections 1 and 2.

Sources:
- For Project Hunter and Agent.ai, use only what sections 1 and 2 of the file show (screenshots and captions) and the note below. If a feature is not shown there, write "Not observed" in the table instead of guessing.
- Note from M4 about whether Agent.ai has something similar to skills or reusable modules: <paste M4's note here>

Key points for 3.2:
- Project Hunter has a marketplace, but the building happens outside the platform.
- Agent.ai has a builder, but no flow for hiring someone to build to a client's request.
- AgentForge combines both: builders work on a standard framework, clients test-chat before paying, payment is held until approval, the approved agent is downloaded to run on the client's side, and builders package agents into skills that can be reused across projects.

Constraints:
- Use only the 8 functional groups, the 2 AI features and the scope defined in that section, including skills and the skill library in group 4. Do not add new functional groups.
- Do not include anything from the out-of-scope list: hosting or running agents on the platform, real payment gateways, custom code plugins from builders, real-time chat, source code export, a store of ready-made agents, model fine-tuning.
- Do not invent facts, numbers, prices or features about Project Hunter or Agent.ai. If something is unknown, leave a TODO note.
- Keep the line "> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _" directly under every ## and ### heading. Do not change the reviewer name.
- Do not commit or push.
- If you think something should be added, put it under a final heading 'Suggestions (not applied)' in your reply instead of adding it to the content.

Output format: a table with 8-12 criteria rows; 3.1 and 3.2 as short paragraphs (about 150-250 words each); clear, simple academic English.

List anything you were unsure about as TODO items.
```

> Nếu dùng ChatGPT/Claude bản web: dán mục "Định hướng sản phẩm" trong docs/onboarding/README.md vào trước prompt, vì AI web không đọc được repo.

## 6. Checklist trước khi mở PR

- [ ] Task trên Jira đang ở In Progress, nhánh đặt tên `<type>/AF-<id>-<mô-tả>`.
- [ ] Mọi commit có mã Jira, ví dụ `docs: write proposal key features (AF-__)`.
- [ ] Nội dung bám đúng Định hướng sản phẩm, không có mục nào trong "Ngoài phạm vi".
- [ ] Key Features đúng 8 nhóm, mỗi nhóm là đoạn văn 2–3 câu, nhóm 4 có nhắc skill và thư viện skill.
- [ ] Đã xóa mục "Suggestions (not applied)" và các ý AI tự thêm chưa được M1 đồng ý.
- [ ] Đã điền Performed by và Edited by; Reviewed by giữ nguyên "Nguyễn Văn Toàn".
- [ ] Ảnh (nếu có) đúng thư mục, đúng tên, dưới 1 MB, có chú thích.
- [ ] Đã xem preview Markdown, bảng và Mermaid hiển thị đúng.
- [ ] Đã gán M1 làm reviewer và kéo task sang In Review.

## 7. Review

Reviewer: Nguyễn Văn Toàn (M1). Gán M1 làm reviewer khi mở PR. M5 sẽ proofread và góp ý bằng comment.

Sửa theo góp ý xong thì comment lại trong PR để M1 biết mà duyệt tiếp.

## 8. Đề xuất bổ sung

<!-- Ghi ý tưởng của bạn ở đây (nằm trong 8 nhóm chức năng). Chỉ đưa vào bài sau khi M1 đồng ý. -->

-
