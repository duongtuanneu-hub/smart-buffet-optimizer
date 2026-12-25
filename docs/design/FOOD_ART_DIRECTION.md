# Food Art Direction

Chuẩn hình ảnh món ăn của Smart Buffet Optimizer (D-45). Áp dụng cho Concept D; không chọn hướng thiết kế thay PO (P-37). Prompt từng món: [FOOD_IMAGE_PROMPTS](FOOD_IMAGE_PROMPTS.md).

## Ý tưởng

**Ảnh là chiếc đĩa.** Giao diện luôn cắt ảnh món thành hình tròn. Vì vậy mọi ảnh được chụp thẳng từ trên xuống, để miệng đĩa trùng với vành tròn. Người dùng thấy một bàn tiệc cùng bộ đĩa, không phải các ảnh bị cắt tròn.

## Chuẩn khung hình

| Yếu tố | Chuẩn | Vì sao |
| :--- | :--- | :--- |
| Tỷ lệ | Vuông 1:1, gốc từ 1000 px | Cắt tròn không mất món |
| Góc máy | 90°, nhìn thẳng từ trên | Đĩa tròn đều, mọi món xếp cạnh nhau được |
| Đĩa | Một bộ, hai men: gốm lì trắng ngà; men ngọc đậm cho món trắng (kem, cháo, há cảo, bánh bao). Viền champagne mảnh, không hoa văn; đường kính khoảng 94% khung | Món luôn tách khỏi đĩa |
| Món | Đúng **một phần** theo số gram trong dữ liệu, trên đĩa nhỏ, chiếm khoảng nửa mặt đĩa | Không thổi phồng khẩu phần; vẫn nhận ra ở cỡ 92 px |
| Nền | Vải lanh ngọc đậm `#123F35` | Trùng màu thương hiệu, không lộ nếu hở mép |
| Ánh sáng | Cửa sổ lớn, mềm, hướng 10 giờ, khoảng 5000 K; bóng đổ nhẹ phía phải dưới | Cùng hướng với đĩa trống trong giao diện |
| Màu | Đúng màu thật, không tăng bão hòa gắt | Ngon nhưng đáng tin |

Đây là mục tiêu, công cụ tạo ảnh không khớp tuyệt đối từng con số. Ảnh đã duyệt được cắt lại sát vành đĩa bằng trường `crop`. Món nước dùng bát nông cùng chất liệu, giữ nguyên góc máy. Nền tối: giao diện giảm sáng ảnh 8%, không cần ảnh riêng.

## Đúng món

1. Chỉ có nguyên liệu nêu trong mô tả món. Không thêm rau thơm, mè, đậu phộng, sốt để cho đẹp.
2. Lượng món không gợi ý khẩu phần lớn hơn thật. Món chưa rõ thành phần thì ảnh phải khiêm tốn, ví dụ Cháo tôm hùm không có cả con tôm.
3. Đúng giống, đúng cách chế biến: ghẹ khác cua, món nướng không dùng ảnh nguyên liệu sống. Ngoại lệ là món tự nướng hoặc nhúng tại bàn.
4. **Ảnh không bao giờ là dữ liệu.** Không suy ra thành phần, dị ứng, khối lượng hay giá từ ảnh, kể cả bằng AI.

## Nguồn và quyền

| Nguồn | Điều kiện |
| :--- | :--- |
| Ảnh chụp | CC0, phạm vi công cộng, CC BY. Lưu tên tác phẩm, tác giả và trang gốc. Không nhận NC, ND, SA hoặc nguồn không rõ |
| ChatGPT Images | [Điều khoản OpenAI](https://openai.com/policies/row-terms-of-use/) trao quyền với đầu ra cho người tạo, giữa người tạo và OpenAI, trong phạm vi luật cho phép; và cấm nói đầu ra là do người làm. Giao diện luôn ghi "tạo bằng AI" |
| ComfyUI trên máy PO | Model sẵn có là Wan 2.1 VACE 1.3B, [Apache 2.0](https://huggingface.co/Wan-AI/Wan2.1-VACE-1.3B), nhưng là model video; chất lượng ảnh món **NOT VERIFIED**. LoRA CausVid trên máy: [bản gốc](https://github.com/tianweiy/CausVid/blob/master/LICENSE.md) là CC BY-NC-SA, **không dùng** |

Ảnh AI có thể không được bảo hộ bản quyền ở một số nước, nên không coi bộ ảnh là tài sản độc quyền. Đây không phải tư vấn pháp lý.

## Quy trình

`assets.json` là nguồn duy nhất: mã món, mô tả ảnh, phân loại, tác giả, giấy phép, cách tạo, ngày, phiên bản. Công cụ [food_assets.py](../../prototypes/tools/food_assets.py) làm phần còn lại.

1. Ảnh mới đặt tên theo mã món, bỏ vào `art/inbox/`. Chạy công cụ: ảnh thành **ứng viên**, chưa hiện ra ngoài. File `_so-sanh.jpg` đặt ảnh cũ và mới cạnh nhau.
2. Một người hoặc agent không tạo ra ảnh đó xem ảnh gốc theo checklist bên dưới.
3. Đạt thì đặt `"approved": true` và chạy lại. Công cụ tăng phiên bản, dựng WebP 240, 480, 960 px, `catalog.js` và bảng ghi công.

Thêm món mới chỉ cần thêm một mục vào `assets.json`; giao diện không có danh sách món riêng. Khi có backend, từng món trả kèm thông tin ảnh của nó thay vì tải cả `catalog.js`, và file ảnh chuyển sang nơi lưu trữ riêng.

**Checklist duyệt:** đĩa tròn trọn trong khung; đúng góc và hướng sáng; đúng món; không nguyên liệu lạ; đúng số càng, chân, vỏ; không chữ, không logo; không bóng nhựa; nhận ra được ở 92 px; đặt cạnh ảnh khác không lạc tông.

## Khi không có ảnh

Hiện đĩa men ngọc trống, ghi "chưa có ảnh". Không mượn ảnh món khác, không vẽ biểu tượng nguyên liệu vì nhãn nhóm có thể sai. Ảnh tải lỗi cũng về đĩa này; trong lúc tải, đĩa giữ màu trung bình của ảnh.

## Hiện trạng, 2026-12-25

| Phân loại | Số món | Món |
| :--- | ---: | :--- |
| KEEP: đúng món, đủ đẹp | 2 | Ba chỉ bò, Dưa hấu |
| IMPROVE: đúng món, góc hoặc nền chưa đạt | 9 | Sashimi cá hồi, Rau muống, Ba chỉ heo, Gà xiên, Cá ngừ, Cải thảo, Há cảo, Bánh bao, Bánh flan |
| REPLACE: khác món hoặc khó nhận ra | 13 | Mực, Tôm sú, Ghẹ, Cua, Hàu, Ốc hương, Ngao, Sườn heo, Rau củ, Cánh gà, Nấm, Mì xào, Kem dừa |
| MISSING | 4 | Nghêu, Cơm rang, Chạo tôm, Cháo tôm hùm |

**Chưa ảnh nào đạt trọn chuẩn này**, kể cả nhóm KEEP: ảnh chụp có sẵn đến từ 24 bối cảnh khác nhau. Muốn đồng nhất cần tạo cả 28 món theo prompt. Lý do từng món nằm ở trường `note` trong `assets.json`.
