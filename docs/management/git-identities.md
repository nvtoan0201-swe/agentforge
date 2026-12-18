# Git Identity Mapping

**Course:** CS300 - CSC13002 - Introduction to Software Engineering  
**Team:** AgentForge (M1-M5)

## Purpose
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

Some members committed from several machines or with different Git settings, so the same person appears under more than one author name in the repository history. This document maps every author identity found in the history to the team member who owns it. The same mapping is stored in the `.mailmap` file at the repository root, so `git shortlog` and `git log --format=%aN` report each member under one name.

## Identity Table
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Member | Name | Git author name | Git author email |
|---|---|---|---|
| M1 | Nguyễn Văn Toàn | `nvtoan0201-swe` | `nvtoan0201@gmail.com` |
| M2 | Dương Văn Phước | `Dương Văn Phước` | `dvphuoc2437@clc.fitus.edu.vn` |
| M2 | Dương Văn Phước | `duovph` | `dvphuoc2437@clc.fitus.edu.vn` |
| M3 | Nguyễn Thế Phát | `Nguyễn Thế Phát` | `ntphat2432@clc.fitus.edu.vn` |
| M3 | Nguyễn Thế Phát | `tủn` | `tun2408@MacBook-Air-cua-tun.local` |
| M3 | Nguyễn Thế Phát | `tủn` | `tun2408@Mac.lan` |
| M4 | Nguyễn Minh Quân | `Nguyễn Minh Quân` | `nmquan2416@clc.fitus.edu.vn` |
| M5 | Bế Trọng Cường | `Ry12071011` | `betrongc@gmail.com` |
| M5 | Bế Trọng Cường | `BE TRONG CUONG` | `betrongc@gmail.com` |

## How to Verify
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

Run the command below from the repository root. Git reads `.mailmap` automatically and prints one line per member with their commit count across all branches.

```bash
git shortlog -sne --all
```

Without `.mailmap`, the same command lists each raw identity separately. Revision History tables in the project documents are generated with the mapped names.
