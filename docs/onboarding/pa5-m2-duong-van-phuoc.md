# Onboarding PA5 - M2 - Dương Văn Phước

Chào Phước, đây là hướng dẫn riêng cho bạn trong Sprint 5 (PA5), 14/12 – 19/12/2026. Quy ước chung (chia việc, lịch, mẫu test case, bug, demo, nộp bài) nằm ở [pa5-common.md](pa5-common.md). **Đọc file đó trước.** Đây là tài liệu nội bộ, không nộp.

## 1. Vai trò của bạn

- **Vai trò:** Product / Requirements. Bạn test luồng báo giá, chọn builder và escrow, viết reflective report của nhóm, chốt Vision Document và Project Plan bản cuối.
- **Review mọi PR của M1** (AF-92, AF-97, AF-100, AF-106, AF-107, AF-111).
- Demo: bạn mở đầu (giới thiệu sản phẩm, 1:30) và trình bày luồng báo giá, chọn builder (2:00).

## 2. Task của bạn

| Jira | Việc | Kết quả | Reviewer | Start | Due |
|---|---|---|---|---|---|
| AF-96 | Test 005 Select builder + 004 Wallet | `docs/test/test-cases/005-proposals.md` | M1 | 15/12 | 18/12 |
| AF-103 | Reflective report | `docs/management/reflective-report.md` | M1 | 15/12 | 18/12 |
| AF-104 | Vision Document, Project Plan bản cuối | `docs/requirements/pa5/vision-document.md`, `project-plan.md` | M1 | 17/12 | 18/12 |

## 3. AF-96: Test 005 và 004

### Đọc trước

- [pa5-common.md](pa5-common.md) mục 5, 6, 7.
- `docs/requirements/use-cases/005-proposals.md`, `004-wallet.md`.
- `docs/test/004-wallet-tests.md`, `005-proposals-tests.md`, `005-proposals-report.md`, `002-005-test-fixtures.md`.
- Test tự động: `src/backend/tests/modules/proposals/`, `.../wallet/`, `src/frontend/tests/modules/proposals/`, `.../wallet/`.

### Làm thế nào

1. Nhánh `test/AF-96-proposal-escrow-cases`. Chạy prompt 7.1, đọc lại, sửa. PR thiết kế **tối 15/12**.
2. **Run 1 ngày 16/12** trên DB sạch. Ghi số dư **trước và sau** mỗi case có tiền (client, builder, platform) vào cột Actual result; sai một đồng cũng là bug `Critical`.
3. Lỗi tìm được: tạo Jira Task label `bug` (`BUG-005-xx`), sửa trên nhánh `fix/AF-<id>-...` kèm test tái hiện, trước **18:00 17/12**.
4. **Final run sáng 18/12**, PR kết quả trước **12:00**.

### Case bắt buộc phải có

- `builder1` gửi báo giá cho request mới của `client1`; `builder3` (`PENDING`) không gửi được; builder gửi lần hai cho cùng request bị chặn.
- `client1` so sánh báo giá; chọn builder khi đủ tiền: escrow `HELD`, request `ASSIGNED`, các báo giá khác đóng, số dư giảm đúng giá.
- Chọn khi ví không đủ tiền: báo lỗi, không trừ tiền, không đổi trạng thái; nạp tiền demo rồi chọn lại được.
- Builder rút báo giá trước khi được chọn; client khác không chọn được trên request không phải của mình.
- Hủy project trước khi builder nộp version: tiền hoàn đủ, giao dịch `REFUND` xuất hiện trong lịch sử.
- Một case trên màn hình 390 × 844 của trang so sánh báo giá.

## 4. AF-103: Reflective report (20 điểm)

Đề chấm 4 ý: **cụ thể, không chung chung**; Spec Kit và AI có **ví dụ thật**; góp ý SDLC **làm được**; phần cá nhân cho thấy **học được gì thật**.

### Nguồn để lấy ví dụ

- Sprint review và retrospective: `docs/management/sprint-2/` đến `sprint-4/` (đặc biệt "scrum obstacles" và retrospective Sprint 4).
- AI usage report từng sprint: `docs/management/sprint-*/ai-usage-report.md`.
- Spec Kit: `src/specs/007-*/`, `008-*/`, `009-*/` (cách chia `tasks.md` theo phase Jira, kết quả `/speckit-analyze`, chỗ phải sửa `spec.md` sau khi code), `src/.specify/memory/constitution.md`.
- Bug tìm được trong Sprint 5 (`docs/test/test-report.md` khi M5 viết xong).

### Cấu trúc file

1. **Team Experience:** 2–3 điều làm tốt, 2–3 khó khăn; mỗi điều kèm sự kiện thật (sprint nào, chuyện gì, xử lý ra sao).
2. **Spec Kit Experience:** lợi ích và giới hạn so với cách làm truyền thống, mỗi ý một ví dụ từ 007–009. Ghi đúng sự thật về 002–006 theo quyết định của M1 ([pa5-m1](pa5-m1-nguyen-van-toan.md) mục 3).
3. **AI Tools Usage:** công cụ nào dùng cho việc gì, chỗ hiệu quả, chỗ sai và cách nhóm kiểm lại (ví dụ test case sinh ra có expected sai).
4. **SDLC Feedback:** mỗi góp ý theo dạng *vấn đề → bằng chứng → đề xuất cụ thể*. Phê bình thẳng được, đề chấm theo lập luận.
5. **Individual Contributions:** một mục `###` cho mỗi thành viên, 3–5 câu, **do chính người đó viết**. Nhắn nhóm xin đoạn này, hạn **tối 17/12**. Bạn chỉ sửa chính tả, không viết thay.

Dòng `Performed by` mục 5.x ghi tên từng người. Nhánh `docs/AF-103-reflective-report`, PR **tối 18/12**. Prompt 7.2.

## 5. AF-104: Vision Document và Project Plan bản cuối

- Làm sau code freeze. Nhánh `docs/AF-104-final-vision-plan`.
- Copy `docs/requirements/pa3/vision-document.md` và `project-plan.md` sang `docs/requirements/pa5/`. **Không sửa** bản trong `pa2/`, `pa3/`.
- Cập nhật cho khớp sản phẩm cuối: tính năng thật sự có (đối chiếu 8 nhóm chức năng và thứ đã demo), lịch thật của Sprint 1–5, vai trò cuối, rủi ro nào đã xảy ra và đã xử lý thế nào. Thêm mục cuối "Changes from PA3" liệt kê thay đổi.
- Hạn **17:00 18/12** để M5 kịp proofread.

## 6. Demo

- **Giới thiệu (1:30):** vấn đề, position statement, người dùng mục tiêu. Lấy câu chữ từ Vision Document bản cuối, nói không đọc.
- **Luồng báo giá (2:00):** `builder1` lọc yêu cầu, gửi báo giá; `client1` so sánh, nạp tiền, chọn builder, mở ví cho thấy tiền đang giữ.
- Nhận kịch bản chi tiết từ M1 tối 17/12, tập trước, có mặt tổng duyệt 20:00 18/12.

## 7. Prompt mẫu

### 7.1 Test case (AF-96)

```text
Read AGENTS.md, docs/onboarding/pa5-common.md Sections 5 to 7, docs/requirements/use-cases/005-proposals.md and 004-wallet.md,
docs/test/004-wallet-tests.md, docs/test/005-proposals-tests.md, docs/test/002-005-test-fixtures.md and every test under
src/backend/tests/modules/proposals/, src/backend/tests/modules/wallet/, src/frontend/tests/modules/proposals/ and wallet/.

Create docs/test/test-cases/005-proposals.md following the template in pa5-common.md Section 5 exactly.
1. "Review of Generated Tests": one row per existing automated test, stating what it validates. Mark "Refined" only when the
   expected result contradicts the use case or docs/analysis-and-design/api/openapi.yaml. Do not change test code.
2. "Test Cases": at least 12 manual functional test cases centred on UC-005-05 Select builder, including every case listed in
   docs/onboarding/pa5-m2-duong-van-phuoc.md Section 3. Use the seed accounts and balances from
   docs/analysis-and-design/data-model.md Section 6, and state the exact expected wallet balances in cents.
3. Leave "Test Execution" with only the ID column filled.
English. Performed by "M2 - Dương Văn Phước", reviewer "M1 - Nguyễn Văn Toàn". Mark anything not verifiable from the code as TODO.
```

### 7.2 Khung reflective report (AF-103)

```text
Read AGENTS.md, docs/requirements/pa5-2026-assignment.pdf Section C and the grading criteria, docs/management/sprint-2/ to sprint-4/
(sprint reviews, retrospectives, AI usage reports) and src/specs/007-administration/, 008-test-chat-approval/, 009-delivery-reviews/.

Draft docs/management/reflective-report.md with the five sections in docs/onboarding/pa5-m2-duong-van-phuoc.md Section 4.
For sections 1 to 4, propose only points that are backed by a specific event or file in the repository, and cite the file.
Leave section 5 as one empty subsection per member with a TODO. Do not invent events, numbers or opinions.
```

Bản AI chỉ là khung. Bạn phải viết lại bằng lời của nhóm và bỏ mọi ý không có bằng chứng.

## 8. Checklist riêng

- [ ] PR thiết kế AF-96 tối 15/12; PR kết quả trước 12:00 18/12.
- [ ] Mọi case có tiền đều ghi số dư trước, sau.
- [ ] Đã nhận đủ 5 đoạn cá nhân trước tối 17/12.
- [ ] AF-104 xong trước 17:00 18/12; không sửa `pa2/`, `pa3/`.
- [ ] Đã gửi M5 ghi chú dùng AI trước 12:00 18/12.
- [ ] Tập phần demo, có mặt tổng duyệt.
