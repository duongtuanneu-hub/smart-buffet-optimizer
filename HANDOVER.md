# HANDOVER

Trạng thái tức thời khi chuyển phiên hoặc chuyển AI. Quy tắc giữ và trả việc: [AGENTS.md](AGENTS.md), mục 12. Tiến độ: [PROGRESS.md](PROGRESS.md). Quyết định: [DECISIONS.md](DECISIONS.md).

Cập nhật: 2026-12-28, Claude Code

## Đang giữ việc

Không có.

<!-- Khi nhận việc, thay dòng trên bằng: công cụ | phạm vi file | giờ bắt đầu | có đang chạy QA không -->

## Trạng thái

Bảy PR xếp chồng thành một đường thẳng, chờ PO nghiệm thu: **#14 → #16 → #18 → #22 → #24 → #23 → #26**. Nhánh này (`feature/25-price-reference-v2`, PR [#26](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/26)) chứa tất cả.

- Dữ liệu: app dùng V1 (demo, D-68). V2.1 là ứng viên, chưa đạt mục tiêu (D-69). [Báo cáo](docs/accuracy/PRICE_V2_REPORT.md).
- `SBO_VISUAL_REVIEW.zip` là file của PO: không commit, không xóa.

## Merge và kiểm tra

Dùng **merge commit**, không squash hay rebase: squash làm các PR sau xung đột. Với từng PR:

1. Đổi base sang `main` trên GitHub (PR #14 đã đúng). Riêng #23 đang có base là nhánh của #22 dù nhánh đã chứa #24.
2. Đổi base **không** tự chạy lại CI. Chỉ merge khi head của PR đúng SHA đã nghiệm thu và GitHub báo không xung đột.
3. Merge, rồi chạy `git fetch origin && git diff --stat origin/main origin/<nhánh vừa merge>`. Không in gì nghĩa là `main` giống hệt mã đã kiểm thử. In ra gì thì dừng.
4. `git grep -c -E "haisantrungnam|gofood" origin/main -- '*.csv'` không được in file nào, trừ `source_rights.csv` (bảng quyền, không có giá) sau #26.
5. Từ #18 trở đi, đợi CI trên `main` xanh rồi mới sang PR tiếp. #14 và #16 không có CI: sau #16, chạy test ở máy. Xóa nhánh chỉ sau khi cả bảy đã merge.

## Việc tiếp theo

1. PO nghiệm thu và merge.
2. Đo thực địa theo [FIELD_PROTOCOL](docs/accuracy/FIELD_PROTOCOL.md): khối lượng phần của tôm sú, mực, ghẹ trước.
3. PO xem đề xuất điều kiện nghiệm thu V2, cuối báo cáo V2. V3 cần tập kiểm chứng mới.
4. Nhỏ, chưa làm: ghim `nodejs-wheel`, `pip-audit`, `pip-licenses` (tra phiên bản bằng pip bị quy tắc chặn); hash cho thư viện Python; phép thử cho khóa `_OPENING` khi nhiều luồng cùng tạo file.

## Blocker

- Máy PO không có Node và Claude Code không gọi được localhost, nên giao diện chỉ được kiểm thử tự động trên GitHub Actions (B-04).
- Lệnh shell có tên file `.py` hay bị chặn: đọc và sửa bằng công cụ file; bị chặn thì ghi BLOCKED, không đi đường khác.
- Ảnh cho 18 món còn thiếu. Đọc văn bản, URL và AI local: chờ P-11, P-12.

## Đối chiếu khi tiếp quản

```bash
git status --short && git branch --show-current && git log --oneline -8
cd backend && .venv/bin/python -m unittest
gh pr list
```

Kết quả lệch với phần trên thì tin Git và sửa lại file này.
