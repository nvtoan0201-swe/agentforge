# 006 – Agent Configuration (no-code)

**Mục tiêu:** builder dựng agent cho project mà không cần code: chọn template, điền instructions, mẫu trả lời, luật chuyển người thật (handoff), API action có mock response, chia agent thành skill; lưu skill vào thư viện để dùng lại; hai bên upload tài liệu để agent tra cứu; builder nộp version (không sửa được sau khi nộp). Feature này cũng làm **agent runtime**, phần lõi mà test chat (008), hosted agent và runner (009) dùng chung.

**Module:** `agents` · **Branch:** `feat/AF-<id>-agent-configuration`

Quy trình chung xem [README.md](README.md).

> Feature lớn nhất. Nên tách làm 2–3 PR trên cùng branch task: (a) DB, schema, template, draft, version, skill; (b) tài liệu và tìm kiếm; (c) runtime. Runtime (6.6) nằm trên **đường găng** của 008 và 009.

## Trạng thái và quyết định khi triển khai

Feature đã được code trên branch `feat/agent-configuration` (2026-11-04). Những điểm tài liệu thiết kế chưa nói rõ được chốt như sau; 008 và 009 dựa vào chúng:

- **File trong module:** ngoài các file chuẩn có `config_schema.py` (`AgentConfig`), `documents.py` (đọc chữ, cắt chunk, làm sạch tên file), `rules.py` (quyền project, kiểm tra cấu hình, copy tài liệu), `workspace_service.py`, `document_service.py`, `library_service.py`. Module khác chỉ dùng `service.py`.
- **Draft rỗng** có `name = "Untitled agent"` và `instructions` rỗng. Draft được phép thiếu `instructions`; nộp version thì bắt buộc (`AGENT_CONFIG_INVALID`, field `config.instructions`).
- **Template** không được tham chiếu tài liệu (`documentIds` của agent và skill phải rỗng), vì tài liệu thuộc từng project.
- **Draft** chỉ được tham chiếu tài liệu chưa xóa của chính project; sai thì `AGENT_CONFIG_INVALID` chỉ đúng đường dẫn, ví dụ `config.skills[0].documentIds[0]`.
- **Upload** commit transaction trước khi trả response, vì background task đọc dòng `documents` bằng session riêng. Lỗi đọc file hoặc lỗi embedding đều chuyển tài liệu sang `FAILED`.
- **Tìm kiếm** bật `hnsw.iterative_scan = strict_order` (pgvector 0.8) để lọc theo tài liệu của version mà vẫn đủ `top_k`.
- **Xóa skill trong thư viện** xóa hẳn tài liệu và file của thư viện; project đã import vẫn giữ bản copy riêng. `AGENT_DOCUMENT_IN_USE` chưa dùng vì xóa tài liệu project là soft delete.
- **Handler sự kiện** khóa version mới nhất; nếu version không ở trạng thái nguồn thì ném `PROJECT_INVALID_STATE` (không có version thì `AGENT_NO_VERSION`) để rollback transition của project.
- **`AgentRuntime(chat_model=None, knowledge=None)`** và **`KnowledgeService(embedder=None)`** nhận model/embedder để test; mặc định dùng `shared/ai`. Model trả JSON sai giao thức thì `AI_PROVIDER_ERROR`. `mode="LIVE"` ném `NotImplementedError` cho 009.
- **Trang `/projects/:id/agent`** mở cho cả client: builder thấy trình chỉnh sửa, client chỉ xem các version đã nộp (`?version=N`). `frontend-architecture.md` mục 3 đã cập nhật.
- **Seed** dùng ID project UUIDv5 `agentforge:project:client2-builder1` và `agentforge:project:client1-builder2` (`data-model.md` mục 6); seed `proposals` (005) phải tạo project với đúng các ID này.
- **Test:** `backend/tests/modules/agents/`, `backend/tests/shared/ai/test_agent_core.py`, `frontend/tests/modules/agents/`; test plan ở `docs/test/006-agents-tests.md`. Test tìm kiếm theo nghĩa dùng model thật (tự tải lần đầu).

## Đọc trước

- [data-model.md](../../analysis-and-design/data-model.md): mục 3.4 (bảng agents), **mục 5 (`AgentConfig` và giới hạn từng trường)**, mục 6 (seed)
- [architecture.md](../../analysis-and-design/architecture.md): **mục 5 và 5.1 (runtime rules, giao thức JSON, prompt)**, 5.2 (package dùng `agent_core.py`), ADR-004 (embedding, chunk), ADR-008, ADR-009
- [state-machines.md](../../analysis-and-design/state-machines.md): mục 4 (nộp version), mục 5 (version, document)
- [modules.md](../../analysis-and-design/modules.md): mục 5.4 (`AgentService`, `KnowledgeService`, `AgentRuntime`), mục 6 (`AgentVersionSubmitted`)
- [sequence-diagrams.md](../../analysis-and-design/sequence-diagrams.md): mục 4 (nộp version), mục 5 (test chat, để hiểu runtime được gọi thế nào)
- [auth-and-permissions.md](../../analysis-and-design/auth-and-permissions.md): mục 3.3
- [api-conventions.md](../../analysis-and-design/api-conventions.md): mã `AGENT_*`, `SKILL_*`, `TEMPLATE_*`, `FILE_TOO_LARGE`, `UNSUPPORTED_FILE_TYPE`
- `openapi.yaml`: tag `agents`, schema `AgentConfig`, `AgentWorkspace`, `AgentVersion`, `Document`, `LibrarySkill`, `AgentTemplate`

## Phạm vi

| Loại | Nội dung |
|---|---|
| Bảng | `agent_templates`, `agents`, `agent_versions`, `documents`, `document_chunks`, `library_skills` |
| Endpoint (16) | `/templates` (GET, POST), `/templates/{id}` (GET, PATCH); `GET /projects/{id}/agent`, `PUT .../agent/draft`, `POST .../agent/skills/import`, `POST .../agent/submit`, `GET .../agent/versions/{no}`; `/projects/{id}/documents` (GET, POST), `DELETE .../documents/{docId}`; `/skills` (GET, POST), `/skills/{id}` (GET, DELETE) |
| Trang | `/projects/:id/agent`, `/projects/:id/documents`, `/skills` (trang `/admin/templates` thuộc 007 nhưng gọi endpoint của module này) |
| Cung cấp cho module khác | `AgentService` (`get_latest_version`, `get_version`, `get_document_files`), `KnowledgeService.search`, `AgentRuntime.answer` |
| Code dùng chung | `shared/ai/agent_core.py` (khung có từ 001, 6.6 viết nội dung) |
| Event phát ra | `AgentVersionSubmitted` |
| Event nhận | `ProjectChangesRequested` → đánh dấu version mới nhất `CHANGES_REQUESTED`; `ProjectApproved` → đánh dấu version mới nhất `APPROVED` |
| Dùng của module khác | `ProjectService` (`require_member`, `get_project`, `mark_submitted`), `BuilderService.require_approved_builder`, `shared/ai`, `shared/storage` |

> **Agent rỗng:** `proposals` không gọi `agents`, nên lần đầu builder mở `GET /projects/{id}/agent` thì module này tự tạo dòng `agents` với draft rỗng (`state-machines.md` mục 4).

## Yêu cầu triển khai

```text
Feature: No-code agent configuration, knowledge documents and the agent runtime.

After a client selects a builder, the builder configures the client's AI agent through forms, without writing code. The configuration is a declarative document; the platform never runs code written by builders.

User stories:
1. As an approved builder, I start the agent of my project from a template or from scratch.
2. As a builder, I fill in the agent's name, description and instructions, add sample question–answer pairs, define handoff rules (a condition and the message shown when a human should take over), and define API actions (name, when to use, HTTPS URL, GET or POST, parameters and a mock response used during testing).
3. As a builder, I split the agent into skills; each skill has a name, "when to use", its own instructions, documents and actions, and is used only when a question matches it.
4. As a builder, I save a skill to my personal library with its documents, and import a library skill into another project.
5. As a client or builder of the project, I upload documents (PDF, DOCX, TXT, MD; at most 10 MB each; at most 20 per project) and see when each one is ready to be searched or has failed. Documents in Vietnamese and English must both be searchable by meaning.
6. As a builder, I save an incomplete draft at any time, and submit the draft as a new numbered version when it is valid and all its documents are ready. Submitted versions never change; the client can view every version.
7. As an administrator, I create, edit and deactivate templates (screens in feature 007).
8. The platform can answer one question with a given version: pick the matching skill, find the most relevant document passages, answer only from the configuration and those passages with citations, use an action's mock response when needed (at most two actions per question), and reply with the handoff message when a handoff rule applies.

Out of scope: the test chat screen (feature 008), live API calls and hosted agents (feature 009).
```

## Ràng buộc kỹ thuật

```text
Follow AGENTS.md and the project constitution.
Design documents (fixed): ../docs/analysis-and-design/data-model.md Sections 3.4, 5 and 6; architecture.md Sections 5, 5.1, 5.2, ADR-004, ADR-008 and ADR-009; state-machines.md Sections 4 and 5; modules.md Sections 5.4 and 6; sequence-diagrams.md Sections 4 and 5; auth-and-permissions.md Section 3.3; api-conventions.md; the agents tag and AgentConfig schema of api/openapi.yaml.

Constraints:
- Module agents only (backend/app/modules/agents/, its tests, frontend/src/modules/agents/, migrations "agents: ..."), plus the content of shared/ai/agent_core.py whose skeleton exists from feature 001.
- AgentConfig as a Pydantic model with every limit of data-model.md Section 5; validate drafts (may be incomplete), versions (must be complete) and templates.
- Create the agents row lazily on the first GET /projects/{id}/agent. Submit: lock the agent row, validate, require all referenced documents READY, insert agent_versions (version_no + 1, config copied and never updated), call ProjectService.mark_submitted, publish AgentVersionSubmitted, all in one transaction.
- Documents: store files through shared/storage; insert status PROCESSING; a FastAPI background task extracts text (pypdf, python-docx, plain text), splits into chunks of about 400 characters with 80 overlap, embeds with shared/ai Embedder (384 dimensions), stores document_chunks, then READY or FAILED. Soft delete only.
- KnowledgeService.search: cosine search with pgvector over the version's documents (agent level plus the selected skill), top_k=8.
- agent_core.py: implement exactly the steps, prompt order, JSON protocol, action validation, 2-action limit, handoff and limits of architecture.md Section 5.1, importing only the standard library and the ChatModel protocol. AgentRuntime.answer wraps it with KnowledgeService and an action executor; implement mode TEST (mock responses) now and leave mode LIVE raising NotImplementedError for feature 009.
- Replace the agents stub. No new libraries; no agent framework (ADR-008).
- Register synchronous handlers for `ProjectChangesRequested` and `ProjectApproved`. Each handler locks the latest version row, verifies that the project transition matches its source state, and updates only `agent_versions.status`. Handler failure must roll back the project transaction.
- Frontend: the agent editor is a form page with sections (General, Instructions, Sample answers, Handoff rules, API actions, Skills) using React Hook Form + Zod schemas mirroring AgentConfig; documents page with FileDrop and status polling; skills library as a list page.
```

## Các việc

### 6.0 Thiết kế màn hình 🟡
- `/projects/:id/agent`: trang dài chia khu (General, Instructions, Sample answers, Handoff rules, API actions, Skills), mỗi khu thêm, sửa, xóa mục; chọn template khi agent rỗng; danh sách version đã nộp; nút lưu nháp, nút nộp version (`ConfirmDialog`); lỗi validate hiện đúng trường.
- Form API action: tên, mô tả khi nào dùng, URL HTTPS, GET hoặc POST, bảng tham số, mock response (ô JSON).
- `/projects/:id/documents`: kéo thả upload, bảng tài liệu với trạng thái `PROCESSING`/`READY`/`FAILED`.
- `/skills`: danh sách skill trong thư viện, xem, xóa.
- Phác cả giao diện cho client (chỉ xem version, upload tài liệu).

### 6.1 Database 🟢
- Migration `agents: create agent tables`: 6 bảng theo `data-model.md` mục 3.4; `CHECK` chỉ một trong `project_id`/`library_skill_id`; `vector(384)` và index HNSW cosine; unique `(agent_id, version_no)`, unique `name` của template, unique `(builder_id, name)` của skill.
- Seed: template "FAQ Assistant" và "Customer Support Agent"; agent nháp cho project `IN_PROGRESS`; version `APPROVED` có một tài liệu `READY` (kèm chunk và vector) cho project `APPROVED`. Seed tính embedding thật bằng `Embedder` nên lần đầu sẽ tải model.

### 6.2 Backend schema cấu hình 🟡
- Model Pydantic `AgentConfig`, `Skill`, `ApiAction`, `HandoffRule`, `SampleAnswer` với mọi giới hạn ở `data-model.md` mục 5: key duy nhất, kebab-case, URL bắt đầu `https://`, `mockResponse` tối đa 20 KB, tối đa 10 skill, 10 action, 10 handoff, 20 sample answer.
- Hai mức validate: draft (cho phép thiếu, nhưng đúng kiểu) và version (đủ, `instructions` không rỗng).
- Lỗi trả `AGENT_CONFIG_INVALID` với `details` chỉ rõ đường dẫn trường.

### 6.3 Backend agent và template 🟡
- Template: builder đã duyệt thấy template đang bật; admin thấy tất cả, tạo, sửa, tắt (`TEMPLATE_NAME_TAKEN`).
- `GET /projects/{id}/agent`: tạo agent nếu chưa có; builder nhận draft, client nhận `draftConfig = null` cùng danh sách version.
- `PUT .../agent/draft`: chỉ builder thành viên, project `IN_PROGRESS` hoặc `REVISION_REQUESTED`.
- `POST .../agent/submit`: một transaction như mô tả trong mục **Ràng buộc kỹ thuật**; tài liệu chưa sẵn sàng thì `AGENT_DOCUMENT_NOT_READY`.
- `GET .../agent/versions/{no}`; `AgentService` thật.

### 6.4 Backend thư viện skill 🟢
- `POST /skills`: lưu một skill từ draft của project vào thư viện, copy tài liệu (`library_skill_id`); trùng tên thì `SKILL_NAME_TAKEN`.
- `GET /skills`, `GET /skills/{id}`, `DELETE /skills/{id}` (project đã import vẫn giữ bản copy).
- `POST .../agent/skills/import`: copy skill và tài liệu vào draft; trùng key hoặc quá 10 skill thì `AGENT_CONFIG_INVALID`; quá 20 tài liệu thì `AGENT_DOCUMENT_LIMIT`.

### 6.5 Backend tài liệu và tìm kiếm 🔴
- Upload: kiểm tra loại file (`UNSUPPORTED_FILE_TYPE`), cỡ file (`FILE_TOO_LARGE`), số lượng (`AGENT_DOCUMENT_LIMIT`); làm sạch tên file; lưu qua `shared/storage`; tính `sha256`.
- Background task: đọc chữ, cắt chunk khoảng 400 ký tự (overlap 80), embed theo lô, ghi `document_chunks`, đổi trạng thái. File không đọc được thì `FAILED`.
- Xóa: soft delete; gỡ khỏi draft; client chỉ xóa được tài liệu mình upload.
- `KnowledgeService.search(version_id, query, skill_key, top_k=8)`: embed câu hỏi, tìm cosine trong tài liệu của version (cấp agent và skill được chọn), trả chunk kèm tên tài liệu.

### 6.6 Backend agent runtime 🔴
- Viết `shared/ai/agent_core.py` đúng `architecture.md` mục 5.1:
  - Chọn skill (chỉ khi có skill), trả `{"skillKey": ...}`; key lạ thì coi như `null`.
  - Dựng prompt theo đúng thứ tự trong bảng mục 5.1; chunk gắn nhãn `K1`–`K8`; 10 lượt hội thoại gần nhất.
  - Bước trả lời trả một trong hai JSON: `action` hoặc `answer`.
  - Vòng action: kiểm tra `actionKey` và tham số, chạy executor, cắt kết quả 4.000 ký tự, tối đa 2 action; sau đó gọi một lần không có action.
  - Handoff: thay nội dung bằng tin nhắn của luật.
  - `usedChunks` không tồn tại thì bỏ; phần còn lại thành citation.
- `AgentRuntime.answer(version_id, history, question, mode)`: ghép `agent_core` với `KnowledgeService` và executor. `TEST` trả `mockResponse`, không gọi HTTP. `LIVE` để `NotImplementedError` (009 làm).
- Prompt nền tảng (platform rules) viết tiếng Anh, yêu cầu trả lời cùng ngôn ngữ với câu hỏi.

### 6.7 Frontend trình chỉnh sửa agent 🔴
- Form lớn với React Hook Form + Zod (schema Zod giống `AgentConfig`), các danh sách động (`useFieldArray`) cho sample answers, handoff, actions, skills; mỗi skill có danh sách action và tài liệu riêng.
- Ô `mockResponse` kiểm tra JSON hợp lệ ngay trên form.
- Lỗi `AGENT_CONFIG_INVALID` từ server gắn đúng vào trường (`applyServerErrors`).
- Cảnh báo khi rời trang mà chưa lưu.
- Client chỉ xem được version đã nộp (chế độ đọc).

### 6.8 Frontend tài liệu và thư viện skill 🟡
- `/projects/:id/documents`: `FileDrop`, kiểm tra loại và cỡ file trước khi gửi; tự hỏi lại server mỗi vài giây khi còn tài liệu `PROCESSING`.
- `/skills`: danh sách, xem chi tiết, xóa; nút "Save to library" và "Import from library" nằm trong trình chỉnh sửa agent.

## Test bắt buộc
- `AgentConfig`: mỗi giới hạn có ít nhất một test sai (URL `http://`, key trùng, quá số lượng, mock quá 20 KB).
- Nộp version: thành công tạo version mới và gọi `mark_submitted`; tài liệu `PROCESSING` thì `AGENT_DOCUMENT_NOT_READY`; project `SUBMITTED` thì `PROJECT_INVALID_STATE`; version cũ không bị sửa.
- Upload: sai loại, quá cỡ, quá 20 file; background task đưa tài liệu từ `PROCESSING` sang `READY` (dùng file mẫu nhỏ) và sang `FAILED` (file hỏng).
- Tìm kiếm: câu hỏi gần nghĩa trả đúng chunk (một câu tiếng Việt, một câu tiếng Anh).
- Runtime bằng fake model: không có skill thì bỏ bước chọn skill; action hợp lệ dùng mock; action lạ hoặc tham số sai thì báo lỗi cho model và không gọi; dừng sau 2 action; handoff thay nội dung; citation chỉ gồm chunk tồn tại.
- Phân quyền: client không sửa được draft; người ngoài project thì `NOT_FOUND`.

## Lỗi hay gặp
- Cho model tự chọn URL hoặc header của action. URL luôn lấy từ cấu hình.
- Đưa nội dung tài liệu vào phần instruction của prompt. Phải đặt trong khối knowledge, coi là dữ liệu.
- Sửa `config` của version đã nộp.
- Chạy embedding trong request upload (chậm). Phải chạy ở background task.
- Import LangChain hay LlamaIndex. Bị cấm (ADR-008).
- `agent_core.py` import code của platform (DB, FastAPI). File này phải chạy được một mình trong runner.

## Checklist trước PR
- [x] 16 endpoint đúng `openapi.yaml`
- [x] `agent_core.py` chỉ import thư viện chuẩn và `ChatModel` protocol
- [ ] Runtime test bằng fake model pass; thử AI thật một lần nếu có key (fake model pass; chưa thử AI thật)
- [ ] Báo người làm 008 và 009 rằng `AgentRuntime` (TEST) đã có
