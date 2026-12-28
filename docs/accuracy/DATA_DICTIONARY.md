# Từ điển dữ liệu: bằng chứng đầu vào

Ba file trong [data/](data/), UTF-8, ngăn bằng dấu phẩy. Chỉ ghi số liệu và link, không chép nội dung trang. Dữ liệu chưa được PO duyệt (P-27). Kết luận theo từng món ở [DATA_AUDIT.md](DATA_AUDIT.md).

## Quy tắc chung

1. Một dòng là một quan sát. Không ghi trung bình.
2. Không trộn giá bán lẻ, giá sỉ và giá món ở nhà hàng. Hiện chỉ có `retail`.
3. Không gộp các quy cách khác nhau: sống, ướp, đông lạnh, chín; cỡ con; phi lê và nguyên con.
4. `collection` tách hai tập. Benchmark so tập đầu với tập sau, nên không được trộn:
   - `calibration`: đã dùng cho `food_reference.csv` hoặc `demo_catalog.json`.
   - `holdout`: đọc ngày 2026-12-28, từ nơi bán hoặc nguồn chưa dùng trước đó. Nơi bán cũ thì quan sát mới vẫn là `calibration`.
5. Ghi chú bắt đầu bằng `KHÔNG TÍNH:` nghĩa là giữ lại để tham khảo nhưng **không** đếm vào số nguồn và không đưa vào benchmark. Lý do thường gặp: trang không ghi đơn vị, hoặc tự mâu thuẫn.
6. Ô trống nghĩa là trang không ghi. Không ghi 0.

## price_observations.csv

| Cột | Ý nghĩa và giá trị |
| :--- | :--- |
| `observation_id` | `PC###` là calibration, `PH###` là holdout |
| `ingredient_id`, `ingredient_name` | Theo `food_reference.csv`. Mã mới: SEA12 tôm hùm xanh, SEA13 sò điệp Nhật, SEA14 cồi sò điệp, SEA15 tôm sú hấp, SEA16 nghêu nâu, FIS04 cá ngừ cắt khối |
| `dish_ids` | Món demo có thể dùng, ngăn bằng `\|`; trống nếu chưa có món |
| `form` | `live`, `chilled`, `frozen`, `cooked`, `fillet`, `cut`, `unspecified` |
| `size_grade` | Cỡ như trang ghi |
| `price_type` | `retail`, `wholesale`, `restaurant` |
| `city` | Nơi có cửa hàng; `không rõ` nếu chưa đọc được hoặc là chuỗi nhiều nơi |
| `seller`, `seller_group` | Tên hiển thị; nhóm cùng chủ hoặc cùng thương hiệu. **Đếm độc lập theo `seller_group`** |
| `price_vnd`, `quantity`, `unit` | Giá đang bán cho `quantity` `unit` (`kg` hoặc `g`) |
| `price_per_kg` | Tính từ ba cột trên, làm tròn 1 đồng |
| `conversion_note` | Cách quy đổi, hoặc đơn vị phải suy luận |
| `source_url` | Trang đã đọc |
| `source_date` | Ngày cập nhật giá mà nguồn ghi |
| `observed_date` | Ngày đọc, không thay cho ngày của giá |
| `evidence_level` | `page`: đọc số trên trang. `snippet`: chỉ thấy ở kết quả tìm kiếm, không tính là nguồn |
| `collection`, `note` | Xem quy tắc 4 và 5 |

## yield_observations.csv

| Cột | Ý nghĩa và giá trị |
| :--- | :--- |
| `observation_id` | `YC###` là calibration, `YH###` là holdout |
| `ingredient_id`, `ingredient_name`, `dish_ids`, `source_url`, `observed_date`, `collection` | Như trên |
| `measure` | `edible_ratio`, `cooking_yield`, `portion_weight_g` |
| `value`, `unit` | Tỷ lệ trong (0, 1], hoặc gam |
| `basis` | Số được tính trên khối lượng nào. Đọc cột này trước khi so hai nguồn |
| `species_in_source`, `species_match` | Loài trong nguồn; `same`, `same_genus`, `proxy` |
| `source_name` | Tên nguồn |
| `note` | File này không có `evidence_level`, nên số chỉ thấy ở kết quả tìm kiếm được đánh dấu `SNIPPET, KHÔNG TÍNH LÀ NGUỒN` |

## buffet_facts.csv

`fact_id`, `restaurant`, `city`, `fact_type`, `value`, `unit`, `source_url`, `source_date`, `observed_date`, `evidence_level`, `note`. Ghi chú `BÊN THỨ BA` nghĩa là số không đọc trên trang của nhà hàng. Không ghi giá vốn của nhà hàng.
