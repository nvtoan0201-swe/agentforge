# 004 – Wallet & Escrow (simulated)

**Mục tiêu:** mỗi user có ví ảo; client nạp tiền demo; tiền được giữ (escrow) khi chọn builder, giải ngân 90% cho builder và 10% cho nền tảng khi duyệt, hoàn lại khi hủy; hosted agent trừ tiền client theo từng câu trả lời; mọi người xem lịch sử giao dịch.

**Module:** `wallet` · **Branch:** `feat/AF-<id>-wallet-escrow`

Quy trình chung xem [README.md](README.md).

> Feature này có ít màn hình, nhưng `EscrowService` và `UsageService` là phần **dễ sai và nguy hiểm nhất** của hệ thống. Phải viết đủ interface ngay từ bây giờ, kể cả phần mà 007, 008, 009 mới dùng, để sau này không ai phải mở lại module.

## Đọc trước

- [004-wallet.md](../../requirements/use-cases/004-wallet.md): bảng tiền, quyền của module gọi và traceability
- [004-wallet-tests.md](../../test/004-wallet-tests.md) và [002-005-test-fixtures.md](../../test/002-005-test-fixtures.md): invariant, fixture và test đồng thời
- [data-model.md](../../analysis-and-design/data-model.md): mục 3.6 (bảng và **bảng dịch chuyển tiền**), ADR-006 trong `architecture.md`
- [state-machines.md](../../analysis-and-design/state-machines.md): mục 6 (Escrow)
- [modules.md](../../analysis-and-design/modules.md): mục 4 (wallet không gọi proposals), mục 5.6 (interface), mục 6 (`UserRegistered`), **mục 7 (transaction xuyên module)**
- [conventions.md](../../analysis-and-design/conventions.md): mục 3 (transaction, `SELECT ... FOR UPDATE`)
- [auth-and-permissions.md](../../analysis-and-design/auth-and-permissions.md): mục 3.5
- `openapi.yaml`: tag `wallet`

## Phạm vi

| Loại | Nội dung |
|---|---|
| Bảng | `wallets`, `transactions`, `escrows` |
| Endpoint (3) | `GET /wallet`, `POST /wallet/top-up`, `GET /wallet/transactions` |
| Trang | `/wallet` |
| Cung cấp cho module khác | `EscrowService` (`hold`, `release`, `refund`), `WalletService.list_all_transactions` (admin), `UsageService` (`can_pay`, `charge_answer`) |
| Event nhận | `UserRegistered` → tạo ví rỗng |
| Ai gọi | `proposals` gọi `EscrowService`; `admin` gọi `list_all_transactions`; `delivery` gọi `UsageService`. `wallet` **không** gọi module nào ngoài `accounts` |

## Yêu cầu triển khai

```text
Feature: Simulated wallet and escrow.

AgentForge does not use a real payment gateway. Every user has a simulated wallet, and the platform holds the client's payment in escrow while the builder works, so that neither side can be cheated.

User stories:
1. As a new user, I automatically get an empty wallet when I register.
2. As a client, I add demo money to my wallet (1 to 1,000,000 cents per top-up).
3. As a user, I see my balance, the amount currently held in escrow for my projects, and my transaction history, newest first, with a readable description for each line.
4. As a client who selects a builder, the agreed price is moved from my wallet into escrow; if my balance is too low, the selection fails and nothing changes.
5. When the client approves the agent, the escrow is released: the builder receives 90% and the platform 10% (rounded half up, so the parts always add up to the held amount).
6. When a project is cancelled or refunded by an administrator, the full escrow amount returns to the client.
7. When a hosted agent answers a visitor, a small fixed price is charged to the client's wallet and credited to the platform; the platform can check beforehand whether the client can pay.
8. As an administrator, I can list all transactions with filters.

Rules: money is never lost, created or counted twice, even when two requests arrive at the same time; a release or refund of an escrow that is no longer held is rejected; transactions are never edited or deleted; a balance never becomes negative.
```

## Ràng buộc kỹ thuật

```text
Follow AGENTS.md and the project constitution.
Design documents (fixed): ../docs/analysis-and-design/data-model.md Section 3.6 (tables and the money movements table), architecture.md ADR-006, state-machines.md Section 6, modules.md Sections 4, 5.6, 6 and 7, conventions.md Section 3, auth-and-permissions.md Section 3.5 and the wallet tag of api/openapi.yaml.

Constraints:
- Module wallet only (backend/app/modules/wallet/, its tests, frontend/src/modules/wallet/, migrations "wallet: ...").
- The first wallet migration creates the three tables and then inserts the single platform wallet (kind PLATFORM, user_id NULL).
- Amounts are bigint cents. fee = round_half_up(amount * 10 / 100); builder gets amount - fee.
- Không insert transaction có `amount_cents = 0`. Khoản 1 cent có fee 0: builder nhận 1 cent và platform không có ledger row.
- Every service method accepts the caller's database session and never commits by itself, so the caller (proposals, delivery) controls the transaction (modules.md Section 7). Lock wallet and escrow rows with SELECT ... FOR UPDATE before checking and changing them; lock wallets in a fixed order (by id) to avoid deadlocks.
- Each movement writes one transactions row per wallet with balance_after_cents, exactly as the money movements table. Transactions are append-only.
- Implement the full interfaces of modules.md Section 5.6 now (EscrowService, WalletService.list_all_transactions, UsageService), replacing the wallet stub.
- Subscribe to UserRegistered to create the wallet.
- Frontend /wallet uses the list page template and shared/ui MoneyText. No new libraries.
```

## Các việc

### 4.0 Thiết kế màn hình 🟢
- `/wallet`: thẻ số dư, thẻ tiền đang giữ, nút nạp tiền (chỉ client, mở dialog nhập số tiền), bảng lịch sử giao dịch có phân trang. Có trạng thái rỗng.

### 4.1 Database 🟢
- Migration `wallet: create wallets, transactions and escrows`: 3 bảng theo `data-model.md` mục 3.6, `CHECK balance_cents >= 0`, `CHECK` cho `type`, `kind`, `status`; partial unique index bảo đảm chỉ một `PLATFORM` wallet; index `(wallet_id, created_at desc)`. Sau đó tạo ví nền tảng.
- Seed: ví cho mọi tài khoản seed (client 500.000 cents qua giao dịch `TOPUP`, builder 0) và ví nền tảng. Seed wallet chạy trước khi project tồn tại nên **không** tạo escrow. Sau khi seed proposals tạo và flush project, seed proposals gọi `EscrowService.hold`; project `APPROVED` gọi tiếp `release`, tất cả trong transaction của seed runner.

### 4.2 Backend ví 🟢
- Handler `UserRegistered` tạo ví `USER` với số dư 0 theo cách idempotent: unique `user_id` bảo vệ dữ liệu, handler coi một wallet đã tồn tại là thành công khi event được xử lý lặp.
- `GET /wallet`: số dư và tổng tiền đang giữ (client: các escrow `HELD` của mình).
- `POST /wallet/top-up`: chỉ client; 1–1.000.000 cents; tạo giao dịch `TOPUP`.
- `GET /wallet/transactions`: của chính user, mới nhất trước, phân trang.

### 4.3 Backend escrow và usage 🔴
- `hold(project_id, client_id, builder_id, amount_cents)`: khóa ví client, không đủ tiền thì `WALLET_INSUFFICIENT_BALANCE`; trừ ví (`ESCROW_HOLD`), tạo escrow `HELD`.
- `release(project_id)`: khóa escrow, không phải `HELD` thì `ESCROW_NOT_HELD`; cộng builder `ESCROW_RELEASE` (amount − fee), cộng ví nền tảng `PLATFORM_FEE` (fee); escrow `RELEASED`, `settled_at`.
- `refund(project_id)`: tương tự, cộng client `ESCROW_REFUND`; escrow `REFUNDED`.
- `UsageService.can_pay(client_id, amount)`: chỉ đọc. `charge_answer(client_id, project_id, amount)`: trừ client `USAGE_CHARGE`, cộng nền tảng `USAGE_REVENUE`; không đủ tiền thì `WALLET_INSUFFICIENT_BALANCE`.
- `WalletService.list_all_transactions(filters, page, page_size)`: lọc theo `user_id`, `type` và `project_id`, khớp tham số của `GET /admin/transactions`.
- Không method nào tự `commit`: người gọi mở transaction (`modules.md` mục 7).

### 4.4 Frontend 🟢
- `/wallet` theo thiết kế 4.0; số tiền hiển thị bằng `MoneyText` (`formatCents`); nạp tiền xong thì làm mới số dư và lịch sử.

## Test bắt buộc
- Chia tiền: các số lẻ (ví dụ 1, 5, 15, 999.999 cents) luôn có builder + fee = amount; fee làm tròn half-up.
- `hold` khi không đủ tiền: lỗi, số dư không đổi, không có dòng giao dịch nào.
- `release` hoặc `refund` hai lần: lần hai `ESCROW_NOT_HELD`.
- **Đồng thời:** hai `release` cùng lúc trên một escrow chỉ một cái thành công (test bằng 2 session, 2 thread); hai `charge_answer` cùng lúc không làm số dư âm.
- Tổng tiền toàn hệ thống (mọi ví + escrow đang giữ) không đổi sau hold, release, refund; chỉ đổi khi top-up.
- Tạo ví khi `UserRegistered`.
- Phân quyền: builder không nạp được; user chỉ xem giao dịch của mình.

## Lỗi hay gặp
- Dùng `float` hoặc `Decimal` lẫn lộn. Chỉ dùng số nguyên cents.
- Đọc số dư, kiểm tra, rồi mới khóa. Phải `FOR UPDATE` trước khi kiểm tra.
- `commit` bên trong service, phá transaction của `proposals`.
- Gọi `ProjectService` từ `wallet`. Không được, chiều phụ thuộc là `proposals → wallet`.
- Sửa hoặc xóa dòng `transactions`.

## Checklist trước PR
- [ ] 3 endpoint đúng `openapi.yaml`; interface đúng `modules.md` mục 5.6
- [ ] Test đồng thời pass
- [ ] Test case `TC-004-*` trong test plan pass
- [ ] Ví nền tảng được tạo trong migration; seed đúng số dư
- [ ] Báo người làm 005 và 009 rằng interface thật đã có
