# 07 — Product Recommendation

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu nghiên cứu lịch sử. Ràng buộc quản trị, giới hạn phạm vi và deadline của giai đoạn đầu **hết hiệu lực** (D-26 đến D-29), phần không còn áp dụng đã được lược bỏ (D-37); xem [DECISIONS](../../DECISIONS.md). Phạm vi hiện hành: [Product Scope](../planning/12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Trạng thái: đề xuất, chờ chủ dự án duyệt. Không chốt API Spec hay kiến trúc.

## 1. Đề xuất

> **Smart Buffet Optimizer: biết vé buffet có đáng với chính bạn không, trước khi trả tiền.**

Hệ thống nhận menu, giá vé và hồ sơ người ăn, rồi trả lời ba câu hỏi:

1. **Có nên mua vé này không?** Bốn mức từ "Đáng" đến "Không đáng", hoặc "Chưa đủ dữ liệu".
2. **Nên ăn gì, bao nhiêu phần?** Theo ba chế độ, trong giới hạn sức ăn.
3. **Vì sao?** Mỗi con số có nguồn, khoảng sai số và mức tin cậy.

## 2. Vì sao chọn hướng này

- Thời điểm có giá trị nhất là **trước khi mua vé**. Sau khi trả tiền, chi phí chìm dễ khiến người ta ăn nhiều hơn ([01](01_MARKET_RESEARCH.md)).
- Kết luận thật sự khác nhau theo từng người. Trong thử nghiệm khả thi, cùng vé Cửu Vân Long cho kết quả "nghiêng về đáng" với người ăn được mọi món, "nghiêng về không đáng" với người dị ứng giáp xác, và "không đáng" nếu dị ứng cả nhuyễn thể ([04](04_OPTIMIZATION_ALGORITHMS.md)). Kết luận cũng đổi theo sức ăn: người ăn ít (300 g) nhận "nghiêng về không đáng". Khối lượng phần trong thử nghiệm là **giả định**, nên đây là bằng chứng về hướng sản phẩm, không phải về nhà hàng.
- Phần lõi là tính toán và quyết định, nên kiểm chứng được độc lập với giao diện.

## 3. Điểm khác biệt

| So với | Khác biệt |
| :--- | :--- |
| Ứng dụng CRUD thông thường | Có thuật toán tối ưu, xử lý dữ liệu không chắc chắn và giải thích kết quả |
| AYCE Damage Calculator, đối thủ gần nhất | Tập trung vào quyết định mua vé, có dị ứng và sở thích, dữ liệu Việt Nam, dạng API |
| App quét menu bằng AI | Không để AI bịa giá; mọi số truy được nguồn |

Khi giới thiệu sản phẩm nên **chủ động nhắc tới AYCE Damage Calculator** và nêu rõ điểm khác, không nói là "đầu tiên".

## 4. WOW features

| # | Tính năng | Giá trị thật cho người dùng |
| :--- | :--- | :--- |
| W1 | **Tư vấn vé** bốn mức, có "chưa đủ dữ liệu" | Tránh mất tiền cho vé không hợp; khi có nhiều hạng vé thì biết có đáng lên hạng không |
| W2 | **Điểm hoà vốn và điểm dừng** | Biết ăn đến đâu là đủ, không cần cố |
| W3 | **Con số trung thực**: khoảng giá, nguồn, ngày, mức tin cậy, và **"giá phải sai bao nhiêu thì kết luận đổi"** | Tin được, biết chỗ nào còn đoán |
| W4 | **"Vì sao không?"**: lý do món bị loại | Hiểu và tự điều chỉnh. Với món chưa rõ dị ứng: có danh sách nên hỏi nhà hàng |
| W5 | **Ba chế độ đặt cạnh nhau, với thanh trượt "đáng tiền ↔ đúng gu"** | Thấy giá trị giảm bao nhiêu khi ăn cân bằng hơn |

W2 tốn ít công sức: với mỗi kịch bản, một lần chạy quy hoạch động đã cho đáp án ở mọi mức sức ăn.

## 5. Phạm vi MVP

Chia hai bậc theo [06](06_FEATURE_PRIORITIZATION.md):

- **Bậc 1 (lõi):** tạo và xem dữ liệu cơ bản, nhập tay và CSV, loại trừ dị ứng, giá trị có nguồn, engine Max Value, điểm hoà vốn, tư vấn vé, giải thích. Tự nó đã là sản phẩm demo được.
- **Bậc 2:** Balanced, Personalized, so sánh ba chế độ, mức rau tối thiểu, Excel, so khớp mờ, sửa và xóa dữ liệu.

**Ngoài MVP:** trích xuất website và AI local (Should-have); nhóm nhiều người, OCR, phí đồ thừa (Stretch).

### Về chữ "AI-powered"

| Phương án | Ưu điểm | Nhược điểm |
| :--- | :--- | :--- |
| A. MVP không LLM, thêm Ollama ở Should-have | An toàn, dễ giải thích, vẫn có AI thật nếu kịp | Nếu không kịp thì tên sản phẩm hơi quá |
| B. Đưa Ollama vào MVP | Tên và nội dung khớp | Thêm rủi ro cài đặt, chất lượng tiếng Việt chưa đo |
| C. Bỏ chữ "AI-powered" | Trung thực nhất | Kém thu hút |

**Đề xuất A**. Kèm đề xuất: nếu chỉ kịp một tính năng Should-have thì chọn website. Khi đó, hoặc khi đến cuối tuần 3 chưa có Ollama, giới thiệu là "Smart", không nói "AI-powered".

## 6. Kịch bản demo

"Một vé, ba người": cùng vé, chỉ đổi người ăn, kết luận thay đổi. Kịch bản 3 phút, 8 phút và phương án dự phòng nằm ở [10](10_DEMO_STRATEGY.md).

## 7. Tính khả thi kỹ thuật

Lõi là Python thuần, không có hộp đen. Mỗi nhóm chức năng tách được thành một phần riêng với schema vào và ra rõ ràng; cách tổ chức cụ thể chờ P-09. Khi thiếu thời gian có thứ tự cắt ở [06](06_FEATURE_PRIORITIZATION.md).

## 8. Giả định chưa xác nhận

| Giả định | Nếu sai |
| :--- | :--- |
| Dùng được các thư viện ngoài đã chọn | Bỏ upload file (CSV cũng cần `python-multipart`), so khớp mờ và website; nhập bằng JSON; lõi vẫn chạy bằng Python thuần |
| Hướng buffet dùng được | Giữ engine, đổi miền dữ liệu (ví dụ combo giỏ hàng theo ngân sách, [09](09_ALTERNATIVE_SOLUTIONS.md)) |
| Có khoảng 4 tuần | Cắt theo thứ tự ở tài liệu 06 |

## 9. Rủi ro lớn nhất

1. **Dữ liệu khối lượng phần.** Đang là giả định và chi phối kết quả. Giảm bằng cách hiển thị khoảng, cho người dùng sửa, và đếm hoặc cân thật nếu có dịp.
2. **Quá tải phạm vi.** Cần số giờ mỗi tuần để kiểm chứng.
3. **Thuật toán khó giải thích cho người dùng.** Có ví dụ 3 món tính tay ở [04](04_OPTIMIZATION_ALGORITHMS.md), mục 8.
4. **Hiểu lầm về dị ứng.** Luôn ghi "hỏi nhà hàng", không ghi "an toàn".
5. **Nêu tên nhà hàng thật.** Kết luận "không đáng" dựa trên giả định có thể gây hiểu lầm. Đề xuất: phần có kết luận dùng "Nhà hàng Mẫu" hư cấu.
6. **Khoảng sai số quá rộng** làm mọi câu trả lời giống nhau. Giảm bằng bốn mức kết luận và cân, đếm phần thật.

## 10. Quyết định cần duyệt

Danh sách duy nhất nằm ở [12](12_FINAL_EXECUTIVE_SUMMARY.md), mục 5.
