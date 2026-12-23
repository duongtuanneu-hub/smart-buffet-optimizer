# 03 — AI Benchmark Protocol

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu lịch sử, nội dung bên dưới giữ nguyên. Dự án nay là sản phẩm cá nhân độc lập: các ràng buộc quản trị, yêu cầu phê duyệt bên ngoài, giới hạn chỉ làm Backend và deadline cũ **hết hiệu lực** (D-26 đến D-29 trong [DECISIONS](../../DECISIONS.md)). Phạm vi hiện hành: [Product Scope](../planning/12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

> **ĐỀ XUẤT, chưa được duyệt.** Chưa chạy model nào, nên tài liệu này không có kết quả đo của AI.
> Bối cảnh: [05_TECHNICAL_FEASIBILITY](../planning/05_TECHNICAL_FEASIBILITY.md) mục 3. Tính năng: I0, I1, I2 trong [04_USER_STORIES](../planning/04_USER_STORIES_ACCEPTANCE_CRITERIA.md).

## 1. Tóm tắt

- Có hai loại dữ liệu, dùng cho hai việc khác nhau:

| Dữ liệu | Dùng để | Không dùng để |
| :--- | :--- | :--- |
| Synthetic: 133 case trong `data/` | Chỉnh câu lệnh, bắt lỗi, thử ca bẫy | Kết luận I2 đạt hay trượt |
| Ba website thật (mục 7) | Quyết định I2 đạt hay trượt | Chỉnh câu lệnh |

- Giữ ngưỡng 90% recall và 90% precision, nhưng thêm **vùng xám 85–89%**. Lý do ở mục 5.
- Điều kiện đã cam kết vẫn giữ: gán nhãn trước khi chạy, ít nhất 100 dòng là món.

## 2. Bộ dữ liệu synthetic

| | [Development](data/ai_menu_development.json) | [Holdout](data/ai_menu_holdout.json) |
| :--- | ---: | ---: |
| Tổng case | 52 | 81 |
| Case `line` (một dòng) | 47 | 73 |
| Case `block` (đoạn đánh số dòng) | 5 | 8 |
| Dòng trong block / dòng là món | 45 / 20 | 73 / 34 |
| Dễ / vừa / khó | 16 / 21 / 15 | 18 / 34 / 29 |
| Món có ít nhất một chất "có theo tên" | 31 | 49 |
| Cặp (món, chất) "có theo tên" | 37 | 62 |

- Đủ 19 category ở cả hai tập. Quy ước gán nhãn và danh sách nhãn nằm trong `metadata` của mỗi file.
- Tài liệu cũ nói "8 nhóm món" nhưng không liệt kê tên. 15 nhóm ở đây là đề xuất mới, cần thống nhất với từ điển món trước khi code.
- Danh sách cảnh báo rỗng nghĩa là **không rõ**, không phải an toàn.

**Đã kiểm tra bằng script ngày 23/12/2026 (0 lỗi):** JSON đọc được; 133 id không trùng; đủ field; nhãn thuộc danh sách; `dish_name` là chuỗi con của dòng gốc; số dòng hợp lệ và khớp nhãn từng dòng.

**Kiểm tra trùng giữa hai tập:** bỏ dấu, chữ thường, bỏ ký hiệu, rồi so `difflib` trên 34.568 cặp dòng và tên món.

- Ngưỡng nghi ngờ: 0,80. Không có cặp nào đạt ngưỡng.
- Cao nhất là 0,769: "Món phụ" và "Món Âu", hai tiêu đề khác nghĩa.
- Không có `near_duplicate_group` nào nằm ở cả hai tập.
- `difflib` không bắt được món trùng nghĩa khác ngôn ngữ. Phần này chỉ dựa vào nhóm do AI gán.
- Hai tập vẫn có **kiểu bẫy** giống nhau (nấm bào ngư / nấm đùi gà, chả cua chay / tôm chay). Điểm holdout vì vậy có thể hơi lạc quan.

**Review nhãn độc lập (AI khác gán lại, 23/12/2026):** đồng thuận 119/120 về "có phải món", 118/118 dòng trong block, 81/89 nhóm món, 83/89 mức "có theo tên", nhưng chỉ 50/89 mức "có thể". Đã sửa 22 case, chủ yếu thêm cảnh báo dị ứng (bản 0.2.0). Hai bên đều là AI, nên đây là mức nhất quán, không phải độ chính xác. Nhãn "có thể" chỉ dùng tham khảo.

**Chưa kiểm tra:** chưa có người xem nhãn. Nên xem trước các case `hard` và nhãn dị ứng.

## 3. Định nghĩa chỉ số

### Tìm dòng món (I2)

**Đơn vị đếm là dòng.** Một dòng có ba món vẫn đếm là một. Một món nằm trên hai dòng đếm là hai.

| Ký hiệu | Nghĩa |
| :--- | :--- |
| TP | Nhãn là món, AI chọn |
| FP | Nhãn không phải món, AI vẫn chọn. Số dòng không tồn tại cũng tính là FP |
| FN | Nhãn là món, AI bỏ sót |
| TN | Nhãn không phải món, AI không chọn |

- **Precision** = TP / (TP + FP): trong các dòng AI chọn, bao nhiêu đúng là món.
- **Recall** = TP / (TP + FN): trong các món thật, AI tìm được bao nhiêu.
- **F1** = 2 × P × R / (P + R).
- **Micro**: cộng TP, FP, FN của mọi trang rồi mới chia. Dùng để so ngưỡng.
- **Theo trang**: tính riêng từng trang. Bắt buộc báo cáo, vì điểm chung có thể che một trang hỏng.
- Mẫu số bằng 0 thì ghi "không áp dụng", không ghi 0% hay 100%. Ví dụ HOLD-B08 không có món nào: chỉ báo số FP.
- Số dòng trả lặp chỉ tính một lần, và ghi thêm một lỗi định dạng.
- Block được chia lô khoảng 30 dòng. Số dòng phải duy nhất trong cả trang.

### Hallucination

| Trường hợp | Tử số | Mẫu số |
| :--- | :--- | :--- |
| AI trả số dòng (I2) | Số dòng không có trong lô đã gửi | Tổng số dòng AI trả |
| AI trả nhãn (I1) | Nhãn ngoài danh sách đóng | Tổng số nhãn AI trả |
| AI trả tên món (chỉ để so sánh) | Tên không là chuỗi con của input, sau khi chuẩn hóa NFC | Tổng số tên AI trả |

- Chọn nhầm một dòng có thật là FP, không phải hallucination.
- "Sửa" tên ("Ghe" thành "Ghẹ") được tính là hallucination ở dòng thứ ba, vì nó làm lệch bước đối chiếu.
- Báo số **trước** khi code lọc. Sau khi lọc, số dòng sai phải là 0.

### Dị ứng

- **Recall cảnh báo** = số cặp (món, chất) "có theo tên" được cảnh báo / tổng số cặp đó. AI trả "có" hay "có thể" đều tính là đã cảnh báo.
- Báo riêng ba số: theo cặp, theo món (đủ mọi chất), và riêng giáp xác.
- Cặp "có thể" chỉ báo cáo tham khảo, vì nhãn do AI suy luận.
- Đo hai lần: riêng AI, và cả hệ thống (từ điển cộng AI). Số của cả hệ thống mới là số quan trọng.
- Mọi đầu ra có ý "an toàn" hoặc gỡ cảnh báo của từ điển là **lỗi nghiêm trọng**, đếm riêng, mục tiêu 0.
- Bỏ sót 0/30 vẫn cho phép tỷ lệ bỏ sót thật tới 11,4% (Wilson 95%). Không được viết "phát hiện 100%".

### Nhóm món (I1)

- Đếm ba loại: đúng nhóm, "không rõ", sai nhóm. Ngưỡng 28/40, tối đa 6/40 và bỏ sót cảnh báo 0/30 đều là điều kiện đạt, giữ như tài liệu 05.
- [Research 03](../research/03_AI_FEASIBILITY.md) mục 8 có bộ ngưỡng cũ hơn (85%). Tài liệu này theo bản planning, là bản mới hơn.

### JSON lỗi

- Lỗi là: không đọc được JSON, thiếu trường, sai kiểu, hoặc bị cắt giữa chừng.
- Báo hai số: lỗi ở lần đầu, và lỗi sau một lần thử lại. Mẫu số là số lô.
- Lô vẫn lỗi sau khi thử lại: mọi dòng món trong lô tính là FN. Không được bỏ lô khỏi bảng điểm.

### Thời gian

- Đo từ lúc gửi đến lúc có kết quả đã kiểm tra, bằng `time.perf_counter()`.
- **Cold**: gọi lần đầu sau `ollama stop <model>`. Đo 5 lần, báo trung vị và lớn nhất.
- **Warm**: model đã nạp. Bỏ lần gọi đầu, đo ít nhất 20 lô, báo trung vị và p95.
- p95 = xếp tăng dần, lấy vị trí `ceil(0,95 × n)`. Với n = 20 là số thứ 19. Dưới 20 lần thì chỉ báo lớn nhất.
- Ghi điều kiện: cắm sạc, đóng ứng dụng nặng, model, bản lượng tử hóa, `num_ctx`, nhiệt độ 0, seed.

### Bộ nhớ trên macOS

1. Đóng ứng dụng nặng. Ghi `sysctl vm.swapusage` và `memory_pressure` trước khi chạy.
2. Chạy một lô, rồi `ollama ps` để lấy dung lượng model và tỷ lệ GPU/CPU.
3. Trong lúc chạy, ghi "Memory Used", "Swap Used" và màu của "Memory Pressure" trong Activity Monitor.
4. Chạy lại bước 1 sau cùng. Báo mức tăng swap.

Không chỉ dùng cột RSS của `ps`: phần bộ nhớ GPU dùng chung có thể không được tính đủ [Giả định, cần đo].

## 4. Ví dụ tính tay

**Số giả để minh họa cách tính, không phải kết quả model.** Lấy DEV-B02: 10 dòng, dòng món là 2, 4, 6, 9. Giả sử AI trả `[2, 3, 4, 9, 12]`.

| Bước | Kết quả |
| :--- | :--- |
| TP | 2, 4, 9 → 3 |
| FP | 3 (dòng giá) và 12 (không tồn tại) → 2 |
| FN | 6 → 1 |
| Precision | 3 / 5 = 60% |
| Recall | 3 / 4 = 75% |
| F1 | 2 × 0,60 × 0,75 / 1,35 = 66,7% |
| Hallucination | 1 / 5 = 20% |
| Cách tách mỗi dòng một món | Precision 4/10 = 40%, recall 100% |

**Khoảng tin cậy Wilson 95%** cho biết hiệu năng thật có thể nằm ở đâu khi mẫu nhỏ:

`(p + z²/2n ± z × √(p(1−p)/n + z²/4n²)) / (1 + z²/n)`, với z = 1,96.

| Kết quả đo | Tỷ lệ | Wilson 95% |
| :--- | ---: | :--- |
| 3/4 | 75% | 30,1 – 95,4% |
| 85/100 | 85% | 76,7 – 90,7% |
| 90/100 | 90% | 82,6 – 94,5% |
| 95/100 | 95% | 88,8 – 97,8% |
| 96/100 | 96% | 90,2 – 98,4% |

Đo được 90/100 chưa chứng minh model đạt 90%. Muốn cận dưới vượt 90% phải đạt từ 96/100.

## 5. Kiểm tra lại ngưỡng 90% / 90%

### Xác suất với n = 100 (nhị thức, tính bằng script)

| Hiệu năng thật | Đo ≥ 90 | Đo 85–89 | Đo < 85 | Cả hai chỉ số ≥ 90 * |
| ---: | ---: | ---: | ---: | ---: |
| 85% | 9,9% | 46,9% | 43,2% | 1,0% |
| 90% | 58,3% | 37,7% | 4,0% | 34,0% |
| 93% | 90,9% | 8,9% | 0,2% | 82,7% |
| 95% | 98,9% | 1,1% | 0,0% | 97,7% |

\* Giả định hai chỉ số độc lập, cùng hiệu năng thật và cùng n = 100. Thực tế mẫu số của precision là số dòng AI chọn.

- **Đậu oan:** model thật 85% vẫn qua một chỉ số khoảng 1 trên 10 lần.
- **Trượt oan:** model thật đúng 90% trượt một chỉ số khoảng 4 trên 10 lần (41,7%). Model thật 93% trượt khoảng 9%.
- Vì vậy ngưỡng 90% chỉ phân biệt tốt khi model thật từ khoảng 93% trở lên, hoặc từ 85% trở xuống.

### Cỡ mẫu

| Mục tiêu | Số dòng cần |
| :--- | ---: |
| Phân biệt 85% với 95% (sai lầm tối đa 5%, phát hiện 80%) | 59 |
| Phân biệt 85% với 93% | 102 |
| Phân biệt 85% với 90% | 281 |
| Sai số khoảng ±5 điểm quanh 90% | 140 |
| Sai số khoảng ±3 điểm quanh 90% | khoảng 385 |

100 dòng là hợp lý cho quyết định đi tiếp hay dừng, nhưng không đủ để công bố độ chính xác.

**Lưu ý lớn nhất:** các dòng cùng một trang giống nhau, nên không độc lập. Nếu tương quan trong trang là 0,05 [Giả định], 100 dòng từ ba trang chỉ tương đương khoảng 38 dòng độc lập. Bảng trên vì vậy là trường hợp lạc quan. Thêm trang có ích hơn thêm dòng.

### Quy tắc quyết định (đề xuất)

Xét từ trên xuống, dừng ở mức đầu tiên khớp:

| Mức | Điều kiện | Hành động |
| :--- | :--- | :--- |
| **Không cần AI cho I2** | Bộ luật sai dưới 10 dòng trên cả ba trang | Dùng bộ luật, bỏ chữ "AI-powered", hỏi chủ dự án (D-12). Mặc định không chuyển sang I1 vì chưa có giờ |
| **Trượt** | Recall hoặc precision micro < 85%, **hoặc** không hơn hai mốc ở mục 6 | Dùng bộ luật, bỏ chữ "AI-powered", hỏi chủ dự án (D-12). Mặc định không chuyển sang I1 |
| **Vùng xám** | Có chỉ số từ 85% đến dưới 90%, **hoặc** một trang có recall < 80% | Chấm thêm **một** trang dự phòng đã gán nhãn sẵn, rồi cộng cả bốn trang |
| **Đạt** | Cả hai chỉ số ≥ 90%, và mọi trang có recall ≥ 80% | Giữ AI |

- Sau trang dự phòng chỉ còn hai kết quả: đạt nếu cả hai chỉ số micro ≥ 90%, hơn hai mốc ở mục 6 và không trang nào có recall < 80%; còn lại là trượt.
- Với một chỉ số và trang dự phòng có 50 dòng món, tỷ lệ qua của model thật 85% tăng từ 9,9% lên 11,2%. Với model thật 93%, tăng từ 90,9% lên 95,9%. Vùng xám giảm trượt oan nhiều hơn tăng đậu oan. (Tính cho trường hợp vào vùng xám do điểm chung.)
- Khuyến nghị: **giữ 90/90**. Nâng lên 93 thì model thật 93% trượt khoảng 40% số lần. Hạ xuống 85 thì model thật 85% qua khoảng 57% số lần.
- Quy tắc phải được duyệt **trước** khi chạy, không sửa sau khi thấy số.

## 6. Hai mốc so sánh

| Tên | Là gì | Vai trò |
| :--- | :--- | :--- |
| **Mỗi dòng** | Mỗi dòng không trống là một món | Mốc thấp nhất. Recall luôn 100%, precision bằng tỷ lệ dòng món |
| **Bộ luật** | Chấm điểm từ khóa, độ dài, số điện thoại… như [02](02_LOCAL_AI_DEEP_DIVE.md), mục 6 | **Mốc chính**, vì nó sẽ chạy khi không có AI |

- Trên block synthetic, precision của cách "mỗi dòng" là 20/45 = 44,4% (dev) và 34/73 = 46,6% (holdout). Trang thật sẽ khác.
- So bằng việc người dùng phải làm: **số dòng phải sửa = FP + FN**.
- **AI hơn hai mốc** khi: precision cao hơn cách "mỗi dòng", **và** số dòng phải sửa ít hơn bộ luật ít nhất 30%, tính trên tổng ba trang. 30% là lựa chọn thiết kế.

**Chốt trước khi chạy holdout**

1. **Dòng "không chắc" của bộ luật:** thử cả hai cách (coi là món, coi là không phải món) trên development, chọn cách ít dòng sai hơn rồi đóng băng. Kết quả thử trước đây trên block development: 2 dòng sai so với 8, nên lựa chọn này ảnh hưởng lớn tới mốc 30%.
2. **Hệ thống được chấm:** chỉ AI, hoặc lai (luật trước, AI xử lý dòng không chắc). Chọn **một** cấu hình trên development; chỉ cấu hình đó chạy holdout.
3. Bộ luật, câu lệnh và model được đóng băng cùng lúc.

Bộ luật sai dưới 10 dòng thì mức 30% chỉ là hai, ba dòng, không đủ để kết luận AI tốt hơn. Vì vậy có mức đầu tiên trong bảng ở mục 5.

**Không đo:** khu vực của món. planning/05 có nhắc AI trả khu vực, nhưng 02 đề xuất để code tự gán theo tiêu đề gần nhất.

### Nhóm món và trần nhóm của engine

Engine giới hạn 250 g cho mỗi nhóm. Nếu dùng thẳng 15 nhóm ở đây, thịt bị tách thành bốn nhóm và trần thịt tăng từ 250 g lên 1.000 g. Đề xuất: giữ 15 nhóm để hiển thị, thêm trường riêng `cap_group` cho engine.

| `food_group` | `cap_group` |
| :--- | :--- |
| `giap_xac`, `nhuyen_the`, `ca` | Giữ nguyên |
| `thit_bo`, `thit_heo`, `gia_cam`, `thit_khac` | Thịt |
| `rau_cu_nam` | Rau |
| `hai_san_khac` | Cần quyết định; gợi ý: Cá |
| `dau_trung`, `tinh_bot`, `trang_mieng`, `do_uong`, `mon_phuc_hop`, `khong_ro` | Cần quyết định; gợi ý: một nhóm "Khác" có trần chung, đồ uống không đưa vào tối ưu |

Lọc dị ứng phải dựa vào cảnh báo dị ứng, **không** dựa vào nhóm: cháo tôm hùm thuộc `tinh_bot` nhưng vẫn có giáp xác.

## 7. Protocol cho BA WEBSITE THẬT

**Không được thay bằng dữ liệu synthetic.** Nếu thiếu trang, ghi "chưa đủ dữ liệu", không kết luận.

### Chọn trang

1. Cần 5 trang từ 5 nhà hàng: 1 trang chỉnh câu lệnh, 3 trang chấm, 1 trang dự phòng.
2. Trang công khai, có menu dạng chữ. Đọc `robots.txt` và điều khoản trước; không cho phép thì đổi trang.
3. Chọn theo cấu trúc, không theo việc AI có làm tốt hay không. Ba trang chấm nên khác kiểu: danh sách sạch, có giá xen kẽ, nhiều quảng cáo.
4. Không dùng Cửu Vân Long để chấm, vì từ điển được viết từ menu này. Dùng nó làm trang chỉnh câu lệnh.
5. Ghi URL và lý do chọn trước khi chạy. Không đổi trang sau khi thấy điểm.
6. **Rủi ro thiếu trang:** Phase 1B chỉ tìm được 3 trong 15 trang có đủ tên món dạng chữ. Được dùng menu của nhà hàng **không phải buffet**. Các ứng viên đã tìm được nằm ở bảng dưới; chốt trong tuần 1.
7. Đến cổng G2b mà chưa đủ ba trang chấm thì coi là **chưa đạt**: dùng bộ luật, không dùng chữ "AI-powered".
8. Nếu cần tiết kiệm giờ: bỏ trang dự phòng và coi vùng xám là trượt.

### Trang ứng viên (tìm ngày 2026-12-23)

Số món là **ước lượng** qua công cụ đọc web, có thể lệch. Cần mở trình duyệt đếm lại và bấm mở hết danh sách. Cả bốn trang đều được `robots.txt` cho phép đọc.

| Vai trò đề xuất | Trang | Số món | Kiểu | Điều khoản |
| :--- | :--- | :--- | :--- | :--- |
| Chấm 1 | [Quán Nhậu Tự Do](https://quannhautudo.com/thuc-don.htm) | ~139 | Sạch, giá cùng dòng với tên | Không thấy |
| Chấm 2 | [Cơm Niêu Yến](https://comnieuyen.com/) | ~78 | Lẫn giới thiệu, form đặt bàn; giá ở dòng dưới | Không thấy |
| Chấm 3 | [Cơm Niêu Phố Cổ](https://comnieuphoco.com/thuc-don/) | ~156 | Danh sách dài theo nhóm, có giá | Không thấy |
| Dự phòng, khó hơn | [Shino Sushi](https://shinosushi.com/menu/) | ~265 | Song ngữ, nhiều quảng cáo, món lặp | Có: sao chép phải được chấp thuận. Chủ dự án đọc trước khi dùng |

- **Hạn chế:** ba trang chấm không có trang nào thật sự nhiều quảng cáo, nên kết quả có thể lạc quan hơn thực tế. Để bù, lấy cả phần đầu và chân trang khi copy.
- "Không thấy điều khoản" không phải là được cấp phép. Chỉ dùng ở máy để chấm, không đưa nội dung lên repo.
- Đã loại vì điều khoản cấm công cụ thu thập và hạn chế sao chép: Cơm Niêu Chú Chen, Cơm Niêu Như Ngọc.

### Copy và gán nhãn

1. Mở trang bằng trình duyệt, bôi đen từ đầu menu đến chân trang, copy và dán vào file `.txt`. Không dọn tay.
2. Lấy một đoạn liên tục 50–80 dòng không trống. Bắt đầu từ dòng đầu tiên của vùng copy.
3. Ba trang chấm phải có tổng ít nhất 100 dòng là món. Thiếu thì lấy đoạn dài hơn ở cả ba trang, trước khi chạy.
4. Bỏ dòng trống, đánh số bằng code. Không sửa nội dung.
5. Gán "món / không phải món" theo quy ước trong `metadata`. Người gán là chủ dự án, không xem đầu ra AI.
6. Dòng khó quyết định: ghi lý do, chọn một nhãn và giữ nguyên.
7. Hôm sau gán lại 30 dòng ngẫu nhiên mà không nhìn nhãn cũ. Khác trên 3 dòng thì làm rõ quy ước và gán lại tất cả.
8. Lưu mã băm trước khi chạy: `shasum -a 256 <file nhãn>`. Nó chứng minh nhãn không bị sửa sau đó.

### Lưu trữ

- Để nội dung web và nhãn trong một thư mục local ngoài repo. Không commit, không chụp cả trang vào báo cáo.
- Chỉ commit: tên nhà hàng, URL, ngày, số dòng, mã băm và bảng điểm.
- Xóa số điện thoại hoặc tên người trong đoạn copy trước khi gán nhãn. Ghi số dòng đã che.

### Chỉ chạy holdout một lần

1. Đóng băng: model, câu lệnh, tham số, code tính điểm, ngưỡng. Ghi phiên bản.
2. Chạy thử toàn bộ quy trình trên development trước, để lỗi kỹ thuật lộ ra ở đó.
3. Chạy holdout **một lần** và lưu đầu ra thô. Lần thử lại JSON có trong thiết kế không tính là lần chạy mới.
4. Chỉ được chạy lại nếu quy trình hỏng **trước khi** có điểm, ví dụ mất điện. Ghi lại sự cố.
5. Sau khi xem holdout mà sửa câu lệnh thì holdout đó thành development. Muốn chấm lại phải có trang mới.
6. Không đưa holdout, nhãn hoặc phần `explanation` vào câu lệnh hay ví dụ mẫu.
7. So nhiều model: chọn model trên development, chỉ một model được chạy holdout.
8. Công bố kết quả cả khi trượt (US I0-AC4).

Holdout synthetic cũng theo quy tắc này, nhưng nó đã nằm trong repo nên chỉ "ẩn" theo kỷ luật.

## 8. Biểu mẫu kết quả (để trống, chưa chạy)

**Cấu hình**

| Mục | Giá trị |
| :--- | :--- |
| Ngày chạy / người chạy | |
| Model, bản lượng tử hóa, phiên bản Ollama | |
| Phiên bản câu lệnh / `num_ctx` / nhiệt độ / seed | |
| Mã băm file nhãn | |

**I2 trên website thật**

| Trang | URL, ngày | Dòng | Dòng món | TP | FP | FN | P | R | F1 | Số dòng sai | P "mỗi dòng" | Dòng phải sửa: AI / bộ luật / mỗi dòng |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| 1 | | | | | | | | | | | | |
| 2 | | | | | | | | | | | | |
| 3 | | | | | | | | | | | | |
| Micro | | | | | | | | | | | | |
| Dự phòng (nếu dùng) | | | | | | | | | | | | |

**Chỉ số khác**

| Chỉ số | Kết quả | Wilson 95% |
| :--- | :--- | :--- |
| JSON lỗi lần đầu / sau thử lại | | |
| Dị ứng "có theo tên": theo cặp / theo món / giáp xác | | |
| Số đầu ra có ý "an toàn" hoặc gỡ cảnh báo | | Không áp dụng |
| Cold: trung vị / lớn nhất | | Không áp dụng |
| Warm: trung vị / p95 | | Không áp dụng |
| Dung lượng model / tăng swap | | Không áp dụng |
| **Kết luận: đạt / vùng xám / trượt** | | |

## 9. Cần chủ dự án quyết định

1. Có duyệt quy tắc quyết định không? So với planning/05, phần mới là: vùng xám và trang dự phòng, mốc bộ luật, mức giảm 30%, mức 10 dòng, và phương án khi trượt là bộ luật thay vì tách mỗi dòng.
2. Có duyệt 15 nhóm món, cách ánh xạ sang `cap_group` và quy ước gán nhãn không, nhất là combo và món tặng kèm?
3. Ai xem lại nhãn synthetic? Đề xuất tối thiểu: 44 case `hard` và mọi nhãn dị ứng "có theo tên".

Chưa đo: tốc độ, bộ nhớ, chất lượng của mọi model. Lệnh `ollama` trong tài liệu chưa được chạy thử trên máy này.
