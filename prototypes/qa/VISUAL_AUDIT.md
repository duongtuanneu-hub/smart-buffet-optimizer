# Đánh giá thị giác, Phase 2B

Ngày 2026-12-24. Dành cho Product Owner khi so sánh các concept. **Đây là đánh giá của AI, không phải user testing và không thay việc duyệt của PO.** Tài liệu này không chọn concept thắng.

## Lượt chấm mới nhất: Concept D trước và sau khi đổi hệ thống ảnh

- Ảnh: lần chạy `20261225-095911`, commit `06d7d656`, so với bản trước đó. Hai reviewer AI chấm mù, không biết bản nào mới. Hai reviewer QA khác mở đủ 180 ảnh của Concept D. **Review của AI, không thay duyệt của PO.** Chưa gồm thay đổi D-46.
- Điểm Creative Director / Product Designer: bản trước 73 / 74, bản này **78 / 79**. Hiểu trong 5 giây: từ 7,5 / 7 lên 8 / 7,5. Thể hiện món ăn giữ 6 / 7. **Mục tiêu 90 của D-42 chưa đạt.** Không so ngang với điểm 81 / 79 bên dưới vì khác người chấm và khác cách chấm.
- Ảnh món: 6 đúng món, 11 gần đúng, 7 chưa đúng (cua, hàu, ốc hương, rau củ, cánh gà, nấm, kem), 4 món chưa có ảnh. Giấy phép của 24/24 ảnh cho dùng thương mại; ảnh cải thảo ghi phiên bản giấy phép khác nhau giữa Commons (3.0) và Flickr (2.0), cần xác minh lại.
- Không reviewer QA nào thấy lỗi hiển thị mức High. Vấn đề lớn nhất là màn hình kết luận "đáng" theo cách ăn giá trị cao nhất nhưng ăn cân bằng lại kém giá vé. PO xử lý bằng D-46.

## Lượt chấm 2026-12-24: màn Kết quả, có bản D thiết kế lại

- Ảnh: lần chạy `20261224-222540`, mã sau `c43f2b4` lúc 22:22 ngày 2026-12-24. Lần chạy này dừng giữa chừng vì máy ngủ (xem [TEST_RESULTS](TEST_RESULTS.md)), nhưng ảnh đã chụp vẫn dùng được để nhìn.
- Hai subagent độc lập mở ảnh gốc, không đọc tài liệu hay điểm cũ: Creative Director 49 ảnh, Product Designer kiêm UX 47 ảnh. **Review của AI, không thay user testing hay duyệt của PO.**
- **Mục tiêu 90/100 của D-42 chưa đạt.** Các lỗi nêu bên dưới đã sửa sau khi chấm, nên bản hiện tại **chưa được chấm lại**. Bản đã sửa đạt mọi phép thử tự động ở lần chạy `20261225-074346`, nhưng máy không chấm thẩm mỹ.

Mỗi ô: Creative Director / Product Designer.

| Tiêu chí | Tối đa | Men Ngọc | Đường Hòa Vốn | Cân Đồng Hồ | Concept D |
| :--- | ---: | :---: | :---: | :---: | :---: |
| Nhận diện | 15 | 11 / 12 | 9 / 8 | 13 / 13 | 12 / 12 |
| Typography | 10 | 8 / 8 | 7 / 7 | 7 / 7 | 8 / 8 |
| Màu và contrast | 10 | 8 / 8 | 8 / 8 | 7 / 7 | 9 / 8 |
| Bố cục, khoảng cách | 10 | 7 / 7 | 7 / 7 | 7 / 6 | 7 / 7 |
| Thứ bậc thông tin | 10 | 7 / 6 | 8 / 7 | 6 / 6 | 9 / 9 |
| Mobile | 10 | 6 / 7 | 8 / 8 | 7 / 6 | 8 / 8 |
| Biểu đồ, số liệu | 10 | 6 / 7 | 9 / 8 | 8 / 7 | 8 / 8 |
| Thể hiện món ăn | 10 | 6 / 8 | 2 / 2 | 6 / 6 | 8 / 7 |
| Độc đáo | 5 | 4 / 4 | 2 / 3 | 5 / 5 | 4 / 4 |
| Rõ sản phẩm | 5 | 3 / 3 | 4 / 4 | 3 / 3 | 4 / 4 |
| Nhất quán | 5 | 4 / 4 | 4 / 4 | 4 / 4 | 4 / 4 |
| **Tổng** | **100** | **70 / 74** | **68 / 66** | **73 / 70** | **81 / 79** |

Hiểu trong 5 giây ở màn hình đầu 375px, trên 10: A 4, B 5, C 4, D 7. D còn thiếu câu "khi nào kết luận đổi" ở màn hình đầu.

**Về điểm 92,5 từng ghi ở đây.** Agent sửa giao diện tự chấm bản của chính mình, không có người chấm độc lập. Lượt chấm đó cũng bỏ sót năm lỗi mà cả hai reviewer trên cùng thấy. Điểm này không được dùng.

| Lỗi trong ảnh | Ảnh | Cách sửa (chưa xem lại bằng mắt) |
| :--- | :--- | :--- |
| "Đáng", +373.000đ đứng cạnh "Kết quả sát nút" | `d-trang-thai-4-375-light` | Nói rõ mức nào sát giá vé: "mức thấp chỉ hơn giá vé 6.000đ" |
| Tên món canh trái, giá canh giữa | `d-results-1440-light-p3` | Canh giữa cả ba dòng |
| Số trên trục biểu đồ mất chữ số đầu | `d-mo-het-375-light-p7` | Nới lề trái |
| Dòng vé dính sát tiêu đề | `d-results-375-light` | Thêm khoảng cách |
| "Bữa gợi ý" trong khi chữ bên dưới nói không phải thực đơn nên ăn | `d-results-375-light-p3` | Khi xem mức cao nhất, đổi tên thành "Món tạo nên giá trị" |
| Hai đĩa nhỏ chạm nhau và tràn lề, nhãn cân dính bóng đĩa | `d-results-1440-light` | Xếp lại trong lưới, hạ cán cân |
| Chân hộp thoại cắt chữ, bóng đổ lệch mép | `d-hop-thoai-setup-768-light` | Chạy hết bề ngang, bỏ bóng |
| Tên file nội bộ `food_reference.csv` hiện cho người dùng | `d-mo-het-375-light-p9` | "Bảng giá tham chiếu", áp dụng cho cả bốn concept |
| Lời dặn về mốc giá vé hiện cả khi không có mốc | `d-trang-thai-7-768-light` | Ẩn cùng với mốc |

**Còn lại, chưa sửa:** ảnh món lấy từ nhiều tác giả nên ánh sáng và góc chụp không đều; ảnh ốc không thấy sốt trứng muối; nền kem, chữ serif và màu xanh là tổ hợp quen mắt. Hai reviewer đều coi ảnh đồng bộ là khoảng cách lớn nhất tới mức 85–90. Việc này phụ thuộc P-39.

## Lượt chấm trước đó: màn Kết quả của A, B, C, D trên ảnh thật (`c43f2b4`)

- Ảnh: lần chạy `20261224-205430`, commit `c43f2b4ca90fe38c052f2e9c2988d35c2178fe21`, 423 ảnh. Ảnh không được commit.
- Năm subagent độc lập xem trực tiếp ảnh: Creative Director, Senior Product Designer, UX Researcher, Customer Growth, QA Engineer. Hai người đầu chấm theo cùng bộ 11 tiêu chí, chỉ so **màn Kết quả** vì D mới có một màn. Không thay user testing.
- **Đây là điểm của bản D cũ**, trước khi thiết kế lại.

Mỗi ô: Creative Director / Product Designer.

| Tiêu chí | Tối đa | Men Ngọc | Đường Hòa Vốn | Cân Đồng Hồ | Concept D |
| :--- | ---: | :---: | :---: | :---: | :---: |
| Nhận diện | 15 | 11 / 12 | 7 / 9 | 12 / 11 | 12 / 13 |
| Typography | 10 | 8 / 8 | 6 / 7 | 7 / 6 | 8 / 7 |
| Màu và contrast | 10 | 8 / 8 | 7 / 8 | 7 / 7 | 8 / 8 |
| Bố cục, khoảng cách | 10 | 7 / 7 | 7 / 7 | 7 / 6 | 7 / 7 |
| Thứ bậc thông tin | 10 | 8 / 7 | 7 / 7 | 7 / 6 | 8 / 8 |
| Mobile | 10 | 7 / 7 | 7 / 7 | 6 / 6 | 6 / 7 |
| Biểu đồ, số liệu | 10 | 6 / 7 | 8 / 9 | 8 / 7 | 7 / 6 |
| Thể hiện món ăn | 10 | 6 / 7 | 1 / 1 | 5 / 4 | 7 / 8 |
| Độc đáo | 5 | 3 / 4 | 2 / 3 | 4 / 5 | 3 / 4 |
| Rõ sản phẩm | 5 | 4 / 4 | 4 / 4 | 4 / 3 | 4 / 4 |
| Nhất quán | 5 | 4 / 4 | 4 / 4 | 4 / 4 | 4 / 4 |
| **Tổng** | **100** | **72 / 75** | **60 / 66** | **71 / 65** | **74 / 76** |

Hai thang riêng: UX Researcher chấm khả năng hiểu trong 5 giây trên 10 (A 6,5; B 6; C 5,5; D 7,5). Customer Growth chấm trên 50 (A 33; B 32; C 36,5; D 38). Chênh vài điểm giữa A, C và D nằm trong độ lệch giữa hai người chấm, nên không đủ để xếp hạng.

**Vì sao, theo ảnh.** A: giọng chữ và đĩa men tốt, biểu đồ yếu (`a-results-1440-light`). B: biểu đồ rõ nhất, gần như không có món ăn (`b-results-1440-light`). C: chiếc cân dễ nhớ nhưng chiếm màn hình mobile (`c-results-375-light`). D: kết luận và chênh lệch đọc ngay (`d-results-1440-light`), nhưng món ăn vẫn lộ là đồ họa, cán cân khó hiểu, mobile đẩy cán cân và nút hành động xuống sau hai màn hình (`d-results-375-light`, `-p2`).

### Đã sửa ở Concept D sau lượt chấm này

Đã chạy PASS ở lần `20261224-220740`, trước lượt sửa mới nhất.

| Finding từ ảnh | Cách sửa |
| :--- | :--- |
| Món ăn lộ là đồ họa máy tính | 24 ảnh chụp thật có giấy phép, cắt tròn trong một vành mảnh. Bốn món chưa có ảnh đúng món và đủ quyền thì hiện đĩa trống |
| Chữ chỉ đẹp trên máy Apple | Nhúng Newsreader và Be Vietnam Pro, giấy phép SIL OFL 1.1 |
| Phần đầu không nói kết luận dựa vào cách chọn món | "Xét riêng giá trị món, vé này hơn giá nếu bạn ưu tiên món giá trị nhất. Ăn cân bằng thì kém giá vé 40.000đ" |
| Mobile: giá vé, cán cân và nút hành động nằm quá thấp | Giá vé và giá trị món nằm cạnh số chênh lệch; ngay sau đó là "Nên làm gì tiếp", rồi cán cân, rồi giải thích |
| Cán cân khó hiểu, nghiêng quá nhẹ, chữ nhỏ | Nhãn "Giá vé nặng hơn", "Giá trị món nặng hơn"; nghiêng rõ hơn; số chính 22px; ẩn hẳn khi không có số |
| Lựa chọn dị ứng bị cắt chữ | Thay ô chọn bằng danh sách nút, chữ tự xuống dòng. Lời nhắc dị ứng lên màn hình đầu |
| Câu trả lời chọn sẵn như thể đã hỏi nhà hàng | Thêm "Chưa biết, đang tạm tính..."; điều đã biết thì không hỏi lại |
| Mốc hòa vốn trên thanh sức ăn dễ thành chỉ tiêu | Ghi ngay bên dưới: mốc này không phải lượng cần ăn |
| "Thận trọng, Cơ sở, Lạc quan" khó hiểu | D dùng "Mức thấp, Tạm tính, Mức cao". A, B, C giữ nguyên |
| Tổng từng món lệch 1.000đ so với tổng chung | Tổng trong lời giải thích cộng từ số đã làm tròn; danh sách món ghi rõ tiền đã làm tròn |
| Trang đều đều, mọi phần cùng nền | "Bữa gợi ý" nằm trên dải ngọc đậm hết bề ngang, món góp nhiều nhất lớn nhất |

## Lượt chấm trước, ba concept ở 8 màn hình

### Cơ sở

- Ảnh: 105 ảnh do runner chụp ở commit `325e0840361382064f290166d368c7191328ef6a`, lần chạy `20261224-185831`. Ảnh không được commit.
- Năm subagent mở trực tiếp ảnh gốc: Men Ngọc 36, Đường Hòa Vốn 33, Cân Đồng Hồ 32, trang so sánh 4. Tổng 105/105. Một reviewer liên concept và một Creative Director độc lập xem lại 22 và 24 ảnh trong số đó.
- **Mỗi ảnh chỉ có màn hình đầu.** Phần phải cuộn, hộp thoại, trạng thái dị ứng, thao tác kéo và chuyển động chưa được đánh giá.
- **Mọi ảnh và điểm số bên dưới là của bản trước khi sửa.** Không dùng để nghiệm thu bản mới. Bản sau khi sửa (`a0140b8`) đã PASS phần máy đo, nhưng chưa được chấm điểm lại.

### Điểm

Mỗi ô ghi điểm của reviewer riêng từng concept, rồi điểm của Creative Director. 70 là sản phẩm phát hành tốt, 85 là xuất sắc. Đề bài liệt kê 11 tiêu chí, tổng 100.

| Tiêu chí | Tối đa | Men Ngọc | Đường Hòa Vốn | Cân Đồng Hồ |
| :--- | ---: | :---: | :---: | :---: |
| Nhận diện | 15 | 11 / 12 | 9 / 7 | 12 / 12 |
| Typography | 10 | 5 / 7 | 6 / 6 | 5 / 5 |
| Màu và contrast | 10 | 8 / 8 | 8 / 7 | 8 / 7 |
| Bố cục, khoảng cách | 10 | 6 / 7 | 6 / 7 | 6 / 6 |
| Thứ bậc thông tin | 10 | 7 / 7 | 6 / 8 | 6 / 7 |
| Mobile | 10 | 6 / 7 | 5 / 6 | 4 / 4 |
| Biểu đồ, số liệu | 10 | 6 / 5 | 7 / 8 | 7 / 6 |
| Thể hiện món ăn | 10 | 7 / 7 | 3 / 3 | 6 / 6 |
| Độc đáo | 5 | 4 / 4 | 4 / 2 | 5 / 5 |
| Rõ sản phẩm | 5 | 4 / 4 | 3 / 5 | 3 / 4 |
| Nhất quán | 5 | 4 / 4 | 4 / 4 | 4 / 4 |
| **Tổng** | **100** | **68 / 72** | **61 / 63** | **66 / 66** |

Chênh vài điểm giữa các concept nằm trong độ lệch giữa hai người chấm, nên không đủ để xếp hạng.

### Lý do và ảnh minh chứng

| Tiêu chí | Men Ngọc | Đường Hòa Vốn | Cân Đồng Hồ |
| :--- | :--- | :--- | :--- |
| Nhận diện | Đĩa men rạn trên nền ngọc dễ nhớ (`a-home-1440-light`), mất hẳn ở `a-compare-1440-light` | Màu có nghĩa rõ, khung giống công cụ phân tích (`b-home-1440-light`) | Chiếc cân là hình ảnh riêng, gần gũi (`c-home-1440-light`) |
| Typography | Giọng chữ rõ nhất, nhưng dấu tiếng Việt lệch (`a-whatif-1440-light`) | Dấu sạch, font không có cá tính (`b-results-1440-light`) | Chữ ư, ơ, ế bị vá bằng font khác (`c-home-1440-light`) |
| Màu và contrast | Bản tối thành bàn gỗ dưới đèn (`a-home-1440-dark`) | Mỗi màu một nghĩa, hơi lạnh (`b-results-1440-dark`) | Bản tối là chợ đêm, không chỉ đảo màu (`c-home-1440-dark`) |
| Bố cục | Đầu trang trong rất trống (`a-menu-1440-light`) | Giá tràn lề (`b-menu-375-light`) | Bảng bên trái chật (`c-results-1440-light`) |
| Thứ bậc | Kết luận trước, số liệu sau (`a-results-1440-light`) | Trả lời ngay, nhưng lặp số (`b-home-375-light`) | Mobile không thấy kết luận (`c-results-375-light`) |
| Mobile | Vào việc chậm (`a-whatif-375-light`) | Nhãn vé che điểm hòa vốn (`b-whatif-375-light`) | Cân chiếm gần hết màn hình (`c-profile-375-light`) |
| Biểu đồ | Nhãn không nằm dưới dấu tương ứng (`a-results-1440-light`) | Trung thực, nhiều thứ phải đọc (`b-home-1440-light`) | Kim và thẻ đọc nhanh, thước thiếu số (`c-compare-375-light`) |
| Món ăn | Cua, tôm, hàu rõ; sashimi tròn như ổ bánh (`a-menu-1440-light`) | Chỉ có icon nét mảnh (`b-menu-1440-light`) | Dễ nhận ra, hơi trẻ con (`c-menu-1440-light`) |

Điểm Độc đáo, Rõ sản phẩm và Nhất quán dựa trên toàn bộ ảnh của từng concept.

## Điểm mạnh, điểm yếu

**Men Ngọc.** Mạnh: thế giới gốm sứ riêng, bản tối có chất liệu riêng, câu kết luận điềm tĩnh. Yếu: dấu tiếng Việt vỡ ở chữ to nhất, các trang trong trở về kiểu trang tạp chí quen thuộc, không thấy mình đang ở bước nào.

**Đường Hòa Vốn.** Mạnh: một biểu đồ tương tác dẫn cả sản phẩm, thể hiện độ không chắc chắn trung thực, màu có kỷ luật. Yếu: giống công cụ nội bộ, biểu đồ chồng chữ đúng chỗ quan trọng, gần như không gợi món ăn.

**Cân Đồng Hồ.** Mạnh: chiếc cân vừa là nhận diện vừa là điều khiển, câu mở đầu hay nhất, bản tối có ý tưởng. Yếu: trên mobile chiếc cân lấn việc cần làm, chữ tiếng Việt bị vá, vài câu gây hiểu nhầm.

## Năm giây đầu

Nhận định theo kinh nghiệm, chưa thử với người dùng thật.

| Concept | Có hiểu sản phẩm giúp gì không |
| :--- | :--- |
| Men Ngọc | Có, nhờ tiêu đề. Nếu chỉ nhìn hình thì giống trang của một nhà hàng |
| Đường Hòa Vốn | Hiểu câu hỏi ngay. Biểu đồ thì chưa, và dễ tưởng kết quả mẫu là của mình |
| Cân Đồng Hồ | Desktop có. Mobile ở mức ranh giới, vì cân hiện trước tiêu đề |

## Mười vấn đề khiến sản phẩm chưa đạt mức thương mại cao cấp

| # | Vấn đề | Concept | Trạng thái |
| ---: | :--- | :--- | :--- |
| 1 | Chữ tiếng Việt ở tiêu đề bị vỡ | A, C | Đã sửa bằng font có sẵn trên macOS. Font đóng gói riêng chờ PO |
| 2 | Cân lấn hết màn hình đầu trên mobile | C | Đã thu nhỏ và đưa kết luận lên. Bố cục mobile mới chờ PO |
| 3 | Hình món ăn chưa đạt mức bán hàng | A, B, C | Chờ PO |
| 4 | Thiếu cảm xúc và món ăn, giống công cụ phân tích | B | Chờ PO |
| 5 | Chữ và nhãn đè nhau trên biểu đồ | B | Đã sửa |
| 6 | Số liệu làm mất lòng tin: 253.000 và 793.000 nhưng ghi chênh 541.000 | A, B, C | Đã sửa |
| 7 | "Nghiêng về đáng" cùng ba kịch bản phải giải mã mới hiểu | A, B, C | Đã làm rõ câu chữ. Cách gọi mới chờ PO |
| 8 | Chất lượng giảm sau trang chủ: trang trong trống, bảng trơn | A | Mới sửa khoảng cách ở mobile. Phần còn lại chờ PO |
| 9 | Dấu vết prototype trong giao diện: "Concept khác", tên concept trên thanh điều hướng | B, C | Giữ cho tới khi chọn hướng |
| 10 | Khó biết đang ở bước nào, thiếu lối tới trang So sánh | A, B | Chờ PO |

## Đã sửa trong đợt này

Tất cả đều **chưa chạy lại**, nên trạng thái là NOT VERIFIED.

| Concept | Nội dung |
| :--- | :--- |
| Chung | Chênh lệch tính từ hai số đã làm tròn; kết luận vẫn dùng số gốc. Chữ đậm không còn nhảy sang độ đậm thiếu ký tự |
| A | Đổi thứ tự font để dùng Baskerville; khung hồ sơ không còn trượt đè lên lựa chọn "Cân bằng"; nhãn khoảng giá mang hình của dấu trên thanh; số phần nằm trên đĩa; ghi chú không đè nút ở 960 đến 1279px; "Mục lục" không còn trông như tab đang mở; tiền ghi một kiểu; ghi cạnh kết luận rằng chỉ so nguyên liệu, chưa tính phục vụ và trải nghiệm |
| B | Nhãn vé không che điểm hòa vốn; đơn vị trục có dòng riêng; giá không tràn lề và ghi rõ "mỗi 100 g" trên mobile; nút bắt đầu nằm cạnh kết luận, kết luận mẫu được ghi là ví dụ; mục hồ sơ mẫu tách khỏi "Sức ăn"; nói rõ khi chưa khai dị ứng |
| C | Tiêu đề dùng đúng một font; cân nhỏ lại trên mobile; Kết quả hiện kết luận ngay cạnh cân; tên concept nằm trên một dòng; thẻ giá không che số; "Đang lên cân" đổi thành "Đang cân tấm vé"; ghi "giá tham chiếu" cạnh giá; ghi rõ khi chưa khai dị ứng |
| Trang so sánh | Ghi dữ liệu mô phỏng ngay đầu trang; lựa chọn bị khóa không còn gạch ngang |

## Mức độ tin cậy với người dùng

| Yêu cầu | Kết quả |
| :--- | :--- |
| Ghi rõ dữ liệu mô phỏng, nhà hàng hư cấu | Thấy ở mọi màn hình của ba concept |
| Giá nguyên liệu là giá tham chiếu | Có. Thực đơn của C trước đây thiếu, đã bổ sung |
| Hòa vốn không đồng nghĩa đáng tiền | B có câu nói thẳng. A và C ghi cạnh kết luận rằng phép so chỉ tính nguyên liệu, và kịch bản nào chưa đạt |
| Không khuyến khích ăn vượt sức | Không thấy câu nào vi phạm |
| Không suy luận món an toàn, món chưa xác minh bị loại | Câu chữ đúng. Màn hình có khai dị ứng chưa có ảnh; runner đã được bổ sung |
| Phân biệt AI mô phỏng và AI thật | Có câu "không có AI chạy" ở màn Tính toán |

## Đề xuất lớn, chờ PO quyết định

1. Đóng gói một font tiếng Việt có giấy phép mở cho A và C. Hiện chữ phụ thuộc font của máy; máy không có Baskerville hoặc Avenir Next Condensed sẽ thấy kiểu chữ khác.
2. Vẽ lại hoặc đặt vẽ hình món ăn ở mức thương mại. Liên quan P-39.
3. C: bố cục mobile mới, ví dụ nửa mặt cân hoặc dải cân ghim.
4. B: bản đơn giản "giá vé so với phần của bạn" cho lần xem đầu, biểu đồ đầy đủ ở lớp sau; đưa món ăn vào nhận diện.
5. A: mang chất gốm sứ vào trang hồ sơ và so sánh; thêm chỉ dẫn bước.
6. Cách gọi kết luận và ba kịch bản dễ hiểu hơn "Nghiêng về đáng", "Thận trọng, Cơ sở, Lạc quan". Đây là quyết định sản phẩm.
7. Hỏi sức ăn trước khi hiện bất kỳ kết luận nào.

## Lỗi nhỏ còn để lại

- Mũi tên của ô chọn sát viền ở A.
- Hai ô nhập giá ghi `675000`, chưa có dấu phân cách.
- Nhãn "hòa vốn" cắt qua đường thấp ở biểu đồ B trên mobile.
- Hai mặt cân ở trang So sánh của C trên mobile không có số; giá trị có ở dòng chữ bên dưới.
