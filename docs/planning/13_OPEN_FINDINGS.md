# 13 — Open Findings

Ngày 2026-12-23. Gom 26 finding của review PR #4 (thực hiện trong phiên Claude Code, không đăng lên GitHub) và 8 lỗ hổng N1–N8 ở [12](12_PRODUCT_SCOPE.md). Tất cả do AI review phát hiện. Chỉ đổi sang **Closed** khi có evidence.

- **Open:** chưa xử lý.
- **Open, giảm phạm vi:** một phần hết áp dụng sau D-26 đến D-35, phần còn lại vẫn phải làm.
- **Obsolete:** tiêu chí gốc không còn áp dụng.
- **Closed:** đã sửa, có evidence.

## Findings của PR #4

| # | Nội dung | Nơi | Trạng thái |
| :--- | :--- | :--- | :--- |
| 1 | Nháp API và test catalog theo phạm vi cũ | sprint/06, sprint/08 | **Open.** Viết lại theo D-30 đến D-35 khi làm API Spec |
| 2 | URL: nơi so khớp tên miền và cho HTTP, nơi so khớp URL chính xác | sprint/07, planning/04, sprint/01 | Open, chốt cùng P-12 |
| 3 | Đọc văn bản dài: thiếu giới hạn tổng thời gian và cách xử lý lỗi giữa chừng | sprint/06 | Open |
| 4 | Bảng cắt giờ tính theo mốc sai | planning/11 | Obsolete: mốc cũ hết hiệu lực (D-29) |
| 5 | Tổng giờ chưa gồm AI phân loại và các đề xuất sprint | planning/11 | Open, giảm phạm vi: ước lượng lại theo roadmap mới (P-30) |
| 6 | Nhập lại món có làm mất xác nhận dị ứng không (GAP-09) | sprint/07 | Open, P-32 |
| 7 | "AI không tạo giá" được viết như đã chốt | README, docs/01 | Closed: hai file đã viết lại, không còn câu này. Vai trò của AI với giá vẫn chờ P-11 |
| 8 | Xác nhận dị ứng không có thời hạn | planning/04, sprint/07 | Open, P-32 |
| 9 | Bộ luật tách dòng gộp chung với AI, AI lỗi thì kéo theo URL | planning/04 | Open |
| 10 | Tiêu chí I5-AC3 có chữ "an toàn", trái quy tắc cấm chữ này | planning/04, sprint/08 | Open |
| 11 | Sai số số thực: 187,5 × 0,28 làm tròn ra 50 thay vì 55 g | sprint/05 | Open, xử lý khi viết engine |
| 12 | Thiếu test URL: 401/429, chèn lệnh qua URL, chạy khi AI tắt | sprint/08 | Open |
| 13 | Rủi ro website bị đánh giá "Thấp" | planning/07 | Open, giảm phạm vi: đánh giá lại trong risk register mới |
| 14 | Shino Sushi yêu cầu xin phép khi sao chép nhưng vẫn là trang dự phòng | sprint/03 | Open, thay trước benchmark |
| 15 | Câu hỏi luyện tập theo phạm vi cũ | research/11 | Obsolete (D-26) |
| 16 | PROGRESS lỗi thời sau khi merge | PROGRESS | Closed: đã viết lại, có link PR #4 |
| 17 | Checkpoint cũ còn số cũ, không có ghi chú | planning, sprint | Closed: mọi tài liệu lịch sử đã có nhãn SUPERSEDED |
| 18 | Thiếu ghi chú OOP; mất rủi ro push thẳng `main` | docs/00, planning/07 | Open, giảm phạm vi: phần đầu hết áp dụng. `CLAUDE.md` cấm push thẳng `main`, nhưng GitHub chưa chặn được bằng kỹ thuật |
| 19 | "Giảm 14,9%" nên ghi "khoảng 15%" | sprint/06 | Open |
| 20 | Chưa có quy ước khi hai phương án bằng nhau và khi so số thực | sprint/05 | Open |
| 21 | "Thêm một phần" khác "ít nhất một phần" | planning/04 | Open |
| 22 | Thiếu quy tắc bảng mã tiếng Việt; bị `robots.txt` cấm lại báo như lỗi mạng | sprint/01, sprint/06 | Open |
| 23 | Tên trường không đồng nhất; dữ liệu mẫu thiếu hạng vé 2 | sprint/data | Open, cần cho D-34 |
| 24 | Vài nhãn sushi và nước tương chưa theo quy ước | sprint/data | Open, sửa trước benchmark |
| 25 | `.gitignore` chưa chặn `.envrc`, `.npmrc`, `.git-credentials`, `.pypirc` | .gitignore | Open |
| 26 | Mô tả điều khoản Cửu Vân Long không thống nhất; chưa ghim phiên bản model; commit hiện email cá nhân | research/05, sprint/02, Git | Open. Không rewrite history để sửa email |

## Lỗ hổng của D-30 đến D-35

| ID | Trạng thái | Liên quan |
| :--- | :--- | :--- |
| N1 Mất nguồn gốc nhãn AI | Open | API Spec |
| N2 Món đã phân loại nhưng không có giá | Open | P-34 |
| N3 Ngưỡng tin cậy và danh sách nhóm món | Open | P-11 |
| N4 Slider sức ăn chưa có thiết kế | Open | P-28 |
| N5 Hiệu lực xác nhận sau khi sửa | Open | P-32 |
| N6 Lỗi 422 khi so hai hạng vé | Open | P-35 |
| N7 Cả hai hạng đều không đáng | Open | P-35 |
| N8 Câu hỏi chỉ về dị ứng | Open | P-33 |
