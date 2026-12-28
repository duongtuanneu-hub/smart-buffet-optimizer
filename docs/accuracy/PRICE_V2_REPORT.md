# Bộ giá V2: kết quả so với V1

Bản v2.1, ngày 2026-12-28, sau khi làm sạch dữ liệu theo D-70 đến D-72. Quy tắc: [PRICE_V2_PROTOCOL.md](PRICE_V2_PROTOCOL.md). Tái lập: `cd backend && PYTHONPATH=src python -m accuracy.price_set compare`.

**Kết luận: V2 vẫn là ứng viên, chưa đủ điều kiện thay V1.** V2 sai ít hơn V1 trên mẫu này, nhưng mẫu quá nhỏ để nói chắc. Trên mẫu này cả hai bộ đều cao hơn giá quan sát, tức là app nghiêng về phía "đáng tiền"; mức lệch thật chưa xác định được.

## Kết quả chính

Cùng 12 giá của 11 món, 11 nơi bán chưa dùng để lập giá, 40 dòng đạt quy tắc trên 166 dòng, trong đó 38 dòng dùng được để so (2 dòng dưa hấu không có giá V2).

| Chỉ số | V1 | V2 | Mục tiêu nghiên cứu | V2 đạt? |
| :--- | ---: | ---: | ---: | :--- |
| MAE (đ/kg) | 95.730 | 82.236 | không đặt | |
| WAPE | 37,1% | 31,9% | dưới 10% | Không |
| Bias | +28,4% | +27,0% | tuyệt đối dưới 5% | Không |
| Coverage: số cặp giá và nơi bán nằm trong 0,65–1,5 lần giá | 19/27 | 20/27 | không đặt | |

Khoảng 95% bằng cách lấy mẫu lại:

| Lấy mẫu lại | V1 WAPE | V2 WAPE | V2 − V1 (điểm) | V1 bias | V2 bias |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Chỉ nơi bán kiểm chứng | 28,5–49,7% | 26,4–47,5% | −7,5 đến +7,4 | +7,8 đến +48,9% | +7,4 đến +44,9% |
| Cả nơi bán lập V2 và danh sách nguyên liệu | 16,0–57,0% | 11,2–76,0% | −21,2 đến +33,6 | −13,2 đến +53,5% | −13,5 đến +71,7% |

Dòng thứ hai mới phản ánh đúng việc chỉ có 12 giá: **chưa thể nói V2 tốt hơn V1**, và chiều lệch cao cũng chưa chắc chắn.

**Vì sao xấu hơn bản trước (34,0% và 26,1%, 13 giá):** ngao và nghêu không còn được so. Các dòng "ngao" kiểm chứng là loài khác (ngao hai cồi, ngao tím), nên lần so trước vốn khác loài, và nó kéo bias xuống; "nghêu" thì trang không rõ loài. Mực, vốn lệch nhiều, nay tính thành hai cỡ. Bỏ một trong hai cỡ mực thì V1 còn 34–35%, V2 còn 27–28%. Giá của các món khác không đổi. Hai bản đo trên hai tập khác nhau nên không so trực tiếp.

## Nguyên liệu nào góp nhiều sai số nhất

| Nguyên liệu | Giá quan sát (đ/kg) | Nơi bán | V1 lệch | V2 lệch | Phần trong tổng sai số V1 / V2 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Mực ống nhỏ | 290.000 | 3 | +72% | +79% | 18% / 23% |
| Mực ống lớn | 318.000 | 2 | +57% | +69% | 16% / 22% |
| Cá ngừ sashimi | 280.000 | 1 | +65% | +65% | 16% / 19% |
| Cua thịt sống | 523.500 | 2 | +33% | +21% | 15% / 11% |
| Ghẹ xanh sống | 580.000 | 3 | +33% | +15% | 16% / 9% |
| Ba chỉ bò | 295.000 | 5 | +24% | +24% | 6% / 7% |
| Sườn heo | 234.833 | 2 | −25% | −5% | 5% / 1% |
| Ba chỉ heo | 208.333 | 2 | −20% | −4% | 4% / 1% |
| Rau muống | 61.667 | 1 | −35% | −51% | 2% / 3% |
| Hàu | 80.000 | 2 | +11% | +20% | 1% / 2% |
| Ức gà | 111.500 | 2 | −10% | −14% | 1% / 2% |
| Cánh gà | 111.000 | 2 | −1% | −6% | 0% / 1% |

Mực và cá ngừ chiếm khoảng một nửa sai số của V1 và gần hai phần ba của V2. Tách cỡ mực **không** giảm sai số: cỡ không phải nguyên nhân chính, các nơi bán dùng để lập giá đơn giản là đắt hơn. Mực nhỏ của V2 chỉ có một nơi bán.

## Thiếu giá

- **Có trong V2, chưa có dòng kiểm chứng:** tôm sú, cá hồi, ốc hương, ngao sần, ngao trắng, ghẹ và cua hấp sẵn, há cảo, bánh flan.
- **V2 để trống:** nấm kim châm, cải thảo, dưa hấu, kem.
- **Không gán được giá V2 vào món:** Ngao hấp Thái, Nghêu nướng phô mai, Mực nướng sa tế, vì thực đơn không cho biết loài hoặc cỡ.
- Nếu dùng V2 và để trống mọi giá thiếu, **18 trên 18** tình huống mẫu trở thành "Chưa đủ dữ liệu". Đây là lý do thực tế nhất khiến V2 chưa thay được V1.

## App có thể khuyên nhầm "đáng tiền" không

Có. 18 tình huống mẫu gồm 6 cặp thực đơn và người ăn, ba cách ăn. App dùng V1 nghiêng về "đáng" ở 2 tình huống, cùng một vé 675.000 đ và sức ăn 450 g, giá trị ước tính 793.000 đ.

| Thay giá của V1 bằng | Kết luận đổi | Trong 2 tình huống "nghiêng về đáng", giá trị xuống dưới giá vé |
| :--- | ---: | ---: |
| V2, giá thiếu giữ V1 | 1/18 | 0/2 |
| Giá quan sát ở nơi bán kiểm chứng, giá thiếu giữ V1 | 5/18 | **2/2** |

- Với giá quan sát, giá trị bữa ăn thấp hơn khoảng 15% ở mức trung vị. Mực được tính theo cỡ đắt hơn, có lợi cho vé.
- Chỉ khoảng 66% giá trị thực đơn đến từ món có giá đã kiểm chứng; phần còn lại, gồm tôm sú và cá hồi, vẫn là V1.
- Nói cách khác: vé mà app cho là vừa đủ hòa vốn, hoặc lời dưới khoảng 18%, có thể thực ra là lỗ. App đã hiện khoảng bất định và chữ "nghiêng về", nhưng chưa nói giá mẫu lệch về phía cao.
- Hai tình huống là quá ít để tính tỷ lệ khuyên nhầm.

## Kết luận phụ thuộc vào giả định nào

Đổi từng loại đầu vào ±10, ±20, ±30%, trên 18 tình huống. Đây là độ nhạy, không phải độ đúng.

| Đổi ở mọi món cùng lúc | Kết luận đổi | Đang "nghiêng về đáng" mà giá trị xuống dưới giá vé |
| :--- | ---: | ---: |
| Giá | 33/108 | 4/12 |
| Tỷ lệ ăn được (chưa đo) | 23/108 | 4/12 |
| Khối lượng một phần (chưa đo) | 9/108 | 0/12 |

- Đổi 10% là đủ làm đổi kết luận với cả ba loại.
- Từng món: giá ghẹ, tôm sú, mực và ba chỉ bò, tỷ lệ ăn được của ghẹ, cùng khối lượng phần của tôm sú và mực, làm đổi kết luận nhiều nhất. Không món nào đứng riêng đủ sức đưa hai tình huống "nghiêng về đáng" xuống dưới giá vé; nhiều món lệch cùng chiều thì đủ.
- App để tỷ lệ ăn được của nghêu, ngao, ốc hương cao hơn các nguồn. Lệch theo chiều này làm app tính người ăn no sớm hơn, tức là đánh giá vé **thấp** đi, ngược chiều với lệch giá.

## Kết quả có phụ thuộc vào cách chọn không

| Cách tính | V1 WAPE / bias | V2 WAPE / bias |
| :--- | :--- | :--- |
| Chính | 37,1 / +28,4 | 31,9 / +27,0 |
| Kèm dòng khác cỡ và không ghi cỡ | 41,0 / +18,4 | 37,4 / +16,7 |
| Kèm dòng không ghi dạng hàng | 43,8 / +35,8 | 37,5 / +33,0 |
| Kèm dòng nhiều giá không rõ quy cách | 34,8 / +26,3 | 29,7 / +24,9 |
| Mực nhỏ chỉ nhận dòng có số con/kg (còn 11 giá, V2 không có giá mực nhỏ) | 33,6 / +24,0 | 27,1 / +21,7 |
| Bỏ PV001 (trang chưa đủ rõ) | 39,0 / +30,2 | 33,7 / +28,8 |
| Lập V2 kèm dòng không ghi dạng hàng | như trên | 34,2 / +29,4 |

Cách nào cũng không đạt mục tiêu. 77 dòng kiểm chứng không ghi đơn vị nên không tính ra giá mỗi kg được, vì vậy không có phép thử kèm chúng như quy trình dự định.

## Chất lượng dữ liệu

| Mức bằng chứng của V2 | Số giá (trên 25) |
| :--- | ---: |
| `SUPPORTED`, từ ba nơi bán | 9 |
| `WEAK`, hai nơi bán | 4 |
| `SINGLE`, một nơi bán | 8 |
| `NONE`, để trống | 4 |

Theo định nghĩa VERIFIED ở [DATA_AUDIT](DATA_AUDIT.md) (từ ba nơi, mọi nơi lệch không quá ±20%), trên tập hiệu chỉnh chỉ **hàu và ba chỉ bò** đạt.

| Tập | Dòng | Nơi bán | Dòng đạt quy tắc |
| :--- | ---: | ---: | ---: |
| Hiệu chỉnh | 128 | 18 | 54 |
| Kiểm chứng | 166 | 14 | 40 |

- **Cách đọc nguồn:** không dòng nào do người đọc trực tiếp. 13 dòng kiểm chứng được hai lượt đọc AI độc lập xác nhận; còn lại là một lượt; 12 dòng không đọc được.
- **Quyền dùng dữ liệu:** đã gỡ các dòng của `haisantrungnam`, `gofood`, `haisanxanh` và `akuruhi`. `bachhoaxanh` ngắt kết nối nên không đọc được điều khoản; các dòng của nơi này còn trong file nhưng không được tính. Nhiều nơi không tìm thấy điều khoản, điều đó không có nghĩa là được phép. Đây là cách đọc thận trọng, không phải tư vấn pháp lý. Chi tiết: [source_rights.csv](data/v2/source_rights.csv).
- **Mức lệch giữa các nơi bán, để tham khảo:** cùng quy cách, một cửa hàng thường lệch khoảng 13% so với trung vị các cửa hàng khác (từ 3% ở tôm sú tới 40% ở sườn heo). Đây không phải mức thấp nhất mà WAPE có thể đạt: lấy trung vị nhiều cửa hàng thì lệch ít hơn.
- V1 không bị ảnh hưởng bởi việc gỡ dữ liệu: danh mục mẫu, test vectors và fixtures không chứa dòng nào của các nơi bán bị gỡ.

## Giới hạn

- Việc tách ngao và mực được làm sau khi đã thấy giá, nên kết quả v2.1 chỉ mang tính thăm dò. Bản V3 cần tập kiểm chứng mới.
- Giá bán lẻ không phải giá nhà hàng mua, và không chứng minh lời khuyên đúng ngoài đời. Phần đó vẫn NOT MEASURABLE.
- Cá ngừ và rau muống chỉ có một nơi bán kiểm chứng. Quan hệ sở hữu giữa các nơi bán chỉ kiểm tra được một phần.
- Tỷ lệ ăn được và khối lượng một phần chưa đo: [PORTION_YIELD_PLAN.md](PORTION_YIELD_PLAN.md).

## Đề xuất điều kiện nghiệm thu V2 (chờ PO, chưa chốt)

1. **Tập kiểm chứng mới**, chốt quy tắc trước khi đọc giá: từ 20 giá và 15 nơi bán, không dùng lại tập `PV`.
2. **Đủ món quan trọng:** tôm sú, cá hồi, ốc hương, ghẹ, cua, mực mỗi món từ ba nơi bán kiểm chứng; các món có giá đã kiểm chứng chiếm từ 80% giá trị thực đơn mẫu.
3. **Sai số:** WAPE dưới 10% và |bias| dưới 5% theo D-65; cận trên 95% của WAPE dưới 20%; khoảng của V2 − V1 nằm hoàn toàn dưới 0.
4. **Không khuyên nhầm:** không tình huống mẫu nào đang "đáng" hoặc "nghiêng về đáng" mà giá trị theo giá quan sát thấp hơn giá vé.
5. **Dùng được:** để trống giá thiếu mà phần lớn tình huống mẫu vẫn có kết luận.
6. **Nguồn:** sáu món ở điều 2 có ít nhất một lượt người đọc trực tiếp; mọi nơi bán đã kiểm tra quyền dùng.
