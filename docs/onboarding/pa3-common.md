# PA3 - Quy ước chung cho cả nhóm

File này gom những điều **mọi người** cần thống nhất trong Sprint 3 (PA3): file nằm ở đâu, danh sách use case cố định, mẫu đặc tả, cách làm prototype và lịch. Hướng dẫn riêng của từng người link về đây. Đây là tài liệu nội bộ, không nộp.

- Đề bài: `docs/requirements/pa3-2026-assignment.pdf` (mục A đến F).
- Kế hoạch sprint: [sprint-planning.md](../management/sprint-3/sprint-planning.md).
- Jira: https://nvtoan0201-1791614271458.atlassian.net, sprint **Sprint 3 (PA3)**, task AF-54 đến AF-72.

## 1. Lịch và thứ tự phụ thuộc

Sprint chạy **08/11 – 11/11/2026**, nộp bài ngày **11/11**. Không có thời gian chờ nhau, nên ai cũng mở PR ngay khi xong, không gom cuối ngày.

| Ngày | Phải merge xong | Ai đang chờ |
|---|---|---|
| 09/11 trưa | AF-54 Spec Kit 007 (spec, plan, tasks) | M1, M2, M3 code 007 theo `tasks.md` |
| 09/11 tối | AF-59 Vision, AF-60 Project Plan, AF-62 use-case diagram | M5 viết `Changes.md`; mọi người viết use case kiểm tra lại với diagram |
| 10/11 | Code 007 (AF-55 đến AF-58), use case spec (AF-63 đến AF-65), `Changes.md` (AF-61) | M3, M4 chụp prototype; M1 quay video |
| 11/11 | Prototype (AF-66, AF-67), video (AF-68), báo cáo (AF-69, AF-70) | M5 proofread, xuất PDF (AF-71); M1 đóng gói, nộp (AF-72) |

Họp: Scrum 1 ngày 09/11, Scrum 2 ngày 10/11, Sprint Review ngày 11/11. Mỗi buổi chụp board Jira.

## 2. File nằm ở đâu

| Nội dung | File | Người làm |
|---|---|---|
| Project Plan bản 2 | `docs/requirements/pa3/project-plan.md` (copy từ `pa2/` rồi sửa) | M1 |
| Vision Document bản 2 | `docs/requirements/pa3/vision-document.md` (copy từ `pa2/` rồi sửa) | M2 |
| Changes.md | `docs/requirements/pa3/Changes.md` | M5 |
| Use-case diagram | `docs/requirements/use-cases/use-case-model.md` | M2 |
| Đặc tả use case | `docs/requirements/use-cases/NNN-<nhóm>.md`, một file mỗi nhóm chức năng: `002-accounts`, `003-requests`, `004-wallet`, `005-proposals`, `006-agents`, `007-admin`, `008-testchat`, `009-delivery` | M2, M4, M5 |
| Ảnh prototype | `docs/requirements/use-cases/prototypes/NNN/uc-nnn-xx-<bước>-<mô-tả>.png` | M3, M4 |
| Spec Kit 007 | `src/specs/007-administration/` | M4 |
| Biên bản, báo cáo | `docs/management/sprint-3/` (ảnh Jira ở `images/`) | M5 |

**Không sửa file trong `docs/requirements/pa2/`.** Bản PA2 phải giữ nguyên để `Changes.md` so sánh được.

## 3. Danh sách use case cố định

Đây là danh sách **chốt**, dùng chung cho diagram (M2), đặc tả (M2, M4, M5) và prototype (M3, M4). Không tự thêm, bớt hay đổi số. Thấy thiếu hoặc sai thì báo M1 trong nhóm chat, M1 sửa file này.

ID của 002–005 giữ đúng như các file use case hiện có, vì `modules.md` và các test case đã dùng chúng. ID của 006–009 lấy theo thứ tự trong `modules.md` mục 3.1.

**Actor:**
- **Guest:** người chưa đăng nhập (trong file 002 cũ gọi là "Visitor", đổi thành Guest).
- **Client**, **Builder**, **Administrator**: người dùng đã đăng nhập. Ba actor này khái quát hóa (generalization) từ **User**.
- **Customer:** khách của client, chat với agent đã được host qua link công khai hoặc widget.
- **AI Provider:** hệ thống ngoài (actor phụ) cho sinh brief, test chat và agent được host.
- Use case có actor là "System" hay "module khác" là use case được **include** bởi use case khác. Vẫn viết đặc tả, nhưng ngắn, và ghi rõ "Included by UC-...".

| ID | Tên | Actor chính | Ghi chú quan hệ | Board cho prototype |
|---|---|---|---|---|
| UC-002-01 | Register | Guest | | Auth |
| UC-002-02 | Sign in | Guest | | Auth |
| UC-002-03 | Reload session | User | System, khi mở lại app | (không có màn hình riêng) |
| UC-002-04 | Rotate session | User | Included by UC-002-03 | (không có) |
| UC-002-05 | Sign out | User | | menu avatar trong app |
| UC-002-06 | Request password reset | Guest | | Forgot |
| UC-002-07 | Reset password | Guest | | Forgot |
| UC-002-08 | Maintain account | User | | Account |
| UC-002-09 | Create or edit builder profile | Builder | | BuilderProfileEdit |
| UC-002-10 | View builder profile | User | | BuilderPublic |
| UC-002-11 | Change account status | System | Included by UC-007-02 | (không có) |
| UC-002-12 | Change builder approval | System | Included by UC-007-01 | (không có) |
| UC-003-01 | Create request | Client | Includes UC-003-02; AI Provider | NewRequest |
| UC-003-02 | Answer AI questions | Client | Extended by UC-003-10 | NewRequest |
| UC-003-03 | Edit draft | Client | | NewRequest |
| UC-003-04 | Publish request | Client | | NewRequest |
| UC-003-05 | Browse requests | Builder, Administrator | | Feed |
| UC-003-06 | View own requests | Client | | MyRequests |
| UC-003-07 | Open request detail | Client, Builder, Administrator | | RequestDetail |
| UC-003-08 | Cancel request | Client | | RequestDetail |
| UC-003-09 | Assign request | System | Included by UC-005-05 | (không có) |
| UC-003-10 | Recover from AI failure | Client | Extends UC-003-01, UC-003-02 | NewRequest |
| UC-004-01 | Create user wallet | System | Included by UC-002-01 | (không có) |
| UC-004-02 | Top up | Client | | Wallet |
| UC-004-03 | View wallet | User | | Wallet |
| UC-004-04 | View transactions | User | | Wallet |
| UC-004-05 | Hold escrow | System | Included by UC-005-05 | (không có) |
| UC-004-06 | Release escrow | System | Included by UC-008-02, UC-007-04 | (không có) |
| UC-004-07 | Refund escrow | System | Included by UC-005-08, UC-007-04 | (không có) |
| UC-004-08 | Check hosted-answer payment | System | Included by UC-009-06 | (không có) |
| UC-004-09 | Charge hosted answer | System | Included by UC-009-06 | (không có) |
| UC-004-10 | List all transactions | System | Included by UC-007-05 | (không có) |
| UC-005-01 | Submit proposal | Builder | | SendProposal |
| UC-005-02 | View own proposals | Builder | | MyProposals |
| UC-005-03 | Compare proposals | Client, Administrator | | CompareProposals |
| UC-005-04 | Withdraw proposal | Builder | | MyProposals |
| UC-005-05 | Select builder | Client | Includes UC-004-05, UC-003-09 | CompareProposals |
| UC-005-06 | List projects | User | | MyProjects |
| UC-005-07 | View project | Client, Builder, Administrator | | Project |
| UC-005-08 | Cancel project | Client | Includes UC-004-07 | Project |
| UC-005-09 | Submit version | System | Included by UC-006-09 | (không có) |
| UC-005-10 | Request changes | System | Included by UC-008-03 | (không có) |
| UC-005-11 | Approve project | System | Included by UC-008-02; includes UC-004-06 | (không có) |
| UC-005-12 | Open dispute | System | Included by UC-007-03 (tên cũ "Report violation", đổi để không trùng UC-007-03) | (không có) |
| UC-005-13 | Resolve dispute | System | Included by UC-007-04 | (không có) |
| UC-005-14 | Handle request cancellation | System | Khi request bị hủy | (không có) |
| UC-006-01 | Start agent from template | Builder | | Editor |
| UC-006-02 | Configure instructions and sample answers | Builder | | Editor |
| UC-006-03 | Upload documents | Builder | | Documents |
| UC-006-04 | Configure handoff rules | Builder | | Editor |
| UC-006-05 | Configure API actions with mock responses | Builder | | Editor |
| UC-006-06 | Manage skills | Builder | | Editor |
| UC-006-07 | Save skill to library | Builder | | Editor, SkillLibrary |
| UC-006-08 | Import skill from library | Builder | | Editor, SkillLibrary |
| UC-006-09 | Submit agent version | Builder | Includes UC-005-09 | Editor |
| UC-006-10 | Manage templates | Administrator | | AdminTemplates |
| UC-007-01 | Approve or reject builder | Administrator | Includes UC-002-12 | AdminBuilders |
| UC-007-02 | Block or unblock user | Administrator | Includes UC-002-11 | AdminUsers |
| UC-007-03 | Report violation | Client, Builder | Includes UC-005-12 | Report |
| UC-007-04 | Resolve report | Administrator | Includes UC-005-13 | AdminReports |
| UC-007-05 | View all transactions | Administrator | Includes UC-004-10 | AdminTransactions |
| UC-008-01 | Test agent in chat | Client | AI Provider; RAG, chọn skill, handoff, API action | TestChat |
| UC-008-02 | Approve agent | Client | Includes UC-005-11 | TestChat |
| UC-008-03 | Request changes | Client | Includes UC-005-10 | TestChat |
| UC-008-04 | Write project note | Client, Builder | | TestChat, Project |
| UC-009-01 | View hosted agent | Client | Link công khai và mã widget | Delivery |
| UC-009-02 | Pause or resume hosted agent | Client | | Delivery |
| UC-009-03 | Change hosted agent settings | Client | | Delivery |
| UC-009-04 | Rotate public key | Client | | Delivery |
| UC-009-05 | View visitor conversations and usage | Client | | Delivery |
| UC-009-06 | Chat with hosted agent | Customer | Includes UC-004-08, UC-004-09; AI Provider | PublicChat |
| UC-009-07 | Download agent package | Client | | Delivery |
| UC-009-08 | Write review | Client, Builder | | Delivery |
| UC-009-09 | View reviews | User | | BuilderPublic |

Use case System (không có màn hình) **không cần prototype riêng**. Mục Prototype của nó ghi một câu: "No screen of its own; it runs inside UC-... (see the prototype there)."

## 4. Mẫu đặc tả use case

Dùng mẫu [docs/templates/use-case-specification.md](../templates/use-case-specification.md). Tóm tắt:

- Mỗi use case một heading `## UC-NNN-XX <Name>` kèm dòng `Performed by`. Các trường bên trong viết bằng **chữ đậm**, không dùng heading, để không phải thêm dòng `Performed by` cho từng trường.
- Đủ 8 trường đề bài yêu cầu: ID và tên, Actors, Description, Preconditions, Basic Flow, Alternative Flows, Postconditions, Special Requirements. Thêm **Relationships** (include/extend) và **Prototype**.
- **Alternative flows phải đủ mọi nhánh**, không chỉ nhánh hay gặp. Cách tìm: với mỗi bước của basic flow, hỏi "dữ liệu sai thì sao, không có quyền thì sao, trạng thái không đúng thì sao, AI hoặc mạng lỗi thì sao, bấm hai lần thì sao". Mã lỗi lấy trong `openapi.yaml` (phần `responses` của endpoint) và `api-conventions.md`.
- Giữ bảng **Traceability** ở cuối file (file 002–005 đã có).
- Đặc tả mô tả cái **người dùng thấy**. Không viết tên bảng, tên hàm Python trong basic flow; để trong Traceability.

Nguồn để viết, theo thứ tự ưu tiên: tài liệu thiết kế (`docs/analysis-and-design/`), code đã merge (002–006), board UI, Vision Document. Nếu các nguồn lệch nhau, **tài liệu thiết kế thắng**; ghi `TODO:` và báo M1.

## 5. Prototype

Đề bài yêu cầu prototype làm bằng công cụ thiết kế, có ảnh cho **mọi màn hình** trong basic flow và alternative flow của từng use case.

- **Màn hình chính:** dùng board đã duyệt. Mở `docs/analysis-and-design/ui-design/boards/<Board>.dc.html` trong Chrome, chỉnh cửa sổ rộng 1440 px, chụp bằng DevTools (`Ctrl+Shift+P` → "Capture full size screenshot"). Có sẵn bản 1000 px ở `ui-design/previews/<Board>.png`, dùng được ngay.
- **Trạng thái khác (lỗi, rỗng, xác nhận, thành công):** board thường chỉ vẽ một trạng thái. Copy board ra thư mục tạm **ngoài repo**, sửa chữ hoặc thêm khối thông báo lỗi bằng đúng class có sẵn trong board, rồi chụp. Hoặc chụp app thật đang chạy cho các nhóm đã code (002–006, và 007 sau khi merge). Không tự vẽ style mới.
- **Tên file:** `uc-nnn-xx-<số bước>-<mô-tả>.png`, chữ thường, gạch nối, ví dụ `uc-005-05-01-compare-proposals.png`, `uc-005-05-a2-insufficient-balance.png`.
- **PNG, mỗi file dưới 1 MB.** Ảnh nặng thì chụp theo viewport thay vì full page, hoặc giảm còn 1000 px chiều ngang.
- **Không có dữ liệu cá nhân thật, mật khẩu, API key** trong ảnh. Dùng tài khoản seed (`client1@agentforge.test`, `builder1@agentforge.test`, `admin@agentforge.test`, mật khẩu là `SEED_PASSWORD` trong `.env`).
- Chèn ảnh vào mục **Prototype** của từng use case, mỗi ảnh một dòng caption:

  ```markdown
  ![Step 1 - Compare proposals](prototypes/005/uc-005-05-01-compare-proposals.png)
  *Figure 005-05-1: The client compares three proposals side by side (basic flow, step 1).*
  ```

## 6. Dòng Performed by và reviewer

Dưới **mọi** heading `##`, `###` của tài liệu nộp bài:

```markdown
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước
```

- Ghi theo dạng `M<n> - <Họ tên>` giống PA2.
- Reviewer là **M1 - Nguyễn Văn Toàn**. Riêng phần M1 làm thì reviewer là **M2 - Dương Văn Phước**.
- Sửa phần của người khác thì thêm tên mình vào `Edited by`, không xóa tên cũ.

## 7. Quy trình một task

1. Kéo task Jira sang **In Progress**.
2. Lấy code mới nhất và tạo nhánh:

   ```bash
   git switch main && git pull
   git switch -c <type>/AF-<id>-<mo-ta-ngan>     # docs/... cho tài liệu, feat/... cho code
   ```

3. Mở Claude Code (hoặc AI bạn dùng) **ở thư mục gốc repo** cho tài liệu, **ở `src/`** cho code và Spec Kit. Dán prompt mẫu trong file hướng dẫn của bạn.
4. **Đọc lại toàn bộ kết quả AI.** Bạn chịu trách nhiệm nội dung, không phải AI. Kiểm tra từng mã lỗi, trạng thái, con số với tài liệu nguồn.
5. Commit có mã Jira: `docs: write wallet use cases (AF-64)`, `feat: add admin user endpoints (AF-55)`.
6. Mở PR vào `main`, gán reviewer (M1; PR của M1 thì M2), kéo task sang **In Review**.
7. Sửa theo comment, M1 merge, kéo task sang **Done**.

**Ghi lại việc dùng AI ngay khi dùng** (tool, phiên bản, giờ, prompt, mục đích, phần AI viết, phần bạn tự sửa, ảnh chụp) và gửi M5 trước **10/11 tối**. M5 cần để viết AI Usage Report (AF-69). Ảnh chụp lưu ở `docs/management/evidence/ai-usage/ai-usage-pa3-m<n>-<số>.png`.

## 8. Checklist chung trước khi mở PR

- [ ] Nhánh đúng `<type>/AF-<id>-...`, commit có `(AF-<id>)`.
- [ ] Tiếng Anh, Markdown; dòng `Performed by` dưới mọi heading.
- [ ] Không còn `TODO:` hay `<...>` mà bạn trả lời được. `TODO:` còn lại thì liệt kê trong mô tả PR.
- [ ] Use case ID đúng mục 3, không tự đặt.
- [ ] Mermaid và bảng hiển thị đúng trên preview GitHub hoặc VS Code.
- [ ] Ảnh PNG dưới 1 MB, có caption, không có dữ liệu nhạy cảm.
- [ ] Code: `npm run lint && npm test` (frontend), `uv run ruff check . && uv run mypy app && uv run pytest` (backend) đều pass; ghi kết quả vào PR.
- [ ] Đã gửi ghi chú dùng AI cho M5.
