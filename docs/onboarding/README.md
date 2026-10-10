# Onboarding AgentForge

Chào mừng bạn đến với nhóm AgentForge. Thư mục này là hướng dẫn nội bộ để mỗi thành viên biết mình làm gì, làm thế nào và hỏi ai khi vướng.

> **Lưu ý:** Các file trong `docs/onboarding/` là tài liệu nội bộ, không nộp, nên viết bằng tiếng Việt và **không cần** dòng `Performed by / Reviewed by / Edited by`. Mọi tài liệu nộp bài vẫn viết bằng tiếng Anh và vẫn phải có dòng đó dưới mọi heading.

## Bắt đầu từ đâu

1. Đọc hết file này, đặc biệt mục **Định hướng sản phẩm**. Đây là nguồn chuẩn duy nhất về sản phẩm.
2. Đọc [AGENTS.md](../../AGENTS.md) và [CONTRIBUTING.md](../../CONTRIBUTING.md).
3. Mở file onboarding của bạn:

| Member | File |
|---|---|
| M2 - Dương Văn Phước | [m2-duong-van-phuoc.md](m2-duong-van-phuoc.md) |
| M3 - Nguyễn Thế Phát | [m3-nguyen-the-phat.md](m3-nguyen-the-phat.md) |
| M4 - Nguyễn Minh Quân | [m4-nguyen-minh-quan.md](m4-nguyen-minh-quan.md) |
| M5 - Bế Trọng Cường | [m5-be-trong-cuong.md](m5-be-trong-cuong.md) |

## Định hướng sản phẩm

AgentForge là sàn web kết nối người thuê cần AI agent với builder tạo agent.

**Luồng chính:** người thuê mô tả nhu cầu → AI tạo brief → builder báo giá → người thuê chọn builder và đặt cọc vào ví → builder cấu hình agent → người thuê chat thử, duyệt hoặc yêu cầu sửa → tiền chuyển cho builder → người thuê tải agent về tự chạy.

**Actor:** Client (người thuê), Builder, Admin.

### 8 nhóm chức năng

1. **Accounts & Profiles:** đăng ký, đăng nhập, chọn vai trò; hồ sơ builder (kỹ năng, dự án, điểm đánh giá); builder chờ admin duyệt.
2. **AI-assisted Request Posting:** client mô tả nhu cầu, AI hỏi lại 2–3 câu và sinh brief có cấu trúc; client chỉnh, đặt ngân sách, hạn chót, đăng.
3. **Proposals & Builder Selection:** builder lọc yêu cầu, gửi báo giá; client so sánh và chọn.
4. **Agent Configuration (no-code):** builder chọn template rồi cấu hình bằng form: instructions, sample answers, uploaded documents, human handoff rules, API actions (có chế độ mock response). Builder có thể chia agent thành nhiều skill, mỗi skill là một gói năng lực cho một loại việc (tên, "dùng khi nào", hướng dẫn riêng, tài liệu và action riêng), agent chỉ nạp skill khi câu hỏi liên quan. Builder lưu skill vào thư viện cá nhân để dùng lại ở dự án sau. Toàn bộ cấu hình lưu thành JSON, mỗi lần nộp là một phiên bản.
5. **Test Chat & Approval:** client chat thử phiên bản mới nhất (giới hạn số tin nhắn), duyệt hoặc yêu cầu sửa (tối đa 2 lần); khung ghi chú trao đổi trong dự án thay cho chat realtime.
6. **Wallet & Escrow (simulated):** ví ảo, nạp tiền demo, giữ tiền khi chọn builder, duyệt thì chuyển 90% cho builder và 10% phí sàn, hủy trước khi nộp thì hoàn tiền, lịch sử giao dịch.
7. **Delivery & Reviews:** tải agent đã duyệt dưới dạng zip (`agent.json`, `knowledge/`, `run_agent.py`, `requirements.txt`, `.env.example`, `README.md`), khách dùng API key của chính họ; hai bên chấm sao và nhận xét.
8. **Administration:** duyệt/khóa builder, quản lý template, xử lý báo cáo vi phạm và quyết định tiền đang giữ, xem giao dịch.

### 2 tính năng AI

- **AI brief generation:** biến mô tả lộn xộn của client thành brief rõ ràng (mục tiêu, tài liệu cần có, câu hỏi mẫu, phạm vi).
- **Knowledge-grounded test chat (RAG):** agent chọn skill phù hợp với câu hỏi, tìm trong tài liệu client upload rồi mới trả lời, có thể gọi handoff và API actions.

### Ngoài phạm vi

KHÔNG được đưa vào bài: host/chạy agent trên nền tảng, cổng thanh toán thật, plugin code tự viết của builder, chat realtime, xuất source code, cửa hàng agent làm sẵn, fine-tune mô hình.

### App khảo sát

- **Project Hunter:** sàn thuê làm AI agent, có escrow.
- **Agent.ai:** công cụ dựng agent không cần code.
- **Dự phòng** nếu không vào được Project Hunter: **BotGigs** (phải báo M1 trước khi đổi).

## Quy tắc bổ sung ý tưởng

Mọi người được khuyến khích đề xuất thêm để sản phẩm tốt hơn, miễn là bám định hướng ở trên.

- **Ưu tiên dùng đúng những gì đã liệt kê.** Đây là phạm vi trưởng nhóm đã chốt.
- **Được đề xuất thêm chi tiết nằm trong 8 nhóm chức năng** (ví dụ thêm bộ lọc, thêm trường hồ sơ) nếu nó làm sản phẩm tốt hơn mà không làm phình phạm vi.
- **Không thêm nhóm chức năng mới**, và không đưa bất cứ thứ gì trong danh sách "Ngoài phạm vi".
- **Ghi đề xuất ở mục "Đề xuất bổ sung"** cuối file onboarding của bạn, hoặc nhắn M1. Chỉ đưa vào bài chính thức sau khi M1 đồng ý.
- **Khi dùng AI**, nếu AI gợi ý thêm tính năng thì để ở mục "Suggestions (not applied)", không tự chèn vào nội dung chính.

## Thành viên

| Member | Name | Role | Tech area | Backup |
|---|---|---|---|---|
| M1 | Nguyễn Văn Toàn | Team Lead / Scrum Master | Architecture, DevOps | M4 |
| M2 | Dương Văn Phước | Product / Requirements | Backend (marketplace) | M5 |
| M3 | Nguyễn Thế Phát | UI/UX | Frontend | M2 |
| M4 | Nguyễn Minh Quân | AI / Technical | AI, agent runtime | M1 |
| M5 | Bế Trọng Cường | Documentation / QA | Testing | M3 |

Mọi người đều làm full-stack. Vai trò chỉ để xác định ai dẫn dắt mảng nào.

## Sprint 1 và lịch họp

**Sprint 1 - PA1:** 10/10/2026 – 17/10/2026.

Họp online cũng được, nhưng nhớ **chụp màn hình cuộc họp** để làm minh chứng.

| Ngày | Buổi họp |
|---|---|
| T7 10/10 | Sprint 1 Planning |
| T2 12/10 | Scrum 1 |
| T5 15/10 | Scrum 2 |
| T6 16/10 | Sprint 1 Review, sau đó Sprint 2 Planning |

## Quy trình làm một task

Chi tiết xem ở [CONTRIBUTING.md](../../CONTRIBUTING.md). Tóm tắt:

1. Kéo task Jira sang **In Progress**.
2. Tạo nhánh `<type>/AF-<id>-<mô-tả>`, ví dụ `docs/AF-12-app-survey`.
3. Làm task.
4. Commit có mã Jira, ví dụ `docs: add Project Hunter screenshots (AF-12)`.
5. Mở PR, **gán M1 làm reviewer**, kéo task sang **In Review**.
6. M5 proofread, M1 review.
7. Sửa theo góp ý, rồi comment lại trong PR để M1 biết.
8. M1 merge, bạn kéo task sang **Done**.

Một vài quy tắc quan trọng:

- **Không làm việc khi chưa có task trên Jira.**
- Mã Jira (`AF-xx`) do Jira tự đánh. Mỗi người tự xem trên Jira và điền vào bảng task trong file onboarding của mình.
- **Hạn mở PR chậm nhất là một ngày trước hạn của task**, để M1 kịp review. Task bắt đầu và kết thúc trong cùng một ngày thì mở PR ngay trong ngày đó.

## Review và merge

- **M1 - Nguyễn Văn Toàn review và merge tất cả PR.** Mọi PR phải gán M1 làm reviewer.
- Dòng dưới mọi heading của tài liệu nộp bài luôn điền sẵn tên reviewer:

  ```markdown
  > Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _
  ```

  Người viết chỉ điền `Performed by` và `Edited by`. Không đổi tên ở `Reviewed by`.
- **M5 là người proofread:** soát tiếng Anh, định dạng, ảnh, Mermaid và việc bám định hướng sản phẩm, góp ý bằng comment trong PR. M5 không phải người duyệt và không tự sửa nội dung của người khác.
- Sửa theo góp ý xong thì comment lại trong PR để M1 biết mà duyệt tiếp.

## Task chung: đăng ký tài khoản AI coding

Đây là task của tất cả mọi người.

1. Đăng ký **GitHub Student Developer Pack** bằng email trường `@clc.fitus.edu.vn`.
2. Kích hoạt **GitHub Copilot**.
3. Chụp ảnh thấy **username** và **gói sinh viên đang hoạt động**. Che thông tin nhạy cảm (email cá nhân, số điện thoại, mã sinh viên nếu không cần...).
4. Lưu ảnh tại `docs/management/evidence/ai-accounts/ai-account-<ten-khong-dau>.png`, ví dụ `ai-account-nguyen-van-toan.png`. Ảnh PNG, dưới 1 MB.

## Hỏi ai khi vướng

- Hỏi trước trong **nhóm chat**.
- Hỏi về mảng chuyên môn thì hỏi người dẫn dắt mảng đó (xem bảng thành viên).
- **Vướng quá 1 ngày thì báo M1.** Đừng ngồi chờ đến hạn mới báo.
