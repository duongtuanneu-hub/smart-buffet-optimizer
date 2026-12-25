# 12 — Product Scope

Ngày 2026-12-23. **Đây là phạm vi hiện hành**, thay cho [planning/11](11_MAXIMUM_WOW_SCOPE.md). Bảng ở mục 1 đã được PO chốt. Ghi chú dưới bảng nhắc lại quyết định hoặc ghi rõ là suy luận của AI. Mục 2 đến 5 là phân tích và đề xuất, **chưa duyệt**.

## 1. Tính năng MVP đã chốt

| Nhóm | Tính năng | Mã | Quyết định |
| :--- | :--- | :--- | :--- |
| Nền tảng | Backend Python và FastAPI | C1 | D-21, D-28 |
| Dữ liệu | Nhà hàng, hạng vé, menu; nhập tay | C2 | D-21 |
| Dữ liệu | Sửa, xóa từng món; sửa phân loại AI | C2, C6 | D-33 |
| Nhập liệu | CSV; dán văn bản | C3, I2 | D-21 |
| Nhập liệu | URL từ đúng 1 website | I3 | D-31 |
| AI local | Trích xuất tên món và phân loại món mới | I0, I2, I1 | D-30, D-23 |
| Tối ưu | Quy hoạch động; Max Value, Balanced, Personalized, mỗi chế độ có kết luận riêng | C7, C10 | D-03, D-21, D-46 |
| Phân tích | Hoà vốn, độ nhạy giá, giải thích kết quả | C8, I4, C9 | D-21 |
| Phân tích | Slider sức ăn | Mới | D-32 |
| Phân tích | So sánh hai hạng vé cùng một hồ sơ | C8 | D-34 |
| Phân tích | Câu hỏi ưu tiên cần hỏi nhà hàng | I5 | D-35 |

**Chưa chốt:** frontend được phép phát triển (D-28), nhưng framework và mức độ trong MVP chờ P-28.

- Từ điển món (C4), giá trị tham chiếu (C5) và hồ sơ dị ứng (C6) là phần lõi mà các tính năng trên cần. Đây là suy luận của AI từ D-05, D-15, D-16.
- Slider sở thích (tài liệu cũ gọi là "thanh trượt") khác slider sức ăn. Nó vẫn trong phạm vi, được phép cắt nếu cần (D-24), chờ P-31.
- Import Excel nằm ngoài MVP (D-22).

Mã C và I được giải thích ở [planning/02](02_FEATURE_CATALOG.md).

## 2. Dependency

- **D-30 → D-33:** người dùng phải sửa được nhãn AI.
- **D-33 → D-35:** sửa món có thể làm mất xác nhận, nên danh sách câu hỏi phải tính lại.
- **D-32, D-34, D-35** dùng lại hàm đánh giá vé. D-35 có thể dùng thêm kết quả độ nhạy.
- **D-31** đi chung đường với văn bản dán vào và chạy được bằng bộ luật khi không có AI.

## 3. Lỗ hổng thiết kế phải xử lý trong Phase 2

Phát hiện khi đối chiếu D-30 đến D-35 với [nháp API](../sprint/06_API_CANDIDATES_DRAFT.md) và [business rules](../sprint/07_BUSINESS_RULES_DRAFT.md). Theo dõi trạng thái ở [13](13_OPEN_FINDINGS.md).

| # | QĐ | Lỗ hổng |
| :--- | :--- | :--- |
| N1 | D-30 | `DishInput` không lưu nhãn do AI gợi ý hay đã xác nhận, nên server không chặn được nhãn chưa xác nhận |
| N2 | D-30 | Món phân loại xong nhưng không có giá tham chiếu vẫn bị coi là thiếu dữ liệu; chưa có cách nhập giá (P-34) |
| N3 | D-30 | Chưa có ngưỡng tin cậy và cách xử lý riêng cho phân loại (P-11); hai tài liệu dùng 7 và 15 nhóm món khác nhau |
| N4 | D-32 | Thiết kế cũ chỉ có ô nhập `capacity_g`; thanh trượt cũ là độ mạnh **sở thích**. Trang `/docs` nhiều khả năng không có slider, nên cần giao diện |
| N5 | D-33 | Chưa rõ sửa nhóm món hoặc nhãn AI thì xác nhận dị ứng còn hiệu lực không (P-32) |
| N6 | D-34 | Hồ sơ có món chỉ thuộc một hạng thì hạng kia trả lỗi 422 (VR-09) |
| N7 | D-34 | Khi cả hai hạng đều không đáng, hệ thống vẫn chọn một hạng "tốt hơn"; dữ liệu mẫu dùng cùng menu cho hai hạng (P-35) |
| N8 | D-35 | Thiết kế cũ chỉ hỏi về dị ứng: người không dị ứng nhận danh sách rỗng, dù số phần tối đa và loại hàng ảnh hưởng nhiều tới kết luận (P-33) |

## 4. Đọc tài liệu cũ thế nào

Tài liệu lịch sử chỉ là evidence nghiên cứu, kể cả đoạn không có nhãn. Khi khác với mục 1 hoặc bảng dưới đây thì bỏ qua tài liệu cũ.

Khi các tài liệu cũ nói khác nhau về một điểm kỹ thuật **chưa chốt**, tham khảo theo thứ tự: planning/11, sprint, planning còn lại, research. [planning/11, mục 8](11_MAXIMUM_WOW_SCOPE.md) cho biết số nào đã được thay ở vòng đó; các cột "Đang dùng" và "Đã chốt" trong mục đó phản ánh phạm vi cũ, **không** phải quyết định hiện hành.

| Tài liệu cũ ghi | Hiện hành |
| :--- | :--- |
| Chỉ làm Backend, không làm giao diện | Được phép có frontend (D-28) |
| Hạn chế thư viện ngoài, giới hạn số endpoint | Không còn giới hạn bên ngoài; chọn theo nhu cầu sản phẩm |
| Cần phê duyệt bên ngoài cho scope hoặc API Spec | PO duyệt (D-27) |
| Đóng băng ở tuần 3, cổng theo tuần, cắt khi trễ | Baseline tham khảo; không tự cắt (D-29) |
| URL 1–3 website, "có điều kiện" | Đúng 1 website, trong MVP (D-31) |
| AI phân loại món lạ "có điều kiện" hoặc "mặc định không làm" | Trong MVP, qua benchmark (D-30, D-23) |
| Bỏ AI khi benchmark không đạt (planning/11, mục 4) | Báo kết quả và hỏi PO, không tự bỏ (D-23, D-30) |
| Cấu trúc `main.py`, `schema.py`, `service/` là bắt buộc | Chỉ là đề xuất, chờ P-09 |
| Repository private | PUBLIC lâu dài (D-36) |
| Đề xuất cắt sửa, xóa, so hạng vé, câu nên hỏi | Giữ tất cả (D-33 đến D-35) |
| "Thanh trượt" | Là slider **sở thích** (D-24, chờ P-31), không phải slider **sức ăn** (D-32) |
| Import Excel | Ngoài MVP (D-22) |

## 5. Estimate tham khảo và ba plan

**PO chưa chọn plan nào (P-08).** Chọn plan không tự động chốt P-11, P-28 hay P-31, dù nội dung plan có nhắc tới. Các con số chỉ để tham khảo, không phải cam kết.

Estimate dưới đây do AI lập trong phiên audit ngày 2026-12-23, trước khi đổi governance; độ tin cậy Thấp – Trung bình, chưa có giờ thực tế.

| | Plan A | Plan B | Plan C |
| :--- | :--- | :--- | :--- |
| Nội dung | Giữ đủ D-30 đến D-35, phân loại bằng LLM, trang slider đầy đủ | Giữ đủ D-30 đến D-35, phân loại bằng embedding, slider đọc kết quả tính sẵn, cố định độ mạnh sở thích | Phương án thu hẹp từ Plan B: hoãn trang slider, URL và AI phân loại |
| Giờ kỳ vọng | 185 | 178 | 161 |

Cách tính: `E = (O + 4M + P) / 6` cho từng việc. Nền là 159,1 giờ ở planning/11, trừ 0,5 giờ vì chỉ còn 1 website, rồi cộng phần phát sinh:

| Phần phát sinh (giờ) | Plan A | Plan B |
| :--- | :--- | :--- |
| Phân loại món mới (D-30) | 8,7 | 6,5 |
| API nhiều mức sức ăn và trang slider (D-32) | 6,4 | 4,8 |
| D-33, D-34, D-35 | 3,7 | 3,7 |
| Sửa quy tắc kết luận, dữ liệu mẫu, đồng bộ tài liệu | 7,6 | 5,3 |
| Cố định độ mạnh sở thích | – | −1,2 |

Nền 159,1 giờ đã có bản cơ bản của sửa và xóa món, so hai hạng vé và câu hỏi cho nhà hàng. Dòng "D-33, D-34, D-35" chỉ là phần tăng thêm.

Plan C bằng Plan B trừ trang slider 2,7, URL 7,2 và AI phân loại 6,5. Tổng có thể lệch 0,3 do làm tròn.

Plan C hoãn các tính năng đã chốt, nên chỉ được dùng khi PO đổi quyết định.

**Phải ước lượng lại trước khi dùng để lập roadmap**, vì các con số trên:

- **Chưa gồm** frontend hoàn chỉnh, deployment, bảo mật khi chạy công khai.
- **Còn gồm** các đầu việc quản trị cũ không còn cần, ví dụ báo cáo định kỳ.
