# Onboarding PA4 - M1 - Nguyễn Văn Toàn

Hướng dẫn riêng cho M1 trong Sprint 4 (PA4), 24/11 – 26/11/2026. Quy ước chung (chia việc, lịch, file, Spec Kit song song, sơ đồ kiến trúc) nằm ở [pa4-common.md](pa4-common.md). **Đọc file đó trước.** Đây là tài liệu nội bộ, không nộp.

## 1. Vai trò

- **Vai trò:** Team Lead / Scrum Master. Bạn chạy Spec Kit cho 008, code 008 backend và phần tải gói của 009, quay video và nộp bài.
- **Review và merge mọi PR** của M2–M5. PR của bạn do **M2 review**.
- Giữ hai mốc: Spec Kit 008 và 009 merge **tối 24/11**; **code freeze 12:00 26/11**.
- Mở đầu sprint: kết thúc sprint "Sprint 3 (PA3) 2" trên Jira (chuyển task chưa xong sang Sprint 4 hoặc đóng), rồi **Start sprint "Sprint 4 (PA4)"**.

## 2. Task

| Jira | Việc | Kết quả | Reviewer | Start | Due |
|---|---|---|---|---|---|
| AF-74 | Spec Kit 008 | `src/specs/008-test-chat-approval/` | M2 | 24/11 | **24/11 tối** |
| AF-76 | 008 backend | `src/backend/app/modules/testchat/` + test | M2 | 25/11 | 25/11 |
| AF-81 | 009 tải gói zip | `GET /projects/{id}/package`, `modules/delivery/package/` + test | M2 | 25/11 | 26/11 trưa |
| AF-87 | Video demo 008, 009 | Link YouTube (Unlisted) | M2 | 26/11 | 26/11 |
| AF-91 | Git log, đóng gói, nộp | `PA4-Group10.zip` | M2 | 26/11 | 26/11 |

## 3. AF-74: Spec Kit 008

### Đọc trước

1. [spec-kit.md](spec-kit.md), [code/008-testchat.md](code/008-testchat.md) **toàn bộ** (Prompt Specify và Prompt Plan dùng nguyên văn).
2. `src/.specify/memory/constitution.md`, `src/specs/007-administration/` (làm mẫu: cách chia phase theo Jira).
3. `docs/analysis-and-design/ui-design/README.md` mục 2 và 5, board `TestChat`.

### Làm thế nào

1. Nhánh `docs/AF-74-speckit-008`, mở Claude Code ở `src/`.
2. `/speckit-specify` với **Prompt Specify** của `code/008-testchat.md`. Kiểm tra `spec.md` có đủ 6 user story, giới hạn 50 tin, tối đa 2 lần yêu cầu sửa.
3. `/speckit-clarify` nếu có `[NEEDS CLARIFICATION]`; câu trả lời lấy từ tài liệu thiết kế.
4. `/speckit-plan` với **Prompt Plan** của `code/008-testchat.md` **cộng** prompt 7.1 bên dưới.
5. `/speckit-tasks` với prompt 7.2.
6. `/speckit-analyze`, sửa CRITICAL và HIGH. Commit cả thư mục, mở PR, gán M2, báo nhóm chat khi merge.

### Đạt yêu cầu khi

- 8 endpoint đúng `openapi.yaml`, 3 bảng `chat_sessions`, `chat_messages`, `project_notes`, testchat chỉ gọi `AgentRuntime` và `ProjectService`.
- `tasks.md` có đúng hai phase AF-76, AF-77, mỗi task có đường dẫn file.

## 4. AF-76: 008 backend

- Đợi AF-74 merge. Nhánh `feat/AF-76-testchat-backend`. Chạy `/speckit-implement Only the phase "AF-76 ..." in specs/008-test-chat-approval/tasks.md`.
- Đối chiếu với `code/008-testchat.md` mục 8.1–8.3 và **Test bắt buộc**. Chú ý: gọi `AgentRuntime.answer(mode="TEST")` **ngoài** transaction; AI lỗi thì không lưu gì; `approve` xong thì `ProjectApproved` được phát (009 tạo deployment).
- Mục 8.4 (chỉnh prompt với AI thật): chỉ làm nếu còn thời gian; nếu làm thì PR riêng sửa `shared/ai/agent_core.py`, M4 review.
- Chạy đủ lệnh ở `code/README.md` Bước 5, dán kết quả vào PR. **Merge trong 25/11** để M3 nối frontend với API thật.

## 5. AF-81: Gói zip

- Đợi PR migration của M2 (AF-78) merge. Nhánh `feat/AF-81-agent-package`. Chạy phase AF-81 trong `specs/009-delivery-reviews/tasks.md`.
- Theo `code/009-delivery.md` mục 9.5 và `architecture.md` mục 5.2. `run_agent.py` ghép từ `agent_core.py`, `protocol.py`, phần kiểm URL của `net.py` và `delivery/package/runner_cli.py`. `requirements.txt` lấy phiên bản trong `uv.lock`.
- Bắt buộc có test giải nén gói và chạy `run_agent.py --question "..."` với fake model. Kiểm tra zip không có key của nền tảng.
- Merge **trước 12:00 26/11**.

## 6. AF-87 và AF-91: Video và nộp bài

### Video (chiều 26/11, sau code freeze)

- DB sạch: `docker compose down -v && docker compose up -d db`, migrate, seed. Bật `AI_MODE=live` nếu có key nền tảng để câu trả lời thật; nếu không, nói rõ trong video là fake model.
- Kịch bản 8–10 phút, thuyết minh tiếng Anh:
  1. (30 giây) Spec Kit: mở `src/specs/008-...` và `009-...`, cho thấy `spec.md`, `plan.md`, `tasks.md` đã tick, thư mục test.
  2. 008: client mở test chat, hỏi câu có trong tài liệu (trích dẫn), câu không có (agent nói không biết), câu cần action (kết quả mock), câu kích hoạt handoff; yêu cầu sửa (ghi chú xuất hiện); builder nộp version mới, phiên cũ đóng; client duyệt, ví builder nhận 90%.
  3. 009: trang Delivery có link và mã widget; mở link ở cửa sổ ẩn danh và chat; dán widget vào một trang HTML tĩnh và chat; ví client bị trừ mỗi câu; tạm dừng thì khách thấy câu trung tính và client thấy lý do; đặt giới hạn ngày = 1 để thấy `DAILY_LIMIT`; đổi key thì link cũ hết tác dụng; xem hội thoại khách; tải gói zip và chạy `python run_agent.py --question ...`; client và builder viết review, điểm hiện ở trang builder.
- Không để lộ `.env`, API key trên màn hình. Up YouTube **Unlisted**, gửi link cho M5 (Sprint Review) và dán vào bài nộp.
- Tuỳ chọn: deploy bản mới lên AWS (CloudFront + EC2) trước khi quay để widget chạy trên HTTPS thật. Nếu deploy thì báo M2 để sơ đồ deployment khớp.

### Đóng gói (tối 26/11, sau khi M5 giao PDF)

- `git log --graph --date=short --pretty=format:'%h %ad %an %s' > git-log.txt` và chụp màn hình lịch sử GitHub.
- Thư mục `PA4-Group10/`: tài liệu `.md` và PDF (kiến trúc, `Changes.md`, use case đã sửa, báo cáo sprint 4, AI Usage Report), `src/` **không có** `node_modules`, `.venv`, `dist`, `__pycache__`, `.env`, `storage/`; `src/specs/008-...`, `009-...`; `git-log.txt`; file `video-link.md`.
- Nén `PA4-Group10.zip`, kiểm tra mở được, nộp.

## 7. Prompt mẫu

### 7.1 Thêm vào Prompt Plan (AF-74)

```text
Additional constraints for the frontend:
- /projects/:id/chat must match the approved TestChat board exactly: docs/analysis-and-design/ui-design/boards/TestChat.dc.html,
  preview in docs/analysis-and-design/ui-design/previews/. Follow docs/analysis-and-design/ui-design/README.md Sections 3 to 6.
- Reuse src/frontend/src/shared/ui and src/styles/board.css. One page stylesheet next to the page, scoped as .af .pg-testchat.
- The placeholder page src/frontend/src/modules/testchat/pages/TestChatPage.tsx already exists. Replace it; do not create new routes.
Additional constraints for tests:
- Generate backend tests in backend/tests/modules/testchat/ for every rule in "Test bắt buộc" of docs/onboarding/code/008-testchat.md, using the fake model.
- Generate frontend tests next to the page for the empty, closed-session, limit-reached and AI-error states.
```

### 7.2 Prompt cho /speckit-tasks (AF-74)

```text
SPECIFY_FEATURE_DIRECTORY=specs/008-test-chat-approval

Generate tasks.md for this plan. Two people implement it in parallel, so group the tasks into exactly these two phases after any shared setup, and put the Jira key in each phase title:
1. "AF-76 Backend: test chat, approval and notes" - migration "testchat: create chat and notes", models, the 8 endpoints, the AgentVersionSubmitted and ProjectClosed handlers, router registration, and all backend tests (guide sections 8.1 to 8.3 and "Test bắt buộc").
2. "AF-77 Frontend: /projects/:id/chat" - the chat page built from the TestChat board with sessions, messages, citations, skill, action and handoff labels, approve and request-changes dialogs, the Notes tab, api.ts and schemas.ts, and frontend tests (guide sections 8.0 and 8.5).
Each task names the exact file it touches. A task must not touch a file owned by the other phase.
Mark tasks that can run in parallel with [P]. Tests come before the implementation they cover.
```

## 8. Checklist riêng

- [ ] Đã start Sprint 4 trên Jira; Sprint Planning 24/11 có M5 ghi biên bản.
- [ ] AF-74 merge tối 24/11, báo nhóm chat.
- [ ] Review PR trong vòng 1–2 giờ; ưu tiên AF-75, PR migration của AF-78.
- [ ] 12:00 26/11 báo code freeze; sau đó chỉ merge sửa lỗi.
- [ ] Video có link, zip đã nộp, Jira đúng trạng thái.
