# Thiết kế trước khi code: bộ tài liệu để cả nhóm code song song

File này liệt kê **những tài liệu thiết kế cần viết xong trước khi code**. Mục tiêu: mỗi thành viên code module của mình mà không phải chờ hay sửa code của người khác.

> **Đã hoàn thành:** các tài liệu dưới đây đã được viết trong [docs/analysis-and-design/](../analysis-and-design/README.md). File này giữ lại để giải thích *vì sao* cần từng tài liệu.
>
> File này là hướng dẫn nội bộ, viết bằng tiếng Việt. Các tài liệu thiết kế thật (liệt kê bên dưới) là tài liệu nộp bài, nên viết bằng **tiếng Anh**, dùng Mermaid và có dòng `Performed by / Reviewed by / Edited by` dưới mọi heading.

## 0. Nguyên tắc chung

Hai người code độc lập được khi họ **thống nhất trước "hợp đồng" giữa hai phần** và **không đụng vào phần của nhau**. Mọi tài liệu dưới đây đều phục vụ hai điều đó:

1. **Ranh giới rõ:** mỗi module có một người phụ trách, sở hữu riêng bảng DB, endpoint và thư mục code.
2. **Hợp đồng chốt trước:** ERD, API, interface giữa các module, format lỗi và quy tắc xác thực được review và chốt **trước** khi code.
3. **Nền móng dùng chung làm trước:** skeleton, auth, error handler và API client do một người dựng xong trước khi chia việc.
4. **Đổi hợp đồng phải qua PR:** muốn đổi API, bảng hay interface của module khác thì mở PR và người phụ trách module đó phải review.

## 1. Danh sách tài liệu

Tất cả đặt trong `docs/analysis-and-design/`, trừ constitution.

| # | File | Nội dung | Ai viết (đề xuất) | Mức độ |
|---|---|---|---|---|
| 1 | `architecture.md` | Kiến trúc tổng thể, tech stack, ADR | M1 + M4 | Bắt buộc trước khi code |
| 2 | `modules.md` | Chia module, người phụ trách, quy tắc phụ thuộc, interface và event giữa module | M1 | Bắt buộc trước khi code |
| 3 | `data-model.md` | ERD, bảng thuộc module nào, quy ước DB | M2 | Bắt buộc trước khi code |
| 4 | `api-conventions.md` | Quy ước API chung, format response, format lỗi, mã lỗi | M1 | Bắt buộc trước khi code |
| 5 | `api/openapi.yaml` | Đặc tả từng endpoint | Người phụ trách từng module | Bắt buộc trước khi code module đó |
| 6 | `auth-and-permissions.md` | Xác thực, JWT, quên mật khẩu, ma trận phân quyền | M1 | Bắt buộc trước khi code |
| 7 | `state-machines.md` | Trạng thái của các đối tượng chính, ai được chuyển | M2 | Bắt buộc trước khi code |
| 8 | `sequence-diagrams.md` | Các luồng đi qua nhiều module | Người phụ trách luồng | Bắt buộc với luồng liên module |
| 9 | `frontend-architecture.md` | Cấu trúc thư mục FE, route, state, gọi API, design system | M3 | Bắt buộc trước khi code FE |
| 10 | `dev-setup.md` | Cách chạy local, biến môi trường, seed data, port | M1 | Bắt buộc trước khi code |
| 11 | `conventions.md` | Cấu trúc thư mục BE, đặt tên, test, Git, Definition of Done | M1 + M5 | Bắt buộc trước khi code |
| 12 | `src/.specify/memory/constitution.md` | Tóm tắt các quy định chung ở trên để Spec Kit tuân theo | M1 | Bắt buộc trước khi chạy Spec Kit |
| 13 | `infrastructure.md` | Deploy, CI/CD, môi trường, logging, backup, bảo mật | M1 | Viết sau (PA4) |

Mỗi mục dưới đây nói rõ: **tài liệu đó cần có gì**, kèm **ví dụ** theo AgentForge. Ví dụ chỉ là đề xuất, nhóm phải review và chốt lại.

---

## 2. `architecture.md`: kiến trúc tổng thể và tech stack

### 2.1 Cần có
- **Sơ đồ thành phần** (Mermaid): browser → frontend → backend API → database, file storage, AI provider.
- **Kiểu kiến trúc:** đề xuất **modular monolith**, tức là một backend duy nhất chia thành module có ranh giới rõ ràng. Không dùng microservice, vì nó quá phức tạp cho một đồ án 5 người.
- **Tech stack:** bảng gồm lớp → công nghệ → phiên bản → lý do chọn.
- **Dịch vụ ngoài:** AI provider (cho brief và test chat), nơi lưu file. Ghi rõ mỗi dịch vụ nằm sau một interface của module nào.
- **ADR:** mỗi quyết định lớn ghi theo mẫu ngắn bên dưới.

### 2.2 Ví dụ sơ đồ

```mermaid
flowchart LR
    U[Browser] --> FE[Frontend SPA]
    FE -->|REST JSON + JWT| BE[Backend API - modular monolith]
    BE --> DB[(PostgreSQL)]
    BE --> FS[(File storage)]
    BE -->|AI gateway| AI[External AI provider]
```

### 2.3 Bảng tech stack (điền khi chốt)

| Lớp | Công nghệ | Phiên bản | Lý do |
|---|---|---|---|
| Frontend | TODO | | |
| Backend | TODO | | |
| Database | TODO | | |
| ORM / migration | TODO | | |
| Vector search cho RAG | TODO | | |
| File storage | TODO (local disk khi dev) | | |
| AI provider | TODO | | |
| Test | TODO | | |

> Khi chọn stack, nên cân nhắc: cả nhóm đã biết công nghệ đó chưa, có sinh được type cho FE từ OpenAPI không, và có thư viện tốt cho RAG không. Phần exported agent bắt buộc chạy bằng Python 3.10+ (theo Vision Document mục 6.4), nên một backend Python sẽ dùng lại được code RAG.

### 2.4 Mẫu ADR

```markdown
### ADR-001: Use a modular monolith instead of microservices
- Status: Accepted (2026-10-xx)
- Context: 5 members, 3 sprints of coding, one deployment target.
- Decision: one backend with modules that own their tables and expose service interfaces.
- Alternatives: microservices (too much DevOps work), plain layered monolith (no ownership boundaries).
- Consequences: members work in separate folders; cross-module calls go through interfaces only.
```

ADR nên có ngay từ đầu: kiểu kiến trúc, tech stack, JWT hay session, cách lưu tiền, cách lưu cấu hình agent (JSON).

---

## 3. `modules.md`: chia module (tài liệu quan trọng nhất)

### 3.1 Cần có
1. **Bảng module:** module → người phụ trách → use case → bảng DB → tiền tố endpoint → thư mục code.
2. **Quy tắc phụ thuộc:** module nào được gọi module nào. Không được có vòng lặp phụ thuộc.
3. **Interface công khai của từng module:** các hàm mà module khác được phép gọi.
4. **Domain event:** module phát ra event gì, module nào nghe.
5. **Quy tắc vàng:** không module nào được đọc hoặc ghi trực tiếp bảng của module khác.

### 3.2 Đề xuất chia module cho AgentForge

| Module | Nhóm chức năng | Người phụ trách | Bảng sở hữu | Endpoint |
|---|---|---|---|---|
| `accounts` | 1. Accounts & Profiles | M3 | `users`, `builder_profiles`, `password_reset_tokens` | `/api/v1/auth/*`, `/api/v1/users/*`, `/api/v1/builders/*` |
| `requests` | 2. AI-assisted Request Posting | M2 | `requests`, `brief_sessions` | `/api/v1/requests/*` |
| `proposals` | 3. Proposals & Builder Selection | M2 | `proposals`, `projects` | `/api/v1/proposals/*`, `/api/v1/projects/*` |
| `agents` | 4. Agent Configuration | M3 + M4 | `agent_templates`, `agents`, `agent_versions`, `skills`, `documents` | `/api/v1/agents/*`, `/api/v1/skills/*`, `/api/v1/templates/*` |
| `testchat` | 5. Test Chat & Approval | M4 | `chat_sessions`, `chat_messages`, `project_notes` | `/api/v1/projects/{id}/chat/*`, `/api/v1/projects/{id}/notes` |
| `wallet` | 6. Wallet & Escrow | M1 | `wallets`, `transactions`, `escrows` | `/api/v1/wallet/*` |
| `delivery` | 7. Delivery & Reviews | M5 | `reviews` | `/api/v1/projects/{id}/package`, `/api/v1/reviews/*` |
| `admin` | 8. Administration | M5 | `violation_reports` | `/api/v1/admin/*` |
| `shared` | Hạ tầng dùng chung | M1 | — | — |

`shared` gồm: cấu hình, kết nối DB, auth middleware, error handler, **AI gateway** (interface gọi AI provider), **storage** (interface lưu file), logger. Module nghiệp vụ không gọi thẳng AI provider hay ổ đĩa mà luôn đi qua `shared`.

> Lưu ý về `projects`: một request sau khi client chọn builder sẽ trở thành project. Đặt bảng `projects` trong module `proposals`, vì việc chọn builder sinh ra project. Các module khác chỉ tham chiếu `project_id`.

### 3.3 Quy tắc phụ thuộc (đề xuất)

```mermaid
flowchart TD
    admin --> accounts & agents & wallet & proposals
    delivery --> agents & proposals & accounts
    testchat --> agents & proposals
    proposals --> requests & accounts & wallet
    agents --> accounts
    requests --> accounts
    wallet --> accounts
    accounts & requests & proposals & agents & testchat & wallet & delivery & admin --> shared
```

Mũi tên A → B nghĩa là A được gọi interface của B. Không có mũi tên thì không được gọi.

### 3.4 Interface công khai (ví dụ)

Viết dưới dạng chữ ký hàm, không cần code thật:

```text
accounts.UserService
  getUser(userId) -> UserSummary { id, displayName, role, status }
  requireApprovedBuilder(userId) -> void | throws BUILDER_NOT_APPROVED

wallet.EscrowService
  hold(projectId, clientId, amount) -> EscrowId | throws WALLET_INSUFFICIENT_BALANCE
  release(projectId) -> void      # 90% builder, 10% platform fee
  refund(projectId) -> void

agents.AgentService
  getLatestSubmittedVersion(projectId) -> AgentVersion
  getVersion(projectId, versionNo) -> AgentVersion

proposals.ProjectService
  getProject(projectId) -> ProjectSummary { id, clientId, builderId, status }
  markApproved(projectId) -> void
```

Khi module bạn cần chưa code xong, viết một **stub** trả dữ liệu cố định theo đúng chữ ký đó để code tiếp.

### 3.5 Domain event (ví dụ)

| Event | Phát bởi | Module nghe | Mục đích |
|---|---|---|---|
| `BuilderSelected` | `proposals` | `wallet` | Giữ tiền escrow |
| `AgentVersionSubmitted` | `agents` | `proposals`, `testchat` | Chuyển project sang SUBMITTED, mở phiên chat mới |
| `ProjectApproved` | `testchat` | `wallet`, `delivery` | Giải ngân, cho phép tải package |
| `ProjectCancelled` | `proposals` | `wallet` | Hoàn tiền |

Ban đầu event có thể chỉ là gọi hàm đồng bộ trong cùng process. Quan trọng là **thống nhất tên và payload**.

> Với tiền, hold/release/refund phải chạy trong **cùng transaction DB** với việc đổi trạng thái project (Vision Document mục 6.5 yêu cầu 0 giao dịch mất hoặc lặp). Ghi rõ điều này trong `modules.md`.

---

## 4. `data-model.md`: ERD và quy ước DB

### 4.1 Cần có
- **ERD Mermaid** cho toàn hệ thống. Có thể chia theo module cho dễ đọc.
- Với mỗi bảng: **thuộc module nào**, các cột (tên, kiểu, bắt buộc/không, ràng buộc), khóa chính, khóa ngoại và index.
- **Quy ước chung** để mọi người tạo bảng giống nhau.
- **Quy tắc migration** để không bị xung đột.
- **Seed data** chung.

### 4.2 Quy ước đề xuất

| Vấn đề | Quy ước |
|---|---|
| Tên bảng | `snake_case`, số nhiều: `builder_profiles` |
| Khóa chính | `id` kiểu UUID |
| Khóa ngoại | `<bảng số ít>_id`: `client_id`, `project_id` |
| Thời gian | `created_at`, `updated_at` kiểu timestamp có timezone, lưu UTC |
| Tiền | **Số nguyên** đơn vị nhỏ nhất (ví dụ `amount_cents`), không dùng float |
| Trạng thái | Cột `status` kiểu text/enum, giá trị VIẾT HOA, lấy từ `state-machines.md` |
| JSON | Cấu hình agent lưu trong cột JSON (`config`), có schema validate |
| Xóa | Xóa mềm (`deleted_at`) chỉ khi thật sự cần, ghi rõ bảng nào |
| Khóa ngoại liên module | Được phép tạo FK tới bảng module khác, nhưng **chỉ để giữ toàn vẹn**, không được JOIN để đọc dữ liệu của module khác trong code |

### 4.3 Quy tắc migration
- Mỗi người chỉ viết migration cho bảng của module mình.
- Tên file có timestamp, do công cụ migration sinh ra.
- Không sửa migration đã merge vào `main`. Muốn đổi thì viết migration mới.
- Trước khi mở PR: pull `main`, chạy lại toàn bộ migration từ DB trống.

### 4.4 ERD mẫu (một phần, cho module `accounts` và `wallet`)

```mermaid
erDiagram
    users ||--o| builder_profiles : has
    users ||--|| wallets : owns
    wallets ||--o{ transactions : records
    users {
        uuid id PK
        string email UK
        string password_hash
        string display_name
        string role "CLIENT | BUILDER | ADMIN"
        string status "ACTIVE | BLOCKED"
        timestamp created_at
    }
    builder_profiles {
        uuid id PK
        uuid user_id FK
        text bio
        string[] skills
        string approval_status "PENDING | APPROVED | REJECTED"
        numeric rating_avg
    }
    wallets {
        uuid id PK
        uuid user_id FK
        bigint balance_cents
    }
    transactions {
        uuid id PK
        uuid wallet_id FK
        string type "TOPUP | HOLD | RELEASE | FEE | REFUND"
        bigint amount_cents
        uuid project_id FK
        timestamp created_at
    }
```

### 4.5 Seed data
Mô tả (và sau này viết thành script) một bộ dữ liệu ai cũng dùng:
- 1 admin, 2 client, 3 builder (1 PENDING, 2 APPROVED). Thống nhất email và mật khẩu demo.
- Ví của client có sẵn số dư demo.
- 2 template agent, 1 request draft, 2 request đã đăng, 3 proposal và 2 project liên kết đúng request → proposal → project → escrow.

---

## 5. `api-conventions.md`: quy ước API chung

Đây là phần **mọi endpoint phải tuân theo**. Có nó thì FE và BE của các module trông giống nhau.

### 5.1 Cần có

| Vấn đề | Quy ước đề xuất |
|---|---|
| Tiền tố | `/api/v1` |
| URL | Danh từ số nhiều, `kebab-case`: `/api/v1/builder-profiles/{id}` |
| Hành động không phải CRUD | `POST /api/v1/projects/{id}/approve` |
| Tên field JSON | `camelCase` |
| Thời gian | ISO 8601, UTC: `2026-10-23T08:00:00Z` |
| Tiền | `{ "amountCents": 150000, "currency": "USD" }` |
| ID | UUID dạng chuỗi |
| Xác thực | Header `Authorization: Bearer <accessToken>` |
| Phân trang | `?page=1&pageSize=20`, tối đa 100 |
| Sắp xếp và lọc | `?sort=-createdAt&status=PUBLISHED` |
| Upload file | `multipart/form-data`, field `file` |

### 5.2 Format response thành công

```json
{ "data": { "id": "…", "title": "…" } }
```

Danh sách:

```json
{
  "data": [ { "id": "…" } ],
  "meta": { "page": 1, "pageSize": 20, "total": 57 }
}
```

### 5.3 Format lỗi thống nhất

```json
{
  "error": {
    "code": "WALLET_INSUFFICIENT_BALANCE",
    "message": "Your wallet balance is not enough to hold this payment.",
    "details": [ { "field": "amountCents", "issue": "exceeds balance" } ],
    "traceId": "a1b2c3"
  }
}
```

- `code`: mã lỗi nghiệp vụ, cố định, FE dựa vào đây để xử lý.
- `message`: câu có thể hiện thẳng cho người dùng.
- `details`: lỗi từng field khi validate.
- `traceId`: để tìm trong log.

### 5.4 Bảng mã lỗi

Lỗi chung (dùng HTTP status chuẩn):

| HTTP | `code` | Khi nào |
|---|---|---|
| 400 | `VALIDATION_FAILED` | Dữ liệu vào sai |
| 401 | `UNAUTHENTICATED` | Thiếu hoặc sai token |
| 401 | `TOKEN_EXPIRED` | Access token hết hạn, FE cần refresh |
| 403 | `FORBIDDEN` | Không đủ quyền |
| 404 | `NOT_FOUND` | Không tìm thấy |
| 409 | `CONFLICT` | Trùng dữ liệu hoặc sai trạng thái |
| 413 | `FILE_TOO_LARGE` | File > 10 MB |
| 429 | `RATE_LIMITED` | Gọi quá nhiều |
| 500 | `INTERNAL_ERROR` | Lỗi không lường trước |
| 502 | `AI_PROVIDER_ERROR` | AI provider lỗi hoặc timeout |

Lỗi nghiệp vụ: **mỗi module có tiền tố riêng** để không trùng, và tự thêm mã vào bảng.

| Module | Ví dụ |
|---|---|
| `accounts` | `AUTH_INVALID_CREDENTIALS`, `AUTH_EMAIL_TAKEN`, `BUILDER_NOT_APPROVED`, `USER_BLOCKED` |
| `requests` | `REQUEST_NOT_EDITABLE` |
| `proposals` | `PROPOSAL_ALREADY_SUBMITTED`, `PROJECT_INVALID_STATE` |
| `agents` | `AGENT_CONFIG_INVALID`, `AGENT_DOCUMENT_LIMIT` |
| `testchat` | `CHAT_MESSAGE_LIMIT`, `REVISION_LIMIT_REACHED` |
| `wallet` | `WALLET_INSUFFICIENT_BALANCE` |

---

## 6. `api/openapi.yaml`: đặc tả endpoint

### 6.1 Cần có
- Viết theo chuẩn **OpenAPI 3**. Mỗi module một tag, hoặc mỗi module một file rồi gộp lại.
- Mỗi endpoint có: method + path, mô tả ngắn, vai trò được gọi, request body/params, response thành công, **các mã lỗi có thể trả về**, ví dụ.
- Schema dùng chung (`Error`, `PageMeta`, `Money`, `UserSummary`) đặt trong `components`, không định nghĩa lại ở từng module.

### 6.2 Tại sao bắt buộc dùng OpenAPI
- FE dùng **mock server** (ví dụ Prism) chạy từ file này để code giao diện trước khi BE xong.
- Sinh được **type TypeScript / client** cho FE, nên tên field không lệch giữa hai bên.
- `/speckit.plan` có thể đọc file này để sinh `contracts/` đúng như đã chốt.

### 6.3 Ví dụ một endpoint

```yaml
/api/v1/auth/login:
  post:
    tags: [accounts]
    summary: Sign in with email and password
    security: []
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            required: [email, password]
            properties:
              email: { type: string, format: email }
              password: { type: string, minLength: 8 }
    responses:
      "200":
        description: Signed in
        content:
          application/json:
            schema:
              type: object
              properties:
                data:
                  type: object
                  properties:
                    accessToken: { type: string }
                    user: { $ref: "#/components/schemas/UserSummary" }
      "401": { $ref: "#/components/responses/Error" }   # AUTH_INVALID_CREDENTIALS
      "403": { $ref: "#/components/responses/Error" }   # USER_BLOCKED
```

### 6.4 Thứ tự viết
1. M1 viết phần `components` dùng chung và các endpoint `auth`.
2. Mỗi người phụ trách viết endpoint của module mình, **dựa trên use-case spec**.
3. Cả nhóm review chéo, đặc biệt các endpoint mà FE của module khác cần gọi.

---

## 7. `auth-and-permissions.md`: xác thực và phân quyền

### 7.1 Xác thực, cần chốt
| Vấn đề | Đề xuất |
|---|---|
| Đăng nhập | Email + mật khẩu |
| Hash mật khẩu | bcrypt hoặc argon2 |
| Token | JWT access token (15 phút), gửi qua header `Authorization` |
| Refresh | Refresh token (7 ngày) lưu trong cookie `HttpOnly`, `Secure`, `SameSite=Strict`, endpoint `POST /api/v1/auth/refresh` |
| Đăng xuất | Thu hồi refresh token (lưu bảng hoặc danh sách thu hồi) |
| Nội dung JWT | `sub` (userId), `role`, `exp`. Không đặt dữ liệu nhạy cảm |
| Quên mật khẩu | `POST /auth/forgot-password` → tạo token ngẫu nhiên, hết hạn sau 30 phút, dùng 1 lần, lưu dạng hash → gửi link. Khi dev chỉ in link ra log, không cần gửi email thật |
| Giới hạn | Khóa tạm sau 5 lần đăng nhập sai trong 15 phút |
| Builder chưa duyệt | Đăng nhập được nhưng không gửi được proposal (`BUILDER_NOT_APPROVED`) |
| Tài khoản bị khóa | Không đăng nhập được (`USER_BLOCKED`) |

### 7.2 Ma trận phân quyền

Dòng là hành động, cột là vai trò. Phải phủ **hết** endpoint trong `openapi.yaml`.

| Hành động | Guest | Client | Builder | Admin |
|---|---|---|---|---|
| Đăng ký, đăng nhập | ✅ | | | |
| Xem request đã đăng | | ✅ (của mình) | ✅ (đã duyệt) | ✅ |
| Tạo và đăng request | | ✅ | | |
| Gửi proposal | | | ✅ (đã duyệt) | |
| Chọn builder | | ✅ (chủ request) | | |
| Cấu hình agent | | | ✅ (builder của project) | |
| Chat thử, duyệt, yêu cầu sửa | | ✅ (chủ project) | | |
| Nạp tiền demo, xem ví | | ✅ | ✅ | |
| Tải package | | ✅ (sau khi duyệt) | | |
| Duyệt hoặc khóa builder, quản lý template | | | | ✅ |
| Xử lý báo cáo vi phạm, xem mọi giao dịch | | | | ✅ |

Ghi rõ hai lớp kiểm tra:
- **Kiểm tra vai trò:** do middleware chung trong `shared` làm, khai báo theo route.
- **Kiểm tra sở hữu** (ví dụ "chủ project"): do từng module tự làm trong service.

### 7.3 Hỗ trợ dev
- Seed sẵn tài khoản cho mỗi vai trò, kèm mật khẩu demo ghi trong `dev-setup.md`.
- Mỗi người có thể code module của mình ngay mà không cần chờ màn hình đăng nhập: chỉ cần gọi API login bằng tài khoản seed để lấy token.

---

## 8. `state-machines.md`: trạng thái đối tượng

### 8.1 Cần có
Với mỗi đối tượng có trạng thái: sơ đồ `stateDiagram-v2` + bảng chuyển trạng thái gồm **từ → sang, sự kiện, ai được làm, điều kiện, tác động phụ** (ví dụ giữ tiền).

Các đối tượng cần mô tả: `Request/Project`, `Proposal`, `AgentVersion`, `BuilderProfile.approval_status`, `Escrow`, `ViolationReport`.

### 8.2 Ví dụ: Project

```mermaid
stateDiagram-v2
    [*] --> DRAFT
    DRAFT --> PUBLISHED: client publishes
    PUBLISHED --> IN_PROGRESS: client selects builder (escrow held)
    PUBLISHED --> CANCELLED: client cancels
    IN_PROGRESS --> SUBMITTED: builder submits version
    IN_PROGRESS --> CANCELLED: client cancels before submission (refund)
    SUBMITTED --> REVISION_REQUESTED: client requests changes (max 2)
    REVISION_REQUESTED --> SUBMITTED: builder submits new version
    SUBMITTED --> APPROVED: client approves (release 90/10)
    SUBMITTED --> DISPUTED: violation reported
    IN_PROGRESS --> DISPUTED: violation reported
    DISPUTED --> APPROVED: admin releases
    DISPUTED --> CANCELLED: admin refunds
    APPROVED --> [*]
    CANCELLED --> [*]
```

| Từ | Sang | Ai | Điều kiện | Tác động phụ |
|---|---|---|---|---|
| PUBLISHED | IN_PROGRESS | Client chủ request | Proposal hợp lệ, đủ số dư | `wallet.hold` |
| SUBMITTED | REVISION_REQUESTED | Client chủ project | Số lần sửa < 2 | — |
| SUBMITTED | APPROVED | Client chủ project | — | `wallet.release`, mở tải package |
| IN_PROGRESS | CANCELLED | Client chủ project | Chưa có version nào được nộp | `wallet.refund` |

Mọi module muốn đổi trạng thái project **phải gọi** `ProjectService`, không tự update cột `status`. Chuyển trạng thái sai thì trả `PROJECT_INVALID_STATE`.

---

## 9. `sequence-diagrams.md`: luồng liên module

Chỉ cần vẽ các luồng **đi qua từ 2 module trở lên**, vì đó là chỗ dễ lệch nhau. Mỗi sơ đồ là một `sequenceDiagram`, ghi rõ hàm interface hoặc endpoint được gọi.

Các luồng nên vẽ:
1. Đăng nhập và refresh token (FE → `accounts`)
2. Chọn builder → tạo project → giữ escrow (`proposals` → `wallet`)
3. Nộp version → chat thử → duyệt → giải ngân → tải package (`agents` → `testchat` → `proposals` → `wallet` → `delivery`)
4. Chat RAG: chọn skill → tìm tài liệu → gọi AI (`testchat` → `agents` → `shared.ai`)

Ví dụ luồng 2:

```mermaid
sequenceDiagram
    actor C as Client
    participant FE as Frontend
    participant P as proposals
    participant W as wallet
    participant DB as Database
    C->>FE: Click "Select builder"
    FE->>P: POST /api/v1/proposals/{id}/select
    P->>P: Check owner, request is PUBLISHED
    P->>DB: BEGIN
    P->>W: EscrowService.hold(projectId, clientId, amount)
    W->>DB: Debit wallet, insert HOLD transaction
    W-->>P: escrowId
    P->>DB: Create project IN_PROGRESS, proposal ACCEPTED
    P->>DB: COMMIT
    P-->>FE: 200 { data: project }
    Note over P,W: If balance is too low: ROLLBACK, return 409 WALLET_INSUFFICIENT_BALANCE
```

---

## 10. `frontend-architecture.md`: kiến trúc frontend

### 10.1 Cần có
- **Cấu trúc thư mục theo module** để mỗi người làm một thư mục riêng:
  ```text
  frontend/src/
    app/             # router, layout, providers
    shared/
      api/           # API client chung, type sinh từ OpenAPI
      ui/            # Button, Input, Modal, Table, Toast… (design system)
      auth/          # lưu token, guard theo role
      lib/           # format tiền, ngày
    modules/
      accounts/      # pages/, components/, api.ts
      requests/
      proposals/
      agents/
      testchat/
      wallet/
      delivery/
      admin/
  ```
- **Bảng route:** URL → trang → module → vai trò được vào.
- **Quản lý state:** dữ liệu từ server dùng thư viện fetch/cache (ví dụ TanStack Query). State toàn cục chỉ cho phiên đăng nhập.
- **Gọi API:** chỉ qua `shared/api`. Client này tự gắn token, tự refresh khi gặp `TOKEN_EXPIRED` và chuyển lỗi về đúng format ở mục 5.3.
- **Hiển thị lỗi:** lỗi field hiện dưới ô nhập, lỗi khác hiện toast với `error.message`. Thống nhất bằng một hàm dùng chung.
- **Design system:** màu, font, khoảng cách, component cơ bản. Chốt bằng token trong `tailwind.config.ts` và component trong `frontend/src/shared/ui`.
- **Mock khi BE chưa xong:** chạy mock server từ `openapi.yaml`, đổi bằng biến môi trường `VITE_API_URL` (hoặc tương đương).

### 10.2 Quy tắc
- Module FE không import code từ module FE khác. Thứ gì dùng chung thì chuyển vào `shared/`. Muốn sửa `shared/` thì báo M3.
- Trang của module khác chỉ được liên kết tới qua URL.

---

## 11. `dev-setup.md`: chạy được local trong 10 phút

### 11.1 Cần có
- Yêu cầu cài đặt: phiên bản Node/Python, Docker.
- Các bước: clone → `cp .env.example .env` → `docker compose up -d` → chạy migration → chạy seed → chạy BE → chạy FE.
- **Bảng biến môi trường:** tên, ý nghĩa, ví dụ giá trị, bắt buộc hay không. Không ghi giá trị thật.

  | Biến | Ý nghĩa | Ví dụ |
  |---|---|---|
  | `DATABASE_URL` | Kết nối DB | `postgresql://app:app@localhost:5432/agentforge` |
  | `JWT_SECRET` | Ký access token | (tự sinh) |
  | `JWT_ACCESS_TTL` | Thời hạn access token | `15m` |
  | `JWT_REFRESH_TTL` | Thời hạn refresh token | `7d` |
  | `AI_PROVIDER_API_KEY` | Key AI của nền tảng | (để trống thì dùng AI giả) |
  | `AI_MODE` | `live` hoặc `fake` | `fake` |
  | `STORAGE_DIR` | Thư mục lưu file khi dev | `./storage` |
  | `FRONTEND_URL` | Cho CORS và link quên mật khẩu | `http://localhost:5173` |

- Port của từng dịch vụ.
- Tài khoản seed của từng vai trò.
- **Chế độ AI giả** (`AI_MODE=fake`): AI gateway trả câu trả lời cố định. Như vậy mọi người code và test được mà không tốn tiền gọi API, và không cần key thật.

---

## 12. `conventions.md`: quy ước code, test và Git

### 12.1 Cấu trúc thư mục backend (theo module)

```text
backend/src/
  shared/          # config, db, auth middleware, errors, ai gateway, storage, logger
  modules/
    accounts/
      routes        # khai báo endpoint, gọi service
      service       # logic nghiệp vụ, interface công khai cho module khác
      repository    # truy cập bảng của chính module
      schemas       # validate input/output
      tests/
    wallet/
    …
  main             # gắn router của từng module
```

Mỗi module chỉ cần **một dòng** ở `main` để gắn router, nên ít khi bị conflict khi merge.

### 12.2 Quy ước
- Đặt tên: file, class, hàm, biến theo chuẩn của ngôn ngữ đã chọn. Ghi ví dụ cụ thể.
- Ba lớp: route → service → repository. Route không truy cập DB trực tiếp.
- Validate input ở route bằng schema, ném lỗi theo đúng mã ở mục 5.4.
- Không bắt lỗi rồi bỏ qua. Không dùng `print`/`console.log` để debug trong code commit.

### 12.3 Test
- Unit test cho service, dùng stub cho module khác.
- API test cho từng endpoint: thành công + ít nhất một lỗi chính.
- Test chạy trên DB riêng (`DATABASE_URL` của môi trường test).
- Không bao giờ gọi AI provider thật khi chạy test (`AI_MODE=fake`).

### 12.4 Git và PR (đã có trong constitution, nhắc lại)
- Branch `<type>/AF-<id>-<mô-tả>`, commit có mã Jira, mọi thay đổi đi qua PR, M1 merge.
- **PR đụng vào `shared/`, `openapi.yaml` phần của module khác hoặc migration của module khác** thì phải có người phụ trách phần đó review.
- PR nhỏ, merge thường xuyên (tối đa 2–3 ngày một lần) để tránh conflict lớn.

### 12.5 Definition of Done của một task code
- [ ] Đúng endpoint và schema trong `openapi.yaml`
- [ ] Đúng mã lỗi và format lỗi
- [ ] Kiểm tra quyền theo ma trận ở mục 7.2
- [ ] Đổi trạng thái đúng `state-machines.md`
- [ ] Có test và test pass
- [ ] Chạy được với seed data từ DB trống
- [ ] PR có mã Jira, có reviewer

---

## 13. `constitution.md`: đưa quy định chung vào Spec Kit

Constitution ban đầu có 5 nguyên tắc (Code Quality, Security, Testing, Git Workflow, Documentation). **Đã thêm** các nguyên tắc kỹ thuật dưới đây (version `1.1.0`) để mỗi lần ai đó chạy `/speckit.plan`, Spec Kit sinh code giống nhau:

- **VI. Architecture:** modular monolith, danh sách module, quy tắc chỉ gọi qua interface, không đọc bảng của module khác. Trỏ tới `modules.md`.
- **VII. Tech Stack:** stack đã chốt. Không thêm thư viện mới khi chưa được đồng ý. Trỏ tới `architecture.md`.
- **VIII. API Contract:** tuân `api-conventions.md` và `openapi.yaml`. Không tự tạo endpoint ngoài contract.
- **IX. Data:** quy ước DB và migration, tiền lưu số nguyên, thao tác tiền phải trong transaction.
- **X. Auth:** JWT theo `auth-and-permissions.md`, kiểm tra quyền ở mọi endpoint.

Version đã tăng lên `1.1.0` (thêm nguyên tắc là MINOR) theo đúng mục Governance. Lần sau đổi quy định chung thì sửa tài liệu thiết kế và constitution trong cùng một PR.

---

## 14. Spec Kit dùng ở đâu

Tài liệu ở mục 2–13 **viết tay** (được dùng AI hỗ trợ, nhớ ghi log). Spec Kit chỉ dùng khi **cài đặt từng module**:

| Bước | Lệnh | Đầu vào | Lưu ý |
|---|---|---|---|
| 1 | `/speckit.specify` | Use-case spec của module | Chỉ mô tả *cái gì*, không mô tả công nghệ |
| 2 | `/speckit.clarify` | — | Không bắt buộc, giúp lấp chỗ mơ hồ |
| 3 | `/speckit.plan` | Trỏ tới `data-model.md`, `openapi.yaml`, `modules.md` | Kiểm tra `data-model.md` và `contracts/` sinh ra **khớp** với tài liệu chung |
| 4 | `/speckit.tasks` | — | Phase Setup/Foundational đã có skeleton thì bỏ qua |
| 5 | `/speckit.implement` | — | Code chỉ nằm trong thư mục module của mình |

Mỗi người chạy Spec Kit trên **branch riêng**, nên thư mục `specs/NNN-<module>/` không đụng nhau.

---

## 15. Thứ tự làm và điều kiện để bắt đầu code

### 15.1 Thứ tự

```mermaid
flowchart LR
    A[Use cases của nhóm chức năng] --> B[modules.md + architecture.md]
    B --> C[data-model.md + api-conventions.md + auth-and-permissions.md + state-machines.md]
    C --> D[openapi.yaml theo module]
    C --> E[Skeleton + shared + seed]
    D --> F[Review chéo và chốt]
    E --> F
    F --> G[Cập nhật constitution]
    G --> H[Mỗi người chạy Spec Kit cho module của mình]
```

Có thể làm song song: trong lúc M1 dựng skeleton, các thành viên khác viết `openapi.yaml` và use-case spec cho module của mình.

### 15.2 Checklist "sẵn sàng code song song"
- [ ] Tech stack đã chốt và ghi ADR
- [ ] Mỗi module có người phụ trách, bảng DB và tiền tố endpoint
- [ ] Interface công khai và event giữa các module đã viết
- [ ] ERD đã review
- [ ] `api-conventions.md` và bảng mã lỗi đã chốt
- [ ] `openapi.yaml` có đủ endpoint của các module sắp code
- [ ] Ma trận phân quyền phủ hết endpoint đó
- [ ] State machine của Project đã chốt
- [ ] Skeleton chạy được: đăng nhập bằng tài khoản seed, gọi được một endpoint mẫu, FE hiện được trang mẫu
- [ ] `dev-setup.md`: một thành viên khác làm theo và chạy được trên máy mình
- [x] Constitution đã cập nhật

## 16. Khi có góp ý của TA hoặc cần đổi thiết kế

1. Sửa tài liệu thiết kế trước (ERD, OpenAPI, state machine…), mở PR, người phụ trách các module bị ảnh hưởng review.
2. Nếu đổi quy định chung thì cập nhật constitution.
3. Với module đã code: sửa `spec.md` → chạy lại `/speckit.plan` → `/speckit.tasks` → implement phần chênh lệch.
4. Ghi thay đổi vào `Changes.md` (với tài liệu nộp bài) ngay khi sửa.
