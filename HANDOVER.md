# HANDOVER

Trạng thái tức thời khi chuyển phiên hoặc chuyển AI. Quy tắc giữ và trả việc: [AGENTS.md](AGENTS.md), mục 12. Tiến độ: [PROGRESS.md](PROGRESS.md). Quyết định: [DECISIONS.md](DECISIONS.md).

Cập nhật: 2026-12-28, Claude Code

## Đang giữ việc

Claude Code | sổ giá (Issue #27): `backend/`, `docs/accuracy/`, tài liệu trạng thái | 2026-12-28 14:38 | không chạy QA

<!-- Khi nhận việc, thay dòng trên bằng: công cụ | phạm vi file | giờ bắt đầu | có đang chạy QA không -->

## Trạng thái

6 trên 7 PR đã merge vào `main` (`f20457b`, CI PASS): #14, #16, #18, #22, #24, #23. Còn PR [#26](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/26), nhánh `feature/25-price-reference-v2`, base `main`, chờ PO.

- Dữ liệu: app dùng V1 (demo, D-68). V2.1 là ứng viên, chưa đạt mục tiêu (D-69); merge #26 không đổi giá trong app. [Báo cáo](docs/accuracy/PRICE_V2_REPORT.md).
- `SBO_VISUAL_REVIEW.zip` là file của PO: không commit, không xóa.

## Merge PR #26

1. Chỉ merge khi head đúng SHA đã nghiệm thu, CI xanh, GitHub báo không xung đột. Dùng **merge commit**.
2. Sau đó `git fetch origin && git diff --stat origin/main origin/feature/25-price-reference-v2` không được in gì.
3. `git grep -c -E "haisantrungnam|gofood" origin/main -- '*.csv'` chỉ được in `source_rights.csv` (bảng quyền, không có giá).
4. Đợi CI trên `main` xanh.

## Việc tiếp theo

1. PO nghiệm thu và merge #26.
2. Đo thực địa theo [FIELD_PROTOCOL](docs/accuracy/FIELD_PROTOCOL.md): khối lượng phần của tôm sú, mực, ghẹ trước.
3. PO xem sáu điều kiện nghiệm thu V2 được đề xuất (chưa chốt), cuối báo cáo V2. V3 cần tập kiểm chứng mới.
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
