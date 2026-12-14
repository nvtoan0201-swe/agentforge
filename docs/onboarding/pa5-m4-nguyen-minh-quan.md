# Onboarding PA5 - M4 - Nguyễn Minh Quân

Chào Quân, đây là hướng dẫn riêng cho bạn trong Sprint 5 (PA5), 14/12 – 19/12/2026. Quy ước chung (chia việc, lịch, mẫu test case, bug, demo, nộp bài) nằm ở [pa5-common.md](pa5-common.md). **Đọc file đó trước.** Đây là tài liệu nội bộ, không nộp.

## 1. Vai trò của bạn

- **Vai trò:** AI / Technical. Đề bắt buộc **test hai tính năng AI về tính đúng chức năng** (đưa input nào thì ra output gì), và hai tính năng đó là phần của bạn: **AI brief generation** (003) và **knowledge-grounded test chat** (008, RAG).
- Bạn cũng chốt use case bản cuối và viết `docs/requirements/pa5/Changes.md`.
- Demo: bạn trình bày AI brief (1:30) và test chat RAG (phần đầu của luồng 2b).

## 2. Task của bạn

| Jira | Việc | Kết quả | Reviewer | Start | Due |
|---|---|---|---|---|---|
| AF-95 | Test 003 AI brief | `docs/test/test-cases/003-requests.md` | M1 | 15/12 | 18/12 |
| AF-99 | Test 008 Test chat RAG | `docs/test/test-cases/008-testchat.md` phần UC-008-01 | M1 | 15/12 | 18/12 |
| AF-105 | Use case bản cuối, `pa5/Changes.md` | `docs/requirements/use-cases/`, `docs/requirements/pa5/Changes.md` | M1 | 17/12 | 18/12 |

## 3. Cách test tính năng AI

AI thật trả lời mỗi lần một khác, nên **không** so sánh nguyên văn. Mỗi case AI có:

- **Input cố định:** mô tả nhu cầu hoặc câu hỏi, ghi nguyên văn trong cột Test data.
- **Tiêu chí kiểm được:** 2–4 điều bắt buộc đúng, ví dụ "có đủ 4 mục Goals, Required documents, Sample questions, Scope", "nêu đúng giá 150.000 đ trong tài liệu", "có trích dẫn `faq.md`", "nhãn skill là `Order tracking`", "không có thông tin nào ngoài tài liệu".
- **Bằng chứng:** lưu input, output đầy đủ (và trích dẫn, nhãn skill, action, handoff) vào `docs/test/evidence/003-requests/` và `docs/test/evidence/008-testchat/`, mỗi case một file `tc-0xx-run1.md`, `tc-0xx-final.md`.
- Chạy `AI_MODE=live` với key M1 cung cấp (hỏi M1 sáng 16/12). Một trong hai lần chạy không đạt tiêu chí là **Fail** và có bug, dù lần kia đạt.

Bug AI thường là **chất lượng prompt** (bịa thông tin, chọn sai skill, không trích dẫn). Sửa trong `src/backend/app/shared/ai/` hoặc prompt của module, kèm test với fake model nếu tái hiện được, PR do M1 review. Ghi rõ trong bug report là lỗi prompt.

## 4. AF-95: Test 003 AI brief

### Đọc trước

`docs/requirements/use-cases/003-requests.md` (UC-003-01, 02, 03, 04, 10), `docs/test/003-requests-tests.md`, `src/backend/tests/modules/requests/`, `src/frontend/tests/modules/requests/`, phần prompt sinh brief trong `src/backend/app/modules/requests/` và `src/backend/app/shared/ai/`.

### Case bắt buộc (ít nhất 12, ít nhất 5 live)

- **Live:** mô tả rõ ràng bằng tiếng Anh; mô tả lộn xộn bằng tiếng Việt; mô tả rất ngắn (một câu); mô tả có thông tin cụ thể (tên shop, giờ mở cửa) phải xuất hiện trong brief; câu trả lời cho câu hỏi AI phải được phản ánh trong brief; mô tả ngoài phạm vi (ví dụ nhờ viết code app di động) thì brief không hứa điều ngoài phạm vi.
- **Live, số câu hỏi:** AI hỏi lại 2–3 câu, câu hỏi liên quan đến mô tả.
- **Fake / lỗi:** AI lỗi hoặc timeout (UC-003-10) thì client không mất nội dung đã nhập và thử lại được; sửa brief; ngân sách âm hoặc bằng 0, hạn chót trong quá khứ bị chặn; đăng request thì `builder1` thấy trong danh sách; builder không tạo được request.

## 5. AF-99: Test 008 Test chat RAG

### Đọc trước

`docs/requirements/use-cases/008-testchat.md` (UC-008-01), `src/specs/008-test-chat-approval/spec.md` và `tasks.md`, `src/backend/tests/modules/testchat/`, `src/backend/tests/shared/ai/`, `src/frontend/tests/modules/testchat/`, `src/backend/app/shared/ai/agent_core.py`.

### Chuẩn bị agent test

Trên project `IN_PROGRESS` của seed (`client2` và `builder1`), `builder1` cấu hình và nộp một version có: 2 skill (ví dụ "Opening hours and prices", "Order tracking"), 1 tài liệu FAQ ngắn có số liệu cụ thể, 1 handoff rule (từ khóa "complaint" hoặc "talk to a human"), 1 action mock (tra đơn hàng). Lưu nội dung tài liệu và cấu hình vào `docs/test/evidence/008-testchat/agent-setup.md` để người khác chạy lại được. Dùng chung agent này cho demo.

### Case bắt buộc (ít nhất 12, ít nhất 6 live)

- **Live:** câu hỏi có trong tài liệu → đúng số liệu, có trích dẫn; câu không có trong tài liệu → nói không có thông tin, không bịa; câu thuộc skill 1 và câu thuộc skill 2 → nhãn skill đúng; câu chứa từ khóa handoff → hiện handoff; câu tra đơn → gọi action, hiện kết quả mock; câu hỏi tiếng Việt.
- **Không AI:** tin nhắn rỗng bị chặn; hết giới hạn tin nhắn của phiên; builder nộp version mới thì phiên cũ đóng; AI lỗi thì báo lỗi, không lưu tin nhắn; builder và người ngoài dự án không gửi được tin test.

Mục của bạn trong `008-testchat.md` là **UC-008-01**, ID `TC-008-01` đến `TC-008-29`, bug `BUG-008-01` đến `BUG-008-19`. **Bạn tạo khung file** (đủ heading theo mẫu) trong PR thiết kế, M1 thêm mục UC-008-02 to UC-008-04 sau.

## 6. AF-105: Use case bản cuối

- Làm sau code freeze. Nhánh `docs/AF-105-final-use-cases`.
- Đối chiếu `use-case-model.md` và `002-accounts.md` đến `009-delivery.md` với code và với các bug đã sửa trong Sprint 5: luồng, quy tắc, câu lỗi, giới hạn, tên màn hình. Kết quả test case của cả nhóm là nguồn tốt: case nào expected khác đặc tả thì một trong hai phải sửa.
- Tạo `docs/requirements/pa5/Changes.md` theo mẫu `docs/requirements/pa4/Changes.md`, mục **Use cases** (M1 thêm mục **Architecture**).
- Hạn **17:00 18/12**.

## 7. Prompt mẫu

### 7.1 Test case AI brief (AF-95)

```text
Read AGENTS.md, docs/onboarding/pa5-common.md Sections 5 to 7 and docs/onboarding/pa5-m4-nguyen-minh-quan.md Section 3,
docs/requirements/use-cases/003-requests.md, docs/test/003-requests-tests.md, the brief-generation prompt and parser in
src/backend/app/modules/requests/ and src/backend/app/shared/ai/, and every test under src/backend/tests/modules/requests/
and src/frontend/tests/modules/requests/.

Create docs/test/test-cases/003-requests.md following the template in pa5-common.md Section 5 exactly.
1. "Review of Generated Tests": one row per existing automated test, stating what it validates. Do not change test code.
2. "Test Cases": at least 12 manual functional test cases, including every case in Section 4 of my onboarding file.
   For each AI_MODE=live case, write the exact input text in "Test data" and 2 to 4 checkable criteria in "Expected result".
   Never expect exact wording from the model.
3. Leave "Test Execution" with only the ID column filled.
English. Performed by "M4 - Nguyễn Minh Quân", reviewer "M1 - Nguyễn Văn Toàn". Mark anything not verifiable from the code as TODO.
```

Với AF-99 thay bằng `008-testchat.md` (UC-008-01), `src/specs/008-test-chat-approval/`, `agent_core.py`, thư mục test `testchat/` và `shared/ai/`, danh sách case mục 5, và yêu cầu tạo đủ khung file cho M1.

## 8. Checklist riêng

- [ ] PR thiết kế AF-95, AF-99 tối 15/12; đã có key live sáng 16/12.
- [ ] `agent-setup.md` đủ để người khác dựng lại agent test.
- [ ] Mỗi case live có bằng chứng của cả hai lần chạy.
- [ ] Bug prompt (nếu có) đã sửa trước 18:00 17/12.
- [ ] AF-105 và `pa5/Changes.md` xong trước 17:00 18/12.
- [ ] Đã gửi M2 đoạn đóng góp cá nhân (tối 17/12) và M5 ghi chú dùng AI (12:00 18/12).
- [ ] Tập phần demo; chạy thử các câu hỏi demo với `AI_MODE=live` trước tổng duyệt.
