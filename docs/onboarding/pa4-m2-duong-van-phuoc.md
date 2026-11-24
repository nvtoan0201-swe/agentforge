# Onboarding PA4 - M2 - Dương Văn Phước

Chào Phước, đây là hướng dẫn riêng cho bạn trong Sprint 4 (PA4), 24/11 – 26/11/2026. Quy ước chung (chia việc, lịch, file, Spec Kit song song, quy ước vẽ sơ đồ) nằm ở [pa4-common.md](pa4-common.md). **Đọc file đó trước.** Đây là tài liệu nội bộ, không nộp.

## 1. Vai trò của bạn

- **Vai trò:** Product / Requirements, backend marketplace. Bạn làm phần nền của 009 (bảng, hosted agent, review, trang Delivery) và phần kiến trúc nặng điểm nhất: **C4 Level 2, Level 3 (25 điểm) và deployment (5 điểm)**.
- Bạn **review mọi PR của M1** (AF-74, AF-76, AF-81, AF-87, AF-91).
- **PR migration của AF-78 phải merge trưa 25/11**: M4 (AF-79) và M1 (AF-81) cần bảng `deployments`.

## 2. Task của bạn

| Jira | Việc | Kết quả | Reviewer | Start | Due |
|---|---|---|---|---|---|
| AF-78 | 009: migration, `ProjectApproved`, quản lý hosted agent, hội thoại cho client, review, trang `/projects/:id/delivery` | Code `delivery` (BE + FE) + test | M1 | 25/11 | 25/11 |
| AF-83 | C4 Level 2 + Level 3 backend, frontend | `software-architecture.md` mục 3, 4, 5 | M1 | 25/11 | 26/11 |
| AF-84 | Deployment diagram | `software-architecture.md` mục 6 | M1 | 26/11 | 26/11 |

## 3. AF-78: Nền của 009

### Đọc trước

- [code/009-delivery.md](code/009-delivery.md) mục 9.1, 9.2, 9.4, 9.6, Test bắt buộc.
- `data-model.md` 3.7, `state-machines.md` 7, `auth-and-permissions.md` 3.3, `openapi.yaml` tag `delivery`, board `Delivery`.
- `src/specs/009-delivery-reviews/tasks.md` phase "AF-78 ..." (sau khi AF-75 merge tối 24/11).

### Làm thế nào

1. **PR 1 - nền (sáng 25/11):** nhánh `feat/AF-78-delivery-foundation`. Chạy `/speckit-implement` chỉ các task migration, model, handler `ProjectApproved`, đăng ký router, seed của phase AF-78. Chạy migrate trên DB trống và seed. Mở PR, nhắn M1 review ngay.
2. **PR 2 - phần còn lại (chiều 25/11):** nhánh `feat/AF-78-delivery-management` từ `main` mới. Các endpoint deployment, rotate-key, hội thoại cho client, ba endpoint review, trang Delivery.
3. Trang Delivery theo board `Delivery` đúng từng khối; builder chỉ thấy phần review và tải gói bị ẩn.
4. Lệnh kiểm tra ở `code/README.md` Bước 5. Dán kết quả và ảnh trang vào PR.

### Đạt yêu cầu khi

- Duyệt project → đúng một deployment `ACTIVE`, `public_key` dạng `agt_` + 22 ký tự.
- `PATCH` kiểm đúng giới hạn (300 ký tự, tối đa 10 origin `https://`, 1 đến `HOSTED_MAX_DAILY_LIMIT`); đổi key thì key cũ trả `DEPLOYMENT_NOT_FOUND`.
- Builder không đọc được hội thoại khách; review lần hai `REVIEW_ALREADY_SUBMITTED`.

## 4. AF-83: C4 Level 2 và Level 3

M5 tạo khung `docs/analysis-and-design/software-architecture.md` tối 24/11. Bạn viết mục 3, 4, 5. **Viết nháp ngày 25/11, chốt lại theo code sau 12:00 26/11.**

### Nguồn

- `architecture.md` mục 3 (sơ đồ Components cũ), 4 (tech stack), 5 (AI); `modules.md` mục 2, 4, 5; `frontend-architecture.md` mục 2, 3, 3.1, 4, 5.
- **Code thật**: `src/backend/app/main.py`, `app/modules/*/`, `app/shared/`, `src/frontend/src/app/`, `src/frontend/src/modules/*/`, `src/frontend/src/shared/`, `src/frontend/src/widget/`, `vite.config.ts`.

### Mục 3: Container (Level 2)

Các container của hệ thống (kiểm lại với code trước khi vẽ):

| Container | Công nghệ | Giao tiếp |
|---|---|---|
| Single-Page Application | React, TypeScript, Vite, TanStack Query, shadcn/ui | HTTPS JSON tới API; chạy trong trình duyệt của client, builder, admin |
| Public chat page | Cùng bundle SPA, route `/a/:publicKey`, API client riêng không gửi token | HTTPS JSON tới `/api/v1/public/...` |
| Widget script `widget.js` | TypeScript, entry thứ hai của Vite | Chạy trên website của client, mở iframe tới public chat page; không gọi API |
| API Application | Python 3.12, FastAPI, SQLAlchemy, modular monolith | SQL tới DB; HTTPS tới AI provider và business API |
| Database | PostgreSQL 16 + pgvector | TCP 5432 từ API |
| File storage | Thư mục trên đĩa (`STORAGE_DIR`, `shared/storage.py`) | API đọc ghi file |

Hệ thống ngoài: AI provider (OpenCode Go, DeepSeek; chat completions OpenAI-compatible), provider riêng của builder (preview, ADR-011), business API của builder (action LIVE). Người: Client, Builder, Administrator, Visitor. Mô hình embedding (fastembed) chạy **trong** API, là component, không phải container.

Mỗi container một đoạn: trách nhiệm và dịch vụ cung cấp; công nghệ; giao tiếp với container khác (giao thức, cổng, xác thực).

### Mục 4: Component backend (Level 3)

Zoom vào API Application. Component gợi ý (lấy tên thư mục thật):

- Router `/api/v1` (`main.py`) và các module: `accounts`, `requests`, `proposals`, `wallet`, `agents`, `testchat`, `delivery`, `admin`. Mỗi module có `router.py` → `service.py` → `repository.py` → `models.py`.
- Shared: `auth.py` (JWT, phân quyền), `events.py` (event giữa module), `ai/` (gateway `live.py`/`fake.py`, `agent_core.py`, `embedder.py`), `net.py` (HTTP ra ngoài an toàn), `storage.py`, `rate_limit.py`, `db.py`, `crypto.py`.
- Đề cho phép không vẽ mọi feature: nên vẽ **một sơ đồ tổng** (module + shared) và **một sơ đồ chi tiết luồng AI** (testchat, delivery → `AgentRuntime` → `agent_core` → gateway, `KnowledgeService` → pgvector, `UsageService`, `net.py`).
- Mũi tên giữa module phải đúng `modules.md` mục 4 (ví dụ `delivery --> agents`, `delivery --> wallet`). Kiểm bằng `grep -rn "from app.modules" src/backend/app/modules/<module>`.

### Mục 5: Component frontend (Level 3)

Zoom vào SPA: `app/` (router, layouts, query client), `shared/api` (API client, type sinh từ OpenAPI), `shared/auth` (phiên đăng nhập, refresh), `shared/ui` (design system), các module trang (`modules/<module>/pages`, `api.ts`, `schemas.ts`), public chat page và widget. Vẽ một sơ đồ tổng; mũi tên ghi "calls", "renders", "uses".

Mỗi component một dòng trong bảng: tên, trách nhiệm, quan hệ với component khác.

### Cách làm

1. Nhánh `docs/AF-83-c4-container-component`, mở Claude Code ở thư mục gốc repo, chạy prompt 6.1.
2. Đọc lại từng mũi tên, mở file code tương ứng để chắc nó tồn tại.
3. Sau 12:00 26/11: `git pull`, chạy lại prompt 6.2 để đối chiếu với code cuối, sửa chỗ lệch, mở PR.

## 5. AF-84: Deployment diagram

Hệ thống đang chạy thật trên AWS (do M1 deploy, region ap-southeast-2). Hỏi M1 nếu có thay đổi trước khi chốt:

| Node | Dịch vụ | Chạy gì | Giao tiếp |
|---|---|---|---|
| Thiết bị người dùng | Trình duyệt | SPA, public chat page; `widget.js` trên website của client | HTTPS 443 tới CloudFront |
| CDN | Amazon CloudFront | Điểm vào HTTPS, chuyển tiếp mọi request về EC2 | HTTP 80 tới EC2 (chỉ CloudFront được vào, security group) |
| Máy chủ ứng dụng | Amazon EC2 t4g.small (Amazon Linux 2023, arm64, 20 GB gp3) | nginx (phục vụ `dist/` của frontend, proxy `/api` tới backend); backend uvicorn chạy bằng systemd; thư mục file storage | nginx → uvicorn qua HTTP localhost |
| Database | Docker container `pgvector/pgvector:pg16` trên cùng EC2 | PostgreSQL + pgvector | TCP 5432 chỉ trên 127.0.0.1 |
| Lưu bản phát hành | Amazon S3 | Gói release và script cài đặt | EC2 tải qua HTTPS bằng IAM role |
| Quản trị | AWS Systems Manager | Chạy lệnh cài đặt, không mở SSH | |
| Hệ thống ngoài | AI provider, business API | | HTTPS 443 từ backend |

Môi trường dev (Docker Compose cho DB, `uv run fastapi dev`, `npm run dev`) chỉ cần một đoạn ngắn. Không ghi ID tài nguyên, IP, tên bucket hay bất kỳ bí mật nào vào tài liệu.

Nhánh `docs/AF-84-deployment-diagram` (hoặc chung PR với AF-83 nếu gấp, ghi cả hai mã). Prompt 6.3.

## 6. Prompt mẫu

### 6.1 Container và Component (AF-83)

```text
Read AGENTS.md and docs/onboarding/pa4-common.md Sections 4 and 6 first.

Task: write Sections 3, 4 and 5 of docs/analysis-and-design/software-architecture.md (the skeleton already exists; keep its headings and Performed by lines; my line is "> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước").
- Section 3: a C4 Level 2 Container diagram of AgentForge in a Mermaid flowchart with C4-style labels (not the experimental C4 syntax), then for each container a short description of its responsibility and services, its technology, and how it communicates with the other containers (protocol, port, authentication).
- Section 4: C4 Level 3 Component diagrams of the backend API container: one overview of the modules and shared components, and one detailed diagram of the AI flow (testchat and delivery through AgentRuntime, agent_core, the AI gateway, KnowledgeService with pgvector, UsageService and net.py). Then a table: component, responsibility, relationships.
- Section 5: a C4 Level 3 Component diagram of the frontend SPA container (app shell and router, shared/api, shared/auth, shared/ui, the module pages, the public chat page, the widget), then the same table.

Sources: the real code in src/backend/app and src/frontend/src (it wins over documents), docs/analysis-and-design/architecture.md Sections 3 to 5, modules.md Sections 2, 4 and 5, frontend-architecture.md.
Rules:
- Every component name must be an existing folder, file or class. Every arrow must exist in the code (an import or an HTTP call). Check with grep before drawing it.
- Label every arrow with what it does and the protocol.
- Under each diagram put a caption "*Figure N: ...*".
- English, concise sentences. Do not edit any other file. Do not commit or push.
Output: the sections, then a list of every arrow with the file that proves it.
```

### 6.2 Đối chiếu với code cuối (AF-83, sau code freeze)

```text
Compare Sections 3 to 6 of docs/analysis-and-design/software-architecture.md with the current code in src/ on main.
List every container, component or arrow in the diagrams that does not exist in the code, and every module, shared component, route or external call in the code that is missing from the diagrams.
Then fix the sections. Do not edit any other file.
```

### 6.3 Deployment (AF-84)

```text
Read docs/onboarding/pa4-m2-duong-van-phuoc.md Section 5 and docs/onboarding/pa4-common.md Section 6.
Task: write Section 6 of docs/analysis-and-design/software-architecture.md: a Mermaid deployment diagram of the production deployment (nodes as subgraphs, containers inside the node that runs them, arrows labelled with the protocol and port), a short note on the development setup, and a table with one row per node: hardware or cloud service, containers or components it runs, protocols to other nodes.
Use only the containers of Section 3. Do not include resource IDs, IP addresses, bucket names or secrets. Do not edit any other file.
```

## 7. Checklist riêng

- [ ] PR nền AF-78 merge trưa 25/11, đã báo M1 và M4.
- [ ] Trang Delivery khớp board, builder không thấy phần của client.
- [ ] Mọi mũi tên trong sơ đồ có file code chứng minh; đã đối chiếu lại sau code freeze.
- [ ] Mỗi container, component, node đều có đoạn mô tả.
- [ ] Đã review kịp các PR của M1.
- [ ] Checklist chung ở [pa4-common.md](pa4-common.md) mục 9.
