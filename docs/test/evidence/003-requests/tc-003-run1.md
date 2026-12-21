# TC-003-03 Run 1

## Run details
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

21/12/2026, 22:27. `main` at `c86a148` with the BUG-003-02 fix in the working tree, `AI_MODE=live`, model `mimo-v2.6-flash` at `https://api.xiaomimimo.com/v1`, account `client1@agentforge.test`.

## Input
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Need: "shop em ban my pham online tren fb va shopee, khach hoi hoai ve gia, ship, doi tra... muon co con bot tra loi giup, tai lieu thi co bang gia voi chinh sach doi tra"

Questions and the answers given, in the order of the test data:

1. Bot sẽ trả lời khách trên Facebook và Shopee, nhưng khi nào nhân viên cần tự tay trả lời thay cho bot (ví dụ khiếu nại, đổi trả phức tạp, khách đòi giảm giá)? Answer: "Khách mua lẻ trên Facebook và Shopee."
2. Bạn có thể cung cấp tài liệu gì cho bot: bảng giá cập nhật bao lâu một lần, chính sách đổi trả và phí ship chi tiết ở đâu? Answer: "Bảng giá và chính sách đổi trả 7 ngày."
3. Ai trong cửa hàng sẽ theo dõi bot, gỡ câu trả lời sai và cập nhật thông tin mới? Answer: "Khi khách muốn khiếu nại thì chuyển cho em."

## Output
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

"Brief ready":

- **Title:** Bot trả lời khách hàng cho shop mỹ phẩm online (Facebook & Shopee)
- **Goal:** Xây dựng một bot trả lời tự động cho shop mỹ phẩm bán lẻ trên Facebook và Shopee, sử dụng bảng giá và chính sách đổi trả 7 ngày do shop cung cấp để trả lời các câu hỏi thường gặp của khách về giá, phí ship, đổi trả; đồng thời tự động chuyển tiếp cho chủ shop khi khách khiếu nại hoặc yêu cầu đổi trả phức tạp.
- **Scope:** Bot trả lời bằng tiếng Việt các câu hỏi thường gặp của khách lẻ trên Facebook và Shopee dựa trên bảng giá, phí ship và chính sách đổi trả 7 ngày được cung cấp; tự động nhận diện câu hỏi khiếu nại hoặc yêu cầu đổi trả phức tạp và chuyển tiếp cuộc hội thoại cho chủ shop tự xử lý.
- **Documents to prepare (4):** Bảng giá sản phẩm cập nhật mới nhất; Chính sách đổi trả 7 ngày (điều kiện, thời hạn, phí đổi trả); Bảng phí ship theo từng khu vực hoặc đơn vị vận chuyển; Danh sách sản phẩm kèm thông tin cơ bản (tên, công dụng, tình trạng tồn hàng nếu có).
- **Sample questions (14):** Sản phẩm này giá bao nhiêu?; Có đang khuyến mãi gì không?; Shop ship tới tỉnh của em không, phí ship là bao nhiêu?; Đặt bao lâu thì nhận được hàng?; Sản phẩm này còn hàng không?; Em muốn đổi trả trong 7 ngày thì làm thế nào?; Đổi trả có bị mất phí không?; Hàng bị lỗi thì xử lý ra sao?; Hóa đơn hay chứng từ mua hàng lấy ở đâu?; Shop có nhận đặt số lượng nhiều không, giá sỉ thế nào?; Cách sử dụng sản phẩm này như thế nào?; Sản phẩm này có phù hợp với da nhạy cảm không?; Em muốn khiếu nại về đơn hàng đã nhận; Em muốn gặp chủ shop để đổi trả hàng.
- **Out of scope (5):** Tự ý quyết định giảm giá, đổi giá hoặc đưa ra các ưu đãi chưa được shop phê duyệt; Xử lý khiếu nại, hoàn tiền hoặc đổi trả thay cho chủ shop (chỉ chuyển tiếp); Tự cập nhật bảng giá hoặc chính sách khi chưa có tài liệu mới từ shop; Trả lời các câu hỏi ngoài phạm vi mỹ phẩm và chính sách của shop; Quản lý đơn hàng, thanh toán hoặc vận chuyển thực tế.

## Check against the expected result
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Criterion | Result |
|---|---|
| 1. The questions are in Vietnamese | Met |
| 2. Title, Goal and Scope are in Vietnamese | Met |
| 3. The brief mentions prices, shipping and returns | Met: all three in Goal and Scope |
| 4. Documents to prepare names the price list or the return policy | Met: both |

Status: **Pass**.
