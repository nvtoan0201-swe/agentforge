# Onboarding PA4 - M4 - Nguyễn Minh Quân

Chào Quân, đây là hướng dẫn riêng cho bạn trong Sprint 4 (PA4), 24/11 – 26/11/2026. Quy ước chung (chia việc, lịch, file, Spec Kit song song, sơ đồ kiến trúc) nằm ở [pa4-common.md](pa4-common.md). **Đọc file đó trước.** Đây là tài liệu nội bộ, không nộp.

## 1. Vai trò của bạn

- **Vai trò:** AI / Technical. Bạn chạy Spec Kit cho 009 (bốn người code theo kết quả của bạn) và làm phần khó nhất của 009: khách chat với agent được host, action gọi API thật, trừ tiền, hạn mức và ghi token để trả lời feedback PA2 về chi phí AI.
- **Bạn là người mở đường:** AF-75 phải merge **tối 24/11**. M1, M2, M3 cần `tasks.md` để code sáng 25/11.

## 2. Task của bạn

| Jira | Việc | Kết quả | Reviewer | Start | Due |
|---|---|---|---|---|---|
| AF-75 | Spec Kit 009 | `src/specs/009-delivery-reviews/` | M1 | 24/11 | **24/11 tối** |
| AF-79 | 009 chat công khai, action thật, trừ tiền, hạn mức, token | Code `delivery` (phần public), `agents/service.py` (LIVE), `shared/net.py`, `shared/ai/` + test; số đo token trong bảng ở `architecture.md` 5.3 | M1 | 25/11 | 25/11 |
| AF-85 | Cập nhật use case 008, 009 cho khớp code | `docs/requirements/use-cases/008-testchat.md`, `009-delivery.md`, ảnh app thật | M1 | 26/11 | 26/11 |

## 3. AF-75: Spec Kit 009

### Đọc trước

1. [spec-kit.md](spec-kit.md), [code/009-delivery.md](code/009-delivery.md) **toàn bộ**. Prompt Specify và Prompt Plan đã viết sẵn, dùng nguyên văn.
2. `src/.specify/memory/constitution.md`; `src/specs/007-administration/` để xem cách chia phase.
3. `docs/analysis-and-design/ui-design/README.md` mục 2 và 5; board `Delivery`, `PublicChat`.

### Làm thế nào

1. Nhánh `docs/AF-75-speckit-009`, mở Claude Code ở `src/`.
2. `/speckit-specify` với **Prompt Specify** của `code/009-delivery.md`. Kiểm tra `spec.md` có đủ 8 user story và luật "trừ tiền đúng một lần, sau khi model trả lời".
3. `/speckit-clarify` nếu cần. Không chắc thì hỏi M1, đừng đoán.
4. `/speckit-plan` với **Prompt Plan** của `code/009-delivery.md` **cộng** prompt 6.1 bên dưới.
5. `/speckit-tasks` với prompt 6.2. Mục đích là bốn phase khớp bốn task Jira để bốn người làm song song.
6. `/speckit-analyze`, sửa CRITICAL và HIGH. Commit, mở PR, gán M1, báo nhóm chat ngay khi merge.

**Không chạy `/speckit-implement`** trong task này.

### Đạt yêu cầu khi

- 13 endpoint đúng `openapi.yaml`; 4 bảng đúng `data-model.md` 3.7 cộng hai cột token trên `visitor_messages`.
- Plan nêu rõ thứ tự 6 điều kiện, gọi model ngoài transaction, `delivery` không đọc bảng `wallets`/`projects`.
- `tasks.md` có đúng bốn phase AF-78, AF-79, AF-80, AF-81; phase AF-78 có migration và model **đứng đầu**.
- `data-model.md` có hai cột token mới (sửa luôn trong PR này, ghi rõ trong mô tả PR).

## 4. AF-79: Chat công khai

### Đọc trước

- `code/009-delivery.md` mục 9.3, Test bắt buộc, Lỗi hay gặp.
- `sequence-diagrams.md` mục 7; `state-machines.md` mục 7; `auth-and-permissions.md` 3.4, 4.1; `architecture.md` 5.1, 5.3.
- Code đã có: `AgentRuntime` trong `agents/service.py` (chế độ LIVE đang `NotImplementedError`), `shared/net.py` (`require_public_https_url`), `shared/ai/live.py`, `shared/ai/protocol.py`, `wallet/service.py` (`UsageService.can_pay`, `charge_answer`), `shared/rate_limit.py`.

### Làm thế nào

1. Đợi AF-75 và PR migration của M2 (AF-78) merge. Nhánh `feat/AF-79-hosted-chat`. Chạy phase AF-79 bằng `/speckit-implement`.
2. Làm theo thứ tự, mỗi bước chạy test ngay:
   1. `shared/net.py`: HTTP client cho action (https, chặn IP nội bộ sau khi resolve DNS, không redirect, timeout, 5 MB).
   2. `AgentRuntime` chế độ `LIVE` dùng client đó.
   3. Token: `ChatResult` thêm số token, `LiveChatModel` đọc `usage`, fake model trả số cố định, `agent_core` cộng dồn, `AgentAnswer` mang ra; log một dòng cho mỗi lần gọi bằng key nền tảng.
   4. Ba endpoint `/public/agents/...` với thứ tự kiểm tra và transaction như Prompt Plan.
3. Phần sửa `shared/` và `agents/service.py` nhỏ, tách commit riêng để M1 review dễ.
4. **So giá:** M1 đã viết sẵn bảng **ước tính** trong `architecture.md` mục 5.3: giá DeepSeek V4.1 Flash giờ cao điểm (USD 0,30 / 1,20 cho 1 triệu token input / output), kích thước prompt đo bằng `agent_core` với template seed, ra khoảng 0,1 cent một câu thường và tối đa khoảng 2,3 cent, đều dưới giá 5 cent. Bạn chỉ cần đo thật: `AI_MODE=live`, hỏi 20–30 câu qua agent seed (có câu cần action, câu handoff, câu tiếng Việt), lấy số token đã ghi, tính trung bình và lớn nhất, thêm vào bảng đó và bỏ dòng `TODO (AF-79)`. Số đo lệch nhiều so với ước tính thì ghi lý do. Không có key live thì báo M1 trước tối 25/11; khi đó bảng ước tính giữ nguyên.
5. Merge **trong 25/11**.

### Đạt yêu cầu khi

- Mọi mục trong "Test bắt buộc" của `code/009-delivery.md` liên quan chat công khai và `shared/net.py` có test và pass.
- Khách chỉ thấy câu trung tính; client thấy `lastIssue` đúng.
- Số đo token thật đã thêm vào bảng ước tính ở `architecture.md` 5.3.

## 5. AF-85: Use case 008, 009 khớp code

Làm sáng–chiều 26/11, sau code freeze.

1. Nhánh `docs/AF-85-use-cases-008-009`. Mở hai file use case bạn viết ở PA3.
2. Chạy prompt 6.3. Đối chiếu từng basic flow, alternative flow, mã lỗi, giới hạn với code đã merge.
3. Chụp lại app thật cho các bước có màn hình (thay ảnh từ board), theo quy ước ảnh ở [pa3-common.md](pa3-common.md) mục 5.
4. Gửi **danh sách thay đổi** (file, mục, cũ → mới, lý do) cho M5 trước **15:00 26/11** để viết `Changes.md`.

## 6. Prompt mẫu

### 6.1 Thêm vào Prompt Plan (AF-75)

```text
Additional constraints for the frontend:
- /projects/:id/delivery must match the Delivery board and /a/:publicKey the PublicChat board exactly:
  docs/analysis-and-design/ui-design/boards/Delivery.dc.html and PublicChat.dc.html, previews in docs/analysis-and-design/ui-design/previews/.
  Follow docs/analysis-and-design/ui-design/README.md Sections 3 to 6.
- Reuse src/frontend/src/shared/ui and src/styles/board.css. One page stylesheet per board next to the page, scoped as .af .pg-<board>.
- The placeholder pages DeliveryPage.tsx and PublicChatPage.tsx and src/widget/widget.ts already exist. Replace them; do not create new routes.
Additional constraints for data:
- Add prompt_tokens and completion_tokens (integer, nullable) to visitor_messages and update docs/analysis-and-design/data-model.md Section 3.7 accordingly.
Additional constraints for tests:
- Generate backend tests in backend/tests/modules/delivery/ for every rule in "Test bắt buộc" of docs/onboarding/code/009-delivery.md, using the fake model.
- Generate frontend tests next to each page.
```

### 6.2 Prompt cho /speckit-tasks (AF-75)

```text
SPECIFY_FEATURE_DIRECTORY=specs/009-delivery-reviews

Generate tasks.md for this plan. Four people implement it in parallel, so group the tasks into exactly these four phases, and put the Jira key in each phase title:
1. "AF-78 Deployment management, reviews and the delivery page" - FIRST the migration "delivery: create deployments, conversations and reviews", the models, the ProjectApproved handler, router registration and seed data (these must be mergeable on their own); then GET/PATCH /projects/{id}/deployment, POST rotate-key, the two conversation endpoints for the client, the three review endpoints, and the /projects/:id/delivery page with api.ts and schemas.ts; with their tests (guide sections 9.1, 9.2, 9.4, 9.6).
2. "AF-79 Hosted chat backend" - the HTTPS client in shared/net.py, AgentRuntime LIVE mode, token usage in shared/ai and AgentAnswer, the three /public/agents endpoints with the six checks, charging and rate limits, with their tests (guide section 9.3).
3. "AF-80 Public chat page and widget" - /a/:publicKey with its own API client, embed mode, src/widget/widget.ts, with tests (guide section 9.7).
4. "AF-81 Agent package" - GET /projects/{id}/package and backend/app/modules/delivery/package/, with the test that runs run_agent.py with the fake model (guide section 9.5).
Each task names the exact file it touches. A task must not touch a file owned by another phase, except router.py and schemas.py of delivery: phase 1 creates them, and later phases only append their own endpoints and schemas.
Mark tasks that can run in parallel with [P]. Tests come before the implementation they cover.
```

### 6.3 Cập nhật use case (AF-85)

```text
Read AGENTS.md, docs/onboarding/pa3-common.md Sections 3 and 4 and docs/templates/use-case-specification.md first.

Task: update docs/requirements/use-cases/<008-testchat | 009-delivery>.md so that it matches the implemented feature.
Sources, in priority order: the merged code in src/backend/app/modules/<testchat | delivery>/ and src/frontend/src/modules/<testchat | delivery>/,
src/specs/<008-test-chat-approval | 009-delivery-reviews>/spec.md, docs/analysis-and-design/api/openapi.yaml, state-machines.md, api-conventions.md.

Rules:
- Keep the use-case IDs, names and the template structure. Do not add or remove use cases without asking.
- Fix every step, alternative flow, error code, limit and message that differs from the code. Add alternative flows the code handles but the file does not list.
- Keep the Performed by line; add "M4 - Nguyễn Minh Quân" to Edited by where you change a section.
- Do not commit or push.

Output: the updated file, then a change list as a table: section, old text (short), new text (short), reason.
```

## 7. Checklist riêng

- [ ] AF-75 merge tối 24/11, đã báo nhóm chat.
- [ ] `tasks.md` chia đúng bốn phase AF-78 đến AF-81, migration đứng đầu phase AF-78.
- [ ] AF-79: test thứ tự 6 điều kiện, trừ tiền một lần, `shared/net.py` chặn IP nội bộ đều pass.
- [ ] Số đo token thật đã thêm vào bảng ở `architecture.md` 5.3.
- [ ] Danh sách thay đổi use case đã gửi M5 trước 15:00 26/11.
- [ ] Checklist chung ở [pa4-common.md](pa4-common.md) mục 9.
