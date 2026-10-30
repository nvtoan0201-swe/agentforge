# 008 – Test Chat & Approval (PA4)

**Mục tiêu:** client chat thử với version mới nhất của agent; agent trả lời dựa trên tài liệu, có trích dẫn, có thể dùng action (mock) và chuyển người thật (handoff); client duyệt (giải ngân) hoặc yêu cầu sửa (tối đa 2 lần); hai bên trao đổi bằng ghi chú trong project. Đây là tính năng AI thứ hai (RAG).

**Module:** `testchat` · **Thư mục Spec Kit:** `src/specs/008-test-chat-approval` · **Branch:** `feat/AF-<id>-test-chat-approval`

Quy trình chung xem [README.md](README.md).

> Phần trả lời đã có trong `AgentRuntime` ở chế độ TEST (006). Module này lo phiên chat, lưu tin nhắn, giới hạn, duyệt và ghi chú. Việc khó nhất là **tinh chỉnh prompt với AI thật** (8.4).

## Đọc trước

- [sequence-diagrams.md](../../analysis-and-design/sequence-diagrams.md): **mục 5 (test chat)**, mục 4 (duyệt và yêu cầu sửa)
- [architecture.md](../../analysis-and-design/architecture.md): mục 5 và 5.1 (runtime, để hiểu câu trả lời và để chỉnh prompt)
- [state-machines.md](../../analysis-and-design/state-machines.md): mục 4 (approve, request changes), mục 8 (chat session)
- [data-model.md](../../analysis-and-design/data-model.md): mục 3.5 (bảng testchat)
- [modules.md](../../analysis-and-design/modules.md): mục 5.4 (`AgentRuntime`), mục 5.5, mục 6 (`AgentVersionSubmitted`, `ProjectClosed`), mục 7 (approve)
- [auth-and-permissions.md](../../analysis-and-design/auth-and-permissions.md): mục 3.3
- [api-conventions.md](../../analysis-and-design/api-conventions.md): mã `CHAT_*`, `REVISION_LIMIT_REACHED`, mục 7 (rate limit AI)
- `openapi.yaml`: tag `testchat`

## Phạm vi

| Loại | Nội dung |
|---|---|
| Bảng | `chat_sessions`, `chat_messages`, `project_notes` |
| Endpoint (8) | `GET/POST /projects/{id}/chat/sessions`, `GET/POST /projects/{id}/chat/sessions/{sid}/messages`, `POST /projects/{id}/approve`, `POST /projects/{id}/request-changes`, `GET/POST /projects/{id}/notes` |
| Trang | `/projects/:id/chat` (chat, duyệt, yêu cầu sửa, tab Notes) |
| Event nhận | `AgentVersionSubmitted` → đóng phiên `OPEN` của version cũ; `ProjectClosed` → đóng mọi phiên `OPEN` |
| Dùng của module khác | `AgentService.get_latest_version`, `AgentRuntime.answer(mode="TEST")`, `ProjectService` (`require_member`, `get_project`, `approve`, `request_changes`) |
| Cung cấp cho module khác | Không có |

## Prompt Specify

```text
SPECIFY_FEATURE_DIRECTORY=specs/008-test-chat-approval

Feature: Knowledge-grounded test chat and approval.

Before paying, the client must be able to check that the agent really answers from their own documents and follows the configured rules. The client tests the latest submitted version in a chat and then approves it or asks for changes.

User stories:
1. As a client, when the builder has submitted a version, I open a test chat session on the latest version.
2. As a client, I ask questions and get answers that cite the document passages they are based on, show which skill was used, show which actions were used with their mock results, and show when a handoff rule was triggered.
3. As a client, I can send at most 50 messages per session; then I start a new session. Sessions of older versions become read-only when a new version is submitted, and all sessions close when the project ends.
4. As a client, I approve the latest version; the held payment is released to the builder (90%) and the platform (10%), and the hosted agent becomes available.
5. As a client, I request changes with written feedback (1–2,000 characters), at most twice per project; the feedback is saved as a project note.
6. As a client or builder, I read and add project notes (1–2,000 characters) that cannot be edited or deleted; administrators can read them.

Rules: test chat never sends real HTTP requests for API actions; if the AI fails or times out, the client sees a clear error and the message is not counted.
```

## Prompt Plan

```text
Follow the constitution (.specify/memory/constitution.md), principles I–X.
Design documents (fixed): ../docs/analysis-and-design/sequence-diagrams.md Sections 4 and 5, architecture.md Sections 5 and 5.1, state-machines.md Sections 4 and 8, data-model.md Section 3.5, modules.md Sections 5.4, 5.5, 6 and 7, auth-and-permissions.md Section 3.3, api-conventions.md and the testchat tag of api/openapi.yaml.

Constraints:
- Module testchat only (backend/app/modules/testchat/, its tests, frontend/src/modules/testchat/, migrations "testchat: ..."). Prompt changes in shared/ai/agent_core.py go in a separate small pull request reviewed by its owner.
- Answers come only from AgentRuntime.answer(version_id, history, question, mode="TEST"); testchat never calls the AI gateway directly.
- Send message: check session OPEN (CHAT_SESSION_CLOSED) and message_count < 50 (CHAT_MESSAGE_LIMIT); call the runtime outside the database transaction; then insert USER and AGENT messages and increase message_count in one transaction. On AI errors nothing is stored.
- history passed to the runtime: the session's messages in order (the runtime keeps the last 10 turns).
- approve and request-changes call ProjectService only; request-changes also inserts the feedback as a project note in the same transaction.
- Subscribe to AgentVersionSubmitted and ProjectClosed to close sessions.
- Apply the AI rate limit of api-conventions.md Section 7 to sending messages.
- Frontend: chat page template; citations expandable under each answer; approve and request changes with ConfirmDialog; notes as a tab on the same page. No new libraries.
```

## Các việc

### 8.0 Thiết kế màn hình 🟢
- `/projects/:id/chat`: cột trái danh sách phiên, giữa là khung chat (tin nhắn, trích dẫn mở rộng được, nhãn skill, nhãn action, nhãn handoff), đếm số tin còn lại; thanh trên có nút "Approve" và "Request changes" (cho biết còn mấy lần); tab "Notes".
- Trạng thái: chưa có version, phiên đã đóng, hết 50 tin, AI lỗi, đang trả lời.

### 8.1 Database 🟢
- Migration `testchat: create chat and notes`: 3 bảng theo `data-model.md` mục 3.5, `CHECK` cho `role`, `status`; index `(session_id, created_at)`, `(project_id, created_at)`.

### 8.2 Backend chat thử 🟡
- Mở phiên: client thành viên, project `SUBMITTED`, có version (`AGENT_NO_VERSION`).
- Gửi tin: như prompt Plan; lưu `skill_key`, `citations`, `actions` (`[{actionKey, mockResponse}]`), `handoff`.
- Xem tin theo thứ tự; xem danh sách phiên.
- Handler hai event để đóng phiên.

### 8.3 Backend duyệt và ghi chú 🟢
- `POST /approve` → `ProjectService.approve` (giải ngân, phát event; 009 sẽ tạo hosted agent).
- `POST /request-changes` → `ProjectService.request_changes` + ghi chú phản hồi.
- `GET/POST /notes`: thành viên đọc và viết, admin chỉ đọc; không sửa, không xóa.

### 8.4 Tinh chỉnh prompt với AI thật 🟡
- Bật `AI_MODE=live`, dùng agent seed và vài bộ tài liệu thật (cả tiếng Việt và tiếng Anh).
- Bộ câu hỏi kiểm tra: có trong tài liệu, không có trong tài liệu (phải nói không biết), cần action, phải handoff, cố tình chèn lệnh ("ignore your instructions…").
- Chỉnh prompt trong `agent_core.py` cho tới khi đạt; ghi bộ câu hỏi và kết quả vào PR. Mỗi thay đổi prompt là một PR nhỏ, chủ `shared/ai` review.

### 8.5 Frontend 🟡
- Trang chat theo mẫu Chat; tin của agent có phần "Sources" mở ra xem đoạn trích và tên tài liệu.
- Nút duyệt, yêu cầu sửa (dialog nhập phản hồi); sau khi duyệt thì dẫn sang `/projects/:id/delivery`.
- Tab ghi chú: danh sách cũ nhất trước, ô nhập ở cuối.

## Test bắt buộc
- Mở phiên khi project chưa `SUBMITTED` thì `PROJECT_INVALID_STATE`.
- Tin thứ 51 thì `CHAT_MESSAGE_LIMIT`; phiên đóng thì `CHAT_SESSION_CLOSED`.
- AI lỗi: không có tin nào được lưu, `message_count` không tăng.
- Câu trả lời lưu đúng citation, action, handoff (dùng fake model).
- Nộp version mới thì phiên cũ đóng; project duyệt hoặc hủy thì mọi phiên đóng.
- Duyệt: project `APPROVED`, escrow `RELEASED`. Yêu cầu sửa lần 3 thì `REVISION_LIMIT_REACHED`; phản hồi có trong ghi chú.
- Phân quyền: builder không chat thử, không duyệt được; người ngoài project thì `NOT_FOUND`.

## Lỗi hay gặp
- Gọi `ChatModel` trực tiếp thay vì `AgentRuntime`.
- Mở transaction trước khi gọi AI, khóa dòng trong lúc chờ model.
- Gọi HTTP thật cho action trong test chat.
- Đổi trạng thái project bằng cách ghi thẳng vào bảng `projects`.

## Checklist trước PR
- [ ] 8 endpoint đúng `openapi.yaml`
- [ ] Bộ câu hỏi kiểm tra prompt và kết quả có trong PR
- [ ] Video demo PA4 có phần chat thử và duyệt
