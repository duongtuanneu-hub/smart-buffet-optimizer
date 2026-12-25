# 03 — Đề xuất kiến trúc và API

Ngày 2026-12-25. **Đề xuất của AI, chờ PO duyệt.** Duyệt tài liệu này là chốt P-09, P-14, P-15 và P-19 theo cột "Đề xuất" ở mục 1. Phần lõi Python (`backend/`) đã chạy và không phụ thuộc các lựa chọn này.

Thay cho [nháp API cũ](sprint/06_API_CANDIDATES_DRAFT.md) khi được duyệt; đã tính D-30 đến D-35, D-46 và D-48 đến D-52.

## 1. Cần PO chốt

| Mã | Câu hỏi | Đề xuất | Vì sao | Nếu chọn khác |
| :--- | :--- | :--- | :--- | :--- |
| P-09 | Kiến trúc | Một ứng dụng, chia lớp như `backend/` hiện có; mỗi nhóm endpoint một router | Lõi đã tách khỏi web và database, thêm tính năng không phải viết lại | – |
| P-09 | Database | SQLite, dùng `sqlite3` có sẵn của Python | 0 đồng, không cần server, đủ cho giai đoạn đầu. Nơi lưu nằm sau một interface nên đổi sang PostgreSQL chỉ thay một module | PostgreSQL ngay: phải có server, vướng P-29 |
| P-14 | Kiểm thử API khi AI không cài được thư viện | PO cài thư viện một lần vào `backend/.venv`. AI chạy test bằng `TestClient`, không mở cổng mạng. PO tự mở trang `/docs` khi nghiệm thu | Không phải nới quyền sandbox | PO tự chạy mọi test API |
| P-15 | Response Schema | Bắt buộc cho mọi endpoint có nội dung trả về | Hợp đồng rõ, FastAPI tự kiểm và tự sinh tài liệu | – |
| P-19 | Lưu hồ sơ người ăn | Không lưu. Hồ sơ chỉ nằm trong thân request | Dị ứng là thông tin sức khỏe; lưu thì cần tài khoản và bảo vệ | Lưu trên máy người dùng, thuộc phần giao diện |

Thư viện cần thêm: `fastapi`, `uvicorn`, `python-multipart` (nhận file CSV), và `httpx` cho test. Đều là open-source, miễn phí. Phiên bản và license kiểm lại lúc cài.

## 2. Endpoint

Tiền tố `/api/v1`. "Lõi đã có" nghĩa là phần xử lý đã chạy và có test, chỉ thiếu lớp web.

| Method | Đường dẫn | Việc | Lõi |
| :--- | :--- | :--- | :--- |
| GET | `/health` | Ứng dụng còn chạy không | – |
| GET | `/restaurants` | Danh sách | Đã có |
| POST | `/restaurants` | Tạo nhà hàng | Model đã có |
| GET | `/restaurants/{id}` | Hạng vé và thực đơn, kèm nguồn giá | Đã có |
| POST | `/restaurants/{id}/tiers` | Tạo hạng vé | Model đã có |
| POST | `/restaurants/{id}/dishes` | Lưu các món đã xem trước hoặc nhập tay | Chờ P-32 (nhập lại món trùng) |
| PATCH | `/restaurants/{id}/dishes/{dish_id}` | Sửa món (D-33) | Đã có |
| DELETE | `/restaurants/{id}/dishes/{dish_id}` | Xóa món (D-33) | Đã có |
| PUT | `/restaurants/{id}/dishes/{dish_id}/allergens/{group}` | Ghi câu trả lời của nhà hàng | Đã có |
| POST | `/menu-previews/csv` | Đọc thử CSV, chưa lưu | Đã có |
| POST | `/menu-previews/text` | Đọc văn bản dán vào | Chờ P-11 |
| POST | `/menu-previews/url` | Đọc từ một website (D-31) | Chờ P-12 |
| POST | `/advice` | Kết luận, thực đơn, cách ăn khác, câu hỏi, giải thích | Đã có |
| POST | `/evaluations` | Kết quả cả ba cách ăn, không kèm câu hỏi và giải thích; đủ nhanh cho slider sức ăn (D-32) và chỉnh sao từng món (D-50) | Đã có |
| POST | `/comparisons` | So hai hạng vé (D-34) | Đã có |
| POST | `/what-ifs` | Thử thay đổi mà không lưu | Đã có |

Các endpoint tính toán dùng `POST` để dị ứng không nằm trên URL hay log.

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
- `answered`: câu hỏi chung đã hỏi rồi, có thể bỏ. Gồm `precooked`, `portion_limit`, `price_includes`.

Câu trả lời về dị ứng được ghi bằng `PUT .../allergens/{group}`, sau đó gọi lại `/advice` để có thứ tự câu hỏi mới (D-51).

Response giống hệt kết quả của `python3 -m smart_buffet evaluate --json`. Các trường chính:

| Trường | Ý nghĩa |
| :--- | :--- |
| `evaluation.verdict` | `worth_it`, `leaning_worth_it`, `leaning_not_worth_it`, `not_worth_it`, `insufficient_data` |
| `restaurant.is_sample` | Dữ liệu mẫu, giao diện phải nói rõ |
| `evaluation.gaps` | Vì sao chưa kết luận được |
| `evaluation.provisional` | `true` khi chưa đủ dữ liệu: các số bên dưới chỉ tính trên món đủ thông tin, không được trình bày như kết quả |
| `evaluation.reference_value` | Giá trị thấp, cơ sở, cao. `null` khi chưa có món nào dùng được, không phải 0 |
| `evaluation.margin`, `break_even_g`, `sensitivity` | Chênh lệch, điểm hòa vốn, mức đổi giá làm đổi kết luận. Kết luận sau khi đổi giá có thể là `insufficient_data`. `sensitivity` là `null` khi `provisional` |
| `evaluation.menu` | Món, số phần, gram, giá trị, nguồn giá, độ tin cậy |
| `evaluation.not_usable` | Món bị loại và lý do |
| `evaluation.first_break_even_g` | Điểm hòa vốn đầu tiên, chỉ hiện trong phân tích chuyên sâu; `break_even_g` là điểm ổn định (D-48) |
| `other_styles` | Kết luận, giá trị, khoảng, điểm hòa vốn của hai cách ăn còn lại. Giá trị cao nhất đứng đầu để đối chiếu, trừ khi đang chọn chính nó (D-49). Các số là `null` khi cách ăn đó chưa đủ dữ liệu |
| `questions` | Câu hỏi cho nhà hàng, câu ảnh hưởng nhất đứng đầu. Giao diện hiện câu đầu, gập các câu còn lại (D-35, D-51) |
| `not_chosen` | Giá trị đổi bao nhiêu nếu bắt buộc có món đó |

`/comparisons` và `/what-ifs` trả hai `evaluation` như trên, kèm `reference`: cùng phép tính theo Giá trị cao nhất, `null` khi đang chọn chính nó (D-49).

## 4. Lỗi

```json
{"error": {"code": "validation_error", "field": "profile.capacity_g", "message": "must be from 150 to 800"}}
```

| HTTP | Khi nào |
| :--- | :--- |
| 404 | Không có nhà hàng, hạng vé hoặc món |
| 409 | Trái với điều đã ghi, ví dụ báo "không có" cho chất mà món đã biết là có |
| 413, 415 | File quá 2 MB, sai loại |
| 422 | Dữ liệu sai quy tắc |

- Lỗi không bao giờ lặp lại giá trị người dùng gửi, vì đó có thể là thông tin dị ứng. Phải thay cách báo lỗi mặc định của FastAPI.
- "Chưa đủ dữ liệu" và "Không đáng" là kết quả bình thường, trả 200.

## 5. Điểm PO nên biết

- **Câu trả lời dị ứng dùng chung:** không có tài khoản thì câu trả lời ghi vào một nhà hàng sẽ áp dụng cho mọi người dùng ứng dụng đó. Chấp nhận được khi chạy trên máy cá nhân; trước khi mở công khai phải chốt cùng P-29 và P-32.
- **Chưa có quyền sửa dữ liệu:** các endpoint `POST`, `PATCH`, `PUT`, `DELETE` không có đăng nhập. Chỉ an toàn khi ứng dụng chạy cục bộ.
- **D-51 thử từng món và tất cả cùng lúc,** không thử mọi nhóm món vì số tổ hợp quá lớn.

## 6. Thứ tự làm sau khi duyệt

1. Nơi lưu bằng SQLite và lệnh sửa thực đơn.
2. Endpoint đọc và tính toán, rồi endpoint sửa thực đơn.
3. Giao diện web, sau khi chốt P-28 và P-37.
4. Đọc văn bản và URL, AI local, sau khi chốt P-11 và P-12.
