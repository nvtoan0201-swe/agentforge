# Onboarding AgentForge

Thư mục này là hướng dẫn nội bộ để mỗi thành viên biết mình làm gì trong từng sprint, làm thế nào và hỏi ai khi vướng.

> **Lưu ý:** Các file trong `docs/onboarding/` là tài liệu nội bộ, không nộp, nên viết bằng tiếng Việt và **không cần** dòng `Performed by / Reviewed by / Edited by`. Mọi tài liệu nộp bài vẫn viết bằng tiếng Anh và vẫn phải có dòng đó dưới mọi heading.

## Bắt đầu từ đâu

1. Đọc hết file này, đặc biệt mục **Định hướng sản phẩm**. Đây là nguồn chuẩn duy nhất về sản phẩm.
2. Đọc [AGENTS.md](../../AGENTS.md) và [CONTRIBUTING.md](../../CONTRIBUTING.md).
3. Trước khi code (PA3 trở đi): đọc bộ thiết kế [docs/analysis-and-design/](../analysis-and-design/README.md) theo thứ tự trong README của thư mục đó, rồi đọc [spec-kit.md](spec-kit.md). Lý do cần từng tài liệu xem ở [design-before-code.md](design-before-code.md).
4. Mở hướng dẫn của sprint hiện tại (bảng bên dưới) và tìm file của bạn.

## Hướng dẫn theo sprint

| Sprint | Thời gian | Hướng dẫn |
|---|---|---|
| Sprint 2 - PA2 | 17/10/2026 – 20/10/2026 | [M2 - Dương Văn Phước](pa2-m2-duong-van-phuoc.md), [M3 - Nguyễn Thế Phát](pa2-m3-nguyen-the-phat.md), [M4 - Nguyễn Minh Quân](pa2-m4-nguyen-minh-quan.md), [M5 - Bế Trọng Cường](pa2-m5-be-trong-cuong.md) |
| Sprint 3 - PA3 | 08/11/2026 – 11/11/2026 | **[Quy ước chung](pa3-common.md)** (đọc trước), [M1 - Nguyễn Văn Toàn](pa3-m1-nguyen-van-toan.md), [M2 - Dương Văn Phước](pa3-m2-duong-van-phuoc.md), [M3 - Nguyễn Thế Phát](pa3-m3-nguyen-the-phat.md), [M4 - Nguyễn Minh Quân](pa3-m4-nguyen-minh-quan.md), [M5 - Bế Trọng Cường](pa3-m5-be-trong-cuong.md) |
| Sprint 4 - PA4 | 24/11/2026 – 26/11/2026 | **[Quy ước chung](pa4-common.md)** (đọc trước), [M1 - Nguyễn Văn Toàn](pa4-m1-nguyen-van-toan.md), [M2 - Dương Văn Phước](pa4-m2-duong-van-phuoc.md), [M3 - Nguyễn Thế Phát](pa4-m3-nguyen-the-phat.md), [M4 - Nguyễn Minh Quân](pa4-m4-nguyen-minh-quan.md), [M5 - Bế Trọng Cường](pa4-m5-be-trong-cuong.md) |
| Sprint 5 - PA5 | 14/12/2026 – 19/12/2026 | **[Quy ước chung](pa5-common.md)** (đọc trước), [M1 - Nguyễn Văn Toàn](pa5-m1-nguyen-van-toan.md), [M2 - Dương Văn Phước](pa5-m2-duong-van-phuoc.md), [M3 - Nguyễn Thế Phát](pa5-m3-nguyen-the-phat.md), [M4 - Nguyễn Minh Quân](pa5-m4-nguyen-minh-quan.md), [M5 - Bế Trọng Cường](pa5-m5-be-trong-cuong.md) |

Mỗi file sprint liệt kê task Jira của từng người, cách đặt tên nhánh, các bước mở PR và checklist. Sprint mới sẽ có file mới theo cùng cách đặt tên.

## Thành viên

| Member | Name | Role | Tech area | Backup |
|---|---|---|---|---|
| M1 | Nguyễn Văn Toàn | Team Lead / Scrum Master | Architecture, DevOps | M4 |
| M2 | Dương Văn Phước | Product / Requirements | Backend (marketplace) | M5 |
| M3 | Nguyễn Thế Phát | UI/UX | Frontend | M2 |
| M4 | Nguyễn Minh Quân | AI / Technical | AI, agent runtime | M1 |
| M5 | Bế Trọng Cường | Documentation / QA | Testing | M3 |

Mọi người đều làm full-stack. Vai trò chỉ để xác định ai dẫn dắt mảng nào.

## Định hướng sản phẩm

AgentForge là sàn web kết nối người thuê cần AI agent với builder tạo agent.

**Luồng chính:** người thuê mô tả nhu cầu → AI tạo brief → builder báo giá → người thuê chọn builder và đặt cọc vào ví → builder cấu hình agent → người thuê chat thử, duyệt hoặc yêu cầu sửa → tiền chuyển cho builder → agent chạy luôn trên nền tảng, người thuê gửi link chat hoặc dán widget vào website cho khách của họ dùng (tùy chọn: tải agent về tự chạy).

**Actor:** Client (người thuê), Builder, Admin.

### 8 nhóm chức năng

1. **Accounts & Profiles:** đăng ký, đăng nhập, chọn vai trò; hồ sơ builder (kỹ năng, dự án, điểm đánh giá); builder chờ admin duyệt.
2. **AI-assisted Request Posting:** client mô tả nhu cầu, AI hỏi lại 2–3 câu và sinh brief có cấu trúc; client chỉnh, đặt ngân sách, hạn chót, đăng.
3. **Proposals & Builder Selection:** builder lọc yêu cầu, gửi báo giá; client so sánh và chọn.
4. **Agent Configuration (no-code):** builder chọn template rồi cấu hình bằng form: instructions, sample answers, uploaded documents, human handoff rules, API actions (có chế độ mock response). Builder có thể chia agent thành nhiều skill, mỗi skill là một gói năng lực cho một loại việc (tên, "dùng khi nào", hướng dẫn riêng, tài liệu và action riêng), agent chỉ nạp skill khi câu hỏi liên quan. Builder lưu skill vào thư viện cá nhân để dùng lại ở dự án sau. Toàn bộ cấu hình lưu thành JSON, mỗi lần nộp là một phiên bản. Template do admin soạn, không do AI sinh. Trước khi nộp, builder có thể chat preview với bản draft bằng **API key riêng của builder** (provider tương thích OpenAI như OpenAI, Gemini, Claude, OpenRouter), key được mã hóa và không bao giờ trả về (ADR-011).
5. **Test Chat & Approval:** client chat thử phiên bản mới nhất (giới hạn số tin nhắn), duyệt hoặc yêu cầu sửa (tối đa 2 lần); khung ghi chú trao đổi trong dự án thay cho chat realtime.
6. **Wallet & Escrow (simulated):** ví ảo, nạp tiền demo, giữ tiền khi chọn builder, duyệt thì chuyển 90% cho builder và 10% phí sàn, hủy trước khi nộp thì hoàn tiền, lịch sử giao dịch.
7. **Delivery & Reviews:** agent đã duyệt được host trên nền tảng; người thuê chia sẻ bằng link chat công khai hoặc dán 1 dòng `<script>` widget vào website, không cần code; mỗi câu trả lời trừ tiền ảo trong ví người thuê; người thuê tạm dừng, đặt giới hạn tin nhắn/ngày, xem lượt dùng và hội thoại của khách. Tùy chọn tải zip (`agent.json`, `knowledge/`, `run_agent.py`, `requirements.txt`, `.env.example`, `README.md`) để tự chạy bằng API key của chính họ; hai bên chấm sao và nhận xét.
8. **Administration:** duyệt/khóa builder, quản lý template, xử lý báo cáo vi phạm và quyết định tiền đang giữ, xem giao dịch.

### 2 tính năng AI

- **AI brief generation:** biến mô tả lộn xộn của client thành brief rõ ràng (mục tiêu, tài liệu cần có, câu hỏi mẫu, phạm vi).
- **Knowledge-grounded test chat (RAG):** agent chọn skill phù hợp với câu hỏi, tìm trong tài liệu client upload rồi mới trả lời, có thể gọi handoff và API actions.

### AI và chi phí

- Hệ thống không tự chạy model. Mọi lời gọi đi qua AI gateway `shared/ai` theo chuẩn OpenAI-compatible: key của sàn dùng DeepSeek V4.1 Flash qua OpenCode Go; embedding chạy local bằng fastembed.
- Ai trả tiền AI: sàn trả cho tạo brief và test chat của client (bù bằng phí 10%); builder trả cho preview (key riêng); client trả cho agent được host (trừ ví theo từng câu trả lời) và cho gói tự chạy (key riêng).
- Giới hạn trên key của sàn: tối đa 800 token output mỗi lần gọi, 8 đoạn tài liệu mỗi câu trả lời, 20 lần gọi AI/phút/user, 50 tin/phiên test chat, giới hạn theo ngày của từng agent và của cả sàn. Chi tiết: `architecture.md` mục 5.3.

### Ngoài phạm vi

KHÔNG được đưa vào bài: cổng thanh toán thật, plugin code tự viết của builder, chat realtime, xuất source code, cửa hàng agent làm sẵn, fine-tune mô hình.

### App khảo sát

- **Project Hunter:** sàn thuê làm AI agent, có escrow.
- **Agent.ai:** công cụ dựng agent không cần code.
- **Dự phòng** nếu không vào được Project Hunter: **BotGigs** (phải báo M1 trước khi đổi).

## Quy tắc bổ sung ý tưởng

Mọi người được khuyến khích đề xuất thêm để sản phẩm tốt hơn, miễn là bám định hướng ở trên.

- **Ưu tiên dùng đúng những gì đã liệt kê.** Đây là phạm vi trưởng nhóm đã chốt.
- **Được đề xuất thêm chi tiết nằm trong 8 nhóm chức năng** (ví dụ thêm bộ lọc, thêm trường hồ sơ) nếu nó làm sản phẩm tốt hơn mà không làm phình phạm vi.
- **Không thêm nhóm chức năng mới**, và không đưa bất cứ thứ gì trong danh sách "Ngoài phạm vi".
- **Ghi đề xuất ở mục "Đề xuất bổ sung"** cuối file hướng dẫn sprint của bạn, hoặc nhắn M1. Chỉ đưa vào bài chính thức sau khi M1 đồng ý.
- **Khi dùng AI**, nếu AI gợi ý thêm tính năng thì để ở mục "Suggestions (not applied)", không tự chèn vào nội dung chính.

## Quy trình làm một task

Chi tiết xem ở [CONTRIBUTING.md](../../CONTRIBUTING.md). Tóm tắt:

1. Kiểm tra task Jira đang ở **To Do**. Không làm việc khi chưa có task trên Jira.
2. Tạo nhánh `<type>/AF-<id>-<mô-tả>`, ví dụ `docs/AF-37-product-overview`.
3. Làm task và commit có mã Jira, ví dụ `docs: write product overview (AF-37)`.
4. Mở PR vào `main`, **gán M1 làm reviewer**, kéo task sang **In Review**. Mở PR chậm nhất một ngày trước hạn của task.
5. M5 proofread bằng comment, M1 review và merge.
6. Sửa theo góp ý, rồi comment lại trong PR để M1 biết.
7. Khi M1 merge, kéo task sang **Done**.

## Review và merge

- **M1 - Nguyễn Văn Toàn merge mọi PR.** PR của task khác thì gán M1 làm reviewer. PR của task M1 thì gán M2 (Dương Văn Phước) làm reviewer.
- Dòng dưới mọi heading của tài liệu nộp bài luôn điền sẵn tên reviewer:

  ```markdown
  > Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _
  ```

  Người viết chỉ điền `Performed by` và `Edited by`. Không đổi tên ở `Reviewed by`.
- **M5 là người proofread:** soát tiếng Anh, định dạng, ảnh, Mermaid và việc bám định hướng sản phẩm, góp ý bằng comment trong PR. M5 không phải người duyệt và không tự sửa nội dung của người khác.

## Việc chung: đăng ký tài khoản AI coding

Đây là việc của tất cả mọi người, làm một lần.

1. Đăng ký **GitHub Student Developer Pack** bằng email trường `@clc.fitus.edu.vn`.
2. Kích hoạt **GitHub Copilot**.
3. Chụp ảnh thấy **username** và **gói sinh viên đang hoạt động**. Che thông tin nhạy cảm (email cá nhân, số điện thoại, mã sinh viên nếu không cần).
4. Lưu ảnh tại `docs/management/evidence/ai-accounts/ai-account-<ten-khong-dau>.png`, ví dụ `ai-account-nguyen-van-toan.png`. PNG, dưới 1 MB.

## Hỏi ai khi vướng

- Hỏi trước trong **nhóm chat**.
- Hỏi về mảng chuyên môn thì hỏi người dẫn dắt mảng đó (xem bảng thành viên).
- **Vướng quá 1 ngày thì báo M1.** Đừng ngồi chờ đến hạn mới báo.
