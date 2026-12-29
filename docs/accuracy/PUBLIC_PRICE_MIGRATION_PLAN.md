# Đưa dòng giá thô ra khỏi repo công khai (D-84, D-85)

Trạng thái: **công cụ đã sẵn sàng, chưa gỡ gì.** Kế hoạch được duyệt ngày 2026-12-29. Bước gỡ làm trong PR riêng, sau khi CTO nghiệm thu mục "Checklist" và PO có bản sao lưu trên máy.

**Đích đến:** repo chỉ giữ danh sách nguồn, quy tắc và giá tổng hợp từ 3 nơi bán trở lên. Dòng giá thô nằm trên máy PO, có sao lưu. Không rewrite Git history (D-72), nên bản cũ vẫn đọc được trong lịch sử. V1 trong app và prototype giữ nguyên (D-85).

## Lệnh

Chạy trong `backend/`, trên máy PO. Bản sao nằm ở `~/.smart-buffet/accuracy-data`; muốn nơi khác thì thêm `--folder <thư mục>`. Công cụ từ chối thư mục nằm trong một repo Git.

```bash
export PYTHONPATH=src
.venv/bin/python -m accuracy.private_data backup      # chép 21 file, lập sổ riêng, sao lưu sổ, rồi tự kiểm tra
.venv/bin/python -m accuracy.private_data verify      # kiểm tra lại bất cứ lúc nào, không đổi gì
.venv/bin/python -m accuracy.private_data benchmark   # tính lại các số đã công bố từ bản sao
.venv/bin/python -m accuracy.private_data audit       # repo còn để lộ giá của nơi bán ở file nào, dòng nào
.venv/bin/python -m accuracy.private_data public --to ~/xem-truoc   # bản sẽ công khai, viết ra ngoài để xem
.venv/bin/python -m accuracy.private_data restore     # chép lại file repo đang thiếu
```

- **Không lệnh nào xóa hay ghi đè file.** File ở đích khác bản gốc thì lệnh dừng và báo tên. Sổ giá đang dùng (`price-ledger`) không bị đụng tới: `backup` lập một sổ riêng, tạm.
- `backup` và `verify` kiểm tra SHA-256 từng file, khôi phục thử vào thư mục tạm, rồi so **từng ô** của 294 quan sát trong CSV với sổ đã khôi phục. Kiểm được cả khi không có chương trình này: `cd ~/.smart-buffet/accuracy-data && shasum -a 256 -c SHA256SUMS`.
- Mã SHA-256, số quan sát và kết quả benchmark phải ra được ghim ở [data/private_data.json](data/private_data.json). Sửa một file có tên trong đó thì phải ghim lại.

**Sau khi gỡ**, chạy benchmark accuracy trên dữ liệu gốc bằng cách chỉ ra thư mục:

```bash
SMART_BUFFET_ACCURACY_DATA=~/.smart-buffet/accuracy-data .venv/bin/python -m accuracy.price_set compare
```

Dòng đầu của mỗi báo cáo ghi dữ liệu là GỐC, GIẢ LẬP hay KHÔNG PHẢI BẢN GỐC.

## Từng file

Dò lại toàn repo theo tên nơi bán và theo từng con số: 13 file phải xử lý, không còn file nào ngoài danh sách.

| File | Xử lý ở bước gỡ |
| :--- | :--- |
| `docs/accuracy/data/v2/price_evidence.csv`, `price_verification.csv` (294 quan sát) | Gỡ |
| `docs/accuracy/data/price_observations.csv` | Gỡ |
| `docs/accuracy/data/v2/price_reference_v2.csv` | Thay bằng bản của lệnh `public` |
| `docs/sprint/data/food_reference.csv` | Thay bằng bản của lệnh `public`: trung vị và số nơi bán |
| `docs/accuracy/data/portion_evidence.csv` | Thay bằng bản của lệnh `public`: bỏ dòng đọc từ trang của nơi bán |
| [DATA_AUDIT.md](DATA_AUDIT.md), [PRICE_V2_REPORT.md](PRICE_V2_REPORT.md), [ACCURACY_REPORT.md](ACCURACY_REPORT.md) | Bỏ giá đơn lẻ, và bỏ cột "V1 lệch bao nhiêu %" ở món chỉ có 1 hoặc 2 nơi bán |
| `docs/research/05_DATA_STRATEGY.md`, `docs/sprint/04_FOOD_DATA_RESEARCH.md`, `docs/sprint/data/demo_scenarios.json`, `docs/sprint/data/food_reference_dictionary.md` | Thay giá đơn lẻ bằng ghi chú "đã gỡ theo D-84" |

File được giữ và lý do: mục `stays` của [data/private_data.json](data/private_data.json).

**Audit lần này thấy thêm so với bản kế hoạch đầu:**

- 12 trên 25 quy cách của V2 chỉ có 1 hoặc 2 nơi bán (8 và 4); theo D-85 chúng mất giá trong bản công khai. 4 quy cách khác vốn đã trống.
- 6 quy cách có đúng 3 nơi bán: thấp nhất, trung vị và cao nhất chính là cả ba giá gốc. Vì vậy bản công khai bỏ khoảng giá của **mọi** quy cách, chỉ giữ trung vị và số nơi bán.
- Phần trăm lệch của V1 ở món có 1 hoặc 2 nơi bán cũng để lộ giá: V1 công khai nên tính ngược ra được.

## Các bước

| Bước | Ai | Việc | Xong khi |
| :--- | :--- | :--- | :--- |
| 1 | AI | Công cụ, dữ liệu giả lập, CI, audit | PR của Issue #31 được merge |
| 2 | **PO** | Chạy `backup`, rồi `benchmark` | Cả hai kết luận PASS |
| 3 | **PO** | Chép cả thư mục sang ổ khác, chạy `verify --folder <ổ khác>` | PASS |
| 4 | **CTO, PO** | Nghiệm thu checklist, cho phép gỡ | Có chỉ dẫn rõ ràng |
| 5 | AI | PR gỡ dữ liệu: xử lý 13 file ở trên, xóa các bước CI có ghi chú D-84, sửa README và hướng dẫn trỏ tới file đã gỡ | `audit` báo còn 0 file, test và CI đạt |
| 6 | AI, **PO** | Review độc lập, PO merge bằng merge commit | |

Không làm bước 5 khi bước 2 hoặc 3 chưa đạt.

## Checklist nghiệm thu

Trước khi gỡ:

- [ ] `backup` trên máy PO: PASS, 21 file, 294/294 quan sát.
- [ ] `benchmark` trên máy PO: PASS, mọi kết quả trùng số đã công bố.
- [ ] Bản chép ở ổ khác: `verify` PASS.
- [ ] CI đạt, gồm job chạy **không có** file giá gốc.
- [ ] PO đã xem bản viết ra bởi `public`.

Sau khi gỡ, trước khi merge:

- [ ] `audit` báo còn phải xử lý 0 file, ngoài kế hoạch 0 file.
- [ ] Người review đọc lại các tài liệu đã sửa: không tính ngược ra được giá của một nơi bán.
- [ ] `verify` và `benchmark` với thư mục ở máy PO vẫn PASS.
- [ ] `demo_catalog.json` và `prototypes/` không đổi.

## Rollback

| Tình huống | Làm |
| :--- | :--- |
| PR gỡ chưa merge | Đóng PR; `main` chưa đổi gì |
| Đã merge, cần đưa dữ liệu trở lại | `git revert -m 1 <merge commit>` trên nhánh mới, rồi PR. Có lại cả file, tài liệu và CI. Việc này công khai dữ liệu lần nữa nên **PO quyết** |
| Chỉ cần file trên máy để làm việc | Không đưa lại vào repo: dùng `SMART_BUFFET_ACCURACY_DATA` |
| Mất file ở một bản sao | `restore --folder <bản còn tốt> --to <thư mục mới>`, rồi `verify` |
| Mất mọi bản sao | Lấy từ lịch sử Git, vì lịch sử không bị viết lại (D-72); so với mã ở `private_data.json` |

`restore` vào repo chỉ chép file đang thiếu. File đã thay bằng bản tổng hợp thì nó giữ nguyên và báo tên: muốn có lại phải dùng `git revert`.

## CI và dữ liệu giả lập

`accuracy.synthetic` tạo dữ liệu lúc chạy test, không lưu trong repo. Nơi bán có tên miền `example.vn`, và đáp án biết trước. Mỗi dòng sai phạm đúng một quy tắc và có giá gấp nhiều lần, nên chương trình bỏ sót quy tắc nào thì giá đổi và test hỏng. Kết quả trên dữ liệu này chỉ chứng minh cách tính đúng, **không phải accuracy**.

Cho tới khi gỡ, CI chạy cả hai: job `accuracy` trên dữ liệu gốc, và job `synthetic` sau khi đã xóa file giá gốc khỏi bản checkout của nó.

## Rủi ro còn lại

- **Mất khả năng tái lập** nếu mọi bản sao hỏng; vì vậy có bước 3.
- **Người ngoài không kiểm lại được số accuracy.** Đây là cái giá của phương án B; README phải nói rõ ở bước 5.
- **Lịch sử Git và các bản đã bị sao chép** vẫn còn dữ liệu. Gỡ khỏi bản hiện hành không thu hồi được chúng.
- **V1 trong app và prototype vẫn chứa giá gốc của vài nơi bán**, giữ theo D-85 tới khi có quyết định khác.
- `audit` tìm theo tên và theo số. Nó không hiểu một câu văn gợi ra giá, nên vẫn cần người đọc.

Khi một nguồn đồng ý cho công khai, thêm lại dòng của nguồn đó, kèm căn cứ.
