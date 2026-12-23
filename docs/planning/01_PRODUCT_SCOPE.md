# 01 — Product Scope

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu lịch sử, nội dung bên dưới giữ nguyên. Dự án nay là sản phẩm cá nhân độc lập: các ràng buộc quản trị, yêu cầu phê duyệt bên ngoài, giới hạn chỉ làm Backend và deadline cũ **hết hiệu lực** (D-26 đến D-29 trong [DECISIONS](../../DECISIONS.md)). Phạm vi hiện hành: [Product Scope](12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Trạng thái: **đề xuất, chờ chủ dự án duyệt**. Không phải API Spec, kiến trúc hay WBS chính thức. Ngày: 2026-12-23.

## 1. Sản phẩm

> **Smart Buffet Optimizer: biết vé buffet có đáng với chính bạn không, trước khi trả tiền.**

Người dùng đưa vào menu, giá vé và hồ sơ người ăn. Hệ thống trả lời:

1. **Vé này có đáng với tôi không?** Kèm giá vé trần: mức giá mà nguyên liệu còn bù được, luôn hiển thị dạng khoảng.
2. **Nên ăn gì, mấy phần?** Theo ba chế độ, trong giới hạn sức ăn.
3. **Vì sao, và chắc đến đâu?** Con số nào có nguồn, con số nào là giả định, cần hỏi thêm gì.

Kết luận chỉ xét **giá trị nguyên liệu theo giá bán lẻ**. Nó không đánh giá chất lượng, phục vụ hay trải nghiệm.

## 2. Luồng nghiệp vụ

| Bước | Hệ thống làm | Ai chịu trách nhiệm đúng sai |
| :--- | :--- | :--- |
| 1. Nguồn menu | Nhận nhập tay, CSV/Excel, văn bản dán vào, hoặc URL được hỗ trợ | Người dùng |
| 2. Trích xuất | Biến nguồn thành danh sách món ở dạng **bản xem trước** | Code; AI chỉ với văn bản lộn xộn |
| 3. Hiểu menu | Chuẩn hóa tên, gắn nhóm món và nguyên liệu chính | Từ điển trước, AI gợi ý phần còn lại, người dùng xác nhận |
| 4. Giá trị tham chiếu | Ghép nguyên liệu với giá có nguồn và ngày | Dữ liệu đã kiểm tra tay. **AI không tạo giá** |
| 5. Hồ sơ | Dị ứng, món không ăn, sức ăn, sở thích | Người dùng |
| 6. Tối ưu | Chọn món theo ba chế độ | Thuật toán |
| 7. Tư vấn | Kết luận, giá vé trần, lý do, độ nhạy, câu nên hỏi | Thuật toán và mẫu câu |

**Nguyên tắc phân vai:** luật xử lý điều đã biết, AI gợi ý điều chưa biết, người dùng xác nhận, thuật toán tính toán.

## 3. Phạm vi theo ba nhóm

| Nhóm | Cam kết | Có điều kiện |
| :--- | :--- | :--- |
| **MVP Core** | Nhà hàng, hạng vé, menu; nhập tay và CSV; từ điển món; giá trị có nguồn; dị ứng; ba chế độ và so sánh; hoà vốn, giá vé trần, kết luận; giải thích | Excel |
| **MVP Intelligence** | Độ nhạy; "nên hỏi gì trước"; **dán nội dung trang, AI sắp thành menu** | AI phân loại món lạ; đọc thẳng từ URL được hỗ trợ |
| **Stretch** | – | Phí đồ thừa và giờ ăn; nhóm nhiều người; đọc ảnh; URL bất kỳ; AI viết lại lời giải thích |

- **Core demo độc lập được**, không cần AI hay mạng (trừ giao diện `/docs`, xem [07](07_RISK_AND_FALLBACK_PLAN.md)).
- **Có điều kiện** nghĩa là vẫn thuộc MVP mục tiêu, nhưng chỉ làm khi còn giờ ở cổng kiểm soát ([03](03_MVP_PRIORITIZATION.md)).
- **Vì sao chọn "dán nội dung trang" làm phần cam kết?** Một tính năng này có cả hai thứ Decision 02 yêu cầu: AI thật lúc chạy, và lấy menu từ website, dùng được cho mọi trang có chữ copy được.

Chi tiết từng tính năng: [02](02_FEATURE_CATALOG.md). Tiêu chí nghiệm thu: [04](04_USER_STORIES_ACCEPTANCE_CRITERIA.md).

## 4. Thay đổi so với đề xuất ở Phase 1A

| Nội dung | Phase 1A | Phase 1B | Lý do |
| :--- | :--- | :--- | :--- |
| Lấy menu từ website và AI | Should-have | **Cam kết** ở dạng dán nội dung; URL trực tiếp và AI phân loại có điều kiện | Decision 02 và estimate ở [06](06_EFFORT_ESTIMATION.md) |
| Balanced, Personalized | Bậc 2 | **Core** | Dùng chung engine, thuộc D-03 |
| Độ nhạy, "nên hỏi gì trước" | Ý tưởng | **Cam kết** | Rẻ, khác biệt rõ |
| Giá vé trần | Chưa có | **Core** | Làm kết luận đơn giản hơn |

## 5. Trích xuất website: hứa đúng mức

Khảo sát 15 thương hiệu buffet Việt Nam ngày 2026-12-23 ([05](05_TECHNICAL_FEASIBILITY.md)): chỉ **3/15** có đủ tên món dạng chữ, 4/15 là ảnh, 6/15 nghi cần JavaScript. Vì vậy:

- **Không hứa** "dán URL bất kỳ là có menu".
- **Hứa:** "trang nào copy được chữ thì dán vào, AI sắp xếp lại". Nếu còn giờ thì thêm URL của 2–3 website được hỗ trợ.
- **Không giúp được** với menu dạng ảnh.
- Mọi kết quả trích xuất đều phải được người dùng xác nhận trước khi lưu.

## 6. Từ menu thật tới kết luận: giới hạn phải nói rõ

Menu lấy từ website chỉ có **tên món**, không có khối lượng phần, giá hay thành phần dị ứng. Bảng giá của dự án chỉ có khoảng 9–15 nguyên liệu. Vì vậy:

- Nhà hàng thật vừa nhập vào **thường sẽ nhận "Chưa đủ dữ liệu"** cho đến khi người dùng bổ sung. Đây là suy luận, chưa đo.
- Để giảm khoảng trống này: khối lượng phần mặc định theo nhóm món (tin cậy Thấp), và hiển thị tỷ lệ món đã có giá trị.
- Luồng trọn vẹn đến kết luận được demo trên Nhà hàng Mẫu, theo D-17.

## 7. Ngoài phạm vi

Frontend; tài khoản và đăng nhập; đặt bàn, thanh toán; tư vấn y tế, dinh dưỡng; tự động thu thập giá từ cửa hàng; chatbot; AI tạo giá; tuyên bố "an toàn" cho người dị ứng.

## 8. Giả định

| Giả định | Trạng thái |
| :--- | :--- |
| Làm cá nhân, dùng AI hỗ trợ | Chủ dự án báo giảng viên **đã cho phép**. Chưa rõ cách khai báo AI và cách chấm phần phối hợp nhóm |
| Đề tài, thư viện ngoài, lịch cụ thể | **Chưa có xác nhận** |
| 56 giờ/tuần, 4 tuần | Chủ dự án cung cấp |
| Template API Spec, WBS, bảng phân công | **Chưa có** |
