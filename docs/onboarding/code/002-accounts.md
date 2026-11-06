# 002 – Accounts & Profiles

**Mục tiêu:** người dùng đăng ký (chọn vai trò Client hoặc Builder), đăng nhập, giữ phiên an toàn, quên mật khẩu, sửa tài khoản; builder tạo hồ sơ (kỹ năng, portfolio) chờ admin duyệt; mọi người xem hồ sơ builder.

**Module:** `accounts` · **Branch:** `feat/AF-<id>-accounts-profiles`

Quy trình chung xem [README.md](README.md).

## Đọc trước

- [002-accounts.md](../../requirements/use-cases/002-accounts.md): use case, actor, traceability và test case ID
- [002-accounts-tests.md](../../test/002-accounts-tests.md) và [002-005-test-fixtures.md](../../test/002-005-test-fixtures.md): điều kiện test, fixture dùng chung, quyền và mã lỗi
- [auth-and-permissions.md](../../analysis-and-design/auth-and-permissions.md): **toàn bộ** (mục 2 là lõi của feature này)
- [data-model.md](../../analysis-and-design/data-model.md): mục 3.1 (bảng accounts), mục 6 (seed)
- [state-machines.md](../../analysis-and-design/state-machines.md): mục 8 (user, builder profile)
- [modules.md](../../analysis-and-design/modules.md): mục 5.1 (`UserService`, `BuilderService`), mục 6 (`UserRegistered`)
- [sequence-diagrams.md](../../analysis-and-design/sequence-diagrams.md): mục 1 (sign in, refresh, reload)
- [api-conventions.md](../../analysis-and-design/api-conventions.md): mục 5.2, các mã `AUTH_*`, `USER_BLOCKED`, `BUILDER_*`
- `openapi.yaml`: tag `accounts`

## Phạm vi

| Loại | Nội dung |
|---|---|
| Bảng | `users`, `refresh_tokens`, `password_reset_tokens`, `builder_profiles` |
| Endpoint (10) | `POST /auth/register`, `/auth/login`, `/auth/refresh`, `/auth/logout`, `/auth/forgot-password`, `/auth/reset-password`; `GET/PATCH /users/me`; `PUT /builders/me/profile`; `GET /builders/{userId}` |
| Trang | `/`, `/sign-in`, `/register`, `/forgot-password`, `/reset-password`, `/account`, `/builder/profile`, `/builders/:userId` |
| Cung cấp cho module khác | `UserService` (`get_user`, `get_users`, `list_users`, `block_user`, `unblock_user`), `BuilderService` (`require_approved_builder`, `get_builder_card`, `get_builder_cards`, `list_builders`, `set_approval`, `record_rating`) |
| Event phát ra | `UserRegistered(user_id, role)` |
| Dùng của module khác | Không. `/builders/:userId` gọi `GET /users/{id}/reviews` của `delivery` qua API (dùng mock cho tới khi 009 xong) |

## Yêu cầu triển khai

```text
Feature: Accounts and builder profiles for the AgentForge marketplace.

People join AgentForge either as a client (a small business that needs an AI agent) or as a builder (who configures agents for clients). Administrators are created by the platform.

User stories:
1. As a visitor, I register with email, password, display name and role (client or builder), and I am signed in right away.
2. As a user, I sign in with email and password and stay signed in when I reload the page, until I sign out or my session expires after 7 days of inactivity.
3. As a user, I am protected from password guessing: after 5 wrong attempts in 15 minutes my account is locked for 15 minutes, and the error never reveals whether the email exists.
4. As a user who forgot my password, I request a reset link and set a new password with it; the link works once and expires after 30 minutes, and all my other sessions end.
5. As a user, I view and edit my display name and change my password.
6. As a builder, I create and edit my profile: headline, bio, skills (1–20 tags) and up to 10 portfolio items. A new profile waits for administrator approval; until it is approved I cannot send proposals.
7. As a signed-in user, I view an approved builder's profile with skills, portfolio, average rating and reviews.
8. As a blocked user, I cannot sign in or keep using an existing session.

Out of scope: email verification, social login, real email delivery (in development the reset link is written to the server log), administrator screens for approving builders (feature 007).
```

## Ràng buộc kỹ thuật

```text
Follow AGENTS.md and the project constitution.
Design documents (fixed): ../docs/analysis-and-design/auth-and-permissions.md (all), data-model.md Sections 3.1 and 6, state-machines.md Section 8, modules.md Sections 5.1 and 6, sequence-diagrams.md Section 1, api-conventions.md, and the accounts tag of api/openapi.yaml.

Constraints:
- Module accounts only: backend/app/modules/accounts/, backend/tests/modules/accounts/, frontend/src/modules/accounts/ and migrations whose message starts with "accounts:". Do not modify shared/ (it exists from feature 001) except through a separate pull request.
- Tables, columns and constraints exactly as data-model.md Section 3.1. Endpoints, request and response fields and error codes exactly as openapi.yaml and api-conventions.md.
- Passwords: argon2id. Access token: HS256 JWT, 15 minutes, claims sub, role, iat, exp only. Refresh token: 256-bit random, only SHA-256 hash stored, cookie af_refresh (HttpOnly, Secure except localhost, SameSite=Strict, Path=/api/v1/auth), rotation on every refresh and reuse detection that revokes all tokens of the user.
- Replace the accounts stub service with the real UserService and BuilderService of modules.md Section 5.1; publish UserRegistered on registration.
- Seed exactly the users of data-model.md Section 6 with SEED_PASSWORD.
- Frontend uses only shared/ui components and the design system page templates (form, detail). The access token stays in memory (AuthProvider from feature 001).
- No new libraries.
```

## Các việc

### 2.0 Thiết kế màn hình 🟢
- Dùng `shared/ui` và các mẫu trang form, detail của design system từ feature 001. Các màn: landing, đăng nhập, đăng ký (chọn vai trò), quên mật khẩu, đặt lại mật khẩu, tài khoản, sửa hồ sơ builder, xem hồ sơ builder.
- Vẽ cả trạng thái lỗi: sai mật khẩu, bị khóa, email đã có, link reset hết hạn.
- Ảnh chụp màn hình từ app dùng làm prototype cho use case Accounts của PA3.

### 2.1 Database 🟢
- Migration `accounts: create users and tokens`: 4 bảng theo `data-model.md` mục 3.1, có `CHECK` cho `role`, `status`, `approval_status`; `email` unique (lưu chữ thường).
- `modules/accounts/seed.py`: `admin@`, `client1@`, `client2@`, `builder1@`, `builder2@` (APPROVED), `builder3@` (PENDING) `agentforge.test`, mật khẩu `SEED_PASSWORD`. Chạy lại không tạo trùng.

### 2.2 Backend đăng ký và đăng nhập 🔴
- `POST /auth/register`: kiểm tra mật khẩu (8–128 ký tự, có chữ và số), email trùng thì `AUTH_EMAIL_TAKEN`. Tạo user, phát `UserRegistered`, trả như đăng nhập.
- `POST /auth/login`: xác minh mật khẩu trước để email lạ và mật khẩu sai luôn trả cùng `AUTH_INVALID_CREDENTIALS`, kể cả khi email thuộc tài khoản đang khóa. Email không tồn tại vẫn phải kiểm tra một dummy Argon2 hash cố định để giảm khác biệt timing. Với mật khẩu sai trên email tồn tại, khóa row user; nếu tài khoản đang khóa thì trả lỗi chung mà không đổi hay gia hạn khóa; nếu chưa khóa thì cập nhật cửa sổ/bộ đếm và lần thứ 5 ghi khóa 15 phút nhưng response vẫn là `AUTH_INVALID_CREDENTIALS`. Trong lúc `locked_until` còn hiệu lực, mọi lần thử (kể cả mật khẩu đúng) đều trả `AUTH_INVALID_CREDENTIALS`, để response không cho biết đoán đúng hay sai. Với mật khẩu đúng trên tài khoản không khóa: user `BLOCKED` trả `USER_BLOCKED`; khóa/cửa sổ đã hết hạn thì xóa trạng thái đếm. Đăng nhập thành công xóa toàn bộ trạng thái khóa.
- `POST /auth/refresh`: resolve token không khóa để tìm user, khóa user trước, rồi khóa và kiểm tra lại row refresh token theo hash. Thu hồi token cũ và cấp token mới (`replaced_by_id`). Hai request refresh đồng thời không được cùng thành công. Token đã thu hồi mà bị dùng lại thì thu hồi **mọi** token của user và trả `AUTH_REFRESH_INVALID`.
- `POST /auth/logout`: thu hồi token hiện tại, xóa cookie.
- Rate limit 10 request/phút/IP cho login, register, forgot-password (dùng `shared/rate_limit.py`).

### 2.3 Backend tài khoản và hồ sơ 🟡
- `POST /auth/forgot-password`: luôn trả `204`. Có email thì khóa row user, đặt `revoked_at` cho mọi reset token cũ còn dùng được, tạo token mới (hash SHA-256, hết hạn 30 phút), rồi ghi link ra log mức `INFO` khi `APP_ENV=development`.
- `POST /auth/reset-password`: resolve reset token không khóa để tìm user; khóa user trước, rồi khóa và kiểm tra lại reset-token row theo hash. Token sai, đã dùng, đã revoke hoặc hết hạn thì `AUTH_RESET_TOKEN_INVALID`. Đổi mật khẩu, đánh dấu token `used_at`, thu hồi mọi refresh token trong cùng transaction. Giữ lock order `users → token rows` ở mọi thao tác auth.
- `GET/PATCH /users/me`: xem, sửa tên hiển thị, đổi mật khẩu. Body phải có ít nhất một field; `currentPassword` và `newPassword` phải xuất hiện cùng nhau, sai cặp hoặc body rỗng trả `VALIDATION_FAILED`.
- `PUT /builders/me/profile`: chỉ builder; khóa row profile khi cập nhật để serialize với admin. Tạo mới thì `PENDING`; profile `REJECTED` bị sửa thì về `PENDING`; profile `APPROVED` bị sửa vẫn giữ `APPROVED`.
- `GET /builders/{userId}`: client chỉ xem builder đã duyệt; builder xem của mình hoặc builder đã duyệt; admin xem tất cả. Không được xem thì trả `NOT_FOUND`.
- Thay stub bằng `UserService`, `BuilderService` thật, gồm `get_builder_cards` để module khác lấy nhiều builder card bằng một query; các method admin (007) sẽ gọi gồm `list_users`, `block_user` (khóa user rồi thu hồi mọi refresh token), `unblock_user`, `list_builders`, `set_approval` (khóa profile); và `record_rating` mà 009 sẽ gọi (cập nhật `rating_avg`, `rating_count`).
- `record_rating` chạy trong transaction của delivery sau khi review đã insert: khóa builder profile và tính lại `rating_avg`/`rating_count` từ dữ liệu review đã commit trong transaction; không cộng dồn từ giá trị đọc trước khi khóa để tránh lost update.

### 2.4 Frontend đăng nhập 🟢
- Các trang landing, `/sign-in`, `/register` (chọn vai trò), `/forgot-password`, `/reset-password?token=...`.
- Sau đăng ký, builder được dẫn sang `/builder/profile`.
- Hiện đúng thông báo lỗi theo mã: bị khóa, sai mật khẩu, email đã có, link hết hạn.

### 2.5 Frontend hồ sơ 🟢
- `/account`: sửa tên, đổi mật khẩu.
- `/builder/profile`: form headline, bio, skills (`TagInput`), portfolio (thêm, xóa mục); hiện trạng thái duyệt bằng `StatusBadge`.
- `/builders/:userId`: thông tin, kỹ năng, portfolio, điểm trung bình (`Rating`), danh sách review (gọi `GET /users/{id}/reviews`; danh sách rỗng thì hiện `EmptyState`).

## Test bắt buộc
- Đăng ký: thành công, email trùng, mật khẩu yếu.
- Đăng nhập: thành công, sai mật khẩu, khóa sau 5 lần, user bị khóa.
- Refresh: xoay token; token cũ bị dùng lại thì mọi token bị thu hồi.
- Reset mật khẩu: link hết hạn, đã dùng; sau khi đổi thì refresh token cũ không dùng được.
- Hồ sơ builder: chuyển trạng thái đúng `state-machines.md` mục 8; client không xem được builder chưa duyệt (`NOT_FOUND`).
- `UserRegistered` được phát đúng một lần khi đăng ký.
- Frontend: form đăng nhập hiện lỗi từ server; reload trang vẫn giữ đăng nhập (gọi refresh).

## Lỗi hay gặp
- Lưu access token vào `localStorage`. Chỉ giữ trong bộ nhớ.
- Trả lỗi khác nhau cho "email không tồn tại" và "sai mật khẩu", làm lộ email.
- Lưu refresh token gốc thay vì hash.
- Quên `Path=/api/v1/auth` cho cookie, khiến cookie bị gửi theo mọi request.
- JWT chứa email hoặc tên. Chỉ chứa `sub`, `role`, `iat`, `exp`.

## Checklist trước PR
- [ ] 10 endpoint đúng `openapi.yaml`, mã lỗi đúng `api-conventions.md`
- [ ] Stub `accounts` đã được thay bằng code thật; module khác vẫn chạy
- [ ] Seed tạo đủ 6 tài khoản, đăng nhập được bằng `SEED_PASSWORD`
- [ ] Test case `TC-002-*` trong test plan pass
- [ ] Test, lint, type check pass; ảnh chụp các trang trong PR
