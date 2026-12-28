# DESIGN

Hệ thiết kế của giao diện web. Nền tảng: Concept D (D-62), nguyên tắc Premium Minimalism (D-52). Giá trị nằm ở [styles.css](src/styles.css); file này nói vì sao và dùng khi nào.

## Ý tưởng

**Một cán cân có trục là giá vé.** Mọi thứ khác giữ yên lặng để cán cân và món ăn nổi bật. Độ nghiêng theo mức kết luận, không theo số tiền, nên hình không bao giờ nói khác chữ. Dải vàng là khoảng bất định, vẽ đúng tỷ lệ.

## Nguyên tắc

1. Mỗi màn hình trả lời một câu hỏi, và câu hỏi đó là tiêu đề.
2. Kết luận trước, lý do sau, chi tiết gập lại. Lưu ý an toàn và lưu ý về dữ liệu không được gập.
3. Chưa đủ dữ liệu thì không hiện con số nào trông như kết quả.
4. Không có loading giả. Kết quả cũ mờ đi trong lúc tính; đổi dị ứng, món không ăn hoặc thực đơn thì kết quả cũ biến mất ngay.
5. Không dùng từ "an toàn" cho món ăn, trừ khi phủ định.

## Màu

| Token | Vai trò |
| :--- | :--- |
| `page`, `raise` | Nền kem, và mặt nổi trên nền |
| `ink`, `soft` | Chữ chính, chữ phụ |
| `line`, `control` | Đường ngăn, viền của thứ bấm được |
| `act`, `on-act` | Hành động chính, xanh ngọc; ở nền tối là champagne |
| `gold`, `gold-ink` | Khoảng bất định, liên kết |
| `below` | Thấp hơn giá vé, lỗi, xóa |
| `rim`, `shade` | Vành và bóng của đĩa |

Mỗi token có giá trị cho nền sáng và nền tối. `.table-band` là dải bàn ăn xanh ngọc đậm, giống nhau ở cả hai. Component chỉ gọi tên vai trò. Màu không bao giờ là cách duy nhất để nói một điều: luôn có dấu cộng trừ và chữ đi kèm.

## Chữ

Newsreader cho tiêu đề và số lớn; Be Vietnam Pro 400 và 600 để đọc. Hai font đều có đủ dấu tiếng Việt, nằm trong repo, theo SIL OFL 1.1. Chữ nhỏ nhất 15 px. Tiêu đề từ 36 đến 60 px, giãn dòng từ 1,1 trở lên để dấu chồng không chạm nhau. Không viết hoa toàn bộ.

## Khoảng cách và bố cục

Thang 4 px của Tailwind. `.edge` giữ mọi phần thẳng một mép, rộng tối đa 1120 px. Bắt đầu từ màn 320 px; hai cột từ 1024 px. Vùng bấm cao tối thiểu 44 px.

## Trạng thái của component

| Trạng thái | Cách hiện |
| :--- | :--- |
| Focus bàn phím | Viền xanh dương 3 px, cách 3 px |
| Đang chọn | Viền đậm, chữ đậm, và `aria-checked` |
| Không bấm được | Mờ 55%, giữ nguyên chỗ |
| Đang tính lại | Mờ 60%, `aria-busy` |
| Lỗi | Khung `below`, nói chuyện gì xảy ra và làm gì tiếp, có nút Thử lại |
| Trống | Nói bước tiếp theo |

Component cơ bản ở [components/ui](src/components/ui) viết theo cách của shadcn/ui: mã nằm trong dự án, dựa trên Radix. Danh sách gập dùng thẻ `details` của trình duyệt.

## Chuyển động

Chỉ khi trả lời một thao tác: cán cân nghiêng, mục mở ra. Không có hiệu ứng khi cuộn, không có thư viện animation. Tắt hết khi người dùng chọn giảm chuyển động.

## Biểu đồ

Hiện chưa màn nào cần thư viện biểu đồ: cán cân trả lời được câu hỏi chính. Recharts (D-61) để dành cho lúc có số liệu theo chuỗi.

## Ảnh món

Chuẩn chụp: [Food Art Direction](../docs/design/FOOD_ART_DIRECTION.md).

- Ảnh chỉ gắn với món có **đúng tên** đã được duyệt. Đổi tên món thì ảnh biến mất.
- Đang dùng 10 ảnh. Đã bỏ 13 ảnh bị đánh dấu REPLACE, gồm bảy ảnh sai món, và ảnh cải thảo vì giấy phép chưa rõ phiên bản.
- Món không có ảnh hiện đĩa men ngọc trống.
- Ảnh là trang trí, `alt` để trống vì tên món nằm ngay cạnh. Ghi công ở màn "Cách tính và dữ liệu".

## Trợ năng

Mục tiêu WCAG 2.2 AA. CI chạy axe-core trên mọi màn hình ở nền sáng và tối, hai cỡ màn hình, và các hộp thoại. Máy không thay được người: chưa thử với trình đọc màn hình thật.
