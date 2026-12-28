# Bộ giá tham chiếu V2: quy trình chốt trước khi thu thập

Theo D-65. Viết và commit **trước** khi đọc lại nguồn và trước khi có tập kiểm chứng mới. Sửa quy tắc sau khi thấy kết quả thì phải ghi ở mục 7, kèm lý do, và báo số theo cả hai cách.

## 1. Bốn tập dữ liệu

| Tập | Nội dung | Dùng để |
| :--- | :--- | :--- |
| V1 | `demo_catalog.json` hiện hành | Giữ nguyên trong app. Là mốc so sánh |
| Hiệu chỉnh V2 | 147 dòng ở `price_observations.csv` (`PC`, `PH`), sau khi đọc lại nguồn | Lập V2 |
| V2 | `price_reference_v2.csv` | Đề xuất. App chưa dùng |
| Kiểm chứng V2 | Dòng mới (`PV`), từ nơi bán **không** có trong 20 nhóm nơi bán cũ | So V1 và V2. Không được dùng để lập V2 |

Holdout của lượt trước (`PH`) đã được đọc và đã cho thấy V1 lệch cao, nên không còn dùng làm phép thử công bằng cho V2. Nó chuyển sang tập hiệu chỉnh, và tập kiểm chứng phải thu thập lại từ đầu. Người thu thập không được xem giá V1, V2 và 147 dòng cũ. Người lập V2 chỉ mở tập kiểm chứng sau khi V2 đã commit.

## 2. Quy tắc nhận dòng giá

Áp dụng như nhau cho mọi dòng, mọi nơi bán, cả hiệu chỉnh và kiểm chứng. Dòng không đạt vẫn giữ trong file, kèm mã lý do.

| Mã | Dòng được tính khi |
| :--- | :--- |
| R1 | Số đọc được trên trang của chính nơi bán, có trích nguyên văn chỗ ghi giá. Báo chí và kết quả tìm kiếm không tính |
| R2 | Đơn vị ghi rõ ở trang đó: theo kg, hoặc theo gói có khối lượng tịnh. Đơn vị phải suy luận thì không tính, kể cả khi trang khác cùng nơi bán có ghi |
| R3 | Giá theo con hoặc theo miếng chỉ tính khi trang ghi khoảng khối lượng và cận trên không quá 1,5 lần cận dưới. Quy đổi theo điểm giữa |
| R4 | Trang có đúng một giá bán cho quy cách đó. Giá gạch ngang không gây mâu thuẫn. Nhiều giá mà không rõ giá nào cho cỡ nào thì không tính |
| R5 | Đúng quy cách ở mục 3 |
| R6 | Bán lẻ, tại Việt Nam |

Giá lấy là giá đang bán. Dòng khuyến mãi và dòng hết hàng vẫn tính, có ghi chú. **Không loại dòng vì giá trông cao hay thấp.**

## 3. Quy cách của từng nguyên liệu

Quy cách là giả định về hàng phổ biến ở cửa hàng bán lẻ; không ai xác nhận nhà hàng dùng đúng loại này. Cỡ của một dòng là điểm giữa của khoảng ghi trên trang.

| Mã | Món | Dạng | Cỡ, loại |
| :--- | :--- | :--- | :--- |
| SEA01 | Tôm sú | sống, nguyên con | 20–35 con/kg |
| SEA03 | Ghẹ xanh | sống | 3–5 con/kg |
| SEA05 | Cua thịt | sống | 300–700 g/con |
| SEA04, SEA06 | Ghẹ, cua hấp sẵn | chín, nguyên con | mọi cỡ |
| SEA07 | Mực ống | ướp hoặc đông lạnh, nguyên con, chưa làm sạch | mọi cỡ |
| SEA08 | Hàu | còn vỏ | mọi cỡ |
| SEA09 | Ốc hương | sống | 40–70 con/kg |
| SEA10 | Ngao cỡ lớn | còn vỏ | 10–20 con/kg |
| SEA11 | Nghêu trắng | còn vỏ | từ 40 con/kg |
| FIS01 | Cá hồi sashimi | đã cắt lát | mọi cỡ |
| FIS03 | Cá ngừ sashimi | đã cắt lát hoặc cắt khối ăn sống | mọi cỡ |
| MEA01 | Ba chỉ bò | cắt lát, đông lạnh hoặc mát | nhập khẩu, không phải wagyu |
| MEA03 | Ba chỉ heo | tươi hoặc mát | trong nước |
| MEA04 | Sườn heo | tươi hoặc mát | trong nước, sườn non hoặc sườn |
| MEA05 | Ức gà phi lê | tươi hoặc mát | trong nước |
| MEA06 | Cánh gà | tươi, mát hoặc đông lạnh | nguyên cánh, có thể thiếu đầu cánh |
| VEG01, VEG02, VEG03 | Nấm kim châm, cải thảo, rau muống | tươi | không phải hữu cơ |
| DES02 | Dưa hấu | nguyên quả | ruột đỏ |
| STA02, DES01, DES03 | Há cảo tôm, bánh flan, kem | thành phẩm | mọi cỡ |

Với SEA01, SEA03, SEA05, SEA09, SEA10, trang không ghi cỡ thì dòng **không tính** ở kết quả chính và được tính lại ở phân tích phụ.

## 4. Cách tính V2

1. Mỗi nhóm nơi bán một số: trung vị các dòng đạt của nhóm đó.
2. Giá V2 là trung vị các nhóm, làm tròn 1.000 đ. `low` và `high` là nhóm thấp nhất và cao nhất.
3. Mức bằng chứng: `SUPPORTED` khi có từ ba nhóm; `WEAK` khi có hai; `SINGLE` khi có một; `NONE` khi không có, và V2 để trống chứ không lấy lại số V1.
4. Không nhân hệ số chung, không sửa tay theo từng món.
5. Mỗi dòng V2 ghi phiên bản, quy cách, khu vực, khoảng ngày đọc và mã mọi quan sát đã dùng. Lập bằng script, chạy lại phải ra đúng file.

## 5. So sánh V1 và V2

- Cùng tập kiểm chứng, cùng món. Món chỉ có ở một bộ thì liệt kê riêng, không tính vào chỉ số so sánh.
- Quan sát của mỗi món là trung vị các nhóm nơi bán. MAE, WAPE và bias theo định nghĩa ở [README](README.md). Coverage: tỷ lệ cặp món–nơi bán nằm trong khoảng 0,65–1,5 lần giá.
- Kèm khoảng 95% bằng bootstrap theo nơi bán, và số khi: tính cả dòng không ghi cỡ; tính cả dòng bị loại vì R2, R4; bỏ từng món một.
- Tỷ lệ đổi kết luận: chạy engine với V1 và V2 trên cùng các tình huống mẫu. Đây là mức ảnh hưởng, **không phải** độ đúng.
- Mục tiêu nghiên cứu: WAPE dưới 10%, |bias| dưới 5%. Không đạt thì báo không đạt.
- Dưới 5 món hoặc dưới 3 nơi bán thì ghi NOT MEASURABLE.

## 6. Quyền dữ liệu

Mỗi nơi bán có một dòng ở `source_rights.csv`: `robots.txt` có cho đọc trang đó không, điều khoản nói gì về trích dữ liệu, và kết luận dùng. Trang mà `robots.txt` cấm hoặc điều khoản cấm thu thập thì không đọc nữa, và dòng cũ của nơi đó không được dùng cho V2. Repo chỉ giữ số liệu, link và đoạn trích ngắn quanh giá; không giữ nội dung trang, ảnh hay mô tả.

## 7. Thay đổi sau khi chốt

Ghi ngày 2026-12-28, sau khi đọc lại nguồn, **trước khi lập V2 và trước khi mở tập kiểm chứng**. Người quyết định xem tên, dạng, cỡ và điều khoản; bản in ra để xem không có giá.

1. **Quyền dữ liệu.** `haisantrungnam` yêu cầu xin phép khi sao chép hoặc dùng thương mại; `gofood` cấm sao chép; `bachhoaxanh` ngắt kết nối cả với `robots.txt`. Điều khoản không nhắc tới thu thập tự động, nhưng repo là công khai nên chọn cách thận trọng: không dùng cho V2.
2. **Dạng hàng phải ghi trên trang** (tên, mô tả hoặc chú thích ảnh). Bản cũ suy ra "sống" cho 8 dòng ở `haisanbiendong` và `24hseamart`; các trang này không ghi, nên đổi thành `unspecified`.
3. Giá chỉ có ở bài báo (3 dòng) không đạt R1.
4. Dòng "khác loại" (`type_ok` = no) ghi lý do ở cột `comment`.

V2 tính lại khi bỏ điểm 1 và điểm 2 được ghi ở [báo cáo](PRICE_V2_REPORT.md), để thấy hai lựa chọn này ảnh hưởng bao nhiêu.

Ghi thêm cùng ngày, sau khi V2 đã commit (`db830f8`) và **trước khi in giá của tập kiểm chứng**:

5. Cùng quy tắc quyền dữ liệu: không dùng `haisanxanh` và `akuruhi`, vì điều khoản cấm dùng nội dung cho mục đích thương mại.
6. Ngao cỡ lớn (SEA10) không ghi loài ở mục 3, nên giữ đúng chữ: tính mọi loài đạt cỡ. Tập hiệu chỉnh là ngao sần, tập kiểm chứng là ngao hai cồi và ngao tím, nên món này so khác loài.
7. Nhiều trang không ghi "sống". Các dòng đó bị loại ở kết quả chính; thêm một phân tích phụ có tính chúng.
8. Cá ngừ ghi "cắt lát (sashimi)", cấp đông, được tính là dạng đã cắt, giống khối saku đông lạnh ở tập hiệu chỉnh.

Sau khi đã thấy kết quả:

9. Reviewer độc lập phát hiện phân tích phụ nhận cả dòng phạm thêm quy tắc khác. Đã sửa; kết quả chính không đổi. Trước khi sửa, hai phép "không ghi dạng hàng" và "đơn vị hoặc nhiều giá" in ra V1/V2 là 37,6/29,1% và 41,7/33,0%.
10. Thêm hai phép đo ngoài quy trình: mức lệch giữa các nơi bán, và bỏ hai dòng tranh cãi PV001, PV097. Hai dòng này vẫn ở kết quả chính.
11. Hàu bán theo con được đổi theo điểm giữa của số con/kg, không phải của khối lượng. Tính theo khối lượng thì giá hàu V2 là 94.000 thay vì 96.000.
12. Quy cách ở mục 3 không nói rõ trang phải ghi "cắt lát" với ba chỉ bò, nên mã nhận cả dòng không ghi; giới hạn 40 con/kg của nghêu chưa được mã kiểm tra, hiện không dòng nào bị ảnh hưởng.

Bản v2.1, theo quyết định D-70 đến D-72, **sau khi đã thấy giá của cả hai tập** nên kết quả chỉ mang tính thăm dò:

13. Gỡ hẳn khỏi hai file dữ liệu 19 dòng của `haisantrungnam`, `gofood` (D-72), cùng 12 dòng của `haisanxanh`, `akuruhi` có điều khoản cùng loại. Các dòng này trước đó đã bị loại nên không đổi số nào của V2. Phép thử "lập V2 kèm nơi bán bị loại vì quyền" vì vậy không còn chạy lại được và đã bỏ.
14. Thay điểm 6: SEA10 chỉ nhận ngao sần, SEA11 chỉ nhận ngao trắng, theo tên trên trang. "Nghêu" không ghi thêm gì là `UNKNOWN`. Kết quả: không còn dòng kiểm chứng nào cho cả hai loại.
15. Mực ống lớn: điểm giữa đến 10 con/kg. Mực ống nhỏ: từ 12 con/kg. Ranh giới lấy từ nhãn của nơi bán: `daohaisan` size L 6–10 con/kg và size S 6–8 con/500 g, `ghesong` lớn 4–8 và nhỏ 18–22 con/kg. Dùng điểm giữa đúng như mục 3, nên dòng 8–12 con/kg của `haisan24h` được xếp vào "lớn" dù khoảng của nó chạm ranh giới. Trang không ghi số con nhưng có nhãn "nhỏ", "lớn", "size S", "size L" thì xếp theo nhãn; không có cả số lẫn nhãn thì không tính. Ba dòng mực nhỏ dựa vào nhãn: PC017, PV056, PV058. Báo cáo ghi cả kết quả khi chỉ nhận dòng có số.
16. Món "Ngao hấp Thái", "Nghêu nướng phô mai" và "Mực nướng sa tế" không cho biết loài hoặc cỡ, nên không nhận giá V2.
