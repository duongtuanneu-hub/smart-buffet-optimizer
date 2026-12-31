# Accuracy

| File | Nội dung |
| :--- | :--- |
| [ACCURACY_REPORT.md](ACCURACY_REPORT.md) | Kết quả, việc cần cải thiện, đề xuất chờ PO |
| [PRICE_V2_REPORT.md](PRICE_V2_REPORT.md) | Bộ giá V2 so với V1 trên tập kiểm chứng mới |
| [PRICE_V2_PROTOCOL.md](PRICE_V2_PROTOCOL.md) | Quy tắc chốt trước khi lập V2 |
| [PORTION_YIELD_PLAN.md](PORTION_YIELD_PLAN.md) | Kiểm chứng khẩu phần và tỷ lệ ăn được miễn phí |
| [DATA_AUDIT.md](DATA_AUDIT.md) | Chất lượng từng số của 28 món mẫu |
| [DATA_DICTIONARY.md](DATA_DICTIONARY.md) | Ý nghĩa từng cột của [data/](data/) |
| [PRICE_LEDGER.md](PRICE_LEDGER.md) | Hướng dẫn dùng sổ giá: nhập, kiểm tra, sao lưu, lập bản giá |
| [PRICE_LEDGER_DESIGN.md](PRICE_LEDGER_DESIGN.md) | Mô hình dữ liệu, quy tắc, benchmark, giới hạn của sổ giá |
| [PRICE_POLICY_AUDIT.md](PRICE_POLICY_AUDIT.md) | Dữ liệu giá còn dùng được bao nhiêu theo D-80 đến D-83, nguồn cần xác minh, dữ liệu đã công khai |
| [PUBLIC_PRICE_MIGRATION_PLAN.md](PUBLIC_PRICE_MIGRATION_PLAN.md) | Đưa dòng giá thô ra khỏi repo công khai (D-84 đến D-86): lệnh sao lưu, checklist, rollback. Chưa gỡ gì |
| [FIELD_PROTOCOL.md](FIELD_PROTOCOL.md) | Cách thu dữ liệu thật, bằng hai file CSV |

```bash
cd backend_core
python3 -m accuracy.validate_data           # kiểm tra file dữ liệu
python3 -m accuracy.run                     # khoảng nửa phút
python3 -m accuracy.run --thorough --seed 7 # khoảng ba phút, là số trong báo cáo
python3 -m accuracy.price_set compare       # V1 và V2 trên tập kiểm chứng mới
python3 -m accuracy.price_set check         # V2 có đúng là kết quả của dữ liệu không
python3 -m accuracy.field check             # nhật ký bữa ăn thật, xem FIELD_PROTOCOL.md
```

Các lệnh đọc dữ liệu trong repo, hoặc trong thư mục ghi ở `SMART_BUFFET_ACCURACY_DATA` nếu có. Dòng đầu của báo cáo cho biết đó là dữ liệu gốc hay giả lập.

Báo cáo V2 được ghim bằng SHA-256 nên giữ nguyên lệnh cũ `cd backend && PYTHONPATH=src …`. Từ R4, dùng các lệnh ở trên.

Cùng seed cho cùng kết quả. `accuracy.run` trả mã lỗi 1 khi engine lệch với đáp án đối chiếu; dữ liệu đầu vào kém thì chỉ báo, không trả lỗi.

Trong `data/`, dòng ghi `KHÔNG TÍNH` được giữ để biết đã xem, nhưng không vào chỉ số nào.
