# PLANNING_PROGRESS — Checkpoint Phase 1B

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu nghiên cứu lịch sử. Ràng buộc quản trị, giới hạn phạm vi và deadline của giai đoạn đầu **hết hiệu lực** (D-26 đến D-29), phần không còn áp dụng đã được lược bỏ (D-37); xem [DECISIONS](../../DECISIONS.md). Phạm vi hiện hành: [Product Scope](12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

> **Ghi chú biên tập (2026-12-24, D-37):** tên vai reviewer, một số tiêu chí và câu gắn với bối cảnh quản trị cũ đã được diễn đạt lại hoặc lược bỏ; kết quả, mức độ và số liệu của phần còn lại giữ nguyên. Bản gốc còn trong lịch sử Git.

Mục đích: resume được ngay nếu phiên bị gián đoạn. Giờ Việt Nam (UTC+7).

**Ràng buộc:** không commit, không cài đặt, không viết code ứng dụng, không chốt API Spec hay kiến trúc, không sang Phase 2, không tự duyệt quyết định.

## Vòng 0 — 2026-12-23 18:27

- **Xong:** đọc lại yêu cầu ban đầu, tài liệu quản trị và 12 tài liệu Phase 1A.
- **Đang làm:** khảo sát website nhà hàng Việt Nam; so sánh AI local; thử nghiệm độ nhạy và tiêu chí kết luận.
- **Next action:** viết 01–08 và 10, review độc lập theo sáu góc nhìn, sửa, review lại, viết 09, cập nhật file quản trị.

### Checkpoint 18:29 — evidence mới

- **Thử nghiệm tính toán** (script tạm, dữ liệu ở 04 mục 5): giá vé trần của người ăn vừa 426 / 793 / 1.487 nghìn; hỏi 3 món (ốc hương, cá hồi, ngao) đạt 434/452 nghìn; giá ghẹ ảnh hưởng nhiều nhất (721–865 nghìn khi ±25%). Ba chế độ: Max 793, Balanced 635, Personalized 664 nghìn. 60 lần chạy hết 0,03 giây.
- **AI:** Ollama; ứng viên Qwen-SEA-LION-v5-9B và qwen3.5:9b; dự phòng embedding bge-m3. LLM chỉ cho món từ điển không nhận ra và văn bản lộn xộn. Chưa đo.
- **Next action:** nhận khảo sát website, rồi viết 01–08 và 10.

### Checkpoint 18:37 — bản đầu

- **Đã tạo:** 01–08, 10 (bản đầu, chưa review).
- **Evidence mới:** 3/15 website có đủ tên món dạng chữ; estimate ba điểm; quy tắc "hỏi đến khi không đổi kết luận" cần 3 câu trong case study.
- **Next action:** sáu reviewer độc lập (PM, BA, kiến trúc, AI, QA và bảo mật, phạm vi) → sửa → review lại → viết 09 → cập nhật PROGRESS, README, DECISIONS, .gitignore.

### Checkpoint 18:40 — review vòng 1

- **Xong:** sáu reviewer; cập nhật PROGRESS, README, DECISIONS, .gitignore, docs/00.
- **Lỗi lớn cần sửa:** quy tắc dừng làm hỏng so sánh chế độ; lỗ hổng "Chưa đủ dữ liệu" và phạm vi xác nhận dị ứng; lý do loại món sai; estimate lạc quan, tuần 3 không có khoảng trống; I2 thiếu ngưỡng; bài kiểm tra AI bị rò dữ liệu.
- **Next action:** sửa 01–08, 10; một reviewer kiểm tra lại; viết 09.

### Checkpoint 18:44 — đã sửa sau vòng 1

- **Xong:** 01–10 bản hai; quy tắc kết luận mới chạy đúng trên các ca khó.
- **Next action:** hai reviewer mới kiểm tra lại; sửa; hoàn tất 09 mục 4; kiểm tra link, secret; báo cáo.

### Checkpoint cuối — hoàn thành

- **Xong:** sửa theo hai reviewer vòng 2; chạy lại quy tắc kết luận bản cuối; thêm P-18 đến P-21 vào DECISIONS; quét secret, link và bảng trên 31 file, không có lỗi.
- **Số liệu cuối:** cam kết 145 giờ, buffer 23 giờ, có điều kiện 19 giờ.
- **Chưa kiểm chứng:** chất lượng AI, giờ công; các sửa đổi sau vòng 2 chưa qua reviewer độc lập.
- **Next action:** chủ dự án duyệt 11 quyết định ở 10 mục 7 và tạo PR. Không sang Phase 2 khi chưa được duyệt.
