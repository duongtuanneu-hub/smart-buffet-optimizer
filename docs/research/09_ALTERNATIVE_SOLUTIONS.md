# 09 — Alternative Solutions

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu lịch sử, nội dung bên dưới giữ nguyên. Dự án nay là sản phẩm cá nhân độc lập: các ràng buộc quản trị, yêu cầu phê duyệt bên ngoài, giới hạn chỉ làm Backend và deadline cũ **hết hiệu lực** (D-26 đến D-29 trong [DECISIONS](../../DECISIONS.md)). Phạm vi hiện hành: [Product Scope](../planning/12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Mục đích: phản biện chính đề xuất ở [07](07_PRODUCT_RECOMMENDATION.md) và chuẩn bị phương án dự phòng. Mọi lựa chọn đều chờ duyệt.

## 1. Phương án sản phẩm

| Phương án | Giá trị người dùng | Độ khó | Rủi ro lớn nhất | Nhận xét |
| :--- | :--- | :--- | :--- | :--- |
| **A. Tư vấn vé trước khi mua, kèm thực đơn** | Cao | Vừa | Khối lượng phần là giả định | **Đề xuất** |
| B. Máy tính lời lỗ sau khi ăn | Thấp: đã trả tiền rồi | Thấp | Giống các repo đã có | Dễ nhưng ít khác biệt |
| C. Trợ lý chat về menu | Vừa | Cao | Phụ thuộc AI, khó vấn đáp | Không phù hợp |
| D. Bộ lọc dị ứng cho menu | Cao với nhóm nhỏ | Vừa | Sai sót ảnh hưởng sức khỏe | Quá rủi ro nếu là chức năng chính |
| E. Đổi đề tài: giỏ hàng theo ngân sách | Vừa | Thấp | Gần với ví dụ của đề bài, ít ấn tượng | **Dự phòng** nếu giảng viên không nhận đề tài |

Phương án E dùng lại được engine ("sức ăn" thành "ngân sách"), phần nghiên cứu công nghệ và chuẩn bị vấn đáp. Nghiên cứu về thị trường, giá món, khẩu phần và dị ứng thì phần lớn phải bỏ.

## 2. Phản biện đề xuất A

| Phản biện | Đánh giá trung thực |
| :--- | :--- |
| "Quy tắc đơn giản đã đủ" | **Đúng một phần.** Trong case study, tham lam theo đ/gram kém DP 0–3,3% ở ba mức sức ăn mặc định. Giá trị của sản phẩm nằm ở kết luận, ràng buộc và giải thích, không nằm ở chênh lệch điểm số |
| "Dữ liệu đầu vào là đoán" | **Đúng với khối lượng phần.** Vì thế có ba kịch bản, và kết luận không bao giờ chắc chắn hơn dữ liệu |
| "Kết luận nghiêng về không đáng cho gần như mọi người" | Đúng với người ăn ít hoặc không ăn cua, ghẹ. Người dùng đi ăn buffet còn vì trải nghiệm; sản phẩm phải ghi rõ chỉ xét giá trị nguyên liệu |
| "Ít người cần" | Có cơ sở: chỉ 4,07% người Nhật trong khảo sát luôn cố ăn vượt giá vé. Đây là sản phẩm học tập có bài toán rõ, không nên tuyên bố có thị trường lớn |
| "Đã có AYCE Damage Calculator" | Đúng. Khác ở thời điểm dùng, dị ứng, hạng vé và dữ liệu Việt Nam |
| "Cổ vũ ăn quá mức" | Đã xử lý bằng quy tắc dừng và trần, nhưng tên "Optimizer" vẫn dễ gây hiểu lầm. Lời giới thiệu phải nói rõ |

**Điều kiện khiến đề xuất A không còn đúng:** giảng viên không nhận đề tài, hoặc bạn không có đủ thời gian để kiểm tra dữ liệu 25–40 món. Khi đó chọn E.

## 3. Phương án thuật toán

| Phương án | Kết quả thử | Khi nào chọn |
| :--- | :--- | :--- |
| Tham lam theo đ/gram | Kém DP trung bình khoảng 1% trên dữ liệu giả lập, 3,3% ở case study 450 g | **Dự phòng** nếu không kịp hoặc không giải thích được DP |
| **DP một lớp + ghép nhóm** | Luôn tối ưu theo mô hình, dưới 5 ms cho cả câu trả lời | **Đề xuất** |
| Vét cạn | Đúng nhưng chỉ chạy với ít món | Dùng trong test |
| OR-Tools | Chưa thử | Khi có nhiều ràng buộc hơn hẳn |

**Nếu phải lùi về tham lam:** vẫn giữ được tư vấn vé, điểm hoà vốn gần đúng, giải thích và dị ứng. Mất: bảo đảm tối ưu, tối thiểu rau. Phải ghi kết quả là "gần đúng".

### Phương án chấm sở thích đã loại

| Phương án | Vì sao loại |
| :--- | :--- |
| Trộn hai thang sao | Bị nhân hệ số vượt cả hai mặt ở 269/450 thực đơn thử |
| Nhân hệ số cố định, yếu (0,5–1,5) | Có trường hợp thực đơn không đổi so với Max Value |

Đề xuất hiện tại: nhân `(sao/3)^s` với thanh trượt `s` ([04](04_OPTIMIZATION_ALGORITHMS.md)).

## 4. Phương án dữ liệu

| Phương án | Độ tin cậy | Công sức | Nhận xét |
| :--- | :--- | :--- | :--- |
| Cân thật khoảng 10 món | Cao nhất | Một bữa ăn; tốn tiền vé, **tùy chủ dự án**, không bắt buộc | Tốt nhất, nhưng không phải điều kiện của ngân sách 0đ |
| **Tham khảo có nguồn + ba kịch bản** | Trung bình – Thấp | Vừa | **Đề xuất** |
| Để AI đoán giá và khối lượng | Không truy được | Thấp | Loại |
| Dùng giá gọi món của nhà hàng khác | Truy được nhưng thổi phồng | Vừa | Chỉ để tham khảo |

## 5. Phương án khi AI hoặc trích xuất website không khả thi

| Hỏng phần nào | Thay bằng | Ảnh hưởng tới demo |
| :--- | :--- | :--- |
| Ollama không cài được, chậm, hoặc trượt bài kiểm tra ở [03](03_AI_FEASIBILITY.md) | Từ điển và người dùng xác nhận | Không. Đổi cách gọi thành "Smart" |
| Website đổi cấu trúc hoặc chặn | Dán HTML đã lưu, CSV, nhập tay | Không, nếu demo bằng file |
| `openpyxl` lỗi trên Python 3.14 | CSV | Nhỏ |
| `rapidfuzz` không được phép dùng | `difflib` có sẵn trong Python | Nhỏ |
| `python-multipart` không được phép dùng | Gửi danh sách món dạng JSON | Mất phần upload file |
| Mất mạng khi demo | Tính toán chạy local; giao diện `/docs` cần mạng hoặc file lưu sẵn ([10](10_DEMO_STRATEGY.md)) | Có, nếu không chuẩn bị trước |

## 6. Phương án phạm vi

| Mức | Gồm | Khi nào |
| :--- | :--- | :--- |
| Tối thiểu | MVP bậc 1 với tham lam, nhập JSON | Rất ít thời gian |
| **Mục tiêu** | MVP bậc 1 và bậc 2 | Kế hoạch chính |
| Mở rộng | Thêm website hoặc Ollama, **chọn một** | Bậc 2 xong trước khi hết tuần 3 |

Nếu chỉ kịp một tính năng Should-have thì nên chọn **trích xuất website**: menu Cửu Vân Long là danh sách HTML đơn giản, kết quả nhìn thấy ngay và dễ giải thích hơn LLM. Đổi lại, sản phẩm sẽ không có LLM và không nên gọi là "AI-powered".
