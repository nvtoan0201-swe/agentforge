# PA5 - Quy ước chung cho cả nhóm

File này gom những điều **mọi người** cần thống nhất trong Sprint 5 (PA5): chia việc, lịch, file nằm ở đâu, mẫu test case, môi trường test, kế hoạch demo và danh sách nộp bài. Hướng dẫn riêng của từng người link về đây. Đây là tài liệu nội bộ, không nộp.

- Đề bài: `docs/requirements/pa5-2026-assignment.pdf` (mục A đến D, 130 điểm trên đề, thang chấm 160).
- Jira: https://nvtoan0201-1791614271458.atlassian.net, sprint **Sprint 5 (PA5)**, task **AF-92 đến AF-111**.
- Đây là PA cuối. Sau PA5 không còn sprint để sửa, nên mọi thứ phải xong và khớp nhau trước **thứ Bảy 19/12**.

## 1. Đề bài cần gì và ai làm

| Mục | Nội dung | Điểm chấm | Jira | Người làm |
|---|---|---|---|---|
| A | Test plan; test case cho **ít nhất 5 use case, mỗi use case ít nhất 10 case**; chạy test và ghi kết quả; bug report; test summary. Bắt buộc test **2 tính năng AI** về tính đúng chức năng | 30 | AF-93 đến AF-102 | Cả nhóm, M5 tổng hợp |
| B | Demo sản phẩm cuối 15 phút, không slide, **cả 5 người đều trình bày** | 110 | AF-107 | M1 dẫn, cả nhóm |
| C | Reflective report: nhóm, Spec Kit, AI tools, góp ý SDLC, đóng góp cá nhân | 20 | AF-103 | M2, mỗi người viết phần cá nhân |
| D | Cập nhật mọi tài liệu PA1–PA5 về bản cuối; source; Spec Kit artifacts; tài liệu test; AI Usage Report toàn dự án; git log; `.md` + PDF; zip `PA5-Group10.zip` | (điều kiện nộp) | AF-104 đến AF-106, AF-108 đến AF-111 | M1, M2, M4, M5 |

**Demo chiếm 110/160 điểm.** Mục tiêu số một của sprint là sản phẩm chạy ổn định trên đủ 8 nhóm chức năng. Test (mục A) vừa là bài nộp vừa là cách tìm lỗi trước demo, nên chạy test sớm (16/12) để còn thời gian sửa.

## 2. Bảng task

| Jira | Việc | Người | Reviewer | Start | Due |
|---|---|---|---|---|---|
| AF-92 | Hướng dẫn PA5 (file này và 5 file cá nhân) | M1 | M2 | 14/12 | 14/12 |
| AF-93 | Test plan `docs/test/test-plan.md` | M5 | M1 | 14/12 | **15/12** |
| AF-94 | Test case + chạy test: 002 Register, Sign in | M3 | M1 | 15/12 | 18/12 |
| AF-95 | Test case + chạy test: 003 AI brief (**AI feature 1**) | M4 | M1 | 15/12 | 18/12 |
| AF-96 | Test case + chạy test: 005 Select builder + 004 Wallet | M2 | M1 | 15/12 | 18/12 |
| AF-97 | Test case + chạy test: 006 Submit agent version | M1 | M2 | 15/12 | 18/12 |
| AF-98 | Test case + chạy test: 007 Approve builder, Resolve report | M3 | M1 | 15/12 | 18/12 |
| AF-99 | Test case + chạy test: 008 Test chat RAG (**AI feature 2**) | M4 | M1 | 15/12 | 18/12 |
| AF-100 | Test case + chạy test: 008 Approve, Request changes, Notes | M1 | M2 | 15/12 | 18/12 |
| AF-101 | Test case + chạy test: 009 Hosted chat, widget, reviews | M3 | M1 | 15/12 | 18/12 |
| AF-102 | Test report: bug report, test summary, chạy lại toàn bộ | M5 | M1 | 16/12 | 18/12 |
| AF-103 | Reflective report | M2 (+ mọi người phần cá nhân) | M1 | 15/12 | 18/12 |
| AF-104 | Vision Document, Project Plan bản cuối | M2 | M1 | 17/12 | 18/12 |
| AF-105 | Use-case model + đặc tả 002–009 bản cuối, `pa5/Changes.md` | M4 | M1 | 17/12 | 18/12 |
| AF-106 | Tài liệu kiến trúc, thiết kế bản cuối (C4, deployment, data model, API) | M1 | M2 | 17/12 | 18/12 |
| AF-107 | Demo: kịch bản, dữ liệu demo, chia người, tổng duyệt | M1 | M2 | 16/12 | 18/12 |
| AF-108 | AI Usage Report Sprint 5 + báo cáo toàn dự án | M5 | M1 | 14/12 | 19/12 |
| AF-109 | Weekly Report Sprint 5 | M5 | M1 | 14/12 | 19/12 |
| AF-110 | Proofread PA1–PA5, xuất PDF | M5 | M1 | 18/12 | **19/12 15:00** |
| AF-111 | Git log, đóng gói `PA5-Group10.zip`, nộp | M1 | M2 | 19/12 | 19/12 |

Bug tìm được khi chạy test **không có task riêng trong bảng**: mỗi bug là một Jira Task mới (xem mục 6). Người sửa là người làm module đó, mặc định là người chạy test case phát hiện ra bug nếu không rõ.

## 3. Use case được chọn để test

Đề yêu cầu tối thiểu 5 use case × 10 case. Nhóm chọn **8 nhóm use case, mỗi nhóm chức năng một nhóm**, mỗi nhóm **ít nhất 12 case** (dư 2 để nếu reviewer gạch case trùng vẫn còn đủ 10). Tổng tối thiểu khoảng 100 case.

| Nhóm chức năng | Use case chính | Phạm vi phụ cần đụng tới | File test case | Người |
|---|---|---|---|---|
| 002 Accounts | UC-002-01 Register, UC-002-02 Sign in | UC-002-03 Reload session, UC-002-05 Sign out | `docs/test/test-cases/002-accounts.md` | M3 |
| 003 Requests (**AI 1**) | UC-003-01 Create request, UC-003-02 Answer AI questions | UC-003-03 Edit draft, UC-003-04 Publish, UC-003-10 Recover from AI failure | `docs/test/test-cases/003-requests.md` | M4 |
| 005 Proposals + 004 Wallet | UC-005-05 Select builder | UC-005-01, UC-005-03, UC-005-04, UC-005-08, UC-004-02, UC-004-04, UC-004-05, UC-004-07 | `docs/test/test-cases/005-proposals.md` | M2 |
| 006 Agents | UC-006-09 Submit agent version | UC-006-01 đến UC-006-08 | `docs/test/test-cases/006-agents.md` | M1 |
| 007 Admin | UC-007-01 Approve or reject builder, UC-007-04 Resolve report | UC-007-02, UC-007-03, UC-007-05, UC-006-10 | `docs/test/test-cases/007-admin.md` | M3 |
| 008 Test chat (**AI 2**) | UC-008-01 Test agent in chat | chọn skill, RAG, handoff, API action | `docs/test/test-cases/008-testchat.md` (phần 1) | M4 |
| 008 Approval | UC-008-02 Approve agent, UC-008-03 Request changes | UC-008-04 Notes, UC-004-06 Release escrow | `docs/test/test-cases/008-testchat.md` (phần 2) | M1 |
| 009 Delivery | UC-009-06 Chat with hosted agent | UC-009-01 đến UC-009-05, UC-009-07 đến UC-009-09 | `docs/test/test-cases/009-delivery.md` | M3 |

File 008 có hai người viết: M4 viết mục **UC-008-01** với ID `TC-008-01` đến `TC-008-29`; M1 viết mục **UC-008-02 to UC-008-04** với ID từ `TC-008-30`. Bug cũng chia: M4 dùng `BUG-008-01` đến `BUG-008-19`, M1 từ `BUG-008-20`.

**Không xóa** các file test cũ trong `docs/test/` (`002-accounts-tests.md` đến `006-agents-tests.md`). Đó là test tự động cấp module, sinh trong PA3. PA5 dùng chúng làm nguồn cho phần "Review of generated tests".

## 4. Lịch và thứ tự phụ thuộc

Sprint chạy **thứ Hai 14/12 – thứ Bảy 19/12/2026**, nộp **tối 19/12**. Ngày demo chưa công bố; nếu demo sau 19/12 thì giữ nguyên môi trường và dữ liệu demo đã tổng duyệt.

| Mốc | Phải xong | Ai đang chờ |
|---|---|---|
| T2 14/12 tối | Sprint Planning; AF-92 merge | Mọi người đọc file của mình |
| T3 15/12 tối | AF-93 test plan merge; **PR thiết kế test case** của AF-94 đến AF-101 (chưa có kết quả chạy) | Reviewer duyệt case trước khi chạy |
| T4 16/12 | Scrum 1 buổi sáng; **Run 1**: chạy toàn bộ case trên DB sạch, ghi kết quả, tạo bug trên Jira, bắt đầu sửa | M5 theo dõi bug |
| T5 17/12 | Scrum 2 buổi sáng; sửa bug; **18:00 code freeze**. Mọi người gửi M2 đoạn đóng góp cá nhân (reflective) và gửi M5 ghi chú dùng AI | M1, M4 cập nhật tài liệu theo code đã freeze |
| T6 18/12 | Sáng: **Final run** trên `main` mới nhất, DB sạch. **12:00**: PR kết quả của AF-94 đến AF-101. **17:00**: AF-104, AF-105, AF-106. Tối: AF-102 test report, AF-103 reflective; **20:00 tổng duyệt demo** | M5 proofread |
| T7 19/12 | 12:00 AF-108, AF-109; **15:00** M5 giao PDF (AF-110); Sprint Review; tối M1 đóng gói và nộp (AF-111) | |

Sau code freeze chỉ merge **sửa bug có `BUG-...` đi kèm**. Không thêm tính năng, không refactor.

## 5. Mẫu file test case

Tài liệu test là bài nộp, nên viết **tiếng Anh**, có dòng `Performed by` dưới mọi heading (mục 9). Mỗi file trong `docs/test/test-cases/` theo đúng khung này:

````markdown
# <NNN> <Feature name> Test Cases

## Scope
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

Use cases covered, related spec (`src/specs/...` or `docs/requirements/use-cases/NNN-*.md`), what is not covered and why.

## Test Data and Preconditions
> Performed by: ...

Seed accounts used, extra data each case needs, `AI_MODE` for each group of cases.

## Review of Generated Tests
> Performed by: ...

| Generated test | Location | What it validates | Review result | Change made |
|---|---|---|---|---|
| `test_register_rejects_duplicate_email` | `src/backend/tests/modules/accounts/test_auth.py` | Second sign-up with the same email returns 409 `EMAIL_TAKEN` | Kept | None; covered manually by TC-002-03 |
| ... | | | Refined | Expected status was 400, the API contract says 409; fixed the assertion |

Then a short paragraph: how many generated tests were reviewed, how many kept, refined or replaced, and which gaps the manual test cases below fill.

## Test Cases
> Performed by: ...

| ID | Use case | Title | Preconditions | Steps | Test data | Expected result | Origin |
|---|---|---|---|---|---|---|---|
| TC-002-01 | UC-002-01 | Client registers with valid data | Signed out | 1. Open `/register`<br>2. Fill the form<br>3. Choose role Client<br>4. Submit | `qa.client@agentforge.test`, valid password | Redirected to the client home; wallet created with balance 0 | New |

## Test Execution
> Performed by: ...

| ID | Run 1 date | Run 1 status | Final run date | Final status | Actual result | Bug |
|---|---|---|---|---|---|---|
| TC-002-01 | 16/12/2026 | Pass | 18/12/2026 | Pass | As expected | |
| TC-002-05 | 16/12/2026 | Fail | 18/12/2026 | Pass | Run 1: error toast showed a raw JSON body. Final: shows "Incorrect email or password." | BUG-002-01 |

## Bugs Found
> Performed by: ...

| Bug ID | Jira | Linked test cases | Severity | Status |
|---|---|---|---|---|
| BUG-002-01 | AF-1xx | TC-002-05 | Medium | Verified |
````

Quy tắc viết case:

- **Mỗi case kiểm một điều.** Steps đánh số, ai làm theo cũng ra cùng kết quả. Expected result phải **kiểm tra được** (thấy gì trên màn hình, số dư bao nhiêu, trạng thái gì), không viết "works correctly".
- Mỗi nhóm use case phải có đủ loại: luồng chính cho từng vai trò liên quan, luồng thay thế trong đặc tả use case, dữ liệu sai và giá trị biên, sai quyền (vai trò khác, người không thuộc dự án), lỗi hệ thống (AI lỗi, ví không đủ tiền), và ít nhất một case trên giao diện mobile (màn hình hẹp).
- Lấy luồng từ đặc tả use case `docs/requirements/use-cases/NNN-*.md` và `spec.md` của Spec Kit; câu lỗi và mã lỗi lấy từ `docs/analysis-and-design/api/openapi.yaml`.
- Cột **Origin**: `Generated: <tên test>` nếu case dựa trên test do Spec Kit hay AI sinh ra; `Refined: <tên test>` nếu đã sửa expected hay thêm bước; `New` nếu tự thêm. Đề chấm riêng việc "đã review và chỉnh test sinh ra", nên cột này và mục **Review of Generated Tests** là bằng chứng. Viết bằng lời của mình, không dán nguyên output AI.
- Khi review test tự động mà thấy test sai (expected sai so với đặc tả), **sửa test trong code** bằng PR riêng có mã AF của task, rồi ghi vào cột "Change made". Không xóa test fail để cho pass.

### Test AI (bắt buộc theo đề)

Câu trả lời AI thật không cố định, nên expected result của case AI viết thành **tiêu chí kiểm được**, ví dụ: "brief có đủ 4 mục Goals, Required documents, Sample questions, Scope", "câu trả lời nêu giờ mở cửa 8:00–17:00 đúng như tài liệu và có trích dẫn `faq.pdf`", "agent nói không có thông tin, không bịa số". Chạy các case này với `AI_MODE=live`, lưu input, output đầy đủ vào `docs/test/evidence/<NNN>-<feature>/` (file `.md` hoặc ảnh PNG dưới 1 MB). Case live chạy 2 lần (Run 1 và Final run); nếu một lần đạt một lần không thì ghi Fail và tạo bug.

## 6. Bug: ghi ở đâu, đặt tên thế nào

- **ID:** `BUG-<NNN>-<xx>` theo file test case, ví dụ `BUG-003-02`. Không dùng chung số giữa các file (riêng 008 chia dải như mục 3).
- **Jira:** project AF không có loại issue Bug, nên tạo **Task** với label `bug`, đưa vào Sprint 5, summary `BUG-003-02: <mô tả ngắn>`. Description có đủ: mô tả, các bước tái hiện, expected, actual, severity, test case liên quan, ảnh nếu có. Gán người sửa.
- **Severity:** `Critical` (chặn luồng chính hoặc mất tiền, sai số dư), `High` (tính năng sai nhưng có cách khác để đi tiếp), `Medium` (sai hiển thị, thông báo lỗi khó hiểu, sai ở luồng phụ), `Low` (chữ, căn lề).
- **Status:** `Open` → `Fixed` (PR đã merge) → `Verified` (người chạy test chạy lại và pass) hoặc `Won't fix` (ghi lý do, M1 duyệt).
- **Sửa bug:** nhánh `fix/AF-<id>-<mo-ta>`, commit `fix: <mô tả> (AF-<id>)` dùng mã Jira của bug, thêm test tự động tái hiện bug trong cùng PR. Critical, High phải sửa trước code freeze.
- Mọi bug, kể cả bug đã sửa xong trước final run, **đều phải nằm trong bug report** (đề yêu cầu). M5 gom từ các file test case vào `docs/test/test-report.md`.

## 7. Môi trường test

| Thành phần | Giá trị |
|---|---|
| Stack | Local theo `docs/analysis-and-design/dev-setup.md`: `docker compose up -d db`, `uv run alembic upgrade head`, `uv run python scripts/seed.py`, `uv run fastapi dev app/main.py`, `npm run dev` |
| Dữ liệu | **DB sạch trước mỗi run**: `docker compose down -v && docker compose up -d db`, migrate, seed. Tài khoản seed: `docs/analysis-and-design/data-model.md` mục 6 (`admin@`, `client1@`, `client2@`, `builder1@`, `builder2@`, `builder3@agentforge.test`) |
| AI | `AI_MODE=fake` cho mọi case không phải AI. `AI_MODE=live` cho case AI của M4 và cho demo; dùng key của người chạy, không chụp `.env` |
| Trình duyệt | Chrome bản mới nhất; một case mobile dùng DevTools device mode 390 × 844 |
| Phiên bản code | Run 1: `main` sáng 16/12. Final run: `main` sau code freeze. Ghi mã commit (`git rev-parse --short HEAD`) vào mục Test Data của file test case |
| Test tự động | `uv run pytest`, `npm test`; M5 chạy trên commit code freeze và ghi kết quả vào test report |

## 8. Demo (mục B, 110 điểm)

Kịch bản chi tiết từng phút nằm ở `docs/onboarding/pa5-demo-script.md` (M1 viết trong AF-107). Khung thời gian và người trình bày:

| Phút | Phần | Người | Nội dung |
|---|---|---|---|
| 0:00–1:30 | Giới thiệu | M2 | Vấn đề, position statement, người dùng mục tiêu (lấy từ Vision Document) |
| 1:30–3:00 | Luồng 1a: AI brief | M4 | `client1` mô tả nhu cầu lộn xộn, trả lời câu hỏi AI, chỉnh brief, đặt ngân sách, đăng |
| 3:00–5:00 | Luồng 1b: báo giá và chọn builder | M2 | `builder1` lọc yêu cầu, gửi báo giá; `client1` so sánh, nạp tiền, chọn builder, tiền vào escrow |
| 5:00–7:00 | Luồng 2a: cấu hình agent | M1 | Builder chọn template, viết instructions, upload tài liệu, thêm skill, handoff, action mock, nộp version |
| 7:00–9:00 | Luồng 2b: test chat RAG và duyệt | M4, M1 | Client hỏi câu có trong tài liệu (trích dẫn), câu ngoài tài liệu, câu gọi action, handoff; yêu cầu sửa; duyệt, builder nhận 90% |
| 9:00–11:00 | Luồng 3: delivery | M3 | Link công khai, widget trên trang HTML, trừ tiền mỗi câu, tạm dừng, xem hội thoại khách, tải zip, review |
| 11:00–12:00 | Admin | M5 | Duyệt builder `builder3`, xử lý báo cáo vi phạm, xem giao dịch |
| 12:00–14:30 | Kỹ thuật | M1 | Tech stack, C4 L1 → L2 → L3, deployment; Spec Kit: `constitution.md`, một thư mục `src/specs/00x`, `tasks.md` chia phase theo Jira, test sinh ra |
| 14:30–15:00 | Dự phòng | | Hỏi đáp |

- Luồng chạy trên **dữ liệu chuẩn bị sẵn**: mỗi luồng bắt đầu từ trạng thái có sẵn, để lỗi ở luồng trước không làm hỏng luồng sau. Ví dụ luồng 2b dùng project `IN_PROGRESS` của seed, luồng 3 dùng project `APPROVED` của seed.
- Mỗi bước có **phương án dự phòng** (AI live chậm → chuyển sang câu đã hỏi sẵn trong lịch sử chat; mạng hỏng → chạy local).
- Không mở `.env`, không để lộ API key, email thật trên màn hình chiếu.

## 9. Dòng Performed by và reviewer

Giống PA3, PA4 ([pa4-common.md](pa4-common.md) mục 7). Dưới mọi heading `##`, `###` của tài liệu nộp:

```markdown
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân
```

Reviewer là M1; phần M1 làm thì reviewer là M2. Sửa phần người khác thì thêm tên vào `Edited by`. Các file test cũ (`docs/test/00x-*-tests.md`) đang để `Performed by: _`; người review file đó trong PA5 điền tên mình vào `Edited by`, còn `Performed by` hỏi M1 để ghi đúng người đã làm.

## 10. File nằm ở đâu

| Nội dung | File | Người |
|---|---|---|
| Test plan | `docs/test/test-plan.md` | M5 |
| Test case + kết quả chạy | `docs/test/test-cases/<NNN>-<feature>.md` | Theo mục 3 |
| Bằng chứng test (AI, lỗi) | `docs/test/evidence/<NNN>-<feature>/` | Người chạy |
| Test report (summary + bug report) | `docs/test/test-report.md` | M5 |
| Reflective report | `docs/management/reflective-report.md` | M2 |
| Vision, Project Plan bản cuối | `docs/requirements/pa5/vision-document.md`, `project-plan.md` | M2 |
| Use case bản cuối | `docs/requirements/use-cases/` (sửa tại chỗ) | M4 |
| Thay đổi PA5 | `docs/requirements/pa5/Changes.md` | M4 (use case), M1 (kiến trúc) |
| Kiến trúc bản cuối | `docs/analysis-and-design/` (sửa tại chỗ) | M1 |
| Kịch bản demo | `docs/onboarding/pa5-demo-script.md` (nội bộ) | M1 |
| Biên bản, AI report Sprint 5 | `docs/management/sprint-5/` | M5 |
| AI Usage Report toàn dự án | `docs/management/ai-usage-report.md` | M5 |
| Ảnh dùng AI | `docs/management/evidence/ai-usage/ai-usage-pa5-m<n>-<nn>.png` | Mọi người |

## 11. Nộp bài (mục D)

Thư mục `PA5-Group10/` trong zip gồm:

- [ ] PA1: tài liệu trong `docs/management/team-contract.md`, `docs/requirements/project-proposal.md`, `docs/requirements/app-survey/`.
- [ ] PA2–PA3: `docs/requirements/pa2/`, `pa3/` (giữ nguyên để so sánh), bản cuối ở `pa5/`; use case `docs/requirements/use-cases/`.
- [ ] PA4: `docs/analysis-and-design/` bản cuối, `docs/requirements/pa4/Changes.md`.
- [ ] PA5: `docs/test/` (test plan, test case, kết quả, test report, evidence), `docs/management/reflective-report.md`, `docs/requirements/pa5/`.
- [ ] Quản lý: `docs/management/sprint-1` đến `sprint-5`, AI Usage Report từng sprint và bản toàn dự án.
- [ ] Source: `src/` **không có** `node_modules`, `.venv`, `dist`, `__pycache__`, `.env`, `storage/`; có `src/specs/`, `src/.specify/` và mọi test.
- [ ] PDF của mọi file `.md` ở trên.
- [ ] `git-log.txt` và ảnh lịch sử commit trên GitHub.

**Spec Kit cho 002–006:** `src/specs/` chỉ có 007, 008, 009 vì Spec Kit được dùng từ PA3; 002–006 được làm trước đó theo hướng dẫn trong `docs/onboarding/code/`. Đề PA5 ghi "all features implemented using the Spec Kit workflow". M1 quyết cách trình bày điểm này trước 16/12. Dù chọn cách nào cũng phải nói thật trong demo và reflective report, **không** tạo artifact Spec Kit giả cho tính năng đã làm xong.

## 12. Quy trình một task

1. Kéo task Jira sang **In Progress**.
2. `git switch main && git pull && git switch -c <type>/AF-<id>-<mo-ta-ngan>`. Tài liệu test dùng type `test`, ví dụ `test/AF-95-ai-brief-cases`.
3. Viết, chạy, đọc lại kết quả AI. Mở PR vào `main`, gán reviewer theo mục 2, kéo task sang **In Review**.
4. Task test case có **hai PR**: thiết kế (15/12) và kết quả (18/12 12:00). Sau PR đầu task vẫn để In Progress.
5. M1 merge, kéo task sang **Done**.

**Ghi lại việc dùng AI ngay khi dùng** (tool, model, giờ, prompt, mục đích, phần AI làm, phần bạn tự sửa, ảnh chụp) và gửi M5 **trước 12:00 18/12**.

## 13. Checklist chung trước khi mở PR

- [ ] Nhánh đúng `<type>/AF-<id>-...`, commit có `(AF-<id>)`.
- [ ] Tài liệu: tiếng Anh, Markdown, dòng `Performed by` dưới mọi heading, Mermaid hiển thị đúng trên GitHub.
- [ ] Test case: ít nhất 12 case, đủ cột, expected kiểm được, cột Origin đã điền, mục Review of Generated Tests có nội dung thật.
- [ ] Kết quả: đủ hai lần chạy, mọi Fail có Bug ID và Jira, ghi mã commit đã chạy.
- [ ] Sửa code: `uv run ruff check . && uv run ruff format --check . && uv run mypy app && uv run pytest`, `npm run lint && npm test` pass; dán kết quả vào PR.
- [ ] Không có secret, API key, `.env`, dữ liệu cá nhân trong file, ảnh, video.
