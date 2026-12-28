# HANDOVER

Trạng thái tức thời khi chuyển phiên hoặc chuyển AI. Quy tắc giữ và trả việc: [AGENTS.md](AGENTS.md), mục 12. Tiến độ: [PROGRESS.md](PROGRESS.md). Quyết định: [DECISIONS.md](DECISIONS.md).

Cập nhật: 2026-12-28, Claude Code

## Đang giữ việc

Claude Code | toàn bộ repo, trừ `prototypes/` | 2026-12-28, sprint Data Integrity & Release Readiness | không chạy QA prototype

<!-- Khi nhận việc, thay dòng trên bằng: công cụ | phạm vi file | giờ bắt đầu | có đang chạy QA không -->

## Trạng thái của nhánh này

| Mục | Giá trị |
| :--- | :--- |
| Branch | `feature/25-price-reference-v2`, Issue [#25](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/issues/25), xếp trên nhánh của PR [#23](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/23) |
| Thứ tự merge | #14 → #16 → #18 → #22 → #24 → #23 → PR của #25. Sau mỗi lần merge, đổi base của PR kế tiếp sang `main` |
| Kết quả | V2 chưa đạt mục tiêu; app vẫn dùng V1. [Báo cáo](docs/accuracy/PRICE_V2_REPORT.md) |
| File của PO | `SBO_VISUAL_REVIEW.zip`: không commit, không xóa |
| Lưu ý quyền | Lệnh shell có ghi tên file `.py` hay bị quy tắc của Claude Code chặn. Sửa mã bằng công cụ sửa file; `git add` bị chặn thì nhờ PO, không đi đường khác |

## Việc tiếp theo

1. PO review và merge theo thứ tự trên.
2. PO trả lời bốn đề xuất ở báo cáo V2.
3. Tìm thêm nơi bán kiểm chứng cho tôm sú, cá hồi, ốc hương, ghẹ, cua; tách quy cách mực. Tập `PV` hiện tại đã xem kết quả, nên bản V3 cần tập kiểm chứng mới.
4. Tỷ lệ ăn được của tôm sú, nghêu, ốc hương: theo [kế hoạch](docs/accuracy/PORTION_YIELD_PLAN.md).
5. Review lại lượt sửa giao diện cuối `65e42ab`.
6. Nhỏ, chưa làm: mô tả PR #18 ghi hai commit đã kiểm thử (`158ccc1` là mốc mã cuối, head `136f1ae` chỉ đổi `PROGRESS.md`); kiểm hash của Swagger UI; ghim GitHub Actions theo SHA; ghim `nodejs-wheel`; hash cho thư viện Python.

## Blocker

- Máy PO không có Node và Claude Code không gọi được localhost, nên giao diện chỉ được kiểm thử tự động trên GitHub Actions (B-04). PO báo website đã chạy trên máy Mac của mình.
- Ảnh cho 18 món còn thiếu: cần ảnh đúng món và có license.
- Đọc văn bản, URL và AI local: chờ P-11, P-12.

## Đối chiếu khi tiếp quản

```bash
git status --short && git branch --show-current && git log --oneline -8
cd backend && .venv/bin/python -m unittest
gh run list --branch feature/25-price-reference-v2 --limit 4
```

Kết quả lệch với bảng trên thì tin Git và sửa lại file này.
