# Kế hoạch đưa dòng giá thô ra khỏi repo công khai (D-84)

Trạng thái: **mới là kế hoạch, chưa xóa hay di chuyển gì.** Làm trong một Issue và PR riêng, sau khi PO duyệt kế hoạch này. File nào chứa gì: [PRICE_POLICY_AUDIT.md](PRICE_POLICY_AUDIT.md), mục 5.

**Đích đến:** repo chỉ giữ danh sách nguồn, quy tắc và kết quả tổng hợp. Dòng giá thô nằm trên máy PO, có sao lưu. Không rewrite Git history (D-72), nên bản cũ vẫn đọc được trong lịch sử.

## Các bước

| Bước | Ai | Việc | Xong khi |
| :--- | :--- | :--- | :--- |
| 1 | **PO** | Nhập các file V2 vào sổ trên máy, sao lưu, chép bản sao lưu sang ổ khác | `sogia verify-backup` báo đạt; sổ có 294 quan sát |
| 2 | **PO** | Chép nguyên mọi file ở bảng dưới sẽ bị chuyển, thay hoặc bớt nội dung vào một thư mục ngoài repo, ghi SHA-256 của từng file | Mã của bản chép khớp bản trong repo |
| 3 | AI | Dò lại repo theo tên trang và theo con số, cập nhật danh sách file | Danh sách khớp audit hoặc có giải thích |
| 4 | AI | Cho lệnh và test đọc dữ liệu từ thư mục do người chạy chỉ ra; trong repo dùng dữ liệu giả lập có ghi rõ là giả lập | Test pass khi **không có** file thô |
| 5 | **PO** | Chạy lại benchmark accuracy trên máy, với thư mục ở bước 2 | Kết quả trùng [báo cáo V2](PRICE_V2_REPORT.md) và [báo cáo accuracy](ACCURACY_REPORT.md) |
| 6 | AI | Gỡ dòng thô khỏi bản hiện hành, sửa tài liệu trỏ tới chúng | Dò lại như bước 3 không còn dòng nào ngoài phần chờ PO |
| 7 | AI, **PO** | Review độc lập, CI, PO merge | |

Không làm bước 6 khi bước 1, 2 hoặc 5 chưa đạt: sau đó bản dễ dùng duy nhất là bản trên máy PO. Muốn quay lại thì chép từ thư mục ở bước 2.

## Từng file

| File | Xử lý | Phải sửa theo |
| :--- | :--- | :--- |
| `docs/accuracy/data/v2/price_evidence.csv`, `price_verification.csv` | Chuyển về máy | `accuracy/price_set`, `data/ledger/manifest.json`, `test_price_set`, `test_price_ledger`, hướng dẫn nhập sổ |
| `docs/accuracy/data/price_observations.csv` | Chuyển về máy | `accuracy/observations`, `validate_data`, `accuracy.run`, `test_accuracy_benchmark` |
| `docs/accuracy/data/portion_evidence.csv` | Chuyển 8 dòng từ nguồn chưa rõ quyền, giữ 9 dòng còn lại | [PORTION_YIELD_PLAN.md](PORTION_YIELD_PLAN.md); chưa lệnh nào đọc file này |
| `docs/sprint/data/food_reference.csv` | Chuyển về máy; repo giữ trung vị và số nguồn của từng nguyên liệu | `accuracy/input_data`, `source_label` của V1 |
| `docs/sprint/data/demo_scenarios.json`, `docs/research/05_DATA_STRATEGY.md`, `docs/sprint/04_FOOD_DATA_RESEARCH.md` | Thay từng giá đơn lẻ bằng ghi chú "đã gỡ theo D-84" | `demo_scenarios.json` được nhắc tới trong `prototypes/shared/data.js` và [kịch bản demo](../sprint/09_DEMO_STORYBOARD.md) |
| `docs/accuracy/data/v2/price_reference_v2.csv` | Giữ: số tổng hợp | Quy cách chỉ có 1 hoặc 2 nơi bán thì số "tổng hợp" gần như là giá của nơi đó: **PO quyết** giữ hay bỏ |
| [DATA_AUDIT.md](DATA_AUDIT.md) và các báo cáo có nêu giá đơn lẻ | Chỉ giữ khoảng giá và số nơi bán | Không |
| `demo_catalog.json` của app, `prototypes/shared/data.js` | **Không đụng** trong kế hoạch này: D-79 giữ V1, prototype đã đóng băng | **PO quyết riêng** |

## CI sau khi gỡ

Job `accuracy` hiện chạy `validate_data`, `accuracy.run`, `price_set check` và `price_set compare` trên dữ liệu thật. Sau khi gỡ:

- CI chạy đúng các lệnh đó trên dữ liệu giả lập, để chứng minh cách tính còn đúng. Kết quả giả lập **không** được gọi là accuracy.
- Số accuracy trong báo cáo chỉ PO tái lập được trên máy. Báo cáo ghi SHA-256 của file đầu vào, ngày chạy và commit, để biết số nào ra từ dữ liệu nào.

## Rủi ro

- **Mất khả năng tái lập** nếu ổ đĩa hỏng. Vì vậy có bước 1 và 2, và chép sang ổ khác.
- **Người ngoài không kiểm lại được số accuracy.** Đây là cái giá của phương án B; README phải nói rõ.
- **Lịch sử Git và các bản đã bị sao chép** vẫn còn dữ liệu. Gỡ khỏi bản hiện hành không thu hồi được chúng.
- Khi một nguồn đồng ý cho công khai, thêm lại dòng của nguồn đó, kèm căn cứ.

## PO cần quyết trước khi bắt đầu

1. Duyệt kế hoạch này và cho mở Issue.
2. `price_reference_v2.csv`: giữ hay bỏ các quy cách chỉ có 1 hoặc 2 nơi bán.
3. Giá V1 trong app và prototype: làm trong một việc khác hay để nguyên tới khi có bộ giá mới.
