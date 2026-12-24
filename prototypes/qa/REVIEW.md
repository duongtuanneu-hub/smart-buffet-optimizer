# Independent review, Phase 2B

Ngày 2026-12-24. Bốn subagent AI độc lập review, mỗi agent chỉ được đọc và không nhận kết luận của người viết. **Đây là review của AI bằng cách đọc mã, chưa ai nhìn giao diện chạy thật.** Không thay việc duyệt của Product Owner.

## Phạm vi và kết quả vòng 1

| Reviewer | Phạm vi | High | Medium | Low |
| :--- | :--- | ---: | ---: | ---: |
| QA và accessibility | Concept A, shared, portal, selftest | 3 | 11 | 8 |
| QA và accessibility | Concept C | 4 | 9 | 9 |
| QA và accessibility | Concept B | 3 | 10 | 11 |
| Design critic | Cả ba concept và portal | 22 vấn đề, không chia mức | | |

Không reviewer nào thấy lỗi syntax, hàm hoặc id không tồn tại, XSS, hay câu gọi món là "an toàn".

## Finding đáng chú ý nhất và cách xử lý

| Finding | Xử lý |
| :--- | :--- |
| Phương án thử ở C bỏ dị ứng đã khai mà không báo | Phương án thử luôn giữ dị ứng đã khai; lớp shared cũng chặn |
| C không gắn nhãn món có chất người dùng khai dị ứng | Thêm nhãn chữ ở thẻ món và chi tiết |
| B: chọn hồ sơ mẫu xóa lặng lẽ dị ứng tự khai | Hỏi lại trước khi thay; ở A và C là thông báo kèm nút Khôi phục |
| Hiện "0đ" khi chưa món nào xác minh | Ghi "Chưa có món nào tính được" kèm lý do |
| Selftest có thể báo đạt sai: bỏ qua chữ đang mờ dần, không thấy phần tràn bị cắt | Kết thúc animation trước khi đo, đếm số chữ không đo được, đo từng phần tử vượt mép |
| Thông báo bị dialog che và trình đọc màn hình không đọc | Thông báo nằm trong dialog đang mở |
| Portal ưu ái concept A: cột rộng hơn, hình lớn hơn, luôn mở trước | Ba cột bằng nhau; màn rộng mở cả ba cùng lúc |
| Trang chủ của A và C cùng một kịch bản | Viết lại phần giữa của cả hai |
| Mặt cân 1.000 g không phân biệt được món 15–75 g | Màn Thực đơn của C dùng thang 200 g |

## Trạng thái

Vòng 1: mọi finding High và Medium đã sửa trong mã. Các mục Low đã sửa gần hết.

Vòng 2 đọc lại bản cuối bằng ba subagent mới. Không ai tìm thấy lỗi khiến trang không khởi động. Hai finding High mới, đều đã sửa:

- A và C: bấm hồ sơ mẫu làm mất dị ứng tự khai mà không báo. Lớp shared giờ báo rõ và có nút Khôi phục.
- B: trang chủ kẹt ở bề rộng cũ khi thu hẹp cửa sổ.

Các sửa sau vòng 2 do người viết tự kiểm tra.

## Vòng 3: sau lần chạy thật trên Chrome

Product Owner chạy selftest trên Chrome và gửi các lỗi FAIL. Một subagent rà CSS và sửa; hai subagent khác review độc lập bản đã sửa, chỉ đọc mã, sau đó một reviewer đọc lại bản cuối. **Vẫn là review của AI, chưa chạy lại trên trình duyệt.**

| Finding của reviewer | Mức | Xử lý |
| :--- | :--- | :--- |
| Selftest bản 2: dòng tổng tính concept NOT VERIFIED là PASS | High | Đã sửa: chỉ PASS khi không còn mục nào chưa đo |
| Một mẫu thử vùng chạm luôn báo FAIL sai vì trang có `min-height` cho mọi nút | High | Đã sửa mẫu, giữ đáp án |
| Chữ không chạm tới được bị đo trên nền đoán | Medium | Cuộn tới rồi đo; vẫn không thấy thì ghi NOT VERIFIED |
| Placeholder và ô chọn rỗng có thể bị bỏ qua mà không báo | Medium | Ô chọn luôn được đo; trình duyệt không cho đọc placeholder thì ghi NOT VERIFIED |
| Chế độ xem ba concept cạnh nhau của portal không được đo | Medium | Đo từ màn rộng xuống hẹp |
| Portal không thấy lỗi JS trong khung con | Medium | Khung con báo lỗi lên, portal ghi lại |
| Tab ẩn hoặc cuộn đi khi đang chạy làm kết quả sai mà không báo | Low | Theo dõi và hạ PASS thành NOT VERIFIED |
| Lỗi trong chính bộ kiểm tra làm mất báo cáo | Low | Ghi thành FAIL, luôn xuất báo cáo |

Lượt đọc bản cuối còn một finding Medium (chữ chỉ dành cho trình đọc màn hình ở trang chủ của B luôn bị ghi NOT VERIFIED) và bốn Low về độ bền của selftest. Đã sửa cả năm; **phần sửa này do người viết tự kiểm tra**.

Reviewer xác nhận nguyên nhân ResizeObserver, không thấy chỗ nào che lỗi, không thấy test nào bị xóa hoặc nới ngưỡng.

## Còn mở

| Mức | Nội dung |
| :--- | :--- |
| Low | B, màn So sánh từ 600px: nhãn ba kịch bản có thể chồng nhau khi các giá trị rất gần |
| Low | A, màn Thử thay đổi: bàn chỉ vẽ tối đa 17 món; danh sách chữ vẫn đủ |
| Low | A ở 375px: dòng ghi chú đầu trang có thể xuống hai dòng và che mép bàn |
| Low | Khối lượng món nhập từ CSV ghi là giả định ở C, dù file có ghi số gram |
| Low | Khi chưa khai dị ứng, bộ lọc "Chưa xác minh" trả về gần hết thực đơn |
| Low | A: hình đĩa trang trí ở mục lục gần như không hiện từ 640 đến 1023px, đổi lại chữ không còn nằm trên đĩa |
| Low | A, trang chủ quanh 1024px: đĩa ốc hương có thể chạm dòng đầu của tiêu đề. Cần nhìn bằng mắt |
