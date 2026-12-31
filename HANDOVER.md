# HANDOVER

Trạng thái tức thời khi chuyển phiên hoặc chuyển AI. Quy tắc giữ và trả việc: [AGENTS.md](AGENTS.md), mục 12. Tiến độ: [PROGRESS.md](PROGRESS.md). Quyết định: [DECISIONS.md](DECISIONS.md).

Cập nhật: 2026-12-31, Codex

## Đang giữ việc

Không có.

<!-- Khi nhận việc, thay dòng trên bằng: công cụ | phạm vi file | giờ bắt đầu | có đang chạy QA không -->

## Trạng thái

R2 đã merge qua PR #38 ở `43e112e`. R3a (Issue #39) tách `modules/profile_qa`, sửa xử lý `answered` và kiểm tra quyền riêng tư. Xem [tiến độ](PROGRESS.md) và CI trên PR. Chưa chuyển sổ giá.

- App vẫn dùng V1 demo và engine hiện tại (D-79). [Hướng dẫn sổ giá](docs/accuracy/PRICE_LEDGER.md), [thiết kế, benchmark, giới hạn](docs/accuracy/PRICE_LEDGER_DESIGN.md).
- Chưa nguồn nào được duyệt, chưa chủ nào được xác minh: 0 trên 25 quy cách phát hành được. [Audit](docs/accuracy/PRICE_POLICY_AUDIT.md).
- `0001_ledger.sql` và `0002_release_policy.sql` đã merge, không sửa.
- Test dùng dữ liệu giả lập tạo lúc chạy. Giữ SHA-256 của các file được ghim trong `docs/accuracy/data/private_data.json`. Mục ngoại lệ cho test benchmark kiểm tra số dòng.
- `SBO_VISUAL_REVIEW.zip` là file của PO: không commit, không xóa.
- UI và CLI đều gửi tên và nhóm món lúc hỏi. Hai trường tùy chọn này cần có mặt để kiểm tra đủ tình huống trả lời muộn.

## Việc tiếp theo

1. Kiểm tra PR của Issue #39. Chỉ PO merge. Sau khi PO duyệt R3b, tách sổ giá và di chuyển các file SQL theo [thiết kế](docs/system-design-smart-buffet-optimizer.md) và [kiểm thử](docs/TESTING.md).
2. Công việc dữ liệu giá độc lập với R3a. PO chạy `backup`, `benchmark` và chép sang ổ khác ([bước 2 và 3](docs/accuracy/PUBLIC_PRICE_MIGRATION_PLAN.md#các-bước)). Chỉ gỡ dữ liệu khi CTO và PO cho phép.
3. Xin phép và xác minh chủ của bốn nguồn đợt 1: [audit](docs/accuracy/PRICE_POLICY_AUDIT.md), mục 3 và 4. Chỉ đọc giá mới sau khi có đồng ý.
4. Đo thực địa theo [FIELD_PROTOCOL](docs/accuracy/FIELD_PROTOCOL.md): khối lượng phần của tôm sú, mực, ghẹ trước.
5. PO xem sáu điều kiện nghiệm thu V2 được đề xuất (chưa chốt), cuối [báo cáo V2](docs/accuracy/PRICE_V2_REPORT.md).
6. Nhỏ, chưa làm: ghim `nodejs-wheel`, `pip-audit`, `pip-licenses` (tra phiên bản bằng pip bị quy tắc chặn); hash cho thư viện Python; phép thử cho khóa `core.sqlite.OPENING`.

## Blocker

- Máy phát triển kiểm thử được Python và frontend. Dùng kết quả GitHub Actions cho E2E và cài đặt Mac sạch.
- Ảnh cho 18 món còn thiếu. Đọc văn bản, URL và AI local: chờ P-11, P-12.

## Đối chiếu khi tiếp quản

```bash
git status --short && git branch --show-current && git log --oneline -8
cd backend && .venv/bin/python -m unittest
gh pr list
```

Kết quả lệch với phần trên thì tin Git và sửa lại file này.
