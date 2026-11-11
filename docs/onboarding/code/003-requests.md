# 003 – AI-assisted Request Posting

**Mục tiêu:** client mô tả nhu cầu bằng lời, AI hỏi lại 2–3 câu, client trả lời, AI sinh brief có cấu trúc; client sửa brief, đặt ngân sách và hạn chót, rồi đăng để builder xem. Đây là tính năng AI thứ nhất.

**Module:** `requests` · **Branch:** `feat/AF-<id>-request-posting`

Quy trình chung xem [README.md](README.md).

## Đọc trước

- [003-requests.md](../../requirements/use-cases/003-requests.md): use case, AI failure flow và traceability
- [003-requests-tests.md](../../test/003-requests-tests.md) và [002-005-test-fixtures.md](../../test/002-005-test-fixtures.md): fixture, quyền và test xuyên module
- [state-machines.md](../../analysis-and-design/state-machines.md): mục 2 (Request)
- [data-model.md](../../analysis-and-design/data-model.md): mục 3.2 (`requests`), mục 6 (seed)
- [sequence-diagrams.md](../../analysis-and-design/sequence-diagrams.md): mục 2 (tạo request với AI)
- [architecture.md](../../analysis-and-design/architecture.md): mục 5 (AI gateway, cách lấy JSON)
- [modules.md](../../analysis-and-design/modules.md): mục 5.2 (`RequestService`)
- [auth-and-permissions.md](../../analysis-and-design/auth-and-permissions.md): mục 3.2
- [api-conventions.md](../../analysis-and-design/api-conventions.md): mục 3 (lọc, tìm kiếm), mục 5.2 các mã `REQUEST_*`, mục 7 (rate limit cho endpoint AI)
- `openapi.yaml`: tag `requests`, schema `Brief`, `FollowUpItem`

## Phạm vi

| Loại | Nội dung |
|---|---|
| Bảng | `requests` |
| Endpoint (7) | `POST /requests`, `GET /requests`, `GET /requests/{id}`, `PATCH /requests/{id}`, `POST /requests/{id}/answers`, `POST /requests/{id}/publish`, `POST /requests/{id}/cancel` |
| Trang | `/requests`, `/requests/new`, `/requests/:id` |
| Cung cấp cho module khác | `RequestService` (`get_request`, `require_published`, `mark_assigned`, `add_proposal`, `remove_proposal`) |
| Dùng của module khác | `shared/ai.ChatModel`; `accounts.BuilderService.require_approved_builder` (builder xem danh sách) |
| Event phát ra | `RequestCancelled(request_id)` |

> **Lưu ý khi hủy request:** `requests` không được gọi `proposals` (`modules.md` mục 4). Vì vậy khi hủy, `requests` phát event `RequestCancelled(request_id)` (class đã có sẵn trong `shared/events.py` từ 001), còn `proposals` (005) subscribe và từ chối các báo giá `SUBMITTED`.

## Yêu cầu triển khai

```text
Feature: AI-assisted request posting.

Clients are small business owners without technical background. They know their problem but not how to describe an AI agent project. The platform helps them turn a rough description into a clear brief that builders can price.

User stories:
1. As a client, I describe my need in my own words (20–5,000 characters). The AI asks me 2–3 follow-up questions about what is missing.
2. As a client, I answer the follow-up questions, and the AI produces a structured brief: goal, required documents, sample questions the agent must answer, scope and out-of-scope items.
3. As a client, I edit the brief and the title, and set a budget and a deadline (at least tomorrow) while the request is a draft.
4. As a client, I publish the request when title, brief, budget and deadline are complete. A published request cannot be edited; to change it I cancel it and create a new one.
5. As a client, I cancel a draft or published request; open proposals on it are rejected.
6. As a client, I see the list of my own requests with their status.
7. As an approved builder, I browse published requests, filter them by budget and keyword, and open one to read the brief.

Rules: the AI must not be required in automated tests (a fake model gives fixed questions and a fixed brief). If the AI fails or times out, the client sees a clear message and can try again without losing the description.

Out of scope: sending proposals and selecting a builder (feature 005).
```

## Ràng buộc kỹ thuật

```text
Follow AGENTS.md and the project constitution.
Design documents (fixed): ../docs/analysis-and-design/state-machines.md Section 2, data-model.md Sections 3.2 and 6, sequence-diagrams.md Section 2, architecture.md Section 5, modules.md Section 5.2, auth-and-permissions.md Section 3.2, api-conventions.md (Sections 3, 5, 7) and the requests tag of api/openapi.yaml.

Constraints:
- Module requests only (backend/app/modules/requests/, its tests, frontend/src/modules/requests/, migrations "requests: ...").
- All AI calls go through shared/ai ChatModel.complete(messages, response_format="json"). Keep the two prompts (follow-up questions, brief) in modules/requests/prompts.py. Validate follow-up output as `{"questions": list[str]}` containing 2–3 nonempty questions, then map each string to `FollowUpItem(question=value, answer=None)`. Validate brief output against `{"suggestedTitle": str, "brief": Brief}`; invalid output raises AI_PROVIDER_ERROR.
- When a request is cancelled, publish the RequestCancelled event that already exists in shared/events.py; do not call the proposals module.
- Replace the requests stub with the real RequestService of modules.md Section 5.2.
- Apply the AI rate limit of api-conventions.md Section 7 to POST /requests and POST /requests/{id}/answers.
- Frontend: the wizard page template for /requests/new, list template for /requests, detail template for /requests/:id. Only shared/ui components. No new libraries.
```

## Các việc

### 3.0 Thiết kế màn hình 🟢
- Wizard `/requests/new`: bước 1 mô tả, bước 2 trả lời câu hỏi, bước 3 xem và sửa brief, ngân sách, hạn chót.
- `/requests`: danh sách (client thấy request của mình, builder thấy request đã đăng, có ô lọc).
- `/requests/:id`: chi tiết, nút đăng, hủy; trạng thái AI đang xử lý; lỗi AI.

### 3.1 Database 🟢
- Migration `requests: create requests`: bảng theo `data-model.md` mục 3.2, `CHECK` cho status, index `(status, published_at desc)`, `client_id`, GIN full-text trên `title || brief.goal`.
- Seed: 1 request `DRAFT` của `client1`; 1 request `PUBLISHED` của `client1`; 1 request `PUBLISHED` của `client2`. Hai request đã đăng có brief đầy đủ.

### 3.2 Backend AI hỏi lại và sinh brief 🟡
- `POST /requests`: gọi AI sinh 2–3 câu hỏi (`follow_up` với `answer = null`) trước khi insert. Chỉ tạo request `DRAFT` sau khi câu hỏi hợp lệ. Nếu AI lỗi thì không có request row; frontend giữ nguyên mô tả đã nhập và cho gửi lại cùng payload.
- `POST /requests/{id}/answers`: thiếu câu trả lời thì `REQUEST_QUESTIONS_UNANSWERED`; đủ thì gọi AI sinh `{"suggestedTitle": string, "brief": Brief}`. Validate `suggestedTitle` dài 1–120 ký tự và validate `brief` bằng schema `Brief`; chỉ lưu answers, brief và title sau khi output hợp lệ. Chỉ điền title từ `suggestedTitle` khi title hiện tại đang rỗng; không ghi đè title client đã sửa. Lỗi AI giữ nguyên request và dữ liệu trả lời đã có từ trước. Gọi AI khi **chưa** khóa row; sau khi AI trả lời mới khóa lại row, kiểm tra vẫn `DRAFT` rồi ghi.
- Prompt nằm trong `modules/requests/prompts.py`, nói rõ cấu trúc JSON mong muốn. Viết bằng tiếng Anh, yêu cầu brief cùng ngôn ngữ với mô tả của client.
- AI lỗi thì trả `AI_PROVIDER_ERROR` hoặc `AI_PROVIDER_TIMEOUT`, dữ liệu đã lưu không mất.

### 3.3 Backend quản lý request 🟢
- Mọi thao tác ghi lên request (`PATCH`, publish, cancel, `mark_assigned`) khóa request row trước khi kiểm tra trạng thái. Publish/cancel đồng thời vì thế chỉ một transition thắng và event hủy không phát lặp.
- `PATCH /requests/{id}`: body phải có ít nhất một field; chỉ khi `DRAFT` (`REQUEST_NOT_EDITABLE`); kiểm tra budget > 0, deadline ít nhất là ngày mai theo ngày UTC. Gửi `null` cho `title`, `budgetCents` hoặc `deadline` để xóa giá trị; `brief` không được `null`.
- `POST /publish`: thiếu title, budget hoặc deadline, hoặc `brief` thiếu field, có `goal`/`scope` rỗng hay không có sample question thì `REQUEST_INCOMPLETE`; đặt `published_at`.
- `POST /cancel`: từ `DRAFT` hoặc `PUBLISHED` sang `CANCELLED`, phát `RequestCancelled`.
- `GET /requests`: client thấy request của mình; builder đã duyệt thấy request `PUBLISHED`; admin thấy tất cả. Lọc theo `status`, `minBudgetCents`, `maxBudgetCents`, `q`; nếu có cả hai budget bound thì `minBudgetCents <= maxBudgetCents`, sai trả `VALIDATION_FAILED`; phân trang; sort theo `openapi.yaml` (trang "My requests" của client dùng `-createdAt` để draft mới nằm đầu). `q` tìm full-text bằng đúng biểu thức của index `ix_requests_search`, không dùng `ILIKE`.
- `GET /requests/{id}`: builder chỉ xem được request `PUBLISHED` hoặc request đã giao cho mình; không có quyền thì `NOT_FOUND`.
- `RequestService` thật: `get_request` trả `RequestSummary` với các field bắt buộc-có-thể-null; `require_published` khóa row và trả `PublishedRequestSummary` đã non-null sau khi kiểm tra (`REQUEST_NOT_PUBLISHED`); `mark_assigned` chuyển `PUBLISHED` sang `ASSIGNED` và lưu builder được chọn, gọi trong transaction của 005; `add_proposal`/`remove_proposal` cập nhật `proposal_count` khi builder gửi hoặc rút proposal.

### 3.4 Frontend wizard 🟡
- 3 bước, có thanh tiến trình, quay lại được. Trong lúc AI xử lý thì hiện `Spinner` và khóa nút.
- Quay lại bước 1 và đổi mô tả: hủy draft cũ (`POST /requests/{id}/cancel`) rồi mới tạo draft mới. Quay lại bước 2 mà không đổi câu trả lời: không gọi lại `/answers`, giữ chỉnh sửa brief.
- Lỗi AI: hiện thông báo và nút thử lại, giữ nguyên nội dung đã nhập.
- Bước 3: sửa brief (goal, danh sách tài liệu, câu hỏi mẫu, scope, out-of-scope), `MoneyInput` cho ngân sách, `DateInput` cho hạn chót, nút lưu nháp và nút đăng.

### 3.5 Frontend danh sách và chi tiết 🟢
- `/requests`: mẫu trang List; client có nút "New request"; builder có bộ lọc ngân sách và từ khóa.
- `/requests/:id`: brief, ngân sách, hạn chót, `StatusBadge`. Client có nút sửa (khi `DRAFT`), đăng, hủy (có `ConfirmDialog`). Builder có nút "Send proposal" dẫn sang `/requests/:id/propose` (trang của 005).

## Test bắt buộc
- Tạo request: mô tả quá ngắn bị từ chối; fake AI trả 2–3 câu hỏi.
- Trả lời thiếu thì `REQUEST_QUESTIONS_UNANSWERED`; trả lời đủ thì có brief.
- AI trả JSON sai thì `AI_PROVIDER_ERROR`, request vẫn ở `DRAFT`.
- Sửa request đã đăng thì `REQUEST_NOT_EDITABLE`; đăng khi thiếu thông tin thì `REQUEST_INCOMPLETE`.
- Mọi chuyển trạng thái trong `state-machines.md` mục 2.
- Phân quyền: client khác xem được request của mình thì sai (`NOT_FOUND`); builder chưa duyệt bị chặn.
- Hủy request phát `RequestCancelled` đúng một lần.

## Lỗi hay gặp
- Gọi SDK `openai` trực tiếp thay vì qua `shared/ai`.
- Tin vào JSON của AI mà không validate.
- Cho sửa request đã đăng.
- Import code của `proposals` để từ chối báo giá khi hủy. Phải dùng event.

## Checklist trước PR
- [ ] 7 endpoint đúng `openapi.yaml`
- [ ] Toàn bộ test chạy bằng `AI_MODE=fake`
- [ ] Test case `TC-003-*` trong test plan pass
- [ ] Thử một lần với AI thật và ghi kết quả vào PR (nếu có key)
