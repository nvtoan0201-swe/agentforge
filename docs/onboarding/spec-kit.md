# Spec Kit cho các coding agent

Repo dùng bộ tích hợp chính thức của [Spec Kit 1.2.2](https://github.com/github/spec-kit/tree/v1.2.2).
Project Spec Kit nằm trong `src/`. Các agent dùng chung constitution, template và tài liệu feature tại đây.

## Bắt đầu

Mở coding agent hoặc workspace IDE tại thư mục `src/`. Nếu vừa thêm cấu hình, mở lại phiên agent để nhận các skill mới.

| Agent | Cấu hình trong `src/` | Bắt đầu mô tả feature trong chat |
| --- | --- | --- |
| Claude Code | `.claude/skills/` | `/speckit-specify` |
| Codex | `.agents/skills/` | `$speckit-specify` |
| GitHub Copilot | `.github/skills/` | `/speckit-specify` |
| Cursor | `.cursor/skills/` | `/speckit-specify` |
| Gemini CLI | `.gemini/commands/` | `/speckit.specify` |
| OpenCode | `.opencode/commands/` | `/speckit.specify` |
| Kimi Code | `.kimi-code/skills/` | `/skill:speckit-specify` |

Sau bước specify, tiếp tục với clarify nếu cần, rồi plan → tasks → analyze → implement. Dùng cách viết lệnh tương ứng với agent đang chạy.

Claude vẫn là integration mặc định của CLI. Khi cần dùng workflow CLI hoặc thêm extension cho agent khác, chọn agent đó từ `src/`, ví dụ:

```bash
cd src
uvx --from specify-cli==1.2.2 specify integration use codex
```

## Các integration có sẵn

41 integration được lưu trực tiếp trong repo:

```text
agy, alquimia, amp, auggie, bob, claude, cline, codebuddy, codex,
command-code, copilot, cursor-agent, devin, docker-agent, droid, dsh,
firebender, forge, gemini, generic, goose, grok, junie, kilocode, kimi,
kiro-cli, lingma, mcode, muse, omp, opencode, pi, qodercli, qwen,
rovodev, shai, tabnine, trae, vibe, zcode, zed
```

Integration `generic` cung cấp các prompt Markdown tại `src/.specify/commands/` cho agent chưa có tích hợp riêng. Mở file tương ứng với bước cần làm và yêu cầu agent thực hiện từ `src/`.

Các file này cấu hình Spec Kit; từng thành viên cài và đăng nhập ứng dụng agent mình sử dụng.

## Kiểm tra hoặc bổ sung cấu hình

Từ thư mục gốc repo, dùng [uv](https://docs.astral.sh/uv/) để chạy script với đúng phiên bản CLI và thư viện:

```bash
uv run scripts/setup-speckit.py --check
uv run scripts/setup-speckit.py
```

Lệnh đầu kiểm tra integration, manifest, hash file và quyền sở hữu skill dùng chung. Lệnh sau bổ sung các integration còn thiếu; script dừng nếu phát hiện file được quản lý đã bị sửa.

Script giữ constitution và lựa chọn integration mặc định hiện tại. Lần chạy đầu cần mạng để tải `specify-cli==1.2.2`.

## Skill dùng chung

Antigravity (`agy`), Codex, Docker Agent, Muse và Zed cùng đọc `.agents/skills/`. Bộ file tại đây được tạo bằng renderer chính thức của Codex; các ví dụ `$speckit-*` trong nội dung tương ứng với skill `speckit-*`. Trên các agent còn lại, gọi cùng skill bằng cú pháp native của agent, ví dụ `/speckit-specify`.

Các manifest đánh dấu 10 file này là `shared` và ghi cùng hash. Gỡ một integration sẽ giữ lại skill dùng chung. Sau khi gỡ hoặc nâng cấp riêng một integration, chạy lại script setup để bổ sung integration thiếu và kiểm tra tính nhất quán. Nếu nâng cấp làm thay đổi nội dung skill dùng chung, xem lại các file và manifest trước khi tiếp tục.

Spec Kit 1.2.2 chưa đánh dấu tất cả tổ hợp agent là an toàn khi cài đồng thời. Vì vậy, `specify integration status` vẫn trả mã lỗi với `unsafe-multi-install` và báo `managed-file-collision` cho `.agents/skills/`. Đây là giới hạn của cấu hình cài tất cả agent. Script kiểm tra riêng hash và các đường dẫn dùng chung; nó không xác nhận đã chạy thử mọi ứng dụng agent.

## Hermes Agent

Hermes là integration thứ 42. Trình cài chính thức đặt skill tại `~/.hermes/skills/`, nên các file global không đi theo Git. Mỗi máy dùng Hermes cần chạy một lần:

```bash
uv run scripts/setup-speckit.py --include-global
uv run scripts/setup-speckit.py --check --include-global
```

Tùy chọn `--include-global` ghi skill vào thư mục người dùng và đăng ký Hermes trong project. Script kiểm tra trước và dừng nếu file Hermes có sẵn khác với bản sẽ được tạo. Chạy Hermes từ `src/` để các đường dẫn `.specify/` trong skill trỏ đúng project.
