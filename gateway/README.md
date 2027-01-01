# Gateway

Nginx đứng trước ứng dụng, trên cùng máy. **Không bắt buộc:** `./start.command` vẫn chạy trực tiếp như trước. Chế độ này không mở ứng dụng ra mạng LAN hay internet (D-56, D-89).

```bash
brew install nginx                  # một lần, từ 1.19.5 trở lên
SBO_GATEWAY=1 ./start.command       # mở http://127.0.0.1:8000
```

```
Trực tiếp:  trình duyệt → 127.0.0.1:8000 (Core)
Gateway:    trình duyệt → 127.0.0.1:8000 (Nginx) → core.sock trong thư mục riêng 0700 (Core)
```

Khi bật gateway, Core không nghe cổng TCP nào. Thiếu Nginx, cấu hình sai, Nginx hay Core dừng thì `start.command` tắt cả hai và báo lỗi. Nó không tự chuyển sang chạy trực tiếp.

## Ai được gọi

- Nginx kiểm tra Host, Origin và `Sec-Fetch-Site` trước. Core kiểm tra lại bằng [guard.py](../backend_core/app/core/guard.py).
- Nginx chỉ chuyển các header Core cần: Host, Accept, Content-Type, Origin, Sec-Fetch-Site và bốn header về file tĩnh. Cookie, `X-Real-IP` và mọi header khác bị bỏ.
- Request có `Forwarded` hoặc `X-Forwarded-For` bị từ chối (403), như khi chạy trực tiếp. Không đặt thêm proxy hay tunnel phía trước: nếu nó không khai các header này thì cả hai chế độ đều không nhận ra.
- Kết nối qua Unix socket không có địa chỉ người gọi. Core không coi đó là bằng chứng: request chỉ được nhận khi server báo đúng socket đã cấu hình. Thư mục phải thuộc người dùng hiện tại và có quyền đúng 0700, nếu không Core không khởi động.

## Giới hạn

| Giới hạn | Mức | Vượt thì |
| :--- | :--- | :--- |
| Kích thước request | 2.162.688 byte, bằng Core | 413 |
| `/api/` | 20 request/giây, dồn tối đa 40 | 429 |
| Trang và file tĩnh | 100 request/giây, dồn tối đa 200 | 429 |
| Request cùng lúc | 32 | 429 |
| Dòng đầu hoặc một header | 8 KB | 414 hoặc 400 |

Mọi người gọi dùng chung một bộ đếm, vì chỉ có một máy.

| Thời gian | Mức | Tính cho |
| :--- | :--- | :--- |
| Nhận header | 10 giây | Cả phần header |
| Nhận nội dung | 10 giây | Khoảng im lặng giữa hai lần nhận |
| Gửi kết quả | 30 giây | Khoảng im lặng giữa hai lần gửi |
| Chờ Core | 60 giây | Khoảng im lặng giữa hai lần đọc; quá thì 504 |

**Không có giới hạn tổng thời gian cho một request.** Ai gửi hay đọc chậm nhưng đều thì không bị ngắt. Số request cùng lúc là thứ giữ cho việc này không chiếm hết máy. Im lặng quá lâu khi đang gửi nội dung thì kết nối bị đóng, không có câu trả lời.

Lỗi do Nginx trả có cùng dạng JSON với API. Ba mã chỉ có ở gateway, không nằm trong OpenAPI: 429 `too_many_requests`, 502 `core_unavailable`, 504 `core_timeout`. Cả ba kèm `Retry-After: 1`.

## Hồ sơ người ăn

Nginx chuyển thẳng cả hai chiều, không ghi tạm xuống đĩa kể cả khi một bên chậm, và không cache. Core không đổi được điều này bằng header `X-Accel-*`. Access log chỉ có giờ, loại (`api` hoặc `web`), phương thức, mã trả về và thời gian xử lý. Error log của Nginx chỉ ghi lỗi làm Nginx không chạy được, vì các mức thấp hơn chép lại địa chỉ người dùng gõ.

## Giới hạn còn lại

- Gateway không thay đăng nhập. Chương trình chạy bằng cùng tài khoản trên máy vẫn gọi được, qua cổng hoặc qua socket.
- File CSV thực đơn trên 1 MB được Core ghi ra file tạm rồi xóa, ở cả hai chế độ. File này không có hồ sơ người ăn.
- Bộ nhớ swap do hệ điều hành quản lý.
- Nếu `start.command` hoặc Nginx bị buộc tắt bằng `kill -9`, tiến trình còn lại có thể giữ cổng. Lần chạy sau báo cổng đang dùng, cần tự tắt tiến trình đó.

## Kiểm thử

Chạy từ gốc repo, sau khi đã chạy `start.command` một lần:

```bash
backend_core/.venv/bin/python -m unittest discover -s gateway/tests -v
```

Test chạy Nginx thật, dùng Core thật và một Core giả để tạo câu trả lời lớn, chậm hoặc có header lạ. Có hai cấu hình cố ý sai để chứng minh phép thử bắt được rò rỉ. CI chạy trên Ubuntu và macOS, và chạy Playwright qua gateway.
