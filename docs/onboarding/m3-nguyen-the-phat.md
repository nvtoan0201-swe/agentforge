# Onboarding - M3 - Nguyễn Thế Phát

Chào Phát, đây là hướng dẫn riêng cho bạn trong Sprint 1 (PA1, 10/10 – 17/10/2026). Thông tin chung của nhóm nằm ở [README.md](README.md).

## 1. Vai trò của bạn

- **Vai trò:** UI/UX. Bạn dẫn dắt phần khảo sát app và thiết kế giao diện, chọn các mẫu UI/UX nhóm sẽ dùng.
- **Mảng kỹ thuật dẫn dắt lâu dài:** Frontend.
- **Người backup cho bạn:** M2 - Dương Văn Phước. Bạn cũng là backup của M5.

## 2. Đọc trước khi làm

Đọc kỹ mục **Định hướng sản phẩm** trong [README.md](README.md#định-hướng-sản-phẩm). Đây là nguồn chuẩn duy nhất về sản phẩm.

Phần liên quan trực tiếp đến bạn:

- Bạn khảo sát **Project Hunter**. Dự phòng là **BotGigs**, nhưng phải báo M1 trước khi đổi.
- Chú thích ảnh chỉ mô tả những gì thật sự thấy trên app, không suy diễn.
- Mẫu UI/UX được chọn phải phục vụ một trong **8 nhóm chức năng**, ví dụ khung chat thử agent (nhóm 5) hay màn hình thư viện skill (nhóm 4).
- Không đề xuất màn hình cho thứ nằm trong "Ngoài phạm vi", ví dụ chat realtime hay cửa hàng agent làm sẵn.

**Quy tắc bổ sung ý tưởng:** bạn được đề xuất thêm chi tiết nằm trong 8 nhóm chức năng, nhưng không thêm nhóm mới. Ghi đề xuất ở mục 8 cuối file này hoặc nhắn M1, chỉ đưa vào bài sau khi M1 đồng ý.

## 3. Task Sprint 1 của bạn

Mã Jira do Jira tự đánh. Bạn tự xem trên Jira và điền vào cột Jira key.

| Jira key | Summary | Start | Due |
|---|---|---|---|
| AF-__ | Register AI coding account and capture evidence | 10/10 | 12/10 |
| AF-__ | Survey Project Hunter: screenshots and captions | 11/10 | 13/10 |
| AF-__ | Write App Survey UI/UX patterns to adopt | 14/10 | 15/10 |

Nhớ: mở PR chậm nhất **một ngày trước hạn** của task.

## 4. Hướng dẫn từng task

### 4.1 Register AI coding account and capture evidence

- Đăng ký GitHub Student Developer Pack bằng email trường `@clc.fitus.edu.vn`, kích hoạt GitHub Copilot.
- Chụp ảnh thấy username và gói sinh viên đang hoạt động. Che thông tin nhạy cảm.
- Lưu tại `docs/management/evidence/ai-accounts/ai-account-nguyen-the-phat.png` (PNG, dưới 1 MB).
- **Đạt yêu cầu khi:** ảnh nhìn rõ username và gói sinh viên đang active, không lộ thông tin cá nhân, đúng tên file và thư mục.

### 4.2 Survey Project Hunter: screenshots and captions

- Vào [projecthunter.ai](https://projecthunter.ai) bằng tài khoản thật.
- **Chụp tối thiểu các màn hình sau:** trang chủ, đăng ký/đăng nhập, form đăng bounty, danh sách bounty, chi tiết bounty, phần nộp bài/đề xuất của developer, phần thanh toán/escrow, trang hồ sơ.
- Màn nào không vào được thì ghi rõ lý do (ví dụ "requires a paid account").
- **Thư mục ảnh:** `docs/requirements/app-survey/screenshots/project-hunter/`. Đặt tên theo thứ tự: `01-homepage.png`, `02-sign-up.png`, `03-post-bounty.png`... PNG, dưới 1 MB, che thông tin cá nhân.
- **File:** `docs/requirements/app-survey/app-survey.md`, mục `1.3 Screenshots`.
- Mỗi ảnh có một dòng chú thích ngay bên dưới: màn hình này là gì, tính năng hoạt động thế nào (theo mẫu trong [CONTRIBUTING.md](../../CONTRIBUTING.md#7-images-and-screenshots)). Đánh số `Figure 1.1`, `Figure 1.2`...
- **Nếu ngày 11/10 vẫn không đăng ký được Project Hunter thì báo M1 ngay** để đổi sang BotGigs.
- **Đạt yêu cầu khi:** đủ các màn hình trên (hoặc có lý do vì sao thiếu), ảnh hiển thị được trong preview, mỗi ảnh có chú thích mô tả đúng những gì thấy trên ảnh.

### 4.3 Write App Survey UI/UX patterns to adopt

- **File:** `docs/requirements/app-survey/app-survey.md`, mục `3.3 UI/UX Patterns We Will Adopt`.
- Chọn các mẫu từ **cả 2 app** (Project Hunter của bạn và Agent.ai của M4) phù hợp với 8 nhóm chức năng. Ví dụ: form đăng việc nhiều bước, thẻ hiển thị bounty, khung chat thử agent, màn hình quản lý thư viện skill.
- Mỗi mẫu nói rõ: lấy từ app nào (dẫn Figure), vì sao chọn, và **sẽ dùng ở màn hình nào của AgentForge**.
- Đọc ảnh và chú thích của M4 ở mục `2.3` trước khi viết.
- **Đạt yêu cầu khi:** mỗi mẫu dựa trên một ảnh có thật trong file, mỗi mẫu gắn với một màn hình thuộc 8 nhóm chức năng, không có màn hình nào ngoài phạm vi.

## 5. Prompt mẫu

Dán prompt vào Claude Code hoặc Copilot Chat đang mở trong repo, trên nhánh của task. Đọc kỹ kết quả trước khi giữ lại.

### 5.1 Register AI coding account and capture evidence

Đưa ảnh vào chat (hoặc để ảnh trong repo đúng đường dẫn) rồi mới chạy prompt.

```text
Read AGENTS.md and the 'Định hướng sản phẩm' section of docs/onboarding/README.md first. Stay within that product scope.

Task: check my AI account evidence screenshot before I open a PR. The image is attached, or it is at docs/management/evidence/ai-accounts/ai-account-nguyen-the-phat.png.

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

### 5.2 Survey Project Hunter: screenshots and captions

**Trước khi chạy prompt:** lưu ảnh vào `docs/requirements/app-survey/screenshots/project-hunter/` (hoặc đưa ảnh vào chat), rồi ghi vài dòng mô tả của bạn cho từng ảnh vào chỗ `<...>`. AI chỉ được viết dựa trên ảnh và mô tả của bạn.

```text
Read AGENTS.md and the 'Định hướng sản phẩm' section of docs/onboarding/README.md first. Stay within that product scope.

Task: in docs/requirements/app-survey/app-survey.md, fill in "### 1.3 Screenshots" for Project Hunter. The screenshots are in docs/requirements/app-survey/screenshots/project-hunter/ (or attached to this chat).

My notes for each screenshot:
- 01-homepage.png: <what I saw and did on this screen>
- 02-sign-up.png: <...>
- <add one line per screenshot>
Screens I could not access, with the reason: <screen - reason, or "none">

For each screenshot, write the image embed with a relative path and a caption line directly below it, numbered "Figure 1.1", "Figure 1.2" and so on. Each caption says what the screen is and how the feature works. After the screenshots, add one short sentence per screen I could not access, with my reason.

Constraints:
- Write captions only from what is visible in the screenshots and from my notes. Never infer or assume features of Project Hunter that are not shown. If something is unclear, leave a TODO note.
- Do not compare with AgentForge in this section, and do not include anything from the out-of-scope list: hosting or running agents on the platform, real payment gateways, custom code plugins from builders, real-time chat, source code export, a store of ready-made agents, model fine-tuning.
- Keep the line "> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _" directly under every ## and ### heading. Do not change the reviewer name.
- Do not rename, move or create image files. Do not commit or push.
- If you think something should be added, put it under a final heading 'Suggestions (not applied)' in your reply instead of adding it to the content.

Output format: one caption of 1-2 sentences per screenshot, clear, simple academic English, present tense.

List anything you were unsure about as TODO items.
```

> Nếu dùng ChatGPT/Claude bản web: dán mục "Định hướng sản phẩm" trong docs/onboarding/README.md vào trước prompt, vì AI web không đọc được repo.

### 5.3 Write App Survey UI/UX patterns to adopt

Chạy prompt sau khi cả bạn và M4 đã xong ảnh và chú thích.

```text
Read AGENTS.md and the 'Định hướng sản phẩm' section of docs/onboarding/README.md first. Stay within that product scope.

Task: in docs/requirements/app-survey/app-survey.md, write "### 3.3 UI/UX Patterns We Will Adopt". Do not change any other section.

Content:
- Choose UI/UX patterns from both Project Hunter (section 1.3) and Agent.ai (section 2.3), for example a multi-step request form, bounty cards, an agent test chat panel, or a skill library management screen.
- For each pattern, give: the pattern name, the source app and figure number, why it is useful, and the AgentForge screen where we will use it. Each AgentForge screen must belong to one of the 8 functional groups.
- Present the patterns as a table (Pattern, Source, Why we adopt it, AgentForge screen) followed by one short paragraph that summarizes the overall design direction.

Constraints:
- Use only patterns that are visible in the screenshots and captions in sections 1.3 and 2.3. Do not invent patterns or features of the surveyed apps.
- Use only the 8 functional groups, the 2 AI features and the scope defined in that section, including skills and the skill library in group 4. Do not add new functional groups.
- Do not include anything from the out-of-scope list: hosting or running agents on the platform, real payment gateways, custom code plugins from builders, real-time chat, source code export, a store of ready-made agents, model fine-tuning.
- If something is unknown, leave a TODO note.
- Keep the line "> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _" directly under every ## and ### heading. Do not change the reviewer name.
- Do not commit or push.
- If you think something should be added, put it under a final heading 'Suggestions (not applied)' in your reply instead of adding it to the content.

Output format: 5-8 patterns in the table, a summary paragraph of about 80-120 words, clear, simple academic English.

List anything you were unsure about as TODO items.
```

> Nếu dùng ChatGPT/Claude bản web: dán mục "Định hướng sản phẩm" trong docs/onboarding/README.md vào trước prompt, vì AI web không đọc được repo.

## 6. Checklist trước khi mở PR

- [ ] Task trên Jira đang ở In Progress, nhánh đặt tên `<type>/AF-<id>-<mô-tả>`.
- [ ] Mọi commit có mã Jira, ví dụ `docs: add Project Hunter screenshots (AF-__)`.
- [ ] Nội dung bám đúng Định hướng sản phẩm, không có mục nào trong "Ngoài phạm vi".
- [ ] Chú thích chỉ mô tả những gì thấy trên ảnh, không suy diễn.
- [ ] Ảnh đúng thư mục, tên viết thường có số thứ tự, PNG dưới 1 MB, không lộ thông tin cá nhân.
- [ ] Đã xóa mục "Suggestions (not applied)" và các ý AI tự thêm chưa được M1 đồng ý.
- [ ] Đã điền Performed by và Edited by; Reviewed by giữ nguyên "Nguyễn Văn Toàn".
- [ ] Đã xem preview Markdown, ảnh và bảng hiển thị đúng.
- [ ] Đã gán M1 làm reviewer và kéo task sang In Review.

## 7. Review

Reviewer: Nguyễn Văn Toàn (M1). Gán M1 làm reviewer khi mở PR. M5 sẽ proofread và góp ý bằng comment.

Sửa theo góp ý xong thì comment lại trong PR để M1 biết mà duyệt tiếp.

## 8. Đề xuất bổ sung

<!-- Ghi ý tưởng của bạn ở đây (nằm trong 8 nhóm chức năng). Chỉ đưa vào bài sau khi M1 đồng ý. -->

-
