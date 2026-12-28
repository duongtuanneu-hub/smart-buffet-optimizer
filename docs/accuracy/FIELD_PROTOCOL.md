# Đo thực địa

Mục đích: trả lời phần 5 của [báo cáo](ACCURACY_REPORT.md), là phần chưa đo được. Không tốn thêm tiền ngoài những bữa bạn vốn đã định đi ăn. Chỉ cần một cân bếp 1 g và điện thoại.

## Trước bữa ăn

1. Nhập thực đơn và hồ sơ vào app. Ghi lại kết luận, giá trị ước tính và khoảng của nó. **Làm trước khi ăn và không sửa sau đó.**
2. Tự đoán: "vé này đáng hay không đáng với mình?". Ghi trước khi xem kết luận của app.

## Tại quán

Xin phép quán trước khi cân. Quán không đồng ý thì chỉ ghi số phần.

| Cột | Ghi gì |
| :--- | :--- |
| `meal_id` | Mã bữa, ví dụ `B01`. Không ghi tên người ăn |
| `restaurant`, `city`, `date` | Quán, thành phố, ngày |
| `dish` | Tên món trên thực đơn |
| `form` | Sống, ướp đá, hấp sẵn, không rõ |
| `served_g` | Khối lượng một phần khi bưng ra, đã trừ đĩa |
| `waste_g` | Vỏ, xương, phần bỏ lại của phần đó |
| `portions` | Số phần thật sự ăn |

Mỗi món cân ít nhất ba phần khác nhau. Cân món ảnh hưởng nhiều nhất trước: tôm sú, mực, ghẹ, ba chỉ bò, cá hồi.

## Sau bữa ăn

3. Trong vòng một giờ, trước khi mở lại app: chấm "đáng tiền" từ 1 đến 5 và viết một câu lý do.
4. Tra giá đúng dạng hàng đó ở ba nơi bán, theo quy tắc trong [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## Tính gì từ dữ liệu này

| Chỉ số | Tính được khi có |
| :--- | :--- |
| Sai số khối lượng một phần | 3 phần cân cho mỗi món, từ 2 quán |
| Sai số tỷ lệ ăn được | 3 lần cân trước và sau, cùng dạng hàng |
| Khoảng dự báo có chứa giá trị thật không | 10 bữa |
| Kết luận của app có khớp cảm nhận không | 20 bữa, ít nhất 3 người và 5 quán |

Dưới các mức đó thì ghi NOT MEASURABLE. Với 20 bữa, tỷ lệ khớp vẫn dao động khoảng ±20 điểm phần trăm, nên luôn báo kèm số bữa. Các mức này là đề xuất của AI, chờ PO duyệt.

Giữ riêng một nửa số bữa để kiểm: đã dùng một bữa để chỉnh tham số thì không dùng lại nó để chấm điểm.

## Riêng tư

Không ghi tên, dị ứng hay thông tin sức khỏe của người ăn vào file đưa lên repo. Không đăng ảnh có mặt người.
