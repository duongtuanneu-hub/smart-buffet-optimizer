# HANDOVER

Trạng thái tức thời khi chuyển phiên hoặc chuyển AI. Quy tắc giữ và trả việc: [AGENTS.md](AGENTS.md), mục 12. Tiến độ: [PROGRESS.md](PROGRESS.md). Quyết định: [DECISIONS.md](DECISIONS.md).

Cập nhật: 2026-12-29, Claude Code

## Đang giữ việc

Claude Code | Issue #31: `backend/accuracy`, `backend/tests`, CI, tài liệu accuracy | 2026-12-29 | không chạy QA

<!-- Khi nhận việc, thay dòng trên bằng: công cụ | phạm vi file | giờ bắt đầu | có đang chạy QA không -->

## Trạng thái

`main` ở `dbcd50e`: sổ giá (PR #28) và chính sách phát hành giá D-80 đến D-84 (PR #30) đã merge. Chuẩn bị gỡ giá thô, D-85 (Issue #31), ở nhánh `feature/31-private-price-data`, PR vào `main`, chờ nghiệm thu. **Chưa gỡ dữ liệu nào.**

- App vẫn dùng V1 demo và engine hiện tại (D-79). [Hướng dẫn sổ giá](docs/accuracy/PRICE_LEDGER.md), [thiết kế, benchmark, giới hạn](docs/accuracy/PRICE_LEDGER_DESIGN.md).
- Chưa nguồn nào được duyệt, chưa chủ nào được xác minh: 0 trên 25 quy cách phát hành được. [Audit](docs/accuracy/PRICE_POLICY_AUDIT.md).
- `0001_ledger.sql` và `0002_release_policy.sql` đã merge, không sửa.
- Test dùng dữ liệu giả lập tạo lúc chạy. Sửa file có tên trong `docs/accuracy/data/private_data.json` thì phải ghim lại SHA-256.
- `SBO_VISUAL_REVIEW.zip` là file của PO: không commit, không xóa.

## Việc tiếp theo

1. CTO, PO nghiệm thu và merge PR của Issue #31, dùng **merge commit**, khi CI xanh.
2. PO chạy `backup`, `benchmark` và chép sang ổ khác ([bước 2 và 3](docs/accuracy/PUBLIC_PRICE_MIGRATION_PLAN.md#các-bước)). Chỉ gỡ dữ liệu khi CTO và PO cho phép.
3. Xin phép và xác minh chủ của bốn nguồn đợt 1: [audit](docs/accuracy/PRICE_POLICY_AUDIT.md), mục 3 và 4. Chỉ đọc giá mới sau khi có đồng ý.
4. Đo thực địa theo [FIELD_PROTOCOL](docs/accuracy/FIELD_PROTOCOL.md): khối lượng phần của tôm sú, mực, ghẹ trước.
5. PO xem sáu điều kiện nghiệm thu V2 được đề xuất (chưa chốt), cuối [báo cáo V2](docs/accuracy/PRICE_V2_REPORT.md).
6. Nhỏ, chưa làm: ghim `nodejs-wheel`, `pip-audit`, `pip-licenses` (tra phiên bản bằng pip bị quy tắc chặn); hash cho thư viện Python; phép thử cho khóa `_OPENING`.

## Blocker

- Máy PO không có Node và Claude Code không gọi được localhost, nên giao diện chỉ được kiểm thử tự động trên GitHub Actions (B-04).
- Lệnh shell có tên file `.py`, kể cả dạng wildcard, bị chặn: đọc và sửa bằng công cụ file; bị chặn thì ghi BLOCKED, không đi đường khác.
- Ảnh cho 18 món còn thiếu. Đọc văn bản, URL và AI local: chờ P-11, P-12.

## Đối chiếu khi tiếp quản

```bash
git status --short && git branch --show-current && git log --oneline -8
cd backend && .venv/bin/python -m unittest
gh pr list
```

Kết quả lệch với phần trên thì tin Git và sửa lại file này.
