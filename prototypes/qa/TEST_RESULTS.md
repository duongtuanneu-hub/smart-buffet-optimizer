# Kết quả kiểm tra, Phase 2B

Ngày 2026-12-24. Chỉ ghi thứ đã chạy thật.

**Trạng thái:** Product Owner đã chạy [selftest.html](selftest.html) bản 1 trên Google Chrome 159, macOS, và nhận được các lỗi dưới đây. Mã đã sửa. **Bản sau khi sửa chưa chạy lại trên trình duyệt nào, nên mọi kết quả sau sửa là NOT VERIFIED.**

## Lần chạy thật trên Chrome, TRƯỚC khi sửa

Phép tính: **30/30 PASS**. Đây là lần đầu `simulation.js` chạy thật. Giao diện: cả ba concept FAIL, mỗi concept 96 lượt.

| Concept | Lỗi được báo | Số lần báo | Kết luận sau điều tra |
| :--- | :--- | ---: | :--- |
| B | `ResizeObserver loop completed with undelivered notifications` | 96 | **Lỗi thật của ứng dụng**, nhưng chỉ xảy ra một lần ở trang chủ, khi khung đổi từ 1440 sang 375px. Selftest gửi lại toàn bộ lỗi cũ ở mỗi lượt nên thành 96 |
| B | Vùng chạm dưới 24px, nút "Món" | 5 | **Lỗi CSS thật** |
| A | Vùng chạm dưới 24px, nút "Sửa" | 7 | **Lỗi CSS thật** |
| A | Contrast 1.00, "Giá vé 675.000đ" và "Giá vé 459.000đ" | 40 và 10 | **Selftest đo sai.** Nhãn nằm ngoài vạch giá rộng 2px; selftest lấy màu của vạch làm nền. Tính lại trên nền thật: thấp nhất 10,46 |
| C | Contrast 1.35, "Giá trị cao nhất" | 5 | **Selftest đo sai.** Nền thật là cần gạt màu men, một phần tử anh em mà selftest không xét. Tính lại: 7,92 nền sáng, 5,59 nền tối |
| A | 394 đoạn chữ không đo được | – | Chữ trên nền gradient, trong suốt hoặc nhóm có opacity. Bản 2 tính được các trường hợp này |

## Sau khi sửa

| Lỗi | Cách sửa | Kiểm tra tĩnh | Chạy thật |
| :--- | :--- | :--- | :--- |
| ResizeObserver, B | Quan sát phần tử dò cao 0px, callback không còn đổi cỡ thứ đang được quan sát. Sửa cả chỗ cùng kiểu ở bản đồ của màn Thử thay đổi | Reviewer độc lập lần theo mô hình xử lý của đặc tả: không còn vòng lặp | NOT VERIFIED |
| Nút "Món", "Sửa" | `min-width: 44px` | Không có rule nào ghi đè | NOT VERIFIED |
| Vùng chạm khác | Các điều khiển chính lên 44px ở màn hẹp hoặc thiết bị cảm ứng | Đọc CSS | NOT VERIFIED |
| Contrast thật, tìm thêm khi rà | A: bước đang chờ ở màn Tính toán (khoảng 2,0 lên 4,6) và chữ phụ trên mặt bàn (4,34 lên 4,62); viền điều khiển ở A và C lên trên 3 | Reviewer tính lại khoảng 110 cặp, thấp nhất 4,61 | NOT VERIFIED |

## Selftest bản 2

- Không xóa test nào, ngưỡng contrast giữ 4,5 và 3. Mục tiêu 24px chặt hơn trước.
- Contrast đo theo thứ thật sự nằm dưới chữ, tính cả lớp trong suốt, gradient và opacity. Đo thêm chữ SVG, giá trị trong ô nhập và placeholder.
- Có mẫu dựng sẵn biết trước đáp án, gồm cả mẫu phải trượt, để chứng minh bộ đo không đạt nhờ bỏ qua lỗi. Có mẫu tái hiện lỗi ResizeObserver theo cách viết cũ.
- Thêm bước đổi cỡ khi từng màn hình đang mở, và đo cả trang so sánh. Tổng 322 lượt.
- Kết quả có ba trạng thái. Concept còn phần chưa đo được thì ghi NOT VERIFIED, không ghi PASS.
- Không đo: dialog, thông báo, trạng thái hover, mục lục của A, tab nhập liệu không mở mặc định, viền và hình không phải chữ.

## Vì sao Claude không tự render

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
| Phép tính, tính lại bằng chương trình DP độc lập | PASS cho **dữ liệu và công thức** | Bảng dưới. Chính `simulation.js` đã PASS 30/30 trên Chrome của PO |
| Đọc mã độc lập | Xem [REVIEW.md](REVIEW.md) | Review của AI |

Premium trên menu 27 món, tính bằng chương trình awk riêng, khớp số đã công bố ở `docs/sprint/data/optimization_test_vectors.json`:

| Hồ sơ | Thận trọng | Cơ sở | Lạc quan | So với test vector |
| :--- | ---: | ---: | ---: | :--- |
| 450 g | 426.099 | 793.275 | 1.487.391 | Khớp |
| 450 g, dị ứng giáp xác | 230.930 | 451.869 | 847.254 | Cơ sở, lạc quan khớp. Thận trọng cao hơn 1.181đ vì menu có thêm món |
| 300 g | 311.195 | 580.299 | 1.088.061 | Khớp |

## Chưa kiểm chứng

| Hạng mục | Trạng thái |
| :--- | :--- |
| JavaScript chạy không lỗi trên Chrome sau khi sửa | NOT VERIFIED, chờ PO chạy lại |
| Safari | NOT VERIFIED |
| Giao diện ở 375, 390, 768, 1024, 1440px, hai theme | NOT VERIFIED |
| Hình món có nhận ra được và đẹp không | NOT VERIFIED |
| Kéo thả bằng chuột, cảm ứng; độ mượt | NOT VERIFIED |
| Bàn phím, trình đọc màn hình, contrast đo thật sau khi sửa | NOT VERIFIED. Contrast mới tính tay |
| Portal: đồng bộ ba khung, đổi cỡ màn hình | NOT VERIFIED |

## Cách kiểm tra

```bash
open prototypes/qa/selftest.html
```

1. Phần phép tính và phần tự kiểm tra bộ đo chạy ngay khi mở trang. Mẫu tái hiện lỗi cũ cố ý sinh một dòng "ResizeObserver loop" trong Console của trang này.
2. Bấm "Chạy phần hai", mất vài phút. Giữ tab hiển thị và đừng cuộn khỏi các khung xem thử.
3. Bấm "Chép báo cáo" rồi gửi lại, kể cả khi không có dòng FAIL.
