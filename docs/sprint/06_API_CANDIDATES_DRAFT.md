# 06 — API Candidates (DRAFT)

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu nghiên cứu lịch sử. Ràng buộc quản trị, giới hạn phạm vi và deadline của giai đoạn đầu **hết hiệu lực** (D-26 đến D-29), phần không còn áp dụng đã được lược bỏ (D-37); xem [DECISIONS](../../DECISIONS.md). Phạm vi hiện hành: [Product Scope](../planning/12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

> **BẢN NHÁP, chưa được chủ dự án duyệt.** Đây không phải API Spec chính thức. Phải cập nhật theo D-30 đến D-35 trước khi dùng cho Phase 2. Ngày: 2026-12-23.

Quy tắc nghiệp vụ (BR), validation (VR), điểm hở (GAP): [07](07_BUSINESS_RULES_DRAFT.md). Test (IT, ER, AL): [08](08_QA_TEST_CATALOG.md). Story (C, I): [planning/04](../planning/04_USER_STORIES_ACCEPTANCE_CRITERIA.md). Lỗ hổng L1–L4 và test thuật toán TV: [05](05_ALGORITHM_VALIDATION.md).

## 1. Tóm tắt

- **18 endpoint ứng viên, 11 trong tập tối thiểu.** Hai endpoint có điều kiện (E10, E17). Năm endpoint có thể gộp hoặc bỏ (E05, E06, E15, E16, E18).
- **Đề xuất:** bắt đầu từ 11 endpoint tối thiểu, đánh dấu **6 endpoint chính**: tạo nhà hàng (E02), tạo hạng vé (E04), lưu món (E11), xem menu (E07), đánh giá vé (E13), ba thực đơn (E14). Phần còn lại ghi "mở rộng nếu kịp".
- Bản nháp đặt tất cả endpoint trong `main.py`. Có tách `APIRouter` hay không thuộc P-09.
- Hồ sơ người ăn, gồm dị ứng, **chỉ nằm trong thân request**. Vì thế các endpoint tính toán dùng `POST` dù không lưu gì.
- Độ nhạy (I4) và câu nên hỏi (I5) nằm trong kết quả của E13, không tách endpoint. Chúng dùng cùng đầu vào, và cùng một lần gọi thì các con số không lệch nhau.

## 2. Entity ứng viên (mức khái niệm, chưa phải thiết kế database)

| Entity | Thông tin chính | Quan hệ | Lưu lại? |
| :--- | :--- | :--- | :--- |
| Nhà hàng | Tên, có phải dữ liệu mẫu không | Có nhiều hạng vé, nhiều món | Có |
| Hạng vé | Tên, giá niêm yết, % phụ thu, % thuế | Thuộc một nhà hàng | Có |
| Món | Tên, khu vực, nhóm món, nhóm tính trần, nguyên liệu chính, loại hàng, khối lượng phần | Thuộc một nhà hàng | Có |
| Món trong hạng vé | Số phần tối đa | Nối món với hạng vé (nhiều – nhiều) | Có |
| Giá nguyên liệu | Giá/kg, loại hàng, tỷ lệ ăn được, URL, ngày, tin cậy | Ghép với món qua nguyên liệu chính | Có, dữ liệu dựng sẵn |
| Xác nhận dị ứng | Một nhóm dị ứng, trạng thái, ngày | Gắn với món, **không** gắn với người | Có |
| Hồ sơ người ăn | Sức ăn, dị ứng, không ăn, số sao | – | **Không** (đề xuất P-19) |
| Bản xem trước | Danh sách món đọc được và lỗi | – | **Không**, client gửi lại khi xác nhận |

## 3. User journey

| # | Ai | Các bước |
| :--- | :--- | :--- |
| J1 | Lan, xem ngay với dữ liệu mẫu | E01 → E03 → E13 → E14 |
| J2 | Minh, nhập nhà hàng mới | E02 → E04 → E08 hoặc E09 → sửa bản xem trước → E11 → E07 |
| J3 | Người dị ứng | E13 ("Chưa đủ dữ liệu", nên hỏi món nào) → hỏi nhà hàng → E12 cho từng món → E13 lại |
| J4 | Lan, phân vân hai hạng vé | E15, hoặc gọi E13 hai lần |

Ở J3, câu trả lời của nhà hàng đi theo ba đường: "không có" và "có" thì lưu qua E12; "không biết" thì gửi trong `unknown_answers` của E13 và **không lưu**.

## 4. Danh sách endpoint

**Tối thiểu** nghĩa là thiếu nó thì không đi hết được J1, J2 hoặc J3. Mọi endpoint có body hoặc tham số đều có thể trả 422; cột "Mã" chỉ ghi các mã khác.

| ID | Method | URL | Mục đích | Story | Mức | Tối thiểu | Mã |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| E01 | GET | `/restaurants` | Danh sách nhà hàng | C1, C2 | Cam kết | **Có** | 200 |
| E02 | POST | `/restaurants` | Tạo nhà hàng | C2 | Cam kết | **Có** | 201, 409 |
| E03 | GET | `/restaurants/{restaurant_id}` | Chi tiết và các hạng vé | C2 | Cam kết | **Có** | 200, 404 |
| E04 | POST | `/restaurants/{restaurant_id}/ticket-tiers` | Tạo hạng vé | C2 | Cam kết | **Có** | 201, 404, 409 |
| E05 | PATCH | `/dishes/{dish_id}` | Sửa một món | C2 | Cam kết, cắt sớm | Không | 200, 404, 409 |
| E06 | DELETE | `/dishes/{dish_id}` | Xóa một món | C2 | Cam kết, cắt sớm | Không | 204, 404 |
| E07 | GET | `/ticket-tiers/{tier_id}/menu` | Menu, giá trị, nguồn, độ phủ | C2, C4, C5 | Cam kết | **Có** | 200, 404 |
| E08 | POST | `/import-previews/file` | Đọc CSV (Excel nếu làm C11) | C3, C4, C11 | Cam kết | **Có** | 200, 413, 415 |
| E09 | POST | `/import-previews/text` | Dán nội dung trang, AI tìm dòng là món | I0, I2, C4 | Cam kết | **Có** | 200 |
| E10 | POST | `/import-previews/url` | Đọc URL được hỗ trợ | I3 | **Có điều kiện** | Không | 200, 502 |
| E11 | POST | `/restaurants/{restaurant_id}/confirm-import` | Kiểm tra lại rồi lưu món, gồm nhập tay | C2, C3 | Cam kết | **Có** | 200, 404 |
| E12 | PUT | `/dishes/{dish_id}/allergen-confirmations` | Ghi câu trả lời của nhà hàng cho một nhóm | C6, I5 | Cam kết | **Có** | 200, 404, 409 |
| E13 | POST | `/evaluate-ticket` | Kết luận, giá trần, hoà vốn, độ nhạy, câu nên hỏi | C6, C7, C8, I4, I5 | Cam kết | **Có** | 200, 404 |
| E14 | POST | `/optimize-menu` | Ba thực đơn tối đa và giải thích | C6, C7, C9, C10 | Cam kết | **Có** | 200, 404 |
| E15 | POST | `/compare-tiers` | So sánh hai hạng vé | C8 | Cam kết | Không | 200, 404 |
| E16 | GET | `/ingredient-prices` | Bảng giá tham chiếu và nguồn | C5 | Tùy chọn | Không | 200 |
| E17 | POST | `/suggest-dish-labels` | AI gợi ý nhóm và nguyên liệu cho món lạ | I0, I1 | **Có điều kiện** | Không | 200 |
| E18 | GET | `/health` | Server chạy, AI có sẵn hay không | C1, I0 | Tùy chọn | Không | 200 |

### Có thể gộp hoặc bỏ

| Endpoint | Cách xử lý | Mất gì |
| :--- | :--- | :--- |
| E05, E06 | Bỏ đầu tiên (thứ tự cắt ở [planning/03](../planning/03_MVP_PRIORITIZATION.md), mục 5) | Muốn sửa món phải nhập lại qua E11, nên **phải chốt GAP-09 trước** |
| E15 | Bỏ, gọi E13 hai lần rồi tự trừ | C8 AC5 không còn là một lần gọi |
| E16 | Gộp vào E07, vốn đã kèm nguồn từng món | Không xem được bảng giá riêng |
| E18 | Bỏ, vì E09 đã trả `ai_status` | Không biết trước AI có chạy không |
| E08, E09, E10 | **Không nên gộp.** E08 nhận file (`multipart/form-data`), hai cái kia nhận JSON | – |

Nhập tay một món là gọi E11 với danh sách một phần tử, nên không cần endpoint riêng.

Nếu I2 không đạt ở cổng G2b, E09 vẫn chạy bằng cách tách mỗi dòng một món, hoặc bằng bộ luật nếu đề xuất ở [03](03_AI_BENCHMARK_PROTOCOL.md) mục 5–6 được duyệt.

## 5. Schema Pydantic ứng viên

Chỉ là bảng trường, chưa phải code. Tiền trả về là số nguyên đồng, chỉ làm tròn **khi hiển thị**; so sánh dùng số chưa làm tròn.

### Danh sách giá trị cho trước

| Tên | Giá trị |
| :--- | :--- |
| `Verdict` | `worth_it`, `leaning_worth_it`, `leaning_not_worth_it`, `not_worth_it`, `insufficient_data` |
| `AllergenGroup` | 14 nhóm EU: `crustaceans`, `molluscs`, `fish`, `eggs`, `milk`, `gluten`, `peanuts`, `soybeans`, `nuts`, `sesame`, `celery`, `mustard`, `sulphites`, `lupin` |
| `AllergenStatus` | `contains`, `may_contain`, `unknown`, `not_reported` (người dùng đã xác nhận "không ghi nhận") |
| `DishCategory` | `crustacean`, `mollusc`, `fish`, `meat`, `veg`, `other`, `unknown` |
| `CapGroup` (ứng viên) | Nhóm dùng cho trần 250 g của engine, tách khỏi `DishCategory` (GAP-18). Danh sách chưa chốt, xem [03](03_AI_BENCHMARK_PROTOCOL.md) mục 6 |
| `ProductForm` (ứng viên) | `live`, `precooked` (hấp sẵn), `chilled` (ướp đá), `frozen`, `unknown` (GAP-17). Có thể hoãn, chỉ ghi câu "tính theo giá hàng sống" |
| `Mode` | `max_value`, `balanced`, `personalized` |
| `ReasonCode` | `contains_allergen`, `may_contain_allergen`, `allergen_unconfirmed`, `avoided`, `missing_value`, `group_cap`, `not_in_best_combination` |
| `AiStatus` | `available`, `unavailable`, `not_used` |
| `Confidence` | `high`, `medium`, `low` |

Không đặt tên giá trị nào là `safe`.

### Request

| Schema | Trường | Kiểu | Ràng buộc |
| :--- | :--- | :--- | :--- |
| `RestaurantCreate` | `name` | str | 1–100 ký tự sau khi bỏ khoảng trắng |
| `TicketTierCreate` | `name` | str | 1–100 ký tự |
| | `list_price` | int | > 0 |
| | `surcharge_percent`, `tax_percent` | float | 0–100, mặc định 0 |
| `DishInput` | `dish_name` | str | 1–200 ký tự |
| | `section`, `main_ingredient` | str hoặc null | – |
| | `category` | `DishCategory` | mặc định `unknown` |
| | `product_form` | `ProductForm` | ứng viên, mặc định `unknown`; khi đó tính theo hàng sống và ghi rõ giả định |
| | `purchased_weight_g` | float hoặc null | > 0; null thì dùng mặc định của nhóm, nhãn "giả định" |
| | `tiers` | List[`TierLink`] | ít nhất 1 |
| `DishUpdate` | các trường của `DishInput` | như trên | đều tùy chọn, có ít nhất một |
| `TierLink` | `tier_id`, `max_portions` | int | `max_portions` ≥ 1 |
| `ImportConfirmRequest` | `items` | List[`DishInput`] | 1–500 |
| `TextPreviewRequest` | `text` | str | 1–20.000 ký tự |
| `UrlPreviewRequest` | `url` | str | xem VR-12 |
| `LabelSuggestionRequest` | `dish_names` | List[str] | 1–50 (đề xuất) |
| `AllergenConfirmationRequest` | `allergen_group` | `AllergenGroup` | đúng một nhóm |
| | `status` | `AllergenStatus` | chỉ nhận `not_reported`, `contains`, `unknown` (`unknown` là rút lại) |
| `DinerProfile` | `capacity_g` | int | 200–900 (khoảng chưa duyệt, GAP-13), mặc định 450 |
| | `allergen_groups` | List[`AllergenGroup`] | mặc định rỗng |
| | `avoided_dish_ids` | List[int] | mặc định rỗng |
| | `avoided_ingredients` | List[str] | mặc định rỗng |
| | `avoided_categories` | List[`DishCategory`] | mặc định rỗng |
| | `preferences` | List[`DishPreference`] | mỗi món tối đa một lần |
| | `preference_strength` | float | 0–2, mặc định 1 |
| `DishPreference` | `dish_id`, `stars` | int | `stars` 1–5; món không khai là 3 |
| `UnknownAnswer` | `dish_id`, `allergen_group` | int, `AllergenGroup` | – |
| `TicketEvaluationRequest` | `tier_id`, `profile` | int, `DinerProfile` | – |
| | `unknown_answers` | List[`UnknownAnswer`] | mặc định rỗng |
| `MenuOptimizationRequest` | `tier_id`, `profile` | int, `DinerProfile` | – |
| | `explain_mode` | `Mode` | mặc định `max_value` (GAP-12) |
| `TierComparisonRequest` | `first_tier_id`, `second_tier_id` | int | phải khác nhau |
| | `profile`, `unknown_answers` | như trên | – |

### Response

| Schema | Dùng ở | Trường chính |
| :--- | :--- | :--- |
| `RestaurantSummary` | E01 (`List`), E02 | `restaurant_id`, `name`, `is_sample` |
| `RestaurantDetail` | E03 | như trên và `tiers: List[TicketTierResponse]` |
| `TicketTierResponse` | E03, E04 | thông tin vé, `payable_price`, `dish_count` |
| `TierMenuResponse` | E07 | `value_coverage_percent`, `items: List[DishDetail]` |
| `DishDetail` | E05, E07 | món, `value: DishValue`, `allergens: List[DishAllergen]` |
| `DishValue` | trong `DishDetail` | `status` (`available` / `missing`), ba mức giá trị, khối lượng, nguồn, ngày, `confidence`; thiếu thì các số là null, **không phải 0** |
| `ImportPreviewResponse` | E08, E09, E10 | `valid_items`, `errors`, `skipped_lines`, `ai_status`; E10 thêm URL và thời điểm lấy |
| `ImportConfirmResponse` | E11 | số món tạo, giữ nguyên, cập nhật; `errors` |
| `AllergenConfirmationResponse` | E12 | trạng thái, `confirmed_on`, `reminder` |
| `TicketEvaluationResponse` | E13 | `summary` (một câu tóm tắt, để đầu tiên; chưa có trong JSON mẫu), `verdict`, `ceiling`, `break_even_weight_g`, `enough_menu`, `sensitivity`, `questions_to_ask`, `notes` |
| `MenuOptimizationResponse` | E14 | `menus: List[SuggestedMenu]`, `selected_reasons`, `not_selected` |
| `TierComparisonResponse` | E15 | `comparable`, `better_tier_id`, `tiers`, `message` |
| `IngredientPriceResponse` | E16 (`List`) | nguyên liệu, giá, URL, ngày, `confidence` |
| `LabelSuggestionResponse` | E17 | `ai_status`, gợi ý kèm nhãn "AI gợi ý, chưa xác nhận" |
| `HealthResponse` | E18 | `status`, `ai_status` |
| `ErrorResponse` | mọi lỗi | `error_code`, `message`, `details: List[ErrorDetail]` |

E06 trả 204 nên không có thân. Nếu L1 được duyệt, E13 thêm trường `is_minimum` (kết luận là "ít nhất"). Nếu L2 được duyệt, E13 thêm `insufficient_reasons: List[str]` để phân biệt "cần hỏi nhà hàng", "nhà hàng không trả lời được" và "thiếu giá trị món". Nếu duyệt đề xuất ở [05](05_ALGORITHM_VALIDATION.md) mục 8, thêm giá niêm yết tối đa nên trả.

**Hai trường ứng viên chưa có trong JSON mẫu:** `product_form` (GAP-17) và `cap_group` (GAP-18). `cap_group` do server suy ra từ nhóm món, client không gửi. `DishCategory` ở trên có 7 giá trị cho gọn; bộ dữ liệu của sprint dùng 15 nhóm, phải thống nhất ở Phase 2.

## 6. JSON mẫu

**Giả định:** giá hải sản là giá hàng **sống**. Nếu ghẹ và cua là hàng hấp sẵn, kết luận đảo chiều (GAP-17).

Số liệu tính lại từ 9 nguyên liệu ở [planning/05](../planning/05_TECHNICAL_FEASIBILITY.md), mục 4, và 2 món rau giả định (80 g, 40.000đ/kg) ở [research/04](../research/04_OPTIMIZATION_ALGORITHMS.md). Tên món và khối lượng phần là **dữ liệu mẫu**. Hạng vé 1 giá thực trả 675.000đ. Hạng vé 2 cùng menu, phụ thu 10%, giá thực trả 742.500đ. Mỗi món tối đa 3 phần.

Mã món: 1 tôm sú, 2 ghẹ, 3 cua, 4 hàu, 5 ốc hương, 6 ngao, 7 mực, 8 cá hồi, 9 sườn, 10 rau muống, 11 rau củ luộc.

### E04 — Tạo hạng vé

Request:

```json
{"name": "Tối cuối tuần", "list_price": 625000, "surcharge_percent": 0, "tax_percent": 8}
```

Response 201:

```json
{
  "tier_id": 1,
  "restaurant_id": 1,
  "name": "Tối cuối tuần",
  "list_price": 625000,
  "surcharge_percent": 0,
  "tax_percent": 8,
  "payable_price": 675000,
  "dish_count": 0
}
```

### E07 — Menu và nguồn giá trị (rút còn một món)

```json
{
  "tier_id": 1,
  "value_coverage_percent": 100,
  "items": [
    {
      "dish_id": 2,
      "dish_name": "Ghẹ hấp",
      "category": "crustacean",
      "main_ingredient": "ghẹ",
      "classification_source": "dictionary",
      "max_portions": 3,
      "value": {
        "status": "available",
        "low": 46861,
        "base": 96125,
        "high": 180234,
        "price_per_kg": 769000,
        "purchased_weight_g": 125,
        "edible_ratio_percent": 35,
        "edible_weight_g": 45,
        "price_source_url": "https://haisanbiendong.vn/",
        "price_observed_on": "2026-12-23",
        "weight_basis": "assumption",
        "confidence": "low"
      },
      "allergens": [
        {"allergen_group": "crustaceans", "status": "contains", "confirmed_on": null}
      ]
    }
  ]
}
```

`edible_weight_g` là 125 × 35% = 43,75, làm tròn tới 5 g gần nhất thành 45. Tin cậy thấp vì khối lượng phần là giả định.

### E08 — Xem trước file

Request là `multipart/form-data` với trường `file`. Dòng 1 là tiêu đề cột nên món đầu tiên ở dòng 2. Response 200:

```json
{
  "source_type": "csv",
  "ai_status": "not_used",
  "total_rows": 4,
  "valid_items": [
    {"source_line": 2, "dish_name": "Tôm sú nướng", "section": "Nướng", "category": "crustacean", "main_ingredient": "tôm sú", "classification_source": "dictionary", "allergen_warnings": ["crustaceans"]},
    {"source_line": 3, "dish_name": "Ghe hấp sả", "section": "Hấp", "category": "crustacean", "main_ingredient": "ghẹ", "classification_source": "dictionary", "allergen_warnings": ["crustaceans"]},
    {"source_line": 5, "dish_name": "Món đặc biệt của bếp", "section": "Nướng", "category": "unknown", "main_ingredient": null, "classification_source": "unknown", "allergen_warnings": []}
  ],
  "errors": [
    {"source_line": 4, "column": "dish_name", "message": "Thiếu tên món."}
  ],
  "skipped_lines": []
}
```

### E09 — Xem trước văn bản dán vào

```json
{"text": "HẢI SẢN HẤP\nGhe hấp sả\nHotline đặt bàn"}
```

Response 200, tên món giữ nguyên chữ "Ghe":

```json
{
  "source_type": "text",
  "ai_status": "available",
  "total_rows": 3,
  "valid_items": [
    {"source_line": 2, "dish_name": "Ghe hấp sả", "section": "HẢI SẢN HẤP", "category": "crustacean", "main_ingredient": "ghẹ", "classification_source": "dictionary", "allergen_warnings": ["crustaceans"]}
  ],
  "errors": [],
  "skipped_lines": [
    {"source_line": 1, "text": "HẢI SẢN HẤP"},
    {"source_line": 3, "text": "Hotline đặt bàn"}
  ]
}
```

### E11 — Xác nhận và lưu

```json
{
  "items": [
    {
      "dish_name": "Ghẹ hấp",
      "section": "Hấp",
      "category": "crustacean",
      "main_ingredient": "ghẹ",
      "purchased_weight_g": 125,
      "tiers": [
        {"tier_id": 1, "max_portions": 3},
        {"tier_id": 2, "max_portions": 3}
      ]
    }
  ]
}
```

Response 200:

```json
{"created_count": 1, "unchanged_count": 0, "updated_count": 0, "dish_ids": [2], "errors": []}
```

### E12 — Ghi câu trả lời của nhà hàng

Gửi tới `/dishes/5/allergen-confirmations`:

```json
{"allergen_group": "crustaceans", "status": "not_reported"}
```

Response 200:

```json
{
  "dish_id": 5,
  "allergen_group": "crustaceans",
  "status": "not_reported",
  "confirmed_on": "2026-12-23",
  "reminder": "Hãy hỏi lại nhà hàng về thành phần và nguy cơ nhiễm chéo."
}
```

### E13 — Đánh giá vé, ăn được mọi món

```json
{
  "tier_id": 1,
  "profile": {
    "capacity_g": 450,
    "allergen_groups": [],
    "avoided_dish_ids": [],
    "avoided_ingredients": [],
    "avoided_categories": [],
    "preferences": [],
    "preference_strength": 1
  },
  "unknown_answers": []
}
```

Response 200:

```json
{
  "tier_id": 1,
  "payable_price": 675000,
  "verdict": "leaning_worth_it",
  "verdict_label": "Nghiêng về đáng",
  "provisional_verdict": null,
  "scenarios_met": 2,
  "near_threshold": false,
  "ceiling": {"low": 426099, "base": 793275, "high": 1487391},
  "break_even_weight_g": 360,
  "enough_menu": {
    "total_retail_value": 677175,
    "total_edible_weight_g": 360,
    "items": [
      {"dish_id": 2, "dish_name": "Ghẹ hấp", "portions": 3, "edible_weight_g": 135, "retail_value": 288375},
      {"dish_id": 3, "dish_name": "Cua hấp", "portions": 3, "edible_weight_g": 90, "retail_value": 209400},
      {"dish_id": 5, "dish_name": "Ốc hương", "portions": 3, "edible_weight_g": 135, "retail_value": 179400}
    ]
  },
  "uncounted_dish_count": 0,
  "notes": [
    "Chỉ xét giá trị nguyên liệu theo giá bán lẻ, nếu ăn theo Max Value.",
    "Hải sản được tính theo giá hàng sống."
  ],
  "sensitivity": {
    "price_change_percent_down": -14.9,
    "verdict_after_down": "leaning_not_worth_it",
    "price_change_percent_up": 58.4,
    "verdict_after_up": "worth_it",
    "top_inputs": [
      {"dish_id": 2, "dish_name": "Ghẹ hấp", "input_name": "price", "base_ceiling_min": 721181, "base_ceiling_max": 865369, "changes_verdict": false},
      {"dish_id": 2, "dish_name": "Ghẹ hấp", "input_name": "edible_ratio", "base_ceiling_min": 723475, "base_ceiling_max": 838723, "changes_verdict": false},
      {"dish_id": 3, "dish_name": "Cua hấp", "input_name": "price", "base_ceiling_min": 740925, "base_ceiling_max": 845625, "changes_verdict": false}
    ]
  },
  "questions_to_ask": [],
  "missing_value_dishes": [],
  "reminder": "Hãy hỏi lại nhà hàng về thành phần và nguy cơ nhiễm chéo."
}
```

### E13 — Dị ứng giáp xác, mới xác nhận ốc hương

```json
{
  "tier_id": 1,
  "profile": {
    "capacity_g": 450,
    "allergen_groups": ["crustaceans"],
    "avoided_dish_ids": [],
    "avoided_ingredients": [],
    "avoided_categories": [],
    "preferences": [],
    "preference_strength": 1
  },
  "unknown_answers": []
}
```

Response 200. Bảy món còn lại chưa xác nhận, nên không có con số nào của chúng xuất hiện:

```json
{
  "tier_id": 1,
  "payable_price": 675000,
  "verdict": "insufficient_data",
  "verdict_label": "Chưa đủ dữ liệu",
  "provisional_verdict": "not_worth_it",
  "scenarios_met": 0,
  "near_threshold": false,
  "ceiling": {"low": 87458, "base": 179400, "high": 336375},
  "break_even_weight_g": null,
  "enough_menu": null,
  "uncounted_dish_count": 7,
  "notes": [
    "Mức tạm tính chỉ dựa trên 1 món mà nhà hàng trả lời là không dùng chất này. Vẫn có thể nhiễm chéo.",
    "Chỉ xét giá trị nguyên liệu theo giá bán lẻ, nếu ăn theo Max Value."
  ],
  "sensitivity": null,
  "questions_to_ask": [
    {"order": 1, "dish_id": 8, "dish_name": "Sashimi cá hồi", "allergen_groups": ["crustaceans"]},
    {"order": 2, "dish_id": 6, "dish_name": "Ngao hấp", "allergen_groups": ["crustaceans"]},
    {"order": 3, "dish_id": 7, "dish_name": "Mực nướng", "allergen_groups": ["crustaceans"]},
    {"order": 4, "dish_id": 9, "dish_name": "Sườn heo nướng", "allergen_groups": ["crustaceans"]},
    {"order": 5, "dish_id": 4, "dish_name": "Hàu nướng", "allergen_groups": ["crustaceans"]},
    {"order": 6, "dish_id": 11, "dish_name": "Rau củ luộc", "allergen_groups": ["crustaceans"]},
    {"order": 7, "dish_id": 10, "dish_name": "Rau muống", "allergen_groups": ["crustaceans"]}
  ],
  "missing_value_dishes": [],
  "reminder": "Hãy hỏi lại nhà hàng về thành phần và nguy cơ nhiễm chéo."
}
```

Thứ tự hỏi ở đây xếp theo mức tăng khi thêm **một** món vào các món đã xác nhận (GAP-08).

### E14 — Ba thực đơn tối đa

```json
{
  "tier_id": 1,
  "profile": {
    "capacity_g": 450,
    "allergen_groups": [],
    "avoided_dish_ids": [],
    "avoided_ingredients": [],
    "avoided_categories": [],
    "preferences": [
      {"dish_id": 2, "stars": 2},
      {"dish_id": 3, "stars": 2},
      {"dish_id": 5, "stars": 1},
      {"dish_id": 6, "stars": 2},
      {"dish_id": 7, "stars": 5},
      {"dish_id": 8, "stars": 5},
      {"dish_id": 9, "stars": 4}
    ],
    "preference_strength": 1
  },
  "explain_mode": "max_value"
}
```

Response 200:

```json
{
  "tier_id": 1,
  "payable_price": 675000,
  "menus": [
    {
      "mode": "max_value",
      "total_retail_value": 793275,
      "difference_from_payable": 118275,
      "total_edible_weight_g": 450,
      "dish_count": 4,
      "category_count": 3,
      "items": [
        {"dish_id": 2, "dish_name": "Ghẹ hấp", "portions": 3, "edible_weight_g": 135, "retail_value": 288375},
        {"dish_id": 3, "dish_name": "Cua hấp", "portions": 3, "edible_weight_g": 90, "retail_value": 209400},
        {"dish_id": 5, "dish_name": "Ốc hương", "portions": 3, "edible_weight_g": 135, "retail_value": 179400},
        {"dish_id": 8, "dish_name": "Sashimi cá hồi", "portions": 2, "edible_weight_g": 90, "retail_value": 116100}
      ],
      "warnings": []
    },
    {
      "mode": "balanced",
      "total_retail_value": 635104,
      "difference_from_payable": -39896,
      "total_edible_weight_g": 450,
      "dish_count": 7,
      "category_count": 4,
      "items": [
        {"dish_id": 1, "dish_name": "Tôm sú nướng", "portions": 1, "edible_weight_g": 15, "retail_value": 22724},
        {"dish_id": 2, "dish_name": "Ghẹ hấp", "portions": 2, "edible_weight_g": 90, "retail_value": 192250},
        {"dish_id": 3, "dish_name": "Cua hấp", "portions": 3, "edible_weight_g": 90, "retail_value": 209400},
        {"dish_id": 5, "dish_name": "Ốc hương", "portions": 2, "edible_weight_g": 90, "retail_value": 119600},
        {"dish_id": 7, "dish_name": "Mực nướng", "portions": 1, "edible_weight_g": 40, "retail_value": 29880},
        {"dish_id": 8, "dish_name": "Sashimi cá hồi", "portions": 1, "edible_weight_g": 45, "retail_value": 58050},
        {"dish_id": 10, "dish_name": "Rau muống", "portions": 1, "edible_weight_g": 80, "retail_value": 3200}
      ],
      "warnings": []
    },
    {
      "mode": "personalized",
      "total_retail_value": 663812,
      "difference_from_payable": -11188,
      "total_edible_weight_g": 450,
      "dish_count": 5,
      "category_count": 3,
      "items": [
        {"dish_id": 1, "dish_name": "Tôm sú nướng", "portions": 3, "edible_weight_g": 45, "retail_value": 68172},
        {"dish_id": 2, "dish_name": "Ghẹ hấp", "portions": 2, "edible_weight_g": 90, "retail_value": 192250},
        {"dish_id": 3, "dish_name": "Cua hấp", "portions": 2, "edible_weight_g": 60, "retail_value": 139600},
        {"dish_id": 7, "dish_name": "Mực nướng", "portions": 3, "edible_weight_g": 120, "retail_value": 89640},
        {"dish_id": 8, "dish_name": "Sashimi cá hồi", "portions": 3, "edible_weight_g": 135, "retail_value": 174150}
      ],
      "warnings": []
    }
  ],
  "explain_mode": "max_value",
  "selected_reasons": [
    {"dish_id": 2, "message": "Ghẹ hấp: khoảng 2136đ cho mỗi gram ăn được."},
    {"dish_id": 3, "message": "Cua hấp: khoảng 2327đ cho mỗi gram ăn được."},
    {"dish_id": 5, "message": "Ốc hương: khoảng 1329đ cho mỗi gram ăn được."},
    {"dish_id": 8, "message": "Sashimi cá hồi: khoảng 1290đ cho mỗi gram ăn được."}
  ],
  "not_selected": [
    {"dish_id": 1, "dish_name": "Tôm sú nướng", "reason_code": "not_in_best_combination", "loss_if_forced": 24352},
    {"dish_id": 4, "dish_name": "Hàu nướng", "reason_code": "not_in_best_combination", "loss_if_forced": 26426},
    {"dish_id": 6, "dish_name": "Ngao hấp", "reason_code": "not_in_best_combination", "loss_if_forced": 53026},
    {"dish_id": 7, "dish_name": "Mực nướng", "reason_code": "not_in_best_combination", "loss_if_forced": 28170},
    {"dish_id": 9, "dish_name": "Sườn heo nướng", "reason_code": "not_in_best_combination", "loss_if_forced": 75757},
    {"dish_id": 10, "dish_name": "Rau muống", "reason_code": "not_in_best_combination", "loss_if_forced": 112900},
    {"dish_id": 11, "dish_name": "Rau củ luộc", "reason_code": "not_in_best_combination", "loss_if_forced": 112900}
  ],
  "reminder": "Hãy hỏi lại nhà hàng về thành phần và nguy cơ nhiễm chéo."
}
```

- `loss_if_forced` là số tiền giảm nếu bắt buộc có ít nhất một phần món đó.
- `total_retail_value` là giá trị bán lẻ. Điểm tối ưu nội bộ là con số khác và không được trộn vào.
- Balanced có hai nghiệm bằng điểm vì hai món rau giống nhau. Mẫu chọn món đứng trước trong menu, theo đề xuất L3.
- Tôm sú (khoảng 1515đ/gram) không được chọn dù cao hơn ốc và cá hồi. Bốn món kia lấp vừa đúng 450 g; thêm một phần tôm 15 g phải bỏ phần khác đáng hơn. Trường hợp này nên có trong phần giải thích kết quả.

### E15 — So sánh hai hạng vé

```json
{
  "first_tier_id": 1,
  "second_tier_id": 2,
  "profile": {
    "capacity_g": 450,
    "allergen_groups": [],
    "avoided_dish_ids": [],
    "avoided_ingredients": [],
    "avoided_categories": [],
    "preferences": [],
    "preference_strength": 1
  },
  "unknown_answers": []
}
```

Response 200:

```json
{
  "comparable": true,
  "better_tier_id": 1,
  "tiers": [
    {"tier_id": 1, "payable_price": 675000, "base_ceiling": 793275, "difference": 118275, "verdict": "leaning_worth_it"},
    {"tier_id": 2, "payable_price": 742500, "base_ceiling": 793275, "difference": 50775, "verdict": "leaning_worth_it"}
  ],
  "message": "Hạng vé 1 có chênh lệch lớn hơn."
}
```

## 7. Quy ước lỗi

Mọi lỗi dùng chung `ErrorResponse`:

```json
{
  "error_code": "validation_error",
  "message": "Dữ liệu gửi lên chưa hợp lệ.",
  "details": [
    {"field": "body.profile.allergen_groups.0", "message": "Giá trị không thuộc danh sách cho phép."}
  ]
}
```

| Mã | Khi nào | `error_code` ví dụ |
| :--- | :--- | :--- |
| 404 | Không có nhà hàng, hạng vé hoặc món | `not_found` |
| 409 | Trùng tên; xác nhận "không ghi nhận" cho món mà tên đã cho thấy có chất đó | `duplicate_name`, `allergen_conflict` |
| 413 | File trên 2 MB | `file_too_large` |
| 415 | Không phải CSV (hoặc Excel khi làm C11) | `unsupported_file` |
| 422 | Sai kiểu, ngoài khoảng, thiếu cột, văn bản quá dài, URL không được hỗ trợ | `validation_error`, `url_not_supported` |
| 502 | Website trả lỗi, quá thời gian, chuyển hướng, hoặc `robots.txt` không cho phép | `source_unavailable` |

**Không phải lỗi, vẫn trả 200:** "Chưa đủ dữ liệu", "Không đáng", không có thực đơn phù hợp, AI không khả dụng, trang chỉ có ảnh.

### Yêu cầu bắt buộc: lỗi 422 không lặp lại giá trị

FastAPI mặc định trả kèm trường `input` chứa giá trị người dùng gửi, tức là có thể lộ thông tin dị ứng. Vì vậy cần một exception handler riêng cho `RequestValidationError`:

1. Chỉ lấy tên trường và loại lỗi, rồi viết `message` từ một bảng câu cố định.
2. Không chuyển tiếp `input`, `ctx` và `msg` gốc. `msg` của validator tự viết có thể chứa giá trị.
3. Tên trường cũng phải kiểm tra: nếu schema cấm trường lạ thì tên trường lạ do người dùng gõ sẽ nằm trong vị trí lỗi. Khi đó chỉ trả tên trường cha.
4. Không ghi thân request vào log, kể cả khi có lỗi 500.

Các điểm về hành vi mặc định dựa trên hiểu biết chung về FastAPI và Pydantic, **chưa chạy thử**. Test: ER-01, ER-02, AL-14.

## 8. Câu hỏi thiết kế cần chốt

PO quyết định khi duyệt API Spec. Cột cuối là hướng nếu chọn khác bản nháp.

| ID | Câu hỏi | Nếu chọn khác bản nháp |
| :--- | :--- | :--- |
| AQ-01 | Giữ 18 endpoint hay bắt đầu từ 11 endpoint tối thiểu? Phải xét lại theo D-30 đến D-35 | Gộp hoặc bỏ theo mục 4 |
| AQ-02 | Để mọi endpoint trong `main.py` hay tách router? (P-09) | Tách theo nhóm chức năng |
| AQ-03 | Dùng `PUT`, `PATCH`, `DELETE` hay chỉ `GET`, `POST`? | E12 đổi sang `POST`; sửa và xóa món (D-33) dùng `POST` |
| AQ-04 | Đặt ID trong URL như `/dishes/{dish_id}`? | Đưa ID vào thân request |
| AQ-05 | Response Schema cho mọi endpoint? (P-15) | Bản nháp đã có đủ, trừ E06 không có thân |
| AQ-06 | Dùng `python-multipart` để nhận file? | E08 nhận nội dung CSV dạng chuỗi trong JSON |
| AQ-07 | Endpoint tính toán dùng `POST` dù không lưu dữ liệu, để dị ứng không nằm trên URL? | Không nên đổi sang `GET`, vì sẽ đưa thông tin sức khỏe lên URL và log |

## 9. Ghi chú kỹ thuật khi viết code

Các điểm về FastAPI và Pydantic là kiến thức chung, **chưa chạy thử trong dự án**.

| Chủ đề | Ghi chú |
| :--- | :--- |
| Làm tròn | `round(52.5 / 5) * 5` cho 50, vì `round(10.5)` làm tròn về số chẵn; dự án cần 55. Dùng hàm riêng như ở [05](05_ALGORITHM_VALIDATION.md) và có test. Sai số số thực (187,5 × 0,28) vẫn còn mở, finding 11 |
| Tiền | Lưu `int`, chỉ làm tròn khi hiển thị. Không làm tròn trước khi so với giá vé |
| Ràng buộc số | Chỉ khai báo `float` thì số âm vẫn lọt; cần `Field(gt=0)`. `Optional[int]` không có mặc định vẫn là trường bắt buộc |
| Không tìm thấy | Tầng nghiệp vụ trả `None` hoặc lỗi riêng, thống nhất một cách; tầng API đổi thành 404. Nhờ vậy phần tính toán không phụ thuộc HTTP |
| Thiếu trường trong response | FastAPI báo lỗi phía server (500), không phải 422, vì đó là lỗi của hệ thống |
| Giá trị mặc định | Không dùng `def f(items=[])`: list bị dùng chung giữa các lần gọi |
| Lỗi khi gọi AI | Chỉ bắt lỗi kết nối, quá giờ và JSON sai; không dùng `except:` trống |
| Lệnh chờ | Nếu thư viện gọi AI kiểu blocking thì dùng `def`, không dùng `async def`, để không chặn cả server |
| Khóa cache AI | Gồm nội dung, model, câu lệnh và danh sách nhãn. Đổi một trong bốn thì không dùng lại kết quả cũ |
| SQL | Dùng tham số `?` của `sqlite3`, không ghép chuỗi từ dữ liệu người dùng |
| Chữ tiếng Việt | Chuẩn hóa `unicodedata.normalize("NFC", text)` trước khi so tên món (VR-03) |
| Thay AI khi test | Bộ phân tích menu bằng AI và bản giả dùng cùng một giao diện, để test không cần Ollama |
| Nhiều request cùng lúc | Hồ sơ người ăn nằm trong request nên không lẫn nhau. Phần ghi dữ liệu phụ thuộc cách lưu trữ (P-09) |
| Thêm chế độ thứ tư | Thêm giá trị chế độ ở schema, thêm bộ tham số và ràng buộc ở phần nghiệp vụ, thêm test. Hàm tối ưu không cần chép lại |

**Kiểm tra đề xuất trước mỗi PR có API** (chờ P-09, P-15): mọi route có response model, trừ E06; URL dùng `-`; có ca 404, 422, danh sách rỗng và AI tắt; ứng dụng chạy được khi không có Ollama; README đã thử trên thư mục mới. Ghi lại từng endpoint: ca đúng, ca lỗi, ngày và kết quả.
