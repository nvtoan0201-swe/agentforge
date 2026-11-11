# Onboarding PA3 - M2 - Dương Văn Phước

Chào Phước, đây là hướng dẫn riêng cho bạn trong Sprint 3 (PA3), 08/11 – 11/11/2026. Quy ước chung của cả nhóm (vị trí file, danh sách use case, mẫu đặc tả, cách làm prototype, quy trình PR) nằm ở [pa3-common.md](pa3-common.md). **Đọc file đó trước.** Đây là tài liệu nội bộ, không nộp.

## 1. Vai trò của bạn

- **Vai trò:** Product / Requirements, kiêm backend 007 phần người dùng.
- Bạn giữ Vision Document và use-case model. Diagram của bạn là "bản đồ" mà M4, M5 đối chiếu khi viết đặc tả, nên **AF-62 phải merge 09/11**.
- Bạn là **reviewer cho mọi PR của M1** (AF-56, AF-60, AF-68, AF-72).

## 2. Task của bạn

| Jira | Việc | Kết quả | Reviewer | Start | Due |
|---|---|---|---|---|---|
| AF-55 | Backend 007: bảng `violation_reports`, endpoint admin cho builder và user | Code trong `src/backend/app/modules/admin/` | M1 | 08/11 | 10/11 |
| AF-59 | Sửa Vision Document | `docs/requirements/pa3/vision-document.md` | M1 | 08/11 | 09/11 |
| AF-62 | Use-case diagram bằng Mermaid | `docs/requirements/use-cases/use-case-model.md` | M1 | 08/11 | 09/11 |
| AF-63 | Đặc tả use case 002, 003 | `docs/requirements/use-cases/002-accounts.md`, `003-requests.md` | M1 | 09/11 | 10/11 |

Thứ tự đề xuất: sáng 09/11 làm AF-62 (dựa trên danh sách use case đã chốt) và AF-59. Chiều 09/11, khi AF-54 merge, làm AF-55 và mở PR sớm phần migration, router. Ngày 10/11 làm AF-63 và hoàn thiện AF-55.

## 3. AF-62: Use-case diagram

### Đọc trước

- [pa3-common.md](pa3-common.md) mục 3: danh sách use case, actor và quan hệ **đã chốt**. Diagram vẽ đúng bảng đó.
- Đề bài mục C: diagram phải có actor, use case, quan hệ include, extend, generalization, và **phủ mọi yêu cầu chức năng** trong Vision Document.
- `docs/requirements/pa2/vision-document.md` mục 5.

### Làm thế nào

Mermaid không có loại diagram use case riêng, nên dùng `flowchart LR`:

- Actor là node hình tròn: `Client(("Client"))`. Không dùng emoji, vì PDF xuất ra có thể lỗi font.
- Use case là node hình bầu dục: `UC00501(["UC-005-01 Submit proposal"])`.
- Ranh giới hệ thống là `subgraph AgentForge`.
- Liên kết actor–use case là đường thẳng: `Builder --- UC00501`.
- Include, extend là mũi tên nét đứt có nhãn: `UC00505 -.->|"«include»"| UC00405`, `UC00310 -.->|"«extend»"| UC00301`.
- Generalization là mũi tên rỗng: `Client --->|"generalizes"| User`. Có thể vẽ một diagram nhỏ riêng cho phần generalization.

Một diagram cho cả hệ thống sẽ quá rối với 74 use case. Chia thành **một diagram tổng quan** (actor và 8 nhóm chức năng) và **một diagram cho mỗi nhóm** (002 đến 009). Dưới mỗi diagram viết 2–3 câu giải thích.

Cuối file thêm bảng **coverage**: mỗi yêu cầu chức năng trong Vision Document (ID `FR-xx` bạn đặt ở AF-59) ứng với use case nào. Đây là bằng chứng cho yêu cầu "phủ mọi yêu cầu chức năng".

### Đạt yêu cầu khi

- Đủ 74 use case trong bảng mục 3, đúng ID, mỗi use case xuất hiện ít nhất một lần.
- Mọi diagram render được trên preview GitHub và khi xuất PDF (hỏi M5 cách xuất).
- Bảng coverage không có `FR-xx` nào trống.

## 4. AF-59: Sửa Vision Document

### Đọc trước

- Đề bài mục B: "Detail product functional and non-functional requirements, alternatives and competitors, user environments."
- Nhóm đã chốt **không chờ feedback của TA**. Bạn hoàn thiện các phần đề bài nêu và cập nhật những gì đã thay đổi từ PA2.
- `docs/requirements/pa2/vision-document.md` (bản gốc), `docs/onboarding/README.md` mục Định hướng sản phẩm, `docs/analysis-and-design/README.md`.

### Làm thế nào

1. Nhánh `docs/AF-59-vision-pa3`. Copy: `mkdir -p docs/requirements/pa3 && cp docs/requirements/pa2/vision-document.md docs/requirements/pa3/`. Commit riêng bước copy (`docs: copy vision document for PA3 (AF-59)`), để diff của PR chỉ còn phần sửa.
2. Đổi dòng `Project Assignment` thành PA3-2026.
3. **Yêu cầu chức năng:** thêm mục **5.11 Functional Requirements**: một bảng `FR-01`, `FR-02`... Mỗi dòng là một yêu cầu kiểm chứng được ("The system shall..."), cột nhóm chức năng (5.1–5.10). Lấy từ các đoạn mô tả trong mục 5 hiện có. Không thêm tính năng mới.
4. **Yêu cầu phi chức năng (mục 6):** mỗi yêu cầu phải đo được. Con số lấy từ tài liệu thiết kế (`architecture.md`, `api-conventions.md`, `auth-and-permissions.md`, `data-model.md`: giới hạn tài liệu, thời gian token, giới hạn chat...). Không có số thì ghi `TODO:`, không bịa.
5. **Alternatives and Competition (3.5):** giữ phần khảo sát hai sản phẩm. Thêm các lựa chọn khác mà khách hàng có, ở mức khái quát, ví dụ thuê freelancer qua chợ việc làm chung, tự làm chatbot bằng công cụ no-code, không làm gì. Không đưa số liệu hay tính năng của sản phẩm thật nếu không có nguồn.
6. **User Environment (3.3):** thêm chi tiết đã chốt trong thiết kế (ví dụ màn hình rộng 1440 px là chuẩn của board, app có giao diện điện thoại, chạy bằng Docker Compose khi demo). Lấy từ `ui-design/README.md` và `architecture.md`.
7. **Ghi lại mọi thay đổi** vào một danh sách ngắn (mục nào, đổi gì, vì sao) và gửi M5 **trước tối 09/11** để M5 viết `Changes.md` (AF-61).

### Đạt yêu cầu khi

- Bảng FR đủ để ghép với 74 use case (mỗi use case không phải System ứng với ít nhất một FR).
- Không có tính năng ngoài 8 nhóm chức năng; không có mục nào trong "Out of scope".
- Danh sách thay đổi đã gửi M5.

## 5. AF-63: Đặc tả use case 002, 003

### Đọc trước

- [pa3-common.md](pa3-common.md) mục 3 (UC-002-01 đến UC-003-10) và mục 4.
- Mẫu: [docs/templates/use-case-specification.md](../templates/use-case-specification.md).
- File hiện có `docs/requirements/use-cases/002-accounts.md`, `003-requests.md`: đang ở dạng bảng một dòng mỗi use case. Bạn viết lại theo mẫu PA3, **giữ ID**, giữ bảng Traceability.
- Nguồn: [code/002-accounts.md](code/002-accounts.md), [code/003-requests.md](code/003-requests.md), `openapi.yaml` các path `/auth/...`, `/users/me`, `/builders/...`, `/requests...`, `state-machines.md`, code đã merge trong `src/backend/app/modules/accounts/`, `requests/`.
- Board: `Auth`, `Forgot`, `Account`, `BuilderProfileEdit`, `BuilderPublic`, `NewRequest`, `MyRequests`, `Feed`, `RequestDetail`.

### Làm thế nào

1. Nhánh `docs/AF-63-use-cases-002-003`. Mỗi file chạy prompt mẫu 7.3 một lần.
2. Kiểm tra kỹ: trong 002 đổi actor "Visitor" thành **Guest**. UC-002-11, UC-002-12 là use case System, included by UC-007-02, UC-007-01.
3. UC-003-01, UC-003-02, UC-003-10 có AI Provider. Viết đủ nhánh AI lỗi, AI trả về sai định dạng, client bỏ dở giữa chừng.
4. Đối chiếu từng mã lỗi với `openapi.yaml`. Ví dụ `AUTH_ACCOUNT_LOCKED` **đã bị bỏ** (PR #66): tài khoản bị khóa đăng nhập thì nhận lỗi giống sai mật khẩu.

### Đạt yêu cầu khi

- 22 use case (002: 12, 003: 10), đủ trường theo mẫu, alternative flow đủ nhánh.
- Mục Prototype để trống, giữ comment (M3 điền ở AF-66).

## 6. AF-55: Backend 007 phần người dùng

### Đọc trước

- [code/README.md](code/README.md): quy trình code, lệnh chạy, Definition of Done.
- [code/007-admin.md](code/007-admin.md) mục 7.1, 7.2, Test bắt buộc, Lỗi hay gặp.
- `src/specs/007-administration/` sau khi M4 merge AF-54: `plan.md` và nhóm task **"AF-55 ..."** trong `tasks.md`.

### Làm thế nào

1. Đợi AF-54 merge. `git switch main && git pull`, tạo nhánh `feat/AF-55-admin-users-builders`.
2. Mở Claude Code ở `src/`, chạy prompt mẫu 7.4.
3. Làm phase Setup (T001–T007) trước, mở thành một PR nhỏ riêng: M1 review phần `proposals` (vì bạn là owner), M3 review phần `accounts`. Sau đó chỉ làm task trong nhóm AF-55. M1 làm nhóm AF-56 cùng module, nên **merge sớm** (PR ngay khi có migration và router), để M1 không bị conflict ở `router.py` và migration.
4. Chạy đủ lệnh kiểm tra ở `code/README.md` Bước 5 và ghi kết quả vào PR.

### Đạt yêu cầu khi

- Migration `admin: create violation_reports` chạy được trên DB trống, seed vẫn chạy.
- 5 endpoint `GET /admin/builders`, `POST /admin/builders/{id}/approve`, `/reject`, `GET /admin/users`, `POST /admin/users/{id}/block`, `/unblock` đúng `openapi.yaml`, chỉ gọi `UserService`, `BuilderService`.
- Test: user không phải admin bị `FORBIDDEN`; khóa user thì refresh token bị thu hồi.

## 7. Prompt mẫu

### 7.1 Use-case diagram (AF-62)

```text
Read AGENTS.md and docs/onboarding/pa3-common.md Section 3 first.

Task: create docs/requirements/use-cases/use-case-model.md with Mermaid use-case diagrams for AgentForge.
Use exactly the actors, use cases (IDs and names) and relationships in the table of docs/onboarding/pa3-common.md Section 3. Do not add or rename anything.

Structure:
1. "Actors": one paragraph per actor (Guest, Client, Builder, Administrator, User as the general actor, Customer, AI Provider) and one generalization diagram (Client, Builder, Administrator generalize User).
2. "Overview": one diagram with the actors and the 8 functional groups as packages.
3. One section per functional group (002 to 009) with its own diagram: actors outside a subgraph named after the group, use cases as stadium nodes (["UC-NNN-XX Name"]), actor-to-use-case links as plain lines, «include» and «extend» as dotted arrows with the label. Use cases from other groups that are included appear as nodes too.
4. "Requirements coverage": a table mapping each FR-xx of docs/requirements/pa3/vision-document.md Section 5.11 to its use-case IDs. If that section does not exist yet, leave the table with TODO rows.
After each diagram, write 2 or 3 sentences that explain it.

Mermaid rules: flowchart LR, node IDs without dashes (UC00501), labels in double quotes, no HTML, no emoji. Check that every diagram parses.
English, Markdown. Under every ## and ### heading put "> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước".
Do not edit other files. Do not commit or push.
```

### 7.2 Vision Document (AF-59)

```text
Read AGENTS.md, the "Định hướng sản phẩm" section of docs/onboarding/README.md, and docs/requirements/pa3-2026-assignment.pdf Section B first.

Task: revise docs/requirements/pa3/vision-document.md (already copied from pa2/). The team decided not to wait for TA feedback; complete what Section B asks and update what changed since PA2.
1. Add Section 5.11 Functional Requirements: a table with FR-01, FR-02, ... Each row is one testable "The system shall ..." statement, with its feature section (5.1 to 5.10). Derive every row from the existing text of Section 5. Do not add features.
2. Section 6: make every non-functional requirement measurable. Take numbers only from docs/analysis-and-design/ (architecture.md, api-conventions.md, auth-and-permissions.md, data-model.md). If no number exists, write "TODO:".
3. Section 3.5: keep the survey of the two products. Add the general alternatives a client has (general freelance job boards, building a chatbot alone with a no-code tool, doing nothing) without naming numbers or features of real products that have no source.
4. Section 3.3: add the environment details fixed in docs/analysis-and-design/ui-design/README.md and architecture.md.
5. Change the Project Assignment line to PA3-2026.

Rules:
- English. Keep each existing "Performed by" line; add "M2 - Dương Văn Phước" to "Edited by" of every section you change. New sections get "> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước".
- Scope stays exactly the 8 functional groups and 2 AI features. Nothing from "Out of scope".
- Do not edit docs/requirements/pa2/. Do not commit or push.

Output: the changes, then a change list (section, what changed, why) that I will send to M5 for Changes.md.
```

### 7.3 Đặc tả use case (AF-63)

```text
Read AGENTS.md, docs/onboarding/pa3-common.md (Sections 3 and 4) and docs/templates/use-case-specification.md first.

Task: rewrite docs/requirements/use-cases/<002-accounts | 003-requests>.md in the PA3 format of the template. Keep every existing use-case ID and the Traceability table.
Use cases, with exact IDs, names, actors and relationships: the <002 | 003> rows of docs/onboarding/pa3-common.md Section 3. Rename the actor "Visitor" to "Guest".

Sources, in priority order (the design documents win when sources disagree):
- the current content of the file itself
- docs/analysis-and-design/api/openapi.yaml: <the /auth, /users/me, /builders paths | the /requests paths>
- docs/analysis-and-design/state-machines.md, data-model.md, api-conventions.md, auth-and-permissions.md
- docs/onboarding/code/<002-accounts.md | 003-requests.md>
- the merged code in src/backend/app/modules/<accounts | requests>/ and src/frontend/src/modules/<accounts | requests>/
- the boards <Auth, Forgot, Account, BuilderProfileEdit, BuilderPublic | NewRequest, MyRequests, Feed, RequestDetail> in docs/analysis-and-design/ui-design/boards/

Rules:
- English, Markdown. Under every ## heading put "> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước".
- Basic flow: numbered steps alternating actor and system, describing what the user sees. No table or function names in the flow.
- Alternative flows: every branch, not only the common ones. For each step ask: invalid input, no permission, wrong state, limit reached, AI or network failure, duplicate submit. Name them A1, A2, ... with start step and end.
- Every error code, state and limit must exist in the sources. AUTH_ACCOUNT_LOCKED was removed; a locked account gets the same error as a wrong password. If a detail is missing, write "TODO:".
- System use cases are short and say which use case includes them.
- Leave the Prototype block as the template's HTML comment.
- Do not edit other files. Do not commit or push.

Output: the file, then a list of every TODO and every disagreement between sources.
```

### 7.4 Backend 007 (AF-55)

```text
SPECIFY_FEATURE_DIRECTORY=specs/007-administration

Read AGENTS.md, docs/onboarding/code/README.md and docs/onboarding/code/007-admin.md first, then specs/007-administration/plan.md and tasks.md.

/speckit-implement only the tasks in the phase titled "AF-55 ..." in tasks.md (and the shared setup tasks if they are not done yet). Do not implement tasks of other phases.

Constraints:
- Only touch backend/app/modules/admin/, backend/tests/modules/admin/ and the migration "admin: create violation_reports". Exception for the setup tasks T001–T007 only: also backend/app/modules/proposals/service.py, backend/app/modules/accounts/service.py, their tests and docs/analysis-and-design/modules.md Sections 5.1 and 5.3.
- Call UserService and BuilderService from accounts; never read the users or builder_profiles tables.
- Every endpoint uses require_roles("ADMIN") and matches docs/analysis-and-design/api/openapi.yaml exactly.
- Tick each finished task in tasks.md.
After coding, run from src/backend: uv run alembic upgrade head, uv run python scripts/seed.py, uv run ruff check ., uv run ruff format --check ., uv run mypy app, uv run pytest. Report the results honestly. Do not commit or push.
```

## 8. Checklist riêng

- [ ] Diagram đủ 74 use case, render được, có bảng coverage.
- [ ] Vision có mục 5.11, danh sách thay đổi đã gửi M5 trước tối 09/11.
- [ ] 002, 003 giữ ID, đổi Visitor thành Guest, không còn `AUTH_ACCOUNT_LOCKED`.
- [ ] AF-55 merge sớm để M1 không conflict.
- [ ] Đã review các PR của M1.
- [ ] Checklist chung ở [pa3-common.md](pa3-common.md) mục 8.
