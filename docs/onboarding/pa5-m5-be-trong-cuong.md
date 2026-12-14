# Onboarding PA5 - M5 - Bế Trọng Cường

Chào Cường, đây là hướng dẫn riêng cho bạn trong Sprint 5 (PA5), 14/12 – 19/12/2026. Quy ước chung (chia việc, lịch, mẫu test case, bug, demo, nộp bài) nằm ở [pa5-common.md](pa5-common.md). **Đọc file đó trước.** Đây là tài liệu nội bộ, không nộp.

## 1. Vai trò của bạn

- **Vai trò:** Documentation / QA. Bạn là **người giữ chất lượng test** của cả nhóm: viết test plan, theo dõi bug hằng ngày, gom kết quả thành test report. Bạn cũng viết biên bản, AI Usage Report và proofread, xuất PDF lần cuối.
- **Test plan phải merge tối 15/12**, vì mọi người viết test case theo nó.
- Demo: bạn trình bày phần admin (1:00).

## 2. Task của bạn

| Jira | Việc | Kết quả | Reviewer | Start | Due |
|---|---|---|---|---|---|
| AF-93 | Test plan | `docs/test/test-plan.md` | M1 | 14/12 | **15/12** |
| AF-102 | Test report: summary, bug report, chạy lại toàn bộ | `docs/test/test-report.md` | M1 | 16/12 | 18/12 |
| AF-108 | AI Usage Report Sprint 5 + toàn dự án | `docs/management/sprint-5/ai-usage-report.md`, `docs/management/ai-usage-report.md` | M1 | 14/12 | 19/12 |
| AF-109 | Biên bản Sprint 5 | `docs/management/sprint-5/` | M1 | 14/12 | 19/12 |
| AF-110 | Proofread PA1–PA5, xuất PDF | Thư mục PDF giao M1 | M1 | 18/12 | **19/12 15:00** |

## 3. AF-93: Test plan (đề chấm "đủ các mục bắt buộc")

### Đọc trước

Đề bài mục A; [pa5-common.md](pa5-common.md) mục 3, 4, 5, 6, 7; `docs/analysis-and-design/dev-setup.md`; `docs/onboarding/README.md` mục Định hướng sản phẩm (phạm vi, ngoài phạm vi).

### Cấu trúc `docs/test/test-plan.md`

1. **Introduction:** mục đích tài liệu, sản phẩm, tài liệu tham chiếu.
2. **Test Objectives and Scope:** mục tiêu (luồng chính chạy đúng, tiền đúng, quyền đúng, AI đúng chức năng); trong phạm vi (8 nhóm chức năng, 2 tính năng AI); ngoài phạm vi (cổng thanh toán thật, hiệu năng, bảo mật xâm nhập, những gì AGENTS.md ghi Out of scope), có lý do.
3. **Features to Be Tested:** bảng 8 nhóm use case ở mục 3 của pa5-common: nhóm chức năng, use case, file test case, người, số case dự kiến.
4. **Test Approach:** test chức năng thủ công theo use case; test AI bằng tiêu chí kiểm được (pa5-common mục 5); test tự động có sẵn chạy làm hồi quy; review test do Spec Kit sinh.
5. **Test Environment and Tools:** bảng mục 7 của pa5-common, công cụ (Chrome DevTools, pytest, Vitest, Jira, GitHub).
6. **Test Schedule and Responsibilities:** lịch mục 4 và bảng người, vai trò.
7. **Entry and Exit Criteria:** entry (code trên `main` build được, migrate và seed chạy, test tự động pass, test case đã review); exit (100% case đã chạy cả hai lần, không còn bug `Critical`, `High` ở trạng thái Open, mọi Fail có bug, test report đã viết).
8. **Defect Management:** ID, severity, status, Jira label `bug` (pa5-common mục 6).

Nhánh `docs/AF-93-test-plan`. Prompt 8.1. PR **tối 15/12**.

## 4. AF-102: Test report và theo dõi bug

### Trong sprint (16/12–18/12)

- Mỗi sáng trước Scrum: lọc Jira `project = AF AND labels = bug AND sprint = "Sprint 5 (PA5)"`, báo trong Scrum số bug theo severity và trạng thái, nhắc người sửa. Chụp ảnh board cho biên bản.
- Kiểm bug trên Jira có đủ: mô tả, bước tái hiện, expected, actual, severity, test case liên quan. Thiếu thì nhắn người tạo bổ sung.
- **17/12 tối:** trên commit code freeze chạy `uv run pytest` và `npm test`, ghi số test pass/fail.

### Viết `docs/test/test-report.md` (18/12 chiều, sau khi các PR kết quả merge lúc 12:00)

1. **Test Summary:** bảng mỗi nhóm chức năng một dòng: số case, Run 1 pass/fail, Final pass/fail, số bug. Dòng tổng. Thêm bảng kết quả test tự động (backend, frontend, số test, pass, fail, commit).
2. **Bug Report:** mỗi `BUG-NNN-xx` một mục: ID, Jira, mô tả, bước tái hiện, expected vs actual, severity, status, test case liên quan, PR sửa. **Kể cả bug đã sửa xong.**
3. **Traceability:** bảng test case Fail → bug, và bug → test case. Kiểm không có Fail nào thiếu bug.
4. **Open Issues and Known Limitations:** bug còn Open hay Won't fix lúc nộp, lý do.
5. **Conclusion:** đã đạt exit criteria trong test plan chưa.

Nhánh `docs/AF-102-test-report`, prompt 8.2, PR **tối 18/12**.

## 5. AF-108 và AF-109: AI report và biên bản

- **AF-109:** giống Sprint 4 (`docs/management/sprint-4/`). Họp: Planning 14/12, Scrum 1 16/12, Scrum 2 17/12, Review 19/12. Mỗi buổi chụp board Jira vào `sprint-5/images/`.
- **AF-108 Sprint 5:** như `docs/management/sprint-4/ai-usage-report.md`, theo `docs/requirements/ai-usage-guidelines.pdf`. Hạn nhận ghi chú của mọi người **12:00 18/12**.
- **AF-108 toàn dự án:** `docs/management/ai-usage-report.md` tổng hợp Sprint 2–5: công cụ, mục đích chính mỗi sprint, mỗi người dùng vào việc gì, cách kiểm kết quả AI, link báo cáo từng sprint và thư mục ảnh. Không chép lại toàn bộ, chỉ tổng hợp và dẫn link. Prompt 8.3.

## 6. AF-110: Proofread và PDF

- Bắt đầu 18/12 tối với những file đã merge; xong lúc **15:00 19/12**.
- Danh sách file theo [pa5-common.md](pa5-common.md) mục 11. Kiểm từng file: dòng `Performed by` dưới mọi heading và đã điền tên, không còn `TODO:`, Mermaid render, ảnh hiện, link không gãy, tiếng Anh.
- Xuất PDF như AF-90. Giao M1 thư mục PDF giữ nguyên cấu trúc thư mục `docs/`.

## 7. Demo

Phần admin (1:00): `admin` duyệt `builder3`, xử lý một báo cáo vi phạm (hoàn tiền hoặc trả builder), xem danh sách giao dịch có phí nền tảng. Nhận kịch bản từ M1 tối 17/12, có mặt tổng duyệt 20:00 18/12.

## 8. Prompt mẫu

### 8.1 Test plan (AF-93)

```text
Read AGENTS.md, docs/requirements/pa5-2026-assignment.pdf Section A, docs/onboarding/pa5-common.md Sections 3 to 7,
docs/analysis-and-design/dev-setup.md and the "Định hướng sản phẩm" section of docs/onboarding/README.md.

Write docs/test/test-plan.md with the eight sections listed in docs/onboarding/pa5-m5-be-trong-cuong.md Section 3.
Use only facts from these files: the use cases, owners, dates, environment and criteria must match pa5-common.md.
English, short paragraphs plus tables. Performed by "M5 - Bế Trọng Cường", reviewer "M1 - Nguyễn Văn Toàn" under every heading.
```

### 8.2 Test report (AF-102)

```text
Read docs/test/test-plan.md and every file in docs/test/test-cases/. Build docs/test/test-report.md with the five sections in
docs/onboarding/pa5-m5-be-trong-cuong.md Section 4. Count test cases and Pass/Fail per file from the "Test Execution" tables
exactly; do not estimate. Copy every bug from the "Bugs Found" tables and fill details from the linked Jira descriptions I paste below.
List every Fail without a bug ID and every bug without a test case as a problem at the top of your answer instead of hiding it.
```

### 8.3 AI Usage Report toàn dự án (AF-108)

```text
Read docs/requirements/ai-usage-guidelines.pdf and docs/management/sprint-2/, sprint-3/, sprint-4/ and sprint-5/ai-usage-report.md.
Draft docs/management/ai-usage-report.md that summarises AI use across the whole project: tools and models, what they were used for
in each sprint, per-member summary, how outputs were verified, and links to each sprint report and evidence folder.
Use only facts in those files. English. Performed by line under every heading.
```

## 9. Checklist riêng

- [ ] Test plan merge tối 15/12.
- [ ] Báo cáo bug trong mỗi Scrum; mọi bug Jira đủ thông tin.
- [ ] Đã chạy test tự động trên commit code freeze.
- [ ] Test report: số liệu đếm từ file, không có Fail thiếu bug.
- [ ] Biên bản đủ 4 buổi, có ảnh Jira.
- [ ] AI report Sprint 5 và toàn dự án xong trước 12:00 19/12.
- [ ] PDF giao M1 trước 15:00 19/12.
- [ ] Tập phần demo, có mặt tổng duyệt.
