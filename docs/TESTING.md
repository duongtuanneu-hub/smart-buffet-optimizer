# Kiểm thử và benchmark

GitHub Actions chạy tất cả với mỗi pull request có đụng tới phần tương ứng. Test không dùng mock cho API hay database, trừ khi cần giả lập mất mạng hoặc trả lời chậm.

| Lớp | Kiểm gì | Chạy ở máy |
| :--- | :--- | :--- |
| Backend | Quy tắc nghiệp vụ, API, SQLite, khóa database, dị ứng | `cd backend && .venv/bin/python -m unittest` |
| Accuracy | Engine so với bộ giải vét cạn độc lập; giá so với tập kiểm | `cd backend && .venv/bin/python -m accuracy.run` |
| Dữ liệu giá riêng | Sao lưu, khôi phục thử, tái lập số đã công bố. Test dùng dữ liệu giả lập; job `synthetic` chạy khi không có file giá gốc | [Lệnh](accuracy/PUBLIC_PRICE_MIGRATION_PLAN.md#lệnh) |
| Tốc độ | Thời gian tính theo số món | `cd backend && .venv/bin/python -m benchmarks.benchmark_engine` |
| Sổ giá | Tốc độ, dung lượng, đọc và ghi cùng lúc với dữ liệu giả lập | `cd backend && .venv/bin/python -m benchmarks.benchmark_ledger` |
| Giao diện, đơn vị | Định dạng số, hủy câu trả lời cũ, component | `cd frontend && npm test` |
| Trình duyệt | Luồng đầy đủ với server và database thật, axe-core, bàn phím, 320 px, font, quyền riêng tư | `cd frontend && npm run e2e` |
| Hợp đồng API | Kiểu dữ liệu của giao diện khớp với server | Chỉ trong CI |
| Cài đặt | `start.command` trên macOS không có Node | Chỉ trong CI |

Lệnh `npm` cần Node 22.12 trở lên và `npm run build` trước `npm run e2e`. Máy không có Node thì đẩy nhánh lên và xem kết quả trên GitHub.

**Khi đổi API:** xuất lại `frontend/openapi.json` rồi chạy `npm run api:types`. Không có Node thì cứ đẩy lên: job hợp đồng sẽ lỗi và để lại artifact `lock-and-types` chứa file mới, chép vào là xong. Đổi thư viện trong `package.json` cũng làm như vậy.

Ảnh chụp mọi màn hình nằm trong artifact `browser-mobile` và `browser-desktop`, giữ 7 ngày.
