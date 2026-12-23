# DECISIONS

## Đã xác nhận bởi chủ dự án

| ID | Ngày ghi nhận | Quyết định |
| :--- | :--- | :--- |
| D-01 | 2026-12-23 | Đề tài: AI-powered Smart Buffet Optimizer, áp dụng cho mọi nhà hàng |
| D-02 | 2026-12-23 | Danh sách chức năng như trong [Project Vision](docs/01_PROJECT_VISION.md) |
| D-03 | 2026-12-23 | Optimization Engine có ba chế độ: Max Value, Balanced, Personalized |
| D-04 | 2026-12-23 | Không phát sinh chi phí: không API, cloud hay subscription trả phí |
| D-05 | 2026-12-23 | Dữ liệu ước tính phải có nguồn, giả định và mức độ tin cậy |
| D-06 | 2026-12-23 | Repo private `duongtuanneu-hub/smart-buffet-optimizer` |
| D-07 | 2026-12-23 | File đề bài gốc chỉ giữ ở local, đưa vào `.gitignore` |
| D-08 | 2026-12-23 | Dùng Issues, feature branches và Pull Requests; mọi PR cần chủ dự án duyệt, Claude không tự merge |
| D-09 | 2026-12-23 | Chủ dự án thực hiện một mình với hỗ trợ của Claude Code (còn chờ giảng viên đồng ý, xem P-01) |

## Ràng buộc từ đề bài (không phải lựa chọn)

FastAPI, Pydantic, `typing.List`, cấu trúc `main.py` + `schema.py` + `service/`, chỉ làm Backend, thời gian 4 tuần. Chi tiết ở [Requirement Checklist](docs/00_REQUIREMENT_CHECKLIST.md).

## Đang chờ giảng viên

| ID | Nội dung | Tham chiếu |
| :--- | :--- | :--- |
| P-01 | Cho phép làm dự án cá nhân và cách chấm phần phối hợp nhóm | Q-01, Q-02 |
| P-02 | Chấp nhận đề tài | Q-03 |
| P-03 | Thang điểm và mốc thời gian | Q-04, Q-05 |
| P-04 | Quy định về sử dụng công cụ AI | Q-06 |
| P-05 | Dùng `APIRouter` và thư viện ngoài | Q-07, Q-08 |
| P-06 | Quyền truy cập repo và lưu file đề bài | Q-09, Q-10 |
| P-07 | Duyệt API Spec | G-1 |
| P-16 | Mức độ bắt buộc của Response Schema | Q-11 |

## Đang chờ chủ dự án

| ID | Nội dung | Dự kiến |
| :--- | :--- | :--- |
| P-08 | Thứ tự ưu tiên chức năng cho MVP 4 tuần | Phase 1 |
| P-09 | Kiến trúc chi tiết và database | Sau khi rõ yêu cầu |
| P-10 | Thuật toán tối ưu | Sau khi rõ yêu cầu |
| P-11 | Công nghệ AI miễn phí và phương án dự phòng | Sau khi rõ yêu cầu |
| P-12 | Cách thu thập menu từ website | Sau khi rõ yêu cầu |
| P-13 | WBS đặt trên Google Sheet hay GitHub | Phase 1 |
| P-14 | Cách phối hợp khi Claude không cài được dependency và không gọi được localhost | Trước phase viết code |
| P-15 | Đề xuất: mọi endpoint bắt buộc có Response Schema (đề bài chỉ khuyến khích, TC-10) | Khi duyệt Phase 0 |
