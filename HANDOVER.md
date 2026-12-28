# HANDOVER

Trạng thái tức thời khi chuyển phiên hoặc chuyển AI. Quy tắc giữ và trả việc: [AGENTS.md](AGENTS.md), mục 12. Tiến độ: [PROGRESS.md](PROGRESS.md). Quyết định: [DECISIONS.md](DECISIONS.md).

Cập nhật: 2026-12-28, Claude Code

## Đang giữ việc

Không có.

<!-- Khi nhận việc, thay dòng trên bằng: công cụ | phạm vi file | giờ bắt đầu | có đang chạy QA không -->

## Trạng thái

7 trên 7 PR của đợt trước đã merge; `main` ở `c223b69`. Sổ quan sát giá (Issue #27) ở nhánh `feature/27-price-ledger`, PR vào `main`, chờ PO.

- Sổ giá tách khỏi app: app vẫn dùng V1 demo và engine hiện tại (D-79). [Hướng dẫn](docs/accuracy/PRICE_LEDGER.md), [thiết kế, benchmark, giới hạn](docs/accuracy/PRICE_LEDGER_DESIGN.md).
- Chưa nguồn nào được PO duyệt nên chưa giá nào dùng được. Chưa phát hành bản giá, chưa mở tập kiểm chứng.
- `0001_ledger.sql` chỉ được sửa cho tới khi PR này merge; sau đó đổi cấu trúc bằng file `0002_...`. Sổ tạo từ commit cũ của nhánh thì phải tạo lại.
- `SBO_VISUAL_REVIEW.zip` là file của PO: không commit, không xóa.

## Việc tiếp theo

1. PO nghiệm thu và merge PR của sổ giá, dùng **merge commit**, khi CI xanh.
2. PO chốt P-41 (thời hạn giá), P-42 (số chủ tối thiểu), P-43 (bằng chứng duyệt nguồn, và các dòng giá đã công khai từ nguồn chưa rõ quyền).
3. Đo thực địa theo [FIELD_PROTOCOL](docs/accuracy/FIELD_PROTOCOL.md): khối lượng phần của tôm sú, mực, ghẹ trước.
4. PO xem sáu điều kiện nghiệm thu V2 được đề xuất (chưa chốt), cuối [báo cáo V2](docs/accuracy/PRICE_V2_REPORT.md).
5. Nhỏ, chưa làm: ghim `nodejs-wheel`, `pip-audit`, `pip-licenses` (tra phiên bản bằng pip bị quy tắc chặn); hash cho thư viện Python; phép thử cho khóa `_OPENING`.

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
