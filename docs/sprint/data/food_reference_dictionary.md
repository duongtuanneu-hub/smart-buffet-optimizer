# Từ điển dữ liệu: food_reference.csv

File [food_reference.csv](food_reference.csv): 30 dòng, 23 cột, UTF-8, ngăn bằng dấu phẩy. Quan sát ngày 2026-12-23. Đây là dữ liệu **đề xuất**, chủ dự án cần kiểm tay trước khi đưa vào demo. Phân tích ở [04](../04_FOOD_DATA_RESEARCH.md).

## Các cột

| Cột | Ý nghĩa | Lưu ý |
| :--- | :--- | :--- |
| `ingredient_id` | Mã duy nhất | SEA, FIS, MEA, VEG, STA, DES, DRI + 2 số |
| `ingredient_name` | Tên tiếng Việt | Ghi cả dạng hàng: sống, hấp sẵn, phi lê |
| `category` | `giap_xac`, `nhuyen_the`, `ca`, `thit`, `rau_nam`, `tinh_bot`, `dimsum`, `trang_mieng`, `do_uong` | Để nhóm món. **Không phải nhãn dị ứng** |
| `alternative_names` | Tên **cụ thể**, ngăn bằng `\|` | Mỗi tên chỉ thuộc một dòng, nên khớp là ra đúng dòng đó |
| `generic_aliases` | Tên **chung**, ngăn bằng `\|`, ví dụ "ghẹ" | Không được tự chọn dòng, xem "Tra tên". Được để trống, không tính vào `missing_fields` |
| `unit` | Đơn vị của ba cột giá | `kg` hoặc `lon` |
| `reference_price` | **Trung vị** các quan sát, làm tròn 1 đồng | Có thể không trùng với giá của cửa hàng nào |
| `price_low`, `price_high` | Giá thấp nhất và cao nhất **đã quan sát** | Không phải khoảng thống kê |
| `currency` | VND | |
| `price_type` | `retail` cho mọi dòng hiện có | Giá trị dự phòng: `wholesale`, `market`, `restaurant` |
| `price_per_kg` | Bằng `reference_price` khi `unit` = `kg` | Trống với lon nước |
| `edible_ratio` | Phần ăn được, trong (0, 1] | Tính trên khối lượng **mua** |
| `edible_ratio_source` | Nguồn, loài trong nguồn | Ghi rõ "loài tương đương" hoặc "theo định nghĩa sản phẩm" |
| `portion_weight_g` | Gam của **một con, lát, viên hoặc hũ**, gồm vỏ | **Không phải một suất buffet** |
| `portion_source` | Cách tính và nguồn | |
| `source_url`, `source_url_2` | Trang đã đọc | Trống URL 2 nghĩa là chỉ có một trang |
| `source_date` | Ngày của giá | Trống ở mọi dòng: xem dưới |
| `observed_date` | Ngày đọc trang | Không thay cho ngày của giá |
| `confidence` | Cao, Trung bình, Thấp | Quy tắc ở dưới |
| `assumptions` | Từng quan sát, phép quy đổi, thứ đã loại | Đọc cột này trước khi dùng số |
| `missing_fields` | Tên các cột đang trống, ngăn bằng `\|` | Script đã so khớp với ô trống thật |

## Quy tắc

1. **Giá:** lấy giá bán đang hiển thị, kể cả khuyến mãi thường. Bỏ giá chỉ xuất hiện trong bài viết cuối trang danh mục, giá "flash sale", giá mua chung và giá chỉ dành cho người nhận tại cửa hàng. Giá gốc bị gạch được ghi trong `assumptions` nếu có.
2. **Một quan sát:** `price_low = price_high = reference_price`. Đọc là "chưa biết khoảng", **không** phải "giá chắc chắn".
3. **Một cửa hàng, nhiều sản phẩm:** vẫn có thấp và cao, nhưng đó không phải nguồn độc lập. `assumptions` ghi tên cửa hàng.
4. **Quy đổi:** giá theo con hoặc quả được đổi ra kg bằng điểm giữa của cỡ ghi trên trang.
5. **`source_date`:** trang bán hàng không ghi ngày. Ba giá thịt lợn có ngày (18/05/2026) được ghi trong `assumptions`, vì giá tham chiếu gộp nhiều nguồn.
6. **Không tìm thấy thì để trống.** Không ghi 0.

7. **"Sống" là phân loại của dự án khi trang không ghi.** `assumptions` của SEA01, SEA03, SEA05 nói rõ nguồn nào không ghi "sống".

## Tra tên

1. So tên món với `ingredient_name` và `alternative_names` trước, ưu tiên tên dài nhất.
2. Nếu chỉ khớp `generic_aliases`: **trả về mọi ứng viên hoặc hỏi dạng hàng, không tự chọn.** Ví dụ "ghẹ" trả SEA03 và SEA04; "cá hồi" trả FIS01 và FIS02.
3. Tên chung chỉ có một dòng (ví dụ "mực", "hàu") vẫn là gợi ý, người dùng xác nhận.
4. Không khớp thì trả "chưa có dữ liệu".

Lý do: nếu tên chung tự trỏ vào hàng sống, giá trị bữa ăn sẽ bị đẩy lên cao. Các tên thêm vào lấy từ kiến thức chung, **không** xem bộ holdout. STA01 là gạo sống nên không có tên "cơm sushi" hoặc "shari".

## Ánh xạ sang nhóm món của AI và engine

`food_group` là nhóm trong bộ dữ liệu ai_menu; `cap_group` theo đề xuất ở [03, mục 6](../03_AI_BENCHMARK_PROTOCOL.md). Chưa được duyệt.

| `category` | Dòng | `food_group` | `cap_group` |
| :--- | :--- | :--- | :--- |
| `giap_xac` | SEA01–06 | `giap_xac` | Giữ nguyên |
| `nhuyen_the` | SEA07–11 | `nhuyen_the` | Giữ nguyên |
| `ca` | FIS01–03 | `ca` | Giữ nguyên |
| `thit` | MEA01–02 | `thit_bo` | Thịt |
| `thit` | MEA03–04 | `thit_heo` | Thịt |
| `thit` | MEA05–07 | `gia_cam` | Thịt |
| `rau_nam` | VEG01–03 | `rau_cu_nam` | Rau |
| `tinh_bot` | STA01 | `tinh_bot` | Cần quyết định; gợi ý: Khác |
| `dimsum` | STA02 | **Cần quyết định**; gợi ý: `mon_phuc_hop` | Cần quyết định; gợi ý: Khác |
| `trang_mieng` | DES01–03 | `trang_mieng` | Cần quyết định; gợi ý: Khác |
| `do_uong` | DRI01 | `do_uong` | Không đưa vào tối ưu |

Há cảo tôm có giáp xác dù nằm ở nhóm nào. Lọc dị ứng phải dựa vào cảnh báo dị ứng, không dựa vào nhóm.

## Mức tin cậy

Theo thang ở [05, mục 5](../../research/05_DATA_STRATEGY.md), tính cho **cả dòng**, không chỉ giá:

- **Cao:** ít nhất 2 nơi bán, lệch không quá ±20% so với tham chiếu, và phần phục vụ đếm được mà không cần quy đổi cỡ. Chỉ có lon nước ngọt. Hàu, nghêu và sashimi có giá sát nhau nhưng khối lượng lấy từ cỡ hàng bán lẻ, chưa cân món thật, nên chỉ ở mức Trung bình.
- **Trung bình:** có giá đọc trong ngày, có nguồn tỷ lệ ăn được, có nguồn khối lượng một đơn vị.
- **Thấp:** thiếu một trong các điều trên, hoặc là sản phẩm thay thế, món phức hợp, hoặc tỷ lệ ăn được áp cho hàng đã nấu (SEA04, SEA06).

"Trung bình" không có nghĩa là đã biết khối lượng suất buffet.

## Bốn loại giá không được trộn

| Loại | Ví dụ | Trong CSV |
| :--- | :--- | :--- |
| Giá mua nguyên liệu | Cá hồi phi lê 745.000đ/kg | `reference_price` |
| Giá bán lẻ hàng đã sơ chế | Sashimi cắt sẵn 1.430.000đ/kg | `reference_price`, dòng riêng |
| Giá trị một phần ăn | Giá/kg × gam mua của phần | Không lưu, phải tính |
| Giá bán tại nhà hàng | Nước ngọt 35.000đ/lon | Chỉ ghi chú, không dùng để tính |

File không có thông tin để kết luận món nào phù hợp với người dị ứng.
