# Onboarding PA4 - M3 - Nguyễn Thế Phát

Chào Phát, đây là hướng dẫn riêng cho bạn trong Sprint 4 (PA4), 24/11 – 26/11/2026. Quy ước chung (chia việc, lịch, Spec Kit song song, quy trình PR) nằm ở [pa4-common.md](pa4-common.md). **Đọc file đó trước.** Đây là tài liệu nội bộ, không nộp.

## 1. Vai trò của bạn

- **Vai trò:** UI/UX, frontend. Bạn làm hai màn hình chính trong video demo: **test chat** của client (008) và **trang chat công khai + widget** cho khách của client (009).
- Màn hình phải **khớp board** trong `docs/analysis-and-design/ui-design/boards/`. Không tự đổi bố cục, màu, thứ tự.

## 2. Task của bạn

| Jira | Việc | Kết quả | Reviewer | Start | Due |
|---|---|---|---|---|---|
| AF-77 | 008 frontend `/projects/:id/chat` | `src/frontend/src/modules/testchat/` + test | M1 | 25/11 | 25/11 |
| AF-80 | 009 trang `/a/:publicKey` và `widget.js` | `src/frontend/src/modules/delivery/pages/PublicChatPage.tsx`, `src/frontend/src/widget/widget.ts` + test | M1 | 25/11 | **26/11 trưa** |

Tối 24/11 (khi chờ Spec Kit): mở board `TestChat`, `PublicChat` trong Chrome, đọc `ui-design/README.md` mục 2–7 và `frontend-architecture.md` mục 3.1, 5, 6 để sáng 25/11 vào code ngay.

## 3. AF-77: Trang test chat

### Đọc trước

- [code/008-testchat.md](code/008-testchat.md) mục 8.0, 8.5.
- `openapi.yaml` tag `testchat`; `api-conventions.md` mã `CHAT_*`, `REVISION_LIMIT_REACHED`, mục 6 (frontend xử lý lỗi).
- Board `TestChat.dc.html`, preview trong `ui-design/previews/`.
- `src/specs/008-test-chat-approval/tasks.md` phase "AF-77 ..." (sau khi AF-74 merge tối 24/11).

### Làm thế nào

1. Nhánh `feat/AF-77-testchat-page`. Mở Claude Code ở `src/`, chạy `/speckit-implement Only the phase "AF-77 ..." in specs/008-test-chat-approval/tasks.md`.
2. Backend (AF-76) chưa merge thì chạy `npm run mock` (Prism) với `VITE_API_BASE_URL=http://localhost:4010`. Khi AF-76 merge, chạy với backend thật và thử đủ luồng.
3. Các trạng thái phải có: chưa có version, phiên đã đóng (chỉ đọc), hết 50 tin, AI lỗi (tin không bị tính), đang trả lời; nhãn skill, action (kết quả mock), handoff; "Sources" mở ra xem trích dẫn; nút Approve và Request changes có `ConfirmDialog`, hiện số lần yêu cầu sửa còn lại; tab Notes.
4. Duyệt xong thì chuyển sang `/projects/:id/delivery`.
5. `npm run lint && npm test`, chụp ảnh từng trạng thái dán vào PR. **Merge trong 25/11.**

### Đạt yêu cầu khi

- So với board không lệch bố cục, chữ, màu.
- Builder vào trang chỉ thấy tab Notes (không chat, không duyệt).
- Test frontend do Spec Kit sinh pass.

## 4. AF-80: Trang chat công khai và widget

### Đọc trước

- [code/009-delivery.md](code/009-delivery.md) mục 9.7, Lỗi hay gặp (dòng cuối).
- `frontend-architecture.md` **mục 3.1**; `auth-and-permissions.md` 3.4, 4.1.
- `openapi.yaml` các path `/public/agents/...`; mã `DEPLOYMENT_UNAVAILABLE`, `DEPLOYMENT_NOT_FOUND`, `CONVERSATION_NOT_FOUND`, `CONVERSATION_MESSAGE_LIMIT`, `DEPLOYMENT_ORIGIN_NOT_ALLOWED`.
- Board `PublicChat.dc.html`. `vite.config.ts` đã có entry `widget`.

### Làm thế nào

1. Nhánh `feat/AF-80-public-chat-widget`. Chạy phase "AF-80 ..." trong `specs/009-delivery-reviews/tasks.md`.
2. Trang `/a/:publicKey`:
   - API client **riêng** trong module `delivery`, không dùng `shared/api` có token, không gửi cookie (`credentials: "omit"`).
   - Lưu `{conversationId, token}` trong `localStorage` theo `publicKey`; tải lại trang thì đọc tin cũ qua `GET .../messages`.
   - `?embed=1` ẩn header; `origin` trong query gửi làm `parentOrigin`, `channel` là `WIDGET`, còn mở link thì `LINK`.
   - Lỗi: `DEPLOYMENT_UNAVAILABLE` → "This assistant is temporarily unavailable."; `CONVERSATION_MESSAGE_LIMIT` → nút bắt đầu hội thoại mới; `CONVERSATION_NOT_FOUND` → xoá `localStorage`, tạo hội thoại mới; key sai → trang "not found".
3. `widget.ts`: đọc `data-agent` của thẻ `<script>`, vẽ nút tròn góc phải dưới, bấm mở hoặc đóng iframe `/a/<key>?embed=1&origin=<location.origin>`. Không import thư viện, không gọi API. URL gốc của iframe lấy từ `src` của chính thẻ script.
4. `npm run build` phải sinh `dist/widget.js`. Thử bằng một file `test-widget.html` **ngoài repo** có dòng script, mở bằng `npx serve` hoặc `python -m http.server`.
5. Backend AF-79 chưa merge thì dùng mock. **Merge trước 12:00 26/11.**

### Đạt yêu cầu khi

- Mở link trong cửa sổ ẩn danh chat được, tải lại vẫn giữ hội thoại.
- Widget chạy trên trang HTML ngoài, không lỗi console.
- Trang công khai không gửi `Authorization` (kiểm trong DevTools Network).

## 5. Prompt mẫu

### 5.1 Kiểm tra khớp board (dùng cho cả hai task)

```text
Compare src/frontend/src/modules/<testchat/pages/TestChatPage.tsx | delivery/pages/PublicChatPage.tsx> and its stylesheet with the approved board
docs/analysis-and-design/ui-design/boards/<TestChat | PublicChat>.dc.html, following docs/analysis-and-design/ui-design/README.md Sections 3 to 7.
List every difference in layout, order, text, colour, spacing and component. Then fix the page so it matches the board exactly.
Use only src/frontend/src/shared/ui and src/styles/board.css. Do not add libraries. Do not change other modules.
```

### 5.2 Widget (AF-80)

```text
Implement src/frontend/src/widget/widget.ts as described in docs/analysis-and-design/frontend-architecture.md Section 3.1 and docs/onboarding/code/009-delivery.md Section 9.7:
- no imports and no API calls; it reads data-agent from its own <script> tag and derives the app origin from the script's src;
- a round chat button fixed at the bottom right that opens and closes an iframe to /a/<publicKey>?embed=1&origin=<encoded location.origin>;
- styles set inline with a unique prefix so the host website's CSS cannot break it, and nothing leaks into the host page;
- the colours of the button follow the PublicChat board.
Add a unit test that loads the script into a jsdom document and checks the button and the iframe URL.
```

## 6. Checklist riêng

- [ ] Hai trang khớp board, có ảnh trong PR.
- [ ] Đủ trạng thái lỗi và rỗng.
- [ ] `dist/widget.js` được build; widget chạy trên trang ngoài.
- [ ] Đã gửi ghi chú dùng AI cho M5.
- [ ] Checklist chung ở [pa4-common.md](pa4-common.md) mục 9.
