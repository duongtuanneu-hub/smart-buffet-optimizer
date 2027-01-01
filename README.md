# Smart Buffet Optimizer

**Vé buffet này có đáng với bạn không, trước khi mua?**

Nhập thực đơn và giá vé, cho biết bạn ăn được bao nhiêu, dị ứng gì, thích món nào. Ứng dụng trả lời vé có đáng không, chắc đến đâu, nên ăn gì, và câu nào nên hỏi nhà hàng trước.

![Trang chủ: kéo sức ăn để xem vé mẫu nghiêng về đáng hay không đáng](docs/images/home.png)

> Đang phát triển, chỉ chạy trên máy cá nhân. Giá mẫu và tham số của bộ tính còn tạm: **đừng dùng dữ liệu mẫu để quyết định mua vé thật**. Xem [Giới hạn](#giới-hạn).

## Làm được gì

- **Kết luận cho riêng bạn:** giá trị phần bạn thực sự ăn được, so với giá phải trả, kèm khoảng bất định.
- **Ba cách ăn:** Cân bằng, Giá trị cao nhất, Theo sở thích. Mỗi cách có thực đơn và kết luận riêng.
- **Dị ứng:** món có chất bạn khai, hoặc chưa hỏi rõ nhà hàng, đều bị loại. Ứng dụng không khẳng định món nào an toàn.
- **Câu nên hỏi nhà hàng:** xếp theo mức ảnh hưởng tới kết luận, tính lại sau mỗi câu trả lời.
- **Thử thay đổi và so sánh:** đổi sức ăn, giá vé; so hai hạng vé với cùng một người.
- **Thực đơn của bạn:** nhập tay hoặc từ file CSV, xem trước khi lưu, tự quyết định khi trùng món.

Chưa làm: đọc thực đơn từ văn bản hay website, AI phân loại món.

| Trên điện thoại | So sánh hai vé, nền tối |
| :---: | :---: |
| <img src="docs/images/home-mobile.png" alt="Trang chủ trên điện thoại" width="240"> | <img src="docs/images/compare-dark.png" alt="Màn so sánh hai vé, nền tối" width="480"> |

## Chạy trên Mac

Cần Git và [Python 3.11 trở lên](https://www.python.org/downloads/). Không cần cài Node.

```bash
git clone https://github.com/duongtuanneu-hub/smart-buffet-optimizer.git && cd smart-buffet-optimizer && ./start.command
```

Lệnh này cài thư viện vào thư mục dự án, build giao diện, chạy ứng dụng và mở http://127.0.0.1:8000. Lần sau chỉ cần `./start.command`. Chạy từng phần, biến môi trường và dòng lệnh: [backend_core/README.md](backend_core/README.md), [frontend/README.md](frontend/README.md).

## Kiến trúc

Bản hiện tại chạy trực tiếp trên máy cá nhân như sơ đồ dưới đây. [Thiết kế hệ thống](docs/system-design-smart-buffet-optimizer.md) mô tả cách chuyển từng module và các dịch vụ dự kiến. Chạy ứng dụng hiện tại không cần Redis hay worker AI. [Gateway Nginx](gateway/README.md) là tùy chọn.

```mermaid
flowchart LR
  subgraph browser[Trình duyệt]
    ui[React, TypeScript<br/>hồ sơ chỉ nằm trong bộ nhớ]
  end
  subgraph server[Một tiến trình Python ở 127.0.0.1]
    api[FastAPI<br/>kiểm tra dữ liệu và nguồn gọi]
    app[application<br/>hỏi ý kiến, thử thay đổi, sửa thực đơn]
    engine[engine<br/>lọc dị ứng, tối ưu, kết luận]
    db[(SQLite<br/>nhà hàng, vé, món)]
  end
  ui -- "/api/v1, JSON" --> api --> app
  app --> engine
  app --> db
```

Quy tắc, tối ưu và kết luận đều ở Python; giao diện chỉ hiển thị. Kiểu dữ liệu của giao diện sinh từ OpenAPI, CI báo lỗi khi hai bên lệch nhau. Hồ sơ người ăn không được lưu và không vào log.

## Chính xác đến đâu

Không có một con số chung. Tóm tắt từ [báo cáo accuracy](docs/accuracy/ACCURACY_REPORT.md):

| Câu hỏi | Trạng thái |
| :--- | :--- |
| Tính đúng quy tắc | Khớp bộ giải vét cạn độc lập trên mọi ca đã thử |
| Giá nguyên liệu mẫu | Lệch khoảng 21% so với các nơi bán khác, nghiêng về cao; mẫu còn nhỏ (13 món, 8 nơi bán) |
| Nguy cơ khuyên nhầm | Có. Ứng dụng "nghiêng về đáng" ở 2 trong 18 tình huống mô phỏng; khi thay bằng giá quan sát ở nơi bán khác, [giá trị ước tính của cả hai xuống dưới giá vé](docs/accuracy/PRICE_V2_REPORT.md#app-có-thể-khuyên-nhầm-đáng-tiền-không). Chưa đo bữa ăn thực tế nào |
| Khối lượng một phần | Giả định, chưa có nguồn |
| Lời khuyên ngoài đời | Chưa đo được |

## Giới hạn

- Chưa có tài khoản, nên không được mở ra mạng LAN hay internet.
- Chỉ so giá trị nguyên liệu tham chiếu với giá vé, không tính công chế biến, phục vụ hay trải nghiệm.
- Phần mềm không biết câu trả lời của nhà hàng có đúng không, và không đánh giá được nhiễm chéo.
- Chưa thử trên Windows, Safari, Firefox hay với trình đọc màn hình thật.
- Mới có ảnh cho 10 trong 28 món mẫu; món khác hiện đĩa trống.

## Tài liệu

| Tài liệu | Nội dung |
| :--- | :--- |
| [API](docs/03_ARCHITECTURE_AND_API_PROPOSAL.md) | 14 endpoint, ý nghĩa, mã lỗi. Bản đầy đủ ở `/docs` khi ứng dụng chạy |
| [Kiểm thử và benchmark](docs/TESTING.md) | Cách chạy từng loại test |
| [Accuracy và nguồn dữ liệu](docs/accuracy/README.md) | Kết quả đo, dữ liệu giá, cách đo thực địa |
| [Design system](frontend/DESIGN.md) | Màu, chữ, trạng thái, ảnh món |
| [Tầm nhìn](docs/01_PROJECT_VISION.md), [Yêu cầu](docs/00_PRODUCT_REQUIREMENTS.md) | Sản phẩm giải quyết việc gì |
| [Quá trình phát triển](docs/process/README.md) | Quyết định, tiến độ, nghiên cứu, quy tắc cho AI agent |

## License

Repository này công khai để xem. **Chưa có license**: ngoài những quyền mà điều khoản của GitHub dành cho người dùng GitHub, chủ dự án chưa cấp quyền sao chép, sửa đổi hay phân phối lại source code và nội dung.

Ảnh món ăn và font giữ license riêng: [ghi công ảnh](frontend/src/data/food-images.json), font theo SIL OFL 1.1. Tên nhà hàng, thương hiệu và giá tham khảo thuộc về chủ sở hữu tương ứng, chỉ dùng cho nghiên cứu. Dự án không liên kết với các đơn vị đó.
