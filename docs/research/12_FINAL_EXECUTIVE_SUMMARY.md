# 12 — Executive Summary

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu lịch sử, nội dung bên dưới giữ nguyên. Dự án nay là sản phẩm cá nhân độc lập: các ràng buộc quản trị, yêu cầu phê duyệt bên ngoài, giới hạn chỉ làm Backend và deadline cũ **hết hiệu lực** (D-26 đến D-29 trong [DECISIONS](../../DECISIONS.md)). Phạm vi hiện hành: [Product Scope](../planning/12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Đọc trong khoảng 10 phút. Ngày 2026-12-23, kết quả Phase 1A. Mọi đề xuất đều **chờ bạn duyệt**.

## 1. Đề xuất

> **Smart Buffet Optimizer: biết vé buffet có đáng với chính bạn không, trước khi trả tiền.**

Người dùng chọn nhà hàng, hạng vé, sức ăn, dị ứng và sở thích. Hệ thống trả về:

1. **Kết luận:** Đáng / Nghiêng về đáng / Nghiêng về không đáng / Không đáng / Chưa đủ dữ liệu.
2. **Thực đơn** theo ba chế độ, dừng khi đã đủ giá vé, không khuyến khích ăn cố.
3. **Lý do**, kèm nguồn, ngày và mức tin cậy của từng con số.

## 2. Bằng chứng hướng này hoạt động

Thử với giá bán lẻ thật và vé 675.000đ (vé tối Cửu Vân Long 625.000đ cộng VAT 8%, suy ra), tối đa 3 phần mỗi món:

| Người ăn | Hoà vốn cơ sở | Kết luận | Kết luận đổi khi giá chung |
| :--- | :--- | :--- | :--- |
| 1. Ăn vừa 450 g, ăn được mọi món | 360 g | Nghiêng về đáng | Thấp hơn 15% (thành Nghiêng về không đáng) |
| 2. Giống người 1, **thêm dị ứng giáp xác** | Không đạt | Nghiêng về không đáng | Thấp hơn 20% (thành Không đáng) hoặc cao hơn 49% (thành Nghiêng về đáng) |
| 3. Giống người 1, **ăn ít 300 g** | 360 g, vượt sức ăn | Nghiêng về không đáng | Cao hơn 16% (thành Nghiêng về đáng) |

**Cách ra kết luận:** tính ba lần với số liệu thận trọng, cơ sở và lạc quan. Hoà vốn được ở 3/3 lần là "Đáng", 2/3 là "Nghiêng về đáng", 1/3 là "Nghiêng về không đáng", 0/3 là "Không đáng". Quá ít dữ liệu thì trả "Chưa đủ dữ liệu".

**Giới hạn phải nhớ**

- Kết luận của người 1 **mong manh**: giá chung chỉ cần thấp hơn 15% là đổi.
- Khối lượng một phần là giả định; mới dùng 9 nguyên liệu; không phải đánh giá về nhà hàng.
- Nếu chỉ cho tối đa **2 phần** mỗi món, người 1 cũng thành "Nghiêng về không đáng" (thiếu 5 g).
- Người 2 giả định đã xác nhận thành phần của các món còn lại. Chưa xác nhận thì kết quả là "Chưa đủ dữ liệu".

## 3. Bảy điều quan trọng nhất

| # | Phát hiện | Ý nghĩa | Chi tiết |
| :--- | :--- | :--- | :--- |
| 1 | Đã có app tương tự cho buffet nướng (AYCE Damage Calculator) | Không nói "đầu tiên". Khác biệt là tư vấn trước khi mua, dị ứng, hạng vé, dữ liệu Việt Nam | [01](01_MARKET_RESEARCH.md) |
| 2 | Lõi không cần AI. Bốn trong tám dịch vụ AI miễn phí đã khảo sát không còn dùng được với 0đ | AI chỉ là phần thêm, chạy local, không được tạo giá | [03](03_AI_FEASIBILITY.md) |
| 3 | Không có bằng chứng model nhỏ hiểu tên món Việt | Phải qua bài kiểm tra trước khi dùng | [03](03_AI_FEASIBILITY.md) |
| 4 | Quy hoạch động đúng 100/100 ca so với vét cạn, nhưng ở ba mức sức ăn mặc định của case study, quy tắc đơn giản tốt nhất cho kết quả bằng nó | Giá trị nằm ở kết luận và giải thích, không ở chênh lệch điểm | [04](04_OPTIMIZATION_ALGORITHMS.md) |
| 5 | Dữ liệu yếu nhất là khối lượng một phần. Tỷ lệ ăn được phần lớn có nguồn chính thức của Nhật (loài tương đương); cua và sườn thì chưa | Luôn hiển thị khoảng và mức tin cậy | [05](05_DATA_STRATEGY.md) |
| 6 | Menu thật ghi "Ghe hấp sả", sai chính tả của ghẹ | Khớp từ khóa thông thường sẽ bỏ sót dị ứng. Món không rõ phải bị loại mặc định | [03](03_AI_FEASIBILITY.md) |
| 7 | `/docs` mặc định cần mạng để hiện giao diện | Phải chuẩn bị trước buổi demo | [10](10_DEMO_STRATEGY.md) |

## 4. Phạm vi đề xuất

**Thuật ngữ:** *MVP* là phần phải có. *Should-have* là phần nên có nếu kịp, *Stretch* là phần chỉ làm khi dư thời gian. *Max Value / Balanced / Personalized* là ba chế độ: ưu tiên giá trị, cân bằng và đa dạng, hợp sở thích. *So khớp mờ* là nhận ra tên món viết gần giống. *Quy hoạch động* là cách tính lần lượt từng mức sức ăn để chắc chắn tìm ra tổ hợp tốt nhất. *Vét cạn* là thử mọi tổ hợp.

| Bậc | Nội dung |
| :--- | :--- |
| **MVP bậc 1** (tự demo được) | Tạo và xem nhà hàng, hạng vé, menu; nhập tay và CSV; dị ứng (có xác nhận của người dùng) và sức ăn; giá trị có nguồn; chế độ Max Value; điểm hoà vốn; tư vấn vé; giải thích |
| **MVP bậc 2** | Balanced, Personalized có thanh trượt "đáng tiền ↔ đúng gu", so sánh ba chế độ, mức rau tối thiểu, Excel, so khớp mờ, sửa và xóa dữ liệu |
| **Should-have** | Trích xuất website, AI local. Nếu chỉ kịp một, chọn website |
| **Stretch** | Nhóm nhiều người, OCR, phí đồ thừa |

**Khác với phạm vi bạn đã chốt (D-02):** trích xuất website và mọi tính năng LLM rời khỏi MVP. Cần bạn duyệt rõ ràng.

## 5. Quyết định cần duyệt

| # | Quyết định | Đề xuất | Được | Mất |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Định vị sản phẩm | Tư vấn trước khi mua vé | Khác biệt rõ, đúng lúc người dùng cần | Ít hữu ích khi đã ngồi vào bàn |
| 2 | **Đổi phạm vi đã chốt (D-02)** | Trích xuất website và LLM rời khỏi MVP | Đủ sức làm một mình | Có thể không kịp làm hai phần này |
| 3 | Chia MVP hai bậc | Như mục 4 | Luôn có bản demo được | Balanced, Personalized làm sau |
| 4 | Chữ "AI-powered" (**có thể đổi tên đề tài ở D-01**) | Chỉ dùng nếu có AI thật. Nếu theo mục 4 chọn website thay cho AI local thì bỏ chữ này | Không bị bắt lỗi | Tên kém hấp dẫn hơn |
| 5 | Thước đo giá trị | Giá bán lẻ nguyên liệu, ba kịch bản | Truy được nguồn | Không tính công chế biến, phục vụ |
| 6 | Thuật toán | Quy hoạch động, Python thuần | Đúng tối ưu, có điểm hoà vốn | Khó hơn quy tắc chọn món đắt trước; phải luyện giải thích |
| 7 | Món chưa rõ dị ứng | Loại mặc định | An toàn | Người dị ứng thấy ít món cho tới khi hỏi nhà hàng |
| 8 | Nhà hàng trong demo | "Nhà hàng Mẫu" cho phần kết luận; Cửu Vân Long cho phần nhập liệu và nguồn giá | Không kết luận về nhà hàng thật trên số giả định | Bớt cảm giác "thật". Lựa chọn khác: dùng tên thật kèm ghi chú |
| 9 | Sức ăn mặc định | 300 / 450 / 650 g, chỉnh được | Có số để chạy | Bằng chứng yếu, phải ghi là giả định |
| 10 | Bốn mức kết luận và "Chưa đủ dữ liệu" | Như mục 2 | Trung thực, dễ hiểu | Ngưỡng "chưa đủ" còn phải chốt ở phase sau |

**Cần bạn cung cấp:** số giờ làm được mỗi tuần. Chưa có số này thì chưa thể nói MVP vừa sức.

## 6. Việc của bạn trước Phase 1B

| Ưu tiên | Việc | Vì sao |
| :--- | :--- | :--- |
| 1 | Hỏi giảng viên: làm cá nhân, đề tài, mốc thời gian, dùng AI, thư viện ngoài | Có thể đổi hướng dự án |
| 2 | Lấy template API Spec, WBS, bảng phân công | Bắt buộc theo đề bài |
| 3 | Gọi Cửu Vân Long hỏi VAT, phụ thu, thời gian ăn | Xác nhận giá vé thực trả |
| 4 | Mở lại [trang Divui](https://divui.com/cuu-van-long-premium) trong 26–30/12 | Nếu giá tối về 675.000đ thì xác nhận 10% là phụ thu lễ |
| 5 | Mở PDF Bảng thực phẩm Việt Nam 2007, chép tỷ lệ thải bỏ của tôm, cua, ghẹ, hàu, ngao, mực | Thay số của Nhật bằng số Việt Nam |
| 6 | Tùy chọn: khi có dịp đi buffet, cân khoảng 10 món | Cải thiện dữ liệu yếu nhất |

## 7. Rủi ro lớn nhất

1. **Giảng viên không chấp nhận làm cá nhân hoặc đề tài.** Dự phòng: cùng engine cho bài toán giỏ hàng theo ngân sách ([09](09_ALTERNATIVE_SOLUTIONS.md)).
2. **Phạm vi quá sức.** Dự phòng: bậc 1 là sản phẩm hoàn chỉnh; có thứ tự cắt ([06](06_FEATURE_PRIORITIZATION.md)).
3. **Không giải thích được thuật toán.** Dự phòng: bài tính tay và 28 câu hỏi ở [11](11_ORAL_EXAM_PREPARATION.md).

## 8. Đọc gì tiếp

| Nếu bạn có | Đọc |
| :--- | :--- |
| 10 phút nữa | [07 — Đề xuất sản phẩm](07_PRODUCT_RECOMMENDATION.md) |
| 20 phút | Thêm [10 — Demo](10_DEMO_STRATEGY.md) và mục 1 của [11 — Vấn đáp](11_ORAL_EXAM_PREPARATION.md) |
| Muốn kiểm tra độ tin cậy | [08 — Review độc lập](08_INDEPENDENT_REVIEW.md) |
