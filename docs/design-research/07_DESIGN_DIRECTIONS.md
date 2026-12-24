# 07 – Ba hướng thiết kế và công cụ cho từng màn hình

Ngày 2026-12-24. **Đề xuất của AI, PO chưa chọn** (P-37). Đây là mô tả trên giấy, chưa có mockup hay prototype.

## 1. Kết luận

- Ba hướng: **Men Ngọc** (premium culinary), **Đường Hoà Vốn** (data-driven), **Cân Đồng Hồ** (hướng sáng tạo).
- Đề xuất **Cân Đồng Hồ**. Cân đo gram, và sản phẩm cũng hỏi đúng câu đó: ăn bao nhiêu gram thì hoà vốn. Hình ảnh nhận diện vì vậy cũng là thông tin.
- Phương án dự phòng là **Đường Hoà Vốn**: ít rủi ro nhất khi thực hiện.
- Nên dựng cùng một màn hình kết quả theo hai hướng rồi mới chốt.

## 2. Quy tắc chung cho cả ba hướng

- **Câu trả lời đứng đầu, đủ năm mức:** Đáng, Nghiêng về đáng, Nghiêng về không đáng, Không đáng, Chưa đủ dữ liệu (D-19, tiêu chí chờ P-17). "Sát ngưỡng" chỉ là nhãn phụ. Biểu đồ đứng sau.
- **Kết luận luôn lấy từ server.** Điểm hoà vốn chỉ thuộc kịch bản cơ sở, nên qua điểm đó chưa có nghĩa là "Đáng".
- **Không báo bằng màu đơn thuần.** Mỗi mức kết luận có chữ và icon.
- **Màu kết luận tách khỏi màu dị ứng.** Không dùng xanh lá hay dấu tích ở phần dị ứng, vì dễ bị hiểu là "an toàn" (D-16).
- **Luôn hiện khoảng thận trọng – cơ sở – lạc quan**, làm tròn tới nghìn đồng, không gọi là xác suất.
- **Không khuyến khích ăn quá sức.** Slider sức ăn hỏi "Bạn thường ăn được bao nhiêu?", không phải "Cần ăn bao nhiêu để lời". Khi **kết luận từ server** là "Nghiêng về không đáng" hoặc "Không đáng", gợi ý cân nhắc hạng vé khác hoặc không mua, không phải ăn thêm. Không tự suy gợi ý từ điểm hoà vốn. Kéo slider lên cao không được thưởng bằng màu hay chuyển động.
- **Slider sức ăn luôn là control ngang tiêu chuẩn**, có nút trừ, nút cộng và ô nhập số. Hình minh hoạ chỉ phản ánh giá trị, không phải nơi duy nhất để thao tác.
- Mobile thiết kế trước ở 360–430 px. Ảnh món ăn luôn ghi "Ảnh minh họa".
- Tránh dấu hiệu giao diện AI: nền kem với serif và cam đất, nền đen với một màu chói, card giống hệt nhau, gradient trang trí, nhãn viết hoa giãn cách.

Mọi font dưới đây có subset tiếng Việt và license OFL ([06](06_SECURITY_LICENSE_AUDIT.md), mục 2.2).

## 3. Concept 1: Men Ngọc (Premium Culinary)

**Ý tưởng:** màu men ngọc của gốm Việt, bàn ăn yên tĩnh, ảnh món ăn là nhân vật chính.

| Vai trò | Light | Dark |
| :--- | :--- | :--- |
| Nền | `#EDF3EE` | `#14211D` |
| Bề mặt | `#FFFFFF` | `#1D2E28` |
| Chữ chính, chữ phụ | `#1E2B27`, `#50625B` | `#E4EEE8`, `#A3B8AE` |
| Chính (men ngọc đậm) | `#1C5A4B` | `#8CCDB6` |
| Nhấn (gạch cua) | `#A8431A` | `#F0935F` |
| Viền control | `#6F857C` | `#6E8A7E` |

| Khía cạnh | Mô tả |
| :--- | :--- |
| Typography | Newsreader cho tiêu đề, Geist cho nội dung và số |
| Layout | Một cột, căn trái, nhiều khoảng trống. Desktop: ảnh bên trái, kết luận bên phải |
| Navigation | Bốn bước trên cùng: Menu, Hồ sơ, Kết quả, So sánh |
| Food imagery | Nhiều nhất trong ba hướng: ảnh lớn theo nhóm món, cùng ánh sáng và góc chụp |
| Interaction | Chạm nhóm món để mở danh sách; bottom sheet cho chi tiết |
| Animation | Chuyển ảnh bằng cross-fade ngắn; không parallax |
| Light và dark | Light là chính. Dark giống phòng ăn buổi tối |
| Ưu điểm | Gợi cảm giác ngon miệng, dễ hiểu là sản phẩm ăn uống |
| Nhược điểm | Phụ thuộc ảnh đẹp và đồng bộ, khó với nguồn miễn phí. Ảnh nặng. Dễ bị nhầm là website nhà hàng. Màu chính là xanh nên phải dùng cẩn thận ở phần dị ứng |
| Mức phù hợp | **Trung bình khá.** Hợp landing page hơn màn hình phân tích |

## 4. Concept 2: Đường Hoà Vốn (Modern Data-driven)

**Ý tưởng:** đường cong giá trị và đường giá vé là xương sống của giao diện. Hai màu có nghĩa cố định: xanh là giá trị nhận được, đỏ mận là tiền vé.

| Vai trò | Light | Dark |
| :--- | :--- | :--- |
| Nền | `#F5F7FA` | `#101828` |
| Bề mặt | `#FFFFFF` | `#1A2438` |
| Chữ chính, chữ phụ | `#17223B`, `#55617A` | `#E6EBF5`, `#A0ADC4` |
| Giá trị nhận được | `#1F56C4` | `#86ABFF` |
| Tiền vé | `#B23A48` | `#FF8E98` |
| Cần kiểm tra | `#8A5A00` | `#F2BE5C` |
| Viền control | `#75819A` | `#6B7A96` |

| Khía cạnh | Mô tả |
| :--- | :--- |
| Typography | Một font Hanken Grotesk, phân cấp bằng cỡ và độ đậm, số đều cột |
| Layout | Mobile: kết luận, biểu đồ, slider sức ăn trong một màn hình. Desktop: biểu đồ rộng, bảng điều khiển cố định bên phải |
| Navigation | Tab dưới trên mobile, thanh bên trên desktop |
| Food imagery | Rất ít, chỉ icon và ảnh nhỏ trong catalog |
| Interaction | Kéo slider thì vạch trên đường cong chạy theo; chạm vào đường để đọc số |
| Animation | Chỉ khi dữ liệu đổi: đường cũ mờ đi, đường mới đậm lên |
| Light và dark | Hai theme ngang nhau |
| Ưu điểm | Rõ ràng, nhẹ, ít phụ thuộc asset, dễ bảo trì, dễ kiểm tra contrast |
| Nhược điểm | Dễ giống dashboard SaaS hoặc app tài chính; ít gợi món ăn; người ngại biểu đồ khó vào |
| Mức phù hợp | **Cao** về chức năng, **trung bình** về bản sắc |

## 5. Concept 3: Cân Đồng Hồ (đề xuất)

**Ý tưởng:** chiếc cân lò xo mặt tròn quen thuộc ở chợ Việt Nam. Kim cân chỉ số gram bạn ăn được, vạch vàng trên mặt cân là điểm hoà vốn. Kim qua vạch nghĩa là hoà vốn **ở kịch bản cơ sở**, chưa phải kết luận cuối cùng.

| Vai trò | Light | Dark |
| :--- | :--- | :--- |
| Nền | `#E3EFF1` | `#0C2229` |
| Mặt cân, bề mặt | `#FFFFFF` | `#14323B` |
| Chữ chính, chữ phụ | `#102F38`, `#456068` | `#E2F0F2`, `#9DB9C0` |
| Chính (men xanh vỏ cân) | `#0B6478` | `#6CC7DA` |
| Kim cân | `#C0271D` | `#FF8274` |
| Thẻ giá, vạch hoà vốn | `#F4C430`, chữ `#102F38` | `#F4C430`, chữ `#0C2229` |
| Viền control | `#5E7F88` | `#5F8791` |

| Khía cạnh | Mô tả |
| :--- | :--- |
| Typography | Bricolage Grotesque cho kết luận và số lớn, Onest cho nội dung, số đều cột |
| Layout | Mobile: mặt cân ở trên, kết luận ngay dưới, slider sức ăn trong tầm ngón cái. Desktop: cân cố định bên trái, phần giải thích cuộn bên phải |
| Navigation | Bốn bước khi nhập liệu; sau khi có kết quả, các mục nằm trên một trang có mục lục ngắn |
| Food imagery | Vừa phải: ảnh tách nền theo nhóm món, đặt như trên đĩa cân |
| Interaction | Kéo slider sức ăn thì kim quay. So hai hạng vé bằng hai mặt cân nhỏ cùng thang đo |
| Animation | Kim bám theo tay, dừng gọn, không rung nhiều. Vạch hoà vốn không đổi màu hay chuyển động; chỉ dòng chữ trung tính bên dưới đổi, giống nhau ở cả hai chiều kéo |
| Light và dark | Light là men sáng. Dark là men xanh sẫm, mặt cân không phát sáng |
| Ưu điểm | Khác biệt, gần gũi với người Việt, giải thích hoà vốn mà không cần đọc biểu đồ. Vẽ bằng SVG nên không cần asset trả phí |
| Nhược điểm | Mặt tròn tốn chỗ và kém biểu đồ khi so chính xác. Dễ thành đồ trang trí nếu lạm dụng. Cần thử với người dùng trẻ. Phải tự vẽ, không mô phỏng một nhãn hiệu cân cụ thể |
| Mức phù hợp | **Cao**, nếu mặt cân chỉ giữ một việc: gram ăn được so với gram hoà vốn |

```text
+--------------------------------+
|   mặt cân: kim 450 g           |
|   vạch vàng: hoà vốn 360 g     |
+--------------------------------+
| Nghiêng về đáng                |
| Nguyên liệu khoảng 793.000đ,   |
| vé 675.000đ. Kịch bản thận     |
| trọng thì chưa đủ.             |
| Đã loại 2 món chưa xác minh    |
+--------------------------------+
| Sức ăn của bạn     [450] g     |
| (-)  ------o----------  (+)    |
+--------------------------------+
| Vì sao | Ăn gì | Cần hỏi gì    |
+--------------------------------+
```

Số tiền và gram trong hình lấy từ [dữ liệu demo](../sprint/data/demo_scenarios.json), chưa được PO duyệt (P-27); số món bị loại chỉ để minh hoạ.

**Quy tắc an toàn cho hướng này:**

- Không hoà vốn thì không vẽ vạch, ghi "Không hoà vốn trong khoảng đang xét".
- Chưa đủ dữ liệu thì ẩn kim, hiện câu cần hỏi nhà hàng.
- Khi kim qua vạch, chỉ ghi "Qua điểm hoà vốn ở kịch bản cơ sở"; không tự đổi kết luận.
- **Vạch hoà vốn không phải mục tiêu phải đạt.** Vạch đứng yên, không nhấp nháy, không có thanh tiến độ, điểm thưởng hay câu "còn X gram nữa là lời".
- Có món bị loại vì chưa xác minh thì luôn hiện số món và cách xác minh.
- Mặt cân chỉ dùng kịch bản cơ sở. Khoảng bất định hiện ngay dưới bằng thanh khoảng.
- Đường cong ở Concept 2 vẫn có trong phần "Vì sao".

## 6. So sánh

| Tiêu chí | Men Ngọc | Đường Hoà Vốn | Cân Đồng Hồ |
| :--- | :--- | :--- | :--- |
| Trả lời "có đáng không" nhanh | Trung bình | Cao | Cao |
| Khác biệt | Trung bình | Thấp | Cao |
| Phụ thuộc ảnh | Cao | Thấp | Trung bình |
| Khối lượng làm (ESTIMATED) | Cao, do ảnh | Thấp | Trung bình, do mặt cân SVG |
| Rủi ro hiệu năng mobile (ESTIMATED) | Cao | Thấp | Thấp |
| Rủi ro thẩm mỹ | Giống nhà hàng | Giống SaaS | Sa vào hoài cổ |

**Contrast (đã tính):** 44 cặp màu được tính theo công thức WCAG 2.x. Mọi cặp chữ đạt từ 5,04:1 trở lên; viền control đạt từ 3,51:1 trên nền chính. Trên mặt cân tối `#14323B`, viền `#5F8791` đạt 3,46:1. Phép tính chỉ gồm chữ, màu nhấn và viền trên nền chính, cùng vài cặp trên bề mặt. Các cặp khác, trong đó có vạch vàng trên mặt cân sáng, phải kiểm lại khi có component. Vàng `#F4C430` trên trắng chỉ đạt 1,64:1, nên vạch hoà vốn cần viền tối.

## 7. Công cụ theo màn hình

Đây là danh sách để nghiên cứu. **Không phải mọi màn hình đều đã nằm trong scope.** Cột "Scope" đối chiếu với [Product Scope](../planning/12_PRODUCT_SCOPE.md).

| Màn hình | Component và thư viện phù hợp | Lưu ý | Scope |
| :--- | :--- | :--- | :--- |
| 1. Landing page | HTML và CSS, ảnh nhỏ tự host | Cho thử mặt cân ngay với dữ liệu mẫu | Chưa chốt |
| 2. Restaurant discovery | Danh sách thẻ, ô tìm | MVP chỉ có nhà hàng người dùng nhập. Tìm kiếm quanh đây là scope mới | Chỉ phần chọn nhà hàng (D-21) |
| 3. Menu import | Tabs, Textarea, input file, thanh tiến trình | Hiện bước thật và số dòng, không bịa phần trăm | Có (D-21, D-31) |
| 4. Preview và sửa phân loại AI | Danh sách thẻ, Combobox, Toast có hoàn tác | Nhãn AI gợi ý khác nhãn đã xác nhận | Có (D-30, D-33) |
| 5. Food catalog | Danh sách thẻ, Toggle Group lọc nhóm | Ghi nguồn giá và ngày. Tìm được khi gõ không dấu | Một phần: menu từng nhà hàng |
| 6. Personalization | Slider sức ăn, Toggle Group ba chế độ | Mức mặc định là giả định (D-18). Slider sở thích chờ P-31 | Có (D-03, D-32) |
| 7. Dị ứng, chế độ ăn | Checkbox có chữ, Lucide nhóm "off" | "Chưa xác minh, đã loại". Không ghi "an toàn" | Dị ứng: có (D-16). Chế độ ăn: chưa chốt |
| 8. Optimization results | Mặt cân SVG, thanh khoảng HTML, danh sách món | Live region sau khi kết quả ổn định | Có |
| 9. What-if simulator | Slider sức ăn, Recharts tải lười | Đường cũ mờ, đường mới đậm. Mô phỏng thêm biến ngoài sức ăn và giá là scope mới | Slider sức ăn: có (D-32) |
| 9b. Độ nhạy giá (AI bổ sung vào danh sách) | Thước ngang SVG hoặc HTML, xem [04](04_DATA_VISUALIZATION.md), mục 3 | Hiện giá phải lệch bao nhiêu thì kết luận đổi | Có (D-21) |
| 10. So hai hạng vé | Hai thanh khoảng cùng thang đo | Hạng đắt hơn không mặc định tốt hơn (P-35) | Có (D-34) |
| 11. Câu hỏi cho nhà hàng | Danh sách ưu tiên, nút copy | Nói rõ câu trả lời làm đổi kết luận thế nào | Có (D-35) |
| 12. Mobile | Bottom sheet, thanh CTA cố định, safe area | Không đặt slider trong vùng vuốt đóng sheet | Định hướng D-38 |

Chi tiết: component ở [03](03_UI_COMPONENTS_AND_ANIMATION.md), biểu đồ ở [04](04_DATA_VISUALIZATION.md), mobile ở [05](05_MOBILE_ACCESSIBILITY_PWA.md).

## 8. Giới hạn và chưa kiểm chứng

- Chưa có mockup, chưa thử với người dùng, chưa thử trên điện thoại.
- Chưa xem font hiển thị dấu tiếng Việt chồng ở cỡ lớn.
- Mức phù hợp và bảng so sánh là phán đoán của AI.
