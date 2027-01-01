# Thiết kế hệ thống Smart Buffet Optimizer

**R5 · 01/01/2027** · [Quyết định D-87 đến D-89](../DECISIONS.md) · [API hiện hành](03_ARCHITECTURE_AND_API_PROPOSAL.md) · [Kiểm thử](TESTING.md)

Tài liệu định hướng cách tách mã theo từng bước. R0 đặt mốc kiểm chứng trên commit `34ef37a`. R1 tách Menu trên mốc R0 đã merge (`c6caa3e`). R2 tách Optimizer trên mốc R1 đã merge (`2f376f5`). R3a tách xác minh thành phần trên mốc R2 đã merge (`43e112e`). R3b chuyển sổ giá và hai bộ migration trên mốc R3a đã merge (`dd57e58`). R4 đổi gốc package trên mốc R3b đã merge (`bea5c6c`). R5 thêm [gateway](../gateway/README.md) tùy chọn trên mốc R4 đã merge (`878d912`). Phần đang chạy gồm React, FastAPI và SQLite trên máy cá nhân. Các sơ đồ có Redis hoặc AI mô tả đích thiết kế. Các hợp đồng mới phải được PO duyệt trước khi lập trình.

## 1. Bảy điểm đã đối chiếu với mã nguồn

| # | Hiện trạng | Ràng buộc khi chuyển mã |
|---|---|---|
| 1 | `engine/` đã tách khỏi FastAPI và SQLite. R1 đưa thao tác thực đơn qua service Menu. R2 chuyển engine vào Optimizer và lấy thực đơn qua `RestaurantReader`. | Giữ thuật toán. Đưa điều phối sang service và giữ SQL trong lớp lưu trữ. |
| 2 | 14 thao tác trên 12 đường dẫn. Sơ đồ ban đầu ghi `/optimize`. | Dùng đúng `/advice`, `/evaluations`, `/comparisons` và `/what-ifs`. Khi có câu trả lời, ghi thông tin món, tải lại thực đơn rồi tính lại. Xem mục 5.1. |
| 3 | Mỗi vé chỉ áp dụng cho một tập món. Trạng thái dị ứng độc lập theo từng nhóm. | Giữ ID chuỗi, giá vé nguyên theo đồng, thuế, phụ phí, nguồn giá, `dish_ids` và 14 nhóm dị nguyên. Không rút gọn thành một cờ xác minh. |
| 4 | Người dùng đã nhập tay, xem trước CSV và sửa/xóa món. Chưa có tài khoản quản trị hoặc đủ thao tác sửa/xóa nhà hàng và vé. | Giữ hành vi hiện có. Tách các tính năng mới khỏi PR di chuyển mã. Autocomplete chưa có trong bản gốc. |
| 5 | Sổ giá, bộ kiểm chứng và lệnh sao lưu có vòng đời riêng. | Bảo toàn `price_ledger`, CLI, dữ liệu mẫu V1, benchmark, danh sách file đối chiếu và lịch sử migration. Không chuyển nguồn giá hay công bố dữ liệu mới. |
| 6 | `RequestGuard` từ chối `Forwarded` và `X-Forwarded-For`. | Giữ chế độ trực tiếp trên loopback. Chỉ bật gateway sau khi kiểm thử riêng chế độ proxy, cả quyền truy cập và dữ liệu tạm hai chiều. |
| 7 | Nếu Core chỉ ghi PENDING còn worker chỉ ghi kết quả vào Redis, hai nơi có thể lệch khi gặp sự cố. | Core sở hữu trạng thái bền vững. Redis chỉ chuyển việc và kết quả tạm. Core tiếp nhận cả khi UI đã đóng, chống xử lý lặp và kết thúc tác vụ quá hạn. |

## 2. Yêu cầu và luồng xử lý

### 2.1. Chức năng

- Người ăn nhập sức ăn, dị ứng, món tránh và số sao. Hệ thống so giá trị phần thực sự ăn được với giá vé, hiển thị khoảng bất định, câu hỏi cho nhà hàng, ba chiến lược Cân bằng, Giá trị cao nhất và Theo sở thích. So hai vé trên cùng hồ sơ, đúng thực đơn từng vé.
- Người nhập liệu tạo nhà hàng, hạng vé và danh sách món. Khi trùng tên, người dùng chọn cách xử lý trước khi lưu cả lô. Thay tên hoặc nhóm buộc rà lại thông tin dị ứng theo D-57 và D-58.
- AI dự kiến nhận văn bản hoặc URL được phép, trả tên món, nhóm gợi ý, độ tin cậy và cảnh báo cần xác minh. Người dùng duyệt bản nháp. Ảnh OCR, chia sẻ menu và quyền quản trị cần thiết kế riêng. P-11 và P-12 vẫn mở.

### 2.2. Độ trễ, quyền riêng tư và phục hồi

- Đo p50/p95 với cùng máy, dữ liệu, số vòng và trạng thái khởi động. Mục tiêu cho phép tính tương tác là dưới vài trăm mili giây. Ghi rõ số đo, không dùng mục tiêu thay kết quả. D-78 áp dụng cho công bố khả năng mở rộng.
- `UserProfile` trong mô hình tương ứng `DinerProfile` của Python. Hồ sơ chỉ ở RAM trong trang và trong request tính toán. Không đưa vào URL, DB, hàng đợi, cache, file tạm, analytics, log, lỗi hoặc worker. Chỉ lưu thông tin nhà hàng cung cấp về món, không gắn với người hỏi.
- Loại món chứa hoặc chưa xác minh dị nguyên người ăn khai. Không khẳng định an toàn. Nếu thay đổi thông tin chưa biết có thể đổi kết luận, giữ quy tắc “Chưa đủ dữ liệu” của D-51 và D-59.
- Kiểm tra đầu vào và đầu ra tại mỗi ranh giới. Lỗi AI phải có thời hạn, số lần thử lại hữu hạn và lối quay về nhập tay/CSV. Core vẫn tính vé khi AI hoặc Redis ngừng hoạt động.

### 2.3. Phân loại

| Xử lý | Cơ chế | Kết quả |
|---|---|---|
| Đánh giá, thay đổi giả định và so vé | Đồng bộ | Tính ngay trên một bản thực đơn nhất quán cho từng request |
| Xác nhận thành phần | Đồng bộ | Ghi câu trả lời về món rồi tính lại với hồ sơ trong RAM |
| Nhập tay và CSV | Đồng bộ | Xem trước CSV, kiểm tra xung đột, ghi nguyên tử khi xác nhận |
| Trích xuất từ văn bản/URL | Bất đồng bộ, dự kiến từ R6 | Trả mã tác vụ, cho duyệt kết quả trước khi lưu món |

## 3. Kiến trúc đích gồm năm tầng

```mermaid
flowchart TB
    UI["1. React và TypeScript"] --> GW["2. Gateway"]
    GW --> Core["3. FastAPI · menu, optimizer, profile_qa, menu_import"]
    Core --> Engine["Engine Python thuần"]
    Core --> Menu[("5. SQLite thực đơn")]
    Core --> Jobs[("5. SQLite tác vụ")]
    Core -->|Giao việc| Queue[("5. Redis")]
    Queue -->|Nhận việc| AI["4. AI Service"]
    AI -->|Kết quả tạm| Queue
    Queue -->|Core kiểm tra| Core
    CLI["CLI sổ giá"] --> Ledger[("5. SQLite sổ giá")]
```

1. **Giao diện** dùng kiểu TypeScript sinh từ OpenAPI, giữ hồ sơ trong bộ nhớ trang.
2. **Gateway** là cổng vào duy nhất trong chế độ có proxy. Kiểm soát Host, Origin, giới hạn kích thước, tần suất và định tuyến. Không tin header do client tự khai. Ngăn ghi tạm cả request và response hồ sơ xuống đĩa kể cả khi client chậm. Giữ chế độ trực tiếp hiện hành. Chỉ bind `127.0.0.1`, chưa mở mạng LAN hay internet.
3. **Business Core** là modular monolith. Tiếp nhận HTTP, xác thực schema, điều phối qua service và interface repository. Mỗi nghiệp vụ có một nơi quyết định. Engine không biết HTTP, Redis hoặc SQLite.
4. **AI Service** chạy riêng. Worker chỉ nhận hợp đồng dữ liệu menu. Không đọc hoặc ghi DB của Core, tính giá trị vé, tự sinh giá hay xác nhận an toàn dị ứng.
5. **Lưu trữ** dùng SQLite local và Redis cho luồng bất đồng bộ sau này. PostgreSQL, lưu trữ đối tượng và cân bằng tải là các khả năng mở rộng khi có nhu cầu và được duyệt. R0 không bật dịch vụ hoặc chi phí mới.

## 4. Tổ chức mã nguồn và thứ tự chuyển

R1–R3 đặt module dưới `backend/src/smart_buffet/`. R4 đã chuyển gốc sang `backend_core/app/`. Từng PR phải cập nhật import, tài nguyên đóng gói, CLI và kiểm thử liên quan ngay khi di chuyển. Giữ `frontend/`.

| Bước | Nguồn | Đích và trách nhiệm |
|---|---|---|
| R0 | Mã hiện hành | Tài liệu và kiểm thử trước khi chuyển. Không đổi mã sản phẩm hoặc migration. |
| R1 | `api/routes/restaurants.py`, `api/routes/previews.py`, phần menu trong `api/schemas.py` | `modules/menu/{router,schema}.py`. HTTP và kiểm tra dữ liệu. `dependencies.py` cấp service cho router, `limits.py` giữ giới hạn CSV dùng chung. |
| R1 | `application/{menu_editor,ports,seeding}.py`, `infrastructure/{csv_menu,json_catalog,memory,sqlite}.py` | `modules/menu/{service,ports,seeding,csv_menu,json_catalog,memory,repository}.py`. Tách nghiệp vụ nhập, đọc và giao dịch. |
| R1 | `domain/models.py`, `domain/errors.py`, tiện ích SQLite dùng chung | `modules/menu/models.py`, `shared/{models,errors,schema}.py`, `core/{sqlite,migrations}.py`. Chỉ một định nghĩa cho mỗi kiểu dùng chung. |
| R2 | `api/routes/calculations.py`, phần tính toán của `api/{schemas,results,dependencies}.py`, `application/advisor.py`, `presentation.py` | `modules/optimizer/{router,schema,service,presentation}.py`. Service đọc qua interface menu đúng một lần cho mỗi request. |
| R2 | `engine/policy.py`, `DinerProfile` và sáu file tính toán | `modules/optimizer/engine/domain/{policy,profile}.py` và `engine/use_cases/{eligibility,portions,solver,evaluation,comparison,questions}.py` trong optimizer. Giữ xếp hạng câu hỏi ở lõi. |
| R3a | `record_allergen_answer`, `AllergenAnswerIn` | `modules/profile_qa/{router,schema,service}.py`. Ghi qua menu. Kiểm tra tên và nhóm lúc hỏi để từ chối câu trả lời đã lỗi thời. |
| R3b | `domain/{identity,price_ledger}.py`, các file ứng dụng và hạ tầng sổ giá | `modules/price_ledger/` với models, identity, ports, quality, import, phát hành, repository, backup và migration. Giữ hai kho độc lập và thử cài wheel sạch. |
| R4 | `api/app.py`, `settings.py`, `api/{errors,guard,website}.py`, `modules/menu/dependencies.py` | `backend_core/app/main.py` và `core/{settings,dependencies,guard,website,http_errors}.py`. Package `smart_buffet` chỉ còn chuyển tiếp hai lệnh cũ. Đồng bộ `pyproject.toml`, hai CLI, `start.command`, Vite, Playwright, GitHub Actions, test, accuracy, benchmark và khóa đường dẫn trong `private_data.json`. |
| R5 | Mới | `gateway/nginx.conf` và `gateway/tests/`. Core nhận thêm chế độ nghe ở Unix socket (`core/{settings,guard}.py`). `start.command` bật bằng `SBO_GATEWAY=1`. |
| R6 | Mới | `backend_core/app/modules/menu_import/{router,schema,service,repository,ports,redis_queue,dispatcher,result_consumer}.py`. Core quản lý tác vụ. |
| R6 | Mới | `ai_service/app/{domain,application,interface_adapter,infrastructure}/`, `ai_service/tests/` và `contracts/menu_import/v1/`. Tách domain, use case, worker, bộ tải nguồn và client suy luận. |
| R7 | Màn hình menu và API client | Chọn nguồn, theo dõi, xem trước, xử lý trùng và xác nhận. Tái sử dụng luồng lưu món hiện có. |

### 4.1. Ranh giới phụ thuộc

- `router.py` chỉ nhận, kiểm tra và ánh xạ HTTP. `service.py` điều phối nghiệp vụ. `repository.py` phụ trách truy cập DB của module. Các adapter tuân theo interface. Giữ SQL khỏi router, service và engine.
- Engine và domain AI là Python thuần. Adapter phụ thuộc vào interface của use case. Core và worker kiểm tra hợp đồng phiên bản hóa bằng Pydantic tại biên, không import mã triển khai của nhau.
- Mỗi module chỉ có một trách nhiệm. Không gộp menu, bộ tính và worker vào một lớp điều phối chung.

Ở R2, `TicketAdvisor.for_ticket` lấy một `Restaurant` bất biến qua interface `RestaurantReader` của Menu. `TicketAnalysis` dùng bản đó cho toàn request, kể cả khi so vé và tính lại theo chiến lược tham chiếu. Khi có yêu cầu tiếp theo, service đọc lại thực đơn. Hồ sơ và bảng tính chỉ ở trong bộ nhớ. Xếp hạng câu hỏi thuộc `engine/use_cases/questions.py`. Từ R3a, [profile_qa](../backend_core/app/modules/profile_qa/) chỉ ghi qua `RestaurantUpdater.update` của Menu. Service kiểm tra thông tin món lúc hỏi, từ chối câu trả lời mâu thuẫn và ghi trong cùng một giao dịch. Module này không nhận hồ sơ và không gọi Optimizer. Sau khi lưu, giao diện gọi lại Optimizer bằng hồ sơ trong RAM.

`AdviceIn.ticket()` chuyển các chủ đề chung trong `answered` thành tập bất biến của riêng request. Bộ xếp hạng bỏ qua đúng các chủ đề đó. Câu trả lời về dị nguyên là thông tin của nhà hàng theo từng món, đi qua API ghi riêng.

### 4.2. Migration độc lập

| Kho | Lịch sử | Trạng thái |
|---|---|---|
| Thực đơn | `modules/menu/migrations/0001_initial.sql` | Giữ nguyên nội dung khi chuyển sang module menu |
| Sổ giá | `modules/price_ledger/ledger_migrations/0001_ledger.sql` và `0002_release_policy.sql` | Giữ nguyên nội dung, thứ tự và mã nhận dạng kho |
| Tác vụ nhập menu | `backend_core/app/modules/menu_import/migrations/0001_menu_import_jobs.sql` | R6 mới tạo, file SQLite riêng, mã nhận dạng và `user_version` riêng |

Từ R3b, `modules/menu/repository.py` và `modules/price_ledger/repository.py` truyền tường minh gói SQL và mã nhận dạng riêng cho `core/migrations.py`. `ledger_backup.py` dùng cùng bộ nạp khi xác minh bản sao. `core/sqlite.py` dùng chung khóa mở file, thao tác WAL và chuyển lỗi SQLite.

Bộ nạp kiểm tra dãy phiên bản từ 1, liên tục **trong từng kho**. Việc tách kho tác vụ tránh dùng lại số 0002 của sổ giá hoặc tạo khoảng trống ở kho thực đơn. R6 phải kiểm tra khởi tạo, chạy lại, mở nhầm kho, gián đoạn giao dịch và phục hồi. R0 không tạo file SQL.

## 5. Luồng xử lý và mô hình dữ liệu

### 5.1. Đánh giá đồng bộ và cập nhật câu trả lời

Các đường dẫn dưới đây có tiền tố `/api/v1`. UI gọi trực tiếp Core ở bản hiện hành và đi qua gateway khi bật chế độ R5.

```mermaid
sequenceDiagram
    participant UI as React
    participant API as FastAPI
    participant S as Service
    participant DB as Menu repository
    participant E as Engine
    UI->>API: POST /advice (vé, hồ sơ trong RAM)
    API->>S: Kiểm tra schema và chuyển yêu cầu
    S->>DB: Đọc nhà hàng một lần theo ID
    DB-->>S: Hạng vé và thực đơn
    S->>E: Tính theo món có trong vé
    E-->>S: Ba chiến lược, khoảng giá trị và câu hỏi
    S-->>API: Kết quả
    API-->>UI: 200 và câu hỏi ưu tiên
    opt Nhà hàng trả lời về thành phần
        UI->>API: PUT /restaurants/{id}/dishes/{dish}/allergens/{group}
        API->>S: Chỉ thông tin món và câu trả lời
        S->>DB: Kiểm tra tên, nhóm và ghi trong giao dịch
        alt Món đã đổi hoặc bằng chứng mâu thuẫn
            DB-->>S: Xung đột
            S-->>API: Từ chối cập nhật
            API-->>UI: 409, cần kiểm tra lại
        else Ghi thành công
            DB-->>S: Món đã cập nhật
            S-->>API: Trả dữ liệu món
            API-->>UI: 200
            UI->>API: GET /restaurants/{id}
            API-->>UI: Thực đơn mới
            UI->>API: POST /advice với hồ sơ còn trong RAM
            API-->>UI: Kết luận và thứ tự câu hỏi mới
        end
    end
```

Khi chỉ đổi sức ăn hoặc số sao, `POST /evaluations` trả ba kết quả rút gọn. `POST /comparisons` dùng cùng hồ sơ để so hai vé. `POST /what-ifs` trả trước và sau mà không đổi thực đơn. Xem [hợp đồng chi tiết](03_ARCHITECTURE_AND_API_PROPOSAL.md).

### 5.2. Nhập thực đơn bất đồng bộ ở R6–R7

Hai thao tác dưới đây mới là đề xuất. Core ghi mã tác vụ, hạn hoàn tất và yêu cầu giao việc trong cùng một giao dịch ở kho tác vụ. Dữ liệu đầu vào chỉ gồm nội dung menu được phép hoặc tham chiếu tạm có hạn, không có hồ sơ người ăn.

```mermaid
sequenceDiagram
    participant UI as UI qua gateway
    participant C as Core
    participant D as Kho tác vụ
    participant Q as Redis
    participant W as AI worker
    UI->>C: POST /api/v1/menu-imports
    C->>D: Lưu PENDING và yêu cầu giao việc
    C-->>UI: 202, job_id
    par Xử lý nền độc lập với UI
        C->>Q: Giao job_id kèm dữ liệu hoặc tham chiếu tạm
        Q->>W: Nhận tác vụ
        W->>W: Trích xuất, giới hạn thời gian, kiểm tra schema
        W-->>Q: Bản nháp hoặc lỗi đã loại nội dung nhạy cảm
        Q-->>C: Phản hồi theo job_id và phiên bản
        C->>C: Kiểm tra lại schema, hạn xử lý và trạng thái
        alt Kết quả hợp lệ
            C->>D: Ghi DONE và bản nháp có hạn dùng
        else Lỗi hoặc quá hạn
            C->>D: Ghi FAILED và mã lỗi
        end
    and Người dùng còn ở màn hình
        loop Mỗi 2 giây khi còn PENDING
            UI->>C: GET /api/v1/menu-imports/{job_id}
            C->>D: Kiểm tra quyền đọc và trạng thái
            D-->>C: Trạng thái, bản nháp nếu còn hạn
            C-->>UI: PENDING, DONE hoặc FAILED
        end
    end
    opt Người dùng duyệt bản nháp
        UI->>C: POST /api/v1/restaurants/{id}/dishes
        C-->>UI: Lưu thành công hoặc 409 để xử lý trùng
    end
```

- Đề xuất dùng Redis với worker RQ. Chưa chốt thư viện, model hoặc nguồn URL. Chỉ tải nguồn được phép, giới hạn kích thước và kiểm tra đích sau chuyển hướng, loại địa chỉ nội bộ. Đầu ra AI luôn là dữ liệu chưa tin cậy.
- Cấu hình thử nghiệm đề xuất cho R6 gồm `FETCH_TIMEOUT_S=10`, `INFERENCE_TIMEOUT_S=30`, `MAX_RETRIES=2` (ngoài lượt đầu), chờ 1 rồi 2 giây. `JOB_DEADLINE_S=150` giới hạn toàn bộ thời gian kể cả chờ. Chỉ thử lại lỗi tạm thời. Hạn dùng bản nháp `RESULT_TTL_S` cần chốt trước khi triển khai.
- Trả 202 sau khi chấp nhận việc bền vững. Nếu không thể nhận thì trả lỗi ngay. Thử giao lại bằng cùng khóa chống trùng khi Redis gián đoạn. Core rà soát tác vụ hết hạn kể cả khi không có phản hồi. Kết thúc đúng một lần, bỏ kết quả muộn hoặc lặp. Xóa đầu vào và bản nháp theo hạn dùng, thông báo khi cần nhập lại.
- Dừng hỏi khi xong, lỗi, hết hạn hoặc rời màn hình. Nhập tay và CSV vẫn dùng được. Chỉ API lưu món sau xác nhận mới được thay đổi thực đơn.

### 5.3. Mô hình lõi hiện hành

```mermaid
classDiagram
    class Restaurant {
        +str id
        +str name
    }
    class TicketTier {
        +str id
        +str name
        +int list_price
        +float surcharge_percent
        +float tax_percent
        +tuple dish_ids
    }
    class Dish {
        +str id
        +str name
        +DishGroup group
        +float portion_g
        +float edible_ratio
        +bool classification_confirmed
        +Mapping allergens
    }
    class PriceReference {
        +int price_per_kg
        +Provenance provenance
        +Confidence confidence
    }
    class DinerProfile {
        +int capacity_g
        +frozenset allergens
        +frozenset avoided_dish_ids
        +Mapping stars
    }
    class RestaurantRepository {
        <<interface>>
        +summaries()
        +get()
        +add()
        +update()
    }
    Restaurant "1" *-- "*" TicketTier
    Restaurant "1" *-- "*" Dish
    TicketTier "*" --> "*" Dish : dish_ids
    Dish --> "0..1" PriceReference : price
    Dish --> "0..1" PriceReference : precooked_price
    RestaurantRepository ..> Restaurant
    TicketAdvisor ..> RestaurantRepository
    TicketAdvisor ..> Evaluator
    Evaluator ..> DinerProfile : RAM
```

Khối lượng `portion_g` và cả hai giá tham chiếu có thể để trống. `allergens` ánh xạ từng nhóm trong 14 nhóm dị nguyên tới `contains`, `not_reported` hoặc `unanswered`. Khóa thiếu ở API tương ứng `unverified` trong domain (chưa hỏi). `unanswered` nghĩa là đã hỏi nhưng nhà hàng chưa trả lời được. Bằng chứng thành phần đã biết được ưu tiên. `not_reported` không phải bảo đảm an toàn. Mỗi lần đánh giá chỉ đọc các món gắn với vé đã chọn.

## 6. Điều kiện chuyển bước

- Mỗi bước có Issue, nhánh, PR và review riêng trước khi PO merge. Không gộp thay đổi thuật toán hoặc dữ liệu vào PR di chuyển.
- Chạy lại [bộ kiểm thử](TESTING.md), so OpenAPI và kiểu TypeScript, so kết quả trên cùng dữ liệu. Kiểm tra các trường hợp biên hòa vốn, ba chiến lược, hai hạng vé, CSV trùng, câu hỏi dị ứng và hồ sơ trong bộ nhớ. Khi chuyển module, cập nhật gốc kiểm tra import cùng PR để không bỏ sót file.
- Kiểm tra cài đặt sạch, test trình duyệt và các luồng lỗi. R6 đồng bộ `ENDPOINTS`, OpenAPI, kiểu TypeScript và kiểm tra số thao tác Swagger trong cùng PR bổ sung API sau khi PO duyệt.
- Khi kết quả lệch, dừng bước kế tiếp, ghi bằng chứng và hoàn tác PR bị lỗi nếu cần. Trước thay đổi DB, kiểm tra sao lưu, phục hồi trên bản sao và khả năng chạy phiên bản trước. Không tự ghi đè dữ liệu thật.
