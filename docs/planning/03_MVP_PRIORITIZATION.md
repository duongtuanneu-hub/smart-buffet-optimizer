# 03 — MVP Prioritization

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu lịch sử, nội dung bên dưới giữ nguyên. Dự án nay là sản phẩm cá nhân độc lập: các ràng buộc quản trị, yêu cầu phê duyệt bên ngoài, giới hạn chỉ làm Backend và deadline cũ **hết hiệu lực** (D-26 đến D-29 trong [DECISIONS](../../DECISIONS.md)). Phạm vi hiện hành: [Product Scope](12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Trạng thái: đề xuất. Thay cho phần phân nhóm ở [Phase 1A](../research/06_FEATURE_PRIORITIZATION.md).

## 1. Điểm ưu tiên

Giữ công thức Phase 1A để so sánh được:
`3 × User Value + 2 × WOW + 2 × Dễ giải thích + Data + (6 − Complexity) + (6 − Effort)`, tối đa 50. Với Complexity và Effort, 5 là khó nhất. Điểm là đánh giá chủ quan.

| Tính năng | Nhóm | UV | WOW | Dễ giải thích | Data | Complexity | Effort | Điểm |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| I5 Nên hỏi gì trước | Intelligence | 5 | 5 | 5 | 4 | 2 | 1 | 48 |
| C8 Hoà vốn, giá trần, kết luận | Core | 5 | 5 | 5 | 4 | 2 | 2 | 47 |
| C9 Giải thích | Core | 5 | 4 | 5 | 5 | 2 | 2 | 46 |
| I4 Độ nhạy | Intelligence | 5 | 5 | 4 | 4 | 2 | 2 | 45 |
| C6 Hồ sơ và dị ứng | Core | 5 | 3 | 5 | 5 | 2 | 2 | 44 |
| C10 Ba chế độ và so sánh | Core | 4 | 4 | 5 | 5 | 2 | 2 | 43 |
| C5 Giá trị tham chiếu | Core | 5 | 5 | 4 | 3 | 3 | 4 | 41 |
| C3 Import CSV | Core | 4 | 3 | 5 | 5 | 2 | 3 | 40 |
| C4 Từ điển món | Core | 4 | 3 | 5 | 4 | 2 | 2 | 40 |
| C7 Engine Max Value | Core | 5 | 4 | 4 | 4 | 4 | 4 | 39 |
| I2 Dán nội dung ra menu | Intelligence | 4 | 5 | 4 | 4 | 4 | 3 | 39 |
| I1 AI gợi ý món lạ, gồm gán nhãn và kiểm tra | Intelligence | 4 | 5 | 3 | 4 | 4 | 2 | 38 |
| C2 Nhà hàng, hạng vé, menu | Core | 4 | 1 | 5 | 5 | 2 | 2 | 37 |
| C11 Import Excel | Core | 3 | 1 | 5 | 5 | 2 | 1 | 35 |
| S2 Nhóm nhiều người | Stretch | 4 | 4 | 3 | 4 | 4 | 4 | 34 |
| S5 Phí đồ thừa, giờ ăn | Stretch | 3 | 2 | 5 | 3 | 2 | 2 | 34 |
| C1 Khung dự án, lưu trữ, dữ liệu mẫu | Core | 2 | 1 | 5 | 5 | 1 | 2 | 32 |
| I3 URL được hỗ trợ | Intelligence | 3 | 4 | 3 | 2 | 4 | 3 | 30 |
| S3 Đọc ảnh menu | Stretch | 3 | 4 | 2 | 3 | 5 | 4 | 27 |
| S4 AI viết lại giải thích | Stretch | 2 | 3 | 2 | 4 | 3 | 2 | 27 |
| I0 Bộ nối AI và bài kiểm tra | Intelligence | 2 | 2 | 4 | 3 | 4 | 3 | 26 |
| S1 URL bất kỳ | Stretch | 3 | 3 | 2 | 2 | 4 | 4 | 25 |

**Đọc bảng:** điểm không quyết định thứ tự làm. C1, C2, I0 điểm thấp nhưng tính năng khác phụ thuộc vào chúng.

**Vì sao I2 cam kết còn I1, I3 có điều kiện?** I2 điểm cao hơn, phục vụ cả yêu cầu AI lẫn website, và dùng được cho nhiều nhà hàng hơn. I3 điểm thấp vì chỉ chạy với vài website và còn phải đọc điều khoản của họ.

## 2. Vì sao xếp như vậy

| Quyết định | Lý do |
| :--- | :--- |
| Ba chế độ vào Core | Cùng một engine, đổi tham số. Là phạm vi đã chốt (D-03) |
| Giá vé trần vào Core | Kết luận bốn mức trở thành phép đếm đơn giản |
| Excel có điều kiện | CSV đã đủ nhập cả menu. Excel rẻ nên là mục có điều kiện được làm đầu tiên |
| Độ nhạy và "nên hỏi gì" làm trước AI | Chắc chắn làm được, nên luôn có điểm nhấn kể cả khi AI trượt |

## 3. Quy tắc kết luận vé (cụ thể hóa Decision 10)

**Hai con số**

- **Giá thực trả** = giá niêm yết × (1 + phụ thu) × (1 + thuế). Ví dụ ngày lễ: 625.000 × 1,10 × 1,08 = 742.500đ. Mọi so sánh dùng số này, không dùng giá niêm yết.
- **Giá vé trần** = giá trị nguyên liệu cao nhất đạt được trong sức ăn đã chọn, **nếu ăn theo Max Value**. Max Value dùng giá trị bán lẻ thuần, không nhân hệ số đa dạng hay sở thích, nên giá trị thực đơn Max Value ở kịch bản cơ sở **chính là** giá trần cơ sở. Tính ba lần: thận trọng, cơ sở, lạc quan. Luôn hiển thị cả khoảng, kèm câu "chỉ tính nguyên liệu".

| Số kịch bản có giá trần ≥ giá thực trả | Kết luận |
| :--- | :--- |
| 3/3 | Đáng |
| 2/3 | Nghiêng về đáng |
| 1/3 | Nghiêng về không đáng |
| 0/3 | Không đáng |

**Luôn kèm chênh lệch theo từng chế độ**, vì kết luận trên giả định người ăn chọn món đáng tiền nhất. Với dữ liệu nghiên cứu, người ăn vừa được "Nghiêng về đáng", nhưng ở kịch bản cơ sở: Max Value **dư 118.000đ**, Balanced **thiếu 40.000đ**, Personalized **thiếu 11.000đ**.

### Phân loại món cho một người

| Nhóm | Gồm | Dùng để tính |
| :--- | :--- | :--- |
| Loại hẳn | Món "không ăn"; món **có** chất người đó dị ứng | Không bao giờ |
| **A** — dùng được | Có giá trị, và (người đó không khai dị ứng, hoặc món đã được xác nhận cho **mọi** nhóm dị ứng người đó khai) | Thực đơn, giá trần, mọi con số hiển thị |
| **B** — chưa rõ dị ứng | Có giá trị, còn ít nhất một nhóm dị ứng chưa được xác nhận | Chỉ dùng nội bộ để quyết định có cần hỏi không |
| **U** — thiếu giá trị | Chưa có giá hoặc khối lượng, kể cả khi cũng chưa rõ dị ứng | Tính độ phủ |
| **K** — đã hỏi, không ai biết | Nhà hàng trả lời "không biết" | Bị loại trong lần này, chỉ đếm để ghi chú |

Không có nhãn trung gian nào kiểu "không thấy dấu hiệu": món chưa được người dùng xác nhận thì không thuộc A.

### Các bước, theo đúng thứ tự

1. Hạng vé chưa có món nào: "Chưa đủ dữ liệu".
2. Có món nhưng A, B, U, K đều rỗng: "Không đáng", lý do "không còn món nào phù hợp với hồ sơ".
3. Tính kết luận trên A. Nếu "Đáng" thì trả luôn: thêm món chỉ có thể làm giá trần tăng hoặc giữ nguyên.
4. Nếu có B: tính lại trên A + B. **Khác** kết luận ở bước 3 thì trả "Chưa đủ dữ liệu" kèm câu nên hỏi (I5), và mức tạm tính chỉ trên món đã xác nhận.
5. Nếu có U: cần (a) ít nhất 70% số món trong A + B + U đã có giá trị, **và** (b) các món trong A lấp được ít nhất 80% sức ăn. "Lấp được" là số gram tối đa xếp vừa, theo giới hạn phần và trần nhóm, ở kịch bản cơ sở. Không đạt thì "Chưa đủ dữ liệu", kèm danh sách món thiếu giá trị.
6. Còn lại thì trả kết luận ở bước 3. Nếu U hoặc K không rỗng thì **bắt buộc** kèm ghi chú "chưa tính N món, kết luận có thể cao hơn".

**Mọi con số từ lần tính A + B không được hiển thị ở đâu cả**, kể cả giá trần, hoà vốn, độ nhạy hay lời giải thích.

Nếu U rỗng thì bỏ qua bước 5. Ví dụ người dị ứng cả giáp xác và nhuyễn thể chỉ còn hai món, lấp được 77% sức ăn: kết luận là "Không đáng", không phải "Chưa đủ dữ liệu".

**Thứ tự câu nên hỏi:** món trong B làm giá trần cơ sở tăng nhiều nhất đứng trước; bằng nhau thì xét kịch bản lạc quan, rồi theo tên. I5 chỉ nói "đủ để kết luận về giá vé" khi các bước trên không còn trả "Chưa đủ dữ liệu". Nếu hết câu cần hỏi mà vẫn vướng bước 5 thì nói rõ là còn thiếu giá trị món.

**Sát ngưỡng:** nếu giá trần ở **bất kỳ** kịch bản nào lệch giá thực trả không quá 5% thì gắn thêm nhãn "sát ngưỡng".

Các ngưỡng 70%, 80% và 5% là lựa chọn thiết kế, chưa có cơ sở khoa học.

### Hai loại thực đơn

| | Thực đơn tối đa | Thực đơn vừa đủ |
| :--- | :--- | :--- |
| Là gì | Tốt nhất trong sức ăn đã chọn, có ở cả ba chế độ | Mức gram **nhỏ nhất** mà thực đơn Max Value đạt giá thực trả |
| Dùng cho | Giá trần, so sánh ba chế độ | Gợi ý "ăn đến đây là đủ" |
| Ví dụ Max Value, 450 g | 793.000đ | 677.000đ ở 360 g |

Không đạt giá vé thì không có thực đơn vừa đủ, và không gợi ý ăn thêm. Chỉ Max Value có loại này: ở Personalized, ăn nhiều hơn có thể cho giá trị bán lẻ thấp hơn vì thực đơn ưu tiên sở thích, nên "vừa đủ" không có nghĩa.

### So sánh hai hạng vé

Dùng `giá trần cơ sở − giá thực trả`; hạng có số lớn hơn thì có lợi hơn. Một trong hai hạng "Chưa đủ dữ liệu" thì không so sánh và nói rõ lý do.

## 4. Thứ tự làm và cổng kiểm soát

Đây là thứ tự phụ thuộc, **không phải WBS**. Tuần 1–4 tính từ ngày bắt đầu chính thức, hiện chưa biết.

| Cổng | Muộn nhất | Điều kiện đạt | Nếu không đạt |
| :--- | :--- | :--- | :--- |
| **G0** API Spec | Tuần 1 | Giảng viên duyệt | Chỉ làm spike, dữ liệu, học. Không lập trình hàng loạt |
| **G1** Khung chạy được | Hết tuần 1 | C1, C2 chạy trên `/docs`; spike có kết quả | Bỏ sửa, xóa ở C2 |
| **G2** Có kết luận vé | Hết tuần 2 | C1–C8 qua tiêu chí; **bộ test dị ứng đạt hết** | Bỏ phần có điều kiện; hỏi chủ dự án có giữ I2 không |
| **G2b** AI đi tiếp? | Hết ngày 2 tuần 3 | I2 có kết quả đo | Dừng làm AI ngay, bật dự phòng, xem [05](05_TECHNICAL_FEASIBILITY.md) |
| **G3** Đóng băng tính năng | Hết ngày 5 tuần 3 | Phần cam kết qua tiêu chí; bộ test dị ứng chạy lại đạt | Phần chưa xong thành "hướng phát triển" |

**Thứ tự tuần 3:** I0 và I2 (khoảng 12,8 giờ, **không quá hai ngày**) → C9, C10, I5, I4 → mục có điều kiện. Làm AI trước để biết sớm có trượt không. Giới hạn hai ngày bảo vệ các tính năng chắc chắn phía sau.

Trước G3 còn khoảng 8 giờ trống. Vì vậy trong ba mục có điều kiện, **thực tế chỉ Excel (3,2 giờ) là vừa**. URL (7,5 giờ) và AI món lạ (8,7 giờ) chỉ làm được khi đi trước kế hoạch, hoặc khi chủ dự án đổi lấy một mục khác, ví dụ bỏ thanh trượt sở thích và phần sửa, xóa.

## 5. Thứ tự cắt

Từ bước 3 trở xuống phải hỏi chủ dự án. Bước 1 đụng tới phạm vi đã chốt D-02 (URL, Excel), nên **duyệt phạm vi này đồng nghĩa chấp nhận ba mục đó có thể không có**.

1. Không làm I3 (URL), I1 (AI món lạ), Excel. Không giải phóng giờ của phần cam kết.
2. Sửa và xóa ở C2; thanh trượt ở C10. Giải phóng khoảng 3,5 giờ.
3. I2 và I0, giải phóng khoảng 12,8 giờ. **Hậu quả: sản phẩm không còn AI và không còn lấy menu từ website**, trái Decision 02; phải bỏ chữ "AI-powered" (D-14).
4. Balanced và Personalized, giải phóng thêm khoảng 4 giờ. Thay đổi D-03.

**Không cắt:** C5–C9, I4, I5.
