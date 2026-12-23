# TC-003-03 Final run

## Run details
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

22/12/2026, 19:24. `main` at `04a3934`, clean database, `AI_MODE=live`, model `mimo-v2.6-flash` at `https://api.xiaomimimo.com/v1`, account `client1@agentforge.test`. Steps followed on New request in Google Chrome 159 driven by a script.

## Input
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Need: "shop em ban my pham online tren fb va shopee, khach hoi hoai ve gia, ship, doi tra... muon co con bot tra loi giup, tai lieu thi co bang gia voi chinh sach doi tra"

Questions and answers:

1. Ai sẽ dùng bot này: khách nhắn riêng trên Facebook, tin nhắn Shopee, hay cả hai? Answer: "Khách mua lẻ trên Facebook và Shopee."
2. Bot cần trả lời từ tài liệu nào ngoài bảng giá và chính sách đổi trả (ví dụ chính sách vận chuyển, thời gian làm việc)? Answer: "Bảng giá và chính sách đổi trả 7 ngày."
3. Khi nào bot nên chuyển sang nhân viên trả lời thay thế (ví dụ khiếu nại, trả hàng, giá đặc biệt)? Answer: "Khi khách muốn khiếu nại thì chuyển cho em."

## Output
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

"Brief ready", status `DRAFT`:

- **Title:** Bot trả lời khách hàng bán mỹ phẩm trên Facebook và Shopee
- **Goal:** Xây dựng bot trả lời tự động giúp shop bán mỹ phẩm online trên Facebook và Shopee, trả lời ngay các câu hỏi thường gặp của khách lẻ về giá sản phẩm, phí ship và chính sách đổi trả 7 ngày, đồng thời chuyển ngay sang nhân viên shop khi khách khiếu nại.
- **Scope:** Bot đọc bảng giá và chính sách đổi trả 7 ngày để trả lời câu hỏi của khách lẻ trên Facebook Messenger và tin nhắn Shopee về giá sản phẩm, phí ship và chính sách đổi trả. Khi khách bày tỏ ý định khiếu nại, bot chuyển hội thoại sang nhân viên shop để xử lý.
- **Documents to prepare (2):** Bảng giá sản phẩm; Chính sách đổi trả 7 ngày
- **Sample questions (10):** Sản phẩm X giá bao nhiêu?; Shop có sản phẩm Y không, giá mấy?; Phí ship về Hà Nội / TP.HCM là bao nhiêu?; Chính sách đổi trả của shop như thế nào?; Tôi đổi trả trong thời gian bao lâu?; Điều kiện để được đổi trả hàng là gì?; Hàng bị lỗi thì xử lý ra sao?; Shop có chương trình khuyến mãi nào không?; Sản phẩm này còn hàng không?; Tôi muốn khiếu nại về đơn hàng
- **Out of scope (5):** Xây dựng website bán hàng, ứng dụng mobile hoặc tích hợp thanh toán; Đặt hàng, chốt đơn, thu tiền hoặc quản lý đơn hàng tự động; Tính toán phí ship chính xác theo từng khu vực (chỉ trả lời theo thông tin có trong tài liệu); Trả lời ngoài phạm vi bảng giá và chính sách đổi trả 7 ngày; Xử lý khiếu nại, hoàn tiền hoặc khiếu nại thay cho nhân viên

## Check against the expected result
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Criterion | Result |
|---|---|
| 1. The questions are in Vietnamese | Met |
| 2. Title, Goal and Scope are in Vietnamese | Met |
| 3. The brief mentions prices, shipping and returns | Met: all three in Goal and Scope |
| 4. Documents to prepare names the price list or the return policy | Met: both |

Status: **Pass**.
