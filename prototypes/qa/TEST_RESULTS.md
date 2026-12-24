# Kết quả kiểm tra, Phase 2B

Ngày 2026-12-24. Chỉ ghi thứ đã chạy thật.

**Chưa trang nào được mở trong trình duyệt.** Mọi đánh giá về hình ảnh, chuyển động và thao tác là NOT VERIFIED cho tới khi Product Owner mở xem và chạy [selftest.html](selftest.html).

## Vì sao chưa render

| Cách | Kết quả |
| :--- | :--- |
| Chrome headless | **BLOCKED.** Sandbox chặn tạo unix socket (`Failed to bind() … Operation not permitted`) |
| Firefox headless | **BLOCKED.** Tiến trình crash khi khởi động trong sandbox |
| Node | **BLOCKED.** Không có trên máy và bị cấm trong cấu hình; không dùng interpreter khác để thay |

## Đã kiểm tra tĩnh

| Kiểm tra | Kết quả | Evidence |
| :--- | :--- | :--- |
| Ngoặc, chuỗi, template của 10 file JS và script trong 2 file HTML | PASS | 12/12 cân; ba mẫu cố ý làm hỏng đều bị phát hiện. Đây không phải JS parser |
| Ngoặc CSS ba concept | PASS | Số ngoặc mở bằng số ngoặc đóng ở cả ba file |
| Link và script nội bộ | PASS | Mọi `src`, `href` tương đối trỏ tới file có thật |
| Không gọi mạng, không ghi storage | PASS | Tìm `fetch`, `XMLHttpRequest`, `localStorage`, `sessionStorage`, `cookie`, `WebSocket`, `sendBeacon`: không có trong ba concept |
| Phép tính, tính lại bằng chương trình DP độc lập | PASS cho **dữ liệu và công thức** | Bảng dưới. Chưa chạy chính `simulation.js` |
| Đọc mã độc lập | Xem [REVIEW.md](REVIEW.md) | 7 lượt review của AI |

Premium trên menu 27 món, tính bằng chương trình awk riêng, khớp số đã công bố ở `docs/sprint/data/optimization_test_vectors.json`:

| Hồ sơ | Thận trọng | Cơ sở | Lạc quan | So với test vector |
| :--- | ---: | ---: | ---: | :--- |
| 450 g | 426.099 | 793.275 | 1.487.391 | Khớp |
| 450 g, dị ứng giáp xác | 230.930 | 451.869 | 847.254 | Cơ sở, lạc quan khớp. Thận trọng cao hơn 1.181đ vì menu có thêm món |
| 300 g | 311.195 | 580.299 | 1.088.061 | Khớp |

## Chưa kiểm chứng

| Hạng mục | Trạng thái |
| :--- | :--- |
| JavaScript chạy không lỗi trên Chrome, Safari | NOT VERIFIED |
| Giao diện ở 375, 390, 768, 1024, 1440px, hai theme | NOT VERIFIED |
| Hình món có nhận ra được và đẹp không | NOT VERIFIED |
| Kéo thả bằng chuột, cảm ứng; độ mượt | NOT VERIFIED |
| Bàn phím, trình đọc màn hình, contrast đo thật | NOT VERIFIED. Contrast mới tính tay |
| Portal: đồng bộ ba khung, đổi cỡ màn hình | NOT VERIFIED |

## Cách kiểm tra

```bash
open prototypes/qa/selftest.html
```

1. Phần phép tính chạy ngay khi mở trang.
2. Bấm "Chạy phần hai", giữ tab hiển thị khoảng một phút. Trang mở 24 màn hình ở nhiều độ rộng, hai theme, và trạng thái chưa đủ dữ liệu.
3. Nếu có dòng FAIL, chép phần báo cáo gửi lại.
