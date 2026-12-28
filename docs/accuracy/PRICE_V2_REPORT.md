# Bộ giá V2: kết quả so với V1

Ngày 2026-12-28. Quy tắc: [PRICE_V2_PROTOCOL.md](PRICE_V2_PROTOCOL.md). Tái lập: `cd backend && PYTHONPATH=src python -m accuracy.price_set compare`.

**Kết luận: chưa đạt mục tiêu, chưa nên thay V1.** V2 sai ít hơn V1 trên mẫu này, nhưng mẫu nhỏ nên chưa chứng minh được V2 tốt hơn một cách chắc chắn. App vẫn dùng V1.

## Kết quả chính

Cùng 13 giá, 11 nơi bán chưa từng dùng, 47 dòng đạt quy tắc trên 178 dòng đọc được.

| Chỉ số | V1 | V2 | Mục tiêu | V2 đạt? |
| :--- | ---: | ---: | ---: | :--- |
| MAE (đ/kg) | 86.276 | 66.256 | không đặt | |
| WAPE | 34,0% | 26,1% | dưới 10% | Không |
| Bias | +16,0% | +13,5% | tuyệt đối dưới 5% | Không |
| Coverage, khoảng 0,65–1,5 lần giá | 22/30 | 25/30 | không đặt | |

- Khoảng 95% khi lấy mẫu lại nơi bán: WAPE V1 24,5–44,8%, V2 21,5–37,3%; bias V1 +0,5 đến +35,7%, V2 −1,1 đến +31,8%.
- Mức chênh WAPE V2 − V1: từ −9,5 đến +5,3 điểm. Khoảng này chứa 0. Nó còn hẹp hơn thực tế vì giữ nguyên V2 và danh sách món.
- **Đổi kết luận:** 1 trên 18 tình huống mẫu, từ "nghiêng về không đáng" sang "không đáng". Giá trị bữa ăn giảm khoảng 2% ở mức trung vị. Đây là mức ảnh hưởng, không phải độ đúng.

Con số V1 ở đây (34,0%) khác 23,5% ở [báo cáo trước](ACCURACY_REPORT.md) vì tập kiểm chứng và quy tắc nhận dòng đã đổi. Không so hai số đó với nhau.

## Từng giá

| Món | Trung vị nơi bán mới (đ/kg) | Số nơi | V1 lệch | V2 lệch |
| :--- | ---: | ---: | ---: | ---: |
| Ghẹ xanh sống | 580.000 | 3 | +33% | +15% |
| Cua thịt sống | 523.500 | 2 | +33% | +21% |
| Mực ống | 300.000 | 5 | +66% | +63% |
| Cá ngừ sashimi | 280.000 | 1 | +65% | +65% |
| Ngao cỡ lớn (khác loài) | 430.000 | 1 | −37% | −30% |
| Hàu | 80.000 | 2 | +11% | +20% |
| Nghêu | 85.500 | 2 | −2% | −2% |
| Ba chỉ bò | 295.000 | 5 | +24% | +24% |
| Ba chỉ heo | 208.333 | 2 | −20% | −4% |
| Sườn heo | 234.833 | 2 | −25% | −5% |
| Ức gà | 111.500 | 2 | −10% | −14% |
| Cánh gà | 111.000 | 2 | −1% | −6% |
| Rau muống | 61.667 | 1 | −35% | −51% |

V2 gần hơn ở ghẹ, cua, mực, ngao, ba chỉ heo và sườn; xa hơn ở hàu, ức gà, cánh gà, rau muống. Ghẹ và cua chiếm khoảng 65% phần cải thiện.

**Không so được:** tôm sú, cá hồi, ốc hương, ghẹ và cua hấp sẵn, há cảo, bánh flan (không có dòng kiểm chứng đạt quy tắc); nấm kim châm, cải thảo, dưa hấu, kem (V2 để trống). Tôm sú, cá hồi và ốc hương ảnh hưởng lớn tới kết luận nên đây là chỗ thiếu quan trọng nhất.

## Kết quả có phụ thuộc vào cách chọn không

| Cách tính | V1 WAPE / bias | V2 WAPE / bias |
| :--- | :--- | :--- |
| Chính | 34,0 / +16,0 | 26,1 / +13,5 |
| Kèm dòng không ghi cỡ | 35,3 / +26,3 | 28,7 / +23,6 |
| Kèm dòng khác cỡ và không ghi cỡ | 36,1 / +12,7 | 30,5 / +10,0 |
| Kèm dòng không ghi dạng hàng | 40,5 / +23,8 | 31,8 / +20,2 |
| Kèm dòng nhiều giá không rõ quy cách | 31,8 / +14,1 | 24,1 / +11,7 |
| Bỏ PV001 và PV097 (trang chưa đủ rõ) | 33,0 / +22,3 | 24,7 / +19,7 |
| Lập V2 kèm ba nơi bán bị loại vì quyền | như trên | 22,9 / +10,2 |
| Lập V2 kèm dòng không ghi dạng hàng | như trên | 28,3 / +15,7 |

Cách nào V2 cũng thấp hơn V1, và cách nào cũng không đạt mục tiêu. Dòng thiếu đơn vị (77 dòng) không tính ra giá mỗi kg được nên không thử thêm được.

## Chất lượng của V2

| Mức | Số giá (trên 24) |
| :--- | ---: |
| `SUPPORTED`, từ ba nơi bán | 9 |
| `WEAK`, hai nơi bán | 5 |
| `SINGLE`, một nơi bán | 6 |
| `NONE`, để trống | 4 |

Theo định nghĩa VERIFIED ở [DATA_AUDIT](DATA_AUDIT.md) (từ ba nơi, mọi nơi lệch không quá ±20%), trên tập hiệu chỉnh chỉ **hàu và ba chỉ bò** đạt. Gộp thêm nơi bán mới thì chỉ **nghêu** đạt.

**Vì sao khó xuống dưới 10%:** cùng quy cách, một cửa hàng lệch khoảng 13% so với trung vị các cửa hàng khác (trung vị của 11 nguyên liệu); mực lệch 28%, sườn heo 40%. Muốn giảm phải thu hẹp quy cách, nhất là mực (loại câu cỡ lớn và "mực ống nhỏ" đang chung một giá).

## Đọc lại 147 dòng cũ

| Kết quả | Số dòng |
| :--- | ---: |
| Giá và sản phẩm vẫn khớp trang | 123 |
| Trang có nhiều giá mâu thuẫn | 11 |
| Không đọc được (`bachhoaxanh` ngắt kết nối) | 9 |
| Giá đã đổi | 4 |

Trong 123 dòng khớp có 3 dòng chỉ lấy từ bài báo. Áp quy tắc chung thì **60 dòng** được dùng để lập V2. Những điều bản cũ ghi chưa đúng:

- Trang `haisanbiendong`, nguồn của tám giá hải sản V1, không ghi hàng sống. Bản cũ tự suy ra.
- "Ngao" của V1 là **ngao sần cỡ to**. Ngao hấp ở quán thường là ngao trắng, giá gần nghêu hơn. Cần PO chọn loại.
- Một dòng "ghẹ xanh" ở `24hseamart` tên thật là "Ghẹ Nhàn Xanh".

## Quyền dùng dữ liệu

Không nơi bán nào có `robots.txt` cấm trang sản phẩm; `bachhoaxanh` thì không đọc được. Bốn nơi có điều khoản hạn chế nên không dùng trong V2 và tập kiểm chứng: `haisantrungnam`, `haisanxanh`, `akuruhi` (hạn chế dùng thương mại) và `gofood` (cấm sao chép). Nhiều nơi không tìm thấy điều khoản; điều đó không có nghĩa là được phép. Đây là cách đọc thận trọng, không phải tư vấn pháp lý. Chi tiết: [source_rights.csv](data/v2/source_rights.csv).

## Tỷ lệ ăn được và khối lượng một phần

Thêm 25 dòng bằng chứng, chưa đổi số nào trong app. App cao hơn mọi nguồn cùng loài hoặc cùng chi ở nghêu, ngao (0,35 so với tối đa 0,26) và ốc hương (0,45 so với 0,30–0,40). Cua và ghẹ nằm trong khoảng. Không có nguồn công khai nào ghi gram của một phần buffet. Kế hoạch miễn phí: [PORTION_YIELD_PLAN.md](PORTION_YIELD_PLAN.md).

## Giới hạn

- Trang web được đọc qua công cụ có mô hình tóm tắt, đã yêu cầu trích nguyên văn; không phải người đọc trực tiếp. Reviewer AI độc lập đọc lại 15 dòng kiểm chứng: 13 xác nhận, 2 đúng giá nhưng quy cách chưa rõ (PV001, PV097).
- Giá bán lẻ không phải giá nhà hàng mua, và không chứng minh lời khuyên đúng ngoài đời.
- V2 được commit trước tập kiểm chứng, nhưng hai commit gần nhau nên Git không tự chứng minh được việc không xem trước. Reviewer không tìm thấy nơi bán nào chung giữa hai tập; quan hệ sở hữu chỉ kiểm tra được một phần.
- Cá ngừ, ngao và rau muống chỉ có một nơi bán kiểm chứng. Ngao so khác loài.
- Reviewer tìm ra lỗi ở phân tích phụ (nhận cả dòng phạm thêm quy tắc khác). Bảng trên là số sau khi sửa; kết quả chính không đổi.

## Đề xuất chờ PO

1. **Chưa thay V1 bằng V2.** Điều kiện nên có: tôm sú, cá hồi, ốc hương, ghẹ, cua, mực mỗi món từ ba nơi bán kiểm chứng.
2. **Chọn loại ngao** cho món "Ngao hấp Thái": ngao trắng hay ngao sần.
3. **Tách mực ống** thành hai quy cách theo cỡ.
4. **Dòng giá cũ của `haisantrungnam` và `gofood`** đang nằm trong repo công khai từ lượt trước. Chọn giữ hay gỡ khỏi file; gỡ không xóa được lịch sử Git.
