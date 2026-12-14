# Onboarding PA5 - M3 - Nguyễn Thế Phát

Chào Phát, đây là hướng dẫn riêng cho bạn trong Sprint 5 (PA5), 14/12 – 19/12/2026. Quy ước chung (chia việc, lịch, mẫu test case, bug, demo, nộp bài) nằm ở [pa5-common.md](pa5-common.md). **Đọc file đó trước.** Đây là tài liệu nội bộ, không nộp.

## 1. Vai trò của bạn

- **Vai trò:** UI/UX, Frontend. Bạn test ba nhóm chức năng có nhiều giao diện nhất: đăng ký, đăng nhập (002), admin (007) và delivery (009, gồm trang chat công khai và widget bạn đã làm ở PA4).
- Vì bạn có 3 file test case, **ưu tiên 009 trước** (demo luồng 3 là của bạn), rồi 007, rồi 002.
- Bug giao diện ở mọi màn hình (sai board, vỡ layout mobile) người khác tìm được thường sẽ gán cho bạn sửa.
- Demo: bạn trình bày luồng delivery (2:00).

## 2. Task của bạn

| Jira | Việc | Kết quả | Reviewer | Start | Due |
|---|---|---|---|---|---|
| AF-94 | Test 002 Register, Sign in | `docs/test/test-cases/002-accounts.md` | M1 | 15/12 | 18/12 |
| AF-98 | Test 007 Approve builder, Resolve report | `docs/test/test-cases/007-admin.md` | M1 | 15/12 | 18/12 |
| AF-101 | Test 009 Hosted chat, widget, reviews | `docs/test/test-cases/009-delivery.md` | M1 | 15/12 | 18/12 |

Mỗi task một nhánh: `test/AF-94-accounts-cases`, `test/AF-98-admin-cases`, `test/AF-101-delivery-cases`. Mỗi task hai PR như [pa5-common.md](pa5-common.md) mục 12.

## 3. Đọc trước

- [pa5-common.md](pa5-common.md) mục 5, 6, 7.
- Use case: `docs/requirements/use-cases/002-accounts.md`, `007-administration.md`, `009-delivery.md`.
- Spec Kit: `src/specs/007-administration/`, `src/specs/009-delivery-reviews/` (`spec.md` có acceptance scenarios, `tasks.md` cho biết test nào được sinh ra).
- Test tự động: `src/backend/tests/modules/accounts/`, `admin/`, `delivery/`; `src/frontend/tests/modules/accounts/`, `admin/`, `delivery/`; `src/frontend/tests/widget/`; tài liệu cũ `docs/test/002-accounts-tests.md`.
- Board giao diện: `docs/analysis-and-design/ui-design/README.md`. Màn hình lệch board cũng là bug (`Medium`).

## 4. Case bắt buộc phải có

### AF-101: 009 Delivery

Dùng project `APPROVED` của seed (`client1` và `builder2`), deployment `ACTIVE`.

- Khách mở link công khai ở cửa sổ ẩn danh và chat; câu trả lời đúng tài liệu.
- Widget trên `http://localhost:5173/widget-demo.html` mở được, chat được.
- Mỗi câu trả lời trừ tiền ví `client1` đúng mức; xem lịch sử giao dịch.
- Ví `client1` hết tiền: khách thấy câu trung tính, client thấy lý do.
- Client tạm dừng agent: khách thấy câu trung tính; bật lại thì chat tiếp được.
- Giới hạn tin nhắn/ngày = 1: câu thứ hai bị chặn với `DAILY_LIMIT`.
- Đổi public key: link cũ không dùng được, link mới dùng được.
- Client xem hội thoại khách và số lượt dùng.
- Tải zip, giải nén, chạy `python run_agent.py --question "..."` theo `README.md` trong gói; gói không có key của nền tảng.
- Client và builder viết review; điểm hiện ở trang builder; viết review lần hai bị chặn.
- Trang chat công khai trên màn hình 390 × 844.

### AF-98: 007 Admin

- `admin` duyệt `builder3` (`PENDING`): builder gửi được báo giá. Từ chối một builder khác: builder không gửi được.
- Khóa `client2`: không đăng nhập được, phiên đang mở bị đẩy ra; mở khóa thì đăng nhập lại được.
- Client báo vi phạm trên một project đang giữ tiền; admin xử lý bằng **trả builder** và bằng **hoàn client** (hai case, kiểm số dư).
- Xử lý lại báo cáo đã đóng bị chặn.
- `client1`, `builder1` mở trang admin và gọi endpoint admin bị chặn (403, không thấy menu).
- Admin tạo, sửa template; builder thấy template mới khi bắt đầu agent.
- Danh sách giao dịch admin lọc theo loại và người dùng.

### AF-94: 002 Accounts

- Đăng ký client, đăng ký builder (builder vào trạng thái chờ duyệt); email trùng; mật khẩu yếu; email sai định dạng.
- Đăng nhập đúng, sai mật khẩu (thông báo không lộ email có tồn tại hay không), tài khoản bị khóa.
- Tải lại trang vẫn đăng nhập (reload session); đăng xuất rồi bấm Back không vào lại được trang cần đăng nhập.
- Mở trang cần đăng nhập khi chưa đăng nhập → về trang đăng nhập → đăng nhập xong quay lại đúng trang.
- Trang đăng ký trên màn hình 390 × 844.

## 5. Làm thế nào

1. **15/12:** chạy prompt 7.1 cho từng file (009 trước). Đọc lại, đối chiếu từng expected với đặc tả và `openapi.yaml`. PR thiết kế cả ba **trước tối 15/12**.
2. **16/12 Run 1** trên DB sạch, `AI_MODE=fake` (riêng hai case chat công khai đầu tiên chạy thêm một lần `live` nếu có key). Chụp ảnh các case Fail vào `docs/test/evidence/<NNN>-<feature>/`.
3. Lỗi: tạo Jira Task label `bug` (`BUG-002-xx`, `BUG-007-xx`, `BUG-009-xx`), sửa lỗi giao diện của mình trên nhánh `fix/AF-<id>-...` kèm test, trước **18:00 17/12**.
4. **18/12 Final run**, PR kết quả trước **12:00**.

## 6. Demo

Luồng 3 (2:00), trên project `APPROVED` của seed: trang Delivery có link và mã widget → mở link ẩn danh, chat → mở `widget-demo.html`, chat → ví client bị trừ → tạm dừng, khách thấy câu trung tính → xem hội thoại khách → tải zip → review hiện trên trang builder. Nhận kịch bản chi tiết từ M1 tối 17/12, có mặt tổng duyệt 20:00 18/12.

## 7. Prompt mẫu

### 7.1 Test case

```text
Read AGENTS.md, docs/onboarding/pa5-common.md Sections 5 to 7, docs/requirements/use-cases/009-delivery.md,
src/specs/009-delivery-reviews/spec.md and tasks.md, and every test under src/backend/tests/modules/delivery/,
src/frontend/tests/modules/delivery/ and src/frontend/tests/widget/.

Create docs/test/test-cases/009-delivery.md following the template in pa5-common.md Section 5 exactly.
1. "Review of Generated Tests": one row per automated test generated from tasks.md, stating what it validates. Mark "Refined"
   only when the expected result contradicts spec.md, the use case or docs/analysis-and-design/api/openapi.yaml. Do not change test code.
2. "Test Cases": at least 12 manual functional test cases centred on UC-009-06, including every case listed in
   docs/onboarding/pa5-m3-nguyen-the-phat.md Section 4 (AF-101). Use the APPROVED seed project from
   docs/analysis-and-design/data-model.md Section 6. Expected results must be observable on screen or in the wallet.
3. Leave "Test Execution" with only the ID column filled.
English. Performed by "M3 - Nguyễn Thế Phát", reviewer "M1 - Nguyễn Văn Toàn". Mark anything not verifiable from the code as TODO.
```

Với AF-98 thay bằng `007-administration.md` (use case), file test `007-admin.md`, `src/specs/007-administration/`, thư mục test `admin/`, danh sách case AF-98. Với AF-94 thay bằng `002-accounts.md`, `docs/test/002-accounts-tests.md`, thư mục test `accounts/`, danh sách case AF-94.

## 8. Checklist riêng

- [ ] Ba PR thiết kế trước tối 15/12; ba PR kết quả trước 12:00 18/12.
- [ ] Mỗi file ít nhất 12 case, có một case mobile.
- [ ] Mọi Fail có ảnh, Bug ID và Jira.
- [ ] Bug giao diện được gán đã sửa trước 18:00 17/12.
- [ ] Đã gửi M2 đoạn đóng góp cá nhân (tối 17/12) và M5 ghi chú dùng AI (12:00 18/12).
- [ ] Tập phần demo, có mặt tổng duyệt.
