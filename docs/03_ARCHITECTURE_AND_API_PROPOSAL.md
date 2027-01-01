# 03 — Kiến trúc và API

**PO đã duyệt ngày 2026-12-25, kèm điều kiện (D-53 đến D-60).** Tên file giữ nguyên để không hỏng liên kết. Chi tiết từng trường nằm trong OpenAPI tại `/docs` khi chạy ứng dụng; tài liệu này chỉ ghi phần quan trọng. Thay cho [nháp API cũ](sprint/06_API_CANDIDATES_DRAFT.md).

[Thiết kế hệ thống](system-design-smart-buffet-optimizer.md) mô tả kiến trúc đích và lộ trình đã duyệt theo D-87 và D-88. Bảng dưới đây ghi hợp đồng hiện hành. R3a giữ 14 thao tác trên 12 đường dẫn. Hai thao tác `menu-imports` ở mục 5.2 của thiết kế chưa được triển khai và chờ duyệt API riêng.

## 1. Kiến trúc

[Sơ đồ phụ thuộc](../backend_core/README.md#cấu-trúc) ghi rõ các lớp của từng module. Trong `modules/menu`, router nhận và trả dữ liệu theo schema. Service gọi interface `RestaurantRepository` cho cả đọc và ghi. Optimizer chỉ dùng phần đọc `RestaurantReader.get`. Cả hai vé và kết quả tham chiếu được tính trên cùng một lần đọc.

| Việc | Cách làm | Quyết định |
| :--- | :--- | :--- |
| Lưu trữ | SQLite, thư viện `sqlite3` có sẵn. SQL của thực đơn nằm sau interface ở `modules/menu/repository.py`. Hai kho dùng chung mã SQLite và migration trong `core/` | D-53 |
| Ghi dữ liệu | Đọc, sửa, ghi trong một transaction giữ khóa ghi, nên hai lần sửa cùng lúc không đè nhau | D-53 |
| Phiên bản database | Mỗi thay đổi cấu trúc là một file SQL đánh số, chạy trọn vẹn hoặc không chạy. File đã có không bao giờ bị xóa hay làm lại | D-53 |
| Hồ sơ người ăn | Chỉ nằm trong thân request | D-56 |
| Ai gọi được | Chỉ máy này. Từ chối địa chỉ ngoài loopback, tên miền lạ và yêu cầu ghi từ website khác | D-56 |
| Tham số bộ tính | Một file `modules/optimizer/engine/domain/policy.py`, ghi rõ là tạm | D-60 |

Chuyển sang PostgreSQL nghĩa là viết một lớp khác có cùng bốn hàm và bộ migration của nó.

## 2. Endpoint

Tiền tố `/api/v1`.

| Method | Đường dẫn | Việc | Trạng thái |
| :--- | :--- | :--- | :--- |
| GET | `/health` | Ứng dụng còn chạy không | Có |
| GET | `/restaurants` | Danh sách | Có |
| POST | `/restaurants` | Tạo nhà hàng | Có |
| GET | `/restaurants/{id}` | Hạng vé và thực đơn, kèm nguồn giá | Có |
| POST | `/restaurants/{id}/tiers` | Tạo hạng vé | Có |
| POST | `/restaurants/{id}/dishes` | Lưu các món đã xem trước hoặc nhập tay; tất cả hoặc không gì cả | Có |
| PATCH | `/restaurants/{id}/dishes/{dish_id}` | Sửa món (D-33) | Có |
| DELETE | `/restaurants/{id}/dishes/{dish_id}` | Xóa món (D-33) | Có |
| PUT | `/restaurants/{id}/dishes/{dish_id}/allergens/{group}` | Ghi câu trả lời của nhà hàng | Có |
| POST | `/menu-previews/csv` | Đọc thử CSV, chưa lưu | Có |
| POST | `/menu-previews/text` | Đọc văn bản dán vào | Chờ P-11 |
| POST | `/menu-previews/url` | Đọc từ một website (D-31) | Chờ P-12 |
| POST | `/advice` | Kết luận, thực đơn, cách ăn khác, câu hỏi, giải thích | Có |
| POST | `/evaluations` | Kết quả cả ba cách ăn, không kèm câu hỏi và giải thích; đủ nhanh cho slider sức ăn (D-32) và chỉnh sao từng món (D-50) | Có |
| POST | `/comparisons` | So hai hạng vé (D-34) | Có |
| POST | `/what-ifs` | Thử thay đổi mà không lưu | Có |

`GET /restaurants` có `limit` (1 đến 100, mặc định 20) và `offset`, trả thêm `total`.

Các endpoint tính toán dùng `POST` để dị ứng không nằm trên URL hay log.

### Nhập trùng món (D-57)

Trùng nghĩa là cùng tên, không phân biệt hoa thường và khoảng trắng. Mỗi món gửi lên có `on_duplicate`:

| Giá trị | Kết quả khi nhà hàng đã có món đó |
| :--- | :--- |
| `report` (mặc định) | Trả 409 `duplicate_dishes`, không lưu món nào. Danh sách ghi món cũ, các trường sẽ đổi và các câu trả lời dị ứng sẽ mất hiệu lực |
| `skip` | Giữ nguyên món cũ |
| `update` | Sửa món cũ. Ô bỏ trống giữ giá trị cũ; không gỡ món khỏi hạng vé nào |
| `create` | Tạo món khác, phải có `new_name` chưa dùng |

Đổi tên hoặc nhóm món thì mọi câu trả lời "không có" và "không rõ" mất hiệu lực, phải hỏi lại; "có" luôn được giữ (D-58). Giao diện và CLI gửi `asked_name` và `asked_group` của món lúc hỏi. Service kiểm tra cả hai trong cùng giao dịch với lần ghi. Nếu tên sau chuẩn hóa hoặc nhóm đã đổi, API trả 409 và không ghi. Hai trường này vẫn tùy chọn để giữ hợp đồng cũ. Server chỉ đối chiếu được trường mà client gửi.

### Giá món và giá chế biến sẵn

`price_per_kg` và `precooked_price_per_kg` là hai dữ kiện riêng: đổi giá này không đụng tới giá kia. Áp dụng cho cả `PATCH` lẫn nhập món.

| Gửi trong `PATCH` | Kết quả |
| :--- | :--- |
| Không có trường đó | Giữ nguyên giá trị, nguồn, độ tin cậy và ngày |
| Số bằng giá đang có | Giữ nguyên nguồn |
| Số khác | Lưu là giá bạn nhập, độ tin cậy thấp. Nguồn cũ bị bỏ vì nguồn đó không nói con số mới |
| `null` | Xóa có chủ đích. Chỉ với `price_per_kg`, `precooked_price_per_kg`, `portion_g`, `max_portions`; trường khác trả 422 |

Khi nhập món với `update`, `null` hay bỏ trống đều là giữ giá trị cũ. Món chỉ có giá chế biến sẵn mà không có `price_per_kg` vẫn tính là chưa có giá.

## 3. Request và response của `/advice`

```json
{
  "restaurant_id": "mau",
  "tier_id": "premium",
  "profile": {
    "capacity_g": 450,
    "allergens": ["crustaceans"],
    "avoided_dish_ids": [],
    "stars": {"muc": 5}
  },
  "style": "balanced",
  "assumptions": {"precooked": false, "max_portions": 3},
  "answered": ["price_includes"]
}
```

- `capacity_g`: 150 đến 800. `stars`: 1 đến 5 cho từng món (D-50), món không nhắc tới là 3.
- `style`: `max_value`, `balanced`, `personalized`; bỏ trống thì dùng `balanced` (D-49).
- `assumptions`: có thể bỏ.
- `answered` gồm các câu hỏi chung đã trả lời trong phiên về chế biến (`precooked`), số phần (`portion_limit`) và nội dung giá vé (`price_includes`). API loại chủ đề đã gửi khỏi danh sách câu hỏi ở request hiện tại, kể cả khi giả định tính toán không đổi. Khi bỏ câu trả lời, gửi lại danh sách đã rút gọn. Không thể dùng trường này để bỏ qua xác minh dị nguyên.

Câu trả lời về dị ứng được ghi bằng `PUT .../allergens/{group}`, sau đó gọi lại `/advice` để có thứ tự câu hỏi mới (D-51).

Response giống hệt kết quả của `python3 -m app evaluate --json`. Các trường chính:

| Trường | Ý nghĩa |
| :--- | :--- |
| `evaluation.verdict` | `worth_it`, `leaning_worth_it`, `leaning_not_worth_it`, `not_worth_it`, `insufficient_data` |
| `restaurant.is_sample` | Dữ liệu mẫu, giao diện phải nói rõ |
| `evaluation.gaps` | Vì sao chưa kết luận được |
| `evaluation.provisional` | `true` khi chưa đủ dữ liệu: các số bên dưới chỉ tính trên món đủ thông tin, không được trình bày như kết quả |
| `evaluation.reference_value` | Giá trị thấp, cơ sở, cao. `null` khi chưa có món nào dùng được, không phải 0 |
| `evaluation.margin`, `break_even_g`, `sensitivity` | Chênh lệch, điểm hòa vốn, mức đổi giá làm đổi kết luận. Kết luận sau khi đổi giá có thể là `insufficient_data`. `sensitivity` là `null` khi `provisional`. Khi món chưa rõ về dị ứng có thể làm đổi kết luận sớm hơn, phần trăm là `null` và kết luận sau khi đổi giá là `insufficient_data` |
| `evaluation.menu` | Món, số phần, gram, giá trị, nguồn giá, độ tin cậy |
| `evaluation.not_usable` | Món bị loại và lý do |
| `evaluation.first_break_even_g` | Điểm hòa vốn đầu tiên, chỉ hiện trong phân tích chuyên sâu; `break_even_g` là điểm ổn định (D-48) |
| `other_styles` | Kết luận, giá trị, khoảng, điểm hòa vốn của hai cách ăn còn lại. Giá trị cao nhất đứng đầu để đối chiếu, trừ khi đang chọn chính nó (D-49). Các số là `null` khi cách ăn đó chưa đủ dữ liệu |
| `questions` | Câu hỏi cho nhà hàng, câu ảnh hưởng nhất đứng đầu. Giao diện hiện câu đầu, gập các câu còn lại (D-35, D-51) |
| `not_chosen` | Giá trị đổi bao nhiêu nếu bắt buộc có món đó |

`/comparisons` và `/what-ifs` trả hai `evaluation` như trên, kèm `reference`: cùng phép tính theo Giá trị cao nhất, `null` khi đang chọn chính nó (D-49).

## 4. Lỗi

```json
{"error": {"code": "validation_error", "field": "profile.capacity_g", "message": "must be at least 150"}}
```

| HTTP | Khi nào |
| :--- | :--- |
| 400, 405 | Request không đọc được, sai method |
| 403 | Từ máy khác, qua proxy có tự khai (`Forwarded`, `X-Forwarded-For`), tên miền lạ, hoặc yêu cầu ghi từ website khác. Khi bật [gateway](../gateway/README.md), Nginx còn trả 429, 502 và 504 |
| 404 | Không có nhà hàng, hạng vé hoặc món |
| 409 | Trái với điều đã ghi: báo "không có" cho chất mà món đã biết là có, trùng tên, nhập trùng món |
| 413, 415 | File quá 2 MB, sai loại |
| 422 | Dữ liệu sai quy tắc |
| 500 | Lỗi không lường trước; không nói gì về nội dung đã gửi |
| 503 | Kho bận hoặc hết thời gian chờ ở bước đọc thực đơn hoặc ghi câu trả lời (`storage_busy`, `Retry-After: 1`), hoặc kho không khả dụng (`storage_unavailable`). Không trả chi tiết nội bộ của DB. |

- Lỗi không bao giờ lặp lại giá trị người dùng gửi, vì đó có thể là thông tin dị ứng. Tên trường lạ cũng không được nhắc lại.
- "Chưa đủ dữ liệu" và "Không đáng" là kết quả bình thường, trả 200.

## 5. Điểm PO nên biết

- **Câu trả lời dị ứng dùng chung:** không có tài khoản thì câu trả lời ghi vào một nhà hàng sẽ áp dụng cho mọi người dùng ứng dụng đó. Chấp nhận được khi chạy trên máy cá nhân; trước khi mở công khai phải chốt cùng P-29 và P-32.
- **Chưa có quyền sửa dữ liệu:** các endpoint `POST`, `PATCH`, `PUT`, `DELETE` không có đăng nhập. Chỉ an toàn khi ứng dụng chạy cục bộ.
- **D-51 thử từng món và tất cả cùng lúc,** không thử mọi nhóm món vì số tổ hợp quá lớn.

## 6. Bước tiếp theo

1. Giao diện web, sau khi chốt P-28 và P-37.
2. Đọc văn bản và URL, AI local, sau khi chốt P-11 và P-12.
3. Mở công khai: cần đăng nhập, quyền sửa dữ liệu, nơi chạy (P-29) và quyết định mới thay D-56.
