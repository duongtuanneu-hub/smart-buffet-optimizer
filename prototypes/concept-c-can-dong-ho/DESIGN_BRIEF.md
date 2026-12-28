# Concept C – Cân Đồng Hồ

**Ý tưởng:** câu hỏi thật của người mua vé buffet là câu hỏi về gram. Chiếc cân lò xo mặt tròn ở chợ trả lời đúng câu đó, nên hình nhận diện cũng chính là biểu đồ. Cân là một vật thể duy nhất, sống suốt phiên và đổi vai theo từng màn hình. Đây là cân tự vẽ, không mô phỏng nhãn hiệu nào.

## Token

| Vai trò | Sáng: sạp ban ngày | Tối: chợ khuya, mặt cân được rọi đèn |
| :--- | :--- | :--- |
| Bàn đặt cân | `#F2B3A2` bạt hồng | `#3D1C22` |
| Nền nội dung | `#E3EDF4` | `#0F1D29` |
| Men vỏ cân | `#17509A` | `#1F6CA6` |
| Mặt cân | `#FFFEF8` | `#FCE9B4` |
| Kim | `#C4231B` | `#C4231B` |
| Thẻ giá, hòa vốn | `#FFCF33` | `#F2BC3A` |
| Chữ | `#14243B` | `#F3EAD6` |

Vàng chỉ dùng cho giá vé và hòa vốn (cùng một ý: số tiền phải bù). Đỏ chủ yếu là kim; ngoại lệ là lỗi biểu mẫu và nút xóa.

**Chữ:** Avenir Next Condensed đậm cho tiêu đề và nút; DIN Condensed cho số trên cân, giá; Avenir Next cho nội dung.

## Bố cục

- Từ 1000px: thanh treo thẻ ở trên, cân đứng yên bên trái (36%, so sánh thì 44%), nội dung cuộn bên phải.
- 600–999px: cân nằm cạnh số đọc. Dưới 600px: cân ở trên.
- Dưới 1000px, cuộn qua thì chính chiếc cân đó thu nhỏ và ghim ở mép; nút chọn bước lớn mở bảng thẻ, kèm Trước/Sau.

## Vai của cân

Trang chủ: cân thử sức ăn, và đặt một món lên để xem kim lùi khi bỏ vỏ. Nhà hàng: treo thẻ giá. Thực đơn: đặt món lên đĩa, thang riêng 200 g vì một phần chỉ vài chục gram (mặt cân ghi rõ thang). Hồ sơ: chỉnh sức ăn. Tính toán: kim quét theo bước. Kết quả: kim ở sức ăn và vạch hòa vốn. Thử thay đổi: kim mờ (trước) và kim đỏ (sau). So sánh: hai mặt cân cùng thang 1.000 g.

## Tương tác và motion

- Kéo kim bằng chuột trên cả mặt cân; chạm thì chỉ cây kim nhận kéo, chỗ khác vẫn cuộn trang. Luôn có range gốc, nút trừ/cộng và ô số.
- Kim là lò xo hơi non cản, vượt nhẹ rồi đứng; đĩa cân lún theo kim. Quả cân trên thước đòn trượt có quán tính.
- Vạch hòa vốn không động khi kim qua. Reduced motion: kim nhảy thẳng, không hoạt cảnh.
- Thước đòn: ba quả cân khác hình (vuông, thang, vòng) là thận trọng, cơ sở, lạc quan; thẻ giá vé đứng phía trên.
- Chưa đủ dữ liệu: ẩn kim và phủ tấm che có chữ ở Kết quả, Thử thay đổi, So sánh. Ở Trang chủ và Hồ sơ vẫn hiện kim vì đó là sức ăn người dùng tự đặt, nhưng không ghim vạch hòa vốn.

## Điều tránh

Kem và cam đất, hoài cổ nâu, thanh tiến độ tới hòa vốn, đổi màu khi kim qua vạch, thưởng khi tăng gram, xanh lá hay dấu tích cho dị ứng.

## Khác hai concept kia

A là trang thực đơn với hình lớn. B là workspace có rail và biểu đồ đường. C là một vật thể cơ học bền vững; nội dung xoay quanh nó, không có rail, không có biểu đồ đường.

## Contrast (tính tay theo công thức WCAG, chưa đo trong trình duyệt)

| Cặp | Tỷ lệ |
| :--- | :--- |
| Sáng: chữ trên bàn cân | 8,7 |
| Sáng: chữ phụ trên nền | 6,3 |
| Sáng: chữ trắng trên men | 7,9 |
| Chữ mực trên thẻ vàng (sáng) | 10,5 |
| Tối: chữ trên bàn cân | 12,6 |
| Tối: chữ phụ trên khay | 7,0 |
| Tối: chữ trên nút xanh nhạt | 9,5 |
| Tối: chữ trắng trên men | 5,6 |
