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
sogia trace SEA01 --simulate silent not_found      # nếu các nguồn đó được duyệt
sogia history                                      # ai ghi gì, khi nào
```

Giá của tập kiểm chứng chưa mở hiện là "giá kiểm chứng, chưa mở".

## Việc của PO

```bash
sogia sources                                                     # nơi bán, quyền, chủ sở hữu
sogia rights kingfoodmart camudo --evidence "Thư đồng ý ngày ..." # duyệt một lô, dùng trên máy
sogia rights ten-nguon --restrict --evidence "Điều khoản cấm"     # hạn chế
sogia owner ma-chu noi-ban-1 noi-ban-2 --evidence "Cùng mã số thuế ..."
sogia sample --size 10 --seed 1                                   # chọn ngẫu nhiên để đối chiếu
sogia review PC003 match                                          # match, mismatch hoặc gone
sogia correct PC003 --reason "Trang đã sai" --file ban-moi.csv    # bỏ --file là rút lại
```

- Quyền chỉ có hiệu lực trên đúng trang web đã khai ở cột `host`. Giá đọc ở trang khác, ví dụ một bài báo, được lưu nhưng không tính; `report` và `trace` cho biết dòng nào. Nơi bán có hai trang web thì khai thành hai nguồn, gộp bằng `owner` **trước khi nhập giá**, rồi duyệt từng trang.
- Duyệt để **dùng trên máy** không cho phép công khai giá tổng hợp; muốn thế thì thêm `--public`.
- Kiểm tra lại điều khoản sau khi duyệt sẽ hủy lần duyệt cũ, vì điều khoản có thể đã đổi.
- Trang ghi rõ là cấm thì lệnh `rights` từ chối duyệt. Có văn bản đồng ý riêng thì thêm `--despite-terms`.
- Nguồn mất quyền sau khi đã phát hành thì bản giá dùng nguồn đó hết hiệu lực ngay.
- Dòng bị đánh dấu `mismatch` không được tính cho tới khi được đính chính. Đính chính một dòng thì các bản chép giống hệt nó cũng được rút; dòng cùng giá nhưng ghi khác thì lệnh liệt kê để xem lại.
- `--actor ten` ghi tên vào lịch sử; mặc định là `local`, không cần dùng tên thật.

## Bản giá

```bash
sogia draft --min-owners 3 --max-age-days 90   # hai con số này CHƯA được chốt (P-41, P-42)
sogia releases                                 # danh sách, bản đang có hiệu lực
sogia approve MA-BAN --content MA-NOI-DUNG --note "Đã xem"
sogia publish MA-BAN --note "Bản đầu tiên"
sogia revoke MA-BAN --note "Lý do"             # bản trước có hiệu lực lại, nếu nó không có vấn đề
```

Thiếu ngưỡng, nguồn chưa duyệt, bản mô phỏng, giá quá hạn, có dòng đã đính chính, nơi bán đổi chủ hay lập lại không ra cùng kết quả thì lệnh ghi `BLOCKED` và nêu lý do. "Phát hành" chỉ có nghĩa trong sổ, app không đổi.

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

`backup` kiểm tra bản sao trước khi báo xong. `restore` không ghi đè sổ đang có nếu thiếu `--replace`; có `--replace` thì sao lưu sổ hiện tại trước. Sổ hiện tại bị hỏng thì được dời sang file có đuôi `.damaged-...` cạnh đó, không bị xóa. Bản sao lưu nằm trên cùng máy, nên hỏng ổ đĩa là mất cả hai: thỉnh thoảng chép cả hai file (`.sqlite3` và `.sqlite3.sha256`) sang ổ khác.
