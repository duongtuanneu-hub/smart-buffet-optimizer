# 13 — Open Findings

Ngày 2026-12-23. Gom 26 finding của review PR #4 (thực hiện trong phiên Claude Code, không đăng lên GitHub), 8 lỗ hổng N1–N8 ở [12](12_PRODUCT_SCOPE.md), cùng kết quả rà soát PR #6 và audit repository public. Tất cả do AI review phát hiện. Chỉ đổi sang **Closed** khi có evidence.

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
| 17 | Checkpoint cũ còn số cũ, không có ghi chú | planning, sprint | Closed: `PLANNING_PROGRESS`, `SPRINT_PROGRESS` và `sprint/10` đã có nhãn ở đầu file, cùng 38 tài liệu lịch sử khác. Số cũ trong thân file giữ nguyên làm lịch sử. `sprint/data` không gắn nhãn vì là dữ liệu mẫu đang dùng, không phải checkpoint |
| 18 | Thiếu ghi chú OOP; mất rủi ro push thẳng `main` | docs/00, planning/07 | Open, giảm phạm vi: phần đầu hết áp dụng. `CLAUDE.md` cấm push thẳng `main`; phần chặn bằng kỹ thuật theo dõi ở R19 |
| 19 | "Giảm 14,9%" nên ghi "khoảng 15%" | sprint/06 | Open |
| 20 | Chưa có quy ước khi hai phương án bằng nhau và khi so số thực | sprint/05 | Open |
| 21 | "Thêm một phần" khác "ít nhất một phần" | planning/04 | Open |
| 22 | Thiếu quy tắc bảng mã tiếng Việt; bị `robots.txt` cấm lại báo như lỗi mạng | sprint/01, sprint/06 | Open |
| 23 | Tên trường không đồng nhất; dữ liệu mẫu thiếu hạng vé 2 | sprint/data | Open, cần cho D-34 |
| 24 | Vài nhãn sushi và nước tương chưa theo quy ước | sprint/data | Open, sửa trước benchmark |
| 25 | `.gitignore` chưa chặn `.envrc`, `.npmrc`, `.git-credentials`, `.pypirc` và bản đổi tên của tài liệu gốc | .gitignore | Closed: đã thêm. Kiểm bằng `git check-ignore --no-index`: bốn file trên và bản đổi tên còn giữ cụm `de-bai-mini-project` đều bị chặn; `.env.example`, `tests/fixtures/menu.csv` và `docs/sprint/data/` không bị chặn. Đổi sang tên khác hẳn thì không chặn được |
| 26 | Mô tả điều khoản Cửu Vân Long không thống nhất; chưa ghim phiên bản model; metadata của commit có thông tin định danh cá nhân | research/05, sprint/02, Git | Open. Không rewrite history; commit mới nên dùng noreply email, chờ PO cấu hình |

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

## Review PR #6 và audit repository public

R1–R19 là các điểm dễ gây hiểu nhầm, do Claude Code tự rà trước khi merge PR #6. R1 đến R18 đã xử lý:

| ID | Vấn đề | Evidence |
| :--- | :--- | :--- |
| R1 | Tài liệu ghi private, repo public | D-36; `gh repo view` trả về PUBLIC ngày 2026-12-23 |
| R2 | PROGRESS và B-01 lỗi thời | PROGRESS: bảng Tổng quan, Blockers |
| R3 | README nêu cơ chế AI chưa chốt | README, mục Phạm vi MVP |
| R4 | Chọn plan ngầm chốt P-11, P-28, P-31 | DECISIONS mục 4; CLAUDE mục 2; planning/12 mục 5 |
| R5 | Cấu trúc source code bị coi là đã chốt | CLAUDE mục 4; planning/12 mục 4 |
| R6 | D-12 yếu hơn D-30 và D-31 | DECISIONS, dòng D-12 |
| R7 | Tài liệu cũ cho phép bỏ AI | CLAUDE mục 3; planning/12 mục 4 |
| R8, R9 | Thứ tự ưu tiên và nhãn của tài liệu lịch sử | CLAUDE mục 2; planning/12 mục 4 |
| R10 | Phiên read-only và sửa PROGRESS trên `main` | CLAUDE mục 1 và 6 |
| R11 | Quyết định mới của PO không được ghi lại | CLAUDE mục 2 |
| R12 | Nghiệm thu khi sandbox chặn | CLAUDE mục 9 và 10 |
| R13 | Tự chuyển phase | CLAUDE mục 5; PROGRESS |
| R14 | Chi phí 0 đồng bị coi là đánh đổi được | CLAUDE mục 3; docs/01, mục Ưu tiên |
| R15 | Hai loại slider | CLAUDE mục 3; README; planning/12 mục 1 và 4 |
| R16 | Tiêu chí thành công chưa được duyệt | docs/01, gắn nhãn proposed |
| R17 | Frontend nằm trong bảng đã chốt | planning/12 mục 1 |
| R18 | Giới hạn của estimate cũ | planning/12 mục 5 |

Còn mở:

| ID | Nội dung | Trạng thái |
| :--- | :--- | :--- |
| R19 | GitHub chưa bảo vệ `main`: chưa có branch protection hay ruleset | Open, chờ PO cấu hình. Đề xuất ruleset cho `main`: bắt buộc qua PR với 0 approval (PO làm một mình), chặn force push, chặn xóa nhánh |
| S1 | Secret scanning và push protection của repo đang tắt | Open, chờ PO bật. GitHub cung cấp miễn phí cho repo public |
| S2 | `docs/00` diễn giải lại gần như đầy đủ yêu cầu của một tài liệu bên ngoài không có quyền phân phối. File gốc chưa từng được commit | Open, chờ PO quyết định giữ hay gỡ khỏi bản hiện tại. Gỡ không xóa được khỏi lịch sử Git |
| S3 | `docs/02` nêu chi tiết môi trường máy, công cụ đang có và phạm vi quyền của token (không có giá trị token) | Open, mức thấp, chờ PO quyết định |
