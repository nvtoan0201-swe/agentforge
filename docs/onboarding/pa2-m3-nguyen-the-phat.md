# Onboarding PA2 - M3 - Nguyễn Thế Phát

Chào Phát, đây là hướng dẫn riêng cho bạn trong Sprint 2 (PA2). Thông tin chung của nhóm nằm ở [README.md](README.md). Đây là tài liệu nội bộ, không nộp.

Jira site: https://nvtoan0201-1791614271458.atlassian.net (project `AF`)

## 1. Trước khi bắt đầu: vào Jira

**Tài khoản Jira của bạn chưa có trong project.** Bạn cần làm trước:

1. M1 gửi lời mời vào Jira site (`nvtoan0201-1791614271458`) cho email của bạn.
2. Bạn chấp nhận lời mời và đăng nhập.
3. Báo M1 trong nhóm chat khi đã vào được project `AF`.
4. M1 sẽ gán 4 task dưới đây cho bạn trên Jira. Đến lúc đó bạn mới bắt đầu.

Cho đến khi bạn được gán, các task này sẽ hiển thị "Unassigned". Đây là bình thường.

## 2. Vai trò của bạn

- **Vai trò:** UI/UX. Bạn viết phần người dùng, yêu cầu phi chức năng và sơ đồ workflow trong Vision Document.
- **Mảng kỹ thuật dẫn dắt lâu dài:** Frontend.
- **Người backup cho bạn:** M2 - Dương Văn Phước. Bạn cũng là backup của M5.

## 3. Đọc trước khi làm

- Đọc mục **Định hướng sản phẩm** trong [README.md](README.md#định-hướng-sản-phẩm).
- Đọc đề bài `docs/requirements/pa2-2026-assignment.pdf`, phần **B** (Vision Document).
- Mở lại app survey của PA1 trong `docs/requirements/app-survey/`, đặc biệt mục về Project Hunter và Agent.ai. Dữ liệu viết phải bám vào đây.
- Không đưa màn hình hay yêu cầu nào thuộc "Ngoài phạm vi": host agent trên nền tảng, cổng thanh toán thật, chat realtime, cửa hàng agent làm sẵn, fine-tune, v.v.

**Quy tắc bổ sung ý tưởng:** chỉ thêm chi tiết nằm trong 8 nhóm chức năng, không thêm nhóm mới. Ý tưởng mới ghi vào mục 5 cuối file này, chỉ đưa vào bài sau khi M1 đồng ý.

## 4. Task Sprint 2 của bạn

| Jira key | Summary | Đầu ra | Reviewer |
|---|---|---|---|
| AF-31 | Spec Kit training - M3 | Bằng chứng học Spec Kit | M1 |
| AF-36 | Write Vision Document - Stakeholder and User Descriptions | Vision Document, mục 3 | M2 |
| AF-40 | Draw Vision Document workflow diagrams (Mermaid) | 1–2 sơ đồ workflow trong mục 5 | M1 |
| AF-41 | Write Vision Document - Non-Functional Requirements | Vision Document, mục 6 | M1 |

Mở Jira xem từng task, ghi lại start và due date. Nếu chưa có due date thì hỏi M1.

## 5. Hướng dẫn từng task

### 5.1 AF-31: Spec Kit training

- Xem các video YouTube chính thức của Spec Kit (link do giảng viên gửi).
- Lưu bằng chứng vào `docs/management/evidence/speckit-training/`, ví dụ `speckit-training-phat.md`.
- **Đạt yêu cầu khi:** bằng chứng cho thấy đã xem hết video và có tóm tắt tự viết.

### 5.2 AF-36: Stakeholder and User Descriptions

- **File:** `docs/requirements/pa2/vision-document.md`, mục 3.
- Nội dung:
  - Stakeholder summary: ai bị ảnh hưởng bởi sản phẩm (client, builder, admin và các bên liên quan khác).
  - User summary: ba actor và đặc điểm của từng người.
  - User environment: họ dùng sản phẩm ở đâu, trên thiết bị nào.
  - Summary of key stakeholder needs: nhu cầu chính của từng nhóm.
  - Alternatives and competition: Project Hunter, Agent.ai, BotGigs (nếu có khảo sát). Tham chiếu app survey PA1, không tự bịa.
- Dùng ảnh và chú thích đã có trong app survey, đừng suy diễn.
- **Đạt yêu cầu khi:** mỗi nhu cầu đều có nguồn từ khảo sát, không có ý nào ngoài phạm vi.

### 5.3 AF-40: Workflow diagrams (Mermaid)

- **File:** `docs/requirements/pa2/vision-document.md`, mục 5, ngay sau phần mô tả feature.
- Vẽ **1 đến 2 sơ đồ workflow** bằng Mermaid. Gợi ý: luồng chính từ đăng yêu cầu, báo giá, escrow, cấu hình agent, chat thử, duyệt, đến giao agent.
- Mỗi sơ đồ có một dòng tiêu đề và một câu mô tả ngắn bên dưới.
- Kiểm tra sơ đồ hiển thị đúng trên preview trước khi mở PR.
- **Đạt yêu cầu khi:** sơ đồ đúng luồng trong Định hướng sản phẩm, render được trên GitHub.

### 5.4 AF-41: Non-Functional Requirements

- **File:** `docs/requirements/pa2/vision-document.md`, mục 6.
- Chia theo nhóm: chuẩn áp dụng, hiệu năng, bảo mật, nền tảng, các thuộc tính chất lượng khác.
- **Mọi yêu cầu phải có số đo.** Ví dụ: "trang tải dưới 2 giây", "hỗ trợ 100 người dùng đồng thời". Không viết "nhanh" hay "dễ dùng".
- Bảo mật: theo AGENTS.md mục 4 (không commit secret, outbound HTTP chỉ https, chặn địa chỉ nội bộ, có timeout và giới hạn kích thước phản hồi).
- **Đạt yêu cầu khi:** mọi yêu cầu có số đo hoặc tiêu chí kiểm tra được.

## 6. Đề xuất bổ sung

<!-- Ghi ý tưởng của bạn ở đây (nằm trong 8 nhóm chức năng). Chỉ đưa vào bài sau khi M1 đồng ý. -->

-

## 7. Quy trình làm một task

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

## 8. Checklist trước khi mở PR

- [ ] Task Jira đang ở In Progress, nhánh đúng tên `<type>/AF-<id>-...`.
- [ ] Commit có mã Jira.
- [ ] Mọi yêu cầu phi chức năng có số đo.
- [ ] Sơ đồ Mermaid render đúng trên preview.
- [ ] Đã điền `Performed by` và giữ nguyên `Reviewed by`.
- [ ] Đã gán M1 làm reviewer và kéo task sang In Review.

## 9. Hỏi ai khi vướng

- Hỏi trước trong **nhóm chat**.
- Vướng quá **1 ngày** thì báo M1, đừng chờ đến hạn.
- Về sản phẩm và Project Plan: hỏi M2.
- Về Jira hoặc không vào được project: báo M1 ngay.
