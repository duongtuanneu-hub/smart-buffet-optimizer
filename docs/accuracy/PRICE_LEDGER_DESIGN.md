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

**Chỉ cho thêm.** Trigger trong database từ chối `UPDATE`, `DELETE` và `INSERT OR REPLACE` ở mọi bảng, và không bảng nào có số dòng ẩn để lách qua. `validate` tính lại hash của quan sát, quy cách, nơi bán, quyền, đính chính, đối chiếu và bản giá, rồi so cấu trúc bảng với bản gốc. Các bảng còn lại không có hash: món, nhà hàng, liên kết món, liên kết nơi bán với chủ, quyết định phát hành, khóa, lần mở và nhật ký.

**Nhập liệu.** Một file mô tả là một transaction: tất cả hoặc không gì cả. Giá trị không đọc được thì chặn. Giá trị kém thì vẫn lưu và cảnh báo, để không làm đẹp số liệu. Giá thiếu là trống, không phải 0 và không lấy từ V1. Giá lệch quá 2,5 lần trung vị của quy cách chỉ bị cảnh báo; con số 2,5 là mức tạm, không ảnh hưởng tới giá nào.

**Đính chính.** Dòng cũ còn nguyên, dòng mới thay nó. Các bản chép giống hệt dòng sai cũng được rút cùng lúc, và không nhập lại được dưới mã khác. Dòng cùng giá nhưng ghi khác, ví dụ khác loài, thì giữ nguyên và báo để PO xem. Dòng bị đối chiếu là không khớp cũng theo cách này. Bản thay thế phải qua đúng các kiểm tra của lệnh nhập. Với giá kiểm chứng chưa mở, sổ không rút theo bản chép nào, vì làm thế sẽ lộ giá.

**Quyền sử dụng.** Bốn trạng thái: đã duyệt, bị hạn chế, chưa rõ, chưa kiểm tra. Chỉ quyết định của PO tạo ra "đã duyệt". Điều khoản không nhắc tới sao chép, hoặc không tìm thấy điều khoản, đều là "chưa rõ" và bị loại. Lần kiểm tra điều khoản phải có ngày, và lần mới hơn sẽ hủy lần duyệt cũ. Duyệt dùng trên máy khác với duyệt công khai giá tổng hợp.

**Quyền đi theo trang web, không theo tên khai.** Một giá chỉ được tính khi trang đọc giá đúng là trang đã khai của nơi bán. Trang khác, hoặc nơi bán chưa khai trang, thì giá vẫn được lưu và cảnh báo nhưng bị cách ly: không vào bản giá, bản mô phỏng hay tập kiểm chứng được mở.

- **So tên miền:** bỏ `www.`, chữ hoa, dấu chấm cuối và cổng; tên có dấu so theo dạng mã hóa. Tên miền con là trang khác, vì có thể thuộc người khác. Tên không hợp lệ, tên có ký tự mà mỗi trình duyệt hiểu một kiểu (`ß`, `ς`), `localhost` và địa chỉ IPv6: ở nơi bán thì coi như chưa khai, ở dòng giá thì lệnh nhập từ chối.
- **Nơi bán có hai trang web:** khai thành hai nguồn, gộp chủ kèm căn cứ, rồi mới nhập giá; PO duyệt quyền từng trang. Phải gộp trước, vì mỗi nguồn mới được gán vai trò riêng và giá đã nhập ở vai trò kiểm chứng thì không chuyển sang hiệu chỉnh được.
- **Một trang khai dưới nhiều mã:** một mã bị cấm hoặc bị hạn chế thì lượt duyệt đã có của các mã khác bị hủy, và chỉ PO duyệt lại mới có hiệu lực, kể cả khi trang sau đó đổi điều khoản. Trang còn đang cấm thì phải duyệt bằng `--despite-terms`, riêng cho từng mã.

**Lập giá.** Từ `price-rules-2` có thêm điều kiện trang web ở trên. Bản lập theo quy tắc cũ không duyệt hay phát hành được nữa; bản cũ đã phát hành mà có dòng đọc ở trang khác thì hết hiệu lực. Còn lại dùng đúng quy tắc của [V2](PRICE_V2_PROTOCOL.md), nhưng đọc quy cách từ dữ liệu:

1. Loại dòng bị đính chính, chưa có quyền, đọc ở trang khác, thuộc tập kiểm chứng, sai loại, sai cỡ, thiếu đơn vị... Không quy tắc nào nhìn vào mức giá.
2. Dòng trùng hệt nhau chỉ tính một lần.
3. Mỗi **chủ sở hữu** góp một số là trung vị các dòng của họ. Giá là trung vị các chủ, nên nơi bán có nhiều dòng không nặng ký hơn.
4. `--min-owners` chỉ đếm chủ đã được xác nhận. Nơi bán chưa ai kiểm tra được coi tạm là một chủ riêng và ghi rõ là chưa xác nhận.

**Bản giá** mang tên lấy từ hash của dữ liệu, quy tắc, giá và bằng chứng, nên cùng đầu vào cho cùng bản. Bản đã lập bị niêm phong. Dữ liệu thêm sau không đổi được bản cũ, vì bản cũ nhớ sự kiện cuối nó đã đọc. Độ tin cậy là số chủ và số quan sát, không phải xác suất.

**Phát hành.** Mọi điều kiện được xét lại khi duyệt và khi phát hành: tuổi của giá tính đến ngày quyết định, dòng đã đính chính, nơi bán đã đổi chủ, quyền đã mất. Bản đang phát hành hết hiệu lực ngay khi một nguồn của nó mất quyền; các vấn đề khác, kể cả giá quá hạn, chỉ hiện cảnh báo để PO quyết. Khi thu hồi, bản trước chỉ có hiệu lực lại nếu không có vấn đề nào đã biết.

**Kiểm chứng.** Nơi bán mới nhận vai trò từ hash của tên, trong một lần ghi trước khi có giá; database từ chối thứ tự ngược lại. Trước khi mở, không lệnh nào cho xem hay gợi ý các giá kiểm chứng.

- **Rò rỉ.** Hai nơi bán có liên hệ khi dùng chung một trang web, hoặc từng được xác nhận là một chủ. Liên hệ bắc cầu qua nơi thứ ba, kể cả nơi chưa có giá. Một nhóm có liên hệ mà có giá ở cả hai tập thì sổ chặn phát hành và chặn mở tập. Cách gỡ: gộp hết vào một mã chủ mới, hoặc rút mọi giá của một bên.
- **Gộp chủ có mặt ở hai tập.** Chủ đó thành hiệu chỉnh và các dòng kiểm chứng cũ của họ không được tính. Nơi bán hay trang web từng có giá kiểm chứng chỉ được nhập giá hiệu chỉnh đọc sau ngày của dòng kiểm chứng cuối cùng, dù khai báo lại bằng mã khác.
- **Mở tập.** Mỗi khóa mở một lần, chỉ cho giá vừa đọc vừa ghi từ ngày khóa trở đi, của nguồn đã được duyệt. Cần duyệt nguồn trước khi mở: giá bị bỏ qua ở một lần mở thì các lần sau cũng không lấy lại được. Sổ từ chối khi nơi bán kiểm chứng có liên hệ với nơi bán đã tạo ra bản giá bị khóa, kể cả khi giá đã rút sau đó, vì bản bị khóa vẫn chứa ảnh hưởng của giá ấy.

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

Ba dòng bị cách ly vì đọc trên một trang báo: `PC041` khai nơi bán `winmart`, còn `PC042` và `PC045` thuộc `hahien`, nơi bán không có trang web. Không giá V2 nào dùng ba dòng này.

**Khi chỉ dùng nguồn đã đọc được điều khoản.** 30 nguồn có `use` = `yes`; 19 trong đó ghi "không tìm thấy" điều khoản, còn 11:

| Tập | Dòng đạt | Quy cách có giá | Có từ ba nguồn |
| :--- | ---: | ---: | ---: |
| Hiệu chỉnh, lệnh `draft --simulate silent` | 22 | 12 / 25 | 0 |
| Kiểm chứng | 17 | 10 / 25 | 0 |
| Gộp cả hai | 39 | 15 / 25 | 2 |

Vì vậy "39 dòng" và "12/25 quy cách, 0 quy cách có ba nguồn" đều đúng nhưng thuộc hai tập khác nhau. Hai trong 11 nguồn thật ra cũng không có điều khoản sử dụng: trang của `homefarm` chỉ có thông tin pháp lý, trang của `kiwifood` là mẫu chính sách riêng tư. Xét chặt hơn thì còn 9 nguồn và 36 dòng.

## Benchmark

Dữ liệu giả lập, seed 27: 1.000 món của 100 nhà hàng, dùng chung 200 nguyên liệu, 300 quy cách, 80 nơi bán. Máy Mac chip Apple, Python 3.14, SQLite 3.50. Chạy lại: `python -m benchmarks.benchmark_ledger --plans`.

| Việc | 10.000 quan sát | 100.000 quan sát |
| :--- | ---: | ---: |
| Nhập thử (dry-run) | 0,93 s | 12,55 s |
| Nhập | 0,95 s (10.550 dòng/s) | 11,96 s (8.364 dòng/s) |
| Nhập lại cùng dữ liệu | 0,30 s | 2,89 s |
| Kiểm tra toàn vẹn | 0,40 s | 4,27 s |
| Báo cáo chất lượng | 0,35 s | 3,86 s |
| Lập bản nháp | 0,69 s | 4,21 s |
| Mỗi bản nháp thêm vào file | 1,0 MB | 9,3 MB |
| Tính lại bản nháp để đối chiếu | 0,72 s | 3,71 s |
| Truy một giá về mọi quan sát, p50 / p95 | 32,4 / 37,6 ms | 154,7 / 197,7 ms |
| Giá cho thực đơn một nhà hàng, p50 / p95 | 0,9 / 1,2 ms | 0,9 / 1,2 ms |
| Đọc một quan sát, p50 / p95 | 1,0 / 1,2 ms | 0,9 / 1,2 ms |
| 4 luồng đọc trong lúc 1 luồng ghi | 0 lỗi; đọc p95 14,0 ms | 0 lỗi; đọc p95 11,8 ms |
| Ghi 100 dòng trong lúc đó, p50 | 120 ms | 316 ms |
| Người ghi thứ hai chờ khi đang nhập cả tập | 1,2 s | 14,1 s |
| Dung lượng file | 8,6 MB | 70,5 MB |
| Sao lưu / kiểm tra bản sao lưu | 0,57 / 0,56 s | 4,87 / 4,74 s |
| Khôi phục, gồm kiểm tra | 1,25 s | 11,07 s |
| Bộ nhớ cao nhất của tiến trình | 122 MB | 840 MB |

- **Đo thực tế:** các số trên, một lần chạy trên một máy. Thời gian nhập không gồm đọc file CSV. Dòng "thực đơn" đo một câu SQL trên bản giá đã lập, chưa có lệnh nào dùng nó.
- **Ghi cùng lúc:** mỗi lúc chỉ một người ghi. Người thứ hai chờ tối đa 60 giây rồi báo bận; người đọc không phải chờ.
- **Ước tính:** các việc quét cả sổ tăng gần như tuyến tính, nên một triệu quan sát có thể mất khoảng mười lần. Bộ nhớ cũng tăng theo số dòng nhập trong một lần, nên lô rất lớn cần chia nhỏ. Chưa đo.
- **Chưa kiểm chứng:** nhiều người dùng, máy khác, Windows, ổ đĩa mạng. Đây không phải bằng chứng sẵn sàng cho production và không có ngưỡng nào được PO chốt.

Mọi truy vấn theo quy cách, theo dòng trùng, theo thực đơn và theo bằng chứng đều đi qua index.

## Giới hạn và rủi ro còn lại

1. **Máy cá nhân không ngăn được người có quyền ghi file.** Họ có thể bỏ trigger, sửa rồi tính lại hash, hoặc mở file bằng công cụ khác để xem giá kiểm chứng. `validate` phát hiện sửa vụng về, không phát hiện người cố ý làm giả trọn vẹn. Muốn có bằng chứng mạnh hơn thì ghi mã khóa và mã nội dung ra nơi khác, ví dụ một Issue, trước khi thu thập.
2. **Tên người duyệt là tự khai.** Không có đăng nhập; quy ước là chỉ PO chạy `rights`, `approve` và `publish`.
3. **Nhóm chủ sở hữu mới chỉ là giả định:** 0 trên 36 đã xác nhận. Đặt tên nơi bán khác đi thì vai trò do hash cũng khác.
4. **Giá đã công khai.** Các dòng V2 từ 32 nguồn chưa rõ quyền vẫn nằm trong repo công khai và lịch sử Git (P-43).
5. **Hai file V2 không còn dùng để kiểm chứng mới:** giá của chúng đã được xem.
6. **Dữ liệu kém:** 282 trên 294 dòng đọc qua công cụ AI và chưa ai đối chiếu, 88 dòng có giá nhưng không có đơn vị, 98 dòng không rõ khu vực.
7. **"Đọc trong ngày khóa" chỉ chính xác tới ngày.** Giá đọc buổi sáng rồi khóa buổi chiều vẫn được coi là mới. Ngày đọc cũng là tự khai.
8. **Mỗi bản nháp chép lại toàn bộ bằng chứng của nó** (xem bảng benchmark). Không có lệnh dọn, vì sổ chỉ cho thêm.
9. **Chưa làm:** tính chỉ số trên tập kiểm chứng đã mở; quy đổi tiền tệ khác VND.
10. **Sao lưu** nằm trên cùng máy, không mã hóa; file chỉ chủ máy đọc được. Mã `.sha256` phát hiện file hỏng, không phát hiện file bị cố ý làm giả, nên chỉ khôi phục bản do chính mình tạo. Bị tắt giữa chừng có thể để lại file `.partial`, xóa được.
11. **Sàn thương mại:** hai người bán khác nhau trên cùng một tên miền bị coi là rò rỉ nếu ở hai tập. Sổ chọn chặn nhầm thay vì bỏ sót; cách xử lý sàn cần PO quyết khi có nguồn như vậy.
12. **Ghi nhầm có giá của nó.** Gộp nhầm chủ hoặc ghi nhầm trang web mà gây rò rỉ thì phải rút giá của một bên. Nếu đã khóa mà rút bên hiệu chỉnh thì còn phải khóa lại một bản giá không dùng nơi bán đó; khóa mới không mở được giá kiểm chứng đã thu trước nó, phải đọc giá mới. Ghi nhầm trang của một nơi bán hiệu chỉnh vào dòng kiểm chứng thì nơi bán ấy không nhập được giá đọc từ ngày đó trở về trước, kể cả khi đã rút dòng nhầm. Rút nhầm một dòng thì không nhập lại đúng dòng đó được; lần đọc ở ngày khác thì được.
13. **Sổ chỉ nhận ra liên hệ đã được ghi.** Một nơi bán khai báo lại bằng mã khác và trang web khác thì được coi là mới. Tên miền con, ví dụ `m.shop.vn` và `shop.vn`, được coi là hai trang. Sổ so địa chỉ được ghi, không mở trang: địa chỉ khai sai hoặc trang chuyển hướng thì chỉ người đối chiếu mới thấy. Giá hiệu chỉnh đã xem rồi rút vẫn có thể được ghi lại thành giá kiểm chứng của một mã mới, nếu bản giá bị khóa không dùng nơi bán cũ.
