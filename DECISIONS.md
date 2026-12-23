# DECISIONS

## Đã xác nhận bởi chủ dự án

| ID | Ngày ghi nhận | Quyết định |
| :--- | :--- | :--- |
| D-01 | 2026-12-23 | Đề tài: AI-powered Smart Buffet Optimizer, áp dụng cho mọi nhà hàng. Cách dùng chữ "AI-powered" theo D-14 |
| D-02 | 2026-12-23 | Danh sách chức năng như trong [Project Vision](docs/01_PROJECT_VISION.md). Đã đổi một phần bởi D-21, D-22 |
| D-03 | 2026-12-23 | Optimization Engine có ba chế độ: Max Value, Balanced, Personalized |
| D-04 | 2026-12-23 | Không phát sinh chi phí: không API, cloud hay subscription trả phí |
| D-05 | 2026-12-23 | Dữ liệu ước tính phải có nguồn, giả định và mức độ tin cậy |
| D-06 | 2026-12-23 | Repo private `duongtuanneu-hub/smart-buffet-optimizer` |
| D-07 | 2026-12-23 | File đề bài gốc chỉ giữ ở local, đưa vào `.gitignore` |
| D-08 | 2026-12-23 | Dùng Issues, feature branches và Pull Requests; mọi PR cần chủ dự án duyệt, Claude không tự merge |
| D-09 | 2026-12-23 | Chủ dự án thực hiện một mình với hỗ trợ của Claude Code. Chủ dự án báo giảng viên đã cho phép cả hai |
| D-10 | 2026-12-23 | Phase 0 được nghiệm thu; Phase 1A được nghiệm thu về mặt nghiên cứu, không phải duyệt mọi đề xuất |
| D-11 | 2026-12-23 | Định vị: tư vấn **trước khi mua vé** (Decision 01 của Phase 1A) |
| D-12 | 2026-12-23 | **Không** loại đồng thời Website Extraction và AI khỏi MVP mục tiêu (Decision 02) |
| D-13 | 2026-12-23 | MVP chia thành các bậc demo độc lập được (Decision 03) |
| D-14 | 2026-12-23 | Chỉ dùng chữ "AI-powered" nếu sản phẩm thật sự có AI lúc runtime (Decision 04) |
| D-15 | 2026-12-23 | Thước đo là giá trị nguyên liệu tham chiếu, có nguồn và khoảng bất định (Decision 05) |
| D-16 | 2026-12-23 | An toàn dị ứng: loại mặc định món chưa xác minh (Decision 07) |
| D-17 | 2026-12-23 | Demo kết luận dùng nhà hàng mẫu; demo nhập liệu dùng dữ liệu nhà hàng thật (Decision 08) |
| D-18 | 2026-12-23 | Sức ăn mặc định tùy chỉnh được và ghi rõ là giả định (Decision 09) |
| D-19 | 2026-12-23 | Dùng các mức kết luận đã đề xuất; tiêu chí cụ thể còn chờ duyệt, xem P-17 (Decision 10) |
| D-20 | 2026-12-23 | Nguồn lực dự kiến 56 giờ/tuần, 224 giờ trong 4 tuần. Được D-25 xác nhận |
| D-21 | 2026-12-23 | Phạm vi mục tiêu: **Maximum WOW**. Gồm FastAPI Backend; quản lý nhà hàng và menu; nhập tay và CSV; quy hoạch động; Max Value, Balanced, Personalized; hoà vốn; độ nhạy giá; giải thích kết quả; AI local xử lý menu tiếng Việt; AI lấy menu từ văn bản dán vào; tự lấy menu từ URL của 1–2 website được hỗ trợ. Phân tích: [planning/11](docs/planning/11_MAXIMUM_WOW_SCOPE.md) |
| D-22 | 2026-12-23 | Import Excel **ra khỏi MVP**; giữ CSV. Thay đổi D-02 |
| D-23 | 2026-12-23 | AI phải được benchmark **trước khi** quyết định giữ lại |
| D-24 | 2026-12-23 | Thanh trượt sở thích được phép cắt nếu cần |
| D-25 | 2026-12-23 | Nhịp làm việc 56 giờ/tuần. Thay đề xuất 50 giờ của Phase 1B, đóng P-20 |

Quy hoạch động từng là **ứng viên chính** (Decision 06), nay đã được chọn trong D-21. Tham số và chi tiết còn chờ ở P-10.

## Ràng buộc từ đề bài (không phải lựa chọn)

FastAPI, Pydantic, `typing.List`, cấu trúc `main.py` + `schema.py` + `service/`, chỉ làm Backend, thời gian 4 tuần. Chi tiết ở [Requirement Checklist](docs/00_REQUIREMENT_CHECKLIST.md).

## Đang chờ giảng viên

| ID | Nội dung | Tham chiếu |
| :--- | :--- | :--- |
| P-01 | Cách chấm phần phối hợp nhóm khi làm cá nhân (việc làm cá nhân đã được phép) | Q-02 |
| P-02 | Chấp nhận đề tài | Q-03 |
| P-03 | Thang điểm và mốc thời gian | Q-04, Q-05 |
| P-04 | Cách khai báo việc dùng AI (việc dùng AI đã được phép) | Q-06 |
| P-05 | Dùng `APIRouter` và thư viện ngoài | Q-07, Q-08 |
| P-06 | Quyền truy cập repo và lưu file đề bài | Q-09, Q-10 |
| P-07 | Duyệt API Spec | G-1 |
| P-16 | Mức độ bắt buộc của Response Schema | Q-11 |

## Đang chờ chủ dự án

**Chưa mục nào dưới đây được duyệt.** Đề xuất nằm ở [tóm tắt Phase 1B](docs/planning/10_PHASE_1B_EXECUTIVE_SUMMARY.md), [tóm tắt Sprint 1B+](docs/sprint/13_SPRINT_EXECUTIVE_SUMMARY.md) và [planning/11](docs/planning/11_MAXIMUM_WOW_SCOPE.md). Khi khác nhau thì lấy bản mới nhất: planning/11, rồi sprint, rồi planning còn lại.

| ID | Nội dung | Dự kiến |
| :--- | :--- | :--- |
| P-08 | Thứ tự cắt khi trễ (phạm vi mục tiêu đã chốt ở D-21) | Trước Phase 2, xem planning/11 mục 3 và 6 |
| P-09 | Kiến trúc chi tiết và database | Phase 2 |
| P-10 | Tham số của thuật toán: trần nhóm, hệ số Balanced và Personalized, bước 5 g | Phase 2 |
| P-11 | Model AI và ngưỡng giữ hay bỏ. Phải chốt ngưỡng trước khi chạy benchmark (D-23) | Trước benchmark |
| P-12 | Website nào được hỗ trợ, cách trích xuất, và có chấp nhận rủi ro khi website không ghi điều khoản không | Trước Phase 2 |
| P-13 | WBS đặt trên Google Sheet hay GitHub | Khi có template |
| P-14 | Cách phối hợp khi Claude không cài được dependency, không gọi được localhost; có cho Claude chạy script Python tạm không | Trước khi viết code |
| P-15 | Mọi endpoint bắt buộc có Response Schema | Trước Phase 2 |
| P-17 | Quy tắc "Chưa đủ dữ liệu", nhãn "sát ngưỡng", và hai sửa đổi L1, L2 ở [sprint/05](docs/sprint/05_ALGORITHM_VALIDATION.md) | Trước Phase 2 |
| P-18 | Phần code chủ dự án tự viết: một endpoint, cái túi cơ bản, hàm kết luận | Trước Phase 2 |
| P-19 | Hồ sơ người ăn không được lưu, chỉ gửi theo request | Trước Phase 2 |
| P-21 | Các cổng kiểm soát G1, G2, G2b, G3 | Trước Phase 2 |
| P-22 | Số endpoint gửi giảng viên: đề xuất 12 endpoint (11 tối thiểu ở sprint/06 và URL), đánh dấu 6 endpoint chính | Trước khi gửi API Spec |
| P-23 | Cảnh AI trong demo dùng đoạn copy từ trang thật (đúng D-17) hay đoạn tự tạo (phải sửa D-17) | Trước tuần 4 |
| P-24 | Cắt sửa và xóa món, so sánh hai hạng vé để giữ URL | Trước Phase 2 |
| P-25 | "Nên hỏi nhà hàng món nào" (I5) không có tên trong D-21: giữ hay bỏ | Trước Phase 2 |
| P-26 | "AI local xử lý menu tiếng Việt" trong D-21 có gồm AI phân loại món lạ (I1, thêm 5,3–8,7 giờ) không | Trước Phase 2 |
| P-27 | Bộ giá dùng cho sản phẩm và test: bộ case study cũ hay `food_reference.csv` | Trước khi viết code |
