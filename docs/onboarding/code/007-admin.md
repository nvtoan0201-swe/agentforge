# 007 – Administration (PA3)

**Mục tiêu:** admin duyệt hoặc từ chối hồ sơ builder, khóa hoặc mở khóa user, quản lý template agent, xử lý báo cáo vi phạm (quyết định tiền đang giữ: giải ngân, hoàn tiền hoặc bác bỏ) và xem toàn bộ giao dịch. Thành viên project gửi được báo cáo vi phạm. Đây là nhóm chức năng demo cho **PA3**.

**Module:** `admin` · **Thư mục Spec Kit:** `src/specs/007-administration` · **Branch:** `feat/AF-<id>-administration`

Quy trình chung xem [README.md](README.md).

> `admin` gần như không có logic riêng: ngoài bảng báo cáo vi phạm, mọi thao tác đều gọi interface của module sở hữu (`modules.md` mục 4). Cần sẵn trước khoảng **05/11**: 002 (`UserService`, `BuilderService`), 004 (`list_all_transactions`), 005 (`open_dispute`, `resolve_dispute`), endpoint template của 006. Nếu trễ, PA3 đổi sang demo 004.

## Đọc trước

- [state-machines.md](../../analysis-and-design/state-machines.md): mục 4 (các dòng `DISPUTED`), mục 8 (user, builder profile, violation report)
- [data-model.md](../../analysis-and-design/data-model.md): mục 3.7 (`violation_reports`)
- [modules.md](../../analysis-and-design/modules.md): mục 4, mục 5.1, 5.3, 5.6, mục 7 (resolve report)
- [sequence-diagrams.md](../../analysis-and-design/sequence-diagrams.md): mục 6 (xử lý báo cáo)
- [auth-and-permissions.md](../../analysis-and-design/auth-and-permissions.md): mục 3.3 (template), mục 3.5
- [frontend-architecture.md](../../analysis-and-design/frontend-architecture.md): route `/admin/*`, `/projects/:id/report`
- [api-conventions.md](../../analysis-and-design/api-conventions.md): mã `REPORT_*`
- `openapi.yaml`: tag `admin`; tag `agents` phần `/templates`

## Phạm vi

| Loại | Nội dung |
|---|---|
| Bảng | `violation_reports` |
| Endpoint (10) | `POST /projects/{id}/reports`; `GET /admin/builders`, `POST /admin/builders/{id}/approve`, `/reject`; `GET /admin/users`, `POST /admin/users/{id}/block`, `/unblock`; `GET /admin/reports`, `POST /admin/reports/{id}/resolve`; `GET /admin/transactions` |
| Trang | `/admin/builders`, `/admin/users`, `/admin/reports`, `/admin/templates` (gọi endpoint của `agents`), `/admin/transactions`, `/projects/:id/report` |
| Dùng của module khác | `UserService` (`list_users`, `block_user`, `unblock_user`, `get_users`), `BuilderService` (`list_builders`, `set_approval`), `ProjectService` (`require_member`, `get_project`, `open_dispute`, `resolve_dispute`), `WalletService.list_all_transactions` |
| Cung cấp cho module khác | Không có |

## Prompt Specify

```text
SPECIFY_FEATURE_DIRECTORY=specs/007-administration

Feature: Marketplace administration.

Administrators keep the marketplace trustworthy: only reviewed builders can work, abusive users can be stopped, templates are curated, and disputes over held payments are decided fairly.

User stories:
1. As an administrator, I list builder profiles by approval status and approve or reject a pending profile. A rejected builder can edit the profile and is reviewed again.
2. As an administrator, I search users by email or name, filter by role and status, and block or unblock a user. A blocked user is signed out everywhere and cannot sign in.
3. As an administrator, I create, edit and deactivate agent templates; deactivated templates are hidden from builders but kept for existing agents.
4. As a client or builder of a project, I report a violation with a reason (non-delivery, poor quality, abuse, other) and a description (20–2,000 characters). The project is frozen in a disputed state; only one report can be open per project.
5. As an administrator, I list reports (open first) and resolve one by releasing the held payment to the builder, refunding it to the client, or dismissing the report, which returns the project to its previous status. I add a note explaining the decision.
6. As an administrator, I list all wallet transactions with filters.

Rules: every money decision is applied exactly once, even if the administrator clicks twice; a resolved report cannot be resolved again.
```

## Prompt Plan

```text
Follow the constitution (.specify/memory/constitution.md), principles I–X.
Design documents (fixed): ../docs/analysis-and-design/state-machines.md Sections 4 and 8, data-model.md Section 3.7, modules.md Sections 4, 5.1, 5.3, 5.6 and 7, sequence-diagrams.md Section 6, auth-and-permissions.md Sections 3.3 and 3.5, frontend-architecture.md Section 3, api-conventions.md, the admin tag and the /templates endpoints of api/openapi.yaml.

Constraints:
- Module admin only (backend/app/modules/admin/, its tests, frontend/src/modules/admin/, migrations "admin: ...").
- admin owns only violation_reports. Every other action calls the owning module's service interface; never read or write other modules' tables.
- Report: ProjectService.require_member, REPORT_ALREADY_OPEN check, insert report OPEN, ProjectService.open_dispute, in one transaction.
- Resolve: lock the report row, REPORT_ALREADY_RESOLVED check, ProjectService.resolve_dispute(outcome), report RESOLVED with resolution, note and resolved_by, in one transaction.
- /admin/templates calls the agents module's /templates endpoints from frontend/src/modules/admin/api.ts.
- Frontend: list page template for every admin page, ConfirmDialog for approve, reject, block, unblock and resolve. No new libraries.
```

## Các việc

### 7.0 Thiết kế màn hình 🟢
- `/admin/builders`: tab theo trạng thái duyệt, bảng builder, xem nhanh hồ sơ, nút duyệt và từ chối.
- `/admin/users`: ô tìm, lọc vai trò và trạng thái, nút khóa và mở khóa.
- `/admin/reports`: danh sách (báo cáo mở lên đầu), chi tiết project và mô tả, 3 nút quyết định kèm ô ghi chú.
- `/admin/templates`: danh sách, form tạo và sửa (dùng lại cấu trúc form của trình chỉnh sửa agent ở mức đơn giản), bật và tắt.
- `/admin/transactions`: bảng có bộ lọc.
- `/projects/:id/report`: form chọn lý do và mô tả.

### 7.1 Database 🟢
- Migration `admin: create violation_reports`: theo `data-model.md` mục 3.7, `CHECK` cho `reason`, `status`, `resolution`; index `(status, created_at)`, `project_id`.
- Seed: không bắt buộc. Nếu có, thêm một báo cáo `OPEN` trên project `IN_PROGRESS` để demo.

### 7.2 Backend người dùng 🟢
- `GET /admin/builders?approvalStatus=` → `BuilderService.list_builders`.
- `POST /admin/builders/{id}/approve` và `/reject` → `BuilderService.set_approval`.
- `GET /admin/users` → `UserService.list_users`; `POST .../block` và `/unblock` → `UserService`.
- Mọi endpoint dùng `require_roles("ADMIN")`.

### 7.3 Backend báo cáo và giao dịch 🟡
- `POST /projects/{id}/reports`: thành viên project; một transaction như prompt Plan.
- `GET /admin/reports`: lọc theo trạng thái, phân trang, kèm tóm tắt project.
- `POST /admin/reports/{id}/resolve`: một transaction như prompt Plan; `RELEASE` và `REFUND` đi qua `ProjectService`, `ProjectService` gọi `EscrowService`.
- `GET /admin/transactions` → `WalletService.list_all_transactions`.

### 7.4 Frontend quản trị 🟢
- `/admin/builders`, `/admin/users`, `/admin/transactions` theo mẫu trang List.

### 7.5 Frontend báo cáo và template 🟡
- `/admin/reports` và `/projects/:id/report` (link từ tab Report của trang project).
- `/admin/templates` gọi `/templates` (GET, POST, PATCH); lỗi `AGENT_CONFIG_INVALID` gắn vào trường.

### 7.6 Video demo PA3 🟢
- Kịch bản gợi ý: đăng ký builder mới → admin duyệt → builder gửi báo giá → client chọn → client báo cáo vi phạm → admin hoàn tiền → kiểm tra ví hai bên → admin khóa một user, user đó không đăng nhập được.
- Có thuyết minh, up YouTube (Unlisted), dán link vào bài nộp.

## Test bắt buộc
- Mọi endpoint `/admin/*`: user không phải admin bị chặn (`FORBIDDEN`).
- Báo cáo: người ngoài project bị `NOT_FOUND`; báo cáo thứ hai khi đã có báo cáo mở thì `REPORT_ALREADY_OPEN`; project `APPROVED` không báo cáo được (`PROJECT_INVALID_STATE`).
- Xử lý: `RELEASE`, `REFUND`, `DISMISS` cho đúng trạng thái project và đúng tiền; xử lý lần hai thì `REPORT_ALREADY_RESOLVED`; hai request xử lý đồng thời chỉ một cái thành công.
- Khóa user: refresh token của user bị thu hồi.
- Unit test dùng stub cho `ProjectService`, `UserService`, `WalletService`.

## Lỗi hay gặp
- Đọc thẳng bảng `users`, `projects`, `transactions` để làm trang admin. Phải gọi service của module sở hữu.
- Tự đổi trạng thái project trong `admin`. Chỉ `ProjectService` được đổi.
- Thiếu `ConfirmDialog` cho các thao tác chuyển tiền hoặc khóa người dùng.

## Checklist trước PR
- [ ] 10 endpoint đúng `openapi.yaml`
- [ ] Không truy cập bảng của module khác
- [ ] Video demo đã quay và có link
