# 07 — Risk & Fallback Plan

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu nghiên cứu lịch sử. Ràng buộc quản trị, giới hạn phạm vi và deadline của giai đoạn đầu **hết hiệu lực** (D-26 đến D-29), phần không còn áp dụng đã được lược bỏ (D-37); xem [DECISIONS](../../DECISIONS.md). Phạm vi hiện hành: [Product Scope](12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Trạng thái: đề xuất. Xác suất và ảnh hưởng là đánh giá chủ quan.

## 1. Rủi ro chính

Mức của R1 và R2 là mức chấm trong bối cảnh cũ; nội dung hai rủi ro này đã đổi (D-27, D-37) và chưa chấm lại.

| ID | Rủi ro | Khả năng | Ảnh hưởng | Dấu hiệu sớm | Cách giảm và dự phòng |
| :--- | :--- | :--- | :--- | :--- | :--- |
| R1 | API Spec được duyệt chậm | Trung bình | Cao | Chưa có bản nháp trong 3 ngày đầu | PO review bản nháp ngắn sớm; làm dữ liệu và spike trong lúc chờ |
| R2 | Code khó hiểu, khó bảo trì | Trung bình | **Rất cao** | Không mô tả gọn được luồng của tính năng vừa merge | Thử một thay đổi nhỏ rồi mới merge ([06](06_EFFORT_ESTIMATION.md), mục 7); đơn giản hóa đoạn khó giải thích |
| R3 | Quá sức vì 56 giờ/tuần liên tục | Trung bình | Cao | Tuần 1 dưới 50 giờ | Dùng thứ tự cắt; nghỉ một ngày mỗi tuần và chấp nhận phạm vi nhỏ hơn |
| R4 | AI đọc menu kém hoặc chậm | **Cao** | Cao: mất cả AI lẫn lấy menu từ website | Spike tuần 1; cổng G2b hết ngày 2 tuần 3 | Tách theo dòng; thử I1 để giữ AI |
| R5 | Website đổi giao diện, chặn, hoặc điều khoản không cho phép | Trung bình | Thấp | Kiểm tra HTML gốc ở tuần 1 | Dán nội dung (I2) → CSV |
| R6 | Khối lượng phần là giả định nên kết luận sai | **Cao** | Cao | Độ nhạy cho thấy biên dưới 20% | Ba kịch bản, biên sai số, nhãn giả định, "Nhà hàng Mẫu" |
| R7 | Bỏ sót chất gây dị ứng | Thấp – Trung bình | **Rất cao** | Test dị ứng thất bại | Loại mặc định món chưa rõ; không nói "an toàn"; AI không được gỡ nhãn |
| R8 | Rủi ro gốc là điều kiện bên ngoài, đã hết áp dụng (D-26, D-28). Phần còn lại: một thư viện không dùng được | Chưa chấm lại | Chưa chấm lại | – | Bảng ở mục 2; hướng dự phòng ở [research/09](../research/09_ALTERNATIVE_SOLUTIONS.md) |
| R9 | Thư viện lỗi trên Python 3.14 | Thấp | Trung bình | Spike tuần 1 | Bảng ở mục 2 |
| R10 | Mở rộng phạm vi giữa chừng | Trung bình | Cao | Có ý tưởng mới ở tuần 2–3 | Ý tưởng mới vào Stretch; đóng băng tính năng ở G3 |
| R11 | Estimate vẫn lạc quan | **Cao** | Cao | Tỷ lệ giờ thực tế trên 1,05 ở cuối tuần 1 | Bảng điều chỉnh ở [06](06_EFFORT_ESTIMATION.md), mục 6 |
| R12 | Menu thật nhập vào nhưng không ra được kết luận | **Cao** | Trung bình | Tỷ lệ món có giá trị dưới 70% | Nói trước giới hạn; hiện danh sách món thiếu; khối lượng mặc định theo nhóm |

## 2. Dự phòng khi một phần không dùng được

| Không dùng được | Thay bằng | Mất gì |
| :--- | :--- | :--- |
| `openpyxl` | CSV | Excel |
| `python-multipart` | Gửi nội dung CSV dạng văn bản trong JSON | Nút chọn file |
| `rapidfuzz` | `difflib` có sẵn | Chậm hơn, không đáng kể |
| `beautifulsoup4` | `html.parser` có sẵn | Code dài hơn |
| `ollama` (thư viện) | Gọi HTTP bằng thư viện chuẩn | Không đáng kể |
| Ollama (phần mềm) | Từ điển, tách theo dòng | AI, và chữ "AI-powered" |
| Mạng | Dán nội dung vẫn chạy vì AI local; giao diện `/docs` cần file lưu sẵn hoặc phát mạng từ điện thoại | I3 trực tiếp |

## 3. Bảo mật và riêng tư

| Mối nguy | Biện pháp | Kiểm tra bằng |
| :--- | :--- | :--- |
| Server bị lợi dụng gọi địa chỉ nội bộ | So khớp chính xác tên miền, tắt chuyển hướng. DNS rebinding: chấp nhận vì danh sách cố định và ứng dụng chỉ chạy local | I3 AC2, AC3 |
| File quá lớn hoặc độc hại | Giới hạn dung lượng, số dòng, dung lượng sau giải nén; `defusedxml` | C3 AC5, C11 AC2 |
| Văn bản web điều khiển AI | AI chỉ trả số dòng và nhãn, tên lấy từ văn bản gốc, xác nhận tay | I2 AC1, AC4 |
| Lộ thông tin sức khỏe | Dị ứng chỉ nằm trong thân request; không ghi log; không gửi cho AI; lỗi 422 không lặp lại giá trị (FastAPI mặc định có lặp) | C6 AC4 |
| Gợi ý nhầm món gây dị ứng | Bộ test dị ứng là điều kiện của G2 và G3 | C6 AC5–AC8 |
| Bản quyền nội dung menu | Chỉ lưu tên món, URL, ngày; không commit HTML chép từ website; đọc điều khoản trước | Rà trước khi commit |
| Secret lọt vào repo | `.gitignore`, rà diff trước commit | Mỗi PR |

## 4. Giới hạn khi làm việc với Claude

Claude không cài được thư viện và mặc định không gọi được localhost. Test tự động bằng `TestClient` không cần server; phần thử trên `/docs` và Ollama do chủ dự án chạy. Cách phối hợp chờ P-14.
