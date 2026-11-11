# 005 – Proposals & Builder Selection

**Mục tiêu:** builder đã duyệt gửi báo giá cho request đã đăng; client so sánh và chọn một builder (giữ tiền escrow, tạo project); hai bên theo dõi project; client hủy project trước khi builder nộp bản đầu tiên (hoàn tiền). Module này cũng sở hữu **vòng đời project** mà mọi module sau dùng.

**Module:** `proposals` · **Branch:** `feat/AF-<id>-proposals-selection`

Quy trình chung xem [README.md](README.md).

> `ProjectService` (việc 5.4) nằm trên **đường găng**: 006, 007, 008, 009 đều gọi nó. Làm và merge sớm, kể cả các method mà PA3 và PA4 mới dùng.

## Đọc trước

- [005-proposals.md](../../requirements/use-cases/005-proposals.md): use case, transition và traceability
- [005-proposals-tests.md](../../test/005-proposals-tests.md) và [002-005-test-fixtures.md](../../test/002-005-test-fixtures.md): fixture, transaction xuyên module và test đồng thời
- [state-machines.md](../../analysis-and-design/state-machines.md): mục 3 (Proposal), **mục 4 (Project)**
- [data-model.md](../../analysis-and-design/data-model.md): mục 3.3 (`proposals`, `projects`), mục 6 (seed)
- [modules.md](../../analysis-and-design/modules.md): mục 4 (proposals là module duy nhất đổi trạng thái project), mục 5.3 (`ProjectService`), mục 6 (event), **mục 7 (transaction chọn builder, hủy project)**
- [sequence-diagrams.md](../../analysis-and-design/sequence-diagrams.md): mục 3 (chọn builder), mục 4 (nộp và duyệt)
- [auth-and-permissions.md](../../analysis-and-design/auth-and-permissions.md): mục 3.2
- [api-conventions.md](../../analysis-and-design/api-conventions.md): mã `PROPOSAL_*`, `PROJECT_*`
- `openapi.yaml`: tag `proposals`

## Phạm vi

| Loại | Nội dung |
|---|---|
| Bảng | `proposals`, `projects` |
| Endpoint (8) | `POST /requests/{id}/proposals`, `GET /requests/{id}/proposals`, `GET /proposals/mine`, `POST /proposals/{id}/withdraw`, `POST /proposals/{id}/select`, `GET /projects`, `GET /projects/{id}`, `POST /projects/{id}/cancel` |
| Trang | `/requests/:id/propose`, `/requests/:id/proposals`, `/proposals`, `/projects`, `/projects/:id` |
| Cung cấp cho module khác | `ProjectService`: `get_project`, `require_member`, `mark_submitted`, `request_changes`, `approve`, `open_dispute`, `resolve_dispute` |
| Event phát ra | `ProjectApproved`, `ProjectChangesRequested`, `ProjectClosed` |
| Event nhận | `RequestCancelled` → từ chối báo giá `SUBMITTED` của request đó |
| Dùng của module khác | `RequestService` (`require_published`, `mark_assigned`, `add_proposal`, `remove_proposal`), `EscrowService` (`hold`, `release`, `refund`), `BuilderService` (`require_approved_builder`, `get_builder_card`), `UserService` |

## Yêu cầu triển khai

```text
Feature: Proposals, builder selection and the project lifecycle.

Builders compete for published requests by sending proposals. The client compares them and selects one builder; this creates a project and holds the price in escrow. The project then moves through a fixed lifecycle until it is approved or cancelled.

User stories:
1. As an approved builder, I send one proposal per published request with a cover letter (20–3,000 characters), a price and an estimated number of days (1–365).
2. As a builder, I see my proposals with their status and withdraw a proposal that has not been accepted.
3. As a client, I compare all proposals on my request side by side with each builder's headline, skills and rating.
4. As a client, I select one proposal. If my balance covers the price, the price is held in escrow, a project is created, the request becomes assigned, the selected proposal is accepted and all others are rejected. If my balance is too low, nothing changes and I am told to top up.
5. As a client or builder, I see my projects and open a project to see its status, price, the other party and links to the agent, documents, chat, delivery and report pages.
6. As a client, I cancel a project before the builder has submitted any version, and the full price returns to my wallet.
7. When a request is cancelled, its open proposals are rejected.
8. The project lifecycle is also used by later features: the builder submits a version, the client requests changes (at most twice) or approves (which releases the escrow), and a member can report a violation that an administrator resolves by releasing, refunding or dismissing.

Rules: every status change follows the project state machine; selecting a builder and cancelling a project either complete fully or change nothing, even when two requests arrive at the same time.
```

## Ràng buộc kỹ thuật

```text
Follow AGENTS.md and the project constitution.
Design documents (fixed): ../docs/analysis-and-design/state-machines.md Sections 3 and 4, data-model.md Sections 3.3 and 6, modules.md Sections 4, 5.3, 6 and 7, sequence-diagrams.md Sections 3 and 4, auth-and-permissions.md Section 3.2, api-conventions.md and the proposals tag of api/openapi.yaml.

Constraints:
- Module proposals only (backend/app/modules/proposals/, its tests, frontend/src/modules/proposals/, migrations "proposals: ...").
- proposals is the only module that changes a project's status. Implement the complete ProjectService of modules.md Section 5.3 now, including request_changes, approve, open_dispute and resolve_dispute, with every transition, condition and side effect of state-machines.md Section 4. Invalid transitions raise PROJECT_INVALID_STATE.
- Select builder runs in one transaction opened by this module: lock the request row → create and flush the project row → EscrowService.hold → RequestService.mark_assigned → accept the selected proposal → reject the others (modules.md Section 7). The project must be flushed before `hold` because each escrow has a foreign key to `projects`. Do not create data in `agents`; that module creates its agent row lazily. Cancel project: check no version was submitted, EscrowService.refund, status CANCELLED, publish ProjectClosed.
- request_changes: cập nhật project và `revision_count`, sau đó publish `ProjectChangesRequested`; handler của `agents` đánh dấu version mới nhất `CHANGES_REQUESTED`.
- approve: EscrowService.release, status APPROVED, publish ProjectApproved và ProjectClosed. Handler của `agents` đánh dấu version mới nhất `APPROVED`; handler của `delivery` tạo deployment. `resolve_dispute(RELEASE)` behaves like approve only when `status_before_dispute` is `SUBMITTED` or `REVISION_REQUESTED`; from `IN_PROGRESS` it raises `PROJECT_INVALID_STATE`. REFUND like cancel; DISMISS restores status_before_dispute.
- Lock project rows with SELECT ... FOR UPDATE in every status method.
- Subscribe to RequestCancelled and reject SUBMITTED proposals of that request.
- Replace the proposals stub with the real service. Call other modules only through their service interfaces.
- `ProjectService` must not insert `project_notes` or update `agent_versions` tables. The testchat router owns the feedback note and inserts it in the same outer transaction; agent-version status changes through the `ProjectChangesRequested` and `ProjectApproved` event handlers.
- Frontend: list, detail and form templates; the project overview shows tabs that are plain links to other modules' pages. No new libraries.
```

> **Lưu ý về agent:** `state-machines.md` mục 4 ghi khi chọn builder thì "agent row created with an empty draft". Nhưng `proposals` không được gọi `agents` (`modules.md` mục 4: `agents → proposals`). Cách làm: `agents` (006) tự tạo agent rỗng khi builder mở `GET /projects/{id}/agent` lần đầu. 005 không làm gì với agent.

## Các việc

### 5.0 Thiết kế màn hình 🟢
- `/requests/:id/propose`: form báo giá (thư giới thiệu, giá, số ngày).
- `/requests/:id/proposals`: so sánh báo giá dạng thẻ hoặc bảng (builder, headline, kỹ năng, rating, giá, số ngày), nút chọn có `ConfirmDialog` ghi rõ số tiền sẽ bị giữ; lỗi không đủ tiền thì dẫn sang `/wallet`.
- `/proposals`, `/projects`: danh sách có `StatusBadge`.
- `/projects/:id`: trạng thái, giá, bên kia, số lần đã yêu cầu sửa, các tab link (Agent, Documents, Chat, Delivery, Report), nút hủy project.

### 5.1 Database 🟢
- Migration `proposals: create proposals and projects`: theo `data-model.md` mục 3.3, unique `(request_id, builder_id)`, `projects.request_id` và `proposal_id` unique, `CHECK` status, `revision_count` từ 0 đến 2.
- Seed: trên request `PUBLISHED` đầu tiên của `client1`, proposal của `builder1` là `REJECTED` và proposal của `builder2` là `ACCEPTED`; trên request `PUBLISHED` của `client2`, proposal của `builder1` là `ACCEPTED`. Tạo 1 project `IN_PROGRESS` từ request/proposal/escrow của `client2` và `builder1`, rồi `hold` escrow. Tạo 1 project `APPROVED` từ request/proposal/escrow của `client1` và `builder2`, rồi `hold` và `release` escrow. Project phải được flush trước mỗi lần `hold`. Kiểm tra project theo `request_id` trước khi tạo; nếu project và escrow đã tồn tại thì bỏ qua toàn bộ side effect để seed lần hai vẫn idempotent. ID project dùng UUIDv5 theo key trong `data-model.md` mục 6: `agentforge:project:client2-builder1` (`IN_PROGRESS`) và `agentforge:project:client1-builder2` (`APPROVED`), vì seed `agents` (006) đã gắn agent nháp và version `APPROVED` vào hai ID này.

### 5.2 Backend báo giá 🟢
- Submit proposal gọi `RequestService.require_published` và giữ lock request row đến khi proposal insert xong. Vì vậy submit và cancel request được serialize; tùy thứ tự commit, proposal hoặc không được tạo hoặc bị `RequestCancelled` đổi sang `REJECTED`.
- Gửi báo giá: builder đã duyệt (`BUILDER_NOT_APPROVED`), request `PUBLISHED` (`REQUEST_NOT_PUBLISHED`), mỗi builder một báo giá (`PROPOSAL_ALREADY_SUBMITTED`).
- Rút báo giá: chỉ khi `SUBMITTED` (`PROPOSAL_NOT_ACTIVE`).
- `GET /requests/{id}/proposals`: chỉ client chủ request hoặc admin; gom builder IDs rồi gọi `get_builder_cards` một lần. Không gọi `get_builder_card` trong vòng lặp và không đọc trực tiếp bảng accounts.
- `GET /proposals/mine`.
- Handler `RequestCancelled`.

### 5.3 Backend chọn builder và hủy project 🔴
- `POST /proposals/{id}/select`: một transaction theo đúng thứ tự ở `modules.md` mục 7; lỗi ở bất kỳ bước nào thì rollback toàn bộ (ví dụ `WALLET_INSUFFICIENT_BALANCE`).
- `POST /projects/{id}/cancel`: chỉ client thành viên, `IN_PROGRESS`, chưa từng nộp version (`PROJECT_ALREADY_SUBMITTED`); hoàn tiền và phát `ProjectClosed`.

### 5.4 Backend vòng đời project 🔴
- Viết đủ 7 method của `ProjectService`, mỗi method khóa dòng project, kiểm tra trạng thái nguồn, thực hiện side effect đúng bảng `state-machines.md` mục 4.
- `require_member(project_id, user_id)`: không phải thành viên thì `NOT_FOUND` (admin được xem).
- `request_changes`: `revision_count < 2`, nếu không thì `REVISION_LIMIT_REACHED`.
- `open_dispute`: lưu `status_before_dispute`. `resolve_dispute(DISMISS)`: khôi phục trạng thái đó.
- `GET /projects` (thành viên; admin thấy tất cả), `GET /projects/{id}`.

### 5.5 Frontend báo giá 🟡
- Ba trang `/requests/:id/propose`, `/requests/:id/proposals`, `/proposals` theo thiết kế 5.0.

### 5.6 Frontend project 🟢
- `/projects` và `/projects/:id`. Các tab chỉ là link URL, không import trang của module khác.

## Test bắt buộc
- **Mọi** chuyển trạng thái hợp lệ trong `state-machines.md` mục 3 và 4, và ít nhất một chuyển trạng thái không hợp lệ cho mỗi method (`PROJECT_INVALID_STATE`).
- Chọn builder: thành công (request `ASSIGNED`, báo giá khác `REJECTED`, escrow `HELD`); không đủ tiền thì không có gì thay đổi.
- Hai client cùng chọn trên một request (hoặc bấm hai lần): chỉ một project được tạo.
- Hủy project sau khi đã nộp version thì `PROJECT_ALREADY_SUBMITTED`.
- Yêu cầu sửa lần thứ 3 thì `REVISION_LIMIT_REACHED`.
- `approve` gọi `release` và phát cả hai event; `resolve_dispute` với 3 kết quả.
- Phân quyền: builder chưa duyệt không gửi được báo giá; người ngoài xem project thì `NOT_FOUND`.
- Unit test dùng stub cho `RequestService` và `EscrowService`.

## Lỗi hay gặp
- Gọi `agents` để tạo agent khi chọn builder. Không được, xem lưu ý ở trên.
- Đổi trạng thái project ở module khác. Chỉ `proposals` được đổi.
- Mở nhiều transaction trong một thao tác chọn builder.
- Trả `403` khi người ngoài xem project. Phải trả `NOT_FOUND`.

## Checklist trước PR
- [ ] 8 endpoint đúng `openapi.yaml`; `ProjectService` đủ 7 method
- [ ] Test chuyển trạng thái và test đồng thời pass
- [ ] Test case `TC-005-*` trong test plan pass
- [ ] Báo người làm 006, 007, 008 rằng `ProjectService` thật đã có

## Ghi chú triển khai 005

Code hiện thực nằm trong `src/backend/app/modules/proposals/` và `src/frontend/src/modules/proposals/`; migration `0005` nối sau `0004`. `ProjectService` giữ nguyên 7 interface công khai để 006–009 sử dụng. Các thao tác của service dùng transaction do caller mở, không tự commit.

Counter `projects.latest_version_no` triển khai theo [PR thiết kế #59](https://github.com/nvtoan0201-swe/agentforge/pull/59), cần review trước khi merge code. Các module nộp agent phải ghi version và gọi `mark_submitted` trong cùng transaction; nếu có lỗi thì cả hai counter cùng rollback.

Xem [báo cáo kiểm thử 005](../../test/005-proposals-report.md) để biết kết quả, ảnh giao diện và những phần tích hợp thuộc 007–009 chưa triển khai. Không coi các trang đích hiện còn placeholder là chức năng đã hoàn tất của 005.
