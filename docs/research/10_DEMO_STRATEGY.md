# 10 — Demo Strategy

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu lịch sử, nội dung bên dưới giữ nguyên. Dự án nay là sản phẩm cá nhân độc lập: các ràng buộc quản trị, yêu cầu phê duyệt bên ngoài, giới hạn chỉ làm Backend và deadline cũ **hết hiệu lực** (D-26 đến D-29 trong [DECISIONS](../../DECISIONS.md)). Phạm vi hiện hành: [Product Scope](../planning/12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Đây là nơi duy nhất chứa kịch bản demo. Các con số dưới đây lấy từ thử nghiệm nghiên cứu ([04](04_OPTIMIZATION_ALGORITHMS.md)); khi demo phải thay bằng kết quả chạy thật.

## 1. Thông điệp duy nhất

> "Buffet có đáng tiền không? Câu trả lời đúng là: tùy bạn là ai. Hệ thống này tính ra điều đó, và nói rõ nó chắc đến đâu."

Mọi bước demo phải phục vụ câu này. Bước nào không phục vụ thì bỏ.

## 2. Chuỗi "một vé, ba người"

Cùng vé, cùng dữ liệu, tối đa 3 phần mỗi món. Chỉ đổi người ăn.

**Chạy trên "Nhà hàng Mẫu" hư cấu**, không phải Cửu Vân Long, vì hai lý do:

1. Theo quy tắc an toàn, người dị ứng chỉ được gợi ý món **đã xác nhận thành phần**. Menu Cửu Vân Long không có thông tin này. Đánh dấu "đã xác nhận" cho món thật khi chưa hỏi là giả mạo bước kiểm tra an toàn.
2. Không đưa ra kết luận về một nhà hàng thật dựa trên khối lượng phần giả định.

Nói rõ trên màn hình: "Giá nguyên liệu là thật, có nguồn. Khối lượng phần và xác nhận dị ứng là dữ liệu mẫu."

| Người | Hồ sơ | Kết quả thử nghiệm | Khán giả rút ra |
| :--- | :--- | :--- | :--- |
| 1 | Ăn vừa (450 g), ăn được mọi món | Nghiêng về đáng, hoà vốn ở 360 g | Có con số cụ thể |
| 2 | Giống người 1, **thêm dị ứng giáp xác** | Nghiêng về không đáng | Một thay đổi nhỏ làm đổi kết luận |
| 3 | Giống người 1, **ăn ít (300 g)** | Nghiêng về không đáng | Không chỉ dị ứng mới quan trọng |

Kết quả của người 1 và 2 đã được thử với vé ngày lễ và với tối đa 4 phần: không đổi. Với tối đa 2 phần, người 1 thiếu 5 g để hoà vốn. Vì vậy phải **chốt số phần tối đa trước** và nói rõ khi được hỏi.

## 3. Ba khoảnh khắc đáng nhớ

| Khoảnh khắc | Cách làm | Vì sao thuyết phục |
| :--- | :--- | :--- |
| **"Đoán trước"** | Cho cả lớp giơ tay "đáng" hay "không đáng" trước khi chạy | Người xem có phần trong câu trả lời |
| **"Con số này từ đâu ra?"** | Mở nguồn, ngày và mức tin cậy của giá ghẹ | Thể hiện trung thực dữ liệu |
| **"Menu thật viết sai chính tả"** | Với menu Cửu Vân Long thật, xem **lý do** loại món cho người dị ứng giáp xác: "Ghe hấp sả" ghi "có giáp xác, khớp không dấu với *ghẹ*", đặt cạnh "Bánh khọt" ghi "chưa rõ thành phần" | Lỗi có thật trên menu. Điểm chính là lý do, vì món chưa rõ nào cũng bị loại |

Khoảnh khắc thứ ba ngắn, dễ hiểu và cho thấy tư duy an toàn. Nên có cả trong bản 3 phút nếu còn thời gian.

## 4. Kịch bản

Đề bài chỉ nêu báo cáo khoảng 5 phút mỗi tuần và buổi vấn đáp, không nêu thời lượng demo. Vì vậy chuẩn bị hai bản.

### Bản ngắn, khoảng 3 phút

| Bước | Thao tác | Lời dẫn |
| :--- | :--- | :--- |
| 1 | Cả lớp giơ tay đoán | "Vé buffet hải sản 675.000đ đã gồm thuế. Đáng hay không?" |
| 2 | Người 1 | "Nghiêng về đáng, hoà vốn ở khoảng 360 g. Giá chỉ cần thấp hơn 15% là kết luận đổi" |
| 3 | Người 2: **chỉ thêm dị ứng giáp xác** | "Cùng vé, câu trả lời đổi" |
| 4 | Người 3: chỉ giảm sức ăn | "Ăn ít cũng đổi" |
| 5 | Mở nguồn của một con số | "Con số này từ đâu, ngày nào, tin được đến đâu" |

### Bản đầy đủ, khoảng 8 phút

| Bước | Nội dung | Cần bậc |
| :--- | :--- | :--- |
| 1 | Import menu Cửu Vân Long thật, có vài dòng lỗi cố ý; báo đúng dòng | 1 |
| 2 | Nguồn giá của một món; lý do "Ghe hấp sả" bị gắn giáp xác | 1 |
| 3 | Chuyển sang Nhà hàng Mẫu: "Một vé, ba người" như bản ngắn | 1 |
| 4 | "Vì sao không chọn món này?" | 1 |
| 5 | So sánh hai hạng vé: có đáng lên hạng không | 1 |
| 6 | So sánh ba chế độ và thanh trượt sở thích. Nếu bậc 2 chưa xong thì bỏ | 2 |
| 7 | Trong terminal: chạy test so DP với vét cạn | 1 |

### Chuẩn bị trên `/docs`

- Mỗi endpoint có sẵn **ví dụ request** để chỉ cần bấm "Execute", không gõ JSON trước lớp.
- Đặt tên ví dụ theo người: "Người 1", "Người 2", "Người 3".
- Response bắt đầu bằng câu kết luận dễ đọc, chi tiết để phía sau.

## 5. Dự phòng

| Sự cố | Ứng phó |
| :--- | :--- |
| Server không chạy | Ảnh chụp và file JSON kết quả đã lưu |
| Mất mạng | Tính toán vẫn chạy, nhưng trang `/docs` mặc định **tải giao diện từ CDN** nên có thể không hiện. Cách xử lý: phát mạng từ điện thoại, hoặc lưu sẵn file giao diện trong dự án theo [hướng dẫn của FastAPI](https://fastapi.tiangolo.com/how-to/custom-docs-ui-assets/). Tập dượt một lần với Wi-Fi tắt |
| Import lỗi ngoài dự kiến | Dùng dữ liệu mẫu đã nạp sẵn |
| Giảng viên hỏi giữa chừng | Mỗi bước tự đứng được, có thể dừng và quay lại |
| Kết quả chạy thật khác thử nghiệm | Nói theo kết quả thật; không sửa dữ liệu cho khớp |

## 6. Báo cáo hằng tuần 5 phút

| Tuần | Nên cho xem |
| :--- | :--- |
| 1 | Bài toán, API Spec, một ví dụ tính tay |
| 2 | Nhập dữ liệu và một kết quả tối ưu đầu tiên |
| 3 | "Một vé, ba người" bản nháp |
| 4 | Bản hoàn chỉnh và vấn đáp |

Đây là gợi ý nội dung, không phải WBS.

## 7. Câu không nên nói

| Không nói | Nói thay |
| :--- | :--- |
| "Chưa ai làm" | "Đã có app tương tự cho buffet nướng; phần khác của tôi là…" |
| "AI tính giá món ăn" | "Giá lấy từ nguồn bán lẻ có ngày; phần nào giả định thì ghi rõ" |
| "Thuật toán của tôi tốt hơn hẳn" | "Nó bảo đảm tối ưu theo mô hình; quy tắc đơn giản tốt nhất chỉ kém tối đa 1,4% trong case này, nhưng tôi chỉ biết điều đó nhờ có DP để so" |
| "Món này an toàn cho người dị ứng" | "Chưa rõ thành phần nên đã loại khỏi gợi ý; hãy hỏi nhà hàng" |
| "Nhà hàng này không đáng tiền" | "Với hồ sơ này và dữ liệu mẫu, giá trị nguyên liệu ước tính thấp hơn giá vé" |
