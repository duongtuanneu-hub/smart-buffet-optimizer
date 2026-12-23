# 04 — Food Data Research

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu lịch sử, nội dung bên dưới giữ nguyên. Dự án nay là sản phẩm cá nhân độc lập: các ràng buộc quản trị, yêu cầu phê duyệt bên ngoài, giới hạn chỉ làm Backend và deadline cũ **hết hiệu lực** (D-26 đến D-29 trong [DECISIONS](../../DECISIONS.md)). Phạm vi hiện hành: [Product Scope](../planning/12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Ngày quan sát: 2026-12-23. Dữ liệu: [food_reference.csv](data/food_reference.csv), giải thích cột: [dictionary](data/food_reference_dictionary.md). Tài liệu này nối tiếp [05_DATA_STRATEGY](../research/05_DATA_STRATEGY.md), không lặp lại. Mọi thứ là **đề xuất**, chưa được duyệt.

## 1. Kết luận

1. **Dạng hàng ảnh hưởng lớn, khoảng 42–54% khi so cùng cửa hàng và cỡ** (daohaisan.vn): ghẹ 599.000 → 349.000đ/kg (−42%), tôm sú 429.000 → 229.000 (−47%), cua khoảng 585.700 → 269.000 (−54%). Chênh lệch giữa các cửa hàng cũng lớn: riêng ghẹ sống từ 599.000 đến 890.000.
2. **Điều này có thể đảo kết luận của case study.** Với giá hàng sống, 450 g vẫn "nghiêng về đáng". Trong **kịch bản nhạy cảm** (tôm ướp, ghẹ và cua hấp sẵn), kết quả thành "nghiêng về không đáng". Ghẹ và cua hấp sẵn là hàng cấp thấp hơn: trang ghi "Chất lượng đạt mức 50-70% so với tươi sống", và cua là "Cua yếu tại hồ, hấp đóng khay". Đây là tính thử, người điều phối cần chạy lại engine.
3. **Giá cũ của hàng sống nhìn chung đứng vững** khi thêm nguồn. Tôm sú giảm 9%; cá hồi cắt sẵn tăng 11%.
4. **Tỷ lệ ăn được của cua nên đổi từ 30% xuống 25%.** Nguồn mới là cua bùn, cùng chi với cua Cà Mau.
5. **Khối lượng suất buffet vẫn chưa có nguồn nào.** CSV chỉ có khối lượng một con, lát, viên hoặc hũ.

Hệ quả cho sản phẩm (đề xuất): cho người dùng chọn dạng hàng, hoặc hiện hai kịch bản "hàng sống" và "hàng ướp/hấp sẵn/đông lạnh".

## 2. Phương pháp

- Đọc `robots.txt` rồi mới đọc trang cửa hàng; không trang nào dùng ở đây chặn. haisanbiendong.vn không có file này (404). Ngoại lệ: Sydney Fish Market và Thực Phẩm Quê được kiểm tra **sau** khi đã đọc trang; cả hai không chặn trang đã đọc. Chưa kiểm tra `robots.txt` của các trang tham khảo không phải cửa hàng (báo, FAO, MEXT, ReciPal, blog).
- Giá được đọc qua công cụ trích xuất tự động, không phải bằng mắt. Có thể sai sót khi trích, nhất là khi tên và đường dẫn ghi khối lượng khác nhau.
- `reference_price` là trung vị; thấp và cao là quan sát thật.
- Giá chỉ thấy trong đoạn tóm tắt kết quả tìm kiếm thì **không** đưa vào CSV.
- Chỉ dùng giá bán lẻ. Giá của [vuahaisangiasi](https://vuahaisangiasi.com.vn/) (bán cả sỉ và lẻ, không ghi rõ đơn vị cho mọi món) chỉ để đối chiếu: cua thịt sống 486.000, ghẹ 6 con/kg 460.000, tôm sú sống 25–30 con/kg 360.000.

## 3. Bảng tóm tắt

Giá VND/kg, trừ nước ngọt tính theo lon. "–" là chưa có dữ liệu. Cột "1 đơn vị" là gam của một con, lát, viên hoặc hũ.

| Mã | Nguyên liệu | Tham chiếu | Thấp – cao | Ăn được | 1 đơn vị (g) | Tin cậy |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| SEA01 | Tôm sú sống | 544.500 | 429.000 – 598.000 | 45% | 38 | Trung bình |
| SEA02 | Tôm sú ướp đá / không ghi sống | 289.000 | 229.000 – 349.000 | 45% | 44 | Trung bình |
| SEA03 | Ghẹ xanh sống | 769.000 | 599.000 – 890.000 | 35% | 250 | Trung bình |
| SEA04 | Ghẹ xanh hấp sẵn | 349.000 | một giá | 35% | 286 | Thấp |
| SEA05 | Cua thịt Cà Mau sống | 698.000 | 585.714 – 900.000 | 25% | 350 | Trung bình |
| SEA06 | Cua thịt Cà Mau hấp sẵn | 269.000 | một giá | 25% | 350 | Thấp |
| SEA07 | Mực ống nguyên con | 498.000 | 232.941 – 538.000 | 70% | 71 | Trung bình |
| SEA08 | Hàu sữa cả vỏ | 92.625 | 89.000 – 96.250 | 25% | 57 | Trung bình |
| SEA09 | Ốc hương sống | 598.000 | 549.000 – 750.000 | 45% | 20 | Trung bình |
| SEA10 | Ngao sần to | 269.000 | một giá | 35% | 61 | Trung bình |
| SEA11 | Nghêu trắng | 83.666 | 78.333 – 89.000 | 35% | 20 | Trung bình |
| FIS01 | Sashimi cá hồi Na Uy cắt sẵn | 1.430.000 | 1.290.000 – 1.566.667 | 100% | 17,5 | Trung bình |
| FIS02 | Cá hồi Na Uy phi lê | 745.000 | 599.000 – 895.000 | – | 17,5 | Thấp |
| FIS03 | Cá ngừ cắt saku | 463.333 | một giá | – | 17,5 | Thấp |
| MEA01 | Ba chỉ bò cắt lát | 365.400 | 298.000 – 395.000 | 100% | – | Thấp |
| MEA02 | Thăn bò Úc | 776.000 | 716.000 – 836.000 | 100% | – | Thấp |
| MEA03 | Ba chỉ lợn | 167.016 | 119.000 – 199.901 | 100% | – | Thấp |
| MEA04 | Sườn non lợn | 176.190 | 130.500 – 223.200 | 70% | – | Thấp |
| MEA05 | Ức gà phi lê | 99.805 | 78.000 – 110.000 | 100% | – | Thấp |
| MEA06 | Cánh gà nguyên | 109.800 | 99.000 – 113.900 | 65% | – | Thấp |
| MEA07 | Đùi tỏi gà | 101.610 | 98.820 – 115.000 | – | – | Thấp |
| VEG01 | Nấm kim châm | 73.333 | 60.000 – 99.333 | 85% | – | Thấp |
| VEG02 | Cải thảo | 33.625 | một giá | 94% | – | Thấp |
| VEG03 | Rau muống | 21.250 | 12.500 – 30.000 | 100% | – | Thấp |
| STA01 | Gạo Nhật Japonica (sống) | 19.800 | một giá | – | – | Thấp |
| STA02 | Há cảo tôm đông lạnh | 298.000 | một giá | 100% | 20 | Thấp |
| DES01 | Bánh flan hũ | 146.574 | 123.457 – 175.000 | 100% | 54 | Thấp |
| DES02 | Dưa hấu | 22.950 | 14.000 – 28.800 | 60% | – | Thấp |
| DES03 | Kem hộp | 242.881 | 194.231 – 291.531 | 100% | – | Thấp |
| DRI01 | Nước ngọt lon 320 ml | 8.000 | 7.167 – 9.292 | – | – | Cao |

## 4. So với 9 nguyên liệu của case study

| Nguyên liệu | Giá cũ | Trung vị mới | Lệch | Dạng rẻ hơn | Lệch so với giá cũ |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Tôm sú | 598.000 | 544.500 | −9% | Ướp đá / không ghi sống: 289.000 | −52% |
| Ghẹ | 769.000 | 769.000 | 0% | Hấp sẵn, 3–4 con/kg: 349.000 | −55% |
| Cua | 698.000 | 698.000 | 0% | Hấp sẵn: 269.000 | −61% |
| Hàu | 89.000 | 92.625 | +4% | – | – |
| Ốc hương | 598.000 | 598.000 | 0% | Cỡ 90–100 con/kg: 299.000 | −50% |
| Ngao | 269.000 | 269.000 (một nguồn) | 0% | Nghêu trắng: 83.666 | −69% |
| Mực | 498.000 | 498.000 | 0% | Đông lạnh siêu thị: 232.941 | −53% |
| Cá hồi | 1.290.000 | 1.430.000 | +11% | Phi lê chưa cắt: 745.000 | −42% |
| Sườn heo | 176.190 | 176.190 | 0% | Nhập khẩu: 130.500 | −26% |

Cột cuối trộn cả khác cửa hàng và khác cỡ, nên chênh lệch do dạng hàng phải lấy ở mục 1.

Sáu trung vị trùng giá cũ vì giá cũ nằm giữa các quan sát mới hoặc là quan sát duy nhất. Điều đó không chứng minh giá cũ "đúng".

**Tỷ lệ ăn được**

| Nguyên liệu | Cũ | Mới | Lý do |
| :--- | :--- | :--- | :--- |
| Ghẹ | 35% | 35% | [Sydney Fish Market](https://www.sydneyfishmarket.com.au/species/blue-swimmer-crab/) ghi 35% cho đúng loài *Portunus pelagicus*, trùng với MEXT |
| Cua | 30% | **25%** | [Cùng nguồn](https://www.sydneyfishmarket.com.au/species/mud-crab/), *Scylla serrata*. Số cũ là cua tuyết và cua hoàng đế |
| Tôm | 45% | 45% | Giữ. [FAO](https://www.fao.org/4/t0219e/t0219e05.htm) có 62,1% cho *P. monodon* nhưng không ghi rõ mẫu số, nên không thay |
| Mực | 70% | 70% | FAO ghi khoảng 71–77% cho mực *Loligo*: cùng hướng |

Các tỷ lệ MEXT của tôm, ghẹ, hàu, ốc, mực và hai loại ngao đã được đọc lại, khớp với tài liệu cũ.

## 5. Kết luận 675.000đ / 450 g có đổi không?

Tính thử bằng script tạm, cùng thiết lập với [04, mục 5](../research/04_OPTIMIZATION_ALGORITHMS.md): 3 phần mỗi món, trần 250 g mỗi nhóm, khối lượng phần giữ nguyên. Script cho lại đúng các mốc hoà vốn đã công bố: 360 g và 180 g (đủ món), 295 g (dị ứng giáp xác, lạc quan). Đơn vị: nghìn đồng, ngưỡng 675.

| Phương án giá | Thận trọng | Cơ sở | Lạc quan | Kết luận |
| :--- | :--- | :--- | :--- | :--- |
| A. Gốc | 426 | 793 | 1.487 | Nghiêng về đáng |
| B. Chỉ đổi tỷ lệ cua sang 25% | 437 | 816 | 1.530 | Nghiêng về đáng |
| C. Trung vị mới, giá hàng sống, cua 25% | 444 | 831 | 1.558 | Nghiêng về đáng |
| H. Như C nhưng lấy giá sống **thấp nhất** | 376 | 701 | 1.314 | Nghiêng về đáng, sát ngưỡng |
| G. Như C, chỉ cua là hàng hấp sẵn | 382 | 723 | 1.355 | Nghiêng về đáng |
| F. Như C, chỉ ghẹ là hàng hấp sẵn | 368 | 690 | 1.293 | Nghiêng về đáng, sát ngưỡng |
| D. **Kịch bản nhạy cảm 1:** như C, tôm ướp, ghẹ và cua hấp sẵn | 295 | **551** | 1.034 | **Nghiêng về không đáng** |
| E. **Kịch bản nhạy cảm 2:** như D, cá hồi phi lê, nghêu trắng | 250 | **469** | 879 | **Nghiêng về không đáng** |

- **D và E là kịch bản nhạy cảm**, không phải mô tả nhà hàng. Chúng áp tỷ lệ ăn được 35% và 25% cho hàng đã hấp, đây là **giả định**.
- **Ở H**, mực, sườn và các món khác cũng lấy giá thấp nhất trong CSV; ngao giữ 269.000.
- **Người dị ứng giáp xác:** cơ sở từ 367 đến 471, vẫn không đạt ở mọi phương án đã tính. Lạc quan vẫn đạt nên giữ "nghiêng về không đáng", nhưng ở E chỉ còn 687, sát ngưỡng.
- **Mức 650 g:** cơ sở ở C là 992; ở D là 687, đạt nhưng sát ngưỡng; ở E là 583, không đạt.
- Cua 25% làm giá trị **tăng**, vì mỗi gam ăn được cần mua nhiều cua hơn. Đây là hệ quả của cách đo theo khối lượng mua, nên giải thích rõ khi vấn đáp.
- Không biết Cửu Vân Long dùng dạng hàng nào. Menu ghi "hấp" không cho biết nguyên liệu ban đầu là sống hay đông lạnh. **Không được suy đoán thành sự thật.**

## 6. Đủ và chưa đủ evidence

| Tình trạng | Nguyên liệu |
| :--- | :--- |
| Giá có từ 2 cửa hàng, khá sát nhau (±20%) | Hàu, nước ngọt lon, sashimi cá hồi (±10%), nghêu trắng, ba chỉ bò, đùi tỏi gà |
| Có từ 2 cửa hàng nhưng khoảng rộng | Tôm sú (cả hai dạng), ghẹ sống, cua sống, ốc hương, mực, cá hồi phi lê, thịt lợn, ức gà, nấm, rau muống, dưa hấu |
| Chỉ một cửa hàng | Ghẹ và cua hấp sẵn, ngao sần, cá ngừ, thăn bò, cánh gà, cải thảo, gạo Nhật, há cảo, flan, kem |
| Chưa có tỷ lệ ăn được | Cá hồi phi lê, cá ngừ, đùi tỏi gà, gạo, nước ngọt (không cần) |
| Chưa có khối lượng một đơn vị | Toàn bộ thịt, rau, nấm, gạo, dưa hấu, kem |

Chưa làm được:

- **Bảng thành phần thực phẩm Việt Nam 2007:** đường dẫn FAO trong tài liệu cũ nay trả về 404, một đường dẫn đoán thêm và trang danh mục INFOODS châu Á cũng vậy. Tìm kiếm không thấy bản khác.
- **Bản sao vật lý hoặc PDF của Viện Dinh dưỡng** là hướng còn lại: chủ dự án có thể hỏi thư viện.
- Không tìm được giá Co.opmart hoặc báo giá của sở, ngành cho các món này. Báo chí chỉ có giá thịt lợn.
- Giá thị trường gần Tết có thể biến động, chưa có dữ liệu để đánh giá.

## 7. Kế hoạch đo thực địa

Mục tiêu: thay giả định khối lượng suất bằng số cân được. Cần một cân bỏ túi độ chia 1 g; nên **hỏi nhân viên trước**. Chỉ cân phần mình ăn, không lấy thêm món để đo.

**Nếu ít thời gian, chỉ cần bốn món: ghẹ, cua, ốc hương, cá hồi.** Thử nghiệm ở [05](05_ALGORITHM_VALIDATION.md), mục 6c cho thấy sai khối lượng hàu, ngao, mực, sườn không làm đổi giá trần của người ăn đủ món.

| Ưu tiên | Món | Cần đo | Vì sao |
| :--- | :--- | :--- | :--- |
| 1 | Ghẹ hấp | Gam cả vỏ, gam vỏ bỏ lại, nguyên con hay nửa con | Tác động lớn nhất trong các phép thử đổi một món |
| 2 | Cua hấp | Như trên | Giá cao, tỷ lệ ăn được thấp |
| 3 | Sashimi cá hồi | Gam của 5 lát | Giá/kg cao nhất |
| 4 | Tôm | Gam 3 con, gam vỏ và đầu; hỏi loài | Menu không ghi loài |
| 5 | Ốc hương | Gam 10 con, gam vỏ | Cỡ con đổi giá gấp đôi |
| 6 | Mực hấp | Gam một suất | Khoảng giá rộng |
| 7 | Ngao | Gam một suất, chụp ảnh vỏ | Ngao sần và nghêu trắng chênh 3 lần |
| 8 | Hàu | Gam cả vỏ và gam thịt của 3 con | Kiểm tra tỷ lệ 25% |
| 9 | Thăn bò hoặc sườn | Gam một suất, gam xương | Chưa có nguồn khối lượng nào |
| 10 | Há cảo | Gam 3 viên | So với 20 g của hàng đóng gói |

**Cách cân:** cân đĩa trống, cân đĩa có món, ăn xong cân đĩa còn vỏ. `Gam mua ≈ đĩa có món − đĩa trống`. `Tỷ lệ ăn được = (đĩa có món − đĩa còn vỏ) ÷ (đĩa có món − đĩa trống)`. Đây là số của món **đã nấu**, không so thẳng với tỷ lệ của hàng sống.

**Biểu mẫu** (mỗi lần cân một dòng)

| Ngày, chi nhánh | Món | Số con/lát | Đĩa trống (g) | Đĩa + món (g) | Đĩa + vỏ (g) | Dạng hàng (hỏi nhân viên) | Ảnh | Ghi chú |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| | | | | | | sống / ướp / hấp sẵn / đông lạnh / không rõ | | |

Câu nên hỏi nhân viên: "Tôm, ghẹ, cua là hàng sống, hấp sẵn hay cấp đông?" Câu trả lời này có thể đổi kết luận, nên giá trị ngang với việc cân.

## 8. Tự kiểm tra

| Kiểm tra bằng script | Kết quả |
| :--- | :--- |
| CSV đọc được, mọi dòng đủ 23 cột, 30 mã không trùng | PASS |
| Thấp ≤ tham chiếu ≤ cao | PASS |
| Tỷ lệ ăn được trong (0, 1]; có tỷ lệ hoặc khối lượng thì có nguồn | PASS |
| Có giá thì có URL; hai URL không trùng nhau | PASS |
| `missing_fields` khớp ô trống thật | PASS |
| Tên cụ thể không trùng giữa các dòng, không trùng tên chung | PASS |
| Reviewer độc lập (AI) mở lại một số giá | Các giá đã mở đều khớp; các lỗi phân loại được nêu đã sửa |
| Người kiểm bằng mắt từng giá trên trang gốc | **Chưa làm** |
| Mở lại từng URL sản phẩm | **Chưa làm đủ**: một số URL lấy từ trang danh mục, chưa mở riêng |

## 9. Nguồn

- **Hải sản:** [haisanbiendong.vn](https://haisanbiendong.vn/), [daohaisan.vn](https://daohaisan.vn/collections/all), [24hseamart.vn](https://24hseamart.vn/bang-gia), [vuahaisangiasi.com.vn](https://vuahaisangiasi.com.vn/) (chỉ đối chiếu).
- **Siêu thị:** [Kingfoodmart](https://kingfoodmart.com/), [Bách Hóa Xanh](https://www.bachhoaxanh.com/), [WinMart](https://winmart.vn/). Đường dẫn sản phẩm nằm trong CSV.
- **Giá thịt lợn trên báo:** [Báo Lâm Đồng, 18/05/2026](https://baolamdong.vn/gia-thit-heo-hom-nay-185-nac-dam-winmart-giu-muc-204900-dongkg-442497.html).
- **Tỷ lệ ăn được:** [MEXT](https://fooddb.mext.go.jp/), Sydney Fish Market, FAO, USDA trích lại qua ReciPal. Đường dẫn từng dòng nằm trong CSV.
- **Khối lượng:** [Kurashiru](https://www.kurashiru.com/articles/3b71cfb2-947c-4af5-947d-8cd207f67813) (lát sashimi), [Sushi University](https://sushiuniversity.jp/sushiblog/?p=7447) (cơm nigiri), cỡ con ghi trên trang bán hàng.
- **Kế thừa Phase 1A, chưa kiểm lại:** giá nước ngọt 35.000đ tại nhà hàng, giá vé 675.000đ.
