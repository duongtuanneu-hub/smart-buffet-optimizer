# SPRINT PROGRESS — Phase 1B+

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu nghiên cứu lịch sử. Ràng buộc quản trị, giới hạn phạm vi và deadline của giai đoạn đầu **hết hiệu lực** (D-26 đến D-29), phần không còn áp dụng đã được lược bỏ (D-37); xem [DECISIONS](../../DECISIONS.md). Phạm vi hiện hành: [Product Scope](../planning/12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

> **Ghi chú biên tập (2026-12-24, D-37):** tên vai reviewer, một số tiêu chí và câu gắn với bối cảnh quản trị cũ đã được diễn đạt lại hoặc lược bỏ; kết quả, mức độ và số liệu của phần còn lại giữ nguyên. Bản gốc còn trong lịch sử Git.

- **Start:** 2026-12-23 20:10 (+07) · **Target end:** 21:10 · **Kết thúc thực tế:** 20:35
- Git: `main` tại `ef42d03`. Sprint không commit; các thay đổi chưa commit của Phase 1A/1B vẫn giữ nguyên.

## Trạng thái

| Workstream | Trạng thái | File | Kiểm chứng (đều bằng AI) |
| :--- | :--- | :--- | :--- |
| A Website | Xong | 01 | Đã mở lại nguồn chính; chưa xem HTML thật |
| B AI local | Xong | 02 | Đã mở lại nguồn chính; chưa chạy model |
| C Benchmark | Xong | 03, `data/ai_menu_*.json` | Đã gán nhãn lại độc lập; holdout chưa dùng |
| D Dữ liệu giá trị | Xong | 04, `data/food_reference*` | Đã mở lại 12 dòng quan trọng nhất |
| E Thuật toán | Xong | 05, `data/optimization_test_vectors.json` | Tính tay lại: 51/54 khớp, một khớp một phần, hai không có số để tính |
| F API, QA | Xong bản nháp | 06, 07, 08 | Đã đối chiếu chéo; chưa test nào được chạy |
| G Demo | Xong | 09, 10 (đã gỡ, xem 13 mục 3), `data/demo_scenarios.json` | Đã tính lại số chính |
| H Effort | Xong | 11 | Đã kiểm số học; mô phỏng chạy lại một lần |
| Kiểm chứng, tổng kết | Xong | 12, 13 | – |

**Đang làm dở:** không có.

## Rủi ro còn lại

1. Giờ gần hết chỗ: phương án B khoảng 80% vừa 168 giờ, khoảng 40% vừa 150 giờ.
2. AI có thể không hơn bộ luật.
3. Khối lượng phần ăn và loại hàng (sống hay hấp sẵn) là giả định, và có thể làm đổi kết luận.
4. Nhiều file cần đọc; nên bắt đầu từ 13.

## Blocker

- Chờ chủ dự án duyệt 11 quyết định của Phase 1B.

## Next action

Chủ dự án đọc [13](13_SPRINT_EXECUTIVE_SUMMARY.md) và trả lời năm câu ở mục 11.

## Hướng dẫn tiếp tục

1. Đọc 13, rồi 12 mục 3 và 4.
2. Chạy `git status`, `ls docs/sprint docs/sprint/data`.
3. Sau khi được duyệt: ghi quyết định vào `DECISIONS.md`, cập nhật `PROGRESS.md`. Không tự sang Phase 2.
4. Nếu duyệt L1, L2: đổi expected của TV-37, TV-42, TV-43 theo các trường `proposed_*`.
5. Khi commit: add từng file, không add cả thư mục.
