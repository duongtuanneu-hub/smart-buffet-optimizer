# HANDOVER

Trạng thái tức thời khi chuyển phiên hoặc chuyển AI. Quy tắc giữ và trả việc: [AGENTS.md](AGENTS.md), mục 12. Tiến độ: [PROGRESS.md](PROGRESS.md). Quyết định: [DECISIONS.md](DECISIONS.md).

Cập nhật: 2026-12-25, Claude Code

## Đang giữ việc

Không có.

<!-- Khi nhận việc, thay dòng trên bằng: công cụ | phạm vi file | giờ bắt đầu | có đang chạy QA không -->

## Trạng thái của nhánh này

| Mục | Giá trị |
| :--- | :--- |
| Branch | `feature/15-python-core`, Issue [#15](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/issues/15) |
| Base | `feature/13-interactive-prototypes` (PR [#14](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/14)). Merge #14 trước, rồi đổi base của PR này sang `main` |
| Chưa commit | Không có. `SBO_VISUAL_REVIEW.zip` là file riêng của PO: không commit, không xóa |

## Đã xong

Lõi Python ở `backend/`, chạy từ đầu đến cuối qua dòng lệnh. Cách chạy và cấu trúc: [backend/README.md](backend/README.md).

## Việc tiếp theo

1. PO duyệt [đề xuất kiến trúc và API](docs/03_ARCHITECTURE_AND_API_PROPOSAL.md).
2. Làm nơi lưu SQLite, lệnh sửa thực đơn, rồi API. Chưa viết phần nào trước khi có duyệt.

## Blocker

- API và database chờ PO duyệt P-09, P-14, P-15, P-19.
- Chờ PO gửi nội dung bốn quyết định P-40 và mô tả Premium Minimalism (P-37): PO đã nhắc tới, repo chưa có.

## Đối chiếu khi tiếp quản

```bash
git status --short && git branch --show-current && git log --oneline -8
cd backend && PYTHONPATH=src python3 -m unittest
```

Kết quả lệch với bảng trên thì tin Git và sửa lại file này.
