# Hướng dẫn code AgentForge

Thư mục này hướng dẫn từng feature cần code. Mỗi file có đủ: tài liệu cần đọc trước, phạm vi (bảng, endpoint, trang), yêu cầu triển khai, các việc nhỏ kèm độ khó, test bắt buộc và checklist trước khi mở PR.

> File trong `docs/onboarding/` là tài liệu nội bộ, viết tiếng Việt, không cần dòng `Performed by`. Các yêu cầu kỹ thuật và user story viết bằng tiếng Anh để coding agent có thể đọc trực tiếp.

Độ khó: 🟢 Dễ · 🟡 Trung bình · 🔴 Khó

## Danh sách feature

| Feature | Hướng dẫn | Khi nào | Cần có trước |
|---|---|---|---|
| 001 Khung và design system | [001-platform-foundation.md](001-platform-foundation.md) | Làm ngay | Bộ thiết kế đã lên `main` |
| 002 Accounts & Profiles | [002-accounts.md](002-accounts.md) | Làm ngay | 001 |
| 003 AI-assisted Request Posting | [003-requests.md](003-requests.md) | Làm ngay | 001 (002 dùng stub) |
| 004 Wallet & Escrow | [004-wallet.md](004-wallet.md) | Làm ngay | 001 (002 dùng stub) |
| 005 Proposals & Builder Selection | [005-proposals.md](005-proposals.md) | Làm ngay | 001 (003, 004 dùng stub) |
| 006 Agent Configuration | [006-agents.md](006-agents.md) | Làm ngay | 001 (005 dùng stub) |
| 007 Administration | [007-admin.md](007-admin.md) | PA3 | 002, 004, 005, endpoint template của 006 |
| 008 Test Chat & Approval | [008-testchat.md](008-testchat.md) | PA4 | 005, 006 (runtime) |
| 009 Delivery & Reviews | [009-delivery.md](009-delivery.md) | PA4 | 004, 005, 006 (runtime) |

Đường găng: **001 → 5.4 (vòng đời project) → 6.6 (agent runtime) → 008, 009**. Các việc này làm sớm và giao cho người chắc tay.

## Đọc trước khi code (một lần)

1. [AGENTS.md](../../../AGENTS.md) và [CONTRIBUTING.md](../../../CONTRIBUTING.md).
2. [docs/analysis-and-design/README.md](../../analysis-and-design/README.md) rồi đọc các tài liệu theo thứ tự trong đó. Tối thiểu phải đọc: `architecture.md`, `modules.md`, `conventions.md` (đặc biệt mục 6 Parallel Work), `api-conventions.md`.
3. [Constitution](../../../src/.specify/memory/constitution.md), nguyên tắc I–X.
4. Với các feature vẫn có yêu cầu Spec Kit, đọc [spec-kit.md](../spec-kit.md). Các feature `001`–`006` không dùng Spec Kit.

## Quy trình làm một feature

### Bước 1: Tạo branch

```bash
git switch main && git pull
git switch -c feat/AF-<id>-<mo-ta-ngan>      # ví dụ feat/AF-61-accounts-profiles
```

Mã Jira lấy từ task của bạn. Không có mã thì hỏi M1, không tự đặt.

### Bước 2: Triển khai

Mở coding agent tại thư mục `src/`. Với feature `001`–`006`, đọc trực tiếp mục **Yêu cầu triển khai** và **Ràng buộc kỹ thuật** trong file hướng dẫn, đối chiếu với tài liệu thiết kế rồi code. Không chạy Spec Kit và không tạo thư mục `src/specs`.

Các feature khác làm theo tài liệu hướng dẫn tương ứng và [spec-kit.md](../spec-kit.md) nếu tài liệu đó yêu cầu.

### Bước 3: Kiểm tra tài liệu thiết kế trước khi code

- [ ] Bảng, cột và trạng thái đúng `data-model.md` và `state-machines.md`
- [ ] Endpoint, field, mã lỗi đúng `openapi.yaml` và `api-conventions.md`
- [ ] Không thêm thư viện ngoài `architecture.md` mục 4.4
- [ ] Chỉ gọi module khác qua interface trong `modules.md` mục 5, không đọc bảng của module khác
- [ ] File code chỉ nằm trong `backend/app/modules/<module>/`, `backend/tests/modules/<module>/`, `frontend/src/modules/<module>/` và migration của module

Nếu yêu cầu triển khai khác tài liệu thiết kế, **tài liệu thiết kế thắng**. Nếu thấy tài liệu thiết kế sai hoặc thiếu, báo M1 và mở PR sửa tài liệu trước.

### Bước 4: Code không giẫm chân nhau

Tóm tắt từ `conventions.md` mục 6:

| Tình huống | Làm thế nào |
|---|---|
| Module mình cần chưa xong | Backend gọi stub trong `service.py` của module đó (khung 001 đã tạo). Frontend chạy `npm run mock` (Prism) |
| Trang cần dữ liệu module khác | Gọi endpoint của module đó từ `api.ts` của mình. Dẫn sang trang khác bằng URL, không import component |
| Thiếu component, helper, event dùng chung | Mở PR nhỏ riêng vào `shared/`, chủ phần đó review, rồi mới dùng |
| Cần đổi API, interface, event | Mở PR đổi contract trước, mọi module liên quan review |
| Thêm bảng hoặc cột | Chỉ trong migration của module mình, message bắt đầu bằng tên module: `accounts: create users` |
| Làm lâu | Merge vào `main` ít nhất 2–3 ngày một lần, phần chưa xong để placeholder |

UI: trang chỉ ghép từ `shared/ui` và 5 mẫu trang của design system. Xem `/dev/ui` khi chạy frontend. Không tự đặt màu, không viết lại component đã có.

### Bước 5: Trước khi mở PR

```bash
git fetch && git merge origin/main               # lấy code mới nhất
cd src/backend
uv run alembic upgrade head                      # trên DB trống: docker compose down -v && docker compose up -d db
uv run python scripts/seed.py
uv run ruff check . && uv run ruff format --check . && uv run mypy app
uv run pytest
cd ../frontend
npm run lint && npm test
```

Nếu `alembic` báo nhiều head: `uv run alembic merge heads -m "merge"` rồi commit file merge.

### Bước 6: Mở PR

- Tiêu đề và commit có mã Jira: `feat: add sign-in endpoint (AF-61)`.
- PR `001`–`006` gồm code và tài liệu hướng dẫn liên quan; không cần thư mục `src/specs`.
- Với feature có yêu cầu Spec Kit, PR gồm cả code và thư mục `src/specs/NNN-.../`.
- Ghi kết quả test, lint vào mô tả PR. UI thì kèm ảnh chụp.
- Reviewer: M1 (PR của M1 thì M2), cộng chủ của `shared/`, contract hoặc migration khác nếu bạn đụng tới (`conventions.md` mục 5).

## Definition of Done (mọi feature)

- [ ] Đúng Jira task, use-case và tài liệu thiết kế đã chốt
- [ ] Endpoint, field, mã lỗi đúng `openapi.yaml` và `api-conventions.md`
- [ ] Phân quyền đúng `auth-and-permissions.md`, có test cho trường hợp bị cấm
- [ ] Đổi trạng thái đúng `state-machines.md`
- [ ] Chỉ dùng interface công khai của module khác
- [ ] Migration chạy được trên DB trống, seed vẫn chạy
- [ ] Test, lint, type check pass trên máy; kết quả ghi trong PR
- [ ] Không có secret, dữ liệu cá nhân, `print` hay `console.log`
- [ ] Jira task cập nhật đúng trạng thái

## Lệnh hay dùng

| Việc | Lệnh |
|---|---|
| Chạy DB | `cd src && docker compose up -d db` |
| Chạy backend | `cd src/backend && uv run fastapi dev app/main.py` (Swagger ở `http://localhost:8000/docs`) |
| Chạy frontend | `cd src/frontend && npm run dev` (`http://localhost:5173`) |
| Mock API cho frontend | `npm run mock`, rồi đặt `VITE_API_BASE_URL=http://localhost:4010` |
| Sinh lại type API | `npm run gen:api` |
| Tạo migration | `uv run alembic revision --autogenerate -m "<module>: <thay đổi>"` |
| Reset DB | `docker compose down -v && docker compose up -d db`, rồi migrate và seed lại |

Tài khoản seed: xem `data-model.md` mục 6, mật khẩu là `SEED_PASSWORD` trong `.env`. Builder mới đăng ký sẽ ở trạng thái `PENDING` cho đến khi có 007, nên lúc dev dùng `builder1` hoặc `builder2` (đã `APPROVED`).
