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
| 17 | Checkpoint cũ còn số cũ, không có ghi chú | planning, sprint | Closed: `PLANNING_PROGRESS`, `SPRINT_PROGRESS` và `sprint/10` đã có nhãn ở đầu file, cùng 36 tài liệu lịch sử khác (`docs/00` và `docs/02` đã được viết lại theo D-37). Số cũ trong thân file giữ nguyên làm lịch sử. `sprint/data` không gắn nhãn vì là dữ liệu mẫu đang dùng, không phải checkpoint |
| 18 | Thiếu ghi chú OOP; mất rủi ro push thẳng `main` | docs/00, planning/07 | Open, giảm phạm vi: phần đầu hết áp dụng. `CLAUDE.md` cấm push thẳng `main`; phần chặn bằng kỹ thuật theo dõi ở R19 |
| 19 | "Giảm 14,9%" nên ghi "khoảng 15%" | sprint/06 | Open |
| 20 | Chưa có quy ước khi hai phương án bằng nhau và khi so số thực | sprint/05 | Open |
| 21 | "Thêm một phần" khác "ít nhất một phần" | planning/04 | Open |
| 22 | Thiếu quy tắc bảng mã tiếng Việt; bị `robots.txt` cấm lại báo như lỗi mạng | sprint/01, sprint/06 | Open |
| 23 | Tên trường không đồng nhất; dữ liệu mẫu thiếu hạng vé 2 | sprint/data | Open, cần cho D-34 |
| 24 | Vài nhãn sushi và nước tương chưa theo quy ước | sprint/data | Open, sửa trước benchmark |
| 25 | `.gitignore` chưa chặn `.envrc`, `.npmrc`, `.git-credentials`, `.pypirc` và bản đổi tên của tài liệu gốc | .gitignore | Closed: đã thêm. Kiểm bằng `git check-ignore --no-index`: bốn file trên và bản đổi tên còn giữ cụm `de-bai-mini-project` đều bị chặn; `.env.example`, `tests/fixtures/menu.csv` và `docs/sprint/data/` không bị chặn. Đổi sang tên khác hẳn thì không chặn được |
| 26 | Mô tả điều khoản Cửu Vân Long không thống nhất; chưa ghim phiên bản model; metadata của commit có thông tin định danh cá nhân | research/05, sprint/02, Git | Open. Không rewrite history. Riêng phần email: PO đã cấu hình noreply cho commit mới (kiểm bằng `git var GIT_AUTHOR_IDENT`); metadata của các commit cũ vẫn còn trong lịch sử |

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
| S2 | `docs/00` diễn giải lại gần như đầy đủ yêu cầu của một tài liệu bên ngoài không có quyền phân phối. File gốc chưa từng được commit | **Closed ở bản hiện hành của `docs/00`** (D-37): đã viết lại từ Product Vision, Product Scope và DECISIONS. **Historical exposure vẫn tồn tại**: bản cũ còn trong lịch sử Git và không bị xóa. Nội dung cùng nguồn **vẫn còn ở bản hiện hành của tài liệu khác**, theo dõi ở S4 |
| S3 | `docs/02` nêu chi tiết môi trường máy, công cụ đang có và phạm vi quyền của token (không có giá trị token) | **Closed ở bản hiện hành của `docs/02`** (D-37): đã viết lại thành Developer Environment Guide. **Historical exposure vẫn tồn tại**: bản cũ còn trong lịch sử Git. Thông tin thiết bị ở tài liệu khác theo dõi ở S5 |

## Audit tài liệu công khai (D-37)

Rà soát ngày 2026-12-23 bằng tìm kiếm mẫu và đọc tài liệu, do AI thực hiện, có một subagent độc lập review bản cuối ngày 2026-12-24. Không thấy email, số điện thoại hay credential trong các file đang track; không có link nội bộ hỏng. Tìm theo mẫu không bảo đảm phát hiện mọi trường hợp. Các mục dưới đây nằm ngoài phạm vi của D-37 lần này nên chỉ ghi nhận:

| ID | Nội dung | Trạng thái |
| :--- | :--- | :--- |
| S4 | **Rủi ro của S2 vẫn còn ở bản hiện hành của các tài liệu khác.** sprint/08 (mục 5) còn diễn giải lại phần lớn yêu cầu của tài liệu bên ngoài; sprint/10, research/07 (mục 7) và planning/05 (mục 5) diễn giải một phần. Bối cảnh quản trị cũ còn ở nhiều tài liệu lịch sử, nhiều nhất ở research/08, research/11, planning/09, planning/10 và sprint/06 (mục 8). Một số mã tham chiếu cũ không còn được định nghĩa ở `docs/00` | **Open, ưu tiên cao nhất trong nhóm này**, chờ PO. Đề xuất: gỡ sprint/08 (mục 5), sprint/10 và research/11 khỏi bản hiện hành, sau khi chuyển phần giải thích thuật toán còn giá trị sang tài liệu khác; rút gọn các mục còn lại. Không xóa được khỏi lịch sử Git |
| S5 | research/03 (mục 4), research/04 và sprint/02 nêu cấu hình của máy phát triển | Open, mức thấp, chờ PO. Đề xuất: chỉ giữ thông số cần để hiểu kết quả đo hoặc ước tính |
| S6 | Tên file `00_REQUIREMENT_CHECKLIST.md` và `02_ENVIRONMENT_AUDIT.md` không còn khớp tiêu đề mới | Open, mức thấp. Giữ tên để không làm hỏng link; đổi tên khi PO muốn |
