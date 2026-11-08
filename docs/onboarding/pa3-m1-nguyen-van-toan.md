# Onboarding PA3 - M1 - Nguyễn Văn Toàn

Hướng dẫn riêng cho M1 trong Sprint 3 (PA3), 08/11 – 11/11/2026. Quy ước chung của cả nhóm (vị trí file, danh sách use case, mẫu đặc tả, cách làm prototype, quy trình PR) nằm ở [pa3-common.md](pa3-common.md). Đây là tài liệu nội bộ, không nộp.

## 1. Vai trò

- **Vai trò:** Team Lead / Scrum Master, kiêm backend 007 phần báo cáo và giao dịch.
- **Review và merge mọi PR** của M2–M5. PR của bạn do **M2 review**.
- Giữ danh sách use case ở `pa3-common.md` mục 3. Ai báo thiếu hay sai thì bạn sửa file đó và báo nhóm chat.
- Điều phối hai mốc gấp: AF-54 (Spec Kit) phải merge trước trưa 09/11; mọi code và đặc tả merge trong 10/11.

## 2. Task

| Jira | Việc | Kết quả | Reviewer | Start | Due |
|---|---|---|---|---|---|
| AF-56 | Backend 007: báo cáo, xử lý báo cáo, giao dịch | Code trong `src/backend/app/modules/admin/` | M2 | 08/11 | 10/11 |
| AF-60 | Sửa Project Plan, cập nhật lịch | `docs/requirements/pa3/project-plan.md` | M2 | 08/11 | 09/11 |
| AF-68 | Quay video demo 007 có thuyết minh | Link YouTube (Unlisted) | M2 | 11/11 | 11/11 |
| AF-72 | Xuất git log, đóng gói `PA3-Group10.zip`, nộp | File zip | M2 | 11/11 | 11/11 |

## 3. AF-60: Project Plan

### Đọc trước

- Đề bài mục A: sửa cho rõ và chi tiết hơn, cập nhật lịch và thông tin mới. **Bắt buộc có `Changes.md`** (M5 viết từ danh sách thay đổi của bạn).
- `docs/requirements/pa2/project-plan.md` (bản gốc), `docs/management/sprint-3/sprint-planning.md`.

### Làm thế nào

1. Nhánh `docs/AF-60-project-plan-pa3`. Copy rồi commit riêng bước copy:

   ```bash
   mkdir -p docs/requirements/pa3 && cp docs/requirements/pa2/project-plan.md docs/requirements/pa3/
   ```

2. Chạy prompt mẫu 7.1. Những chỗ phải sửa:
   - Dòng `Project Assignment` thành PA3-2026.
   - **4.3 Schedule:** Sprint 3 thực tế 08/11 – 11/11; dời Sprint 4, Sprint 5 nếu cần (hỏi lịch nộp PA4, PA5 thật).
   - **4.3 kế hoạch theo sprint:** PA3 thực tế làm 007 bằng Spec Kit; 002–006 đã code xong trước PA3 (không dùng Spec Kit). Sửa dòng Sprint 3, 4, 5 cho khớp.
   - **4.2:** thêm bảng task Sprint 3 (AF-54 đến AF-72), lấy từ `sprint-planning.md`.
   - **3.2 Risk Management:** thêm rủi ro đã gặp (sprint ngắn 4 ngày, 007 phụ thuộc 002–006) và cách xử lý.
   - **4.4 Build Plan:** cập nhật theo những gì đã build thật (lịch sử merge trên GitHub).
3. Gửi danh sách thay đổi cho M5 **trước tối 09/11**.

### Đạt yêu cầu khi

- Lịch khớp Jira và `sprint-planning.md`. Không còn mốc đã qua mà ghi "Planned".
- Danh sách thay đổi đã gửi M5.

## 4. AF-56: Backend 007 phần báo cáo và giao dịch

### Đọc trước

- [code/007-admin.md](code/007-admin.md) mục 7.3, Prompt Plan (hai transaction "Report" và "Resolve"), Test bắt buộc.
- `docs/analysis-and-design/modules.md` mục 7, `sequence-diagrams.md` mục 6, `state-machines.md` mục 4 (`DISPUTED`) và mục 8.
- Hàm đã có: `ProjectService.open_dispute`, `resolve_dispute` trong `src/backend/app/modules/proposals/service.py`; `WalletService.list_all_transactions` trong `wallet/service.py`.
- `src/specs/007-administration/` sau khi AF-54 merge: nhóm task "AF-56 ..." trong `tasks.md`.

### Làm thế nào

1. Đợi AF-54 merge, và tốt nhất đợi PR đầu của M2 (AF-55, có migration và router) merge để không conflict. Nhánh `feat/AF-56-admin-reports`.
2. Mở Claude Code ở `src/`, chạy prompt mẫu 7.2.
3. Chạy đủ lệnh kiểm tra ở `code/README.md` Bước 5, ghi kết quả vào PR, gán M2 review.

### Đạt yêu cầu khi

- 4 endpoint: `POST /projects/{id}/reports`, `GET /admin/reports`, `POST /admin/reports/{id}/resolve`, `GET /admin/transactions` đúng `openapi.yaml`.
- Test: người ngoài project `NOT_FOUND`; báo cáo thứ hai `REPORT_ALREADY_OPEN`; project `APPROVED` `PROJECT_INVALID_STATE`; `RELEASE`, `REFUND`, `DISMISS` đúng trạng thái và tiền; xử lý lần hai `REPORT_ALREADY_RESOLVED`; hai request đồng thời chỉ một cái thành công.

## 5. AF-68: Video demo 007

- Quay sau khi AF-55 đến AF-58 merge (tối 10/11 hoặc sáng 11/11), trên DB sạch: `docker compose down -v && docker compose up -d db`, migrate, seed.
- Kịch bản (theo `code/007-admin.md` mục 7.6): builder mới đăng ký → admin duyệt → builder gửi báo giá → client chọn builder (tiền bị giữ) → client báo cáo vi phạm → admin hoàn tiền → kiểm tra ví hai bên → admin khóa một user, user đó không đăng nhập được.
- Mở đầu 20–30 giây nói nhanh quy trình Spec Kit: mở `src/specs/007-administration/` cho thấy `spec.md`, `plan.md`, `tasks.md` đã tick.
- Thuyết minh tiếng Anh, 5–8 phút. Quay bằng OBS hoặc công cụ có sẵn. Không để lộ `.env`, mật khẩu, API key trên màn hình.
- Up YouTube chế độ **Unlisted**, dán link vào `docs/management/sprint-3/sprint-review.md` (báo M5) và vào bài nộp.

## 6. AF-72: Đóng gói và nộp

Làm chiều 11/11, sau khi M5 giao PDF. Đề bài yêu cầu: Markdown gốc, PDF, git log, source code **không có** `node_modules`, `venv`, thư mục build, artifact Spec Kit, link video. Tên thư mục `PA3-Group10`, nộp `PA3-Group10.zip`.

```bash
git switch main && git pull
OUT=submissions/PA3-Group10
mkdir -p $OUT/requirements $OUT/management $OUT/pdf

# Source code: chỉ file đã commit, nên không có node_modules, .venv, dist hay .env
git archive --format=tar --prefix=src/ HEAD:src | tar -x -C $OUT

# Tài liệu
cp -r docs/requirements/pa3 docs/requirements/use-cases $OUT/requirements/
cp -r docs/management/sprint-3 $OUT/management/
mkdir -p $OUT/management/evidence && cp -r docs/management/evidence/ai-usage $OUT/management/evidence/

# Git log
mkdir -p $OUT/management/evidence/git
git log --graph --date=short --pretty=format:'%h %ad %an %s' > $OUT/management/evidence/git/git-log.txt

# PDF từ M5 vào $OUT/pdf/, rồi nén
(cd submissions && zip -r PA3-Group10.zip PA3-Group10)
```

Kiểm tra trước khi nộp:

- [ ] `find submissions/PA3-Group10 -name node_modules -o -name .venv -o -name dist -o -name '.env'` không ra gì.
- [ ] Có `src/specs/007-administration/` trong gói.
- [ ] Có link video (trong `sprint-review.md` và một file `video-link.md` ở gốc gói).
- [ ] PDF mở được, Mermaid và ảnh hiện đúng.
- [ ] Không có secret: `grep -rIE 'sk-[A-Za-z0-9]{20,}|API_KEY=.+' submissions/PA3-Group10` không ra gì.

`submissions/` hiện chưa được commit (PA2 cũng vậy). Nếu muốn lưu gói vào repo thì mở PR riêng.

## 7. Prompt mẫu

### 7.1 Project Plan (AF-60)

```text
Read AGENTS.md, docs/requirements/pa3-2026-assignment.pdf Section A and docs/management/sprint-3/sprint-planning.md first.

Task: revise docs/requirements/pa3/project-plan.md (already copied from pa2/). The team decided not to wait for TA feedback.
1. Change the Project Assignment line to PA3-2026.
2. Section 4.3 Schedule: Sprint 3 ran 08/11/2026 - 11/11/2026. Update the sprint table status (Sprint 1 and 2 Done, Sprint 3 Active) and adjust Sprint 4 and 5 dates to <dates>.
3. Section 4.3 planned tasks: Sprint 3 delivered Administration (007) with Spec Kit; features 002 to 006 were implemented before PA3 without Spec Kit. Rewrite the Sprint 3, 4 and 5 rows to match what is done and what remains (008 Test Chat, 009 Delivery, testing).
4. Section 4.2: add a Sprint 3 task table (AF-54 to AF-72) copied from sprint-planning.md.
5. Section 3.2: add the risks met in Sprint 3 (a 4-day sprint; 007 depends on 002 to 006) with their mitigation.
6. Section 4.4: update the build plan to what was actually built, using git log --merges on main.
Rules:
- English. Keep each existing "Performed by" line; add "M1 - Nguyễn Văn Toàn" to "Edited by" of each changed section. Reviewed by for my sections is "M2 - Dương Văn Phước".
- No invented dates or facts. Unknown values become "TODO:".
- Do not edit docs/requirements/pa2/. Do not commit or push.
Output: the changes, then a change list (section, what changed, why) for M5's Changes.md.
```

### 7.2 Backend 007 (AF-56)

```text
SPECIFY_FEATURE_DIRECTORY=specs/007-administration

Read AGENTS.md, docs/onboarding/code/README.md and docs/onboarding/code/007-admin.md first, then specs/007-administration/plan.md and tasks.md.

/speckit-implement only the tasks in the phase titled "AF-56 ..." in tasks.md. Do not implement other phases.

Constraints:
- Only touch backend/app/modules/admin/ and backend/tests/modules/admin/. The violation_reports migration and router registration belong to AF-55; build on them.
- Report: ProjectService.require_member, REPORT_ALREADY_OPEN check, insert report OPEN, ProjectService.open_dispute, in one transaction.
- Resolve: lock the report row, REPORT_ALREADY_RESOLVED check, ProjectService.resolve_dispute(outcome), report RESOLVED with resolution, note and resolved_by, in one transaction.
- GET /admin/transactions calls WalletService.list_all_transactions. Never read other modules' tables.
- Endpoints match docs/analysis-and-design/api/openapi.yaml exactly; /admin/* uses require_roles("ADMIN").
- Tests from the "Test bắt buộc" list in 007-admin.md, including two concurrent resolves where only one succeeds.
- Tick each finished task in tasks.md.
Then run from src/backend: uv run alembic upgrade head, uv run python scripts/seed.py, uv run ruff check ., uv run ruff format --check ., uv run mypy app, uv run pytest. Report the results honestly. Do not commit or push.
```

## 8. Checklist riêng

- [ ] AF-54 merge trước trưa 09/11; báo M2, M3 bắt đầu code.
- [ ] Mọi PR của M2–M5 đã review trong ngày.
- [ ] AF-60 xong và danh sách thay đổi đã gửi M5 trước tối 09/11.
- [ ] Video Unlisted, có thuyết minh, link đã dán.
- [ ] Gói zip qua hết các bước kiểm tra ở mục 6.
- [ ] Jira đúng trạng thái thật khi đóng sprint.
