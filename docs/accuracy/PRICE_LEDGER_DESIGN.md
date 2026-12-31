# Sổ giá: thiết kế, benchmark và giới hạn

Quyết định: D-73 đến D-83. Cách dùng: [PRICE_LEDGER.md](PRICE_LEDGER.md).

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

**Quyền sử dụng.** Bốn trạng thái: đã duyệt, bị hạn chế, chưa rõ, chưa kiểm tra. Chỉ quyết định của PO tạo ra "đã duyệt". Điều khoản không nhắc tới sao chép, hoặc không tìm thấy điều khoản, đều là "chưa rõ" và bị loại. Lần kiểm tra điều khoản phải có ngày, và lần mới hơn sẽ hủy lần duyệt cũ. Mỗi lượt duyệt ghi căn cứ: điều khoản cho phép, hoặc văn bản đồng ý (D-82); database từ chối lượt duyệt không có căn cứ. Duyệt dùng trên máy khác với duyệt công khai thương mại, và mỗi bản giá ghi phạm vi của nó, chỉ dùng nguồn được duyệt cho đúng phạm vi đó.

**Quyền đi theo trang web, không theo tên khai.** Một giá chỉ được tính khi trang đọc giá đúng là trang đã khai của nơi bán. Trang khác, hoặc nơi bán chưa khai trang, thì giá vẫn được lưu và cảnh báo nhưng bị cách ly: không vào bản giá, bản mô phỏng hay tập kiểm chứng được mở.

- **So tên miền:** bỏ `www.`, chữ hoa, dấu chấm cuối và cổng; tên có dấu so theo dạng mã hóa. Tên miền con là trang khác, vì có thể thuộc người khác. Tên không hợp lệ, tên có ký tự mà mỗi trình duyệt hiểu một kiểu (`ß`, `ς`), `localhost` và địa chỉ IPv6: ở nơi bán thì coi như chưa khai, ở dòng giá thì lệnh nhập từ chối.
- **Nơi bán có hai trang web:** khai thành hai nguồn, gộp chủ kèm căn cứ, rồi mới nhập giá; PO duyệt quyền từng trang. Phải gộp trước, vì mỗi nguồn mới được gán vai trò riêng và giá đã nhập ở vai trò kiểm chứng thì không chuyển sang hiệu chỉnh được.
- **Một trang khai dưới nhiều mã:** một mã bị cấm hoặc bị hạn chế thì lượt duyệt đã có của các mã khác bị hủy, và chỉ PO duyệt lại mới có hiệu lực, kể cả khi trang sau đó đổi điều khoản. Trang còn đang cấm thì phải duyệt bằng `--despite-terms`, riêng cho từng mã.

**Lập giá.** Quy tắc hiện tại là `price-rules-3`. Bản lập theo `price-rules-2` vẫn đọc, truy vết và tính lại được y như cũ, nhưng không duyệt hay phát hành được nữa; bản đã phát hành mà không đạt chính sách thì hết hiệu lực. Còn lại dùng đúng quy tắc của [V2](PRICE_V2_PROTOCOL.md), nhưng đọc quy cách từ dữ liệu:

1. Loại dòng bị đính chính, chưa có quyền, đọc ở trang khác, thuộc tập kiểm chứng, sai loại, sai cỡ, thiếu đơn vị... Không quy tắc nào nhìn vào mức giá.
2. Mỗi sản phẩm chỉ tính lần đọc mới nhất (D-83, xem dưới). Dòng trùng nhau trong một ngày chỉ tính một lần.
3. Mỗi **chủ sở hữu** góp một số là trung vị các dòng của họ. Giá là trung vị các chủ, nên nơi bán có nhiều dòng không nặng ký hơn.
4. Chỉ chủ đã xác minh, có căn cứ, mới góp giá (D-81). Mỗi pháp nhân là một chủ, dù mang bao nhiêu mã (xem dưới). Dòng của nơi bán chưa xác minh và dòng khuyến mãi (D-80) bị loại **trước** khi tính, nên không đổi được con số.

**Chính sách phát hành** nằm ở một chỗ, `POLICY` trong `modules/price_ledger/models.py`: đọc lại từ ngày 7, tối đa 14 ngày, 3 chủ, không khuyến mãi. Lệnh đặt được ngưỡng khác; lỏng hơn chính sách thì vẫn lập và lưu được để so sánh, nhưng không duyệt, phát hành hay khóa kiểm chứng được. Bản dựa trên giả định luôn mang tên `simulation-`.

**Một pháp nhân là một chủ.** Hai mã chủ có cùng tên, mã số thuế hoặc trang web là một chủ, kể cả khi nối qua mã thứ ba, dù mã đó không còn nơi bán nào. Quy tắc này được áp hai lần:

- **Khi ghi:** lệnh `owner` thử đúng quy tắc đọc ở dưới trên sổ như thể đã ghi, và từ chối nếu công ty đó sẽ có hai mã đang dùng.
- **Khi đọc:** mỗi lần lập, duyệt, phát hành, khóa hay hỏi bản có hiệu lực, sổ gộp lại từ dữ liệu đang có. Nhờ vậy sổ đã ghi sai từ trước, bản khôi phục, hay dòng ghi không qua chương trình cũng không làm một công ty thành hai chủ; bản đã phát hành dựa trên đó hết hiệu lực. Khi xét rò rỉ giữa hai tập, các mã từng dùng cũng được so.

- **Tách chủ:** nơi bán rời một chủ đã xác minh sang một mã không ghi tên pháp nhân hay mã số thuế thì vẫn được tính là chủ cũ, dù kéo theo nơi bán khác. Nếu không, tách một chủ làm ba là đủ số chủ. Lệnh `owner` từ chối ngay khi thấy trường hợp rõ ràng. Gộp nhầm thì ghi mỗi nơi bán vào mã có tên chủ thật của nó.
- **Lỡ ghi sai tên hay mã số thuế:** ghi lại nơi bán vào mã mới có **cả tên và mã số thuế đúng**, và có ít nhất một thứ trùng với bản cũ. Khi đó, và khi không còn nơi bán nào mang bản cũ, bản cũ thôi nối các chủ với nhau và không dùng lại được. Bản ghi mới nói ít hơn thì không sửa được gì.

Đây là phép chặn nhầm lẫn, không phải bằng chứng hai chủ khác nhau.

**Lần đọc mới nhất.** Hai dòng là của cùng một sản phẩm khi cùng nơi bán, nguyên liệu, địa chỉ trang và tên, và không có chi tiết nào trái nhau trong: quy cách, cỡ, khối lượng gói, khối lượng con, dạng hàng, loài, cấp, khu vực. Chi tiết chỉ một bên ghi thì không coi là khác. Địa chỉ được so sau khi bỏ `www`, dấu `/` cuối và mã theo dõi (`utm_*`, `gclid`, `fbclid`, `srsltid`, `_pos`... trong `modules/price_ledger/identity`); tên được so không phân biệt chữ hoa và khoảng trắng.

| Trường hợp | Kết quả |
| :--- | :--- |
| Có lần đọc ở ngày sau, hợp lệ hay không, kể cả đã rút hoặc thấy không khớp | Lần cũ không được tính |
| Cùng ngày, cùng giá mỗi kg | Tính một lần, chọn dòng ghi nhiều chi tiết nhất, không phụ thuộc mã quan sát |
| Cùng ngày, khác giá, hoặc một bên là khuyến mãi hay giá sỉ | Không lần nào được tính, cho tới khi lần sai bị rút hoặc thấy không khớp |
| Cùng ngày, một lần không thấy giá | Lần có giá được tính |
| Không ghi tên sản phẩm | Không được tính, và được coi là lần đọc của mọi sản phẩm trên trang đó |
| Quy cách UNKNOWN | Được coi là lần đọc của mọi quy cách có cùng tên và trang |
| Đã đính chính, có bản thay thế | Bản thay thế nói thay cho nó |
| Có lần đọc mới sau khi lập bản giá, hoặc lần từng bị coi là không khớp nay được xác nhận đúng | Bản đó không duyệt được; nếu đã phát hành thì hết hiệu lực |

Tập kiểm chứng theo cùng quy tắc khi mở. Quy tắc cũ `price-rules-2` không có phần này nên vẫn tính lại được như trước.

**Bản giá** mang tên lấy từ hash của dữ liệu, quy tắc, giá và bằng chứng, nên cùng đầu vào cho cùng bản. Bản đã lập bị niêm phong. Dữ liệu thêm sau không đổi được bản cũ, vì bản cũ nhớ sự kiện cuối nó đã đọc. Độ tin cậy là số chủ và số quan sát, không phải xác suất.

**Phát hành.** Mọi điều kiện được xét lại khi duyệt và khi phát hành: tuổi của giá tính đến ngày quyết định, dòng đã đính chính, nơi bán đã đổi chủ, quyền đã mất. Bản đang phát hành chỉ có hiệu lực khi giá của nó còn đứng vững: một nguồn mất quyền, một giá quá 14 ngày, một dòng bị đính chính hay thấy không khớp, một sản phẩm có lần đọc mới, hoặc một nơi bán đổi chủ là hết hiệu lực. Chỉ xét các dòng đã tạo ra giá; dòng của quy cách không đủ chủ thì không ảnh hưởng. **Cả bản** hết hiệu lực dù chỉ một giá hỏng, vì bản đã niêm phong không bớt đi một giá được. Đồng hồ máy bị lùi về trước ngày đọc giá cũng coi là không dùng được. Dấu hiệu rò rỉ giữa hai tập làm hỏng việc kiểm chứng chứ không làm sai giá, nên chỉ hiện cảnh báo và chặn bản phát hành kế tiếp. Khi thu hồi, bản trước có hiệu lực lại theo cùng điều kiện.

**Kiểm chứng.** Nơi bán mới nhận vai trò từ hash của tên, trong một lần ghi trước khi có giá; database từ chối thứ tự ngược lại. Trước khi mở, không lệnh nào cho xem hay gợi ý các giá kiểm chứng.

- **Rò rỉ.** Hai nơi bán có liên hệ khi dùng chung một trang web, hoặc từng được xác nhận là một chủ, kể cả dưới hai mã có cùng tên hay mã số thuế. Liên hệ bắc cầu qua nơi thứ ba, kể cả nơi chưa có giá. Một nhóm có liên hệ mà có giá ở cả hai tập thì sổ chặn phát hành và chặn mở tập. Cách gỡ: gộp hết vào một mã chủ mới, hoặc rút mọi giá của một bên.
- **Gộp chủ có mặt ở hai tập.** Chủ đó thành hiệu chỉnh và các dòng kiểm chứng cũ của họ không được tính. Nơi bán hay trang web từng có giá kiểm chứng chỉ được nhập giá hiệu chỉnh đọc sau ngày của dòng kiểm chứng cuối cùng, dù khai báo lại bằng mã khác.
- **Chính sách trong kiểm chứng.** Chỉ khóa được bản hôm nay phát hành được. Lúc mở, giá khuyến mãi, chủ chưa xác minh và nguồn không có căn cứ quyền bị bỏ qua. Tuổi 14 ngày **không** áp dụng cho giá kiểm chứng, vì nó là chuẩn để so ở ngày đọc, không phải giá đem phát hành.
- **Mở tập.** Mỗi khóa mở một lần, chỉ cho giá vừa đọc vừa ghi từ ngày khóa trở đi, của nguồn đã được duyệt. Cần duyệt nguồn trước khi mở: giá bị bỏ qua ở một lần mở thì các lần sau cũng không lấy lại được. Sổ từ chối khi nơi bán kiểm chứng có liên hệ với nơi bán đã tạo ra bản giá bị khóa, kể cả khi giá đã rút sau đó, vì bản bị khóa vẫn chứa ảnh hưởng của giá ấy.

## Trong mã

| Phần | File |
| :--- | :--- |
| Quy tắc, không có database | [modules/price_ledger/models.py](../../backend/src/smart_buffet/modules/price_ledger/models.py); khi nào là cùng chủ, cùng sản phẩm: [modules/price_ledger/identity.py](../../backend/src/smart_buffet/modules/price_ledger/identity.py) |
| Nơi lưu cần làm được gì (D-53) | [modules/price_ledger/ledger_ports.py](../../backend/src/smart_buffet/modules/price_ledger/ledger_ports.py) |
| Nhập, chất lượng, bản giá và kiểm chứng | `price_import`, `ledger_quality`, `price_releases` trong [modules/price_ledger](../../backend/src/smart_buffet/modules/price_ledger) |
| SQLite, đọc CSV, sao lưu | `repository`, `ledger_files`, `ledger_backup` trong [modules/price_ledger](../../backend/src/smart_buffet/modules/price_ledger) |
| Cấu trúc bảng | [0001_ledger.sql](../../backend/src/smart_buffet/modules/price_ledger/ledger_migrations/0001_ledger.sql). [0002_release_policy.sql](../../backend/src/smart_buffet/modules/price_ledger/ledger_migrations/0002_release_policy.sql) thêm căn cứ của quyền và của chủ. File đã merge thì không sửa, đổi cấu trúc là thêm file mới |

## Dữ liệu hiện có trong sổ

294 quan sát của V2, đọc ngày 2026-12-28; chưa giá nào phát hành được. Số liệu theo chính sách, nguồn và nguyên liệu cần ưu tiên: [PRICE_POLICY_AUDIT.md](PRICE_POLICY_AUDIT.md).

Ba dòng bị cách ly vì không đọc ở trang của nơi bán: `PC041` khai nơi bán `winmart` nhưng đọc trên một trang báo; `PC042` và `PC045` thuộc `hahien`, nơi bán không có trang web. Không giá V2 nào dùng ba dòng này.

## Benchmark

Dữ liệu giả lập, seed 27: 1.000 món của 100 nhà hàng, dùng chung 200 nguyên liệu, 300 quy cách, 80 nơi bán. Máy Mac chip Apple, Python 3.14, SQLite 3.50. Chạy lại: `python -m benchmarks.benchmark_ledger --plans`.

| Việc | 10.000 quan sát | 100.000 quan sát |
| :--- | ---: | ---: |
| Nhập thử (dry-run) | 1,06 s | 12,94 s |
| Nhập | 1,04 s, 9.570 dòng/s | 13,56 s, 7.374 dòng/s |
| Nhập lại cùng dữ liệu | 0,29 s | 2,88 s |
| Kiểm tra toàn vẹn | 0,43 s | 4,47 s |
| Báo cáo chất lượng | 0,72 s | 8,09 s |
| Lập bản nháp | 0,87 s | 6,62 s |
| Mỗi bản nháp thêm vào file | 0,8 MB | 7,5 MB |
| Tính lại bản nháp để đối chiếu | 0,90 s | 6,14 s |
| Xét điều kiện phát hành | 1,09 s | 8,30 s |
| Hỏi bản đang có hiệu lực, p50 / p95 | 182,0 / 187,1 ms | 2015,6 / 2192,3 ms |
| Truy một giá về mọi quan sát, p50 / p95 | 37,4 / 42,6 ms | 176,3 / 221,3 ms |
| Giá cho thực đơn một nhà hàng, p50 / p95 | 0,9 / 1,2 ms | 1,2 / 1,8 ms |
| Đọc một quan sát, p50 / p95 | 0,9 / 1,4 ms | 1,2 / 1,8 ms |
| 4 luồng đọc trong lúc 1 luồng ghi | 0 lỗi; đọc p95 12,7 ms; ghi 100 dòng p50 102 ms | 0 lỗi; đọc p95 13,0 ms; ghi 100 dòng p50 339 ms |
| Người ghi thứ hai chờ trong lúc nhập cả tập | ghi được sau 1,2 s | ghi được sau 16,9 s |
| Dung lượng file | 8,5 MB | 68,7 MB |
| Sao lưu, gồm kiểm tra | 0,56 s | 5,20 s |
| Kiểm tra bản sao lưu | 0,55 s | 5,13 s |
| Khôi phục, gồm kiểm tra | 1,25 s | 11,68 s |
| Bộ nhớ cao nhất của tiến trình | 123 MB | 844 MB |

- **Đo thực tế:** các số trên (Issue #29), một lần chạy trên một máy, sau khi thêm quy tắc lần đọc mới nhất. Một phần năm dữ liệu giả lập là lần đọc lại. Quy tắc này làm báo cáo chất lượng ở cỡ 100.000 chậm từ 5,0 lên 8,1 giây, lập bản nháp từ 5,1 lên 6,6 giây; hỏi bản đang có hiệu lực không đổi đáng kể. Thời gian nhập không gồm đọc file CSV. Dòng "thực đơn" đo một câu SQL trên bản giá đã lập, chưa có lệnh nào dùng nó.
- **Ghi cùng lúc:** mỗi lúc chỉ một người ghi. Người thứ hai chờ tối đa 60 giây rồi báo bận; người đọc không phải chờ.
- **Hỏi bản đang có hiệu lực** kiểm tra lại từng nguồn trên cả sổ nên chậm dần theo số quan sát. App chưa gọi việc này; trước khi nối vào app thì cần chỉ đọc các dòng của bản đang phát hành.
- **Ước tính:** các việc quét cả sổ tăng gần như tuyến tính, nên một triệu quan sát có thể mất khoảng mười lần. Bộ nhớ cũng tăng theo số dòng nhập trong một lần, nên lô rất lớn cần chia nhỏ. Chưa đo.
- **Chưa kiểm chứng:** nhiều người dùng, máy khác, Windows, ổ đĩa mạng. Đây không phải bằng chứng sẵn sàng cho production và không có ngưỡng nào được PO chốt.

Mọi truy vấn theo quy cách, theo dòng trùng, theo thực đơn và theo bằng chứng đều đi qua index.

## Giới hạn và rủi ro còn lại

1. **Máy cá nhân không ngăn được người có quyền ghi file.** Họ có thể bỏ trigger, sửa rồi tính lại hash, hoặc mở file bằng công cụ khác để xem giá kiểm chứng. `validate` phát hiện sửa vụng về, không phát hiện người cố ý làm giả trọn vẹn. Muốn có bằng chứng mạnh hơn thì ghi mã khóa và mã nội dung ra nơi khác, ví dụ một Issue, trước khi thu thập.
2. **Tên người duyệt là tự khai.** Không có đăng nhập; quy ước là chỉ PO chạy `rights`, `approve` và `publish`.
3. **Chưa chủ sở hữu nào được xác minh.** Sổ kiểm tra có căn cứ và mã số thuế đúng dạng, không tra cứu mã đó với cơ quan nào: người ghi tự chịu trách nhiệm. Hai tên viết khác nhau của một công ty hoặc mã số thuế ghi theo cách lạ thì sổ không nhận ra. Khi thêm nơi bán vào một chủ đã có, bằng chứng mới chỉ nằm trong nhật ký. Đặt tên nơi bán khác đi thì vai trò do hash cũng khác.
4. **Giá đã công khai.** Các dòng V2 từ 32 nguồn chưa rõ quyền vẫn nằm trong repo công khai và lịch sử Git. PO đã chọn cách xử lý (D-84), công cụ đã sẵn sàng, [chưa gỡ gì](PUBLIC_PRICE_MIGRATION_PLAN.md).
5. **Hai file V2 không còn dùng để kiểm chứng mới:** giá của chúng đã được xem.
6. **Dữ liệu kém:** 282 trên 294 dòng đọc qua công cụ AI và chưa ai đối chiếu, 88 dòng có giá nhưng không có đơn vị, 98 dòng không rõ khu vực.
7. **"Đọc trong ngày khóa" chỉ chính xác tới ngày.** Giá đọc buổi sáng rồi khóa buổi chiều vẫn được coi là mới. Ngày đọc cũng là tự khai.
8. **Mỗi bản nháp chép lại toàn bộ bằng chứng của nó** (xem bảng benchmark). Không có lệnh dọn, vì sổ chỉ cho thêm.
9. **Khuyến mãi do người đọc giá ghi.** Giá giảm mà không được đánh dấu thì sổ không biết. Ba ngưỡng của D-80, D-81 là thử nghiệm, chưa có evidence cho thấy giá trong 14 ngày còn đúng.
10. **Chính sách nằm ở tầng ứng dụng.** Database chỉ bắt buộc phải có căn cứ của quyền và của chủ; người ghi thẳng vào file vẫn thêm được dòng "phát hành", và `active` chỉ xét lại chính sách và nguồn, không tính lại giá. Bản có giá bị làm giả thì `validate` phát hiện, nên chạy `validate` trước khi tin một bản.
11. **Chưa làm:** tính chỉ số trên tập kiểm chứng đã mở; quy đổi tiền tệ khác VND.
12. **Khôi phục bản sao lưu cũ** làm mất các lần thu hồi và hạn chế ghi sau nó. Lệnh có nhắc.
13. **Sao lưu** nằm trên cùng máy, không mã hóa; file chỉ chủ máy đọc được. Mã `.sha256` phát hiện file hỏng, không phát hiện file bị cố ý làm giả, nên chỉ khôi phục bản do chính mình tạo. Bị tắt giữa chừng có thể để lại file `.partial`, xóa được.
14. **Sàn thương mại:** hai người bán khác nhau trên cùng một tên miền bị coi là một chủ, và là rò rỉ nếu ở hai tập. Sổ chọn chặn nhầm thay vì bỏ sót; cách xử lý sàn cần PO quyết khi có nguồn như vậy.
15. **Ghi nhầm có giá của nó.** Gộp nhầm chủ hoặc ghi nhầm trang web mà gây rò rỉ thì phải rút giá của một bên. Nếu đã khóa mà rút bên hiệu chỉnh thì còn phải khóa lại một bản giá không dùng nơi bán đó; khóa mới không mở được giá kiểm chứng đã thu trước nó, phải đọc giá mới. Ghi nhầm trang của một nơi bán hiệu chỉnh vào dòng kiểm chứng thì nơi bán ấy không nhập được giá đọc từ ngày đó trở về trước, kể cả khi đã rút dòng nhầm. Rút nhầm một dòng thì không nhập lại đúng dòng đó được; lần đọc ở ngày khác thì được.
16. **Sổ chỉ nhận ra liên hệ đã được ghi.** Một nơi bán khai báo lại bằng mã khác và trang web khác thì được coi là mới. Tên miền con, ví dụ `m.shop.vn` và `shop.vn`, được coi là hai trang. Sổ so địa chỉ được ghi, không mở trang: địa chỉ khai sai hoặc trang chuyển hướng thì chỉ người đối chiếu mới thấy. Giá hiệu chỉnh đã xem rồi rút vẫn có thể được ghi lại thành giá kiểm chứng của một mã mới, nếu bản giá bị khóa không dùng nơi bán cũ.
17. **Sản phẩm được nhận ra bằng tên và địa chỉ trang.** Shop đổi tên, đổi địa chỉ, hoặc người đọc ghi khác khu vực, dạng hàng hay cỡ thì sổ coi là sản phẩm khác, và giá cũ còn được tính tới khi quá 14 ngày. `report` cảnh báo từng giá đang được tính mà trang của nó đã được đọc lại sau đó; khác trang thì không. Chiều ngược lại, một dòng không ghi tên làm mất giá của mọi sản phẩm cùng quy cách trên trang đó: sổ chọn thiếu giá thay vì dùng giá cũ.
18. **Hai công ty thật sự trùng tên** bị coi là một chủ. Ghi tên đầy đủ của pháp nhân để tránh. Mã số thuế của công ty khác được nhắc tới trong căn cứ cũng gây gộp nhầm; số điện thoại 10 chữ số cũng vậy, khoảng một trên mười một số có dạng mã số thuế. Ghi nhầm mã số thuế cho một chủ **không có** mã thì chưa có cách gỡ gọn: chủ đó vẫn bị gộp với công ty có mã ấy, tức là thiếu chủ chứ không thừa. Tương tự khi nơi bán mang bản ghi sai đã chuyển sang một chủ khác tên: bản sai vẫn nối tên và mã nó ghi. Muốn gỡ thì đưa một nơi bán của công ty **có tên** trong bản sai vào bản đó, rồi ghi lại nó vào mã mới với đủ tên và mã số thuế. Vì vậy đừng ghi mã số thuế khi chưa chắc.
19. **Tập kiểm chứng chưa mở vẫn để lộ một chút:** hai giá ẩn cùng ngày trái nhau thì không lần nào mở được, nên lần mở cho biết là chúng trái nhau, không cho biết giá.
20. **Chặn số định danh cá nhân là phép đỡ:** chỉ soát tên và căn cứ của chủ, không soát số nằm trong URL hay trong các ghi chú khác. Số ghi lẫn với số khác theo cách lạ có thể lọt; vài số điện thoại hoặc ngày ghi liền nhau đủ 12 chữ số lại bị từ chối, ghi tách ra là được.
21. **Tên chủ là lời khai của người ghi.** Sổ nhận ra vài cách ghi rỗng ("-", "N/A", "chưa rõ"), không nhận ra mọi cách, ví dụ "công ty". Ghi lại một công ty mà bỏ sót tên hay mã số thuế cũ, rồi ghi một nơi bán khác của nó dưới đúng thứ bị bỏ sót, thì công ty đó thành hai chủ: sổ không phân biệt được với một lần sửa sai thật. `report` cảnh báo `once_one_owner`; hãy xem cảnh báo này trước khi duyệt bản giá.
22. **Hàng nghìn dòng cùng tên trên một trang mà mỗi dòng ghi thiếu một chi tiết khác nhau** làm báo cáo chậm theo bình phương: khoảng 11 giây với 4.000 dòng như vậy.
