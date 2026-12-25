# Prototype Phase 2B

Ba concept giao diện và một thử nghiệm một màn hình (Concept D, D-42) để Product Owner trải nghiệm và chọn hướng thiết kế (P-37). Đây là prototype: không phải mã production, không chốt framework, kiến trúc hay business rule nào.

> **Đã đóng băng (D-47, 2026-12-25).** Không phát triển tiếp. Sản phẩm chính thức viết riêng bằng Python; prototype chỉ còn để tham khảo giao diện và đối chiếu kết quả engine.

## Mở

```bash
open prototypes/index.html
```

Không cần cài đặt, server hay mạng. Portal cho phép mở từng concept, xem cạnh nhau, đổi cỡ màn hình, theme và hồ sơ mẫu.

| Đường dẫn | Nội dung |
| :--- | :--- |
| [index.html](index.html) | Portal so sánh |
| [concept-a-men-ngoc](concept-a-men-ngoc/) | Men Ngọc |
| [concept-b-duong-hoa-von](concept-b-duong-hoa-von/) | Đường Hòa Vốn |
| [concept-c-can-dong-ho](concept-c-can-dong-ho/) | Cân Đồng Hồ |
| [concept-d-culinary](concept-d-culinary/) | Concept D, chỉ có màn Kết quả. Nguồn ảnh và font: [ASSETS](ASSETS.md) |
| [qa](qa/TEST_RESULTS.md) | Kết quả kiểm tra, review, so sánh |
| [qa/VISUAL_AUDIT.md](qa/VISUAL_AUDIT.md) | Đánh giá thị giác trên ảnh chụp thật, điểm và đề xuất chờ PO |
| [qa/run_qa.py](qa/run_qa.py) | Chạy toàn bộ QA bằng một lệnh, xuất báo cáo và ảnh vào `qa/out/` |
| [qa/selftest.html](qa/selftest.html) | Tự kiểm tra engine và 25 màn hình ngay trong trình duyệt |
| [shared](shared/) | Dữ liệu, engine mô phỏng, trạng thái phiên |

## Kiến trúc nhỏ gọn

`data.js` → `simulation.js` → `utilities.js` → `app.js` của từng concept. Tất cả là classic script trên một object `window.SBO`, để chạy được bằng `file://`. Concept chỉ lo giao diện; mọi con số lấy từ `SBO.store`, nên các concept luôn cho cùng kết quả với cùng đầu vào.

**Phong cách ăn (D-46).** Mỗi phong cách là một dòng trong `MODES` ở `data.js`, gồm tên và `rule` (hệ số lặp món, gram rau tối thiểu, hệ số món thích). Engine tính giá trị, khoảng, điểm hòa vốn, độ nhạy và kết luận cho từng dòng. `evaluate()` trả về bộ số của phong cách đang chọn; `modes[id]` có bộ số của từng phong cách. Thêm phong cách không cần sửa engine.

## Giới hạn

- Nhà hàng, thực đơn và xác nhận dị ứng đều hư cấu. Giá có nguồn và giả định được ghi riêng ở từng món.
- Engine là bản mô phỏng theo quy tắc nháp (P-10, P-17, P-40). Phân loại món dùng bộ luật từ khóa, **không có AI nào chạy**.
- Nhập từ URL chỉ là mô phỏng, không gửi yêu cầu mạng.
- Trạng thái nằm trong bộ nhớ của trang. Tải lại trang là mất. Dị ứng và sở thích tự khai không được lưu, không đưa vào URL và không chuyển giữa các concept.
- Không dùng prototype để quyết định ăn uống khi bị dị ứng.
