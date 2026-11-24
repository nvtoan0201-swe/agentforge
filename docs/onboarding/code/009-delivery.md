# 009 – Delivery & Reviews (PA4)

**Mục tiêu:** agent đã duyệt được nền tảng host. Client chia sẻ agent cho khách của mình bằng link chat công khai hoặc một dòng `<script>` widget, mỗi câu trả lời trừ tiền ảo trong ví client. Client tạm dừng, đổi cài đặt, đổi key, xem lượt dùng và hội thoại của khách. Client có thể tải gói zip để tự chạy bằng key riêng. Hai bên chấm sao và nhận xét nhau. Phần này cũng trả lời feedback PA2 về chi phí AI: ghi số token của mỗi câu trả lời và so giá bán với chi phí thật.

**Module:** `delivery` · **Thư mục Spec Kit:** `src/specs/009-delivery-reviews` · **Branch:** `feat/AF-<id>-<mo-ta>`

Quy trình chung xem [README.md](README.md). Chia việc và mốc thời gian xem [pa4-common.md](../pa4-common.md).

> Phần trả lời đã có trong `AgentRuntime` (chế độ `TEST`). Feature này thêm chế độ `LIVE`: action gọi HTTPS thật qua `shared/net.py`. Hai việc khó nhất là **trả lời khách đúng thứ tự kiểm tra và trừ tiền đúng một lần** (9.3) và **gói zip chạy được độc lập** (9.5).

## Đọc trước

- [sequence-diagrams.md](../../analysis-and-design/sequence-diagrams.md): **mục 7 (khách chat với agent host)**, mục 4 (duyệt và tải gói)
- [architecture.md](../../analysis-and-design/architecture.md): mục 5.1 (runtime), **5.2 (gói zip)**, **5.3 (chi phí AI, giới hạn token)**, ADR-007, ADR-009
- [state-machines.md](../../analysis-and-design/state-machines.md): **mục 7 (deployment, thứ tự 6 điều kiện)**
- [data-model.md](../../analysis-and-design/data-model.md): mục 3.7 (`deployments`, `visitor_conversations`, `visitor_messages`, `reviews`)
- [modules.md](../../analysis-and-design/modules.md): mục 3 (dòng `delivery`), mục 5.4 (`AgentRuntime`), mục 5.6 (`UsageService`), mục 6 (`ProjectApproved`), mục 7 (Answer a hosted message)
- [auth-and-permissions.md](../../analysis-and-design/auth-and-permissions.md): mục 3.3, **3.4, 4.1 (bảo vệ endpoint công khai)**
- [frontend-architecture.md](../../analysis-and-design/frontend-architecture.md): route `/projects/:id/delivery`, `/a/:publicKey`, **mục 3.1 (trang công khai và widget)**
- [api-conventions.md](../../analysis-and-design/api-conventions.md): mã `DEPLOYMENT_*`, `CONVERSATION_*`, `PACKAGE_NOT_AVAILABLE`, `REVIEW_ALREADY_SUBMITTED`, mục 7 (rate limit công khai)
- Vision Document mục 5.6 và 6.3 (luật gọi HTTP ra ngoài)
- `openapi.yaml`: tag `delivery`
- Board: `Delivery`, `PublicChat`, `BuilderPublic` (phần review)

## Phạm vi

| Loại | Nội dung |
|---|---|
| Bảng | `deployments`, `visitor_conversations`, `visitor_messages`, `reviews` |
| Endpoint (13) | Quản lý: `GET/PATCH /projects/{id}/deployment`, `POST /projects/{id}/deployment/rotate-key`, `GET /projects/{id}/deployment/conversations`, `GET /projects/{id}/deployment/conversations/{cid}/messages`. Công khai: `GET /public/agents/{publicKey}`, `POST /public/agents/{publicKey}/conversations`, `GET/POST /public/agents/{publicKey}/conversations/{cid}/messages`. Gói: `GET /projects/{id}/package`. Review: `GET/POST /projects/{id}/reviews`, `GET /users/{id}/reviews` |
| Trang | `/projects/:id/delivery` (link, mã widget, tạm dừng, cài đặt, lượt dùng, hội thoại khách, tải gói, viết review), `/a/:publicKey` (chat công khai, `?embed=1` cho widget), `dist/widget.js` |
| Event nhận | `ProjectApproved` → tạo deployment `ACTIVE` với `public_key` mới |
| Dùng của module khác | `ProjectService` (`require_member`, `get_project`), `AgentService` (`get_version`, `get_document_files`), `AgentRuntime.answer(mode="LIVE")`, `UsageService` (`can_pay`, `charge_answer`), `UserService.record_rating` |
| Cung cấp cho module khác | Không có |

## Prompt Specify

```text
SPECIFY_FEATURE_DIRECTORY=specs/009-delivery-reviews

Feature: Hosted agents, package download and reviews.

After approval the client needs the agent to work for their own customers without writing code, and must stay in control of what it costs. The platform hosts the approved version and charges each answer to the client's simulated wallet.

User stories:
1. As a client, after I approve a project, I see my hosted agent with a public chat link and a one-line widget code that I can copy.
2. As a client, I pause and resume the hosted agent, change its welcome message (up to 300 characters), its allowed website origins (up to 10) and its daily message limit, and rotate its public key so the old link and widget stop working.
3. As a client, I see usage (answers today, total answers, total charged, the last issue such as out of credit or daily limit reached) and read my visitors' conversations, including the ones where a handoff rule fired. Builders cannot read them.
4. As a visitor (the client's customer, no account), I open the link or the widget, start a conversation and ask questions; the agent answers from the client's documents, can call the configured live API actions and can hand off to a human. A reload continues the same conversation.
5. As a client, I am charged a fixed price per answer from my wallet; when the agent is paused, my balance is too low, or a daily limit is reached, visitors only see "This assistant is temporarily unavailable." and I see the exact reason.
6. As a client, I download the approved agent as a ZIP package (agent.json, knowledge, run_agent.py, requirements.txt, .env.example, README.md) and run it with my own AI provider key.
7. As a client or builder of an approved project, I rate the other member from 1 to 5 with an optional comment (up to 1,000 characters), once per project; everyone can read the reviews a user received.
8. As the platform team, we record the prompt and completion tokens of every hosted answer so the per-answer price can be compared with the real model cost.

Rules: a visitor answer is charged exactly once and only after the model has answered; if charging fails the answer is discarded; live API actions only call public https URLs with timeouts and size limits; the platform AI key is never sent to the browser or put in the package.
```

## Prompt Plan

```text
Follow the constitution (.specify/memory/constitution.md), principles I–X.
Design documents (fixed): ../docs/analysis-and-design/sequence-diagrams.md Sections 4 and 7, architecture.md Sections 5.1, 5.2 and 5.3 and ADR-007, ADR-009, state-machines.md Section 7, data-model.md Section 3.7, modules.md Sections 5.4, 5.6, 6 and 7, auth-and-permissions.md Sections 3.3, 3.4 and 4.1, frontend-architecture.md Sections 3 and 3.1, api-conventions.md (delivery codes, Section 7) and the delivery tag of api/openapi.yaml.

Constraints:
- Module delivery only (backend/app/modules/delivery/, its tests, frontend/src/modules/delivery/, frontend/src/widget/, migrations "delivery: ..."). LIVE mode in agents/service.py, the HTTPS client in shared/net.py and token usage in shared/ai/ are small separate changes reviewed by their owners.
- ProjectApproved handler creates one ACTIVE deployment per project with public_key "agt_" + 22 URL-safe random characters.
- Visitor message: check, in this order, deployment ACTIVE, origin allowed, conversation message_count < 50, answers_today < daily_message_limit (reset when usage_date is not today, UTC), global daily limit HOSTED_GLOBAL_DAILY_LIMIT, UsageService.can_pay(client, HOSTED_ANSWER_PRICE_CENTS). A failed check from the fourth on sets last_issue. Then call AgentRuntime.answer(mode="LIVE") outside the transaction. Then in one transaction: lock the deployment row, re-check the daily limits, UsageService.charge_answer, insert USER and AGENT messages (AGENT row with charged_cents and the token counts), update counters and clear last_issue. If the charge fails, discard the answer and return DEPLOYMENT_UNAVAILABLE.
- Conversation token: 256-bit random, only its SHA-256 hash stored; header X-Conversation-Token; wrong token returns CONVERSATION_NOT_FOUND.
- Public endpoints send no cookies and accept no Authorization header; rate limits 10 messages per minute per conversation and 30 per minute per IP.
- LIVE actions go through shared/net.py: https only, DNS resolved and private addresses blocked, no redirects, timeouts, 5 MB response limit; the response body of a live action is not stored.
- Token usage: the AI gateway returns prompt and completion tokens per call; the runtime sums them per answer; delivery stores them on the AGENT visitor message.
- Package: built on request for APPROVED projects only (PACKAGE_NOT_AVAILABLE), exactly as architecture.md Section 5.2; a test builds it from seed data and runs run_agent.py --question with the fake model.
- Reviews: APPROVED projects only, one per member per project (REVIEW_ALREADY_SUBMITTED); a client review of the builder also calls UserService.record_rating.
- Frontend: /projects/:id/delivery from the Delivery board, /a/:publicKey from the PublicChat board, widget.ts as in frontend-architecture.md Section 3.1. No new libraries.
```

## Các việc

### 9.1 Database và event 🟢 (AF-78, làm đầu tiên)
- Migration `delivery: create deployments, conversations and reviews`: 4 bảng theo `data-model.md` mục 3.7, thêm hai cột `prompt_tokens`, `completion_tokens` (int, null được) trên `visitor_messages`. `CHECK` cho `status`, `channel`, `role`, `rating`, `last_issue`; unique `project_id` và `public_key` của `deployments`, unique `token_hash`, unique `(project_id, reviewer_id)`; index `(deployment_id, last_message_at desc)`.
- Handler `ProjectApproved` → tạo deployment `ACTIVE`.
- Seed: một project `APPROVED` có deployment để demo.
- **Mở PR riêng cho phần này sáng 25/11** để AF-79 và AF-81 dựa vào.

### 9.2 Backend quản lý hosted agent 🟢 (AF-78)
- `GET /deployment`: link (`<PUBLIC_APP_URL>/a/<publicKey>`, biến `public_app_url` trong `shared/config.py`), mã widget, cài đặt, lượt dùng, `lastIssue`. Chỉ client thành viên, sau khi duyệt.
- `PATCH /deployment`: `status`, `welcomeMessage`, `allowedOrigins` (origin `https://...`, tối đa 10), `dailyMessageLimit` (1 đến `HOSTED_MAX_DAILY_LIMIT`).
- `POST /deployment/rotate-key`: key mới, key cũ trả `DEPLOYMENT_NOT_FOUND` ngay.
- `GET /deployment/conversations` (phân trang, mới nhất trước, có cờ handoff) và `.../{cid}/messages`.

### 9.3 Backend chat công khai 🔴 (AF-79)
- `GET /public/agents/{publicKey}`: tên, lời chào, `available` (không lộ lý do).
- `POST .../conversations`: `channel`, `parentOrigin`; kiểm `ACTIVE` và origin; trả `conversationId`, `conversationToken`.
- `GET/POST .../messages`: theo prompt Plan. Rate limit theo hội thoại và theo IP.
- `AgentRuntime` chế độ `LIVE` (`agents/service.py`) và HTTP client trong `shared/net.py`: chỉ `https`, chặn IP nội bộ, không theo redirect, timeout, giới hạn 5 MB, kết quả cắt 4.000 ký tự, lỗi thì trả `{"error": "unavailable"}` cho model.
- **Token:** `ChatResult` có thêm số token (`LiveChatModel` đọc `usage` từ phản hồi OpenAI-compatible; fake model trả số cố định), `agent_core` cộng dồn cho một câu trả lời, `AgentAnswer` mang số token ra ngoài. Gateway ghi log một dòng cho **mỗi** lần gọi bằng key nền tảng (tác vụ, số token, không có nội dung).
- **So giá:** `architecture.md` mục 5.3 đã có bảng **ước tính** (giá DeepSeek V4.1 Flash, kích thước prompt đo bằng `agent_core`): khoảng 0,1 cent một câu thường, tối đa khoảng 2,3 cent, đều dưới 5 cent. Việc còn lại: chạy 20–30 câu hỏi thật (`AI_MODE=live`) qua agent seed, lấy số token đã ghi, thêm số đo trung bình và lớn nhất vào bảng, bỏ dòng `TODO (AF-79)` (M1 review).

### 9.4 Backend review 🟢 (AF-78)
- `POST /projects/{id}/reviews`: project `APPROVED`, thành viên, mỗi người một lần; client chấm builder, builder chấm client; khi client chấm builder thì gọi `UserService.record_rating` để cập nhật điểm trung bình của builder.
- `GET /projects/{id}/reviews`, `GET /users/{id}/reviews` (mới nhất trước, phân trang).

### 9.5 Gói zip 🟡 (AF-81)
- `GET /projects/{id}/package`: client thành viên, project `APPROVED`, nếu không thì `PACKAGE_NOT_AVAILABLE`.
- Ghép `run_agent.py` từ `shared/ai/agent_core.py`, `shared/ai/protocol.py`, phần luật URL của `shared/net.py` và `modules/delivery/package/runner_cli.py`. `knowledge/index.json` chứa chunk, tên tài liệu, vector và tên model embedding.
- `.env.example` chỉ có tên biến `AI_BASE_URL`, `AI_API_KEY`, `AI_MODEL`. **Không bao giờ** có key của nền tảng.
- Test: tạo gói từ seed, giải nén vào thư mục tạm, chạy `run_agent.py --question` với fake model.

### 9.6 Frontend trang Delivery 🟡 (AF-78)
- `/projects/:id/delivery` theo board `Delivery`: thẻ link và mã widget (nút copy), công tắc tạm dừng, form cài đặt, thẻ lượt dùng và `lastIssue`, nút đổi key (ConfirmDialog), danh sách hội thoại khách, nút tải gói, form review.
- Builder chỉ thấy phần review (không thấy hosted agent, không thấy hội thoại).

### 9.7 Frontend chat công khai và widget 🟡 (AF-80)
- `/a/:publicKey` theo board `PublicChat`. API client riêng, **không** gửi `Authorization`, không cookie. Lưu `conversationId` và token trong `localStorage` theo `publicKey`. Trích dẫn hiện "Source: tên file". Lỗi `DEPLOYMENT_UNAVAILABLE` thì hiện câu trung tính; `CONVERSATION_MESSAGE_LIMIT` thì mời bắt đầu hội thoại mới.
- `?embed=1` ẩn header; `origin` lấy từ query để gửi `parentOrigin`.
- `src/widget/widget.ts`: nút tròn góc phải dưới, bấm thì mở iframe `/a/:publicKey?embed=1&origin=<origin trang>`. Không gọi API, không import thư viện. `npm run build` phải sinh `dist/widget.js`.
- Trang thử widget: một file HTML tĩnh ngoài repo có dòng `<script ... data-agent="agt_...">` để quay video.

## Test bắt buộc
- Duyệt project thì có đúng một deployment `ACTIVE`.
- Thứ tự 6 điều kiện của `state-machines.md` mục 7: tạm dừng, origin sai, hội thoại đủ 50, hết giới hạn ngày của agent, hết giới hạn toàn nền tảng, ví không đủ tiền. Mỗi trường hợp trả đúng mã và đúng `last_issue`.
- Trả lời thành công: ví client giảm đúng giá, nền tảng nhận `USAGE_REVENUE`, có 2 tin nhắn, bộ đếm tăng, token được lưu.
- Model lỗi: không trừ tiền, không lưu tin. Trừ tiền thất bại ở bước cuối: câu trả lời bị bỏ.
- Hai tin gửi đồng thời khi chỉ còn 1 lượt trong ngày: chỉ một tin được trả lời.
- Token sai thì `CONVERSATION_NOT_FOUND`; key đã đổi thì `DEPLOYMENT_NOT_FOUND`.
- `shared/net.py`: `http://`, `localhost`, `10.x`, `169.254.169.254`, redirect, phản hồi quá 5 MB đều bị chặn.
- Gói: project chưa duyệt thì `PACKAGE_NOT_AVAILABLE`; zip đủ 6 mục, không chứa key; `run_agent.py --question` chạy được với fake model.
- Review lần hai thì `REVIEW_ALREADY_SUBMITTED`; điểm trung bình builder cập nhật.
- Phân quyền: builder không xem được hosted agent và hội thoại khách; người ngoài project thì `NOT_FOUND`.

## Lỗi hay gặp
- Mở transaction rồi mới gọi model, khóa dòng deployment trong lúc chờ AI.
- Trừ tiền trước khi model trả lời, hoặc trừ hai lần khi client bấm gửi hai lần.
- Báo cho khách lý do thật ("client hết tiền"). Khách chỉ thấy câu trung tính.
- Gọi `requests`/`httpx` trực tiếp cho action thay vì `shared/net.py`.
- Lưu body phản hồi của action thật vào DB.
- Trang công khai dùng API client chung (gửi kèm token của người đang đăng nhập).

## Checklist trước PR
- [ ] Endpoint của phần mình đúng `openapi.yaml`
- [ ] Không đọc hay ghi bảng `wallets`, `transactions`, `projects` trực tiếp
- [ ] Số đo token thật đã thêm vào bảng ước tính ở `architecture.md` mục 5.3 (AF-79)
- [ ] Video demo PA4 có phần link, widget, trừ tiền, hết hạn mức, tải gói, review
