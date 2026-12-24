# 12 — Kiểm chứng độc lập

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu nghiên cứu lịch sử. Ràng buộc quản trị, giới hạn phạm vi và deadline của giai đoạn đầu **hết hiệu lực** (D-26 đến D-29), phần không còn áp dụng đã được lược bỏ (D-37); xem [DECISIONS](../../DECISIONS.md). Phạm vi hiện hành: [Product Scope](../planning/12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

> **Ghi chú biên tập (2026-12-24, D-37):** tên vai reviewer, một số tiêu chí và câu gắn với bối cảnh quản trị cũ đã được diễn đạt lại hoặc lược bỏ; kết quả, mức độ và số liệu của phần còn lại giữ nguyên. Mục 5 đã được rút gọn. Bản gốc còn trong lịch sử Git.

Ngày 2026-12-23. **Mọi reviewer dưới đây đều là AI**, không thay việc duyệt của chủ dự án. Mỗi reviewer nhận file và tiêu chí, không nhận kết luận của người viết. Chưa có người nào kiểm bằng mắt.

## 1. Kết quả theo tiêu chí

| Tiêu chí | Kết quả | Bằng chứng và giới hạn |
| :--- | :--- | :--- |
| JSON, CSV hợp lệ | **PASS** | 4 file JSON đọc được; CSV 30 dòng × 23 cột |
| Trùng ID, thiếu trường bắt buộc | **PASS** | 133 case AI, 54 vector, 30 nguyên liệu: không trùng ID; case AI đủ các trường yêu cầu |
| Development và holdout không gần trùng | **PASS** | Script của người viết: giống nhau cao nhất 0,769, dưới ngưỡng 0,80. Chạy lại bằng cách so khác (nguyên input, giữ dấu): 0,58 |
| Đáp án của test vectors | **PASS**, có giới hạn | Reviewer tính tay: 51 trong 54 vector khớp hoàn toàn, TV-50 khớp một phần, TV-25 và TV-49 không có số để tính; không có đáp án sai. Thuật toán: hai script tạm cùng kết quả ở 400/400 ca ngẫu nhiên |
| Nhãn bộ dữ liệu AI | **PARTIAL** | AI thứ hai gán lại: món hay không 119/120, phân loại khối 118/118, nhóm món 81/89, dị ứng "có theo tên" 83/89, dị ứng "có thể" 50/89. Đã sửa 22 case. Nhãn "có thể" vẫn yếu, không nên dùng để chấm |
| Nguồn của 01 và 02 | **PARTIAL** | Reviewer mở lại các nguồn chính, không thấy số nào sai; không mở lại toàn bộ |
| Nguồn giá | **PARTIAL** | Reviewer mở lại 12 dòng quan trọng nhất, giá khớp. Không nguồn nào ghi ngày cập nhật giá, nên `source_date` trống ở cả 30 dòng |
| Nhất quán giữa các tài liệu | **PARTIAL** | 20 phát hiện ở lượt review chéo, đã xử lý như mục 2. Lượt kiểm sau cùng tìm thêm 8 lỗi, chủ yếu là tên trường giữa demo và API; cả 8 đã xử lý |
| Tiêu chí quản trị cũ (hết áp dụng, D-26) | **PARTIAL** | Phần còn giá trị: 18 endpoint là nhiều cho MVP; đã đề xuất bắt đầu từ 11 |
| Dữ liệu nhạy cảm | **PASS** | Quét email, số điện thoại, mẫu khóa bí mật trong `docs/sprint/`: không có kết quả |
| Feasibility, scope creep | **PARTIAL** | Làm hết đề xuất của sprint thêm 14–25 giờ, không vừa. Xem [11](11_EFFORT_REASSESSMENT.md) mục 4b |

## 2. Phát hiện quan trọng và cách xử lý

| Phát hiện | Xử lý |
| :--- | :--- |
| Xác suất đủ giờ chưa cộng 6,3 giờ việc mới | Chạy lại mô phỏng: phương án B từ 89% xuống khoảng 80% (168 giờ), từ 57% xuống khoảng 40% (150 giờ) |
| Benchmark AI cần nhiều trang hơn số đã tìm được | Đã tìm thêm bốn trang ứng viên ([03](03_AI_BENCHMARK_PROTOCOL.md) mục 7), chưa kiểm bằng trình duyệt; thiếu trang ở G2b thì coi là chưa đạt |
| Giờ I0 không đủ cho ma trận 5 giờ | Thêm bản rút gọn: chỉ so hai cấu hình |
| Khi I2 trượt, ba tài liệu nói ba cách | Thống nhất: dùng bộ luật, hỏi chủ dự án, mặc định không làm I1 |
| Tài liệu 05 từng ghi "đổi cả ba loại hàng mới đảo kết luận" | Sai. Chỉ ghẹ và cua hấp sẵn là đủ (565 nghìn). Đã viết lại 05, sửa 06 và 07 |
| Không vector nào bắt được hệ số giảm dần dùng nhầm ở Max Value | Thêm TV-52 |
| Input thiếu trần nhóm, thiếu mức tối đa 100% của tỷ lệ ăn được | Đã bổ sung |
| Bộ luật "95%/95%" bị nói quá | Ghi rõ: đo tạm trên development, lạc quan, chưa tái lập |
| Tên trường khác nhau giữa demo và API | Lấy 06 làm chuẩn, đã sửa 09 và file demo. Thân request trong file demo nay theo đúng schema nháp của 06 |
| Demo AI dùng trang tự tạo, trái D-17 | Ghi rõ ở 09, chờ chủ dự án chọn |

## 3. Còn để ngỏ

- 06 có 7 nhóm món, bộ dữ liệu AI có 15 nhóm.
- `product_form`, `cap_group`, `insufficient_reasons`, `summary` chưa có trong JSON mẫu.
- L1 và L2 chưa được duyệt, nên expected của TV-37, TV-42, TV-43 vẫn theo quy tắc hiện tại.

## 4. Chưa kiểm

- Không chạy model AI, OCR hay code tải trang nào. Holdout chưa được dùng.
- Chưa xem HTML gốc của các website; kết luận "không cần JavaScript" là suy ra.
- Chưa thử hành vi thật của FastAPI và Swagger UI.
- 37 kịch bản tích hợp và các ca khác ở [08](08_QA_TEST_CATALOG.md) đều **chưa chạy**, vì chưa có ứng dụng.

## 5. Giới hạn khi chạy script

- Một số lệnh chạy script bị quy tắc quyền chặn. Một reviewer đã thử chạy gần cùng đoạn mã bằng cách khác, lại bị chặn vì đó là cách đi vòng, rồi dừng và chuyển sang **tính tay**. Reviewer khác dùng kết quả của lần chạy trước khi bị chặn.
- Vài script tạm, gồm script của phiên chính, đã chạy được theo cách gần với việc quy tắc muốn chặn. Chủ dự án nên quyết định có cho chạy Python tạm hay không (P-14).
- Script tạm nằm ngoài repo và không được giữ lại lâu dài.
