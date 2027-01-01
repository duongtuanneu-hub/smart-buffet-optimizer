# Backend

Backend Python của Smart Buffet Optimizer: API FastAPI, lưu trữ SQLite và dòng lệnh. **Chỉ chạy trên máy cá nhân:** API chưa có đăng nhập, nên luôn nghe ở `127.0.0.1` và không có tùy chọn đổi (D-56).

Cần Python 3.11 trở lên. Dòng lệnh và lõi tính toán không cần thư viện nào; API cần cài thêm.

## Chạy API

```bash
cd backend_core
python3 -m venv .venv
.venv/bin/python -m pip install -c requirements.lock -e ".[api,dev]"
.venv/bin/smart-buffet serve
```

Mở http://127.0.0.1:8000 để dùng giao diện web (sau khi build, xem [frontend](../frontend/README.md)), hoặc `/docs` để xem và thử mọi endpoint. Trang này tải Swagger UI từ CDN nên cần internet; API thì không cần. Lần chạy đầu tạo database và thêm hai nhà hàng mẫu; chạy lại không tạo trùng và không ghi đè chỗ bạn đã sửa.

Demo 14 bước, từ tạo nhà hàng đến khởi động lại, dùng database tạm riêng:

```bash
.venv/bin/python -m examples.api_demo
```

| Biến môi trường | Mặc định | Ý nghĩa |
| :--- | :--- | :--- |
| `SMART_BUFFET_DB` | `~/.smart-buffet/smart_buffet.sqlite3` | File database |
| `SMART_BUFFET_PORT` | `8000` | Cổng, từ 1024 đến 65535 |
| `SMART_BUFFET_SEED_DEMO` | `true` | `false`: không thêm nhà hàng mẫu |
| `SMART_BUFFET_LOG_LEVEL` | `INFO` | Mức log |
| `SMART_BUFFET_GATEWAY_SOCKET` | không đặt | Nghe ở Unix socket này thay cho cổng. `start.command` tự đặt khi bật [gateway](../gateway/README.md) |

Endpoint, ý nghĩa từng trường và mã lỗi: [tài liệu API](../docs/03_ARCHITECTURE_AND_API_PROPOSAL.md).

**Database:** ứng dụng tự nâng cấp cấu trúc khi có phiên bản mới, không bao giờ tự xóa hay tạo lại file đang có. Muốn sao lưu thì tắt ứng dụng rồi chép file. Hồ sơ người ăn (sức ăn, dị ứng, sở thích) chỉ nằm trong từng request, không được lưu và không vào log.

## Dòng lệnh

```bash
cd backend_core
python3 -m app list                        # nhà hàng, vé, mã món, người ăn mẫu
python3 -m app evaluate                    # vé Premium, 450 g, cách ăn Cân bằng
python3 -m app evaluate --explain          # thêm phân tích chuyên sâu
python3 -m app evaluate --style personalized --rate "Mực nướng sa tế=5"
python3 -m app evaluate --diner di-ung-giap-xac
python3 -m app compare --capacity 600      # Premium so với Standard
python3 -m app what-if --to-capacity 300 --to-price 500000
```

Các lệnh này đọc dữ liệu mẫu, không đọc database của API. Thêm `--json` để lấy kết quả dạng JSON, `--help` để xem đủ tùy chọn. Tham số gõ trên dòng lệnh có thể còn trong lịch sử của terminal.

Kết quả hiện một câu đáng hỏi nhà hàng nhất. Có câu trả lời thì chạy lại, thứ tự được tính lại:

```bash
python3 -m app evaluate --restaurant chua-hoi --allergen crustaceans \
  --answer "Sashimi cá hồi:crustaceans=khong"
```

Câu trả lời là `co`, `khong` hoặc `khong-ro`, chỉ dùng cho lần chạy đó. `--answered precooked` để không nhắc lại một câu hỏi chung.

## File CSV thực đơn

Mã UTF-8. Ô giá hoặc khối lượng chưa biết thì để trống.

```csv
ten_mon,nhom,gia_kg,gram_phan,ty_le_an_duoc
Ghẹ hấp,giap_xac,769000,125,35
Ba chỉ bò,thit,365000,60,100
Rau muống xào,rau,40000,80,100
```

`nhom` là một trong: `giap_xac`, `nhuyen_the`, `ca`, `thit`, `rau`, `tinh_bot`, `dimsum`, `trang_mieng`. `gram_phan` là khối lượng khi mua, gồm cả vỏ và xương. Cột `ty_le_an_duoc` (phần trăm) có thể bỏ, khi đó tính là 100.

- API: gửi file tới `/menu-previews/csv` để xem trước, rồi gửi các món đã xem tới `/restaurants/{id}/dishes` để lưu.
- Dòng lệnh: `python3 -m app evaluate-csv --file menu.csv --price 399000 --tax 8`

Món nhập từ CSV chưa có câu trả lời nào về dị ứng, nên người khai dị ứng sẽ thấy các món đó bị loại.

## Kiểm thử

```bash
python3 -m unittest           # chưa cài thư viện thì phần API được bỏ qua
.venv/bin/python -m unittest                 # đủ cả API
.venv/bin/ruff check . && .venv/bin/ruff format --check . && .venv/bin/mypy
```

GitHub Actions chạy tất cả trên Python 3.11 đến 3.14, thêm demo, khởi động server thật và kiểm tra lỗ hổng của thư viện: [backend.yml](../.github/workflows/backend.yml).

## Hiệu năng

`python3 -m benchmarks.benchmark_engine`, đo trên Mac chip Apple, Python 3.14. "Slider" là tính lại cả ba cách ăn; "đầy đủ" có thêm câu hỏi và lý do không chọn từng món.

| Số món | Chưa hỏi dị ứng | Sức ăn | Slider, trước → sau | Đầy đủ, trước → sau |
| ---: | ---: | ---: | ---: | ---: |
| 30 | 20% | 450 g | 157 → 35 ms | 425 → 57 ms |
| 100 | 20% | 450 g | 1.056 → 88 ms | 3.158 → 151 ms |
| 200 | 20% | 800 g | 4.151 → 159 ms | 14.051 → 292 ms |
| 500 | 0% | 450 g | 264 → 105 ms | 10.814 → 189 ms |

Cột "trước" đo một lần, khi máy đang chạy bốn phép đo cùng lúc, nên có thể cao hơn thực tế. Đây là thời gian tính của một người trên một máy, chưa phải load test nhiều người dùng.

Trước đây mỗi món chưa hỏi và mỗi món không được chọn đều phải giải lại cả bài toán. Nay một lần giải được dùng lại cho mọi câu hỏi "nếu thêm món này". Bảng tính chỉ sống trong một request, không dùng chung giữa người dùng.

## Cấu trúc

| Thư mục trong `app` | Việc của nó | Được dùng |
| :--- | :--- | :--- |
| `shared/models.py`, `shared/errors.py` | Vé, món, kiểm tra đầu vào và các lỗi | Thư viện chuẩn |
| `modules/optimizer/engine/domain` | Tham số và hồ sơ người ăn trong bộ nhớ | Thư viện chuẩn, kiểu và lỗi dùng chung |
| `modules/optimizer/engine/use_cases` | Lọc dị ứng, tối ưu, kết luận, so sánh, xếp hạng câu hỏi | Các kiểu dùng chung và domain của engine |
| `modules/optimizer` | Nhận yêu cầu theo schema, điều phối tính toán và trình bày kết quả cho API và CLI | Service dùng `RestaurantReader` của Menu và engine |
| `modules/profile_qa` | Xác minh thành phần từng món, kiểm tra câu trả lời cũ và mâu thuẫn | Chỉ ghi qua `RestaurantUpdater` của Menu |
| `core/{sqlite,migrations}.py` | Khóa SQLite, WAL, ánh xạ lỗi và chạy migration | Thư viện chuẩn, lỗi dùng chung |
| `core/{settings,dependencies,guard,website,http_errors}.py` | Cấu hình, cấp service cho router, chặn request từ nơi khác, trang web đã build, lỗi HTTP | FastAPI, `shared`, `ports.py` và `service.py` của Menu |
| `modules/menu` | Nhà hàng, vé, món, CSV và cập nhật nguyên tử | Service dùng `ports.py`. Repository dùng `core`. Router và schema dùng FastAPI, Pydantic và `shared/schema.py` |
| `modules/price_ledger` | Nhập, kiểm tra, phát hành và sao lưu sổ giá | Repository và backup dùng `core` |
| `main.py`, `cli.py`, `ledger_cli.py` | Ứng dụng FastAPI và hai dòng lệnh | Mọi phần trên |

Tên package cũ vẫn chạy được hai lệnh `python -m smart_buffet` và `python -m smart_buffet.ledger_cli`, qua thư mục [smart_buffet](smart_buffet). Mã mới chỉ import `app`.

`.venv` nằm trong `backend_core/`. Máy từng cài trước R4 còn thư mục `backend/` với `.venv` và file build cũ, không còn được dùng. Chạy lại `start.command` hoặc lệnh cài ở trên để tạo môi trường mới.

Khi sửa thực đơn, [router](app/modules/menu/router.py) nhận dữ liệu qua [schema](app/modules/menu/schema.py) và gọi [service](app/modules/menu/service.py). [Repository](app/modules/menu/repository.py) thực hiện cập nhật trong một giao dịch. Xem trước CSV chỉ đọc nội dung gửi lên.

Khi xác minh thành phần, [service profile_qa](app/modules/profile_qa/service.py) đối chiếu tên và nhóm của món trong giao dịch cập nhật Menu. Hàm ghi chỉ nhận định danh nhà hàng, món, nhóm dị nguyên, câu trả lời và thông tin món lúc hỏi. Sau khi ghi, giao diện gọi lại `/advice` để xếp hạng câu hỏi theo thực đơn mới. Câu hỏi chung đã trả lời chỉ được bỏ qua trong request có gửi `answered`.

Khi tính vé, [service Optimizer](app/modules/optimizer/service.py) đọc một `Restaurant` bất biến qua [RestaurantReader](app/modules/menu/ports.py). Ba chiến lược ăn, phép so vé và kịch bản thay đổi cùng dùng bản này trong một request. Từng vé chỉ dùng các món có trong `dish_ids` của vé đó. Request sau đọc lại để thấy các chỉnh sửa mới.

[Engine](app/modules/optimizer/engine/) dùng Python thuần. Bảng tính phục vụ cả tối ưu và xếp hạng câu hỏi trong cùng lần đánh giá. [Presentation](app/modules/optimizer/presentation.py) dùng chung cho CLI và API.

- **Tham số còn tạm** (D-60) nằm hết ở [policy.py](app/modules/optimizer/engine/domain/policy.py), ghi rõ mã P-xx.
- **Dữ liệu mẫu** ở [demo_catalog.json](app/data/demo_catalog.json). Nhà hàng và câu trả lời dị ứng là hư cấu.
- **Đổi sang PostgreSQL:** viết một class khác có bốn hàm của `RestaurantRepository` ở [ports.py](app/modules/menu/ports.py).
- **Thêm migration** theo số tiếp theo của từng kho trong [menu](app/modules/menu/migrations) hoặc [sổ giá](app/modules/price_ledger/ledger_migrations). Giữ nguyên các file đã phát hành.

**Sổ giá** ([hướng dẫn](../docs/accuracy/PRICE_LEDGER.md)) là một phần riêng, có file SQLite và lệnh `price-ledger` riêng. App không đọc nó (D-79).

## Giới hạn

- Chưa có tài khoản, nên chưa được mở ra mạng LAN hay internet. Câu trả lời dị ứng ghi vào nhà hàng dùng chung cho mọi người dùng database đó.
- Thông báo lỗi dữ liệu còn bằng tiếng Anh, ví dụ `must be from 150 to 800`.
- Trang `/docs` tải Swagger UI từ CDN, đã ghim phiên bản, có hash để trình duyệt kiểm tra và giới hạn bằng CSP; không có internet thì trang này trống.
- Chưa có AI, đọc văn bản dán vào hay lấy thực đơn từ website.
- Bộ tính thử từng món chưa xác minh dị ứng và thử tất cả cùng lúc, không thử mọi cặp hay nhóm món (D-59). Kết luận vẫn có thể đổi nếu vài món cùng được xác minh.
- Kết quả là giá trị nguyên liệu tham chiếu, không phải lời khuyên về dị ứng hay sức khỏe.
- Một câu trả lời dị ứng không đưa kết luận này sang kết luận khác, nhưng có thể đưa về "Chưa đủ dữ liệu".
- Xóa món rồi tạo lại cùng tên thì mất điều đã biết về dị ứng: món mới là chưa xác minh, vẫn bị loại cho tới khi có câu trả lời.
- File CSV chưa có cột giá chế biến sẵn; giá này nhập qua API.
- Chưa kiểm trên Windows.
- Xóa file database đúng lúc ứng dụng đang ghi thì lần ghi đó mất mà không báo lỗi. Tắt ứng dụng trước khi xóa hay chép file.
