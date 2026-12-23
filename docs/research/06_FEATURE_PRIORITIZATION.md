# 06 — Feature Prioritization

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu lịch sử, nội dung bên dưới giữ nguyên. Dự án nay là sản phẩm cá nhân độc lập: các ràng buộc quản trị, yêu cầu phê duyệt bên ngoài, giới hạn chỉ làm Backend và deadline cũ **hết hiệu lực** (D-26 đến D-29 trong [DECISIONS](../../DECISIONS.md)). Phạm vi hiện hành: [Product Scope](../planning/12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Trạng thái: đề xuất, chờ duyệt (P-08).

## 1. Cách chấm

Thang 1–5. Với Complexity và Effort, **5 là khó nhất hoặc tốn công nhất**.

`Điểm = 3 × User Value + 2 × WOW + 2 × Dễ giải thích + Data + (6 − Complexity) + (6 − Effort)`, tối đa 50.

Điểm là đánh giá chủ quan dựa trên nghiên cứu, dùng để so sánh tương đối. Cost là điều kiện đạt hay không: mọi tính năng dưới đây đều có phương án 0đ.

## 2. Bảng điểm

| Tính năng | User Value | WOW | Complexity | Effort | Data | Cost | Dễ giải thích | Điểm |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Tư vấn vé: có đáng mua không | 5 | 5 | 2 | 2 | 4 | 0đ | 5 | 47 |
| Đường cong giá trị và điểm hoà vốn | 5 | 5 | 2 | 2 | 4 | 0đ | 4 | 45 |
| Giải thích vì sao chọn / không chọn | 5 | 4 | 2 | 3 | 5 | 0đ | 5 | 45 |
| So sánh 3 chế độ | 4 | 4 | 1 | 1 | 5 | 0đ | 5 | 45 |
| Sở thích, dị ứng, sức ăn | 5 | 3 | 2 | 2 | 5 | 0đ | 5 | 44 |
| Import Excel/CSV có báo lỗi từng dòng | 4 | 3 | 2 | 2 | 5 | 0đ | 5 | 41 |
| Ước tính giá trị có nguồn và khoảng giá | 5 | 5 | 3 | 4 | 3 | 0đ | 4 | 41 |
| Optimization Engine 3 chế độ | 5 | 5 | 4 | 4 | 4 | 0đ | 4 | 41 |
| Phân loại món bằng từ điển + fuzzy | 4 | 3 | 2 | 2 | 4 | 0đ | 5 | 40 |
| Quản lý nhà hàng, vé và menu | 4 | 1 | 2 | 2 | 5 | 0đ | 5 | 37 |
| Nhập món thủ công | 3 | 1 | 1 | 1 | 5 | 0đ | 5 | 36 |
| Tối ưu cho nhóm nhiều người | 4 | 4 | 4 | 4 | 4 | 0đ | 3 | 34 |
| Trích xuất menu từ website (danh sách cho phép + xem trước) | 4 | 4 | 4 | 4 | 3 | 0đ | 3 | 33 |
| Trợ lý AI local đọc menu lộn xộn | 3 | 4 | 4 | 3 | 4 | 0đ | 3 | 32 |
| OCR ảnh menu | 3 | 4 | 5 | 4 | 3 | 0đ | 2 | 27 |
| Cloud AI free-tier làm dự phòng | 2 | 2 | 3 | 2 | 3 | 0đ | 3 | 26 |
| Chatbot hỏi đáp | 2 | 3 | 4 | 4 | 3 | 0đ | 2 | 23 |

Điểm Complexity của tư vấn vé, đường cong và so sánh chế độ là phần **thêm vào sau khi đã có engine**. Tự chúng không chạy được nếu thiếu engine và dữ liệu giá trị.

## 3. Phân nhóm

Trong tài liệu này, **trần** là mức tối đa và **sàn** là mức tối thiểu.

### MVP bậc 1: lõi, phải xong trước

1. Tạo và xem nhà hàng, hạng vé, menu; có dữ liệu mẫu sẵn.
2. Nhập tay và import CSV, báo lỗi từng dòng.
3. Hồ sơ người dùng gửi theo request: dị ứng, món không ăn, sức ăn. Không cần tài khoản.
4. Gắn nhóm món bằng từ điển. Nhận diện dị ứng khớp cả không dấu. Người dùng sửa được nhãn dị ứng và xác nhận thành phần.
5. Giá trị thấp – cơ sở – cao, kèm nguồn, ngày, mức tin cậy.
6. Engine quy hoạch động cơ bản: chế độ Max Value, trần mỗi món và trần theo nhóm.
7. Điểm hoà vốn, tư vấn vé, mức chịu sai số, và quy tắc "Chưa đủ dữ liệu" kèm danh sách món nên hỏi nhà hàng.
8. Lý do chọn và không chọn.

Xong bậc 1 là đã có sản phẩm demo được trọn luồng.

### MVP bậc 2: hoàn thiện theo phạm vi đã thống nhất

9. Chế độ Balanced và Personalized, sàn theo nhóm.
10. So sánh ba chế độ.
11. Import Excel.
12. So khớp mờ tên món; sửa và xóa nhà hàng, vé, món (ngoài nhãn dị ứng đã có ở bậc 1).

### Should-have

13. Trích xuất menu từ website, giới hạn tên miền cho phép, có xem trước.
14. Trợ lý AI local (Ollama) cho món chưa nhận ra, tắt được.

### Stretch

15. Tối ưu cho nhóm nhiều người.
16. OCR ảnh menu.
17. Tính phí đồ thừa và thời gian ăn vào kế hoạch.

Tối ưu nhóm có điểm cao hơn website và Ollama một chút, nhưng xếp vào Stretch vì nó làm bài toán khó hơn hẳn và không nằm trong phạm vi đã thống nhất (D-02), còn hai tính năng kia thì có.

### Không khuyến nghị

- **Chatbot:** ít giá trị thật, đông đối thủ, khó giải thích.
- **Cloud AI làm phụ thuộc chính:** gói miễn phí thay đổi liên tục ([03](03_AI_FEASIBILITY.md)).

## 4. Đối chiếu với phạm vi đã thống nhất (D-02)

| Chức năng đã thống nhất | Vị trí đề xuất |
| :--- | :--- |
| Restaurant Management, Menu Management | MVP bậc 1 (tạo, xem), bậc 2 (sửa, xóa) |
| User Preferences | Bậc 1 (dị ứng, không ăn, sức ăn), bậc 2 (mức độ thích) |
| Manual Data Entry | Bậc 1 |
| Excel/CSV Import | CSV bậc 1, Excel bậc 2 |
| Automated Menu Extraction | **Should-have** |
| AI-powered Menu Analysis | Bậc 1 bằng từ điển; **phần LLM ở Should-have** |
| AI-assisted Food Value Estimation | Bậc 1, **không dùng AI**; AI chỉ gợi ý nguyên liệu chính nếu Ollama được làm |
| Optimization Engine | Max Value bậc 1; Balanced, Personalized bậc 2 |
| Result Analysis | Bậc 1, mở rộng thành tư vấn vé và giải thích |

**Cần nói rõ:** nếu Should-have không kịp, sản phẩm sẽ thiếu trích xuất website và mọi tính năng LLM so với D-02. Vì vậy cần chủ dự án duyệt thay đổi này.

## 5. Thứ tự cắt nếu trễ tiến độ

1. Trợ lý AI local, trích xuất website.
2. So khớp mờ, sửa và xóa dữ liệu (giữ phần sửa nhãn dị ứng).
3. Import Excel (giữ CSV).
4. Sàn theo nhóm (giữ trần). Balanced khi đó chỉ còn dựa vào đa dạng và trần.
5. Chế độ Balanced, Personalized và phần so sánh. Đây là lựa chọn cuối cùng, và phải được chủ dự án duyệt vì thay đổi D-03.

**Không cắt:** loại trừ dị ứng, nguồn dữ liệu, engine, trần khẩu phần, điểm hoà vốn, tư vấn vé, giải thích.

## 6. Rủi ro phạm vi

Hai bậc MVP gồm 12 mục, nhiều với một người mới học Python. Thời gian code thực tế ngắn hơn 4 tuần: tuần 4 dành cho đánh giá và phải chờ API Spec được duyệt (G-1). Còn phải kiểm tra tay dữ liệu 25–40 món. Đề bài cũng yêu cầu phạm vi gọn (MR-03). Vì vậy bậc 1 phải tự đứng được như một sản phẩm hoàn chỉnh.

Chưa biết số giờ làm mỗi tuần nên **chưa thể khẳng định là vừa sức**. Khi lập WBS ở Phase 1B cần ước lượng theo giờ. Nếu không đủ, cắt theo mục 5 trước khi bắt đầu code.
