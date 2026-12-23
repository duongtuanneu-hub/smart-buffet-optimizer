# 06 — Effort Estimation

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu lịch sử, nội dung bên dưới giữ nguyên. Dự án nay là sản phẩm cá nhân độc lập: các ràng buộc quản trị, yêu cầu phê duyệt bên ngoài, giới hạn chỉ làm Backend và deadline cũ **hết hiệu lực** (D-26 đến D-29 trong [DECISIONS](../../DECISIONS.md)). Phạm vi hiện hành: [Product Scope](12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Trạng thái: đề xuất. **Không phải WBS chính thức**, vì chưa có template và ngày bắt đầu.

## 1. Cách tính

- Đơn vị là **giờ của chủ dự án**, người mới học Python.
- Claude viết bản nháp code, việc này chỉ mất vài phút mỗi tính năng nên không phải nút thắt. Giờ dưới đây là thời gian con người để hiểu yêu cầu, đọc và hiểu code, chạy test, thử trên `/docs`, sửa lỗi, tạo Issue và PR.
- Ba mức: lạc quan (O), thường gặp (M), bi quan (P). Kỳ vọng `E = (O + 4M + P) / 6`.
- **Độ tin cậy: Thấp – Trung bình.** Chưa có số liệu quá khứ của dự án. Cần hiệu chỉnh sau tuần 1.

## 2. Nguồn lực

| | Giờ |
| :--- | :--- |
| Tuần 1–3 | 168 |
| Tuần 4 (kiểm thử, vấn đáp) | 56 |

56 giờ/tuần tương đương 8 giờ mỗi ngày, **không có ngày nghỉ**. Đây là giả định rủi ro nhất trong kế hoạch, xem mục 6.

## 3. Estimate tuần 1–3

| ID | Việc | O | M | P | E |
| :--- | :--- | :--- | :--- | :--- | :--- |
| G1 | Cài môi trường; học FastAPI, Pydantic, SQL, pytest, luồng Git | 10 | 15 | 24 | 15,7 |
| G2 | API Spec, WBS, bảng phân công và vòng duyệt | 6 | 10 | 16 | 10,3 |
| G3 | Ba báo cáo tuần | 3 | 4,5 | 7 | 4,7 |
| G4 | Spike: thư viện trên 3.14, Ollama, HTML gốc | 3 | 5 | 8 | 5,2 |
| G5 | Dữ liệu: giá có nguồn, Nhà hàng Mẫu, nhãn văn bản menu | 7 | 12 | 18 | 12,2 |
| G6 | Tích hợp, dọn code | 4 | 7 | 11 | 7,2 |
| | **Cộng Việc chung** | **33** | **53,5** | **84** | **55,2** |
| C1 | Khung dự án, lưu trữ, dữ liệu mẫu | 4 | 6 | 9 | 6,2 |
| C2 | Nhà hàng, hạng vé, menu | 5 | 8 | 13 | 8,3 |
| C3 | Import CSV | 4,5 | 7 | 11 | 7,2 |
| C4 | Từ điển món | 3 | 5 | 8 | 5,2 |
| C5 | Giá trị tham chiếu | 3 | 5 | 8 | 5,2 |
| C6 | Hồ sơ và dị ứng | 4 | 6 | 10 | 6,3 |
| C7 | Engine Max Value | 9 | 14 | 22 | 14,5 |
| C8 | Hoà vốn, giá trần, kết luận | 4 | 6 | 10 | 6,3 |
| C9 | Giải thích | 3 | 5 | 8 | 5,2 |
| C10 | Ba chế độ và so sánh | 3 | 5 | 9 | 5,3 |
| C11 | Import Excel (có điều kiện) | 2 | 3 | 5 | 3,2 |
| | **Cộng MVP Core** | **44,5** | **70** | **113** | **72,9** |
| I4 | Độ nhạy | 2 | 4 | 7 | 4,2 |
| I5 | Nên hỏi gì trước | 2 | 3 | 5 | 3,2 |
| I0 | Bộ nối AI và bài kiểm tra | 3 | 5,5 | 10 | 5,8 |
| I2 | Dán nội dung ra menu | 4 | 6,5 | 12 | 7,0 |
| I1 | AI gợi ý món lạ, gồm gán nhãn và kiểm tra (có điều kiện) | 5 | 8 | 15 | 8,7 |
| I3 | URL được hỗ trợ (có điều kiện) | 4 | 7 | 13 | 7,5 |
| | **Cộng MVP Intelligence** | **20** | **34** | **62** | **36,3** |
| | **Tổng toàn bộ MVP** | **97,5** | **157,5** | **259** | **164,4** |

Giờ của từng tính năng đã gồm đọc hiểu, test, thử trên `/docs`, sửa và tạo PR. G6 chỉ là tích hợp và dọn code; phần sửa lỗi còn lại nằm ở tuần 4.

**Đã tăng sau review.** Bản đầu tính 147 giờ cho toàn bộ MVP. Reviewer kiến trúc cho rằng 155–190 giờ mới thực tế. Sau hai vòng xem lại, toàn bộ MVP là khoảng 164 giờ. Vì vậy phạm vi được tách thành phần cam kết và phần có điều kiện.

## 4. Buffer

| | Giờ |
| :--- | :--- |
| Nguồn lực tuần 1–3 | 168 |
| **Phần cam kết** (việc chung 55, Core 70, Intelligence 20) | **145** |
| **Buffer** | **23 (16% của phần cam kết)** |
| Phần có điều kiện: Excel, I1, I3 | 19 |
| Buffer nếu làm hết phần có điều kiện | 4 |
| Phần cam kết nếu mọi việc đều bi quan | 226 (vượt 58) |

**Đọc bảng:** phần cam kết là khả thi nhưng không dư dả. Làm hết phần có điều kiện thì gần như không còn buffer, nên **không nên hứa** với giảng viên. Stretch không có giờ.

## 5. Phân bổ theo tuần (gợi ý)

| Tuần | Nội dung cam kết | Giờ kỳ vọng | Còn trống |
| :--- | :--- | :--- | :--- |
| 1 | Học, API Spec, spike, nửa dữ liệu, C1, C2, báo cáo | 53 | 3 |
| 2 | Nửa dữ liệu còn lại, C3–C8, báo cáo | 52 | 4 |
| 3 | I0, I2, C9, C10, I5, I4, tích hợp, báo cáo | 39 | 17 |

- **Tuần 1 và 2 gần kín.** Tuần 1 còn phụ thuộc việc duyệt API Spec. Trong lúc chờ chỉ làm spike, dữ liệu và học.
- **Tuần 3 đóng băng tính năng ở hết ngày 5**, tức 40 giờ. Tính năng cam kết và báo cáo cần 32 giờ, còn khoảng 8 giờ trước hạn này.

### Tuần 4

| Việc | Giờ |
| :--- | :--- |
| Kiểm thử toàn bộ API trên `/docs` | 8 |
| Sửa lỗi | 10 |
| Hoàn thiện README và tài liệu | 6 |
| Ôn code và luyện vấn đáp | 16 |
| Tập demo, có một lần tắt mạng | 5 |
| Buffer | 11 |
| **Tổng** | **56** |

## 6. Thử sức chịu đựng

| Giờ thực tế mỗi tuần | Tuần 1–3 | Phần cam kết | Phải làm gì |
| :--- | :--- | :--- | :--- |
| 56 | 168 | Đủ, còn 23 giờ | – |
| 52 | 156 | Đủ, còn 11 giờ | – |
| 50 | 150 | Đủ, còn 5 giờ | – |
| 48 | 144 | Thiếu 1 giờ | Cắt nhỏ |
| 44 | 132 | Thiếu 13 giờ | Cắt nhỏ và cắt AI (phải hỏi) |
| 40 | 120 | Thiếu 25 giờ | Cắt hết các mục ở bảng dưới vẫn thiếu; phải thu nhỏ cả Core |

| Cắt được gì | Giải phóng (giờ, ước lượng) |
| :--- | :--- |
| Cắt nhỏ: sửa và xóa ở C2, thanh trượt ở C10 | 3,5 |
| AI: I0 và I2 | 12,8 |
| Phần còn lại của C10 | Khoảng 4 |

**Khuyến nghị:** khoảng 50 giờ/tuần, tức nghỉ gần trọn một ngày. Phần cam kết vẫn đủ nhưng gần hết buffer, nên coi các mục có điều kiện là không có.

**Quy tắc điều chỉnh:** cuối tuần 1, lấy `giờ thực tế ÷ giờ kỳ vọng` của các việc đã xong. Với 168 giờ, kế hoạch chịu được tới khoảng 1,16.

| Tỷ lệ | Hành động |
| :--- | :--- |
| Tới 1,05 | Giữ kế hoạch |
| 1,05–1,15 | Bỏ các mục có điều kiện và cắt nhỏ ngay |
| Trên 1,15 | Hỏi chủ dự án về việc cắt AI hoặc C10, kèm hậu quả ở [03](03_MVP_PRIORITIZATION.md), mục 5 |

## 7. Phần chủ dự án tự viết

Đề bài kiểm tra phần code "mình trực tiếp thực hiện". Vì vậy đề xuất chủ dự án **tự viết, không dùng bản nháp của Claude**:

1. Một endpoint đơn giản ở C2, đi hết `main.py` → `schema.py` → `service/`.
2. Cái túi cơ bản ở C7 (chưa có trần nhóm), theo bài tính tay.
3. Hàm đếm kịch bản và trả kết luận ở C8.

Thời gian này đã nằm trong giờ của C2, C7, C8.

**Điều kiện merge mọi tính năng:** chủ dự án tự sửa một thay đổi nhỏ (ví dụ thêm một trường, đổi một ngưỡng) mà không nhờ Claude, và test vẫn đạt.
