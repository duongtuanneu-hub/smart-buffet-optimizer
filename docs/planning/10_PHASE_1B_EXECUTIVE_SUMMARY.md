# 10 — Phase 1B Executive Summary

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu lịch sử, nội dung bên dưới giữ nguyên. Dự án nay là sản phẩm cá nhân độc lập: các ràng buộc quản trị, yêu cầu phê duyệt bên ngoài, giới hạn chỉ làm Backend và deadline cũ **hết hiệu lực** (D-26 đến D-29 trong [DECISIONS](../../DECISIONS.md)). Phạm vi hiện hành: [Product Scope](12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Đọc trong khoảng 10 phút. Ngày 2026-12-23. Mọi nội dung là **đề xuất chờ chủ dự án duyệt**.

## 1. Kết luận

**AI quay lại MVP. Lấy menu từ website cũng quay lại, nhưng ở dạng khác với hình dung ban đầu, nên cần bạn duyệt rõ:** phần cam kết không tự tải trang web, mà người dùng copy nội dung rồi dán vào.

- **Cam kết:** dán nội dung trang menu, **AI chạy trên máy bạn** sắp thành menu. Về nguyên tắc dùng được với trang nào copy được chữ; chất lượng chưa đo.
- **Có điều kiện:** nhập URL trực tiếp cho 2–3 website, và AI phân loại món lạ. Theo estimate hiện tại, **nhiều khả năng không kịp** nếu không đổi lấy thứ khác.

**Vì sao không hứa "dán URL bất kỳ"?** Chỉ 3/15 website buffet Việt Nam đã khảo sát có đủ tên món dạng chữ; 4/15 dùng ảnh, 6/15 nghi cần JavaScript.

**Vì sao phải chia cam kết và có điều kiện?** Làm toàn bộ MVP cần khoảng 164 giờ trên 168 giờ, tức gần như không có buffer.

## 2. Phạm vi đề xuất

| Nhóm | Cam kết | Giờ | Có điều kiện | Giờ |
| :--- | :--- | :--- | :--- | :--- |
| **MVP Core** | Nhà hàng, hạng vé, menu; CSV; từ điển món; giá trị có nguồn; dị ứng; ba chế độ; hoà vốn, giá vé trần, kết luận; giải thích | 70 | Excel | 3,2 |
| **MVP Intelligence** | Độ nhạy; "nên hỏi gì trước"; dán nội dung ra menu bằng AI, gồm bài kiểm tra AI | 20 | AI món lạ; URL được hỗ trợ | 16,2 |
| **Việc chung** | Học, API Spec, dữ liệu, spike, báo cáo, tích hợp | 55 | – | – |
| **Tổng** | | **145** | | **19** |

**Stretch, không có giờ:** phí đồ thừa, nhóm nhiều người, đọc ảnh, URL bất kỳ, AI viết lại lời giải thích. Core tự demo được mà không cần AI.

## 3. Nguồn lực

| | Giờ |
| :--- | :--- |
| Tuần 1–3 | 168 |
| Phần cam kết | 145 |
| **Buffer** | **23 (16%)** |
| Tuần 4: kiểm thử, sửa lỗi, tài liệu, vấn đáp | 56, gồm 11 buffer |

- **56 giờ/tuần là 8 giờ mỗi ngày, không nghỉ.** Với 50 giờ/tuần, phần cam kết vẫn đủ nhưng gần hết buffer.
- **Trước khi đóng băng tính năng (ngày 5 tuần 3) chỉ còn khoảng 8 giờ trống.** Trong ba mục có điều kiện, chỉ Excel (3,2 giờ) là vừa. Muốn chắc chắn có URL (7,5 giờ) thì phải đổi: ví dụ bỏ thanh trượt sở thích và phần sửa, xóa (khoảng 3,5 giờ), và bỏ Excel.
- Estimate là phán đoán, chưa có số liệu quá khứ. Cuối tuần 1 sẽ hiệu chỉnh.

## 4. Điểm tạo ấn tượng

1. **Một vé, ba người, ba kết luận**, kèm khoảng giá mà nguyên liệu còn bù được.
2. **Biết nên hỏi nhà hàng món nào, và khi nào dừng.** Trong ví dụ nghiên cứu: 3 trên 6 món.
3. **Tự chỉ ra điểm yếu:** kết luận đổi nếu *mọi* giá thấp hơn 15%; giá ghẹ ảnh hưởng nhiều nhất.
4. **Dán trang lộn xộn, ra menu:** phần có AI thật.
5. **Giá có nguồn và ngày; giả định được ghi là giả định.**

Điểm 1–3 dùng chung một engine nên rẻ và dễ giải thích.

## 5. Ba giới hạn phải biết

- **Menu thật thường sẽ ra "Chưa đủ dữ liệu"**, vì website không ghi khối lượng phần và thành phần dị ứng. Luồng trọn vẹn được demo trên Nhà hàng Mẫu.
- **Kết luận giả định ăn theo Max Value.** Với dữ liệu nghiên cứu, người được "Nghiêng về đáng" sẽ *thiếu* 40.000đ nếu ăn cân bằng. Sản phẩm hiển thị cả hai.
- **Chưa có bằng chứng model nào hiểu tốt menu tiếng Việt.** Vì vậy có bài kiểm tra đạt hay dừng.

## 6. Công nghệ ứng viên (chưa chốt)

| Phần | Ứng viên | Dự phòng |
| :--- | :--- | :--- |
| API | FastAPI, Pydantic | – |
| Lưu trữ | `sqlite3` | JSON |
| Tối ưu | Quy hoạch động, Python thuần | Tham lam |
| Hiểu tên món | Từ điển + `rapidfuzz` | `difflib` |
| AI | Ollama với Qwen-SEA-LION-v5-9B hoặc qwen3.5:9b | Tách theo dòng; `bge-m3` cho phân loại |
| URL (có điều kiện) | `beautifulsoup4` | Dán nội dung |
| Excel (có điều kiện) | `openpyxl` | CSV |

## 7. Quyết định cần duyệt

| # | Quyết định | Đề xuất | Nếu chọn khác |
| :--- | :--- | :--- | :--- |
| 1 | Phạm vi cam kết và có điều kiện | Như mục 2. Duyệt nghĩa là chấp nhận URL, Excel và AI món lạ **có thể không có** (đụng tới D-02) | Cam kết thêm URL: 7,5 giờ; AI món lạ: 8,7 giờ. Phải bỏ bớt thứ khác |
| 2 | Cách lấy menu từ website | Dán nội dung là chính, URL có điều kiện | URL là chính: chỉ dùng được với vài nhà hàng |
| 3 | AI làm gì | Tìm món trong văn bản, gợi ý món lạ; không đụng tới giá, kết luận, gỡ dị ứng | AI làm nhiều hơn thì khó kiểm chứng |
| 4 | Ngưỡng AI | Trên ba trang menu thật: tìm được ≥ 90% số món, và ≥ 90% dòng AI chọn đúng là món. Trượt thì dừng AI sau hai ngày và bỏ chữ "AI-powered" | Ngưỡng thấp hơn: người dùng phải sửa tay nhiều hơn |
| 5 | Quy tắc kết luận và "Chưa đủ dữ liệu" | Khi còn món chưa có giá trị, chỉ kết luận nếu ≥ 70% số món đã có giá trị và chúng lấp được ≥ 80% sức ăn. Lệch giá vé trong 5% thì ghi "sát ngưỡng". Chi tiết ở [03](03_MVP_PRIORITIZATION.md), mục 3 | Ngưỡng thấp hơn: nhiều kết luận hơn, kém chắc hơn |
| 6 | Thứ tự cắt | URL, AI món lạ, Excel → sửa/xóa, thanh trượt → **hỏi bạn** trước khi cắt AI | – |
| 7 | Cổng kiểm soát | Có kết luận vé hết tuần 2; biết AI đạt hay trượt hết ngày 2 tuần 3; đóng băng ngày 5 tuần 3; test dị ứng phải đạt hết | – |
| 8 | Phần bạn tự viết | Một endpoint, cái túi cơ bản, hàm kết luận | Ít hơn: rủi ro khi vấn đáp |
| 9 | Hồ sơ người ăn không lưu | Chỉ gửi theo request, để bảo vệ thông tin sức khỏe | Lưu sở thích: thêm giờ |
| 10 | Mọi endpoint có Response Schema (P-15) | Có | – |
| 11 | Nhịp làm việc | Khoảng 50 giờ/tuần, nghỉ gần trọn một ngày, coi như không có mục có điều kiện | 56 giờ: thêm khoảng 18 giờ buffer nhưng dễ kiệt sức |

Nơi đặt WBS (P-13) chờ template.

## 8. Blocker

| Blocker | Chặn việc gì | Ai xử lý |
| :--- | :--- | :--- |
| Chưa có template API Spec, WBS, bảng phân công | Bản chính thức của ba tài liệu | Bạn |
| Đề tài và thư viện ngoài chưa được xác nhận | API Spec; import file, AI | Bạn hỏi giảng viên |
| Chưa biết ngày bắt đầu và lịch vấn đáp | WBS có ngày | Bạn hỏi giảng viên |
| Chưa rõ cách khai báo AI và cách chấm phần nhóm | Cách trình bày khi vấn đáp | Bạn hỏi giảng viên |

Bạn có thể duyệt phạm vi này ngay, nhưng nó chỉ thành chính thức khi giảng viên duyệt API Spec. Nên gửi giảng viên phần cam kết là chính, phần có điều kiện ghi riêng là "mở rộng nếu kịp".

## 9. Đọc tiếp

[03 — Ưu tiên và quy tắc kết luận](03_MVP_PRIORITIZATION.md) · [06 — Estimate](06_EFFORT_ESTIMATION.md) · [08 — WOW và demo](08_WOW_FEATURE_STRATEGY.md) · [09 — Review độc lập](09_INDEPENDENT_REVIEW.md)
