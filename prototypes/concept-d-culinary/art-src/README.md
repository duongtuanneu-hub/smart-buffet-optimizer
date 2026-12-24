# Ảnh món của Concept D

Mỗi món được dựng thành một bản đồ độ cao có màu, độ nhám và độ trong, rồi chiếu sáng bằng cách bắn tia: đèn softbox, bóng mềm, phản chiếu, tán xạ dưới bề mặt. Không dùng ảnh, model hay texture bên ngoài.

| File | Nội dung |
| :--- | :--- |
| `render.h` | Hình học, vật liệu, ánh sáng |
| `jpeg.h` | Ghi JPEG |
| `plates.cpp` | Từng món, tên trùng với `id` trong `shared/data.js` |

Dựng lại, chỉ cần trình biên dịch C++17 (có sẵn trong Xcode Command Line Tools). Chạy từ gốc repo:

```bash
c++ -std=c++17 -O3 -ffast-math -o /tmp/plates prototypes/concept-d-culinary/art-src/plates.cpp
/tmp/plates prototypes/concept-d-culinary/art            # tất cả, khoảng một phút
/tmp/plates prototypes/concept-d-culinary/art ca-hoi cua  # chỉ vài món
```

Thêm món: viết một hàm trong `plates.cpp`, đăng ký vào `all`. Món không có ảnh, ví dụ món người dùng tự nhập, hiện đĩa trống `trong.jpg`.
