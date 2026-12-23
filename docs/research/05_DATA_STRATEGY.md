# 05 — Data Strategy

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu lịch sử, nội dung bên dưới giữ nguyên. Dự án nay là sản phẩm cá nhân độc lập: các ràng buộc quản trị, yêu cầu phê duyệt bên ngoài, giới hạn chỉ làm Backend và deadline cũ **hết hiệu lực** (D-26 đến D-29 trong [DECISIONS](../../DECISIONS.md)). Phạm vi hiện hành: [Product Scope](../planning/12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Ngày quan sát: 2026-12-23. Case study: buffet Cửu Vân Long. Thiết kế dữ liệu dùng được cho mọi nhà hàng.

**Độ tin cậy:** Cao / Trung bình / Thấp như ở mục 5. Nguồn không ghi ngày giá được ghi "không ngày"; ngày quan sát không phải ngày của giá.

## 1. Kết luận

1. **Khả thi.** Website chính thức công bố giá vé và khoảng 172 tên món dạng HTML; `robots.txt` không chặn các trang này.
2. **Không có giá từng món.** Giá trị phải ước tính từ giá nguyên liệu bán lẻ và khối lượng phần.
3. **Điểm yếu nhất là khối lượng phần.** Tỷ lệ ăn được phần lớn đã có nguồn chính thức của loài tương đương; cua và sườn heo mới có nguồn gián tiếp.
4. Nên dùng **giá trị nguyên liệu tương đương giá bán lẻ (ước tính)**, hiển thị dạng khoảng.

## 2. Case study: giá vé

Nguồn: [bảng giá chính thức](https://cuuvanlong.com/bang-gia/), đọc hai lần độc lập, tin cậy Cao.

| Buổi | Người lớn, mức phổ biến | Trẻ 1m–1m3 | Người lớn, mức cao | Trẻ, mức cao |
| :--- | :--- | :--- | :--- | :--- |
| Trưa thứ 2–6 | 555.000 | 280.000 | 665.000 | 335.000 |
| Tối thứ 2–6, cả ngày thứ 7, CN | 625.000 | 315.000 | 725.000 | 365.000 |
| Lễ và cận lễ | 625.000 | 315.000 | 725.000 | 365.000 |

- Giá chưa gồm VAT, đồ uống và khăn lạnh. Ngày lễ phụ thu 10% hoá đơn trước VAT.
- Mức cao chỉ có ở một bảng, các bảng còn lại giống nhau (hai lần đọc đếm được 12 và 16 bảng, cần đếm lại bằng mắt), trang không ghi rõ chi nhánh. Khả năng là Saigon Marina IFC, suy ra từ [Divui](https://divui.com/cuu-van-long-premium) (Trung bình).

**Giá thực trả.** Divui ghi "Giá đã có thuế" và bán vé 659.340 / 742.500 / 790.020 / 861.300đ, đúng bằng giá niêm yết × 1,10 × 1,08.

- 1,08 phù hợp với VAT 8% (suy ra; trang đồ uống ghi 10% cho đồ uống).
- 1,10 **nhiều khả năng là phụ thu ngày lễ 10%**: trang Divui ghi dịp Giáng Sinh từ 23/12 đến 25/12, và ta xem trang đúng ngày 23/12. Tin cậy Trung bình.
- **Cách kiểm chứng miễn phí:** mở lại trang Divui trong khoảng 26–30/12. Nếu đúng, bốn giá sẽ thành 599.400 / 675.000 / 718.200 / 783.000đ.
- Không tìm thấy quy định phí phục vụ.

Vì vậy ngày thường dùng 625.000 × 1,08 = **675.000đ**, ngày lễ 742.500đ. Trong sản phẩm, thuế và phụ thu là trường nhập riêng, không cài sẵn.

| Quy định | Phát hiện | Tin cậy |
| :--- | :--- | :--- |
| Thời gian ăn | Khoảng 120 phút giờ cao điểm ([Finhay](https://www.finhay.com.vn/review-buffet-cuu-van-long)) | Thấp – Trung bình |
| Đồ thừa | 50.000đ/100g, chỉ thấy ở [một chi nhánh](https://aeonmall-binhduongcanary.com.vn/danh-muc-cua-hang/buffet-cuu-van-long-premium) | Trung bình với chi nhánh đó, Thấp với cả chuỗi |
| Đồ uống | Nước 30.000, nước ngọt 35.000 ([menu đồ uống](https://cuuvanlong.com/menu-do-uong-cuu-van-long/)) | Cao |

Các trang bên thứ ba còn đăng giá cũ (525.000 / 595.000 / 645.000). Ưu tiên trang chính thức. Đây là ví dụ cho thấy vì sao mỗi số phải có nguồn và ngày.

## 3. Case study: menu

Nguồn: [menu chính thức](https://cuuvanlong.com/menu-buffet-cuu-van-long/). Hai lần đọc cho 171 và 172 món, 9 quầy.

| Quầy | Số món | Ví dụ |
| :--- | :--- | :--- |
| Nướng quốc tế | 14 | Thăn bò ngoại steak, Sườn heo nướng |
| Hải sản hấp | 19 | Cua hấp sả, Ghẹ hấp sả, Mực hấp thảo mộc |
| Hải sản nướng | 18 | Hàu bỏ lò phomai, Tôm nướng bơ tỏi |
| Đồ Nhật | 27 | Sashimi cá hồi, Sashimi cá ngừ |
| DimSum | 14 | Bánh bao kim sa, Há cảo tôm thủy tinh |
| Chợ quê | 13 | Bánh xèo Nam bộ, Bún riêu cua / ốc |
| Đồ chiên | 10 | Đầu cá hồi chiên mắm |
| Salad | 16 | Nộm đu đủ tai heo |
| Tráng miệng | 41 | Bánh Tiramisu |

Trang không có giá từng món và không có thông tin dị ứng. Trang điều khoản chỉ có nội dung giữ chỗ, nên không có quy định sử dụng dữ liệu. Cách an toàn: nhập **một lần bằng tay hoặc bán tự động**, chỉ lưu tên món, kèm URL và ngày.

## 4. Giá nguyên liệu quan sát được

Chỉ dùng cho nghiên cứu khả thi. **Phải kiểm tra tay trước khi đưa vào dữ liệu demo.** Bạch tuộc, ba chỉ bò và ức gà không thấy trong menu chính thức nên chỉ dùng làm tham khảo cho nhà hàng khác. Menu không ghi loài tôm; tôm sú là nguyên liệu thay thế.

| Nguyên liệu | Giá (VND) | Đơn vị | Nguồn |
| :--- | :--- | :--- | :--- |
| Tôm sú 24–28 con/kg | 598.000 | kg | [haisanbiendong.vn](https://haisanbiendong.vn/), không ngày, kiểm tra hai lần |
| Ghẹ xanh 3–5 con/kg | 769.000 | kg | như trên |
| Cua thịt Cà Mau | 698.000 | kg | như trên |
| Mực ống | 498.000 | kg | như trên |
| Hàu Quảng Ninh, cả vỏ | 89.000 | kg | như trên |
| Ốc hương 40–60 con/kg | 598.000 | kg | như trên |
| Ngao sần to | 269.000 | kg | như trên |
| Sashimi cá hồi Na Uy | 129.000 | 100 g | như trên |
| Sò điệp Hokkaido 4–8 con/kg | 1.298.000 | kg | haisanbiendong.vn, đọc một lần; **không dùng để tính** vì cỡ khó giống buffet |
| Bạch tuộc 10–20 con/kg | 145.000 | 500 g | [24hseamart.vn](https://24hseamart.vn/bang-gia), không ngày |
| Ba chỉ bò Mỹ cắt lát | 182.700 | 500 g | [WinMart](https://winmart.vn/products/kiaora-ba-chi-bo-my-cat-lat-khay-500g--s10281255) |
| Ức gà phi lê | 103.000 | kg | [Kingfoodmart](https://kingfoodmart.com/uc-ga/phi-le-uc-ga-khong-da-cp-1-kg) |
| Sườn non heo | 176.190 | kg | [Vietnambiz](https://vietnambiz.vn/gia-thit-heo-hom-nay-306-chan-gio-rut-xuong-duy-tri-gia-174901-dongkg-tai-winmart-20266306595113.htm), 30/06/2026 |

**Chênh lệch lớn giữa các cửa hàng:** tôm sú từ 390.000 (bán buôn, vuahaisangiasi.com.vn) đến 880.000đ/kg (muoibienseafood.com, 27/08/2026), khác cỡ và khác kênh. Hai giá này mới đọc một lần. Vì vậy phải hiển thị khoảng giá.

## 5. Phương pháp ước tính

**Ba thước đo**

| Thước đo | Ý nghĩa | Đánh giá |
| :--- | :--- | :--- |
| Giá vốn nhà hàng | Nhà hàng trả bao nhiêu | Không biết được, không nên suy đoán |
| **Tương đương giá bán lẻ** | Bạn sẽ trả bao nhiêu nếu tự mua nguyên liệu | **Đề xuất**: truy được nguồn, dễ hiểu |
| Giá gọi món | Nhà hàng khác bán bao nhiêu | Gồm nhân công, mặt bằng nên thổi phồng "phần lời" |

**Công thức:** `giá trị một phần = giá/kg × khối lượng mua của phần (gồm vỏ, xương)`. Khối lượng ăn được, dùng cho sức ăn, `= khối lượng mua × tỷ lệ ăn được`.

Hai con số này phải tách riêng. Ví dụ tôm sú 24–28 con/kg: 598.000 ÷ 26 ≈ 23.000đ/con.

### Tỷ lệ ăn được

Nguồn chính là Bảng thành phần thực phẩm Nhật Bản (MEXT, bản 2020 bổ sung 2023), có tỷ lệ thải bỏ chính thức. Đây là **loài tương đương**, không phải đúng loài ở Việt Nam.

| Nguyên liệu | Loài trong bảng | Thải bỏ | Ăn được | Tin cậy |
| :--- | :--- | :--- | :--- | :--- |
| Tôm nguyên con | [Kuruma prawn](https://fooddb.mext.go.jp/details/details.pl?ITEM_NO=10_10321_7) | 55% | 45% | Trung bình |
| Ghẹ | [Gazami](https://fooddb.mext.go.jp/details/details.pl?ITEM_NO=10_10332_7), kiểm tra hai lần | 65% | 35% | Trung bình – Cao |
| Cua | Cua tuyết, cua hoàng đế ([bản sao không chính thức](https://nu-coco.com/component/?name=refuse)) | 70% | 30% | Thấp – Trung bình |
| Hàu cả vỏ | [Hàu Thái Bình Dương](https://fooddb.mext.go.jp/details/details.pl?ITEM_NO=10_10292_7) | 75% | 25% | Trung bình – Cao |
| Ngao | [Hamaguri](https://fooddb.mext.go.jp/details/details.pl?ITEM_NO=10_10306_7) 60%, [asari](https://fooddb.mext.go.jp/details/details.pl?ITEM_NO=10_10281_7) 70% | 60–70% | 30–40% | Trung bình |
| Ốc hương | [Ốc bai](https://fooddb.mext.go.jp/details/details.pl?ITEM_NO=10_10304_7) | 55% | 45% | Trung bình |
| Mực nguyên con | [Surume](https://fooddb.mext.go.jp/details/details.pl?ITEM_NO=10_10345_7) | 30% | 70% | Trung bình |
| Sườn heo | [USDA, trích lại](https://www.recipal.com/ingredients/2621-nutrition-facts-calories-protein-carbs-fat-pork-fresh-spareribs-separable-lean-and-fat-raw) | 30% | 70% | Trung bình |

- Không dùng số của "black tiger" (ăn được 85%) trong MEXT cho tôm nguyên con, vì nhiều khả năng là tôm đã bỏ đầu.
- Số này cho thực phẩm **sống**; hao hụt khi nấu chưa tính.
- [Bảng thành phần thực phẩm Việt Nam 2007](https://www.fao.org/fileadmin/templates/food_composition/documents/pdf/VTN_FCT_2007.pdf) có tỷ lệ thải bỏ cho loài Việt Nam nhưng chưa đọc được bằng công cụ. Chủ dự án mở file và chép tay sẽ tốt hơn các số thay thế ở trên.

### Khối lượng một phần

| Món | Khối lượng | Nguồn | Tin cậy |
| :--- | :--- | :--- | :--- |
| Lát sashimi | 15–20 g | [Kurashiru](https://www.kurashiru.com/articles/3b71cfb2-947c-4af5-947d-8cd207f67813) | Trung bình |
| Há cảo tôm | 20 g; 149.000đ/25 viên, khoảng 6.000đ/viên | [Đảo Hải Sản](https://daohaisan.vn/products/ha-cao-tom) | Trung bình |
| Hàu bỏ vỏ | 9–10 g | [Thực Phẩm Quê](https://thucphamque.vn/hau-bien-quang-ninh-hut-chan-khong-bich-500gr) | Trung bình |
| Đĩa bò lát, xíu mại, bánh bao | Không tìm thấy | – | – |

**Mẹo:** món phức hợp như dimsum có thể định giá bằng **sản phẩm đông lạnh bán lẻ tương đương**, thay vì cộng từng nguyên liệu.

**Một lần đi ăn và cân khoảng 10 món sẽ tốt hơn mọi số thay thế ở trên**, và là chi tiết rất thuyết phục khi demo.

### Sức ăn ít / vừa / nhiều

Bằng chứng **không đủ** cho một thang chuẩn. Tham khảo gần nhất: một nghiên cứu thử nghiệm nhỏ ở Mỹ về ảnh hưởng của địa vị xã hội lên lượng ăn, dùng bữa trưa buffet tự do, 7–8 người trẻ hoàn thành mỗi điều kiện. Vì mục đích khác nên chỉ dùng để tham khảo độ lớn; tính ra khoảng 442–492 g thức ăn rắn ([PMC4899290](https://pmc.ncbi.nlm.nih.gov/articles/PMC4899290/)).

Đề xuất mặc định: **ít 300 g, vừa 450 g, nhiều 650 g** (gram ăn được). Phải ghi là "giả định thiết kế, người dùng chỉnh được", không phải khuyến nghị ăn uống.

**Thang tin cậy đề xuất**

| Mức | Điều kiện |
| :--- | :--- |
| Cao | Ít nhất 2 nguồn bán lẻ cùng nguyên liệu và cỡ, trong 30 ngày, lệch không quá ±20%; phần được đếm hoặc cân |
| Trung bình | 1 nguồn, hoặc đến 90 ngày; khối lượng phần có nguồn tham khảo |
| Thấp | Món phức hợp, nguyên liệu thay thế, khối lượng giả định, hoặc cũ hơn 90 ngày |
| Chưa có dữ liệu | Không có nguồn: hiển thị "chưa có dữ liệu", **không ghi 0đ** |

Theo thang này, đa số khẩu phần ở thử nghiệm mục 5 của [04](04_OPTIMIZATION_ALGORITHMS.md) là giả định, nên giá trị từng món hầu hết ở mức **Thấp**. Muốn lên mức Trung bình cần đếm hoặc cân tại chỗ.

**Độ rộng khoảng (gợi ý thiết kế):** càng kém tin cậy thì khoảng càng rộng, áp dụng cho cả giá, khối lượng phần và tỷ lệ ăn được. Con số cụ thể là lựa chọn của dự án, phải ghi rõ.

## 6. Dữ liệu cần lưu (mức khái niệm)

| Đối tượng | Thông tin chính |
| :--- | :--- |
| Nhà hàng | Tên, giới hạn thời gian, quy định đồ thừa |
| Hạng vé | Tên, giá, buổi, thuế và phí, nguồn, ngày |
| Món | Tên, quầy, nguyên liệu chính, nhóm dị ứng, khối lượng phần, tỷ lệ ăn được |
| Giá nguyên liệu | Giá thấp – cơ sở – cao, đơn vị, URL, ngày, mức tin cậy |
| Xuất xứ | `nhập tay` / `import` / `website` / `AI gợi ý`, đã xác nhận hay chưa |

Đây chưa phải thiết kế database.

### Kiểm tra với nhà hàng khác

Hai chuỗi bán nhiều hạng vé với thực đơn khác nhau. Dữ liệu từ bên thứ ba, vì trang chính thức không trích được nội dung.

| | [SUMOGOYA](https://www.finhay.com.vn/review-buffet-nuong-sumogoya) (nướng) | [Manwah](https://www.finhay.com.vn/review-lau-manwah) (lẩu) |
| :--- | :--- | :--- |
| Hạng vé, chưa VAT | 399.000 / 499.000 / 639.000 / 699.000 | 309.000 / 409.000 / 509.000 / 559.000 |
| Món theo hạng | Có, món nổi bật | Một phần |
| Tin cậy | Trung bình | Thấp – Trung bình, bài viết tự mâu thuẫn về giá |

**Bài học cho dữ liệu**

- **Hạng cao không luôn bao gồm mọi món của hạng thấp.** Quan hệ hạng vé – món là nhiều-nhiều, không phải "hạng tối thiểu".
- **Giới hạn số phần thuộc về cặp hạng vé – món.** Ví dụ sườn bò "một lần" ở hạng thấp nhưng không giới hạn ở hạng cao hơn.
- **Nâng hạng có bước giá không đều** (+100.000, +140.000, +60.000), nên câu hỏi "có đáng lên hạng không" có ý nghĩa thật.
- `robots.txt` của SUMOGOYA chặn khoảng 40 bot, trong đó có bot của Claude. Subagent đã mở hai trang trước khi đọc file này, rồi dừng. Dữ liệu của họ phải nhập tay.

### Edge cases thực tế

| Tình huống | Cách xử lý đề xuất |
| :--- | :--- |
| Món giới hạn một phần mỗi khách | Số phần tối đa theo cặp hạng vé – món |
| Giá trẻ em theo chiều cao | Trường riêng trên hạng vé |
| VAT, phí phục vụ, phụ thu lễ | Trường riêng, có nguồn; không cài sẵn |
| Đồ uống tính riêng | Cộng vào giá vé thực trả nếu người dùng khai |
| Voucher "đi 4 trả 3" | Người dùng nhập giá thực trả mỗi người |
| Nguồn mâu thuẫn về giá | Lưu nguồn, ngày, chi nhánh; ưu tiên nguồn chính thức |
| Món hết | Người dùng tắt món rồi chạy lại |
| Phí đồ thừa, giới hạn giờ | Trường tùy chọn, chỉ hiển thị nhắc nhở ở MVP |

Không tìm thấy nguồn cho quy định số khách tối thiểu, giờ gọi món cuối và cả bàn phải mua cùng hạng. Không được mô tả chúng như sự thật.

## 7. Dữ liệu cho demo

| Bộ | Nội dung | Mục đích |
| :--- | :--- | :--- |
| A | 25–40 món Cửu Vân Long có nguyên liệu chính rõ ràng | Nhập liệu, nguồn giá, nhận diện dị ứng trên tên món thật |
| B | **"Nhà hàng Mẫu"** hư cấu có 2 hạng vé: giá nguyên liệu thật, khối lượng phần và xác nhận dị ứng là dữ liệu mẫu, ghi rõ như vậy | Mọi phần có kết luận và dị ứng; so sánh hạng vé; chứng minh không gắn cứng một nhà hàng |
| C | File CSV cố ý có lỗi (thêm bản Excel khi xong bậc 2) | Demo báo lỗi từng dòng |

Việc kiểm tra tay 25–40 món (giá, nguồn, khối lượng, dị ứng) là **công sức thật** và phải có trong WBS. Không cần đủ 172 món. Dimsum, súp, bánh là món phức hợp, giá trị ước tính kém tin cậy; ghi "chưa có dữ liệu" là chấp nhận được.

## 8. Dị ứng

- Dùng danh sách **14 nhóm của EU** ([FARRP](https://farrp.unl.edu/farrp-resources/regulatory/european-union)) vì có nhuyễn thể. Danh sách 9 nhóm của [FDA](https://www.fda.gov/food/nutrition-food-labeling-and-critical-foods/food-allergies) thiếu nhóm này, trong khi menu có nhiều hàu, ngao, mực.
- Nhãn dị ứng suy từ tên món nên phần mềm chỉ tự gán ba giá trị cho từng nhóm dị ứng: **có**, **có thể có**, **không rõ**. Không có giá trị "an toàn".
- Giá trị thứ tư, **"không ghi nhận, người dùng đã xác nhận thành phần"**, chỉ do người dùng đặt sau khi kiểm tra. Phần mềm và AI không được tự gán.
- Với người khai dị ứng, **loại cả ba loại "có", "có thể có" và "không rõ"** theo mặc định. Chỉ món đã xác nhận "không ghi nhận" mới được đưa vào thực đơn, và vẫn kèm cảnh báo. Món "không rõ" được liệt kê riêng để người dùng hỏi nhà hàng.
- Hệ quả: với menu thật chưa xác nhận món nào, người dị ứng sẽ nhận **"Chưa đủ dữ liệu"**, không phải "Không đáng".
- Để kết quả đó vẫn hữu ích, trả về **danh sách món nên hỏi nhà hàng**, xếp theo giá trị ước tính từ cao xuống. Hỏi vài món đầu là đủ để có kết luận.
- Luôn kèm câu: "Hãy xác nhận với nhà hàng. Bếp buffet có thể nhiễm chéo."

## 9. Hạn chế

1. Giá lấy qua công cụ trích xuất tự động, đa số không có ngày.
2. Không đọc được trực tiếp trang WHO và bảng thực phẩm Việt Nam 2007.
3. Chưa kiểm tra điều khoản sử dụng của từng cửa hàng. Chỉ chép tay vài con số kèm nguồn, không thu thập tự động.
4. Cần xác nhận với nhà hàng: thuế và phí, thời gian, phụ thu đồ thừa.
