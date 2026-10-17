# Onboarding PA2 - M3 - Nguyễn Thế Phát

Chào Phát, đây là hướng dẫn riêng cho bạn trong Sprint 2 (PA2). Thông tin chung của nhóm nằm ở [README.md](README.md). Đây là tài liệu nội bộ, không nộp.

Jira site: https://nvtoan0201-1791614271458.atlassian.net (project `AF`)

## 1. Trước khi bắt đầu: vào Jira

Bốn task dưới đây đã được gán sẵn cho tài khoản Jira `tun`. Bạn vào project `AF` để xem và bắt đầu làm. Nếu không thấy task trong Jira hoặc không vào được project, báo M1 ngay.

## 2. Vai trò của bạn

- **Vai trò:** UI/UX. Bạn viết phần người dùng, yêu cầu phi chức năng và sơ đồ workflow trong Vision Document.
- **Mảng kỹ thuật dẫn dắt lâu dài:** Frontend.
- **Người backup cho bạn:** M2 - Dương Văn Phước. Bạn cũng là backup của M5.

## 3. Đọc trước khi làm

- Đọc mục **Định hướng sản phẩm** trong [README.md](README.md#định-hướng-sản-phẩm).
- Đọc đề bài `docs/requirements/pa2-2026-assignment.pdf`, phần **B** (Vision Document).
- Mở lại app survey của PA1 trong `docs/requirements/app-survey/`, đặc biệt mục về Project Hunter và Agent.ai. Dữ liệu viết phải bám vào đây.
- Đọc `docs/requirements/project-proposal.md` mục 2 (Target Users và Environments). Phần stakeholder và user của bạn lấy từ đây.
- Không đưa màn hình hay yêu cầu nào thuộc "Ngoài phạm vi": host agent trên nền tảng, cổng thanh toán thật, chat realtime, cửa hàng agent làm sẵn, fine-tune, v.v.

**Quy tắc bổ sung ý tưởng:** chỉ thêm chi tiết nằm trong 8 nhóm chức năng, không thêm nhóm mới. Ý tưởng mới ghi vào mục 6 cuối file này, chỉ đưa vào bài sau khi M1 đồng ý.

## 4. Task Sprint 2 của bạn

| Jira key | Summary | Đầu ra | Reviewer | Due |
|---|---|---|---|---|
| AF-31 | Spec Kit training - M3 | Bằng chứng học Spec Kit | M1 | 18/10 |
| AF-36 | Write Vision Document - Stakeholder and User Descriptions | Vision Document, mục 3 | M2 | 18/10 |
| AF-40 | Draw Vision Document workflow diagrams (Mermaid) | 1–2 sơ đồ workflow trong mục 5 | M1 | 19/10 |
| AF-41 | Write Vision Document - Non-Functional Requirements | Vision Document, mục 6 | M1 | 19/10 |

Deadline của từng task đã được đặt trên Jira (cột Due). Nếu deadline không khớp với lịch, báo M1 trong nhóm chat.

## 5. Hướng dẫn và nội dung soạn sẵn

Phần dưới đây là bản nháp để bạn sửa lại bằng lời của mình. Mọi con số hoặc chi tiết chưa có căn cứ được đánh dấu **❓ Cần M1 xác nhận**.

### 5.1 AF-31: Spec Kit training

- Xem các video YouTube chính thức của Spec Kit (link do giảng viên gửi). ❓ Cần M1 gửi link.
- Lưu bằng chứng vào `docs/management/evidence/speckit-training/`, ví dụ `speckit-training-phat.md`.
- **Đạt yêu cầu khi:** bằng chứng cho thấy đã xem hết video và có tóm tắt tự viết.

### 5.2 AF-36: Stakeholder and User Descriptions

- **File:** `docs/requirements/pa2/vision-document.md`, mục 3. ❓ Cần M1 xác nhận ai tạo file khung.
- **Stakeholder summary (nháp):** ba nhóm có quyền lợi trực tiếp với sản phẩm: Client (người thuê), Builder (người tạo agent) và Administrator (người quản trị sàn). Lấy từ `project-proposal.md` mục 2.1.
- **User summary (nháp):**

  | User | Đặc điểm | Nhu cầu chính |
  |---|---|---|
  | Client | Chủ shop, doanh nghiệp nhỏ, không có kinh nghiệm kỹ thuật | Mô tả yêu cầu, so sánh báo giá, chat thử, duyệt agent |
  | Builder | Freelancer biết cấu hình agent | Tìm yêu cầu, gửi báo giá, cấu hình và tái dùng skill |
  | Administrator | Nhân viên sàn | Duyệt builder, quản lý template, xử lý báo cáo |

- **User environment (nháp):** lấy từ mục 2.2 của proposal. Trình duyệt desktop cho cấu hình chi tiết, trình duyệt mobile cho xem yêu cầu và báo giá. Cần internet. Agent tải về chạy trên môi trường của client.
- **Summary of key needs (nháp):** mỗi nhóm một câu nhu cầu, lấy từ bảng trên.
- **Alternatives and competition:** tham chiếu app survey PA1. Hiện có **Project Hunter** và **Agent.ai**. ❓ Cần M1 xác nhận có thêm đối thủ nào không, và BotGigs có được đưa vào không (hiện chỉ là dự phòng).
- Dùng ảnh và chú thích đã có trong app survey, đừng suy diễn.
- **Đạt yêu cầu khi:** mỗi nhu cầu đều có nguồn từ khảo sát hoặc proposal, không có ý nào ngoài phạm vi.

### 5.3 AF-40: Workflow diagrams (Mermaid)

- **File:** `docs/requirements/pa2/vision-document.md`, mục 5, ngay sau phần mô tả feature.
- Đề xuất 2 sơ đồ. ❓ Cần M1 xác nhận.
  1. **Luồng chính** (từ yêu cầu đến khi giao agent). Nháp:

     ```mermaid
     flowchart LR
         A[Client describes need] --> B[AI asks 2-3 questions]
         B --> C[Structured brief]
         C --> D[Builders send proposals]
         D --> E[Client selects builder]
         E --> F[Simulated escrow holds deposit]
         F --> G[Builder configures agent]
         G --> H[Client test chat]
         H -->|Approve| I[Payment released: 90% builder, 10% fee]
         H -->|Request changes, max 2| G
         I --> J[Client downloads agent]
     ```

  2. **Luồng test chat RAG** (từ câu hỏi đến câu trả lời). Nháp:

     ```mermaid
     flowchart TD
         Q[Client asks a question] --> S[Agent picks the matching skill]
         S --> R[Search uploaded documents]
         R --> D{Answer found?}
         D -->|Yes| A[Answer grounded in documents]
         D -->|No| H[Human handoff rule]
         A --> X{API action needed?}
         X -->|Yes| API[Call API action or mock response]
         X -->|No| End[Reply to client]
     ```

- Mỗi sơ đồ có một dòng tiêu đề và một câu mô tả ngắn bên dưới.
- Kiểm tra sơ đồ hiển thị đúng trên preview trước khi mở PR.
- **Đạt yêu cầu khi:** sơ đồ đúng luồng trong Định hướng sản phẩm, render được trên GitHub.

### 5.4 AF-41: Non-Functional Requirements

- **File:** `docs/requirements/pa2/vision-document.md`, mục 6.
- Chia theo nhóm: chuẩn áp dụng, hiệu năng, bảo mật, nền tảng, các thuộc tính chất lượng khác.
- **Mọi yêu cầu phải có số đo.** Nháp số liệu, ❓ Cần M1 xác nhận từng số:
  - Trang chính tải dưới 2 giây trên mạng 4G (đề bài dùng ví dụ này).
  - Hỗ trợ 100 người dùng đồng thời (đề bài dùng ví dụ này).
  - Phản hồi của test chat dưới 10 giây cho một câu hỏi.
  - Giới hạn kích thước tài liệu upload: ❓ chưa chốt.
  - Giới hạn số tin nhắn trong test chat: ❓ chưa chốt (Định hướng sản phẩm có nhắc giới hạn nhưng chưa có số).
- Bảo mật: theo AGENTS.md mục 4 (không commit secret, outbound HTTP chỉ https, chặn địa chỉ nội bộ, có timeout và giới hạn kích thước phản hồi).
- **Đạt yêu cầu khi:** mọi yêu cầu có số đo hoặc tiêu chí kiểm tra được.

## 6. Câu hỏi đang chờ M1

- Thư mục `docs/requirements/pa2/` và file khung `vision-document.md`: ai tạo?
- Đối thủ: chỉ Project Hunter và Agent.ai, hay thêm nữa?
- Các số trong NFR (tải trang, người dùng đồng thời, thời gian phản hồi, giới hạn upload, giới hạn tin nhắn).
- Hai sơ đồ Mermaid đề xuất ở mục 5.3 có được chốt không?

## 7. Đề xuất bổ sung

<!-- Ghi ý tưởng của bạn ở đây (nằm trong 8 nhóm chức năng). Chỉ đưa vào bài sau khi M1 đồng ý. -->

-

## 8. Quy trình làm một task

1. Kéo task Jira sang **In Progress**.
2. Tạo nhánh theo mẫu `<type>/AF-<id>-<mô-tả>`. Ví dụ:
   - `docs/AF-31-speckit-training`
   - `docs/AF-36-vision-stakeholders`
   - `docs/AF-40-vision-diagrams`
   - `docs/AF-41-vision-nfr`
3. Làm việc và commit có mã Jira, ví dụ `docs: add workflow diagrams (AF-40)`.
4. Mở PR vào `main`, **gán M1 làm reviewer**, kéo task sang **In Review**.
5. M5 proofread bằng comment, M1 review và merge.
6. Sửa theo góp ý, rồi comment lại trong PR để M1 biết.
7. Khi M1 merge, kéo task sang **Done**.

Quy tắc:
- Không làm việc khi chưa có task trên Jira.
- **Mở PR chậm nhất một ngày trước hạn của task.**
- Dòng dưới mọi heading của tài liệu nộp bài:

  ```markdown
  > Performed by: Nguyễn Thế Phát | Reviewed by: Nguyễn Văn Toàn | Edited by: _
  ```

  Bạn điền `Performed by`. `Reviewed by` luôn giữ nguyên là Nguyễn Văn Toàn.

## 9. Checklist trước khi mở PR

- [ ] Task Jira đang ở In Progress, nhánh đúng tên `<type>/AF-<id>-...`.
- [ ] Commit có mã Jira.
- [ ] Mọi yêu cầu phi chức năng có số đo.
- [ ] Không còn dấu ❓ trong file.
- [ ] Sơ đồ Mermaid render đúng trên preview.
- [ ] Đã điền `Performed by` và giữ nguyên `Reviewed by`.
- [ ] Đã gán M1 làm reviewer và kéo task sang In Review.

## 10. Hỏi ai khi vướng

- Hỏi trước trong **nhóm chat**.
- Vướng quá **1 ngày** thì báo M1, đừng chờ đến hạn.
- Về sản phẩm và Project Plan: hỏi M2.
- Về Jira hoặc không vào được project: báo M1 ngay.
