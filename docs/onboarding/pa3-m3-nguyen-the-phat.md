# Onboarding PA3 - M3 - Nguyễn Thế Phát

Chào Phát, đây là hướng dẫn riêng cho bạn trong Sprint 3 (PA3), 08/11 – 11/11/2026. Quy ước chung của cả nhóm (vị trí file, danh sách use case, mẫu đặc tả, cách làm prototype, quy trình PR) nằm ở [pa3-common.md](pa3-common.md). **Đọc file đó trước.** Đây là tài liệu nội bộ, không nộp.

## 1. Vai trò của bạn

- **Vai trò:** UI/UX, frontend. Bạn làm toàn bộ màn hình 007 và prototype cho năm nhóm chức năng 002, 003, 004, 005, 007.
- Bạn giữ `src/frontend/src/shared/ui`. Ai sửa phần đó phải qua bạn review.

## 2. Task của bạn

| Jira | Việc | Kết quả | Reviewer | Start | Due |
|---|---|---|---|---|---|
| AF-57 | Frontend 007: `/admin/builders`, `/admin/users`, `/admin/transactions` | Trang trong `src/frontend/src/modules/admin/` | M1 | 08/11 | 10/11 |
| AF-58 | Frontend 007: `/admin/reports`, `/projects/:id/report`, `/admin/templates` | Trang trong `src/frontend/src/modules/admin/` | M1 | 09/11 | 10/11 |
| AF-66 | Prototype cho use case 002, 003, 004, 005, 007 | Ảnh trong `docs/requirements/use-cases/prototypes/002/` ... `007/` | M1 | 10/11 | 11/11 |

## 3. AF-57 và AF-58: Frontend 007

### Đọc trước

1. [code/README.md](code/README.md): quy trình, lệnh chạy, mock API.
2. [code/007-admin.md](code/007-admin.md): mục 7.0, 7.4, 7.5, Lỗi hay gặp.
3. **`docs/analysis-and-design/ui-design/README.md` toàn bộ.** Quy tắc trong `AGENTS.md`: màn hình phải khớp board. Không tự thiết kế lại.
4. Board và preview: `AdminBuilders`, `AdminUsers`, `AdminTransactions` (AF-57); `AdminReports`, `Report`, `AdminTemplates` (AF-58), trong `docs/analysis-and-design/ui-design/boards/` và `previews/`.
5. `src/specs/007-administration/` sau khi M4 merge AF-54: `plan.md`, nhóm task "AF-57 ..." và "AF-58 ..." trong `tasks.md`.
6. Trang mẫu đã làm theo board để bắt chước: `src/frontend/src/modules/wallet/pages/WalletPage.tsx` (bảng giao dịch, giống AdminTransactions), `src/frontend/src/modules/requests/pages/RequestListPage.tsx` (danh sách có tab và lọc).

### Bối cảnh code

- Route và trang placeholder **đã có** trong `src/frontend/src/modules/admin/` (`routes.tsx`, `pages/*.tsx`). Bạn thay nội dung placeholder, không tạo route mới.
- `api.ts` và `schemas.ts` đang trống. Hook TanStack Query viết ở `api.ts`, query key bắt đầu bằng `"admin"`.
- `/admin/templates` gọi endpoint `/templates` của module `agents` (đã có).
- **Backend 007 chưa xong** (M1, M2 làm song song). Bạn code với mock: `npm run mock` (Prism đọc `openapi.yaml`), đặt `VITE_API_BASE_URL=http://localhost:4010` trong `src/frontend/.env.local`. Khi AF-55, AF-56 merge thì chạy lại với backend thật.

### Làm thế nào

1. Đợi AF-54 merge. `git switch main && git pull`, tạo nhánh `feat/AF-57-admin-pages` (sau đó `feat/AF-58-admin-reports-templates` từ `main` mới).
2. Với mỗi board: chạy `scripts/ui-port` lấy CSS và JSX nháp (xem `src/frontend/scripts/ui-port/README.md`), rồi chạy prompt mẫu 5.1.
3. So sánh: chụp trang 1440 px, đặt cạnh `previews/<Board>.png`. Khác về khoảng cách, màu, bo góc, thứ tự phần tử là **lỗi**, phải sửa.
4. Mọi thao tác duyệt, từ chối, khóa, mở khóa, xử lý báo cáo phải có hộp xác nhận.
5. Cập nhật bảng mục 2 của `ui-design/README.md`: đổi trạng thái các board Admin và Report từ "Todo" thành "Done" hoặc "Partial".
6. Chạy `npx tsc -b && npx eslint . && npx prettier --check . && npx vitest run && npx vite build` trong `src/frontend`. Ghi kết quả và **ảnh chụp so sánh với board** vào PR.

### Đạt yêu cầu khi

- 6 trang khớp board, dùng dữ liệu thật (hoặc mock theo `openapi.yaml`), không có nút bấm không làm gì.
- Lỗi API hiện đúng chỗ: `REPORT_ALREADY_OPEN`, `REPORT_ALREADY_RESOLVED`, `AGENT_CONFIG_INVALID` gắn vào trường của form template.
- Có test cho mỗi trang (render, thao tác chính, trạng thái lỗi). Không xóa hay làm yếu test cũ.

## 4. AF-66: Prototype cho 002, 003, 004, 005, 007

Đọc [pa3-common.md](pa3-common.md) mục 3 (cột "Board cho prototype") và mục 5 trước.

### Làm thế nào

1. Chờ đặc tả merge: 002, 003 (M2, AF-63), 004, 005, 007 (M5, AF-64), hạn 10/11. Bạn có thể **chụp trước từ sáng 10/11** các màn hình basic flow, vì danh sách board đã cố định.
2. **002–005 đã code xong:** chạy app (lệnh trong [code/README.md](code/README.md), mục Lệnh hay dùng), đăng nhập bằng tài khoản seed, đi theo basic flow của từng use case và chụp từng màn hình. Alternative flow (sai mật khẩu, ví không đủ tiền, request đã hủy...) tạo bằng cách làm sai thật trên app.
3. **007:** sau khi AF-55 đến AF-58 merge thì chụp app thật; nếu chưa kịp thì chụp board.
4. Trạng thái app không tạo được: copy board ra thư mục tạm **ngoài repo**, sửa bằng prompt mẫu 5.2, rồi chụp.
5. Nhánh `docs/AF-66-prototypes-002-007`. Thêm ảnh vào `docs/requirements/use-cases/prototypes/<NNN>/` và điền mục **Prototype** trong năm file use case. Chỉ sửa mục Prototype, **không sửa nội dung đặc tả** của người khác; thấy đặc tả sai thì comment vào PR của họ hoặc báo trong nhóm chat.

### Đạt yêu cầu khi

- Mỗi use case có màn hình: ảnh cho basic flow và cho từng alternative flow có màn hình khác. Use case System có câu "No screen of its own; it runs inside UC-...".
- Tên file đúng quy ước, PNG dưới 1 MB, caption đúng số Figure, không có dữ liệu nhạy cảm.

## 5. Prompt mẫu

### 5.1 Trang admin từ board (AF-57, AF-58)

```text
SPECIFY_FEATURE_DIRECTORY=specs/007-administration

Read AGENTS.md, docs/analysis-and-design/ui-design/README.md (all sections), docs/onboarding/code/007-admin.md and specs/007-administration/plan.md first.

/speckit-implement only the tasks in the phase titled "<AF-57 ... | AF-58 ...>" in tasks.md. Do not implement other phases.

Build <AdminUsersPage | AdminBuildersPage | AdminTransactionsPage | AdminReportsPage | ReportViolationPage | AdminTemplatesPage> in src/frontend/src/modules/admin/pages/ from the board docs/analysis-and-design/ui-design/boards/<Board>.dc.html and its preview previews/<Board>.png.
- Match the board exactly: keep every class, element order and inline style that affects the look. Put the page stylesheet next to the page as <name>.css, scoped .af .pg-<board> inside @layer components, and put className="pg-<board>" on <main>.
- Use src/frontend/src/shared/ui (screen.tsx, page.tsx, mascot.tsx) for headers, badges, tips and avatars. No new libraries, no new colours.
- Data comes from hooks in src/frontend/src/modules/admin/api.ts that call the endpoints of docs/analysis-and-design/api/openapi.yaml (tag admin; /templates for the template page). Never fake data the API does not return; follow ui-design/README.md Section 7 instead.
- Approve, reject, block, unblock and resolve need a confirmation dialog.
- Keep accessible headings, labelled fields and named forms and buttons.
- Add tests in src/frontend/tests/modules/admin/ for render, main action and error state.
- Tick each finished task in tasks.md.
Then run from src/frontend: npx tsc -b, npx eslint ., npx prettier --check ., npx vitest run, npx vite build. Report the results honestly. Do not commit or push.
```

### 5.2 Sửa board thành trạng thái khác (AF-66)

```text
I copied docs/analysis-and-design/ui-design/boards/<Board>.dc.html to /tmp/proto/<Board>-<state>.html.
Edit only that copy so it shows this state: <the state described in the alternative flow, for example "the top-up amount is invalid and the amount field shows the error message">.
Use only classes and components that already exist in the board's CSS. Do not add new colours, fonts or layout. The text must match use case UC-<NNN-XX>, alternative flow <A?>, in docs/requirements/use-cases/<file>.md.
```

## 6. Checklist riêng

- [ ] 6 trang khớp board; có ảnh so sánh trong PR.
- [ ] Bảng trạng thái trong `ui-design/README.md` đã cập nhật.
- [ ] Prototype đủ cho 002, 003, 004, 005, 007; chỉ sửa mục Prototype.
- [ ] Checklist chung ở [pa3-common.md](pa3-common.md) mục 8.
