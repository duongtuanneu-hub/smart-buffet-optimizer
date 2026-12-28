# Accuracy

| File | Nội dung |
| :--- | :--- |
| [ACCURACY_REPORT.md](ACCURACY_REPORT.md) | Kết quả, việc cần cải thiện, đề xuất chờ PO |
| [DATA_AUDIT.md](DATA_AUDIT.md) | Chất lượng từng số của 28 món mẫu |
| [DATA_DICTIONARY.md](DATA_DICTIONARY.md) | Ý nghĩa từng cột của [data/](data/) |
| [FIELD_PROTOCOL.md](FIELD_PROTOCOL.md) | Cách thu dữ liệu thật |

```bash
cd backend
export PYTHONPATH=src                       # không cần nếu đã cài gói
python3 -m accuracy.validate_data           # kiểm tra file dữ liệu
python3 -m accuracy.run                     # khoảng nửa phút
python3 -m accuracy.run --thorough --seed 7 # khoảng ba phút, là số trong báo cáo
```

Cùng seed cho cùng kết quả. `accuracy.run` trả mã lỗi 1 khi engine lệch với đáp án đối chiếu; dữ liệu đầu vào kém thì chỉ báo, không trả lỗi.

Trong `data/`, dòng ghi `KHÔNG TÍNH` được giữ để biết đã xem, nhưng không vào chỉ số nào.
