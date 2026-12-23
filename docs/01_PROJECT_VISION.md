# 01 — Project Vision

## Vấn đề

Khách ăn buffet trả một mức giá cố định nhưng sức ăn và thời gian có hạn. Họ thường khó biết nên chọn món nào để bữa ăn đáng tiền mà vẫn hợp khẩu vị và cân bằng.

## Sản phẩm

**AI-powered Smart Buffet Optimizer** là hệ thống Backend nhận dữ liệu nhà hàng, menu và sở thích người dùng, sau đó đề xuất tổ hợp món tối ưu kèm giải thích. Hệ thống áp dụng được cho mọi nhà hàng, không gắn với một thương hiệu cụ thể.

## Mục tiêu

1. Đáp ứng toàn bộ yêu cầu bắt buộc trong [Requirement Checklist](00_REQUIREMENT_CHECKLIST.md), trừ mục được giảng viên miễn hoặc điều chỉnh (ví dụ MR-09 về làm nhóm).
2. Giải quyết một bài toán thực tế, demo được từ đầu đến cuối trên `/docs` của FastAPI.
3. Có điểm nhấn kỹ thuật là Optimization Engine với kết quả giải thích được.
4. Chủ dự án hiểu và giải thích được mọi phần code khi vấn đáp.
5. Không phát sinh chi phí.

## Phạm vi đã thống nhất

| Nhóm | Chức năng |
| :--- | :--- |
| Dữ liệu nền | Restaurant Management, Menu Management, User Preferences |
| Nhập liệu | Manual Data Entry, Excel/CSV Import, Automated Menu Extraction từ website nhà hàng |
| AI | AI-powered Menu Analysis, AI-assisted Food Value Estimation |
| Tối ưu | Optimization Engine: Max Value, Balanced, Personalized |
| Kết quả | Result Analysis |

Ba chế độ tối ưu, mô tả ở mức ý tưởng (công thức chưa chốt):

- **Max Value**: ưu tiên tổng giá trị ước tính của món ăn so với giá vé.
- **Balanced**: cân đối giữa giá trị và sự đa dạng, cân bằng của bữa ăn.
- **Personalized**: ưu tiên sở thích và các hạn chế của người dùng.

Bảng trên là phạm vi ban đầu (D-02). **Phạm vi hiện hành** là Maximum WOW (D-21, D-22) ở [planning/11](planning/11_MAXIMUM_WOW_SCOPE.md): bỏ Excel, website giới hạn 1–2 trang được hỗ trợ, thêm hoà vốn và độ nhạy. AI không tạo giá. Phạm vi chính thức chốt khi giảng viên duyệt API Spec.

## Ngoài phạm vi

- Giao diện người dùng (đề bài chưa yêu cầu).
- API, cloud hoặc subscription trả phí.
- Tư vấn y tế hoặc dinh dưỡng chuyên môn.

## Nguyên tắc dữ liệu ước tính

- Mỗi giá trị ước tính phải có **nguồn**, **giả định** và **mức độ tin cậy**.
- Phân biệt rõ dữ liệu người dùng nhập, dữ liệu lấy từ website và dữ liệu AI suy đoán.
- Không trình bày dữ liệu AI suy đoán như dữ liệu đã xác minh.
- Chức năng lõi phải dùng được khi AI hoặc website không khả dụng, thông qua nhập tay hoặc import file.

## Tiêu chí thành công

- Mọi mục "Bắt buộc" trong checklist có evidence hoàn thành, trừ mục được giảng viên miễn hoặc điều chỉnh.
- Demo trọn luồng: nhập menu → chọn chế độ → nhận đề xuất kèm giải thích.
- Điểm Mini Project trên 5, mục tiêu của dự án là cao hơn mức này đáng kể.

## Chưa chốt

Công nghệ AI, tham số thuật toán, database và kiến trúc chi tiết. Xem [DECISIONS.md](../DECISIONS.md).
