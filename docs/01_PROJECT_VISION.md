# 01 — Product Vision

## Vấn đề

Khách ăn buffet trả một mức giá cố định, nhưng sức ăn, sở thích và dị ứng của mỗi người khác nhau. Trước khi mua, họ thường phải đoán vé có đáng tiền với mình hay không.

## Sản phẩm

**Smart Buffet Optimizer** nhận menu, giá vé và hồ sơ người ăn, rồi trả lời ba câu:

1. **Vé này có đáng với tôi không?**
2. **Nên ăn gì, mấy phần?** Theo ba chế độ Max Value, Balanced, Personalized.
3. **Vì sao, chắc đến đâu, và cần hỏi nhà hàng điều gì?**

Sản phẩm dùng được cho nhiều nhà hàng, không gắn với một thương hiệu.

## Ưu tiên

Danh sách không xếp hạng.

| Ưu tiên | Nghĩa là |
| :--- | :--- |
| Real user value | Mỗi tính năng giúp người dùng quyết định tốt hơn |
| Accuracy | Con số có nguồn; thiếu dữ liệu thì nói thiếu |
| Explainability | Người dùng hiểu vì sao có kết luận |
| Excellent UX/UI | Hướng tới giao diện hoàn chỉnh, dễ dùng |
| Maintainability, scalability | Thêm nhà hàng, nguồn dữ liệu, tính năng mà không viết lại lõi |
| Privacy | Thu thập ít nhất có thể, nhất là thông tin dị ứng |
| Production readiness | Chạy ổn định, có test, có phương án khi AI hoặc website lỗi |
| Zero additional cost | **Hard constraint:** không phát sinh chi phí ngoài các subscription hiện có (D-04) |

## Phạm vi

Phạm vi hiện hành nằm ở [Product Scope](planning/12_PRODUCT_SCOPE.md). Quyết định và mục đang chờ nằm ở [DECISIONS.md](../DECISIONS.md).

**Ngoài phạm vi:** paid API hoặc cloud trả phí; tư vấn y tế hoặc dinh dưỡng chuyên môn; khẳng định món nào an toàn cho người dị ứng.

## Nguyên tắc dữ liệu

- Mỗi giá trị ước tính có **nguồn**, **giả định** và **mức độ tin cậy** (D-05).
- Thước đo là giá trị nguyên liệu tham chiếu, có khoảng bất định (D-15). Kết luận không đánh giá chất lượng, phục vụ hay trải nghiệm.
- Phân biệt dữ liệu người dùng nhập, dữ liệu từ website và dữ liệu AI suy đoán.
- Chức năng lõi vẫn dùng được khi AI hoặc website không khả dụng.

## Tiêu chí thành công (proposed)

Do AI đề xuất, **chưa được PO duyệt**.

- Người dùng đi trọn luồng: nhập menu → chọn hồ sơ → nhận kết luận kèm lý do.
- Kết luận kiểm chứng được bằng test và dữ liệu có nguồn.
- Các tính năng D-30 đến D-35 đạt acceptance criteria đã được PO duyệt.

Chỉ số định lượng, ví dụ số người dùng hay độ chính xác, chưa được PO chốt.
