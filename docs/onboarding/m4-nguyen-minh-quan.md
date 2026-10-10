# Onboarding - M4 - Nguyễn Minh Quân

Chào Quân, đây là hướng dẫn riêng cho bạn trong Sprint 1 (PA1, 10/10 – 17/10/2026). Thông tin chung của nhóm nằm ở [README.md](README.md).

## 1. Vai trò của bạn

- **Vai trò:** AI / Technical. Bạn thiết kế các tính năng AI, runtime của agent và góp ý chọn công nghệ.
- **Mảng kỹ thuật dẫn dắt lâu dài:** AI, agent runtime.
- **Người backup cho bạn:** M1 - Nguyễn Văn Toàn. Bạn cũng là backup của M1.

## 2. Đọc trước khi làm

Đọc kỹ mục **Định hướng sản phẩm** trong [README.md](README.md#định-hướng-sản-phẩm). Đây là nguồn chuẩn duy nhất về sản phẩm.

Phần liên quan trực tiếp đến bạn:

- Sản phẩm có **đúng 2 tính năng AI**: AI brief generation và knowledge-grounded test chat (RAG) có chọn skill, handoff và API actions mock.
- Nhóm 4 (Agent Configuration) định nghĩa **skill**: mỗi skill có tên, "dùng khi nào", hướng dẫn riêng, tài liệu và action riêng; agent chỉ nạp skill khi câu hỏi liên quan.
- Bạn khảo sát **Agent.ai**. Chú thích ảnh chỉ mô tả những gì thật sự thấy, không suy diễn.
- Không mô tả host/chạy agent trên nền tảng hay fine-tune mô hình. Hai mục này nằm trong "Ngoài phạm vi".

**Quy tắc bổ sung ý tưởng:** bạn được đề xuất thêm chi tiết nằm trong 8 nhóm chức năng, nhưng không thêm nhóm mới và không thêm tính năng AI thứ ba. Ghi đề xuất ở mục 8 cuối file này hoặc nhắn M1, chỉ đưa vào bài sau khi M1 đồng ý.

## 3. Task Sprint 1 của bạn

Mã Jira do Jira tự đánh. Bạn tự xem trên Jira và điền vào cột Jira key.

| Jira key | Summary | Start | Due |
|---|---|---|---|
| AF-__ | Register AI coding account and capture evidence | 10/10 | 12/10 |
| AF-__ | Survey Agent.ai: screenshots and captions | 11/10 | 13/10 |
| AF-__ | Write Project Proposal: AI feature | 14/10 | 15/10 |

Nhớ: mở PR chậm nhất **một ngày trước hạn** của task.

## 4. Hướng dẫn từng task

### 4.1 Register AI coding account and capture evidence

- Đăng ký GitHub Student Developer Pack bằng email trường `@clc.fitus.edu.vn`, kích hoạt GitHub Copilot.
- Chụp ảnh thấy username và gói sinh viên đang hoạt động. Che thông tin nhạy cảm.
- Lưu tại `docs/management/evidence/ai-accounts/ai-account-nguyen-minh-quan.png` (PNG, dưới 1 MB).
- **Đạt yêu cầu khi:** ảnh nhìn rõ username và gói sinh viên đang active, không lộ thông tin cá nhân, đúng tên file và thư mục.

### 4.2 Survey Agent.ai: screenshots and captions

- Vào [agent.ai](https://agent.ai) bằng tài khoản thật.
- **Chụp tối thiểu các màn hình sau:** trang chủ/marketplace, chi tiết một agent, chạy một agent, màn hình tạo agent, cấu hình agent (prompt, công cụ), thêm kiến thức/dữ liệu, chạy thử khi đang tạo, hồ sơ builder.
- Màn nào không vào được thì ghi rõ lý do.
- **Thư mục ảnh:** `docs/requirements/app-survey/screenshots/agent-ai/`. Quy tắc đặt tên và chú thích giống M3: `01-homepage.png`, `02-agent-detail.png`... PNG, dưới 1 MB, che thông tin cá nhân.
- **File:** `docs/requirements/app-survey/app-survey.md`, mục `2.3 Screenshots`. Đánh số `Figure 2.1`, `Figure 2.2`...
- **Để ý thêm:** Agent.ai có cơ chế tương tự skill hoặc mô-đun dùng lại không? Viết một ghi chú ngắn bằng tiếng Anh (3–5 câu, dẫn số Figure nếu có) và gửi cho M2 trong nhóm chat để M2 viết phần so sánh. Không thấy thì ghi rõ là không thấy, đừng đoán.
- **Đạt yêu cầu khi:** đủ các màn hình trên (hoặc có lý do vì sao thiếu), ảnh hiển thị được trong preview, chú thích mô tả đúng những gì thấy trên ảnh, M2 đã nhận ghi chú về skill.

### 4.3 Write Project Proposal: AI feature

- **File:** `docs/requirements/project-proposal.md`, mục `4. AI Feature`.
- Mô tả **đúng 2 tính năng AI đã chốt**, mỗi tính năng một mục con:
  - AI brief generation.
  - Knowledge-grounded test chat (RAG) có chọn skill, handoff và API actions mock.
- **Với mỗi tính năng, trả lời 4 câu hỏi:**
  - Nó làm gì?
  - Người dùng nào được lợi?
  - Hoạt động thế nào ở mức khái niệm (gọi mô hình AI, chọn skill phù hợp, tìm đoạn tài liệu liên quan rồi mới trả lời)?
  - Vì sao đây là AI có giá trị thật, không phải gợi ý từ khóa đơn giản? (Đề bài nói rõ gợi ý từ khóa không được tính là tính năng AI.)
- Có thể thêm một sơ đồ Mermaid cho luồng AI.
- **Không mô tả hosting hay fine-tune.** Ghi chú hướng dẫn cũ trong file (ví dụ "test question generation", "smart builder matching") đã lỗi thời, đừng làm theo.
- Trao đổi với M2 để nhóm 2 và nhóm 5 trong Key Features khớp với phần bạn viết.
- **Đạt yêu cầu khi:** đúng 2 tính năng, mỗi tính năng trả lời đủ 4 câu hỏi, không có gì ngoài phạm vi, Mermaid (nếu có) hiển thị được.

### 4.4 Ghi chú cho PA2

Từ PA2 bạn sẽ phụ trách nghiên cứu RAG, cơ chế chọn skill và runtime đọc `agent.json`. Có thời gian thì đọc trước.

## 5. Prompt mẫu

Dán prompt vào Claude Code hoặc Copilot Chat đang mở trong repo, trên nhánh của task. Đọc kỹ kết quả trước khi giữ lại.

### 5.1 Register AI coding account and capture evidence

Đưa ảnh vào chat (hoặc để ảnh trong repo đúng đường dẫn) rồi mới chạy prompt.

```text
Read AGENTS.md and the 'Định hướng sản phẩm' section of docs/onboarding/README.md first. Stay within that product scope.

Task: check my AI account evidence screenshot before I open a PR. The image is attached, or it is at docs/management/evidence/ai-accounts/ai-account-nguyen-minh-quan.png.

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

### 5.2 Survey Agent.ai: screenshots and captions

**Trước khi chạy prompt:** lưu ảnh vào `docs/requirements/app-survey/screenshots/agent-ai/` (hoặc đưa ảnh vào chat), rồi ghi vài dòng mô tả của bạn cho từng ảnh vào chỗ `<...>`. AI chỉ được viết dựa trên ảnh và mô tả của bạn.

```text
Read AGENTS.md and the 'Định hướng sản phẩm' section of docs/onboarding/README.md first. Stay within that product scope.

Task: in docs/requirements/app-survey/app-survey.md, fill in "### 2.3 Screenshots" for Agent.ai. The screenshots are in docs/requirements/app-survey/screenshots/agent-ai/ (or attached to this chat).

My notes for each screenshot:
- 01-homepage.png: <what I saw and did on this screen>
- 02-agent-detail.png: <...>
- <add one line per screenshot>
Screens I could not access, with the reason: <screen - reason, or "none">

For each screenshot, write the image embed with a relative path and a caption line directly below it, numbered "Figure 2.1", "Figure 2.2" and so on. Each caption says what the screen is and how the feature works. After the screenshots, add one short sentence per screen I could not access, with my reason.

Then, in your reply only (not in the file), write a short note of 3-5 sentences for a teammate: does Agent.ai show anything similar to skills or reusable modules (a named capability with its own instructions, data and actions that can be reused across agents)? Cite figure numbers. If the screenshots and my notes do not show such a feature, say "Not observed" instead of guessing.

Constraints:
- Write captions and the note only from what is visible in the screenshots and from my notes. Never infer or assume features of Agent.ai that are not shown. If something is unclear, leave a TODO note.
- Do not compare with AgentForge in this section, and do not include anything from the out-of-scope list: hosting or running agents on the platform, real payment gateways, custom code plugins from builders, real-time chat, source code export, a store of ready-made agents, model fine-tuning.
- Keep the line "> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _" directly under every ## and ### heading. Do not change the reviewer name.
- Do not rename, move or create image files. Do not commit or push.
- If you think something should be added, put it under a final heading 'Suggestions (not applied)' in your reply instead of adding it to the content.

Output format: one caption of 1-2 sentences per screenshot, clear, simple academic English, present tense.

List anything you were unsure about as TODO items.
```

> Nếu dùng ChatGPT/Claude bản web: dán mục "Định hướng sản phẩm" trong docs/onboarding/README.md vào trước prompt, vì AI web không đọc được repo.

### 5.3 Write Project Proposal: AI feature

```text
Read AGENTS.md and the 'Định hướng sản phẩm' section of docs/onboarding/README.md first. Stay within that product scope.

Task: in docs/requirements/project-proposal.md, write "## 4. AI Feature". Do not change sections 1-3; another member writes them.

Content:
- Describe exactly the 2 AI features from the product scope, one subsection each:
  - "### 4.1 AI Brief Generation": turns a client's messy description into a clear structured brief (goal, required documents, sample questions, scope); the AI asks the client 2-3 follow-up questions first.
  - "### 4.2 Knowledge-Grounded Test Chat": during test chat, the agent picks the skill that matches the question, searches the documents the client uploaded, and only then answers; it can trigger human handoff rules and API actions in mock response mode.
- For each feature, explain: what it does; which users benefit (client, builder); how it works at a conceptual level (calling an AI model, selecting the relevant skill, retrieving relevant document passages before answering); and why it is real AI value rather than simple keyword suggestions.
- Optionally add one Mermaid flowchart for the test chat flow, with a caption line below it.
- The older guidance comment in this section (for example test question generation or smart builder matching) is outdated. Do not add those features.

Constraints:
- Use only the 8 functional groups, the 2 AI features and the scope defined in that section, including skills and the skill library in group 4. Do not add a third AI feature or new functional groups.
- Do not include anything from the out-of-scope list: hosting or running agents on the platform, real payment gateways, custom code plugins from builders, real-time chat, source code export, a store of ready-made agents, model fine-tuning.
- Do not name a specific AI provider or model, and do not invent numbers, benchmarks or references. If something is unknown, leave a TODO note.
- Keep the line "> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _" directly under every ## and ### heading. Do not change the reviewer name.
- Do not commit or push.
- If you think something should be added, put it under a final heading 'Suggestions (not applied)' in your reply instead of adding it to the content.

Output format: about 200-300 words per feature, clear, simple academic English, short paragraphs.

List anything you were unsure about as TODO items.
```

> Nếu dùng ChatGPT/Claude bản web: dán mục "Định hướng sản phẩm" trong docs/onboarding/README.md vào trước prompt, vì AI web không đọc được repo.

## 6. Checklist trước khi mở PR

- [ ] Task trên Jira đang ở In Progress, nhánh đặt tên `<type>/AF-<id>-<mô-tả>`.
- [ ] Mọi commit có mã Jira, ví dụ `docs: add Agent.ai screenshots (AF-__)`.
- [ ] Nội dung bám đúng Định hướng sản phẩm, không có mục nào trong "Ngoài phạm vi" (đặc biệt hosting và fine-tune).
- [ ] AI Feature có đúng 2 tính năng, mỗi tính năng trả lời đủ 4 câu hỏi.
- [ ] Chú thích chỉ mô tả những gì thấy trên ảnh, không suy diễn; đã gửi ghi chú về skill cho M2.
- [ ] Ảnh đúng thư mục, tên viết thường có số thứ tự, PNG dưới 1 MB, không lộ thông tin cá nhân.
- [ ] Đã xóa mục "Suggestions (not applied)" và các ý AI tự thêm chưa được M1 đồng ý.
- [ ] Đã điền Performed by và Edited by; Reviewed by giữ nguyên "Nguyễn Văn Toàn".
- [ ] Đã xem preview Markdown, ảnh và Mermaid hiển thị đúng.
- [ ] Đã gán M1 làm reviewer và kéo task sang In Review.

## 7. Review

Reviewer: Nguyễn Văn Toàn (M1). Gán M1 làm reviewer khi mở PR. M5 sẽ proofread và góp ý bằng comment.

Sửa theo góp ý xong thì comment lại trong PR để M1 biết mà duyệt tiếp.

## 8. Đề xuất bổ sung

<!-- Ghi ý tưởng của bạn ở đây (nằm trong 8 nhóm chức năng). Chỉ đưa vào bài sau khi M1 đồng ý. -->

-
