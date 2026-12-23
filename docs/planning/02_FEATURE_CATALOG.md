# 02 — Feature Catalog

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu lịch sử, nội dung bên dưới giữ nguyên. Dự án nay là sản phẩm cá nhân độc lập: các ràng buộc quản trị, yêu cầu phê duyệt bên ngoài, giới hạn chỉ làm Backend và deadline cũ **hết hiệu lực** (D-26 đến D-29 trong [DECISIONS](../../DECISIONS.md)). Phạm vi hiện hành: [Product Scope](12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Trạng thái: đề xuất. Tiêu chí nghiệm thu nằm ở [04](04_USER_STORIES_ACCEPTANCE_CRITERIA.md), cách tính giờ ở [06](06_EFFORT_ESTIMATION.md).

**Cách đọc:** UV = User Value, WOW = WOW Factor, VĐ = khả năng giải thích khi vấn đáp; thang 1–5, 5 là tốt nhất. Giờ là **giờ kỳ vọng của chủ dự án**, gồm đọc hiểu code, chạy test, thử trên `/docs`, sửa và tạo PR.

## MVP Core

| ID | Tính năng | Mức | UV | WOW | VĐ | Giờ | Phụ thuộc | Rủi ro |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C1 | Khung dự án, lưu trữ, dữ liệu mẫu | Cam kết | 2 | 1 | 5 | 6,2 | – | Thấp |
| C2 | Nhà hàng, hạng vé, menu | Cam kết | 4 | 1 | 5 | 8,3 | C1 | Trung bình |
| C3 | Import CSV: xem trước rồi xác nhận | Cam kết | 4 | 3 | 5 | 7,2 | C2 | Trung bình |
| C4 | Chuẩn hóa tên và phân loại bằng từ điển | Cam kết | 4 | 3 | 5 | 5,2 | C2 | Trung bình |
| C5 | Giá trị tham chiếu có nguồn | Cam kết | 5 | 5 | 4 | 5,2 | C4, dữ liệu G5 | **Cao** (dữ liệu) |
| C6 | Hồ sơ người ăn và an toàn dị ứng | Cam kết | 5 | 3 | 5 | 6,3 | C4 | **Cao** (an toàn) |
| C7 | Engine tối ưu, chế độ Max Value | Cam kết | 5 | 4 | 4 | 14,5 | C5, C6 | **Cao** (khó hiểu) |
| C8 | Hoà vốn, giá vé trần, kết luận, so sánh hạng vé | Cam kết | 5 | 5 | 5 | 6,3 | C7 | Trung bình |
| C9 | Giải thích vì sao chọn và không chọn | Cam kết | 5 | 4 | 5 | 5,2 | C7 | Trung bình |
| C10 | Balanced, Personalized, so sánh ba chế độ | Cam kết | 4 | 4 | 5 | 5,3 | C7 | Trung bình |
| C11 | Import Excel | Có điều kiện | 3 | 1 | 5 | 3,2 | C3 | Thấp |

| ID | Dữ liệu cần | Phương án dự phòng | Demo |
| :--- | :--- | :--- | :--- |
| C1 | Nhà hàng Mẫu | File JSON nếu SQLite gây khó | Khởi động là có sẵn dữ liệu |
| C2 | Hai hạng vé, món nào thuộc hạng nào, giới hạn phần | Bỏ sửa và xóa, giữ tạo và xem | Tạo một hạng vé mới |
| C3 | CSV đúng và CSV có lỗi cố ý | Gửi nội dung CSV trong JSON nếu không được dùng `python-multipart` | File có 3 dòng lỗi, hệ thống chỉ đúng dòng và lý do |
| C4 | Từ điển khoảng 60–100 từ khóa | `difflib` có sẵn thay `rapidfuzz` | "Ghe hấp sả" được nhận ra là ghẹ |
| C5 | Giá 9–15 nguyên liệu có URL và ngày, trong đó có ít nhất một món rau; khối lượng phần; tỷ lệ ăn được | "Chưa có dữ liệu", không ghi 0đ | Hỏi "con số này từ đâu?" |
| C6 | 14 nhóm dị ứng EU | Không có. **Không được cắt** | Món chưa rõ bị loại kèm lý do |
| C7 | Từ C5 và C6 | Tham lam theo đ/gram, ghi rõ "gần đúng" | Thực đơn tối đa và thực đơn vừa đủ hoà vốn |
| C8 | Giá vé, phụ thu, thuế | Bỏ so sánh hạng vé | "Một vé, ba người" |
| C9 | Kết quả C7 | Chỉ nêu lý do bị loại | "Vì sao không có tôm?" |
| C10 | Số sao sở thích, món rau | Bỏ thanh trượt, dùng một mức | Ba thực đơn cạnh nhau |
| C11 | Một file Excel | CSV | Cùng file, hai định dạng |

## MVP Intelligence

| ID | Tính năng | Mức | UV | WOW | VĐ | Giờ | Phụ thuộc | Rủi ro |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| I4 | Độ nhạy: kết luận chắc đến đâu, con số nào quan trọng nhất | Cam kết | 5 | 5 | 4 | 4,2 | C8 | Thấp |
| I5 | "Nên hỏi nhà hàng món nào trước", biết khi nào dừng | Cam kết | 5 | 5 | 5 | 3,2 | C6, C8 | Thấp |
| I0 | Bộ nối AI dùng chung và bài kiểm tra chất lượng | Cam kết | 2 | 2 | 4 | 5,8 | C4, Ollama | **Cao** |
| I2 | Dán nội dung trang, AI sắp thành menu | Cam kết | 4 | 5 | 4 | 7,0 | I0, C3 | **Cao** |
| I1 | AI gợi ý nhóm và nguyên liệu cho món lạ | Có điều kiện | 4 | 5 | 3 | 8,7 | I0, C4 | **Cao** |
| I3 | Đọc menu từ URL được hỗ trợ | Có điều kiện | 3 | 4 | 3 | 7,5 | C3 | **Cao** |

| ID | Dữ liệu cần | Phương án dự phòng | Demo |
| :--- | :--- | :--- | :--- |
| I4 | Từ C8 | Chỉ hiển thị phần trăm biên | "Trong các con số, giá ghẹ ảnh hưởng nhiều nhất" |
| I5 | Từ C6, C8 | Liệt kê món chưa rõ theo giá trị | "Ba câu hỏi là đủ để kết luận về giá vé" |
| I0 | Một đoạn văn bản để chỉnh | Bỏ AI, dùng từ điển | Bảng kết quả đo |
| I2 | 3 đoạn văn bản thật, gán nhãn tay | Mỗi dòng một món, người dùng sửa | Dán một đoạn menu thật, nhận bản xem trước |
| I1 | 40 tên từ điển bỏ sót, 30 tên có dị ứng đã biết, 30 tên để chỉnh | Embedding `bge-m3`, rồi "không rõ" | Món lạ được gợi ý, người dùng xác nhận |
| I3 | Điều khoản từng website; HTML mẫu tự tạo | Dán nội dung (I2) | URL Cửu Vân Long ra danh sách món |

**Ghi chú**

- **Gợi ý giá trị tham chiếu:** AI chỉ đề xuất *nguyên liệu chính* từ danh sách đóng. Khi người dùng xác nhận, hệ thống tra giá có nguồn của nguyên liệu đó. Chưa xác nhận thì chưa có giá trị.
- **I4 và I5 không dùng AI.** Đây là suy luận từ engine, chạy lại nhiều lần với dữ liệu khác. Khi trình bày phải nói đúng như vậy.

## Stretch

| ID | Tính năng | UV | WOW | VĐ | Vì sao để sau |
| :--- | :--- | :--- | :--- | :--- | :--- |
| S1 | URL bất kỳ bằng luật nhận dạng chung | 3 | 3 | 2 | Dễ lấy nhầm menu điều hướng; chỉ khoảng 1/4 website có chữ |
| S2 | Tối ưu cho nhóm nhiều người | 4 | 4 | 3 | Bài toán khó hơn hẳn |
| S3 | Đọc ảnh menu | 3 | 4 | 2 | 4/15 website dùng ảnh nên có ích, nhưng model mở đọc chữ Việt trong ảnh còn sai nhiều |
| S4 | AI viết lại lời giải thích | 2 | 3 | 2 | Có thể làm sai số; mẫu câu đã đủ |
| S5 | Phí đồ thừa, giới hạn giờ ăn | 3 | 2 | 5 | Thiếu dữ liệu chuẩn; làm trước tiên nếu dư thời gian |

**Đã cân nhắc và loại:** chatbot, cloud AI làm phụ thuộc chính, tự thu thập giá, tài khoản người dùng.
