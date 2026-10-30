# 001 – Khung dự án và design system

**Mục tiêu:** dựng toàn bộ phần dùng chung (DB, backend `shared/`, AI gateway, frontend shell, design system) và tạo sẵn mọi "điểm chung" để sau đó 8 module code song song mà không phải sửa file chung.

**Branch:** `feat/AF-<id>-platform-foundation`

Quy trình chung (branch, triển khai, PR) xem [README.md](README.md).

## Đọc trước

- [architecture.md](../../analysis-and-design/architecture.md): mục 3 (thành phần), 4 (stack và mục 4.4 gói phụ), 5 (AI gateway, 5.1 runtime rules), ADR-001 đến ADR-010
- [conventions.md](../../analysis-and-design/conventions.md): mục 1 (cấu trúc backend), 3 (code rules), 4 (testing), **6.1 (những gì khung phải dựng sẵn)**
- [modules.md](../../analysis-and-design/modules.md): mục 5 (interface của từng module, để viết stub), mục 6 (event), mục 8 (thư mục module)
- [api-conventions.md](../../analysis-and-design/api-conventions.md): mục 2 (response envelope), 3 (phân trang), 4 (format lỗi), 5.1 (mã lỗi chung), 7 (rate limit)
- [auth-and-permissions.md](../../analysis-and-design/auth-and-permissions.md): mục 2.2 (JWT), mục 4 (dependency kiểm tra quyền)
- [frontend-architecture.md](../../analysis-and-design/frontend-architecture.md): toàn bộ
- [dev-setup.md](../../analysis-and-design/dev-setup.md): toàn bộ (khung phải chạy đúng như tài liệu này mô tả)
- [data-model.md](../../analysis-and-design/data-model.md): mục 1 (quy ước), 4 (migration), 6 (seed)

## Phạm vi

| Có trong 001 | Không có trong 001 |
|---|---|
| Docker, Alembic, migration đầu tiên (chỉ bật extension `vector`) | Bảng nghiệp vụ của module (mỗi module tự tạo) |
| `shared/` backend đầy đủ | Logic nghiệp vụ: đăng nhập, ví, request… |
| 8 thư mục module có router rỗng và `service.py` stub | Endpoint thật của module |
| AI gateway (fake và live), khung `agent_core.py` | Prompt cụ thể và runtime đầy đủ (006) |
| Frontend shell, API client, auth state, design system, placeholder cho mọi route | Trang thật của module |

> Lưu ý: ví nền tảng **không** tạo ở 001, vì bảng `wallets` thuộc module `wallet`. Migration đầu tiên của 004 tạo bảng rồi tạo ví nền tảng ngay sau đó (`data-model.md` mục 4).

## Yêu cầu triển khai

```text
Feature: Platform foundation for AgentForge.

Developers of eight business modules need a shared, working foundation before any business feature is built, so that each module can be developed, tested and merged independently.

The foundation must provide:
- A local development environment that any team member can start from an empty machine by following the development setup guide, including the database with vector search support.
- A backend application that exposes a versioned REST API, returns every success and error in one consistent format, authenticates users with short-lived access tokens, checks roles, paginates lists, limits request rates, stores uploaded files, publishes domain events between modules and logs without leaking secrets.
- An AI gateway with a deterministic fake mode for development and tests and a live mode for the real provider, plus a local embedding model.
- Eight empty business modules (accounts, requests, proposals, agents, testchat, wallet, delivery, admin) that are already registered in the application, each exposing its agreed public interface as a stub that returns fixed data.
- A seed runner that loads the same demo data on every machine by calling each module's seed step.
- A frontend application shell with sign-in state, role-based navigation, an API client generated from the API contract, placeholder pages for every planned route, and a mock API for working before the backend exists.
- A design system: colour, typography and spacing tokens, the shared components listed in the frontend architecture, two layouts, five page templates (list, detail, form, wizard, chat) with loading, empty and error states, and a development-only page that shows all of them.
- Automated checks: tests run against a separate test database, a test fails if any non-public endpoint has no authentication, and lint, format and type checks run for backend and frontend.

Success criteria: a second team member follows the setup guide and, in under 30 minutes, has the database, backend and frontend running, can open the API documentation, sees the navigation with all placeholder pages, and all automated checks pass.
```

## Ràng buộc kỹ thuật

```text
Follow AGENTS.md and the project constitution.
The design is fixed in ../docs/analysis-and-design/. Read architecture.md (Sections 3–5, ADR-001..010), conventions.md (Sections 1, 3, 4 and 6.1), modules.md (Sections 5, 6, 8), api-conventions.md, auth-and-permissions.md (Sections 2.2 and 4), frontend-architecture.md, dev-setup.md and data-model.md (Sections 1, 4, 6).

Constraints:
- Use exactly the stack and packages in architecture.md Section 4 and 4.4. Do not add any other library.
- Folder layout exactly as conventions.md Section 1 and frontend-architecture.md Section 2.
- Create every shared contact point listed in conventions.md Section 6.1: all 8 module routers registered in main.py, all 8 routes.tsx registered in router.tsx with placeholder pages for every route in frontend-architecture.md Section 3, the full role-based side menu, all event classes of modules.md Section 6 in shared/events.py, the seed runner calling modules/<module>/seed.py, the generated schema.d.ts, and a stub service.py per module implementing the interfaces of modules.md Section 5 with fixed data.
- The first Alembic migration only enables the vector extension. Business tables are created by the modules.
- shared/ai: ChatModel and Embedder protocols, a fake implementation that follows the JSON protocol of architecture.md Section 5.1, and a live implementation using the openai SDK with AI_BASE_URL, JSON requested in the prompt and one repair attempt (Section 5). Embedder uses fastembed with EMBEDDING_MODEL. Add an empty skeleton of shared/ai/agent_core.py with the functions described in Section 5.1, raising NotImplementedError.
- Design system: shadcn/ui on Radix, lucide-react, sonner (ADR-010); tokens in tailwind.config.ts; components of frontend-architecture.md Section 7; PublicLayout and AppLayout; five page templates; a /dev/ui page enabled only in development.
- Environment variables exactly as dev-setup.md Section 4; create src/.env.example, src/backend/.env.example and src/frontend/.env.example with names only.
- Tests: conftest.py with a test database and auth_headers(); a test that lists all routes and fails if a non-public route has no auth dependency; tests for the error handler, pagination, rate limiter and the fake AI model.
```

## Các việc

### 1.2 Database 🟢
- `src/docker-compose.yml` dùng image `pgvector/pgvector` (PostgreSQL 16), đọc `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` từ `src/.env`.
- Alembic một lịch sử chung trong `src/backend/migrations/`. Migration đầu tiên: `CREATE EXTENSION IF NOT EXISTS vector`.
- Script hoặc fixture tạo DB test `agentforge_test`.
- **Xong khi:** `docker compose up -d db` → `uv run alembic upgrade head` chạy được trên DB trống.

### 1.3 Backend `shared/` 🟡
- `config.py`: `Settings` bằng pydantic-settings, đủ biến của `dev-setup.md` mục 4.1. Nơi duy nhất đọc biến môi trường.
- `db.py`: engine, `get_db` (session cho mỗi request), `Base`, helper transaction.
- `errors.py`: `AppError(code, status, message, details)`. Handler chuyển mọi lỗi (gồm lỗi validate của Pydantic, 404, 500) thành format của `api-conventions.md` mục 4, có `traceId`.
- `auth.py`: ký và kiểm tra JWT; `get_current_user` (tải lại user mỗi request; user bị khóa thì trả `USER_BLOCKED`), `require_roles(...)`, `require_approved_builder`. Lúc này chỉ đọc user qua `accounts` stub.
- `events.py`: đủ các class event của `modules.md` mục 6 (`UserRegistered`, `RequestCancelled`, `AgentVersionSubmitted`, `ProjectApproved`, `ProjectChangesRequested`, `ProjectClosed`) và `publish`/`subscribe`, chạy đồng bộ trong cùng transaction.
- `pagination.py`: `Page[T]`, tham số `page`, `pageSize` (mặc định và tối đa theo `api-conventions.md` mục 3).
- `storage.py`: interface `Storage` và bản lưu đĩa local tại `STORAGE_DIR`.
- `rate_limit.py`: bộ đếm trong bộ nhớ, giới hạn theo IP, theo user, theo conversation, đúng bảng `api-conventions.md` mục 7.
- `logging.py`: log có `traceId`, không bao giờ log mật khẩu, token, key.
- **Xong khi:** có unit test cho errors, pagination, rate_limit, JWT.

### 1.4 Khung 8 module backend 🟡
- Mỗi module có `router.py` (rỗng), `service.py`, `repository.py`, `models.py`, `schemas.py`, `errors.py`, `seed.py`, `events.py`, theo `modules.md` mục 8.
- `service.py` mỗi module: class interface đúng `modules.md` mục 5, trả dữ liệu cố định (stub), có docstring ghi "STUB – replaced by feature 00X".
- `main.py` đăng ký đủ 8 router, mỗi module 1 dòng.
- `scripts/seed.py` gọi `seed()` của 8 module theo thứ tự `accounts → wallet → requests → proposals → agents → testchat → delivery → admin`; từ chối chạy khi `APP_ENV=production`.

### 1.5 Test và chất lượng code 🟢
- `tests/conftest.py`: DB test (tạo bảng bằng `alembic upgrade head`, dọn dữ liệu giữa các test), `client`, `auth_headers(role)`.
- Test liệt kê mọi route, fail nếu route không thuộc `/api/v1/public/` và `/auth/*` công khai mà thiếu dependency auth.
- Cấu hình ruff, mypy trong `pyproject.toml`.

### 1.6 AI gateway 🟡
- `shared/ai/ChatModel.complete(messages, response_format)` và `Embedder.embed(texts)`.
- Bản **live**: SDK `openai` với `AI_BASE_URL`, `AI_API_KEY`, `AI_MODEL`, timeout 30 giây, retry 1 lần khi timeout hoặc 5xx, `AI_MAX_OUTPUT_TOKENS`. Khi cần JSON: thêm chỉ dẫn "chỉ trả JSON" vào prompt, lấy object JSON đầu tiên, sai thì yêu cầu sửa 1 lần, sai nữa thì `AI_PROVIDER_ERROR`.
- Bản **fake** (`AI_MODE=fake`): kết quả cố định, theo đúng giao thức JSON ở `architecture.md` mục 5.1 (trả 3 câu hỏi, 1 brief, câu trả lời của agent dựa trên chunk được đưa vào).
- `Embedder` dùng fastembed với `EMBEDDING_MODEL` (model đa ngôn ngữ 384 chiều). Nạp model một lần, dùng lại.
- `agent_core.py`: chỉ tạo khung hàm theo mục 5.1, 006 sẽ viết nội dung.
- **Xong khi:** test bằng fake model pass. Gọi thử live một lần (nếu có key) và ghi kết quả vào PR.

### 1.7 Khung frontend 🟢
- Vite + React + TypeScript, Tailwind, khởi tạo shadcn/ui, ESLint, Prettier, Vitest + jsdom + Testing Library, MSW.
- Hai entry build: app chính và `src/widget/widget.ts` (chỉ cần file rỗng, 009 làm tiếp).

### 1.8 API client và đăng nhập FE 🟡
- `npm run gen:api` sinh `shared/api/schema.d.ts` từ `../../docs/analysis-and-design/api/openapi.yaml`.
- `shared/api/client.ts` (openapi-fetch): gắn `Authorization`, bóc `{data}`, gặp `TOKEN_EXPIRED` thì gọi `/auth/refresh` một lần (dùng chung cho các request đồng thời) rồi gọi lại, đổi lỗi thành `ApiError`, `credentials: "include"` chỉ cho `/auth/*`.
- `AuthProvider` (token trong bộ nhớ, gọi refresh khi mở app), `RequireRole` (theo vai trò và trạng thái duyệt builder).
- `npm run mock` chạy Prism từ `openapi.yaml` ở cổng 4010.

### 1.9 Design system: token 🟢
- Màu: primary, neutral (thang 50–950), success, warning, danger, info. Font, thang cỡ chữ, khoảng cách, bo góc, bóng.
- Đặt trong `tailwind.config.ts` và biến CSS theme của shadcn/ui.
- Bảng màu cho mọi status (request, proposal, project, escrow, document, deployment), định nghĩa một lần cho `StatusBadge`.
- Ghi bảng token đã chốt vào `frontend-architecture.md` mục 7 (PR tài liệu đi kèm).

### 1.10 Design system: component 🟡
- Đủ component của `frontend-architecture.md` mục 7: `Page`, `PageHeader`, `Card`, `Tabs`, `EmptyState`, `TextField`, `TextArea`, `Select`, `TagInput`, `MoneyInput`, `DateInput`, `FileDrop`, `FormError`, `Button` (primary, secondary, danger, ghost), `ConfirmDialog`, `Table`, `Pagination`, `StatusBadge`, `MoneyText`, `Rating`, `Toast`, `Spinner`, `Skeleton`, `ErrorState`.
- Mỗi component có trạng thái disabled, loading, lỗi (nếu áp dụng), có label và `aria-label`.
- `shared/lib`: `formatCents`, `formatDate`, `formatDateTime`, `applyServerErrors(form, apiError)`.

### 1.11 Design system: layout và mẫu trang 🟡
- `PublicLayout` (trang công khai), `AppLayout` (header, menu bên theo Client, Builder, Admin, responsive từ 360 px).
- 5 mẫu trang: **List** (lọc, bảng, phân trang), **Detail** (header, thông tin, hành động), **Form** (các trường, lỗi dưới trường, nút lưu), **Wizard** (bước, tiến trình, quay lại), **Chat** (danh sách tin, ô nhập, trạng thái đang trả lời).
- Mỗi mẫu có trạng thái loading (`Skeleton`), rỗng (`EmptyState`), lỗi (`ErrorState`).
- Pattern: lỗi validate hiện dưới trường; lỗi server hiện bằng toast; thao tác nguy hiểm phải qua `ConfirmDialog`.

### 1.12 Khung 8 module frontend 🟢
- 8 thư mục `src/modules/<module>/` có `routes.tsx`, `api.ts` (rỗng), `pages/` với placeholder cho mọi route trong `frontend-architecture.md` mục 3.
- `router.tsx` đăng ký 8 file routes, mỗi module 1 dòng. Route có `RequireRole` đúng cột Access.
- Menu bên hiện đủ mục theo vai trò.

### 1.13 Trang `/dev/ui` 🟢
- Chỉ bật khi `import.meta.env.DEV`. Hiện mọi component với mọi biến thể và 5 mẫu trang, có đoạn code mẫu cách dùng.

### 1.14 Chạy thử 🟢
- Một thành viên khác làm theo `dev-setup.md` trên máy mình, ghi lại chỗ vướng và sửa tài liệu.

## Test bắt buộc
- Handler lỗi trả đúng format cho lỗi validate, `AppError`, 404, 500.
- JWT: token hết hạn trả `TOKEN_EXPIRED`, token sai trả `UNAUTHENTICATED`.
- Route không public thiếu auth thì test fail.
- Rate limiter chặn đúng ngưỡng.
- Fake `ChatModel` trả đúng giao thức JSON; parser JSON của bản live xử lý được JSON lẫn trong text.
- Frontend: `client.ts` tự refresh một lần khi gặp `TOKEN_EXPIRED`; `RequireRole` chặn sai vai trò.

## Lỗi hay gặp
- Đọc `os.environ` ở chỗ khác ngoài `config.py`.
- Viết luôn logic đăng nhập hay ví vào khung. Không làm, đó là việc của 002 và 004.
- Quên đăng ký module hoặc route, khiến người sau phải sửa `main.py` hoặc `router.tsx`.
- Cài thêm thư viện ngoài mục 4.4.

## Checklist bàn giao
- [ ] `docker compose up` → `alembic upgrade head` → `seed.py` chạy trên DB trống
- [ ] Backend có `/docs`; lỗi trả đúng format
- [ ] Mọi test, lint, type check pass
- [ ] Frontend chạy, gọi được backend và Prism mock; menu đủ trang placeholder; `/dev/ui` hiện đủ component
- [ ] 8 module đã đăng ký ở cả backend và frontend, mỗi `service.py` có stub
- [ ] Một người khác chạy được theo `dev-setup.md`
- [ ] Merge vào `main` và báo cả nhóm bắt đầu 002–006
