# Sổ giá: hướng dẫn sử dụng

Sổ giá lưu từng lần nhìn thấy một mức giá: giá nào, ở đâu, ngày nào, ai đọc, có được dùng không. Đã ghi thì không sửa, không xóa; ghi sai thì thêm dòng đính chính. **App chưa dùng sổ giá** (D-79), nên mọi lệnh ở đây không làm đổi kết quả của app.

Cách hoạt động bên trong: [PRICE_LEDGER_DESIGN.md](PRICE_LEDGER_DESIGN.md).

## Chuẩn bị

Mở Terminal ở thư mục dự án:

```bash
cd backend
alias sogia='PYTHONPATH=src .venv/bin/python -m smart_buffet.ledger_cli'
sogia init
```

Sổ nằm ở `~/.smart-buffet/price_ledger.sqlite3`, bản sao lưu ở `~/.smart-buffet/backups`. Lệnh từ chối mọi nơi nằm trong thư mục Git, để giá thô không lên repo (D-74). Lệnh `alias` chỉ có tác dụng trong cửa sổ Terminal đang mở.

## Nhập dữ liệu

```bash
sogia import ../docs/accuracy/data/ledger/manifest.json --dry-run   # thử, không lưu gì
sogia import ../docs/accuracy/data/ledger/manifest.json             # lưu
sogia report                                                        # chất lượng dữ liệu
sogia validate                                                      # sổ có nguyên vẹn không
```

- Có một lỗi là không nhập gì cả. Mỗi lỗi ghi rõ file và dòng.
- Cảnh báo không chặn: giá thiếu đơn vị, không rõ cỡ hay lệch xa vẫn được lưu, và báo cáo cho biết vì sao không được tính.
- Nhập lại cùng file không tạo thêm dòng.

**Dữ liệu mới** đặt ngoài repo, ví dụ `~/.smart-buffet/raw/`, với các cột như [DATA_DICTIONARY](DATA_DICTIONARY.md), phần `v2/`. Nhập hai lần, theo đúng thứ tự:

1. File mô tả chỉ có nơi bán: `{"rights": "nguon.csv", "terms_findings": "dieu_khoan.csv", "verification_share": 0.3}`. Lúc này mỗi nơi bán được gán vào tập hiệu chỉnh hoặc kiểm chứng, chỉ dựa trên tên. `verification_share` là tỷ lệ dành cho kiểm chứng; 0.3 chỉ là ví dụ.
2. File mô tả có giá: `{"specs": "specs.csv", "observations": [{"file": "gia.csv"}]}`. Nhập giá của nơi bán chưa có vai trò thì bị từ chối.

## Xem một giá từ đâu ra

```bash
sogia trace SEA01                                  # mọi quan sát của tôm sú, dòng nào tính, vì sao không
sogia trace SEA01 --simulate silent not_found --assume-owners   # nếu các nguồn đó được duyệt
sogia history                                      # ai ghi gì, khi nào
```

Giá của tập kiểm chứng chưa mở hiện là "giá kiểm chứng, chưa mở".

## Việc của PO

```bash
sogia sources                                                     # nơi bán, quyền, chủ sở hữu
sogia rights noi-ban-1 noi-ban-2 --consent --evidence "Thư đồng ý ngày ..." # duyệt một lô, dùng trên máy
sogia rights noi-ban-3 --terms --evidence "Mục 4 của điều khoản cho phép"    # chỉ khi điều khoản cho phép
sogia rights ten-nguon --restrict --evidence "Điều khoản cấm"     # hạn chế
sogia owner ma-chu noi-ban-1 noi-ban-2 --verified-by tax_code --evidence "Mã số thuế ..."
sogia owner chu-khac noi-ban-3 --verified-by legal_entity --name "Công ty ..." --evidence "Trang giới thiệu, ngày ..."
sogia sample --size 10 --seed 1                                   # chọn ngẫu nhiên để đối chiếu
sogia review PC003 match                                          # match, mismatch hoặc gone
sogia correct PC003 --reason "Trang đã sai" --file ban-moi.csv    # bỏ --file là rút lại
```

- Quyền chỉ có hiệu lực trên đúng trang web đã khai ở cột `host`. Giá đọc ở trang khác, ví dụ một bài báo, được lưu nhưng không tính; `report` và `trace` cho biết dòng nào. Nơi bán có hai trang web thì khai thành hai nguồn, gộp bằng `owner` **trước khi nhập giá**, rồi duyệt từng trang.
- **Duyệt quyền cần căn cứ (D-82):** `--terms` khi lần kiểm tra gần nhất thấy điều khoản cho phép, `--consent` khi có văn bản đồng ý. Không tìm thấy điều khoản thì chỉ còn cách xin đồng ý.
- **Xác minh chủ cần căn cứ (D-81):** `legal_entity`, `tax_code` hoặc `ownership_proof`. Nơi bán chưa xác minh không góp vào giá phát hành. Hộ kinh doanh có mã số thuế 12 số trùng số định danh cá nhân: dùng `ownership_proof` và không ghi con số, vì sổ không xóa được. Lệnh từ chối căn cứ có số giống số định danh cá nhân, và `tax_code` không có mã nào đúng.
- **Một chủ chỉ có một mã.** Trùng tên, mã số thuế hoặc trang web với chủ khác đang dùng thì lệnh từ chối, kể cả khi dùng lại mã cũ không còn nơi bán nào. Nếu sổ đã có hai mã như vậy, chúng chỉ được tính là một chủ, và `report` nêu tên các mã để gộp. Muốn thêm tên hay mã số thuế cho một chủ đã ghi thì tạo mã mới cho **tất cả** nơi bán của chủ đó, với căn cứ ghi đủ. Lỡ ghi sai tên hay mã số thuế cũng sửa như vậy, và mã mới phải có cả tên lẫn mã số thuế. Chưa chắc mã số thuế thì đừng ghi: chủ không có mã mà bị ghi nhầm thì khó gỡ.
- **Tách một nơi bán khỏi chủ đang có** thì cần tên pháp nhân hoặc mã số thuế của chủ mới; thiếu cả hai thì nơi bán đó vẫn được tính vào chủ cũ.
- `report` cảnh báo `once_one_owner` khi hai chủ đang tính riêng từng được một bản ghi cũ coi là một. **Xem cảnh báo này trước khi duyệt bản giá.**
- Duyệt để **dùng trên máy** không cho phép công khai giá tổng hợp; muốn thế thì thêm `--public`.
- Kiểm tra lại điều khoản sau khi duyệt sẽ hủy lần duyệt cũ, vì điều khoản có thể đã đổi.
- Trang ghi rõ là cấm thì lệnh `rights` từ chối duyệt. Có văn bản đồng ý riêng thì thêm `--despite-terms`.
- Nguồn mất quyền sau khi đã phát hành thì bản giá dùng nguồn đó hết hiệu lực ngay.
- Dòng bị đánh dấu `mismatch` không được tính cho tới khi được đính chính. Đính chính một dòng thì các bản chép giống hệt nó cũng được rút; dòng cùng giá nhưng ghi khác thì lệnh liệt kê để xem lại.
- `--actor ten` ghi tên vào lịch sử; mặc định là `local`, không cần dùng tên thật.

## Bản giá

```bash
sogia draft                                    # đúng chính sách: 3 chủ đã xác minh, giá không quá 14 ngày
sogia draft --simulate silent not_found --assume-owners   # thử giả định; không bao giờ phát hành được
sogia releases                                 # danh sách, bản đang có hiệu lực
sogia approve MA-BAN --content MA-NOI-DUNG --note "Đã xem"
sogia publish MA-BAN --note "Bản đầu tiên"
sogia revoke MA-BAN --note "Lý do"             # bản trước có hiệu lực lại, nếu nó không có vấn đề
```

`--min-owners` và `--max-age-days` đặt chặt hơn chính sách thì được; lỏng hơn thì bản đó chỉ để xem, không duyệt hay phát hành được. `--with-promo` tính cả giá khuyến mãi, cũng chỉ để mô phỏng. `report --recheck-days` đổi ngày nhắc đọc lại, mặc định 7.

**Bản đang phát hành tự hết hiệu lực** khi giá của nó không còn đứng vững: có giá quá 14 ngày, nguồn mất quyền, một dòng tạo ra giá bị đính chính hay thấy không khớp, nơi bán đổi chủ, hoặc **có lần đọc mới của sản phẩm đã tạo ra giá**, kể cả khi giá không đổi. Vì vậy hãy đọc lại, lập, duyệt và phát hành trong cùng một buổi. `releases` cho biết lý do; `report` liệt kê dòng cần đọc lại. Muốn có hiệu lực lại thì lập, duyệt và phát hành bản mới.

Lỏng hơn chính sách, nguồn chưa duyệt, bản mô phỏng, giá quá hạn, có dòng đã đính chính, nơi bán đổi chủ hay lập lại không ra cùng kết quả thì lệnh ghi `BLOCKED` và nêu lý do. "Phát hành" chỉ có nghĩa trong sổ, app không đổi.

### Đọc lại giá

Chỉ lần đọc mới nhất của mỗi sản phẩm được tính (D-83); các lần cũ vẫn nằm trong sổ và hiện ở `trace`.

- **Ghi tên sản phẩm y như trang và đúng địa chỉ trang đã đọc.** Đó là cách sổ biết hai lần đọc là của cùng một sản phẩm. Không có tên thì giá không được tính, và các giá cũ đọc ở cùng trang cũng không được tính.
- **Lần mới hỏng thì không có giá**, dù lần cũ tốt: khuyến mãi, thiếu đơn vị, trang mất, đã rút hay thấy không khớp đều vậy. Cách có giá lại là đọc lần nữa.
- **Hai lần đọc cùng ngày mà khác giá** thì không lần nào được tính. Rút hoặc đánh dấu `mismatch` lần sai.
- **Ghi nhầm ngày, tên hay trang** thì đính chính bằng `correct --file`, đừng chỉ rút: bản thay thế nói đúng điều đã đọc, còn dòng chỉ bị rút vẫn được coi là lần đọc mới nhất.
- `report` cảnh báo `same_page` khi một giá đang được tính mà trang của nó đã được đọc lại sau đó dưới tên hoặc chi tiết khác. Sổ coi đó là hai sản phẩm; nếu thật ra là một thì rút giá cũ.

## Kiểm chứng độc lập

1. Lập bản giá, rồi `sogia lock MA-BAN --metrics '{"WAPE": "ngưỡng PO chốt"}'`.
2. Sau khi khóa mới thu thập và nhập giá của các nơi bán thuộc tập kiểm chứng.
3. `sogia open MA-KHOA --reason "..."` cho xem các giá đó **đúng một lần**, có ghi lại.

Giá đã thấy trước khi khóa không bao giờ được mở, kể cả hai file V2 hiện có. Lệnh tính chỉ số trên tập đã mở chưa được làm.

## Sao lưu và khôi phục

```bash
sogia backup
sogia verify-backup ~/.smart-buffet/backups/TEN-FILE.sqlite3
sogia restore ~/.smart-buffet/backups/TEN-FILE.sqlite3 --replace
```

`backup` kiểm tra bản sao trước khi báo xong. `restore` không ghi đè sổ đang có nếu thiếu `--replace`; có `--replace` thì sao lưu sổ hiện tại trước. Sổ hiện tại bị hỏng thì được dời sang file có đuôi `.damaged-...` cạnh đó, không bị xóa. **Khôi phục bản cũ làm mất các quyết định ghi sau nó**, kể cả thu hồi bản giá và hạn chế nguồn: lệnh nhắc điều này và in bản đang có hiệu lực, hãy ghi lại những quyết định còn thiếu. Bản sao lưu nằm trên cùng máy, nên hỏng ổ đĩa là mất cả hai: thỉnh thoảng chép cả hai file (`.sqlite3` và `.sqlite3.sha256`) sang ổ khác.
