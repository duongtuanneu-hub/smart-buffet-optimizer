# Sổ giá: thiết kế, benchmark và giới hạn

Quyết định: D-73 đến D-79. Cách dùng: [PRICE_LEDGER.md](PRICE_LEDGER.md).

## Mô hình dữ liệu

```mermaid
erDiagram
    ingredients ||--o{ ingredient_specs : "có quy cách"
    ingredients ||--o{ price_observations : "được bán"
    ingredient_specs |o--o{ price_observations : "NULL = UNKNOWN"
    restaurants ||--o{ dishes : "phục vụ"
    dishes ||--o{ dish_ingredients : "gồm"
    ingredients ||--o{ dish_ingredients : ""
    ingredient_specs |o--o{ dish_ingredients : "NULL = UNKNOWN"
    owner_groups ||--o{ source_owners : ""
    sources ||--o{ source_owners : "mới nhất có hiệu lực"
    sources ||--o{ rights_checks : "trang nói gì"
    sources ||--o{ rights_decisions : "PO quyết gì"
    sources ||--o{ price_observations : "bán"
    price_observations ||--o| observation_corrections : "được thay hoặc rút"
    price_observations ||--o{ observation_reviews : "được đối chiếu"
    price_releases ||--o{ release_prices : ""
    release_prices ||--o{ release_evidence : ""
    price_observations ||--o{ release_evidence : "tạo thành giá"
    price_releases ||--o{ release_decisions : "duyệt, phát hành, thu hồi"
    price_releases ||--o{ verification_locks : ""
    verification_locks ||--o| verification_openings : "mở một lần"
```

Mọi dòng còn thuộc về một `ledger_events`: việc gì, tên người ghi, lúc nào.

Năm khái niệm dễ lẫn được tách riêng: **nguyên liệu** (cua), **quy cách** (cua thịt sống 300–700 g), **món** (cua hấp bia), **nhà hàng** (nơi phục vụ món) và **nơi bán** (nơi có giá nguyên liệu).

Mười ba bảng ngoài bảy bảng tối thiểu có lý do riêng:

| Bảng | Vì sao cần |
| :--- | :--- |
| `ledger_events` | Đọc lại được sổ đúng như sau bất kỳ lần ghi nào; cũng là lịch sử |
| `owner_groups`, `source_owners` | Hai trang web có thể là một chủ, và điều đó thường biết sau |
| `rights_checks`, `rights_decisions` | Tách điều quan sát được khỏi quyết định của PO |
| `observation_corrections`, `observation_reviews` | Sửa sai và đối chiếu mà không đụng vào dòng gốc |
| `restaurants`, `dishes`, `dish_ingredients` | Một nguyên liệu dùng cho nhiều món, không hardcode theo món |
| `release_decisions` | Duyệt, phát hành và thu hồi có lịch sử |
| `verification_locks`, `verification_openings` | Chứng minh quy tắc có trước khi xem giá |

## Quy tắc

**Chỉ cho thêm.** Trigger trong database từ chối `UPDATE`, `DELETE` và `INSERT OR REPLACE` ở mọi bảng. Mỗi dòng có hash nội dung; `validate` tính lại hash và so cấu trúc bảng với bản gốc.

**Nhập liệu.** Một file mô tả là một transaction: tất cả hoặc không gì cả. Giá trị không đọc được thì chặn. Giá trị kém thì vẫn lưu và cảnh báo, để không làm đẹp số liệu. Giá thiếu là trống, không phải 0 và không lấy từ V1.

**Quyền sử dụng.** Bốn trạng thái: đã duyệt, bị hạn chế, chưa rõ, chưa kiểm tra. Chỉ quyết định của PO tạo ra "đã duyệt". Điều khoản không nhắc tới sao chép, hoặc không tìm thấy điều khoản, đều là "chưa rõ" và bị loại. Duyệt dùng trên máy khác với duyệt công khai giá tổng hợp.

**Lập giá.** Dùng đúng quy tắc của [V2](PRICE_V2_PROTOCOL.md), nhưng đọc quy cách từ dữ liệu:

1. Loại dòng bị đính chính, chưa có quyền, thuộc tập kiểm chứng, sai loại, sai cỡ, thiếu đơn vị... Không quy tắc nào nhìn vào mức giá.
2. Dòng trùng hệt nhau chỉ tính một lần.
3. Mỗi **chủ sở hữu** góp một số là trung vị các dòng của họ. Giá là trung vị các chủ, nên nơi bán có nhiều dòng không nặng ký hơn.
4. `--min-owners` chỉ đếm chủ đã được xác nhận. Nơi bán chưa ai kiểm tra được coi tạm là một chủ riêng và ghi rõ là chưa xác nhận.

**Bản giá** mang tên lấy từ hash của dữ liệu, quy tắc, giá và bằng chứng, nên cùng đầu vào cho cùng bản. Bản đã lập bị niêm phong. Dữ liệu thêm sau không đổi được bản cũ, vì bản cũ nhớ sự kiện cuối nó đã đọc. Độ tin cậy là số chủ và số quan sát, không phải xác suất.

**Kiểm chứng.** Nơi bán mới nhận vai trò từ hash của tên, trong một lần ghi trước khi có giá; database từ chối thứ tự ngược lại. Khi biết hai nơi bán là một chủ mà ở hai tập, chủ đó chuyển sang hiệu chỉnh, các dòng kiểm chứng cũ của họ không được tính và báo cáo ghi rò rỉ. Mỗi khóa mở một lần, chỉ cho giá ghi sau khi khóa.

## Trong mã

| Phần | File |
| :--- | :--- |
| Quy tắc, không có database | [domain/price_ledger.py](../../backend/src/smart_buffet/domain/price_ledger.py) |
| Nơi lưu cần làm được gì (D-53) | [application/ledger_ports.py](../../backend/src/smart_buffet/application/ledger_ports.py) |
| Nhập, chất lượng, bản giá và kiểm chứng | `price_import`, `ledger_quality`, `price_releases` trong [application](../../backend/src/smart_buffet/application) |
| SQLite, đọc CSV, sao lưu | `sqlite_ledger`, `ledger_files`, `ledger_backup` trong [infrastructure](../../backend/src/smart_buffet/infrastructure) |
| Cấu trúc bảng | [0001_ledger.sql](../../backend/src/smart_buffet/infrastructure/ledger_migrations/0001_ledger.sql). Đổi cấu trúc là thêm file `0002_...`, không sửa file này |

## Dữ liệu hiện có trong sổ

Nhập 294 quan sát của V2, ngày 2026-12-28. Tái lập bằng các lệnh ở [hướng dẫn](PRICE_LEDGER.md).

| | Hôm nay | Nếu mọi nguồn "chưa rõ" được duyệt |
| :--- | ---: | ---: |
| Nơi bán được dùng | 0 / 36 | 32 / 36 |
| Quan sát hiệu chỉnh được tính | 0 | 54 / 128 |
| Quy cách có giá | 0 / 25 | 21 / 25 |
| Chủ sở hữu đã xác nhận | 0 | 0 |

Cột phải cho đúng từng giá của V2, và có test giữ điều đó. Cột trái là 0 vì **chưa PO nào duyệt nguồn nào**; V2 cũ dùng cột `use` do AI ghi, và D-75 không coi đó là duyệt.

**Khi chỉ dùng nguồn đã đọc được điều khoản.** 30 nguồn có `use` = `yes`; 19 trong đó ghi "không tìm thấy" điều khoản, còn 11:

| Tập | Dòng đạt | Quy cách có giá | Có từ ba nguồn |
| :--- | ---: | ---: | ---: |
| Hiệu chỉnh, lệnh `draft --simulate silent` | 22 | 12 / 25 | 0 |
| Kiểm chứng | 17 | 10 / 25 | 0 |
| Gộp cả hai | 39 | 15 / 25 | 2 |

Vì vậy "39 dòng" và "12/25 quy cách, 0 quy cách có ba nguồn" đều đúng nhưng thuộc hai tập khác nhau. `homefarm` nằm trong 11 nguồn này dù trang của họ chỉ có thông tin pháp lý, không có điều khoản sử dụng; xét chặt hơn thì còn 10 nguồn và 36 dòng.

## Benchmark

Dữ liệu giả lập, seed 27: 1.000 món của 100 nhà hàng, dùng chung 200 nguyên liệu, 300 quy cách, 80 nơi bán. Máy Mac chip Apple, Python 3.14, SQLite 3.50. Chạy lại: `python -m benchmarks.benchmark_ledger --plans`.

BENCHMARK_TABLE

- **Đo thực tế:** các số trên, một lần chạy trên một máy. Thời gian nhập không gồm đọc file CSV.
- **Ước tính:** các việc quét cả sổ tăng gần như tuyến tính, nên một triệu quan sát có thể mất khoảng mười lần. Chưa đo.
- **Chưa kiểm chứng:** nhiều người dùng, máy khác, Windows, ổ đĩa mạng. Đây không phải bằng chứng sẵn sàng cho production và không có ngưỡng nào được PO chốt.

Mọi truy vấn theo quy cách, theo dòng trùng, theo thực đơn và theo bằng chứng đều đi qua index.

## Giới hạn và rủi ro còn lại

1. **Máy cá nhân không ngăn được người có quyền ghi file.** Họ có thể bỏ trigger, sửa rồi tính lại hash, hoặc mở file bằng công cụ khác để xem giá kiểm chứng. `validate` phát hiện sửa vụng về, không phát hiện người cố ý làm giả trọn vẹn. Muốn có bằng chứng mạnh hơn thì ghi mã khóa và mã nội dung ra nơi khác, ví dụ một Issue, trước khi thu thập.
2. **Tên người duyệt là tự khai.** Không có đăng nhập; quy ước là chỉ PO chạy `rights`, `approve` và `publish`.
3. **Nhóm chủ sở hữu mới chỉ là giả định:** 0 trên 36 đã xác nhận. Đặt tên nơi bán khác đi thì vai trò do hash cũng khác.
4. **Giá đã công khai.** Các dòng V2 từ 32 nguồn chưa rõ quyền vẫn nằm trong repo công khai và lịch sử Git (P-43).
5. **Hai file V2 không còn dùng để kiểm chứng mới:** giá của chúng đã được xem.
6. **Dữ liệu kém:** 282 trên 294 dòng đọc qua công cụ AI và chưa ai đối chiếu, 88 dòng không có đơn vị, 98 dòng không rõ khu vực.
7. **Chưa làm:** tính chỉ số trên tập kiểm chứng đã mở; quy đổi tiền tệ khác VND.
8. Sao lưu nằm trên cùng máy, không mã hóa. File chỉ chủ máy đọc được.
