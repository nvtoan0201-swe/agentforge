# Onboarding - M5 - Bế Trọng Cường

Chào Cường, đây là hướng dẫn riêng cho bạn trong Sprint 1 (PA1, 10/10 – 17/10/2026). Thông tin chung của nhóm nằm ở [README.md](README.md).

## 1. Vai trò của bạn

- **Vai trò:** Documentation / QA. Bạn giữ chuẩn tài liệu, viết biên bản họp, proofread mọi tài liệu nộp bài và xuất PDF. Sau này bạn dẫn dắt test plan.
- **Mảng kỹ thuật dẫn dắt lâu dài:** Testing.
- **Người backup cho bạn:** M3 - Nguyễn Thế Phát. Bạn cũng là backup của M2.

## 2. Đọc trước khi làm

Đọc kỹ mục **Định hướng sản phẩm** trong [README.md](README.md#định-hướng-sản-phẩm). Đây là nguồn chuẩn duy nhất về sản phẩm.

Phần liên quan trực tiếp đến bạn:

- Khi proofread, bạn là người canh **phạm vi**: nội dung phải dùng đúng 8 nhóm chức năng và 2 tính năng AI.
- Thuộc danh sách **"Ngoài phạm vi"**: host/chạy agent trên nền tảng, cổng thanh toán thật, plugin code tự viết, chat realtime, xuất source code, cửa hàng agent làm sẵn, fine-tune mô hình. Thấy mục nào trong đây xuất hiện trong bài thì comment ngay.
- Bạn là **người proofread, không phải người duyệt**. M1 duyệt và merge mọi PR.

**Quy tắc bổ sung ý tưởng:** bạn được đề xuất thêm chi tiết nằm trong 8 nhóm chức năng, nhưng không thêm nhóm mới. Ghi đề xuất ở mục 8 cuối file này hoặc nhắn M1, chỉ đưa vào bài sau khi M1 đồng ý. Khi proofread, nếu thấy ai tự thêm tính năng chưa được M1 đồng ý thì comment nhắc.

## 3. Task Sprint 1 của bạn

Mã Jira do Jira tự đánh. Bạn tự xem trên Jira và điền vào cột Jira key.

| Jira key | Summary | Start | Due |
|---|---|---|---|
| AF-__ | Register AI coding account and capture evidence | 10/10 | 12/10 |
| AF-__ | Write Sprint 1 planning minutes | 10/10 | 10/10 |
| AF-__ | Write Sprint 1 scrum meeting minutes | 12/10 | 15/10 |
| AF-__ | Proofread all PA1 documents | 13/10 | 15/10 |
| AF-__ | Write Sprint 1 review minutes | 16/10 | 16/10 |
| AF-__ | Export PA1 documents to PDF | 16/10 | 16/10 |

Nhớ: mở PR chậm nhất **một ngày trước hạn** của task. Với task bắt đầu và kết thúc trong cùng một ngày (biên bản planning, biên bản review, xuất PDF), mở PR ngay trong ngày đó.

## 4. Hướng dẫn từng task

### 4.1 Register AI coding account and capture evidence

- Đăng ký GitHub Student Developer Pack bằng email trường `@clc.fitus.edu.vn`, kích hoạt GitHub Copilot.
- Chụp ảnh thấy username và gói sinh viên đang hoạt động. Che thông tin nhạy cảm.
- Lưu tại `docs/management/evidence/ai-accounts/ai-account-be-trong-cuong.png` (PNG, dưới 1 MB).
- **Đạt yêu cầu khi:** ảnh nhìn rõ username và gói sinh viên đang active, không lộ thông tin cá nhân, đúng tên file và thư mục.

### 4.2 Biên bản họp (planning, scrum, review)

Ba biên bản làm theo mẫu WeeklyReports của môn. File của Sprint 1 đã được tạo sẵn từ template trong `docs/management/templates/`.

- **Viết biên bản ngay trong ngày họp.** Trong buổi họp, ghi chú thô (tiếng Việt cũng được), họp xong thì dùng prompt để sắp xếp vào template bằng tiếng Anh.
- **Ảnh** (ảnh cuộc họp, ảnh board Jira) lưu tại `docs/management/sprint-1/images/`, ví dụ `2026-10-10-sprint-planning-jira-board.png`.

**Write Sprint 1 planning minutes** - `docs/management/sprint-1/sprint-planning.md`:

- Có mặt / vắng mặt.
- Mục tiêu sprint.
- Danh sách task đã ưu tiên và giao: Jira key, task, người làm, hạn.
- Ảnh board Jira.

**Write Sprint 1 scrum meeting minutes** - `docs/management/sprint-1/scrum-meetings.md`:

- **Một file cho cả 2 buổi** (12/10 và 15/10). **Buổi mới nhất nằm trên cùng.**
- Mỗi buổi bắt đầu bằng dòng `=========== DD/MM, Sprint 1 ===========`.
- Buổi đầu tiên thay khối mẫu đang có trong file. Buổi thứ hai chép khối mẫu từ `docs/management/templates/scrum-meetings.md` và đặt **phía trên** buổi đầu.
- Mỗi buổi gồm: có mặt / vắng mặt; với từng người: Completed tasks, To-do tasks, Issues/Obstacles; Actions; Summary; ảnh Jira.

**Write Sprint 1 review minutes** - `docs/management/sprint-1/sprint-review.md`:

- What Went Well, What Went Wrong, What Problems and What Caused Them, What Can Be Done Differently in the Next Sprint, Lessons Learned.
- Ảnh board Jira cuối sprint.

**Đạt yêu cầu khi:** đủ mọi mục của template, nội dung đúng như những gì đã diễn ra trong buổi họp, mã Jira khớp với board, ảnh hiển thị được.

### 4.3 Proofread all PA1 documents

Với **mỗi PR** tài liệu PA1, kiểm tra theo checklist sau:

1. **Tiếng Anh:** chính tả, ngữ pháp, câu rõ ràng, giọng học thuật đơn giản.
2. **Dòng dưới heading:** mọi `##` và `###` đều có dòng `> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _`. `Reviewed by` phải là "Nguyễn Văn Toàn".
3. **Bám định hướng sản phẩm:** đúng 8 nhóm chức năng và 2 tính năng AI; **không có mục nào trong "Ngoài phạm vi"**; không có tính năng tự thêm chưa được M1 đồng ý; không còn mục "Suggestions (not applied)".
4. **Ảnh:** hiển thị được, đúng thư mục, tên viết thường có số thứ tự, dưới 1 MB, mỗi ảnh có chú thích, không lộ thông tin cá nhân.
5. **Mermaid:** sơ đồ hiển thị được trong preview, không lỗi cú pháp, có chú thích.
6. **Định dạng:** heading đúng cấp, bảng không vỡ, link nội bộ đúng.

Cách góp ý:

- **Góp ý bằng comment trong PR**, ghi rõ file và dòng.
- **Không tự sửa nội dung của người khác.**
- **Không bấm Approve.** M1 là người duyệt.
- Sau khi người viết sửa và comment lại, xem lại phần đã sửa.

**Đạt yêu cầu khi:** mọi PR tài liệu PA1 đều có comment proofread của bạn (hoặc comment "No issues found") trước hạn 15/10.

### 4.4 Export PA1 documents to PDF

- Chỉ xuất sau khi M1 đã merge các tài liệu vào `main`. Kéo `main` mới nhất trước khi xuất.
- Dùng VS Code với extension **Markdown PDF** hoặc **Markdown Preview Enhanced** (cách dùng xem [README.md của repo](../../README.md#exporting-markdown-to-pdf)).
- Kiểm tra Mermaid và ảnh hiển thị đúng trong PDF.
- Lưu PDF vào `submissions/PA1/`.
- **Giao M1 trước tối 16/10.**
- **Đạt yêu cầu khi:** đủ PDF của các tài liệu PA1, mở được, sơ đồ và ảnh hiển thị đúng, nằm đúng thư mục.

## 5. Prompt mẫu

Dán prompt vào Claude Code hoặc Copilot Chat đang mở trong repo, trên nhánh của task. Đọc kỹ kết quả trước khi giữ lại.

### 5.1 Register AI coding account and capture evidence

Đưa ảnh vào chat (hoặc để ảnh trong repo đúng đường dẫn) rồi mới chạy prompt.

```text
Read AGENTS.md and the 'Định hướng sản phẩm' section of docs/onboarding/README.md first. Stay within that product scope.

Task: check my AI account evidence screenshot before I open a PR. The image is attached, or it is at docs/management/evidence/ai-accounts/ai-account-be-trong-cuong.png.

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

### 5.2 Write Sprint 1 planning minutes

Dán ghi chú thô của buổi họp vào chỗ `<...>` rồi mới chạy prompt.

```text
Read AGENTS.md and the 'Định hướng sản phẩm' section of docs/onboarding/README.md first. Stay within that product scope.

Task: fill in docs/management/sprint-1/sprint-planning.md (Sprint 1 Planning, 10/10/2026) from my raw meeting notes below. Keep the existing template structure and headings.

My raw notes (may be in Vietnamese):
<paste attendance, sprint goal, prioritized task list with Jira key / task / assignee / due date, decisions>

Jira board screenshot file name: <for example images/2026-10-10-sprint-planning-jira-board.png>

Constraints:
- Only organize my notes into the template and translate them into English. Do not add any meeting content, task, decision, name or date that is not in my notes. If a template field has no matching note, leave a TODO note there.
- Copy Jira keys, task summaries and dates exactly as written in my notes.
- Use only the product scope in that section. Do not include anything from the out-of-scope list: hosting or running agents on the platform, real payment gateways, custom code plugins from builders, real-time chat, source code export, a store of ready-made agents, model fine-tuning.
- Keep the line "> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _" directly under every ## and ### heading. Do not change the reviewer name.
- Do not commit or push.
- If you think something should be added, put it under a final heading 'Suggestions (not applied)' in your reply instead of adding it to the content.

Output format: the filled-in template, short sentences, clear, simple academic English; sprint goal in 1-2 sentences.

List anything you were unsure about as TODO items.
```

> Nếu dùng ChatGPT/Claude bản web: dán mục "Định hướng sản phẩm" trong docs/onboarding/README.md vào trước prompt, vì AI web không đọc được repo.

### 5.3 Write Sprint 1 scrum meeting minutes

Chạy prompt một lần sau mỗi buổi scrum (12/10 và 15/10). Dán ghi chú thô vào chỗ `<...>`.

```text
Read AGENTS.md and the 'Định hướng sản phẩm' section of docs/onboarding/README.md first. Stay within that product scope.

Task: add the scrum meeting of <DD/MM> to docs/management/sprint-1/scrum-meetings.md from my raw notes below.
- If the file still contains only the empty template block, fill in that block.
- Otherwise, copy the meeting block from docs/management/templates/scrum-meetings.md and place the new meeting ABOVE the existing meetings, so the newest meeting is at the top.
- The meeting block starts with the line "=========== <DD/MM>, Sprint 1 ===========".

My raw notes (may be in Vietnamese):
<paste attendance; for each member: completed tasks, to-do tasks, issues/obstacles; actions; summary>

Jira screenshot file name: <for example images/2026-10-12-scrum-jira-board.png>

Constraints:
- Only organize my notes into the template and translate them into English. Do not add any meeting content, task, issue, action, name or date that is not in my notes. If a field has no matching note, leave a TODO note there.
- Copy Jira keys exactly as written in my notes.
- Do not change earlier meetings in the file.
- Use only the product scope in that section. Do not include anything from the out-of-scope list: hosting or running agents on the platform, real payment gateways, custom code plugins from builders, real-time chat, source code export, a store of ready-made agents, model fine-tuning.
- Keep the line "> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _" directly under every ## and ### heading. Do not change the reviewer name.
- Do not commit or push.
- If you think something should be added, put it under a final heading 'Suggestions (not applied)' in your reply instead of adding it to the content.

Output format: the filled-in meeting block, short bullet items for status reports, a 1-2 sentence summary, clear, simple academic English.

List anything you were unsure about as TODO items.
```

> Nếu dùng ChatGPT/Claude bản web: dán mục "Định hướng sản phẩm" trong docs/onboarding/README.md vào trước prompt, vì AI web không đọc được repo.

### 5.4 Proofread all PA1 documents

Checkout nhánh của PR cần proofread rồi chạy prompt. Dán kết quả thành comment trong PR.

```text
Read AGENTS.md and the 'Định hướng sản phẩm' section of docs/onboarding/README.md first. Stay within that product scope.

Task: proofread the Markdown files changed on this branch compared to main (use git diff main...HEAD). Report problems only; do not fix them.

Check each changed file against this checklist:
1. English: spelling, grammar, unclear sentences, tone (clear, simple academic English).
2. Under every ## and ### heading, the first line is "> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _" with Performed by and Edited by filled in, and Reviewed by is exactly "Nguyễn Văn Toàn".
3. Product scope: content uses only the 8 functional groups and the 2 AI features (including skills and the skill library in group 4); nothing from the out-of-scope list appears (hosting or running agents on the platform, real payment gateways, custom code plugins from builders, real-time chat, source code export, a store of ready-made agents, model fine-tuning); no new functional groups; no leftover "Suggestions (not applied)" section.
4. Images: every image path exists, file names are lowercase with hyphens and a numbered prefix, PNG under 1 MB, and each image has a caption line directly below it.
5. Mermaid: every diagram has valid syntax and a caption.
6. Formatting: heading levels, tables, internal links.

Constraints:
- Do not edit, create or delete any file. Do not commit or push.
- Do not invent problems. Report only issues you can point to in the files.
- If you think something should be added, put it under a final heading 'Suggestions (not applied)' in your reply instead of adding it to the content.

Output format: a list grouped by file; each item gives the line number, the checklist number, the problem and a suggested fix, in clear, simple English, ready to paste as PR comments. If a file has no issues, write "No issues found".

List anything you were unsure about as TODO items.
```

> Nếu dùng ChatGPT/Claude bản web: dán mục "Định hướng sản phẩm" trong docs/onboarding/README.md vào trước prompt, vì AI web không đọc được repo.

### 5.5 Write Sprint 1 review minutes

Dán ghi chú thô của buổi review vào chỗ `<...>` rồi mới chạy prompt.

```text
Read AGENTS.md and the 'Định hướng sản phẩm' section of docs/onboarding/README.md first. Stay within that product scope.

Task: fill in docs/management/sprint-1/sprint-review.md (Sprint 1 Review, 16/10/2026) from my raw meeting notes below. Keep the existing template structure and headings: What Went Well, What Went Wrong, What Problems and What Caused Them, What Can Be Done Differently in the Next Sprint, Lessons Learned, and the Jira board screenshot at sprint end.

My raw notes (may be in Vietnamese):
<paste attendance and the team's points for each heading>

Jira board screenshot file name: <for example images/2026-10-16-sprint-review-jira-board.png>

Constraints:
- Only organize my notes into the template and translate them into English. Do not add any opinion, problem, cause, lesson, name or date that is not in my notes. If a heading has no matching note, leave a TODO note there.
- Use only the product scope in that section. Do not include anything from the out-of-scope list: hosting or running agents on the platform, real payment gateways, custom code plugins from builders, real-time chat, source code export, a store of ready-made agents, model fine-tuning.
- Keep the line "> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _" directly under every ## and ### heading. Do not change the reviewer name.
- Do not commit or push.
- If you think something should be added, put it under a final heading 'Suggestions (not applied)' in your reply instead of adding it to the content.

Output format: short bullet points under each heading, clear, simple academic English.

List anything you were unsure about as TODO items.
```

> Nếu dùng ChatGPT/Claude bản web: dán mục "Định hướng sản phẩm" trong docs/onboarding/README.md vào trước prompt, vì AI web không đọc được repo.

### 5.6 Export PA1 documents to PDF

AI không tự xuất PDF được. Prompt này nhờ AI kiểm tra trước khi bạn xuất bằng VS Code.

```text
Read AGENTS.md and the 'Định hướng sản phẩm' section of docs/onboarding/README.md first. Stay within that product scope.

Task: before I export the PA1 documents to PDF, check that they are ready. The files are:
- docs/requirements/project-proposal.md
- docs/requirements/app-survey/app-survey.md
- docs/management/team-contract.md
- docs/management/sprint-1/sprint-planning.md
- docs/management/sprint-1/scrum-meetings.md
- docs/management/sprint-1/sprint-review.md

For each file, check:
- every image path exists and every image has a caption;
- every Mermaid block has valid syntax;
- no TODO notes, empty placeholders ("_", "YYYY-MM-DD", "AF-_") or guidance-only sections remain in the visible content;
- the line "> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _" is under every ## and ### heading, with Performed by and Edited by filled in and Reviewed by exactly "Nguyễn Văn Toàn";
- nothing from the out-of-scope list appears: hosting or running agents on the platform, real payment gateways, custom code plugins from builders, real-time chat, source code export, a store of ready-made agents, model fine-tuning.
Then give me the list of PDF file names to create in submissions/PA1/ (one per document, same base name).

Constraints:
- Do not edit, create or delete any file. Do not commit or push.
- Do not invent problems. Report only issues you can point to in the files.
- If you think something should be added, put it under a final heading 'Suggestions (not applied)' in your reply instead of adding it to the content.

Output format: a checklist per file (ready / not ready, with line numbers for each problem), then the list of PDF names, in clear, simple English.

List anything you were unsure about as TODO items.
```

> Nếu dùng ChatGPT/Claude bản web: dán mục "Định hướng sản phẩm" trong docs/onboarding/README.md vào trước prompt, vì AI web không đọc được repo.

## 6. Checklist trước khi mở PR

- [ ] Task trên Jira đang ở In Progress, nhánh đặt tên `<type>/AF-<id>-<mô-tả>`.
- [ ] Mọi commit có mã Jira, ví dụ `docs: add sprint 1 planning minutes (AF-__)`.
- [ ] Biên bản chỉ ghi những gì đã diễn ra trong buổi họp, mã Jira khớp với board.
- [ ] Scrum meetings: buổi mới nhất nằm trên cùng, mỗi buổi bắt đầu bằng dòng `=========== DD/MM, Sprint 1 ===========`.
- [ ] Ảnh đúng thư mục `docs/management/sprint-1/images/`, tên viết thường, PNG dưới 1 MB, có chú thích.
- [ ] Đã xóa mục "Suggestions (not applied)" và các ý AI tự thêm.
- [ ] Đã điền Performed by và Edited by; Reviewed by giữ nguyên "Nguyễn Văn Toàn".
- [ ] Đã xem preview Markdown, ảnh và bảng hiển thị đúng.
- [ ] Đã gán M1 làm reviewer và kéo task sang In Review.

## 7. Review

Reviewer: Nguyễn Văn Toàn (M1). Gán M1 làm reviewer khi mở PR. M5 sẽ proofread và góp ý bằng comment.

Với PR của chính bạn, hãy tự soát lại theo checklist proofread ở mục 4.3 trước khi mở PR. Sửa theo góp ý xong thì comment lại trong PR để M1 biết mà duyệt tiếp.

## 8. Đề xuất bổ sung

<!-- Ghi ý tưởng của bạn ở đây (nằm trong 8 nhóm chức năng). Chỉ đưa vào bài sau khi M1 đồng ý. -->

-
