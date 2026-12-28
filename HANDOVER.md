# HANDOVER

Trạng thái tức thời khi chuyển phiên hoặc chuyển AI. Quy tắc giữ và trả việc: [AGENTS.md](AGENTS.md), mục 12. Tiến độ: [PROGRESS.md](PROGRESS.md). Quyết định: [DECISIONS.md](DECISIONS.md).

Cập nhật: 2026-12-28, Claude Code

## Đang giữ việc

Claude Code | `docs/accuracy/`, `backend/accuracy/`, test tương ứng, tài liệu trạng thái, Issue #25 | 2026-12-28 | không chạy QA

<!-- Khi nhận việc, thay dòng trên bằng: công cụ | phạm vi file | giờ bắt đầu | có đang chạy QA không -->

## Trạng thái của nhánh này

| Mục | Giá trị |
| :--- | :--- |
| Branch | `feature/21-web-frontend`, Issue [#21](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/issues/21), PR [#23](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/23). Đã chứa cả nhánh của #22 và #24 |
| Thứ tự merge | #14 → #16 → #18 → #22 → #24 → #23. Sau mỗi lần merge, đổi base của PR kế tiếp sang `main` |
| Chưa commit | `backend/src/smart_buffet/cli.py`: một dòng thông báo khi `serve` khởi động (chỉ tới `/` thay vì `/docs`). Quy tắc `Bash(*.py *)` của Claude Code chặn `git add` file này; PO tự add, hoặc bỏ đi cũng không sao |
| File của PO | `SBO_VISUAL_REVIEW.zip`: không commit, không xóa |

## Việc tiếp theo

1. PO review và merge theo thứ tự trên.
2. PO xem đề xuất P-10, P-17, P-27 ở [báo cáo accuracy](docs/accuracy/ACCURACY_REPORT.md), rồi đo thực địa theo [FIELD_PROTOCOL](docs/accuracy/FIELD_PROTOCOL.md).
3. Review lại lượt sửa giao diện cuối `65e42ab`.
4. Thống nhất quy tắc loại dòng giá, rồi lập bộ giá mới có ghi cỡ và dạng hàng.
5. Nhỏ, chưa làm: kiểm hash của Swagger UI ở `/docs`; ghim GitHub Actions theo SHA; ghim `nodejs-wheel`; hash cho thư viện Python; `AGENTS.md` mục 4 còn ghi P-28 chưa chốt (cần PO đồng ý để sửa quy tắc).

## Blocker

- Máy PO không có Node và Claude Code không gọi được localhost, nên giao diện và cài đặt chỉ được chạy trên GitHub Actions (B-04). PO chưa chạy `./start.command` trên máy thật.
- Ảnh cho 18 món còn thiếu: cần ảnh đúng món và có license.
- Đọc văn bản, URL và AI local: chờ P-11, P-12.

## Đối chiếu khi tiếp quản

```bash
git status --short && git branch --show-current && git log --oneline -8
cd backend && .venv/bin/python -m unittest
gh run list --branch feature/21-web-frontend --limit 4
```

Kết quả lệch với bảng trên thì tin Git và sửa lại file này.
