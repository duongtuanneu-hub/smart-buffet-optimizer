# PROGRESS

Cập nhật: 2027-01-01

**Giai đoạn hiện tại:** Phase 3, phát triển sản phẩm chính thức. Backend, giao diện web và bộ kiểm chứng accuracy đã chạy được và đã vào `main`.
**Trạng thái** · [PR #44](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/44) (R4) đã merge ở `878d912`. [Issue #45](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/issues/45) thực hiện R5 theo [thiết kế hệ thống](docs/system-design-smart-buffet-optimizer.md), chờ PO duyệt và merge.

## Tổng quan

| Phase | Trạng thái | Evidence |
| :--- | :--- | :--- |
| 0. Project Initialization | Đã nghiệm thu | [PR #2](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/2), merge `ef42d03` |
| 1. Research, scope, sprint 1B+ | Đã merge; dùng làm dữ liệu nghiên cứu | [PR #4](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/4), merge `40e6d08` |
| Governance, scope và repo public | Đã merge; Issue #5 đã đóng | [Issue #5](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/issues/5), [PR #6](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/6), merge `1fe0210` |
| Làm sạch tài liệu công khai, phần 1 (S2, S3) | Đã merge; Issue #7 đã đóng | [Issue #7](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/issues/7), [PR #8](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/8), merge `56bd5ce` |
| Làm sạch tài liệu công khai, phần 2 (S4, S5, S6) | Đã merge; Issue #9 đã đóng | [Issue #9](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/issues/9), [PR #10](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/10), merge `ee671a3` |
| 2A. Nghiên cứu công nghệ UI/UX | Đã nghiệm thu; Issue #11 đã đóng | [PR #12](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/12), merge `42dd42f` |
| 2B. Interactive prototypes | Kết thúc, đóng băng (D-47); QA tự động PASS; đã merge `0c505ae`, Issue #13 đã đóng | [Issue #13](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/issues/13), [prototypes](prototypes/README.md) |
| 2. API Spec, kiến trúc, UX | Đã duyệt: kiến trúc và API (D-53 đến D-60), giao diện (D-61, D-62) | [Kiến trúc và API](docs/03_ARCHITECTURE_AND_API_PROPOSAL.md) |
| 3. Phát triển Python | Đã merge: backend, accuracy, giao diện web và bộ giá V2 ứng viên ([PR #26](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/26)). Sổ giá đã merge ([PR #28](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/28)); chính sách phát hành giá (PR #30) và công cụ chuẩn bị gỡ giá (PR #32) đã merge | [PR #16](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/16) (lõi), [PR #18](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/18) (API, SQLite), [PR #22](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/22) (giá chế biến sẵn), [PR #24](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/24) (accuracy), [PR #23](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/23) (web) |

## R5 · Nginx gateway (Issue #45)

- Thêm [gateway](gateway/README.md) tùy chọn theo D-89. Chạy trực tiếp vẫn là mặc định. Không đổi nghiệp vụ, thuật toán, dữ liệu, SQL hay API.
- PASS tại máy phát triển (Python 3.14): 586 test backend (582 cũ, 4 mới), accuracy, kiểm tra bộ giá, Ruff, mypy. OpenAPI khớp từng byte.
- BLOCKED tại máy phát triển: chạy Nginx, mở Unix socket, truy cập localhost, npm và Playwright. Chạy trên CI.
- FAIL ở `f489690`: [job Nginx trên macOS](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/actions/runs/53071613438) lỗi 19 phép thử vì vùng đếm 64 KB quá nhỏ cho máy Apple. Đã tăng lên 256 KB. [Chạy lại ở `0a1f6f0`](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/actions/runs/53072462342) PASS 20 phép thử trên cả Ubuntu và macOS.
- Playwright qua gateway đạt 33/33 trên desktop và mobile, không có 429. Cao nhất 10 request/giây cho API và 25 cho trang, so với mức 20 và 100.
- Review AI độc lập không thấy lỗi chặn. Đã sửa tám mục, đáng kể nhất: gateway từ chối `Forwarded` và `X-Forwarded-For` thay vì chỉ bỏ đi, và phép thử dấu vết với Core thật có lượt tính thành công. Kết quả CI của bản sửa xem ở [PR #46](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/46).

## R4 · Gốc package `backend_core/app` (Issue #43)

- Chuyển `backend/src/smart_buffet/` sang [backend_core/app](backend_core/app/), `api/app.py` sang [main.py](backend_core/app/main.py). Cấu hình, dependency, guard, website và lỗi HTTP nằm trong [core](backend_core/app/core/). Package `smart_buffet` chỉ còn chuyển tiếp hai lệnh cũ. Không đổi nghiệp vụ, thuật toán, dữ liệu, SQL hay API.
- Trước khi đổi đường dẫn trong `private_data.json`, 24 file khớp SHA-256 và bản sao tạo bằng mã cũ đạt `benchmark`. Sau khi đổi, mã mới đọc lại đúng bản sao đó: `verify` và `benchmark` PASS, khớp 294/294 quan sát. Chỉ hai khóa trong mục `stays` đổi tên, mọi mã SHA-256 giữ nguyên.
- PASS tại máy phát triển (Python 3.14): 582 test backend (579 cũ, 3 mới về kiến trúc), demo 14 bước, accuracy, kiểm tra và so bộ giá, Ruff, mypy. OpenAPI khớp từng byte, 14 thao tác.
- So với `bea5c6c`: 23 lệnh CLI và 12 lệnh sổ giá cho cùng kết quả. 307 trên 308 câu trả lời API giống hệt; câu còn lại là trang `/`, khác vì chỉ một bên có bản build giao diện. DB thực đơn cũ mở được, không đổi nội dung. Sổ giá cũ và bản sao lưu cũ kiểm tra, khôi phục được. Ba file SQL và dữ liệu mẫu khớp từng byte.
- BLOCKED tại máy phát triển: build wheel, npm, Playwright và `start.command`. Đã chạy trên CI.
- CI của [PR #44](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/44) ở `63ccf51` PASS 11/11 ([backend](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/actions/runs/52989318476), [frontend và macOS](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/actions/runs/52989318483)). 582 test trên Python 3.11 đến 3.14, 26 test frontend, 33/33 Playwright trên desktop và mobile. Wheel cài vào môi trường sạch chạy được cả lệnh mới và cũ. `start.command` chạy trên macOS và sau khi di chuyển thư mục.
- Review AI độc lập không thấy lỗi chặn. Có một lỗi nhỏ ở test kiến trúc mới: file trùng tên ở thư mục con của `core` che được nhau. Đã sửa, PASS 582 test tại máy phát triển và bắt được lỗi khi thử trên bản sao. Mã sản phẩm không vi phạm luật này.
- Ở `5096ec2` (chỉ đổi tài liệu), 10/11 job PASS. Job macOS FAIL hai lần vì GitHub không cấp được máy, chưa chạy bước nào. Không đổi cấu hình CI. Kết quả của commit cuối xem ở PR #44.

## R3b · Sổ giá và migration (Issue #41)

- Chuyển [sổ giá](backend_core/app/modules/price_ledger/) và [migration thực đơn](backend_core/app/modules/menu/migrations/). Đồng bộ đường dẫn đọc SQL, backup, đóng gói, Ruff và các import. Review AI độc lập không phát hiện lỗi chặn.
- PASS khi cài wheel vào môi trường sạch. Cả ba file SQL trong wheel và bản cài khớp từng byte với `dd57e58`. Tạo DB mới và mở lại bản sao DB giả từ R3a. Giữ nguyên 277 dòng thực đơn. Sổ giá v1 nâng lên v2 khớp bản nâng cấp đối chứng trên R3a. Sổ v2 mở lại không đổi.
- Lần kiểm tra ngoài repo đầu tiên FAIL do dùng nhầm lệnh `check`. Chạy lại từ đầu với `price-ledger validate`, `backup`, `verify-backup` và `restore` PASS. Hai sổ sau khôi phục khớp đủ 44 dòng trên 20 bảng, gồm 3 quan sát và 5 sự kiện. Không dùng DB thật.
- PASS 579 test backend, 26 test frontend, demo, accuracy, Ruff, mypy, kiểm tra kiểu, lint và build web. OpenAPI khớp 14 thao tác trên 12 đường dẫn. So với R3a, 48 kết quả API và 18 kết quả CLI không đổi.
- CI trước PR ở `8c7b11f` PASS 11/11 ([backend](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/actions/runs/52984436140), [frontend và macOS](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/actions/runs/52984436101)). Đã gỡ điều kiện chạy tạm trên nhánh R3b. Không còn blocker R3b.

## R3a · Xác minh thành phần (Issue #39)

- Chuyển route, schema và nghiệp vụ ghi câu trả lời vào [profile_qa](backend_core/app/modules/profile_qa/). Dùng `RestaurantUpdater` của Menu để kiểm tra thông tin món và ghi trong một giao dịch. Giao diện và CLI gửi đủ tên và nhóm món lúc hỏi.
- Test mới trên R2 cho kết quả FAIL khi API bỏ qua `answered`, phản chiếu khóa số sao trùng tên trường hợp lệ hoặc trả nguyên văn lỗi kho giả lập. R3a đã sửa các ca này và xử lý hết thời gian chờ đọc hoặc ghi bằng 503. Câu hỏi chung đã trả lời có thể bỏ chọn, không ảnh hưởng tới kiểm tra dị nguyên.
- PASS 579 test backend (567 cũ, 12 mới), 26 unit test frontend, demo 14 bước, kiểm chứng accuracy, so bộ giá, Ruff, mypy, TypeScript, ESLint và build. Giữ nguyên 14 thao tác trên 12 đường dẫn. OpenAPI và kiểu TypeScript khớp từng byte. Cả 48 ca API không gửi `answered` và 18 ca CLI khớp R2.
- Review AI độc lập không phát hiện hồi quy. Đã kiểm tra 409, thứ tự câu hỏi, rollback sau khi chèn, timeout do khóa thật, dữ liệu gửi đến kho và log bằng [kiểm thử R3a](docs/TESTING.md#xác-minh-thành-phần-và-quyền-riêng-tư-r3a).
- CI trước PR ở `3d76d6c` PASS 11/11 ([backend](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/actions/runs/52980383934), [frontend và macOS](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/actions/runs/52980383925)). Điều kiện push tạm thời của nhánh R3a đã được gỡ trước khi mở PR. [Desktop](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/actions/runs/52980383925/job/164037821296) và [mobile](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/actions/runs/52980383925/job/164037821483) đều đạt 33/33.

## R2 · Optimizer (Issue #37)

- Trước khi cắt nhánh, xác nhận [macOS trên main](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/actions/runs/52706396293/job/163117762028) PASS. Lượt macOS bị hủy ở #36 không có bước chạy hay log để xác định nguyên nhân. [Chạy lại riêng job đó](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/actions/runs/52701602228/job/163119239635) cũng PASS.
- Chuyển API, điều phối và trình bày kết quả vào [Optimizer](backend_core/app/modules/optimizer/). Mỗi request đọc Menu một lần. Giữ thuật toán và thứ tự xếp hạng câu hỏi. Hồ sơ chỉ nằm trong RAM.
- FAIL khi chạy thử do ba import cũ của presentation. Đã sửa, kiểm tra lại và chạy toàn bộ. PASS 567 test backend (564 cũ và 3 mới), 26 test frontend, demo 14 bước, accuracy, so bộ giá, Ruff, mypy, TypeScript, ESLint và build. OpenAPI và kiểu TypeScript khớp từng byte.
- PASS cả [48 cặp kết quả API và 18 cặp CLI](docs/TESTING.md#đối-chiếu-optimizer-với-r1) trên ba chiến lược. Review AI độc lập không phát hiện lỗi mới. Giữ nguyên hành vi của trường `answered` để xử lý riêng ở R3a.
- BLOCKED với Playwright tại máy phát triển do môi trường không cho phép mở cổng của server thử nghiệm. Xem kết quả trình duyệt desktop, mobile và khởi động Mac trên CI của PR R2.

## R1 · Menu và SQLite (Issue #35)

- Tách [Menu](backend_core/app/modules/menu/) và các kiểu dùng chung. Hai kho dùng [core](backend_core/app/core/) cho SQLite và migration. Giữ nguyên các file SQL, thuật toán và 14 thao tác API.
- FAIL ở lần kiểm tra đầu do import CSV của CLI, cảnh báo Ruff và lỗi kiểu. Đã sửa và kiểm tra lại. Review độc lập của AI phát hiện trường kết quả có thể làm lỗi 422 trả lại khóa do người dùng đặt. Test mới tái hiện lỗi trước khi sửa. Review lại xác nhận danh sách 70 trường khớp R0.
- PASS trên Python 3.14.0 với đủ 561 test cũ, thêm hai test kiến trúc và một test bảo mật. Tổng cộng 564 test backend và 26 test frontend. Demo 14 bước, accuracy, kiểm tra và so bộ giá, Ruff, mypy, TypeScript, ESLint và build đều đạt. OpenAPI và kiểu TypeScript khớp từng byte. Xem [phép đo R0 và R1](docs/TESTING.md) và CI của PR cho các môi trường khác.

## R0 · Trước khi chuyển module

- Đã cập nhật bảy điểm thiết kế theo D-87, D-88. Thêm tám test, gồm kiểm tra import, OpenAPI, kết quả nghiệp vụ và hồ sơ. Xem [cách kiểm tra và mốc độ trễ](docs/TESTING.md).
- PASS tại máy phát triển trên Python 3.14.0. 561 test backend và 26 test frontend đạt. Demo API, kiểm chứng accuracy, kiểm tra và so bộ giá, Ruff, mypy, TypeScript, ESLint và build đạt. OpenAPI và kiểu TypeScript sinh lại khớp từng byte. Các số đo accuracy chỉ kiểm chứng phạm vi được nêu trong báo cáo.
- Lượt CI đầu trên `5d2e8b1` báo FAIL ở Python 3.11 và 3.12. Đã tái hiện chênh lệch chỉ ở mô tả HTTP 413, 422 trên 3.12 và sửa phép so theo `HTTPStatus`. Giữ nguyên file OpenAPI, kiểu TypeScript và kiểm tra từng byte trong CI frontend.
- Trình duyệt, cài đặt Mac sạch, các phiên bản Python khác và môi trường bỏ dữ liệu giá gốc do CI chạy trên PR. Chưa dùng kết quả của commit gốc thay cho kết quả PR.

## Checkpoint Phase 3

| Phần | Trạng thái |
| :--- | :--- |
| Domain, tối ưu ba phong cách ăn, kết luận, khoảng giá trị, điểm hòa vốn ổn định và đầu tiên (D-48) | Xong, có test |
| Mặc định Cân bằng, kèm Giá trị cao nhất để đối chiếu (D-49); sao cho từng món (D-50) | Xong, có test |
| Thử từng món chưa xác minh dị ứng, xếp lại câu hỏi sau mỗi câu trả lời (D-51) | Xong, có test |
| So sánh hạng vé, thử thay đổi, câu hỏi cho nhà hàng, giải thích | Xong, có test |
| Loại món theo dị ứng, mặc định từ chối (D-16) | Xong, có test. Món thuộc nhóm giáp xác, nhuyễn thể, cá luôn được coi là có chất đó, kể cả khi có câu trả lời ngược lại; PO xác nhận cùng P-17 (BR-29) |
| Import CSV có xem trước; nhập trùng thì báo, không tự ghi đè (D-57) | Xong, có test |
| Lưu bằng SQLite, migration theo phiên bản, seed chạy lại được (D-53) | Xong, có test |
| 14 endpoint `/api/v1`, chỉ nhận kết nối từ máy này (D-55, D-56) | Xong, có test |
| Demo 14 bước chạy tự động | Xong, chạy trong CI |
| CI: test trên Python 3.11 đến 3.14, lint, kiểu dữ liệu, lỗ hổng thư viện | Xong |
| Tốc độ với thực đơn lớn | Xong, số đo ở [backend_core/README.md](backend_core/README.md) |
| Nhập, sửa và xóa giá chế biến sẵn; sửa giá không làm mất nguồn | Xong, có test |
| Giao diện web: trang chủ, nhà hàng và vé, thực đơn và CSV, hồ sơ, kết quả, thử thay đổi, so sánh | Xong, có test trên trình duyệt với API và SQLite thật |
| Bộ giá V2 và tập kiểm chứng mới (D-65, D-69 đến D-72), Issue #25 | Ứng viên v2.1. WAPE 37,1% (V1) và 31,9% (V2) trên 12 giá, **không đạt** mục tiêu 10%; app vẫn dùng V1. [Báo cáo](docs/accuracy/PRICE_V2_REPORT.md) |
| Sổ quan sát giá chỉ cho thêm, tách khỏi app (D-73 đến D-79), Issue #27 | Xong, có test: nhập, truy vết, quyền sử dụng, bản giá, khóa tập kiểm chứng, sao lưu. **0 trên 36 nguồn được duyệt nên chưa giá nào dùng được.** [Hướng dẫn](docs/accuracy/PRICE_LEDGER.md), [thiết kế và benchmark](docs/accuracy/PRICE_LEDGER_DESIGN.md) |
| Chính sách phát hành giá (D-80 đến D-83), Issue #29 | Xong, có test. **Thật: 0 trên 25 quy cách phát hành được**; giả định mọi nguồn đồng ý và đã xác minh thì 6 trên 25. [Audit](docs/accuracy/PRICE_POLICY_AUDIT.md) |
| Chuẩn bị gỡ giá thô khỏi repo công khai (D-84 đến D-86), Issue #31 | Công cụ sao lưu, khôi phục thử, tái lập benchmark, audit và dữ liệu giả lập cho CI: xong, có test. **Chưa gỡ dữ liệu nào.** [Lệnh, checklist, rollback](docs/accuracy/PUBLIC_PRICE_MIGRATION_PLAN.md) |
| Kiểm chứng accuracy độc lập, bộ giá có nguồn, protocol thực địa (D-64) | Xong. Giá mẫu lệch cao khoảng 17%; giá trị thật NOT MEASURABLE. [Báo cáo](docs/accuracy/ACCURACY_REPORT.md) |
| Nhật ký bữa ăn thật: hai biểu mẫu CSV, kiểm tra và tính số liệu | Xong, có test. **Chưa có dữ liệu thật nào** |
| Ảnh món trong sản phẩm | 10 trên 28 món. Đã bỏ ảnh sai món; món còn lại hiện đĩa trống |
| Cài và chạy bằng một lệnh trên Mac | Xong, chạy trong CI trên macOS không có Node |
| Đọc văn bản và URL, AI | Chưa làm: chờ P-11, P-12 |
| Tham số của bộ tính (`modules/optimizer/engine/domain/policy.py`) | Giá trị tạm (D-60); chờ P-10, P-17, P-31. Phong cách mặc định đã chốt ở D-49 |

**Test:** lõi (PR #16) 112 test PASS tại `88deabc` trên Python 3.11 và 3.14. Backend (PR #18) 200 test PASS tại `158ccc1` trên Python 3.11 đến 3.14, kèm demo, server thật, `/docs`, lint, kiểu dữ liệu và lỗ hổng thư viện: [CI run 51756535867](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/actions/runs/51756535867).

**Test giao diện:** CI run [52214251298](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/actions/runs/52214251298) trên `65e42ab` PASS: hợp đồng API, kiểu dữ liệu, lint, 23 unit test, `npm audit`, license, 64 ca trình duyệt ở hai cỡ màn hình, và cài đặt trên Mac (job Mac phải chạy lại một lần vì GitHub hết máy).

**Lần chạy FAIL của giao diện:** run `52211155113` trên `fed057f` FAIL lint và 48 ca trình duyệt, phần lớn vì một liên kết bỏ qua không có đích; có lỗi thật là hộp thoại không trả lại focus. Run `52212282167` FAIL kiểm tra hợp đồng (thứ tự khóa) và `npm audit` (5 lỗ hổng ở công cụ test, đã nâng phiên bản). Run `52212572853` FAIL vì lock file chưa cập nhật.

**Review độc lập của giao diện (AI, trên bản trước `dabf0aa`):** một lỗi chặn, chín lỗi quan trọng, năm lỗi nhỏ. Lỗi chặn: tải lại trang Kết quả làm mất khai báo dị ứng mà vẫn hiện kết quả. Đã sửa cả 15, trừ một phần của mục chuỗi cung ứng (thư viện Python chưa có hash). Review lại `dabf0aa` thấy thêm một lỗi nặng: câu trả lời dị ứng đã chọn có thể bám sang món vừa đổi tên; cùng ba lỗi vừa và ba lỗi nhẹ. Đã sửa cả bảy ở `65e42ab`. Review lại bản đó (2026-12-28) thấy năm điểm, nặng nhất: câu trả lời dị ứng vẫn có thể ghi vào món đã bị nơi khác đổi tên. Đã sửa cả năm ở `ac02f8d`, có test. Lượt review sau cùng không thấy lỗi nặng; ba điểm nhỏ đã sửa ở `fd13c52` và được review lại: không có lỗi chặn.

**Lần chạy FAIL:** CI đầu tiên trên `03b3c65` FAIL cả 5 job. Phần lớn là định dạng, kiểu dữ liệu và một test sai kỳ vọng; có một lỗi thật là nhiều tiến trình cùng tạo database thì báo bận. Đã sửa ở `851dffd`. Job lint trên `3d56583` cũng FAIL vì định dạng, đã sửa ở `99e485b`.

**Review độc lập (của AI, không thay việc duyệt của PO):** lõi qua bốn vòng ở PR #16. Backend có hai review trên `851dffd`: một lỗi nặng, năm lỗi vừa. Lỗi nặng: với Giá trị cao nhất, vé đang lỗ có thể được kết luận "nghiêng về đáng" khi có món phần rất lớn; đã sửa. Không tìm thấy cách nào để món đã biết có chất gây dị ứng được gợi ý. Review lại bản sửa trên `99e485b` không thấy kết luận sai, có thêm một lỗi vừa về khóa database, đã sửa ở `efc5388`. Bản sửa này đã được review lại: mã đúng, phép thử khóa quá yếu nên đã viết lại. Khóa giữa các luồng khi tạo file (`_OPENING`) chưa có phép thử riêng.

**Sổ giá (Issue #27):** 415 test backend PASS trên máy (123 của sổ giá, gồm sao lưu và khôi phục thật trên dữ liệu thử), cùng lint và kiểu dữ liệu; kết quả CI ở PR. Benchmark 1.000 món, 100 nhà hàng, 10.000 và 100.000 quan sát giả lập đã chạy trên `0c3cc51`; sau bản sửa quyền theo trang web chỉ chạy lại cỡ 10.000 (ở `9ca9dab`), không chậm đi đáng kể. Lần chạy FAIL khi phát triển: 5 rồi 1 test ở đợt sửa đầu, 2 test khi đổi quy tắc rò rỉ (đã viết lại test theo quy tắc mới), 1 test mới viết sai giả định.

**Review độc lập của sổ giá (AI, không thay việc duyệt của PO):** ba reviewer về kiến trúc, nguồn gốc dữ liệu và bảo mật, nhiều vòng tới `d93703d`. Các lỗi nặng tìm được đều đã sửa và có test; nặng nhất là một chủ sở hữu có thể lọt vào cả tập hiệu chỉnh lẫn tập kiểm chứng. Vòng cuối không còn lỗi nặng; bốn điểm nhỏ đã sửa hoặc ghi ở mục Giới hạn của [thiết kế](docs/accuracy/PRICE_LEDGER_DESIGN.md).

**CTO review PR #28 tại `0c3cc51`: BLOCKED.** Các vòng review trên đã bỏ sót một lỗi nặng: giá đọc ở trang bị cấm vẫn vào được bản phát hành nếu dòng đó khai một nơi bán đã được duyệt (trái D-75). Đã tái hiện bằng test (FAIL trên mã cũ) và sửa: quyền chỉ có hiệu lực trên đúng trang web của nguồn. Một reviewer AI mới tìm thêm ba lỗi nặng trong bản sửa đầu `9ca9dab` (duyệt cũ sống lại, cách viết tên miền lạ, văn bản đồng ý lan sang mã khác); đã sửa ở `47d6dac` và review lại: không còn lỗi nặng.

**Chính sách phát hành giá (Issue #29):** 451 test backend PASS trên máy tại `eaa84e7` (159 của sổ giá), cùng lint và kiểu dữ liệu; kết quả CI ở PR. Ba trường hợp CTO báo được viết thành test trước: FAIL cả ba trên `8a68e86`, PASS sau khi sửa. Sổ và bản giá tạo bằng mã `8a68e86` nâng cấp, tính lại, sao lưu và khôi phục được. Benchmark 10.000 và 100.000 quan sát giả lập chạy ở `5aa9d26`; sau đó chỉ sửa phần nhận dạng mã số thuế và điều kiện hiệu lực. Lần chạy FAIL khi phát triển: 111 test của sổ giá khi đổi quy tắc (đã viết lại phần chuẩn bị theo quy tắc mới, không hạ ngưỡng), rồi 2 đến 4 test ở các lượt sau.

**Review độc lập của chính sách phát hành (AI, không thay việc duyệt của PO):** hai reviewer trên `b80e626` tìm hai lỗi nặng: gộp chủ hoặc đính chính sau khi phát hành vẫn để giá sai có hiệu lực, và một công ty có thể được ghi thành nhiều chủ. Đã sửa ở `5aa9d26` cùng các lỗi vừa, và sửa các chỗ sai trong audit. Review lại không còn lỗi nặng; hai lỗi vừa mới tìm được đã sửa ở `eaa84e7`.

**CTO review PR #30 tại `6804a01`: BLOCKED.** Dùng lại mã chủ cũ khiến một công ty được đếm thành hai chủ và phát hành được giá 400.000đ. Đã viết test trước: FAIL trên `6804a01`, nay chỉ đếm 2 chủ và không có giá. Quy tắc một chủ được áp cả khi đọc, nên đúng với sổ đã ghi sai và bản khôi phục. Thêm D-83: mỗi sản phẩm chỉ tính lần đọc mới nhất. 497 test backend PASS trên máy (205 của sổ giá), cùng lint và kiểu dữ liệu; benchmark 10.000 và 100.000 quan sát chạy ở `46dbaea`, sau đó chỉ sửa một cảnh báo của `report` và chạy lại cỡ 10.000, không đổi; kết quả CI ở PR.

**Review độc lập của bản sửa này (AI, không thay việc duyệt của PO):** ba reviewer, nhiều lượt. Tìm ra năm lỗi nặng, đều nằm trong các bản sửa trung gian chưa push, đều đã sửa và có test: mã chủ không còn dùng vẫn là mắt xích nối hai chủ; đảo kết quả đối chiếu không làm bản giá hết hiệu lực; tách công ty bằng cách kéo theo nơi bán khác; gộp nhầm rồi không gỡ được; ghi lại công ty làm mất liên kết của nơi bán chưa nêu tên. Các giới hạn còn lại ghi ở mục Giới hạn của [thiết kế](docs/accuracy/PRICE_LEDGER_DESIGN.md), đáng chú ý là điểm 18 và 21.

**NOT VERIFIED:** Windows, nhiều người dùng cùng lúc (load test), khả năng bắt lỗi của bộ test (mutation testing), cài đặt trên máy khác. PO báo website đã chạy trên máy Mac của PO (2026-12-28).

## Checkpoint Phase 2B

| Phần | Trạng thái |
| :--- | :--- |
| Dữ liệu, engine mô phỏng, trạng thái phiên (`prototypes/shared`) | Engine tính giá trị, khoảng, điểm hòa vốn và kết luận riêng cho từng phong cách ăn (D-46). PASS ở `20261225-113724` |
| Portal, selftest, runner | Selftest 388 lượt. Runner thêm 120 lượt riêng cho D và 31 phép thử đổi phong cách ăn |
| Concept A, B, C | Đủ 8 màn hình mỗi concept; PASS ở `20261225-113724` |
| Concept D | Một màn Kết quả, 24 ảnh chụp có giấy phép, 4 món dùng đĩa trống. PASS ở `20261225-113724`, gồm chỗ chọn phong cách ăn. Chưa ảnh nào đạt trọn [chuẩn hình ảnh](docs/design/FOOD_ART_DIRECTION.md) |
| Independent review | Mười một vòng. [REVIEW](prototypes/qa/REVIEW.md), [TEST_RESULTS](prototypes/qa/TEST_RESULTS.md), [VISUAL_AUDIT](prototypes/qa/VISUAL_AUDIT.md) |
| Pull Request | Liên kết với Issue #13 |

## Đã có sẵn

- [Product Requirements](docs/00_PRODUCT_REQUIREMENTS.md) có dẫn Decision ID và [Developer Environment Guide](docs/02_DEVELOPER_ENVIRONMENT_GUIDE.md). S2 đến S6 đã xử lý ở bản hiện hành; bản cũ vẫn còn trong lịch sử Git.
- 133 case thử AI, 54 test vector, 30 dòng giá, dữ liệu demo.
- Nháp API, business rules và test catalog. Phải cập nhật theo D-30 đến D-35 trước khi dùng.

**Chưa đo / NOT VERIFIED:** model AI, tải website bằng code, Safari/Firefox/Windows/điện thoại thật, screen reader thật, kéo thả bằng tay, deployment, giờ làm thực tế.

## Blockers

| ID | Nội dung | Phân loại |
| :--- | :--- | :--- |
| B-01 | Sandbox của Claude Code chặn ghi `.git/config` | Giữ nguyên cho Claude Code; không ảnh hưởng nhánh/commit |
| B-02, B-03 | Xác nhận và biểu mẫu từ bên ngoài | Obsolete (D-26, D-27) |
| B-04 | Claude Code không chạy được trình duyệt headless hay Node, không cài được dependency, không gọi được localhost | Phần API chạy trên GitHub Actions (D-54). Ở Phase 2B, PO chạy một lệnh runner, Claude đọc báo cáo và ảnh trong workspace |
| B-05 | Chưa đọc hết mã nguồn `ui-ux-pro-max` và `impeccable` | Không còn là blocker: PO quyết định không cài (D-40) |

## Rủi ro lớn nhất

1. AI có thể không đạt chất lượng hoặc không hơn bộ luật đơn giản.
2. Kết luận sai khi thiếu giá, sai loại hàng hoặc sai khối lượng phần.
3. Gợi ý nhầm món gây dị ứng sau khi AI phân loại hoặc sau khi sửa món.
4. AI local có thể không chạy được trên free hosting.
5. Estimate cũ chưa tính frontend hoàn chỉnh và deployment.
6. Chưa có backend host miễn phí nào đáp ứng đủ D-39 cho sản phẩm thương mại (P-29).
7. Repo public: nội dung đã push coi như công khai vĩnh viễn. `main` chưa được GitHub bảo vệ (R19 ở [Open Findings](docs/planning/13_OPEN_FINDINGS.md)).

## Việc tiếp theo

- PO nghiệm thu R3b trước khi chuyển sang R4. Giữ nguyên API và các file SQL đã phát hành.

1. Với giá riêng, PO chạy sao lưu theo [bước 2 và 3](docs/accuracy/PUBLIC_PRICE_MIGRATION_PLAN.md#các-bước), rồi mới cho phép gỡ. Song song, xin phép bốn nguồn đợt 1 ([audit](docs/accuracy/PRICE_POLICY_AUDIT.md), mục 3 và 4).
2. PO duyệt hoặc sửa sáu điều kiện nghiệm thu V2 được đề xuất, chưa chốt, ở cuối [báo cáo V2](docs/accuracy/PRICE_V2_REPORT.md). P-10, P-17 giữ tạm (D-66).
3. PO quyết định bảo vệ `main` (R19), secret scanning (S1), license (**P-36**), **P-29**, tham số của bộ tính (**P-10**, **P-17**).
4. Ước lượng lại, rồi PO mới chốt **P-08** và **P-30**.

Technical debt: nhánh `docs/1-phase-0-acceptance`, `docs/3-phase-1-consolidation`, `docs/5-product-governance-scope`, `docs/7-public-docs-cleanup`, `docs/9-historical-docs-cleanup` và `docs/11-ui-ux-technology-research` đã merge, có thể xóa.
