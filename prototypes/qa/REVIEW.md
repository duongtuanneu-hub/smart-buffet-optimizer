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

**Các sửa sau vòng 2 do người viết tự kiểm tra, chưa có reviewer độc lập đọc lại.**

## Còn mở

| Mức | Nội dung |
| :--- | :--- |
| Low | B, màn So sánh từ 600px: nhãn ba kịch bản có thể chồng nhau khi các giá trị rất gần |
| Low | A, màn Thử thay đổi: bàn chỉ vẽ tối đa 17 món; danh sách chữ vẫn đủ |
| Low | A ở 375px: dòng ghi chú đầu trang có thể xuống hai dòng và che mép bàn |
| Low | Khối lượng món nhập từ CSV ghi là giả định ở C, dù file có ghi số gram |
| Low | Khi chưa khai dị ứng, bộ lọc "Chưa xác minh" trả về gần hết thực đơn |
