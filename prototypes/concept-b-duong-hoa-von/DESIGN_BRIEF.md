# Concept B: Đường Hòa Vốn

**Ý tưởng.** Biểu đồ giá trị theo sức ăn là xương sống của sản phẩm. Người dùng kéo thẳng vạch sức ăn và đường giá vé, câu trả lời bằng chữ đổi theo. Mọi màn hình khác giải thích biểu đồ đó.

## Token

| Vai trò | Light | Dark |
| :--- | :--- | :--- |
| Nền, bề mặt | `#F5F7FA`, `#FFFFFF` | `#101828`, `#1A2438` |
| Chữ chính, chữ phụ | `#17223B`, `#55617A` | `#E6EBF5`, `#A0ADC4` |
| Giá trị tham chiếu (chỉ nghĩa này) | `#1F56C4` | `#86ABFF` |
| Tiền vé (chỉ nghĩa này, và chữ lỗi form) | `#A12A4E` | `#FF8EA8` |
| Cần kiểm tra | `#8A5A00` | `#F2BE5C` |

Nút, trạng thái chọn và focus dùng màu mực, để xanh và đỏ mận không mất nghĩa. Font: Helvetica Neue, phân cấp bằng cỡ và độ đậm, `tabular-nums` ở bảng và trục.

## Layout

- Desktop: rail trái 212 px và thanh câu trả lời luôn hiện (kết luận, vé, sức ăn, nơi ăn).
- Mobile: thanh câu trả lời thu gọn, tab bar dưới gồm Vé, Thực đơn, Hồ sơ, Kết quả, Thêm.
- Nội dung là bảng, thước và trục số; không dùng dãy card hay stat tile.

## Tương tác đặc trưng

- Kéo vạch sức ăn và nhãn giá vé trên chart. Luôn có slider, nút trừ, nút cộng và ô số tương đương.
- Rê hoặc chạm để đọc số ở dòng cố định phía trên. Có bảng số thay thế.
- Dấu kết luận: ba cột là ba ước tính, vạch đứt là giá vé. Cột đặc là ước tính đạt giá vé.
- Bản đồ sức ăn × giá vé: ba đường cong cũng là ranh giới bốn mức kết luận, phân biệt bằng họa tiết và nhãn.
- Kết quả: rê một món thì đoạn tương ứng trên thanh đóng góp sáng lên.

## Motion

Đường cong chuyển 260 ms khi dữ liệu đổi. Khi kéo thì không animation. Màn tính toán vẽ từng đường, khoảng 2,4 giây. Reduced motion: hiện ngay, không tự chuyển trang.

## Điều tránh

Thưởng khi tăng sức ăn, thanh tiến độ tới hòa vốn, số thiếu đơn vị, nhiều chart cùng lúc, legend rời cho ba đường, vẽ đường hay hiện 0đ khi thiếu dữ liệu.

## Khác hai concept kia

A là trang thực đơn editorial với hình lớn; C là chiếc cân vật lý. B là một workspace phẳng, thao tác trực tiếp trên trục tọa độ, hình món chỉ là glyph nét nhỏ.

## Contrast (AI tính tay theo công thức WCAG, chưa đo trong trình duyệt)

| Cặp | Light | Dark |
| :--- | ---: | ---: |
| Chữ phụ trên nền, trên bề mặt | 5,8 (nền) | 6,9 (bề mặt) |
| Giá trị trên bề mặt | 6,6 | 6,9 |
| Tiền vé trên nền, trên bề mặt | 6,6 (nền) | 7,2 (bề mặt) |
| Chữ trên nhãn vé | 7,1 | 8,2 |
| Chữ trên đoạn xanh nhạt hơn | 4,7 | 6,2 |
| Viền control trên bề mặt | 3,9 | khoảng 4 |
