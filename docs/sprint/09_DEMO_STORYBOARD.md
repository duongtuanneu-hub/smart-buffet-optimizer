# 09 — Demo Storyboard (5 phút, chỉ dùng Swagger UI)

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu lịch sử, nội dung bên dưới giữ nguyên. Dự án nay là sản phẩm cá nhân độc lập: các ràng buộc quản trị, yêu cầu phê duyệt bên ngoài, giới hạn chỉ làm Backend và deadline cũ **hết hiệu lực** (D-26 đến D-29 trong [DECISIONS](../../DECISIONS.md)). Phạm vi hiện hành: [Product Scope](../planning/12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Trạng thái: **đề xuất**, do AI soạn, chưa được chủ dự án duyệt. Chưa có ứng dụng nên chưa bước nào chạy thử trên `/docs`. Số tiền tính bằng script tạm. Khi có ứng dụng, **đọc số trên màn hình**, không đọc số trong tài liệu này.

- Dữ liệu và kết quả kỳ vọng: [data/demo_scenarios.json](data/demo_scenarios.json).
- Bản 3 phút và 8 phút đã có ở [planning/08](../planning/08_WOW_FEATURE_STRATEGY.md), mục 5. Bản 5 phút này vừa khung báo cáo tuần của đề bài. Đề bài không nêu thời lượng demo cuối kỳ.
- Tên thao tác bên dưới là mô tả, chưa phải tên endpoint.

**Thông điệp:** cùng một vé, đáng hay không tùy người ăn; hệ thống nói rõ nó chắc đến đâu.

## 1. Vì sao chọn ba người này

Vé 675.000đ (625.000đ cộng thuế 8%), sức ăn 450 g. Mỗi người chỉ khác người trước **một** điều.

| Người | Hồ sơ | Giá trị nguyên liệu tối đa: thận trọng / cơ sở / lạc quan | Kịch bản đạt | Kết luận |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Ăn được mọi món | 426.000 / 793.000 / 1.487.000 | 2/3 | Nghiêng về đáng |
| 2 | Thêm dị ứng giáp xác | 230.000 / 452.000 / 847.000 | 1/3 | Nghiêng về không đáng |
| 3 | Thêm dị ứng nhuyễn thể | 114.000 / 230.000 / 432.000 | 0/3 | Không đáng |

- **Khác thật, không do chỉnh số.** Số kịch bản đạt là 2, 1, 0. Người 2 mất tôm, ghẹ, cua. Người 3 mất thêm hàu, ốc, ngao, mực, nên cá hồi và sườn chạm trần 3 phần.
- **Không dùng người ăn ít (300 g)** như [research/10](../research/10_DEMO_STRATEGY.md): người đó cũng ra "Nghiêng về không đáng", trùng người 2. Giữ làm ví dụ dự phòng (580.000đ).
- **Người 3 là 230.000đ, không phải 227.000đ** như [planning/05](../planning/05_TECHNICAL_FEASIBILITY.md). Nhà hàng Mẫu có thêm hai món rau để chạy chế độ Balanced. Tính với 9 nguyên liệu thì vẫn ra đúng 227.000đ. Kết luận không đổi.

## 2. Kịch bản

| Mốc | Màn hình | Lời nói |
| :--- | :--- | :--- |
| **0:00–0:20** Hook | Swagger đã mở, chữ phóng to. Ví dụ "Người 1" đã chọn, chưa bấm | "Vé buffet hải sản sáu trăm bảy mươi lăm nghìn. Ai nghĩ là đáng, giơ tay ạ. Cùng vé này, em sẽ cho ba người ba câu trả lời khác nhau." |
| **0:20–0:40** Vấn đề và input | Chỉ vào request: `capacity_g`, `allergen_groups` | "Trước khi mua vé, ta thường đoán. Từ người ăn, hệ thống chỉ cần hai điều: bạn ăn được bao nhiêu, và bạn dị ứng gì. Đây là nhà hàng mẫu, số gram mỗi phần là giả định, và hải sản tính theo giá hàng sống." |
| **0:40–1:30** Một vé, ba người | Execute "Người 1". Đổi ví dụ, Execute "Người 2". Đổi ví dụ, Execute "Người 3". Mỗi lần dừng ở dòng `summary` | "Người một ăn được mọi món: nghiêng về đáng. Người hai chỉ thêm dị ứng giáp xác: nghiêng về không đáng. Người ba thêm dị ứng nhuyễn thể: không đáng. Với các món còn lại, nhà hàng mẫu trả lời là không dùng chất đó; vẫn có thể nhiễm chéo. Cùng một vé, chỉ người ăn thay đổi." |
| **1:30–1:55** Hoà vốn | Quay lại "Người 1", chỉ `break_even_weight_g` | "Người một hoà vốn ở ba trăm sáu mươi gam: ghẹ, cua, ốc hương, mỗi món ba phần. Đến đó là đủ, hệ thống không khuyên ăn thêm." |
| **1:55–2:25** Ba chế độ | Execute thao tác so sánh ba chế độ | "Ăn để đáng tiền nhất thì dư một trăm mười tám nghìn. Ăn cân bằng, có rau, thì thiếu bốn mươi nghìn. Ăn theo sở thích thì thiếu mười một nghìn. Bạn thấy rõ cái giá của từng lựa chọn." |
| **2:25–2:50** Giải thích | Chỉ dòng tôm sú trong danh sách món không chọn, rồi nguồn giá ghẹ | "Vì sao không có tôm sú? Nếu bắt buộc có ít nhất một phần, tổng giảm khoảng hai mươi bốn nghìn. Còn giá ghẹ thì có trang nguồn và ngày xem." |
| **2:50–3:20** Không đủ dữ liệu | Execute ví dụ "Người 2, nhà hàng chưa hỏi" | "Vẫn người hai, nhưng ở nhà hàng chưa ai hỏi thành phần. Hệ thống không đoán. Nó trả lời chưa đủ dữ liệu, và bảo nên hỏi món nào trước: ốc hương." |
| **3:20–4:05** AI | Execute ví dụ "Menu lộn xộn". Chỉ dòng 4 và danh sách dòng bị bỏ qua | "Đây là chữ copy từ một trang web tự tạo, lẫn quảng cáo và lỗi chính tả. AI chạy trên máy em, chỉ trả về số dòng nào là món. Tên món lấy từ dòng gốc nên AI không sửa được. Dòng này viết Ghe, luật vẫn nhận ra là ghẹ. Người dùng xác nhận rồi mới lưu." |
| **4:05–4:35** Tự nêu giới hạn | Quay lại response đánh giá vé của Người 1, cuộn tới `sensitivity`, chỉ `price_change_percent_down` | "Phần em thích nhất: hệ thống cho biết giá phải lệch bao nhiêu thì kết luận đổi. Nếu mọi giá thấp hơn mười lăm phần trăm, kết luận của người một sẽ đảo. Nó cũng chỉ nói nghiêng về đáng, vì kịch bản thận trọng chưa đạt." |
| **4:35–5:00** Kết | Dừng ở kết luận, không cuộn | "Vậy vé có đáng không? Tùy bạn là ai. Ở đây chỉ tính nguyên liệu, chưa tính phục vụ và trải nghiệm. Trước khi trả tiền, bạn biết câu trả lời, lý do, và điều cần hỏi thêm." |

**Nếu bị trễ:** ở mốc 1:55, trễ hơn 30 giây thì bỏ ba chế độ. Ở mốc 2:50 mà chưa xong phần giải thích thì bỏ nguồn giá ghẹ. Không bỏ ba người, "chưa đủ dữ liệu" và độ nhạy.

### Ghi chú khi nói

- **Độ nhạy:** ngưỡng tính được là −14,9%. Ở đúng −15%, giá trần cơ sở còn 674.000đ, thấp hơn vé khoảng 1.000đ. Chỉ nói "khoảng 15%".
- **Hỏi thêm 3 món:** nếu nhà hàng trả lời thuận lợi cho ốc hương, cá hồi, ngao thì có kết luận "Nghiêng về không đáng". Đây là kết luận về giá vé, không phải về dị ứng.
- **Dị ứng:** nói rõ nhà hàng đã trả lời điều gì ("không dùng chất đó trong món"), và **luôn** nhắc nguy cơ nhiễm chéo.
- **AI:** câu lời nói trên chỉ dùng khi I2 đạt ngưỡng. Nếu chiếu kết quả đã lưu thì phải nói "đây là kết quả đã lưu từ lần chạy trước". Hiện chưa chạy model nào; số dòng trong file JSON là nhãn gán tay.

### Ba điều kiện để kịch bản chạy được

1. **Cần hai nhà hàng mẫu.** Theo tiêu chí C6, xác nhận thành phần lưu theo nhà hàng, món và nhóm dị ứng, không theo người ăn. Một nhà hàng không thể vừa "đã xác nhận" vừa "chưa hỏi". Giải pháp rẻ: nạp thêm "Nhà hàng Mẫu 2 (chưa hỏi)" với cùng menu.
2. **Cảnh AI đang trái D-17.** D-17 nói demo nhập liệu dùng dữ liệu nhà hàng **thật**, còn đoạn chữ mẫu là tự tạo. Khi demo, thay bằng đoạn copy từ một trang thật (giữ ở máy, không commit) và sửa lời thoại, hoặc chủ dự án sửa D-17. Đoạn tự tạo chỉ nên là dự phòng.
3. **Demo không ghi dữ liệu.** Mọi bước chỉ tính hoặc xem trước, nên chạy lại bao nhiêu lần cũng ra kết quả giống nhau.

## 3. Để người xem đọc được response trong 5 giây

| Mẹo | Cách làm |
| :--- | :--- |
| Câu tóm tắt đứng đầu | Trường `summary` khai báo đầu tiên trong Response Schema. Pydantic giữ thứ tự khai báo |
| Kết luận trước, chi tiết sau | Thứ tự: `summary`, `verdict`, `ceiling`, `break_even_weight_g`, `notes`, rồi mới tới danh sách món |
| Số đã làm tròn | Câu `summary` làm tròn tới nghìn đồng. Các trường khác trả số đồng nguyên (793275, không phải 793275.0), theo 06 |
| Tên trường nói rõ đơn vị | `capacity_g`, `break_even_weight_g` |
| Response ngắn | Kết luận và ba chế độ là hai thao tác riêng. Độ nhạy nằm cuối response kết luận, theo [06](06_API_CANDIDATES_DRAFT.md) |
| Ví dụ đặt tên sẵn | `openapi_examples` của FastAPI tạo danh sách chọn "Người 1", "Người 2"… Không gõ JSON trước lớp |
| Bớt thao tác | Thử `swagger_ui_parameters` với `tryItOutEnabled` và `defaultModelsExpandDepth: -1` để bỏ một lần bấm và ẩn khối Schemas. **[Cần thử]** trên phiên bản sẽ cài |

Response mẫu (tên trường tạm):

```json
{
  "summary": "Nghiêng về đáng: nguyên liệu tối đa khoảng 793.000đ, vé 675.000đ, hoà vốn ở 360 g.",
  "verdict": "leaning_worth_it",
  "verdict_label": "Nghiêng về đáng",
  "ceiling": {"low": 426099, "base": 793275, "high": 1487391},
  "break_even_weight_g": 360,
  "notes": ["Chỉ xét giá trị nguyên liệu, nếu ăn theo Max Value", "Hải sản được tính theo giá hàng sống"]
}
```

## 4. Dự phòng

| Sự cố | Làm ngay | Chuẩn bị trước |
| :--- | :--- | :--- |
| AI chậm hoặc không chạy | Quá 15 giây (cùng ngưỡng loại model ở [02](02_LOCAL_AI_DEEP_DIVE.md)) thì chuyển sang kết quả đã lưu và **nói rõ là đã lưu**. Hoặc chạy **bộ luật**, nếu đề xuất này được duyệt | Nạp model trước giờ demo; lưu một kết quả chạy thật |
| I2 không đạt ngưỡng | Đổi câu nói thành "đây là bộ luật tách dòng, người dùng tự bỏ dòng thừa". Không dùng chữ "AI-powered" | Quyết định ở cổng G2b |
| Mất mạng, `/docs` trắng | Trang `/docs` mặc định tải JavaScript từ CDN. Dùng bản đã lưu file giao diện trong dự án; nếu chưa có thì phát mạng từ điện thoại | Làm theo [hướng dẫn của FastAPI](https://fastapi.tiangolo.com/how-to/custom-docs-ui-assets/). Thử với Wi-Fi tắt **trong cửa sổ ẩn danh**, vì cache có thể che lỗi |
| Server lỗi 500 | Chạy lại server một lần. Vẫn lỗi thì chiếu response đã lưu | Lưu response JSON và ảnh chụp cho từng bước |
| Số khác tài liệu này | Đọc theo màn hình, nói "em sẽ kiểm tra lại". Không giải thích bừa | Test tự động so với file JSON |
| Bị hỏi giữa chừng | Trả lời, rồi bấm lại bước đang dở | Mỗi bước là một request độc lập |
| Máy hoặc máy chiếu hỏng | Kể "ba người" bằng bảng ở mục 1, in một trang giấy | Bản in |

## 5. Checklist trước demo

**Ngày hôm trước**

- [ ] Chạy hết test; giá trị trong response khớp `demo_scenarios.json` sau khi làm tròn.
- [ ] Kiểm tra tay giá và nguồn của 9 nguyên liệu (hiện đều ghi `manual_check_done: false`).
- [ ] Tập nói có bấm giờ ít nhất ba lần, một lần tắt mạng.
- [ ] Lưu response, ảnh chụp và một kết quả AI chạy thật.
- [ ] Đóng băng code, không sửa thêm.

**Trước 15 phút**

- [ ] Nạp lại dữ liệu mẫu, có đủ hai nhà hàng.
- [ ] Gọi AI một lần để nạp model.
- [ ] Mở sẵn `/docs`, phóng to 150%, chạy thử "Người 1".
- [ ] Tắt thông báo, đóng tab riêng tư, cắm sạc.
- [ ] Mở sẵn VS Code ở `service/` phòng khi được yêu cầu xem code.
