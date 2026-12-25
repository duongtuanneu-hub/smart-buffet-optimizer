# Backend

Lõi Python của Smart Buffet Optimizer. Hiện dùng qua dòng lệnh; API và giao diện web chưa có.

Cần Python 3.11 trở lên. Không cần cài thêm thư viện nào.

## Chạy

Từ thư mục gốc của repo:

```bash
cd backend
export PYTHONPATH=src

python3 -m smart_buffet list                        # nhà hàng, vé, mã món, người ăn mẫu
python3 -m smart_buffet evaluate                    # vé Premium, 450 g, cách ăn Cân bằng
python3 -m smart_buffet evaluate --explain          # thêm phân tích chuyên sâu
python3 -m smart_buffet evaluate --style personalized --rate "Mực nướng sa tế=5"
python3 -m smart_buffet evaluate --diner di-ung-giap-xac
python3 -m smart_buffet compare --capacity 600      # Premium so với Standard
python3 -m smart_buffet what-if --to-capacity 300 --to-price 500000
```

### Hỏi nhà hàng về dị ứng

Kết quả hiện một câu đáng hỏi nhất. Có câu trả lời thì chạy lại, thứ tự được tính lại:

```bash
python3 -m smart_buffet evaluate --restaurant chua-hoi --allergen crustaceans
python3 -m smart_buffet evaluate --restaurant chua-hoi --allergen crustaceans \
  --answer "Sashimi cá hồi:crustaceans=khong"
```

Câu trả lời là `co`, `khong` hoặc `khong-ro`, chỉ dùng cho lần chạy đó. `--answered precooked` để không nhắc lại một câu hỏi chung.

Thêm `--json` để lấy kết quả dạng JSON, `--help` để xem đủ tùy chọn.

Muốn có lệnh `smart-buffet` ngắn gọn thì cài vào môi trường ảo:

```bash
python3 -m venv .venv && .venv/bin/python -m pip install -e .
.venv/bin/smart-buffet evaluate
```

## Đánh giá thực đơn của bạn

Tạo file CSV, mã UTF-8. Ô giá hoặc khối lượng chưa biết thì để trống.

```csv
ten_mon,nhom,gia_kg,gram_phan,ty_le_an_duoc
Ghẹ hấp,giap_xac,769000,125,35
Ba chỉ bò,thit,365000,60,100
Rau muống xào,rau,40000,80,100
```

`nhom` là một trong: `giap_xac`, `nhuyen_the`, `ca`, `thit`, `rau`, `tinh_bot`, `dimsum`, `trang_mieng`. `gram_phan` là khối lượng khi mua, gồm cả vỏ và xương. Cột `ty_le_an_duoc` (phần trăm) có thể bỏ, khi đó tính là 100.

```bash
python3 -m smart_buffet evaluate-csv --file menu.csv --price 399000 --tax 8
```

Món nhập từ CSV chưa có câu trả lời nào về dị ứng, nên người khai dị ứng sẽ thấy các món đó bị loại. `--avoid`, `--like`, `--rate` và `--answer` nhận tên món hoặc mã món.

## Kiểm thử

```bash
cd backend
PYTHONPATH=src python3 -m unittest
```

Bộ test gồm 54 test vector ở `docs/sprint/data/`, 400 thực đơn ngẫu nhiên đối chiếu với cách thử mọi tổ hợp, số liệu của prototype, cổng dị ứng, nhập dữ liệu sai và dòng lệnh.

## Cấu trúc

| Thư mục trong `src/smart_buffet` | Việc của nó | Được dùng |
| :--- | :--- | :--- |
| `domain` | Nhà hàng, vé, món, hồ sơ người ăn, validation | – |
| `engine` | Lọc dị ứng, tối ưu, kết luận, so sánh, câu hỏi | `domain` |
| `application` | Các việc người dùng làm: hỏi ý kiến, what-if, sửa thực đơn | `domain`, `engine` |
| `infrastructure` | Đọc JSON, CSV; lưu trong bộ nhớ | `domain` |
| `presentation.py`, `cli.py` | Câu chữ tiếng Việt, JSON, dòng lệnh | Mọi phần trên |

Luồng dữ liệu: file dữ liệu → `Restaurant` → lọc món theo hồ sơ → tối ưu ở ba kịch bản giá → so với giá vé → kết luận và câu hỏi.

- **Tham số còn chờ PO** nằm hết ở [policy.py](src/smart_buffet/engine/policy.py), ghi rõ mã P-xx.
- **Dữ liệu mẫu** ở [demo_catalog.json](src/smart_buffet/data/demo_catalog.json). Nhà hàng và câu trả lời dị ứng là hư cấu.
- **Hồ sơ người ăn** chỉ sống trong một lần chạy, không được lưu và không vào log. Tham số gõ trên dòng lệnh có thể còn trong lịch sử của terminal.

## Giới hạn

- Sửa món và ghi câu trả lời dị ứng đã có trong `application`, nhưng chưa có lệnh, vì chưa có nơi lưu lâu dài (P-09).
- Thông báo lỗi dữ liệu còn bằng tiếng Anh, ví dụ `profile.capacity_g: must be from 150 to 800`.
- Thực đơn rất lớn tính chậm: 200 món, 100 món chưa hỏi dị ứng, sức ăn 800 g có thể mất vài giây.
- Chưa có AI, đọc văn bản dán vào hay lấy thực đơn từ website.
- Với Cân bằng và Theo sở thích, bộ tính thử từng món chưa xác minh dị ứng và thử tất cả cùng lúc, không thử mọi cặp hay nhóm món. Kết luận vẫn có thể đổi nếu vài món cùng được xác minh.
- Kết quả là giá trị nguyên liệu tham chiếu, không phải lời khuyên về dị ứng hay sức khỏe.
