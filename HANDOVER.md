# HANDOVER

Trạng thái tức thời khi chuyển phiên hoặc chuyển AI. Quy tắc giữ và trả việc: [AGENTS.md](AGENTS.md), mục 12. Tiến độ: [PROGRESS.md](PROGRESS.md). Quyết định: [DECISIONS.md](DECISIONS.md).

Cập nhật: 2026-12-25, Claude Code

## Đang giữ việc

Claude Code | Issue #19 (backend), #20 (accuracy), #21 (frontend) | 2026-12-28 | không chạy QA prototype

<!-- Khi nhận việc, thay dòng trên bằng: công cụ | phạm vi file | giờ bắt đầu | có đang chạy QA không -->

## Trạng thái của nhánh này

| Mục | Giá trị |
| :--- | :--- |
| Branch | `feature/17-fastapi-sqlite`, Issue [#17](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/issues/17), PR [#18](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/18) |
| Thứ tự merge | [#14](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/14) → [#16](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/16) → #18. Sau mỗi lần merge, đổi base của PR kế tiếp sang `main` |
| Chưa commit | Không có. `SBO_VISUAL_REVIEW.zip` là file riêng của PO: không commit, không xóa |

## Đã xong

Backend chạy từ đầu đến cuối: 14 endpoint, SQLite, dòng lệnh, demo 14 bước, CI. Cách chạy, cấu trúc, số đo và giới hạn: [backend/README.md](backend/README.md).

## Việc tiếp theo

1. PO review và merge ba PR theo thứ tự trên.
2. Giao diện web: chờ PO chốt P-28 (framework) và P-37 (hướng thị giác).
3. Đọc văn bản, URL và AI local: chờ P-11, P-12.

## Blocker

- Claude Code không cài được thư viện và không gọi được localhost trên máy PO, nên phần API chỉ được chạy trên GitHub Actions (B-04).

## Đối chiếu khi tiếp quản

```bash
git status --short && git branch --show-current && git log --oneline -8
cd backend && PYTHONPATH=src python3 -m unittest
gh run list --branch feature/17-fastapi-sqlite --limit 3
```

Kết quả lệch với bảng trên thì tin Git và sửa lại file này.
