# Đưa dòng giá thô ra khỏi repo công khai (D-84 đến D-86)

Trạng thái: **công cụ đã sẵn sàng, chưa gỡ gì.** Kế hoạch được duyệt ngày 2026-12-29. Bước gỡ làm trong PR riêng, sau khi CTO nghiệm thu mục "Checklist" và PO có bản sao lưu trên máy.

**Đích đến:** repo chỉ giữ danh sách nguồn, quy tắc, mô tả quy cách, số nơi bán và chỉ số benchmark chung. **Không giữ giá nào từ nguồn chưa rõ quyền, kể cả trung vị của 3 nơi bán trở lên** (D-86); hiện chưa nguồn nào được duyệt, nên không có giá nào. Dòng giá thô nằm trên máy PO, có sao lưu. Không rewrite Git history (D-72), nên bản cũ vẫn đọc được trong lịch sử. V1 trong app và prototype giữ nguyên (D-85).

## Lệnh

Chạy trong `backend/`, trên máy PO. Bản sao nằm ở `~/.smart-buffet/accuracy-data`; muốn nơi khác thì thêm `--folder <thư mục>`. `backup`, `restore` và `public` từ chối, trước khi ghi file đầu tiên, mọi đích nằm trong một repo Git, kể cả thư mục con, worktree và đường dẫn qua symlink.

```bash
export PYTHONPATH=src
.venv/bin/python -m accuracy.private_data backup      # chép 24 file, lập sổ riêng, sao lưu sổ, rồi tự kiểm tra
.venv/bin/python -m accuracy.private_data verify      # kiểm tra lại bất cứ lúc nào, không đổi gì
.venv/bin/python -m accuracy.private_data benchmark   # tính lại các số đã công bố từ bản sao
.venv/bin/python -m accuracy.private_data audit       # repo còn để lộ giá của nơi bán ở file nào, dòng nào
.venv/bin/python -m accuracy.private_data public --to ~/xem-truoc   # bản sẽ công khai, viết ra ngoài để xem
.venv/bin/python -m accuracy.private_data restore --to ~/thu-muc   # chép vào thư mục đó những file nó đang thiếu
```

- **Không lệnh nào xóa hay ghi đè file.** File ở đích khác bản gốc thì lệnh dừng và báo tên. Sổ giá đang dùng (`price-ledger`) không bị đụng tới: `backup` lập một sổ riêng, tạm.
- `backup` và `verify` kiểm tra SHA-256 từng file, khôi phục thử vào thư mục tạm, rồi so **từng ô** của 294 quan sát trong CSV với sổ đã khôi phục. 128 dòng của `price_observations.csv` không có trong sổ nên chỉ được bảo vệ bằng SHA-256. Kiểm được cả khi không có chương trình này: `cd ~/.smart-buffet/accuracy-data && shasum -a 256 -c SHA256SUMS`.
- Mã SHA-256, số quan sát và kết quả benchmark phải ra được ghim ở [data/private_data.json](data/private_data.json). **Trước khi gỡ**, sửa một file có mã ở đó thì phải ghim lại. **Từ lúc gỡ trở đi** không đổi các mã này: chúng là mã của bản gốc trên máy PO.
- Lệnh dừng giữa chừng thì chạy lại được. Nếu `verify` báo hỏng `SHA256SUMS` hoặc bản sao lưu sổ, đổi tên phần hỏng rồi chạy lại `backup` (khi repo còn bản gốc), hoặc chép từ bản sao khác.

**Sau khi gỡ**, chạy benchmark accuracy trên dữ liệu gốc bằng cách chỉ ra thư mục:

```bash
SMART_BUFFET_ACCURACY_DATA=~/.smart-buffet/accuracy-data .venv/bin/python -m accuracy.price_set compare
```

Dòng đầu của mỗi báo cáo ghi dữ liệu là GỐC, GIẢ LẬP hay KHÔNG PHẢI BẢN GỐC.

## Từng file

Dò lại toàn repo theo tên nơi bán và theo từng con số, rồi đọc lại: 16 file phải xử lý. `audit` tìm cả giá của từng nơi bán lẫn trung vị tính từ chúng.

| File | Xử lý ở bước gỡ |
| :--- | :--- |
| `docs/accuracy/data/v2/price_evidence.csv`, `price_verification.csv` (294 quan sát) | Gỡ |
| `docs/accuracy/data/price_observations.csv` | Gỡ |
| `docs/accuracy/data/v2/price_reference_v2.csv` | Thay bằng bản của lệnh `public`: quy cách, mức bằng chứng, số nơi bán, số quan sát, ngày đọc; không có giá |
| `docs/sprint/data/food_reference.csv` | Thay bằng bản của lệnh `public`: tên, nhóm, số nơi bán, tỷ lệ ăn được; không có giá |
| `docs/accuracy/data/portion_evidence.csv` | Thay bằng bản của lệnh `public`: bỏ dòng đọc từ trang của nơi bán |
| [DATA_AUDIT.md](DATA_AUDIT.md), [PRICE_V2_REPORT.md](PRICE_V2_REPORT.md), [ACCURACY_REPORT.md](ACCURACY_REPORT.md) | Bỏ giá đơn lẻ, khoảng giá, giá V2 và mọi trung vị; bỏ mọi số theo từng món của tập kiểm chứng: "V1 lệch", "V2 lệch", "phần trong tổng sai số". Giữ số chung (MAE, WAPE, bias) |
| `docs/sprint/05_ALGORITHM_VALIDATION.md` (dòng 122 đến 131), `docs/sprint/07_BUSINESS_RULES_DRAFT.md` (dòng 149) | Bỏ giá của riêng một cửa hàng và các tổng cho phép tính ngược ra chúng |
| [PRICE_V2_PROTOCOL.md](PRICE_V2_PROTOCOL.md) (dòng 102) | Bỏ hai trung vị của hàu, giữ quy tắc |
| `docs/research/05_DATA_STRATEGY.md`, `docs/sprint/04_FOOD_DATA_RESEARCH.md`, `docs/sprint/data/demo_scenarios.json`, `docs/sprint/data/food_reference_dictionary.md` | Thay giá đơn lẻ bằng ghi chú "đã gỡ theo D-84" |

File được giữ, lý do và số dòng trùng giá lúc đã đọc: mục `stays` của [data/private_data.json](data/private_data.json). `audit` báo khi số dòng tăng.

**Audit lần này thấy thêm so với bản kế hoạch đầu:**

- Trung vị của 1 hoặc 2 nơi bán, hay của một số lẻ nơi bán, chính là hoặc gần như là giá của một nơi: 12 trên 25 quy cách chỉ có 1 hoặc 2 nơi bán, và 7 trên 9 giá V2 còn lại dựa trên số lẻ nơi bán.
- 6 quy cách có đúng 3 nơi bán: thấp nhất, trung vị và cao nhất chính là cả ba giá gốc.
- Phần trăm lệch và phần đóng góp vào tổng sai số của từng món cũng để lộ giá: V1 công khai nên tính ngược ra được.
- Hai tài liệu cũ (`docs/sprint/05`, `07`) chứa giá của riêng một cửa hàng mà không ghi tên, nên tìm theo tên không thấy.

## Các bước

| Bước | Ai | Việc | Xong khi |
| :--- | :--- | :--- | :--- |
| 1 | AI | Công cụ, dữ liệu giả lập, CI, audit | PR của Issue #31 được merge |
| 2 | **PO** | Chạy `backup`, rồi `benchmark` | Cả hai kết luận PASS |
| 3 | **PO** | Chép cả thư mục sang ổ khác, chạy `verify --folder <ổ khác>` | PASS |
| 4 | **CTO, PO** | Nghiệm thu checklist, cho phép gỡ | Có chỉ dẫn rõ ràng |
| 5 | AI | PR gỡ dữ liệu: xử lý 16 file ở trên, xóa các bước CI chỉ dùng dữ liệu gốc (có ghi chú trong `backend.yml`), sửa README và hướng dẫn trỏ tới file đã gỡ | `audit` báo cả ba số bằng 0, test và CI đạt |
| 6 | AI, **PO** | Review độc lập, PO merge bằng merge commit | |

Không làm bước 5 khi bước 2 hoặc 3 chưa đạt.

## Checklist nghiệm thu

Trước khi gỡ:

- [ ] `backup` trên máy PO: PASS, 24 file, 294/294 quan sát.
- [ ] `benchmark` trên máy PO: PASS, mọi kết quả trùng số đã công bố.
- [ ] Bản chép ở ổ khác: `verify` PASS.
- [ ] CI đạt, gồm job chạy **không có** file giá gốc.
- [ ] PO đã xem bản viết ra bởi `public`.

Sau khi gỡ, trước khi merge:

- [ ] `audit` báo 0 ở cả ba mục: còn phải gỡ, cần người xem lại, chưa có kế hoạch. File đã sửa mà còn số trùng ngẫu nhiên thì người review đọc, rồi ghi vào `stays` kèm lý do.
- [ ] Người review đọc lại các tài liệu đã sửa: không còn giá, và không tính ngược ra được giá nào từ nguồn chưa rõ quyền.
- [ ] `verify` và `benchmark` với thư mục ở máy PO vẫn PASS.
- [ ] `demo_catalog.json` và `prototypes/` không đổi.

## Rollback

| Tình huống | Làm |
| :--- | :--- |
| PR gỡ chưa merge | Đóng PR; `main` chưa đổi gì |
| Đã merge, cần đưa dữ liệu trở lại | `git revert -m 1 <merge commit>` trên nhánh mới, rồi PR. Có lại cả file, tài liệu và CI. Việc này công khai dữ liệu lần nữa nên **PO quyết** |
| Chỉ cần file trên máy để làm việc | Không đưa lại vào repo: dùng `SMART_BUFFET_ACCURACY_DATA` |
| Mất file ở một bản sao | Chép **cả thư mục** từ bản còn tốt, rồi `verify --folder <bản mới>`. `restore` chỉ chép 24 file gốc, không chép `SHA256SUMS` và bản sao lưu sổ |
| Mất mọi bản sao | Lấy từ lịch sử Git, vì lịch sử không bị viết lại (D-72); so với mã ở `private_data.json` |

`restore` không ghi vào repo: file thô ở đó chỉ cách bản công khai một lệnh `git add`.

## CI và dữ liệu giả lập

`accuracy.synthetic` tạo dữ liệu lúc chạy test, không lưu trong repo. Nơi bán có tên miền `example.vn`. Đáp án tính bằng số học riêng, không lấy từ chương trình đang được thử. Giá lệch về một phía để trung bình khác trung vị, có cỡ nằm đúng mép cho phép, và dòng hợp lệ mang đủ các trạng thái, dạng hàng, cách đọc từng có ở dữ liệu gốc. Mỗi dòng sai phạm đúng một quy tắc và có giá gấp nhiều lần, nên chương trình bỏ sót quy tắc nào thì giá đổi và test hỏng. Kết quả trên dữ liệu này chỉ chứng minh cách tính đúng, **không phải accuracy**.

Cho tới khi gỡ, CI chạy cả hai: job `accuracy` trên dữ liệu gốc, và job `synthetic` sau khi đã xóa file giá gốc khỏi bản checkout của nó.

## Rủi ro còn lại

- **Mất khả năng tái lập** nếu mọi bản sao hỏng; vì vậy có bước 3.
- **Người ngoài không kiểm lại được số accuracy.** Đây là cái giá của phương án B; README phải nói rõ ở bước 5.
- **Lịch sử Git và các bản đã bị sao chép** vẫn còn dữ liệu. Gỡ khỏi bản hiện hành không thu hồi được chúng.
- **V1 trong app và prototype vẫn chứa giá gốc của vài nơi bán**, giữ theo D-85 tới khi có quyết định khác.
- `audit` tìm theo tên và theo số. Nó không hiểu một câu văn hay một tổng gợi ra giá, và chỉ liệt kê, không tính là lỗi, các file có số tròn mà không nêu tên nơi bán. Vẫn cần người đọc.
- **SHA-256 đã ghim cho phép dò lại giá** của một file chỉ sửa vài số: thử từng giá tới khi mã khớp. Lịch sử Git vốn đã cho thấy các giá này, nên rủi ro không tăng thêm.
- **Một trung vị V2 trùng với giá thịt bò ở dòng mẫu nhập menu** (README của backend, giao diện, test). Số đó là giá V1 làm tròn tới nghìn đồng, nên giữ cùng V1.
- `restore` và các lệnh ghi khác nhận ra repo thường, worktree, submodule và repo bare. Chúng không nhận ra thư mục được một repo ở nơi khác trỏ tới bằng `--work-tree`, vì trong thư mục không có dấu hiệu nào.
- `price_set compare --json` và `accuracy.run --json` ghi báo cáo ra nơi người dùng chỉ định, không kiểm tra Git. Báo cáo của `compare` có trung vị từng món, nên không ghi vào repo.

Khi một nguồn đồng ý cho công khai (D-82), thêm lại dòng của nguồn đó, kèm căn cứ. Giá tổng hợp chỉ công khai lại khi **mọi** nguồn tạo ra nó đã đồng ý.
