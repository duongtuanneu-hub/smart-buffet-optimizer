# Men Ngọc: design brief

Concept A của Phase 2B. Prototype để PO xem và chọn, không chốt gì cho production.

## Ý tưởng

Một bàn ăn nhìn từ trên xuống. Gốm men ngọc Việt làm nền cho món ăn, và món ăn là thứ người dùng nhìn, chạm, so sánh. Mỗi màn hình là một trang đôi của cuốn thực đơn. Kết quả là "Thực đơn viết riêng cho bạn", mở đầu bằng câu kết luận.

## Token

| Vai trò | Ban ngày | Buổi tối |
| :--- | :--- | :--- |
| Nền, giấy | `#F6F2E7`, `#FCFAF3` | `#151D19`, `#1E2A24` |
| Chữ chính, phụ | `#1B2A25`, `#4F5F57` | `#F0E8D5`, `#B3BDB0` |
| Ngọc (hành động, giá trị) | `#17594A` | `#8FCDB5` |
| Đất nung (dị ứng, lỗi, thiếu) | `#8C3B1F` | `#F0A283` |
| Vàng trầm, chỉ ở đĩa hoặc dòng đang chọn | `#C9A45A` | `#DDB66C` |
| Mặt bàn | vải ngọc `#14473B` | gỗ óc chó `#2A1D15`, đèn ấm |

- Chữ: Palatino cho tiêu đề, tên món và giá; Avenir Next cho nội dung và điều khiển. Tiêu đề line-height từ 1.12.
- Dark là phòng ăn buổi tối: bàn đổi từ vải sang gỗ, men trầm hơn, có vùng đèn. Không phải đảo màu.

## Layout và điều hướng

- Masthead mảnh và nút "Mục lục" mở lớp phủ toàn màn hình; mỗi dòng cho biết trạng thái hiện tại. Cuối trang có "Trang trước" và "Trang kế".
- Tỉ lệ cột đổi theo trang: 6:7 ở thực đơn, 8:4 ở hồ sơ, 7:5 ở kết quả, 5:8 ở hai trang so sánh.
- Đĩa lớn được cắt mép khung. Không dùng lưới card đồng dạng.

## Tương tác đặc trưng

- Hero: chạm một đĩa để đọc giá trị tham chiếu trên thẻ bàn.
- Kết quả: số đĩa chồng bằng đúng số phần được xếp.
- Thử thay đổi: đĩa hiện ra hoặc rút đi khi kéo; hai chiều dùng cùng một chuyển động.
- Thanh khoảng: vạch từ thận trọng tới lạc quan, vòng tròn là cơ sở, vạch đứng là giá vé.

## Hình món

`art.js` vẽ 29 hình (gồm một đĩa trống) và 3 kiểu đĩa bằng SVG, đặt một lần trong `<defs>` rồi dùng lại bằng `<use>`. Rạn men, vành men nâu và bóng đều là vector. Không dùng ảnh hay asset ngoài. Hàu mỡ hành không vẽ lạc, vì dữ liệu chưa xác minh đậu phộng.

## Motion

Cross-fade và dịch chuyển nhẹ, 400 đến 1.100 ms. Chỉ hero có một nhịp đặt đĩa khi mở trang. `prefers-reduced-motion` tắt toàn bộ, màn hình tính toán hiện kết quả ngay và không tự chuyển trang.

## Điều tránh

Vẻ website nhà hàng, nhiều vàng, dấu tích hay xanh lá ở phần dị ứng, thưởng khi tăng sức ăn, thanh tiến độ tới hòa vốn, nhãn viết hoa giãn chữ.

## Khác hai concept kia

B là không gian làm việc quanh một biểu đồ, C là một chiếc cân cố định. A không có vật cố định hay thanh điều hướng thường trực: người dùng lật trang, món ăn mang thông tin.

## Contrast đã tính từ token (ban ngày | buổi tối)

Chữ chính/nền 13.4 | 14.1. Chữ phụ/nền 6.0 | 8.9. Chữ phụ/nền phụ 5.5 | 6.6. Ngọc/nền 7.3 | 9.5. Chữ trên nút 7.7 | 9.3. Đất nung/nền 6.8 | 8.3. Viền điều khiển/nền 3.5 | 5.0. Chữ trên bàn 9.3 | 13.7. Chữ phụ trên vùng sáng của bàn 5.4 | 6.9.

Chưa kiểm chứng: chưa render hay chạy JavaScript trong môi trường này. Cần mở bằng trình duyệt và chạy `qa/selftest.html`.
