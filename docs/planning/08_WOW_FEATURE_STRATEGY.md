# 08 — WOW Feature Strategy

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu lịch sử, nội dung bên dưới giữ nguyên. Dự án nay là sản phẩm cá nhân độc lập: các ràng buộc quản trị, yêu cầu phê duyệt bên ngoài, giới hạn chỉ làm Backend và deadline cũ **hết hiệu lực** (D-26 đến D-29 trong [DECISIONS](../../DECISIONS.md)). Phạm vi hiện hành: [Product Scope](12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Trạng thái: đề xuất.

## 1. Nguyên tắc

WOW đến từ việc hệ thống **trả lời được câu mà người xem không ngờ một API có thể trả lời**, không đến từ số lượng endpoint. Mỗi WOW phải qua ba câu hỏi:

1. Người dùng thật có làm gì khác đi nhờ nó không?
2. Có demo được trong 30 giây không?
3. Chủ dự án có giải thích được trên giấy không?

## 2. Năm khoảnh khắc

| # | Khoảnh khắc | Tính năng | Câu người xem nhớ | Có AI? |
| :--- | :--- | :--- | :--- | :--- |
| W1 | **Một vé, ba người** | C8 | "Cùng vé, ba người, ba kết luận khác nhau, kèm khoảng giá mà nguyên liệu còn bù được" | Không |
| W2 | **Biết nên hỏi gì, và khi nào dừng** | I5 | "Trong ví dụ này chỉ cần hỏi 3 trên 6 món" | Không |
| W3 | **Tự chỉ ra điểm yếu của mình** | I4 | "Kết luận sẽ đổi nếu mọi giá thấp hơn 15%. Con số ảnh hưởng nhiều nhất là giá ghẹ" | Không |
| W4 | **Dán một trang lộn xộn, ra menu** | I2 | "Trang nào copy được chữ cũng dán được, AI chỉ ra dòng nào là món" | **Có** |
| W5 | **"Con số này từ đâu?"** | C5 | "Giá nào cũng có nguồn và ngày; số nào giả định thì ghi là giả định" | Không |

**Ba người của W1** (450 g, dữ liệu nghiên cứu): ăn được mọi món → *Nghiêng về đáng*; dị ứng giáp xác → *Nghiêng về không đáng*; dị ứng giáp xác và nhuyễn thể → *Không đáng*. Số cuối cùng lấy từ Nhà hàng Mẫu khi chạy thật.

**W2 và W3 là khác biệt mạnh nhất.** README của AYCE Damage Calculator, đối thủ gần nhất, không nhắc tới hai tính năng này. Đây chưa phải bằng chứng là chưa ai làm, nên không nói "đầu tiên".

**Không nói quá:** W2 không bảo đảm ít câu hỏi nhất, và "đủ" nghĩa là đủ để kết luận **về giá vé**, không phải về an toàn dị ứng.

## 3. Vì sao đây là "thông minh" chứ không phải "phức tạp"

W1, W2, W3 dùng **cùng một engine**, chỉ chạy lại với câu hỏi khác:

| Câu hỏi | Cách chạy lại |
| :--- | :--- |
| Vé có đáng không? | 3 lần, với số liệu thận trọng, cơ sở, lạc quan |
| Con số nào quan trọng nhất? | Tăng và giảm từng số 25%, xem giá trần đổi bao nhiêu |
| Nên hỏi món nào? | Thử xác nhận từng món, xem món nào làm giá trần tăng nhiều nhất |
| Ăn cân bằng mất bao nhiêu? | Đổi tham số rồi so kết quả |

Vì vậy tăng được giá trị mà gần như không tăng độ khó. Đây cũng là câu trả lời tốt khi vấn đáp: "Tôi viết một engine tốt, rồi đặt cho nó nhiều câu hỏi hay."

## 4. AI được giới thiệu thế nào

Nói: *"Luật xử lý điều đã biết, AI gợi ý điều chưa biết, người dùng xác nhận, và AI không bao giờ quyết định giá."*

- Chỉ ra vì sao AI trả **số dòng** chứ không trả tên món: để nó không thể bịa hay sửa tên.
- Cho xem một dòng AI bỏ sót và cách người dùng lấy lại. Việc này thuyết phục hơn là chỉ khoe chỗ đúng.
- Công bố kết quả đo, kể cả khi thấp.
- Không gọi W2 và W3 là AI.
- Chữ "AI-powered" chỉ dùng khi I2 hoặc I1 đạt ngưỡng.

## 5. Kịch bản demo

Đề bài không nêu thời lượng demo; báo cáo tuần khoảng 5 phút. **Bản chính là bản 3 phút**, bản 8 phút chỉ dùng khi được cho thời gian. Thay cho kịch bản ở [research/10](../research/10_DEMO_STRATEGY.md); các quy tắc và phần dự phòng ở đó vẫn áp dụng. Mọi bước có ví dụ request nhập sẵn trên `/docs`.

### Bản 3 phút

| Phút | Bước |
| :--- | :--- |
| 0:00 | W4: đoạn menu lộn xộn đã dán và bản xem trước AI tạo ra. Dùng kết quả đã lưu và nói rõ là đã lưu |
| 0:30 | Chuyển sang Nhà hàng Mẫu. Đoán: vé 675.000đ có đáng không? |
| 0:40 | W1: ba người, ba kết luận |
| 1:30 | W2: người dị ứng giáp xác, bấm hai ví dụ có sẵn: chưa hỏi gì → "Chưa đủ dữ liệu" và danh sách; đã hỏi 3 món → có kết luận |
| 2:15 | W5: mở nguồn của giá ghẹ, và một con số ghi "giả định" |
| 2:40 | Kết: nói rõ giới hạn |

### Bản 8 phút

| Phút | Bước | Nếu hỏng |
| :--- | :--- | :--- |
| 0:00 | Đoán | – |
| 0:30 | W4: dán một đoạn menu thật ngắn, xem bản xem trước | Kết quả đã lưu, nói rõ là đã lưu |
| 1:45 | Nói thẳng: menu thật chưa đủ dữ liệu để kết luận, nên chuyển sang **Nhà hàng Mẫu** | – |
| 2:00 | W1 | – |
| 3:15 | W2 | – |
| 4:30 | W3 | – |
| 5:15 | Ba chế độ: ăn cân bằng thì giá trị giảm bao nhiêu | Bỏ nếu thiếu giờ |
| 6:00 | W5 | – |
| 6:30 | Mở code: một request đi qua `main.py` → `schema.py` → `service/` | – |
| 7:30 | Chạy test so engine với vét cạn | Ảnh chụp kết quả |

Nạp model sẵn trước buổi demo, vì lần gọi đầu chậm.

## 6. Câu hỏi khó cần chuẩn bị thêm

Bổ sung cho [research/11](../research/11_ORAL_EXAM_PREPARATION.md).

| Câu hỏi | Ý chính của câu trả lời |
| :--- | :--- |
| Thêm một trường vào request ngay bây giờ | Sửa `schema.py`, truyền qua `main.py`, dùng ở `service/`, thêm test. Phải tập trước |
| Tham lam gần bằng quy hoạch động, sao vẫn giữ? | Cần đáp án ở mọi mức gram, cần trần nhóm, và phải biết chắc sai lệch là bao nhiêu |
| Vì sao thêm món không làm giá trần giảm? Khi nào kết luận vẫn sai? | Luôn có thể bỏ qua món mới. Vẫn sai nếu giá, khối lượng phần hoặc tỷ lệ ăn được sai |
| AI trả JSON đúng dạng nhưng sai nội dung, dòng nào chặn? | Schema không chặn được. Người dùng xác nhận mới là chốt chặn; giá trị chưa xác nhận không được dùng |
| Mở một PR: Claude viết gì, bạn sửa gì, test nào sẽ đỏ nếu tôi phá? | Mỗi PR ghi rõ ba điều này ngay từ đầu |
