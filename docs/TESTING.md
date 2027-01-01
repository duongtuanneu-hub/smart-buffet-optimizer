# Kiểm thử và benchmark

GitHub Actions chạy tất cả với mỗi pull request có đụng tới phần tương ứng. Test không dùng mock cho API hay database, trừ khi cần giả lập mất mạng hoặc trả lời chậm.

| Lớp | Kiểm gì | Chạy ở máy |
| :--- | :--- | :--- |
| Backend | Quy tắc nghiệp vụ, API, SQLite, khóa database, dị ứng | `cd backend_core && .venv/bin/python -m unittest` |
| Accuracy | Engine so với bộ giải vét cạn độc lập; giá so với tập kiểm | `cd backend_core && .venv/bin/python -m accuracy.run` |
| Dữ liệu giá riêng | Sao lưu, khôi phục thử, tái lập số đã công bố. Test dùng dữ liệu giả lập; job `synthetic` chạy khi không có file giá gốc | [Lệnh](accuracy/PUBLIC_PRICE_MIGRATION_PLAN.md#lệnh) |
| Tốc độ | Thời gian tính theo số món | `cd backend_core && .venv/bin/python -m benchmarks.benchmark_engine` |
| Sổ giá | Tốc độ, dung lượng, đọc và ghi cùng lúc với dữ liệu giả lập | `cd backend_core && .venv/bin/python -m benchmarks.benchmark_ledger` |
| Giao diện, đơn vị | Định dạng số, hủy câu trả lời cũ, component | `cd frontend && npm test` |
| Trình duyệt | Luồng đầy đủ với server và database thật, axe-core, bàn phím, 320 px, font, quyền riêng tư | `cd frontend && npm run e2e` |
| Gateway | Nginx thật: nguồn gọi, giới hạn, lỗi, dữ liệu để lại trên đĩa và log ở cả hai chiều, khởi động và dừng. Playwright chạy lại qua gateway trong CI | [Lệnh](../gateway/README.md#kiểm-thử) |
| Hợp đồng API | So schema FastAPI và OpenAPI trong bộ test Python. Sinh lại kiểu TypeScript trong CI | Xem cách chạy bên dưới |
| Cài đặt | `start.command` trên macOS không có Node | Chỉ trong CI |

Lệnh `npm` cần Node 22.12 trở lên và `npm run build` trước `npm run e2e`. Máy không có Node thì đẩy nhánh lên và xem kết quả trên GitHub.

**Khi đổi API:** xuất lại `frontend/openapi.json` rồi chạy `npm run api:types`. Không có Node thì cứ đẩy lên: job hợp đồng sẽ lỗi và để lại artifact `lock-and-types` chứa file mới, chép vào là xong. Đổi thư viện trong `package.json` cũng làm như vậy.

Ảnh chụp mọi màn hình nằm trong artifact `browser-mobile` và `browser-desktop`, giữ 7 ngày.

## Kiểm tra khi chuyển module (từ R0)

Dùng checkout đầy đủ với dependency backend `api,dev` và frontend đã cài. Từ gốc repo, kích hoạt môi trường Python của dự án rồi chạy các lệnh sau. Dùng Python 3.13 như job frontend để so từng byte. Python 3.11 và 3.12 dùng tên mô tả HTTP 413 và 422 cũ. Test Python kiểm tra cả mô tả chuẩn trong file và mô tả từ `HTTPStatus` của phiên bản đang chạy, sau đó so toàn bộ schema. Ghi file sinh thử ở thư mục tạm để không sửa file đã commit.

```bash
set -eu
out=$(mktemp -d)
(cd backend_core && python -W error::ResourceWarning -m unittest)
python -c 'import json; from app.main import create_app; print(json.dumps(create_app().openapi(), ensure_ascii=False, indent=1, sort_keys=True))' > "$out/openapi.json"
cmp "$out/openapi.json" frontend/openapi.json
(cd frontend && node_modules/.bin/openapi-typescript "$out/openapi.json" --default-non-nullable=false --output "$out/schema.d.ts")
cmp "$out/schema.d.ts" frontend/src/api/schema.d.ts
(cd frontend && npm run typecheck && npm run lint && npm test && npm run build && npm run e2e)
```

- `backend_core/tests/test_architecture.py` kiểm tra import tĩnh ở lõi, các kiểu domain dùng chung và router. R3a kiểm tra router của Menu, Optimizer và profile_qa, giới hạn phụ thuộc của service, kiểm tra mã khởi tạo package và xác nhận Menu cùng sổ giá dùng tiện ích SQLite chung. Engine chỉ dùng thư viện chuẩn ngoài trình điều khiển SQLite, các kiểu thuần và lỗi dùng chung. Từ R4, mỗi file trong `core` có danh sách phụ thuộc cố định và router chỉ được dùng `core.dependencies`. Chạy riêng bằng `python -m unittest tests.test_architecture` trong `backend_core/`. Kiểm tra tĩnh không bao phủ import động.
- `backend_core/tests/test_contract_parity.py` kiểm tra schema và nghiệp vụ bằng giá giả lập. Hai phần 100 g ở mức 100.000 đồng/kg vừa chạm giá vé 20.000 đồng. Thiếu xác minh mè có thể đổi kết luận của vé khác. Bộ test còn kiểm tra câu trả lời của nhà hàng, so vé, thử thay đổi và giao dịch trùng món sau xem trước CSV.
- Cùng bộ test theo dõi `PRAGMA data_version` từ kết nối SQLite độc lập trong các lượt tính và kiểm tra dấu vết trong log. Đây là phép thử bổ sung cho kiểm tra lỗi và nội dung DB trong `test_api.py`. Tệp tạm và log của proxy do `gateway/tests/` kiểm tra. Bổ sung kiểm tra hàng đợi khi có thành phần đó.

### Xác minh thành phần và quyền riêng tư (R3a)

Từ `backend_core/`, chạy `python -m unittest tests.test_profile_qa tests.test_architecture tests.test_contract_parity` để kiểm tra nhanh. Chạy lại toàn bộ theo hướng dẫn trên trước khi nghiệm thu.

- Kiểm tra từ chối câu trả lời cho món đã đổi tên hoặc nhóm, giữ nguyên cảnh báo đã biết và tính lại câu hỏi ưu tiên sau mỗi lần ghi.
- Với dữ liệu giả, so nội dung SQLite trước và sau, kiểm tra tham số đọc kho, URL, `no-store`, phản hồi lỗi và log. Thử ngoại lệ có thông tin nhạy cảm giả lập, lỗi sau khi chèn và thời gian chờ khi một kết nối khác đang giữ khóa ghi.
- Thử lọc các câu hỏi chung, bỏ câu trả lời và hỏi lại khi cần. Playwright chọn “Hàng sống” khi đây đã là giả định mặc định để phát hiện trường hợp API bỏ qua `answered`.

### Đối chiếu Optimizer với R1

- `test_contract_parity.py` đếm số lần đọc Menu của cả bốn API tính vé. `test_application.py` kiểm tra chiến lược tham chiếu dùng cùng thực đơn và request tiếp theo thấy bản mới.
- Trên cả hai bản, dùng nhà hàng mẫu `mau`, hai chiều Premium và Standard, ba chiến lược `max_value`, `balanced`, `personalized`. Dùng hồ sơ mẫu 450 g và hồ sơ 300 g loại giáp xác, chấm món `muc` 5 sao. So toàn bộ JSON của `advice`, `evaluations`, `comparisons` và `what-ifs` (đổi thành 500 g và 500.000 đồng). Tổng cộng 48 cặp kết quả.
- Với mỗi chiến lược, so cả văn bản và JSON của CLI cho `evaluate --diner di-ung-giap-xac`, `compare --capacity 600`, `what-if --to-capacity 300 --to-price 500000`. Tổng cộng 18 cặp kết quả.

### Đo thời gian tham chiếu

Trên macOS arm64, Python 3.14.0, gọi `TicketAdvisor` với `InMemoryRestaurants`, không tính mạng, FastAPI hoặc I/O SQLite. Tạo một thực đơn bằng `benchmarks.benchmark_engine.synthetic_restaurant(20, 0.1, seed=15)`. Dùng `TicketRequest("r", "t", DinerProfile(450, allergens=frozenset([DECLARED])))`. Cho mỗi phương thức chạy 3 lượt làm nóng rồi đo 30 lượt bằng `perf_counter_ns`. p50 là trung vị và p95 là mẫu thứ 29 sau khi xếp tăng dần.

| Phương thức | p50 | p95 |
|---|---:|---:|
| `evaluate_styles` | 26,21 ms | 26,84 ms |
| `advise` | 47,25 ms | 48,31 ms |

Đây là mốc so sánh trên cùng máy và dữ liệu ở commit `34ef37a`. Đo lại trước và sau khi di chuyển. Không suy ra độ trễ toàn hệ thống hoặc khả năng phục vụ nhiều người từ mẫu này.

Đo lại hai bản liên tiếp cho R1 theo cùng cách trên, mỗi ô là p50 / p95 (ms).

| Phương thức | R0 (`c6caa3e`) | R1 (Issue #35) |
|---|---:|---:|
| `evaluate_styles` | 26,40 / 36,37 | 26,26 / 26,32 |
| `advise` | 46,32 / 47,32 | 46,43 / 46,61 |

Trung vị chênh dưới 0,2 ms trong lần đo này. p95 dựa vào một trong 30 mẫu, chưa đủ để kết luận thay đổi hiệu năng.

Đo lại R1 và R2 liên tiếp trên cùng máy, cùng dữ liệu và số lượt như trên. Mỗi ô là p50 / p95 (ms).

| Phương thức | R1 (`2f376f5`) | R2 (Issue #37) |
|---|---:|---:|
| `evaluate_styles` | 26,41 / 27,03 | 26,52 / 27,06 |
| `advise` | 46,72 / 48,55 | 46,83 / 48,39 |

Chênh lệch trung vị là 0,11 ms ở cả hai phép đo. Mẫu này chỉ đo xử lý trong bộ nhớ.
