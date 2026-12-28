# Kiểm tra dữ liệu đầu vào của 28 món demo

Quan sát ngày 2026-12-28, do AI thu thập, PO chưa duyệt. Dữ liệu ở [data/](data/), cách đọc ở [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

**Kết luận chính**

- Chỉ **2 trong 28** món có giá đạt mức VERIFIED: tôm sú và ba chỉ bò.
- **5 món có giá mâu thuẫn** giữa các nơi bán: ghẹ, cua, mực, cá hồi, sườn heo.
- **Cả 28 giá trị `portion_g` là giả định của sản phẩm.** Không có nguồn nào cho biết khối lượng một phần buffet.
- Không có `edible_ratio` nào đạt VERIFIED.

## Định nghĩa

| Trạng thái | Điều kiện |
| :--- | :--- |
| VERIFIED | Giá: ít nhất 3 `seller_group` đọc trên trang, cùng dạng hàng, cỡ gần nhau, mọi nhóm lệch không quá ±20% so với trung vị, và giá demo cũng nằm trong ±20%. Tỷ lệ ăn được: ít nhất 3 nguồn cùng loài, lệch không quá ±20% |
| ESTIMATED | Có nguồn đã đọc nhưng chưa đủ điều kiện trên, gồm cả trường hợp dùng loài thay thế hoặc suy theo định nghĩa sản phẩm |
| ASSUMED | Con số do sản phẩm tự đặt, không có nguồn |
| MISSING | Không có số trong `demo_catalog.json` |
| CONFLICTING | Các nguồn so sánh được lệch quá ±20%, hoặc hai file của dự án ghi khác nhau |

Dòng có ghi chú `KHÔNG TÍNH` không được đếm. Trung vị tính theo từng nhóm trước.

## Theo từng món

`precooked_price` chỉ có ở ghẹ và cua, đều ESTIMATED. 26 món còn lại là MISSING, tức catalog không có trường này. `portion_g` là ASSUMED ở cả 28 món.

| Món | Giá | `edible_ratio` | Lý do và quan sát |
| :--- | :--- | :--- | :--- |
| tom-su | VERIFIED | ESTIMATED | VERIFIED chỉ đúng khi không tính PH005 (680.000, cao hơn trung vị 22%). 550.000-650.000đ/kg ở 3 nơi mới (PH001-003), demo 598.000. Tỷ lệ 0,45 khớp khoảng 0,44-0,515 suy từ phế phẩm tôm (YC001, YH001) |
| ghe | CONFLICTING | ESTIMATED | Cỡ 3-4 con/kg: 599.000-890.000 (PC008, PC009, PH009). Demo 769.000, trung vị nơi mới 680.000. Giá hấp sẵn từ một shop (PC010). Tỷ lệ: một nguồn, đúng loài (YC002) |
| cua | CONFLICTING | CONFLICTING | 550.000-900.000 (PC011-013, PH019, PH023-024). Demo 698.000, trung vị nơi mới 680.000. Giá hấp sẵn từ một shop, hết hàng lúc xem (PC014). Tỷ lệ demo 0,30, food_reference 0,25 (YC003) |
| hau | ESTIMATED | ESTIMATED | 2 nơi, 89.000 và 96.255 (PC020-021). Ba nơi mới không ghi rõ đơn vị (PH033-035). Tỷ lệ từ MEXT, loài hàu của món chưa rõ (YC005) |
| oc-huong | ESTIMATED | CONFLICTING | Cỡ 50-60 con/kg: 549.000-599.000, chỉ 2 nơi (PC023, PH037). Trung vị nơi mới 480.000 do nhiều hàng cỡ nhỏ. Tỷ lệ demo 0,45 từ loài thay thế, nghiên cứu đúng loài ghi 0,30-0,40 (YC006, YH002) |
| ngao | ESTIMATED | CONFLICTING | Demo dùng ngao sần loại đắt. 2 nơi: 269.000 và 329.000 (PC025, PH050). Tỷ lệ: xem nghêu |
| ngheu | ESTIMATED | CONFLICTING | 2 nơi, 78.333 và 89.000 (PC026-027). Tỷ lệ demo 0,35, nghiên cứu cùng chi cho cận trên khoảng 0,26 (YC007-008, YH004) |
| muc | CONFLICTING | ESTIMATED | 232.941-838.950, khác cỡ, dạng và cách bắt (PC015-019, PH044-045, PH047-049). Demo 498.000, trung vị nơi mới 374.500. Tỷ lệ từ loài thay thế (YC004) |
| ca-hoi | CONFLICTING | ESTIMATED | Hàng cắt sẵn: 1.290.000-1.566.667 ở nơi cũ, 779.000-859.000 ở một nơi mới (PC028-030, PH060-061). Demo 1.290.000. Tỷ lệ theo định nghĩa sản phẩm |
| ca-ngu | ESTIMATED | ASSUMED | Saku: 463.333 và 360.000 (PC036, PH066). Hàng khối ướp mát 529.000 là quy cách khác (PH067). Demo ghi tỷ lệ 1,0 nhưng food_reference để trống |
| ba-chi-bo | VERIFIED | ESTIMATED | Cắt lát, 4 nhóm, 298.000-405.560 (PC037-039, PH068, PH070-071). Demo 365.400. Tỷ lệ MEXT (YC009) |
| ba-chi-heo | ESTIMATED | ESTIMATED | 119.000-209.000 (PC040-043, PH072-073). Hai giá đọc qua báo tháng 5/2026. Tỷ lệ MEXT (YC010) |
| suon-heo | CONFLICTING | ESTIMATED | 130.500-281.000 (PC044-046, PH074-075). Nguồn ghi trong demo cũng khác food_reference, xem dưới. Tỷ lệ từ USDA trích lại (YC017) |
| canh-ga | ESTIMATED | ESTIMATED | 2 nhóm, 99.000-113.900 (PC051-053, PH077). Tỷ lệ MEXT (YC012) |
| uc-ga | ESTIMATED | ESTIMATED | 3 nhóm, 78.000-110.000, lẫn hàng có da và không da (PC047-050, PH076). Tỷ lệ MEXT (YC011) |
| rau-muong | ASSUMED | ESTIMATED | Demo tự đặt 40.000, trong khi food_reference có 21.250 từ 2 nơi (PC058-059). Tỷ lệ cho rau đã nhặt (YC015) |
| rau-cu | ASSUMED | ASSUMED | Không có nguồn, chưa rõ gồm rau gì |
| nam-kim-cham | ESTIMATED | ESTIMATED | 2 nhóm, 60.000-99.333, khác xuất xứ (PC054-056). MEXT (YC013) |
| cai-thao | ESTIMATED | ESTIMATED | Một nơi (PC057). MEXT (YC014) |
| com-rang | ASSUMED | ASSUMED | Không có nguồn. Giá gạo sống không dùng thẳng cho cơm được |
| mi-xao | ASSUMED | ASSUMED | Không có nguồn |
| ha-cao | ESTIMATED | ESTIMATED | Một nơi (PC060). Tỷ lệ theo định nghĩa sản phẩm |
| banh-bao | MISSING | ASSUMED | Demo không có giá |
| banh-flan | ESTIMATED | ESTIMATED | Một chuỗi, 4 sản phẩm (PC061-064). Tỷ lệ theo định nghĩa sản phẩm |
| dua-hau | ESTIMATED | ESTIMATED | 2 nhóm, 14.000-28.800 (PC065-068). MEXT (YC016) |
| kem | ESTIMATED | ESTIMATED | Một chuỗi, 2 nhãn khác loại (PC069-070). Tỷ lệ theo định nghĩa sản phẩm |
| chao-tom | MISSING | ASSUMED | Demo không có giá. Tỷ lệ 1,0 đáng ngờ vì lõi mía không ăn |
| chao-tom-hum | MISSING | ASSUMED | Demo không có giá. Giá tôm hùm xanh đã có (PH029-030) nhưng không biết lượng tôm trong cháo |

## Độ phủ

| Đầu vào | VERIFIED | ESTIMATED | ASSUMED | MISSING | CONFLICTING |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Giá | 2 | 14 | 4 | 3 | 5 |
| Giá hàng hấp sẵn | 0 | 2 | 0 | 26 | 0 |
| `portion_g` | 0 | 0 | 28 | 0 | 0 |
| `edible_ratio` | 0 | 17 | 7 | 0 | 4 |

- Giá: 128 dòng, gồm 70 calibration (7 nhóm) và 58 holdout (11 nhóm). Hai tập không có nhóm chung. 16 dòng holdout không được tính. Thêm 19 dòng của hai nơi bán có điều khoản hạn chế sao chép đã được gỡ; mã của chúng không dùng lại.
- Tỷ lệ và khối lượng: 26 dòng, gồm 18 calibration và 8 holdout. 4 dòng holdout chỉ là snippet.
- Buffet: 17 giá vé. 8 giá đọc trên trang chính thức của Sen Tây Hồ, 9 giá từ một trang du lịch.
- `portion_g` có vài chỗ dựa để đoán: 38 g là một con tôm sú cỡ 24-28 con/kg, 125 g là nửa con ghẹ 250 g, 60 g là ba viên há cảo. Số con hoặc số viên trong một phần vẫn là giả định.

## Mâu thuẫn trong file của dự án

1. **Cua:** `edible_ratio` là 0,30 ở demo và 0,25 ở food_reference. food_reference ghi 0,30 là số của cua tuyết và cua hoàng đế. Dùng 0,30 làm lượng thịt cua cao hơn 20% so với 0,25.
2. **Cá ngừ:** demo dùng 1,0, food_reference cố ý để trống.
3. **Sườn heo:** cùng giá 176.190, nhưng demo ghi vietnambiz.vn ngày 30/06/2026, còn food_reference ghi Hà Hiền ngày 18/05/2026 qua báo Lâm Đồng. Link demo chỉ trỏ về trang chủ nên chưa kiểm được.
4. **Rau muống:** demo tự đặt 40.000, gần gấp đôi food_reference (21.250).
5. **Cách chọn giá không thống nhất:** 8 món hải sản dùng giá của một shop (haisanbiendong), các món khác dùng trung vị. Với tôm sú, demo là 598.000, trung vị food_reference là 544.500.

## Trang đã bỏ qua hoặc không dùng được

| Trang | Lý do |
| :--- | :--- |
| fao.org, core.ac.uk, daf.qld.gov.au, ars.usda.gov | Trả 403, không thử cách khác |
| foodbuyingguide.fns.usda.gov, chohaisan.vn, ejabf.journals.ekb.eg | Không phản hồi |
| epubs.icar.org.in | Tải được PDF nhưng không trích được bảng số |
| fisherybulletin.nmfs.noaa.gov | Link chuyển hướng về trang chủ |
| lottemart.vn, topsmarket.vn, meatdeli.com.vn, shop.meatdeli.com.vn, maisonsen.vn | Trang đọc được nhưng không có giá trong nội dung |
| haisanlocbien.vn, haisantuoisonghanoi.vn | Đã ghi số liệu, nhưng đa số không tính: thiếu đơn vị hoặc tự mâu thuẫn |

Không tìm thấy trang nào nêu giới hạn món theo người, hay khối lượng một phần buffet.

## Giới hạn

- Trang được đọc qua công cụ tóm tắt tự động, không phải người đọc trực tiếp. Nên mở lại vài link trước khi dùng số để ra quyết định.
- Chưa kiểm riêng `robots.txt` và điều khoản của từng trang. Chỉ bỏ qua các trang từ chối truy cập.
- Đa số trang không ghi ngày của giá. Chỉ Hải Sản 24H ghi ngày cập nhật, trong tháng 10/2026.
- Nhiều giá của Hoàng Gia đọc ở trang danh mục không ghi đơn vị; đơn vị kg là suy luận, trừ tôm sú.
- Tính độc lập dựa trên tên miền và thương hiệu. Chỉ cặp Hải Sản 24H và 24h Seamart đã đối chiếu: khác mã số thuế và địa chỉ.

## Nên cải thiện trước

1. **`portion_g` của hải sản:** cân thật vài phần tại quán. Đây là đầu vào nhân thẳng vào giá trị và hiện không có nguồn.
2. **Cá hồi:** giá demo cao hơn nơi mới khoảng 55%. Cần chọn quy cách rồi lấy lại giá.
3. **Cua, ghẹ, mực, ốc hương:** định nghĩa cỡ và dạng hàng cho từng món, rồi mới chọn giá.
4. **Tỷ lệ của cua, ốc hương, nghêu:** các nguồn cùng loài hoặc cùng chi đã đọc được đều thấp hơn số demo.
5. **Rau muống và nguồn của sườn heo:** sửa được ngay từ dữ liệu đã có.
