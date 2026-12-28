# Đo thực địa

Mục đích: trả lời phần 5 của [báo cáo](ACCURACY_REPORT.md), là phần chưa đo được. Không tốn thêm tiền ngoài những bữa bạn vốn đã định đi ăn. Chỉ cần một cân bếp 1 g và điện thoại.

## Trước bữa ăn

1. Tự đoán: "vé này đáng hay không đáng với mình?". **Ghi trước khi mở app.**
2. Nhập thực đơn và hồ sơ vào app. Ghi giá phải trả, kết luận, giá trị ước tính và khoảng của nó. **Làm trước khi ăn và không sửa sau đó.** Tốt nhất là nhờ người khác làm bước này và giữ kín kết luận tới sau bước 3; nếu không, ghi `da_xem_ket_luan = co`, vì đã biết kết luận thì điểm chấm dễ nghiêng theo.
   Ghi cả những bữa app nói không đáng mà bạn vẫn đi. Không ghi thì dữ liệu chỉ còn các vé trông có vẻ đáng.

## Tại quán

Xin phép quán trước khi cân. Quán không đồng ý thì chỉ ghi số phần.

| Cột | Ghi gì |
| :--- | :--- |
| `meal_id` | Mã bữa, ví dụ `B01`. Không ghi tên người ăn |
| `restaurant`, `city`, `date` | Quán, thành phố, ngày |
| `dish` | Tên món trên thực đơn |
| `form` | Sống, ướp đá, hấp sẵn, không rõ |
| `served_g` | Khối lượng một phần khi bưng ra, đã trừ đĩa. App dùng khối lượng **khi mua**, nên món đã nấu chỉ so được sau khi quy đổi hao hụt; hàng sống hoặc món tự nướng thì cân trước khi nấu |
| `raw` | `co` nếu cân trước khi nấu |
| `waste_g` | Vỏ, xương, phần bỏ lại của phần đó |
| `portions` | Số phần thật sự ăn |

Mỗi bữa chỉ cân một hoặc hai món, mỗi món ba phần khác nhau. Cân món ảnh hưởng nhiều nhất trước: tôm sú, mực, ghẹ, ba chỉ bò, cá hồi.

## Sau bữa ăn

3. Trong vòng một giờ, trước khi mở lại app: chấm "đáng tiền" từ 1 đến 5 và viết một câu lý do.
4. Tra giá đúng dạng hàng đó ở ba nơi bán, theo quy tắc trong [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## Tính gì từ dữ liệu này

| Chỉ số | Tính được khi có |
| :--- | :--- |
| Sai số khối lượng một phần ở một quán | 3 phần cân cho mỗi món. Muốn nói về nhiều quán thì cần từ 5 quán |
| Sai số tỷ lệ ăn được | 3 lần cân trước và sau, cùng dạng hàng |
| Khoảng dự báo có chứa giá trị thật không | 10 bữa |
| Kết luận của app có khớp cảm nhận không | 20 bữa **dành riêng để kiểm**, ít nhất 3 người và 5 quán |

Dưới các mức đó thì ghi NOT MEASURABLE. Với 20 bữa, tỷ lệ khớp dao động khoảng ±20 đến ±22 điểm phần trăm, và rộng hơn khi cùng người hay cùng quán lặp lại, nên luôn báo kèm số bữa. Điểm 4 và 5 tính là "đáng", 1 và 2 là "không đáng", 3 để riêng. So thêm với cách đoán "lúc nào cũng đáng": app không hơn cách đó thì chưa có ích. Các mức này là đề xuất của AI, chờ PO duyệt.

Bữa dùng để chỉnh tham số phải nằm ngoài 20 bữa kiểm: đã dùng một bữa để chỉnh tham số thì không dùng lại nó để chấm điểm.

## Riêng tư

Không ghi tên, dị ứng hay thông tin sức khỏe của người ăn vào file đưa lên repo. Không đăng ảnh có mặt người.
