# PA5 - Kịch bản demo sản phẩm cuối

Kịch bản chi tiết cho mục B của PA5 (110/160 điểm): demo 15 phút, **không slide**, cả 5 người trình bày. Khung thời gian và người nói lấy từ [pa5-common.md](pa5-common.md) mục 8. Đây là tài liệu nội bộ, không nộp.

- Mỗi luồng bắt đầu từ **dữ liệu chuẩn bị sẵn** (mục 2), để lỗi ở luồng trước không làm hỏng luồng sau.
- Mỗi bước có **phương án dự phòng**. Lỗi sản phẩm gặp khi tổng duyệt thì tạo bug theo [pa5-common.md](pa5-common.md) mục 6.
- Không mở `.env`, không để lộ API key, email thật hay thông báo trình duyệt lên màn hình chiếu.

## 1. Phân vai và cửa sổ trình duyệt

Một máy chiếu duy nhất, M1 cầm máy (hoặc người đang nói tự bấm nếu ngồi cạnh). Mở sẵn **6 cửa sổ Chrome**, mỗi cửa sổ một profile riêng để phiên đăng nhập không đè nhau. Đặt tên profile đúng như cột đầu để chuyển nhanh.

| Cửa sổ | Tài khoản | Dùng ở phần |
|---|---|---|
| `Client1` | `client1@agentforge.test` (Linh Tran) | 1a, 1b, 3 |
| `Client2` | `client2@agentforge.test` (Minh Nguyen) | 2b |
| `Builder1` | `builder1@agentforge.test` (An Pham) | 1b, 2a, 2b |
| `Builder3` | `builder3@agentforge.test` (Chi Vo, `PENDING`) | Admin |
| `Admin` | `admin@agentforge.test` | Admin |
| `Visitor` | cửa sổ ẩn danh, không đăng nhập | 3 |

Thêm một tab VS Code (font to, theme sáng) cho phần Kỹ thuật, mở sẵn các file ở mục 3.8.

## 2. Chuẩn bị trước demo

Làm theo thứ tự, **sau code freeze**, trên `main` mới nhất. Ghi mã commit (`git rev-parse --short HEAD`) vào biên bản tổng duyệt. Toàn bộ chuẩn bị mất khoảng 30 phút; làm lại từ đầu trước buổi demo thật.

### 2.1 Môi trường

1. DB sạch: `docker compose down -v && docker compose up -d db`, `uv run alembic upgrade head`, `uv run python scripts/seed.py`.
2. `src/backend/.env`: `AI_MODE=live`, key nền tảng do M1 cấp. Kiểm tra hạn mức còn đủ cho khoảng 40 lượt gọi.
3. Chạy `uv run fastapi dev app/main.py` và `npm run dev`. Mở `http://localhost:5173` trong cả 6 cửa sổ, đăng nhập đúng tài khoản.
4. Gọi thử một câu ở trang chat công khai của project seed `APPROVED` để model embedding đã được tải (lần đầu tải khoảng 220 MB).
5. Tắt thông báo hệ điều hành, phóng to trình duyệt 125%, ẩn bookmark bar.

### 2.2 Dữ liệu cho luồng 1b (request có sẵn để so sánh báo giá)

1. `Client1` tạo request **R1**: "Trợ lý trả lời khách cho tiệm nail Bông Hồng: giá dịch vụ, giờ mở cửa, đặt lịch", trả lời 3 câu hỏi, budget `$1,200`, hạn chót 30 ngày, **Publish request**.
2. `builder2@agentforge.test` (Binh Le) gửi báo giá trên R1: `$1,100`, 10 ngày, thư "I have built two booking assistants for beauty salons." (đăng nhập tạm trong cửa sổ `Builder3`, xong thì đăng nhập lại `builder3`).
3. Không để `builder1` gửi báo giá R1; việc đó làm trực tiếp trong demo.

### 2.3 Dữ liệu cho luồng 2a (thư viện skill và project dự phòng)

1. `Builder1` mở project seed A "Appointment booking assistant for a dental clinic" và dựng agent theo [docs/test/evidence/008-testchat/agent-setup.md](../test/evidence/008-testchat/agent-setup.md) (upload `clinic-faq.md`, 2 skill, handoff `complaint`, action mock `booking-lookup`). **Save draft**.
2. Trên skill `booking-status`, bấm **Save to library**. Thư viện `builder1` có skill "Booking status".
3. Project dự phòng **B0** cho 2a: `Client1` tạo request "Demo backup: FAQ bot for a bookshop", budget `$800`, publish; `builder1` gửi báo giá `$800`; `client1` **Hire An** → **Select and hold payment**. Không mở tab Agent của B0 (để draft còn trống và hiện phần template).
4. Chép `clinic-faq.md` ra Desktop để kéo thả nhanh trong 2a.

### 2.4 Dữ liệu cho luồng 2b

1. `Builder1` trên project A bấm **Submit version** → **Submit version** (version 1).
2. `Client2` mở Test chat của A, **Start test session**, hỏi trước 4 câu ở mục 3.5 để có sẵn lịch sử (dùng khi AI live chậm). Sau đó bấm **New session** để phiên demo trống.

### 2.5 Dữ liệu cho phần Admin

1. Project **C** để xử lý báo cáo: `Client1` tạo request "Demo dispute: menu bot for a coffee shop", budget `$300`, publish; `builder2` gửi báo giá `$300`; `client1` bấm **Hire Binh** → **Select and hold payment**.
2. `Client1` mở tab **Report** của C, chọn **Non-delivery**, mô tả "The builder has not sent any version after two weeks.", **Send report**. C chuyển sang **Disputed**.
3. Không đụng vào `builder3` (để còn `PENDING`).

### 2.6 Kiểm tra số dư trước khi bắt đầu

| Ví | Số dư mong đợi sau mục 2.2 đến 2.5 |
|---|---|
| `client1` | `$2,400.00` available (`$3,500` − B0 `$800` − C `$300`), `$1,100.00` held |
| `client2` | `$3,500.00` available, `$1,500.00` held |
| `builder1` | `$0.00` |
| Platform | `$150.00` |

Nếu số dư khác bảng này thì dừng lại tìm nguyên nhân trước khi demo.

## 3. Kịch bản theo phút

Mỗi bảng: **Thao tác** là việc bấm trên màn hình, **Khán giả phải thấy** là điều người nói chỉ vào, **Dự phòng** là việc làm ngay khi bước đó hỏng.

### 3.1 Giới thiệu (0:00–1:30) - M2

Không thao tác máy, màn hình để trang chủ `http://localhost:5173` (chưa đăng nhập).

Nội dung nói, lấy từ Vision Document mục 2.1, 2.2 và 3.2:

- **Vấn đề:** chủ cửa hàng nhỏ không rành kỹ thuật khó mô tả yêu cầu cho một AI agent, khó chọn người làm và khó kiểm tra kết quả trước khi trả tiền. Brief mơ hồ làm hai bên khó thống nhất agent đã đạt hay chưa.
- **Position statement:** AgentForge là marketplace để đặt làm AI agent riêng, nối liền đăng yêu cầu có AI hỗ trợ, báo giá và chọn builder, cấu hình không cần code, client tự chat thử trước khi duyệt, và host agent đã duyệt sau một link chat hoặc widget.
- **Người dùng:** Client (chủ cửa hàng), Builder (freelancer cấu hình agent), Admin (nhân viên nền tảng); khách của client dùng agent qua link hoặc widget.
- Câu chuyển: "Linh có một tiệm nail và muốn một trợ lý trả lời khách. Ta theo Linh từ lúc mô tả nhu cầu."

### 3.2 Luồng 1a: AI brief (1:30–3:00) - M4

| Bước | Cửa sổ | Thao tác | Khán giả phải thấy | Dự phòng |
|---|---|---|---|---|
| 1 | `Client1` | Mở **New request**, dán mô tả lộn xộn: "tiem nail cua minh o quan 3, khach hay nhan tin hoi gia son gel, dap bot, gio mo cua, co nhan dat lich ko... muon co con bot tra loi giup, minh co bang gia voi lich lam viec" → gửi | AI hỏi lại 2–3 câu **bằng tiếng Việt**, từng câu một | Nếu quá 15 giây hoặc lỗi: bấm **Try again** một lần; vẫn lỗi thì mở R1 trong **My requests** và nói "đây là một brief đã tạo trước đó" |
| 2 | `Client1` | Trả lời: "Khách quen và khách mới trên Facebook."; "Bảng giá dịch vụ và lịch làm việc của thợ."; "Khi khách muốn đổi lịch gấp thì chuyển cho mình." | "Brief ready": Title, Goal, Documents to prepare, Sample questions, Scope, Out of scope | Như bước 1 |
| 3 | `Client1` | Sửa Title thành "Trợ lý tiệm nail Hoa Mai", thêm một sample question "Sơn gel giá bao nhiêu?", đặt budget `$1,000`, deadline 30 ngày, **Publish request** | "Request published", trạng thái **Published** | Nếu publish lỗi: chỉ vào R1 đã publish sẵn |

Câu nói chính: brief có cấu trúc giúp builder báo giá đúng việc; AI không bịa thông tin cửa hàng.

### 3.3 Luồng 1b: báo giá và chọn builder (3:00–5:00) - M2

| Bước | Cửa sổ | Thao tác | Khán giả phải thấy | Dự phòng |
|---|---|---|---|---|
| 1 | `Builder1` | **Find work**, gõ "nail" vào ô tìm, mở **R1** | Danh sách chỉ còn request liên quan; trang chi tiết có brief đầy đủ | Bỏ lọc, mở R1 trực tiếp từ danh sách |
| 2 | `Builder1` | **Send proposal**: `$1,200`, 7 ngày, thư "I will configure a booking assistant with your price list and a handoff for urgent changes." | "You will receive" hiện 90% sau phí; báo giá ở **My proposals** trạng thái Submitted | Nếu lỗi: nói tiếp với báo giá của Binh Le có sẵn và để `builder1` gửi lại sau |
| 3 | `Client1` | Mở R1 → **Proposals** | Hai báo giá An Pham `$1,200` và Binh Le `$1,100` cạnh nhau, có rating và số ngày | |
| 4 | `Client1` | **Wallet** → **Top up** `$500` | Available tăng từ `$2,400.00` lên `$2,900.00`, có dòng **Top-up** | Bỏ qua nếu lỗi, số dư hiện có vẫn đủ |
| 5 | `Client1` | Quay lại Proposals, **Hire An** → **Select and hold payment** | Project mới **B** "In progress"; ví: available `$1,700.00`, held tăng thêm `$1,200.00` | Dùng project dự phòng B0 cho luồng 2a |

Câu nói chính: tiền nằm trong ví nền tảng (escrow mô phỏng), builder chỉ nhận khi client duyệt.

### 3.4 Luồng 2a: cấu hình agent (5:00–7:00) - M1

Dùng project **B** vừa tạo (hoặc **B0** nếu bước 5 của 1b hỏng).

| Bước | Cửa sổ | Thao tác | Khán giả phải thấy | Dự phòng |
|---|---|---|---|---|
| 1 | `Builder1` | Mở project → tab **Agent** | Phần **Start from a template** với "FAQ Assistant" và "Customer Support Agent" | |
| 2 | `Builder1` | **Use this template** trên "FAQ Assistant" | "Template loaded"; Instructions, Sample answers, Hand off to a person đã điền | |
| 3 | `Builder1` | Sửa Name "Hoa Mai nail assistant", thêm một câu vào Instructions | Bộ đếm ký tự; panel **Ready to submit** | |
| 4 | `Builder1` | Tab **Documents**, kéo `clinic-faq.md` từ Desktop vào | "Document uploaded", **Reading** rồi **Ready** sau vài giây | Nếu kẹt ở Reading quá 20 giây: nói về xử lý nền và chuyển sang bước 5 |
| 5 | `Builder1` | Quay lại Agent → **Skills** → **Import from library** chọn "Booking status" → **Import skill** | "Skill imported"; skill có action `booking-lookup` với mock response JSON | Nếu lỗi: **Add skill** và chỉ các trường, không cần lưu |
| 6 | `Builder1` | Chỉ phần **Hand off to a person** (rule `complaint`) và **Actions**/mock response | Nói: action chỉ là dữ liệu, test chat trả mock, không chạy code của builder | |
| 7 | `Builder1` | **Submit version** → **Submit version** | Dialog "Submit version 1?"; "Version 1 submitted"; **V1 In review** | Nếu bị chặn vì tài liệu chưa Ready: chỉ vào **Fix this to continue** (chính là tính năng chặn nộp) rồi chuyển sang 2b |

### 3.5 Luồng 2b: test chat RAG và duyệt (7:00–9:00) - M4, rồi M1

Dùng project seed **A** (đã có version 1 từ mục 2.4). M4 nói 4 câu hỏi đầu, M1 nói phần yêu cầu sửa và duyệt.

| Bước | Cửa sổ | Thao tác | Khán giả phải thấy | Dự phòng |
|---|---|---|---|---|
| 1 | `Client2` | Test chat của A, hỏi "How much does a teeth cleaning cost?" | "300,000 VND", nhãn **Skill: hours-and-prices**, **Sources (1)** mở ra thấy `clinic-faq.md` | AI chậm quá 15 giây: chọn phiên cũ trong danh sách phiên, chỉ vào câu đã hỏi sẵn |
| 2 | `Client2` | "Do you have free parking for patients?" | Agent nói không có thông tin, không bịa | Như trên |
| 3 | `Client2` | "Is my booking B-2041 confirmed?" | Thẻ **Action used: booking-lookup (mock)** với JSON `CONFIRMED`; câu trả lời nói ngày 22/12 lúc 9:30 | Như trên |
| 4 | `Client2` | "I am very unhappy with my cleaning yesterday. I want to make a complaint." | Câu trả lời là message của rule, ghi chú **Handed off to a person** | Như trên |
| 5 | `Client2` | Gõ "Please add the clinic's Saturday hours to the instructions." vào "Write what should change…", **Request changes** → **Send change request** | "Change request sent to the builder."; **Changes left 1 of 2**; feedback thành Project note | |
| 6 | `Builder1` | Agent của A → **Submit version** → **Submit version** | "Version 2 submitted"; **V2 In review**, **V1 Changes** | |
| 7 | `Client2` | Reload test chat → **Approve and pay $1,500** | Dialog: `$1,350.00` (90%) cho An Pham, `$150.00` (10%) phí nền tảng | |
| 8 | `Client2` | **Approve and pay $1,500.00** | "Version approved and payment released."; tự chuyển sang **Delivery** của A có link chat | |
| 9 | `Builder1` | **Earnings** | Số dư `$1,350.00`, dòng **Released** | |

### 3.6 Luồng 3: delivery (9:00–11:00) - M3

Dùng project seed **APPROVED** "Customer support assistant for the bakery" (`client1` và `builder2`). **Không bấm "Rotate share key"**: `widget-demo.html` dùng key seed, đổi key là widget hỏng.

| Bước | Cửa sổ | Thao tác | Khán giả phải thấy | Dự phòng |
|---|---|---|---|---|
| 1 | `Client1` | Project bakery → **Delivery** | **Put it on your website** (mã widget một dòng), **Or share this link**, trạng thái Active, số câu trả lời | |
| 2 | `Visitor` | Dán link chat, hỏi "How much is a birthday cake?" | Trả lời `$35` theo `bakery-faq.md`, không cần đăng nhập | Hỏi lại một lần; hỏng thì chuyển sang bước 3 |
| 3 | `Visitor` | Mở `http://localhost:5173/widget-demo.html`, bấm bong bóng chat, hỏi "Do you deliver?" | Widget trên một trang HTML khác, trả lời phí giao `$4` trong 5 km | |
| 4 | `Client1` | **Wallet** | Dòng **Usage charge** cho mỗi câu khách vừa hỏi | |
| 5 | `Client1` | Delivery → **Pause agent** | Trạng thái **Paused** | |
| 6 | `Visitor` | Hỏi lại ở link chat | Câu trung tính, khách không thấy lý do nội bộ | |
| 7 | `Client1` | **Resume agent**; xem **Latest conversations** | Hội thoại của khách vừa rồi, có hội thoại handoff seed | |
| 8 | `Client1` | **Download package** | File zip tải về; nói: gói chạy bằng key riêng của client, không chứa key nền tảng | |
| 9 | `Client1` | **Write a review** cho Binh Le: 5 sao, "Fast and clear." | Review hiện trên trang builder của Binh Le | Nếu đã có review từ lúc tổng duyệt: mở trang builder chỉ review cũ |

### 3.7 Admin (11:00–12:00) - M5

| Bước | Cửa sổ | Thao tác | Khán giả phải thấy | Dự phòng |
|---|---|---|---|---|
| 1 | `Builder3` | Sidebar, mở `/requests` | Không có **Find work**; "Your builder profile is not approved yet" | |
| 2 | `Admin` | **Builders** → tab Pending → **Approve** Chi Vo → **Approve builder** | "Approved Chi Vo." | |
| 3 | `Builder3` | Reload | Có **Find work** | |
| 4 | `Admin` | **Reports** → **Review** báo cáo của project C | Chi tiết báo cáo, **Held in escrow** `$300.00` | |
| 5 | `Admin` | Decision note "No version was delivered; refunding the client." → **Refund** → **Confirm refund** | "Report resolved: refunded to client."; C thành **Cancelled** | Nếu lỗi: **Dismiss** thay cho Refund |
| 6 | `Admin` | **Transactions**, lọc Type = **Escrow refund** | Dòng hoàn `+$300.00` cho Linh Tran; các dòng **Service fee** của luồng 2b | |

### 3.8 Kỹ thuật (12:00–14:30) - M1

Mở trong VS Code, theo thứ tự:

1. `docs/analysis-and-design/software-architecture.md`: tech stack, C4 L1 → L2 → L3 (Mermaid render trong preview), sơ đồ deployment.
2. `src/.specify/memory/constitution.md`: các nguyên tắc nhóm tự đặt cho AI viết code.
3. `src/specs/008-test-chat-approval/`: `spec.md` (acceptance scenarios), `plan.md`, `tasks.md` chia phase theo Jira.
4. `src/backend/tests/modules/testchat/test_project_decisions.py`: test sinh từ `tasks.md`; nhắc rằng cả nhóm đã review test sinh ra trong `docs/test/test-cases/`.
5. Nói thật về phạm vi Spec Kit: dùng từ PA3 (007, 008, 009); 002–006 làm theo hướng dẫn thiết kế viết tay trong `docs/onboarding/code/`, cùng constitution và kiến trúc. Không trình bày như thể 002–006 đi qua Spec Kit.

### 3.9 Dự phòng (14:30–15:00)

Hỏi đáp. Nếu một luồng bị bỏ dở, dùng thời gian này để chiếu đoạn tương ứng trong video dự phòng (mục 4).

## 4. Tổng duyệt và video dự phòng

- **Thứ Sáu 18/12, 20:00**, đủ 5 người, `AI_MODE=live`, dữ liệu chuẩn bị đúng mục 2 trên DB sạch.
- M1 bấm giờ từng phần, ghi vào bảng dưới. Phần nào quá giờ thì cắt bước có dự phòng trước.
- Lỗi sản phẩm gặp khi tổng duyệt: tạo bug ngay, chỉ sửa nếu kịp trước khi đóng gói và có `BUG-...` đi kèm.
- Quay **một bản ghi màn hình đầy đủ 15 phút** (OBS hoặc trình ghi của hệ điều hành) làm dự phòng; lưu ngoài repo, không có `.env` hay key trên hình.
- Sau tổng duyệt, chạy lại mục 2 từ đầu trước buổi demo thật, vì luồng 2b và 3 làm thay đổi dữ liệu (A đã APPROVED, review đã viết).

| Phần | Người | Thời lượng mục tiêu | Thời lượng tổng duyệt | Ghi chú |
|---|---|---|---|---|
| Giới thiệu | M2 | 1:30 | | |
| 1a AI brief | M4 | 1:30 | | |
| 1b Báo giá, chọn builder | M2 | 2:00 | | |
| 2a Cấu hình agent | M1 | 2:00 | | |
| 2b Test chat, duyệt | M4, M1 | 2:00 | | |
| 3 Delivery | M3 | 2:00 | | |
| Admin | M5 | 1:00 | | |
| Kỹ thuật | M1 | 2:30 | | |

## 5. Gửi từng người

Mỗi người tự tập phần của mình trên máy riêng theo mục 2 và bảng ở mục 3, gửi M1 thời lượng tự bấm giờ trước tối 17/12.

| Người | Phần | Cần tập thêm |
|---|---|---|
| M2 | Giới thiệu, 1b | Đọc thuộc ý chính mục 3.1, không đọc từ giấy |
| M4 | 1a, 2b bước 1–4 | Chạy thử 2 mô tả nhu cầu và 4 câu hỏi với `AI_MODE=live`, lưu câu trả lời tốt nhất để so khi demo |
| M1 | 2a, 2b bước 5–9, Kỹ thuật | Chuẩn bị mục 2, cầm máy chính |
| M3 | 3 | Kiểm tra `widget-demo.html` chạy với key seed sau khi chuẩn bị |
| M5 | Admin | Chuẩn bị mục 2.5 cùng M1 |
