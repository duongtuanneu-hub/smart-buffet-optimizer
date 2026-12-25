# CLAUDE.md

Quy tắc làm việc của dự án nằm ở một nguồn chung cho mọi AI agent. Dòng dưới đây nạp nguyên văn file đó vào phiên Claude Code:

@AGENTS.md

## Riêng cho Claude Code

- **Trình duyệt:** sandbox không chạy được Chrome, Firefox hay Node (B-04 ở `PROGRESS.md`). Ghi BLOCKED hoặc NOT VERIFIED, nhờ PO chạy runner, rồi đọc báo cáo và ảnh trong `prototypes/qa/out/`.
- **`.git/config`:** sandbox chặn ghi nên không đặt được upstream. Việc này không ảnh hưởng tới commit và push.
- **Design (D-40):** dùng skill `frontend-design` của Anthropic.
