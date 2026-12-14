# Onboarding PA5 - M1 - Nguyễn Văn Toàn

Hướng dẫn riêng cho M1 trong Sprint 5 (PA5), 14/12 – 19/12/2026. Quy ước chung (chia việc, lịch, mẫu test case, bug, demo, nộp bài) nằm ở [pa5-common.md](pa5-common.md). **Đọc file đó trước.** Đây là tài liệu nội bộ, không nộp.

## 1. Vai trò

- **Vai trò:** Team Lead / Scrum Master. Bạn viết test cho 006 và phần duyệt của 008, chịu trách nhiệm demo (110 điểm), chốt tài liệu kiến trúc và nộp bài.
- **Review và merge mọi PR** của M2–M5. PR của bạn do **M2 review**.
- Giữ ba mốc: PR thiết kế test case **tối 15/12**; **code freeze 18:00 17/12**; tổng duyệt demo **20:00 18/12**.
- Mở đầu sprint: **Complete sprint "Sprint 4 (PA4)"** trên Jira (mọi task đã Done), rồi **Start sprint "Sprint 5 (PA5)"** (đã tạo sẵn, 14/12 – 19/12, có đủ AF-92 đến AF-111).

## 2. Task

| Jira | Việc | Kết quả | Reviewer | Start | Due |
|---|---|---|---|---|---|
| AF-92 | Hướng dẫn PA5 | `docs/onboarding/pa5-*.md` | M2 | 14/12 | 14/12 |
| AF-97 | Test 006 Submit agent version | `docs/test/test-cases/006-agents.md` | M2 | 15/12 | 18/12 |
| AF-100 | Test 008 Approve, Request changes, Notes | `docs/test/test-cases/008-testchat.md` phần 2 | M2 | 15/12 | 18/12 |
| AF-106 | Kiến trúc, thiết kế bản cuối | `docs/analysis-and-design/`, `docs/requirements/pa5/Changes.md` | M2 | 17/12 | 18/12 |
| AF-107 | Demo | `docs/onboarding/pa5-demo-script.md`, dữ liệu demo, tổng duyệt | M2 | 16/12 | 18/12 |
| AF-111 | Đóng gói, nộp | `PA5-Group10.zip` | M2 | 19/12 | 19/12 |

## 3. Việc quyết trong ngày 14/12–15/12

1. **Spec Kit cho 002–006** ([pa5-common.md](pa5-common.md) mục 11). Chọn một trong hai và báo nhóm trước Scrum 1:
   - Nói thẳng trong demo và reflective report: Spec Kit áp dụng từ PA3 (007), 002–006 làm theo hướng dẫn thiết kế viết tay trong `docs/onboarding/code/`, cùng constitution và kiến trúc.
   - Hoặc chạy `/speckit-specify` + `/speckit-plan` để **mô tả lại** 002–006 như tài liệu (ghi rõ là reverse-engineered sau khi code xong). Chỉ làm nếu còn thời gian sau code freeze; không được ghi như thể đã làm trước khi code.
2. **Key AI live cho test và demo:** ai cung cấp key nền tảng, hạn mức bao nhiêu. M4 cần key từ sáng 16/12.
3. **Ngày demo:** khi giảng viên công bố, cập nhật mục 4 của [pa5-common.md](pa5-common.md) và báo nhóm.

## 4. AF-97 và AF-100: Test case

### Đọc trước

- [pa5-common.md](pa5-common.md) mục 5, 6, 7.
- AF-97: `docs/requirements/use-cases/006-agents.md`, `docs/test/006-agents-tests.md`, `src/backend/tests/modules/agents/`, `src/backend/tests/shared/ai/`, `src/frontend/tests/modules/agents/`.
- AF-100: `docs/requirements/use-cases/008-testchat.md`, `src/specs/008-test-chat-approval/spec.md` và `tasks.md`, `src/backend/tests/modules/testchat/` (phần approve, request changes, notes).

### Làm thế nào

1. Nhánh `test/AF-97-agent-config-cases`, chạy prompt 7.1. Đọc lại từng case, đối chiếu với đặc tả, sửa expected cho đúng mã lỗi trong `openapi.yaml`. Mở PR thiết kế, M2 review, **tối 15/12**.
2. Làm tương tự cho AF-100 trên nhánh `test/AF-100-approval-cases`. Mục của bạn trong `008-testchat.md` là **UC-008-02 to UC-008-04**, ID từ `TC-008-30`, bug từ `BUG-008-20`. M4 viết mục UC-008-01 trong cùng file: thống nhất với M4 ai tạo file trước (đề xuất M4 tạo khung, bạn thêm mục sau) để không conflict.
3. 16/12 Run 1 trên DB sạch, 18/12 Final run. Kiểm tra số dư bằng trang Wallet của cả client, builder và admin (giao dịch platform fee).

### Case bắt buộc phải có

- AF-97: version tăng N+1 sau mỗi lần nộp; nộp bị chặn khi tài liệu đang `PROCESSING` hoặc `instructions` rỗng; URL action `http://` hoặc `localhost`, `10.x`, `169.254.169.254` bị từ chối; skill lưu vào thư viện rồi import ở project khác; client không sửa được cấu hình.
- AF-100: approve chuyển 90% cho builder, 10% vào ví platform, project `APPROVED`, deployment được tạo (mở trang Delivery thấy link); yêu cầu sửa lần 3 bị chặn; approve khi chưa có version; builder không gọi được approve; người ngoài dự án không đọc được notes.

## 5. AF-106: Tài liệu kiến trúc bản cuối

- Làm sau code freeze (17/12 tối, 18/12 sáng). Nhánh `docs/AF-106-final-architecture`.
- Đối chiếu `software-architecture.md` với code: phiên bản trong `pyproject.toml`, `package.json`; tên module, component trong C4 L3 khớp thư mục `src/backend/app/modules/`, `src/frontend/src/modules/`; deployment khớp cách thật sự chạy demo.
- Kiểm `data-model.md`, `api/openapi.yaml` với migration và router hiện tại. Mọi bug fix trong Sprint 5 làm đổi API hay bảng thì sửa tài liệu.
- Ghi các thay đổi vào `docs/requirements/pa5/Changes.md` (mục Architecture), M4 viết mục Use cases trong cùng file.
- Chạy prompt 7.2 để AI liệt kê chỗ lệch, **tự kiểm từng chỗ** rồi mới sửa.

## 6. AF-107 và AF-111: Demo và nộp bài

### Demo

1. **16/12:** viết `docs/onboarding/pa5-demo-script.md` theo khung [pa5-common.md](pa5-common.md) mục 8: mỗi bước ghi người nói, tài khoản, màn hình, dữ liệu nhập, điều khán giả phải thấy, phương án dự phòng. Câu giới thiệu lấy từ Vision Document (problem, position statement, target users).
2. **Dữ liệu demo:** seed sẵn có project `IN_PROGRESS` (luồng 2) và `APPROVED` (luồng 3). Chuẩn bị thêm: tài liệu FAQ mẫu cho upload, một skill trong thư viện của `builder1`, một báo cáo vi phạm cho phần admin. Ghi thành checklist các bước, hoặc thêm vào seed nếu M2 đồng ý và không làm vỡ test.
3. **Gửi mỗi người phần của họ trước tối 17/12** để tự tập.
4. **18/12 20:00 tổng duyệt** với `AI_MODE=live`, bấm giờ từng phần, ghi lỗi gặp phải thành bug nếu là lỗi sản phẩm. Quay lại một bản ghi màn hình làm dự phòng.

### Đóng gói (19/12, sau khi M5 giao PDF lúc 15:00)

- `git log --graph --date=short --pretty=format:'%h %ad %an %s' > docs/management/evidence/git/git-log.txt` và chụp lịch sử commit trên GitHub.
- Gom thư mục `PA5-Group10/` theo checklist [pa5-common.md](pa5-common.md) mục 11. Kiểm tra bằng `find PA5-Group10 -name node_modules -o -name .venv -o -name .env -o -name __pycache__` không ra gì.
- Nén `PA5-Group10.zip`, mở thử, nộp. Kéo mọi task Sprint 5 về đúng trạng thái, rồi Complete sprint.

## 7. Prompt mẫu

### 7.1 Test case (AF-97, AF-100)

```text
Read AGENTS.md, docs/onboarding/pa5-common.md Sections 5 to 7, docs/requirements/use-cases/006-agents.md,
docs/test/006-agents-tests.md and every test under src/backend/tests/modules/agents/, src/backend/tests/shared/ai/
and src/frontend/tests/modules/agents/.

Create docs/test/test-cases/006-agents.md following the template in pa5-common.md Section 5 exactly.
1. "Review of Generated Tests": one row per existing automated test, stating in one sentence what it validates.
   Mark a test "Refined" only if its expected result contradicts the use case or docs/analysis-and-design/api/openapi.yaml,
   and say what is wrong. Do not change any test code.
2. "Test Cases": at least 12 manual functional test cases ending in UC-006-09 Submit agent version, covering the main flow,
   the alternate flows of the use case, invalid input and boundaries, wrong role, and one mobile-width case.
   Steps must be numbered UI actions with the seed accounts from docs/analysis-and-design/data-model.md Section 6.
   Expected results must be observable (screen text, status, version number), never "works correctly".
3. Leave "Test Execution" with the ID column filled and every other cell empty.
Use English. Put the Performed by line under every heading with "M1 - Nguyễn Văn Toàn" and reviewer "M2 - Dương Văn Phước".
List anything you could not verify from the code as TODO.
```

Với AF-100 thay file use case thành `008-testchat.md`, phạm vi UC-008-02 đến UC-008-04, ID từ `TC-008-30`, và chỉ thêm mục của mình vào file M4 đã tạo.

### 7.2 Đối chiếu kiến trúc (AF-106)

```text
Read AGENTS.md and docs/analysis-and-design/software-architecture.md. Compare every element, version and arrow in
Sections 1 to 6 with the code in src/ (pyproject.toml, package.json, docker-compose.yml, app/modules/*, frontend/src/modules/*,
app/main.py routers). Output a table: section, element, what the document says, what the code shows, file path.
Do not edit any file. Only list real differences.
```

## 8. Checklist riêng

- [ ] Sprint 4 đã complete, Sprint 5 đã start; Sprint Planning 14/12 có M5 ghi biên bản.
- [ ] Đã quyết cách xử lý Spec Kit 002–006, key AI live, báo nhóm.
- [ ] Review PR trong 1–2 giờ; ưu tiên PR thiết kế test case 15/12 và PR sửa bug 16–17/12.
- [ ] 18:00 17/12 báo code freeze; sau đó chỉ merge PR có `BUG-...`.
- [ ] Tổng duyệt 18/12 đủ 5 người, không quá 15 phút.
- [ ] Zip đã nộp, Jira đúng trạng thái, Sprint 5 đã complete.
