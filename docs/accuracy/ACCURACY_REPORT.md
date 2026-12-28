# Sản phẩm chính xác đến đâu

Đo ngày 2026-12-28 trên engine 0.2.0. Tham số còn tạm (D-60). Năm câu hỏi khác nhau, năm câu trả lời; **không có một con số "độ chính xác" chung**.

| Câu hỏi | Trả lời |
| :--- | :--- |
| 1. Thuật toán tính đúng không? | Đúng trong phạm vi đã kiểm: 0 thực đơn kém tối ưu trong 4.518 (1.506 tình huống, mỗi tình huống ba cách ăn) |
| 2. Kết luận có theo đúng quy tắc không? | Có: 56.224 trên 56.224, gồm 18.665 ca cách ngưỡng không quá 1đ. Các ca lấy từ 1.000 thực đơn nên không độc lập với nhau |
| 3. Lọc dị ứng có để lọt món cấm không? | Không: 0 trong 123.750 lượt phải loại, trên thực đơn 3 món và 2 dị nguyên. Riêng bộ lọc được thử đủ 14 dị nguyên |
| 4. Giá đầu vào có sát thị trường không? | Chưa sát: sai lệch có trọng số (WAPE) khoảng 21%, nghiêng về **cao hơn khoảng 17%**. Mẫu nhỏ, xem khoảng tin cậy bên dưới |
| 5. Lời khuyên có đúng ngoài đời không? | **NOT MEASURABLE.** Chưa có dữ liệu thật để so |

Phần 1 đến 3 nói engine làm đúng quy tắc đã viết. Chúng không nói quy tắc đó hợp với đời thật.

## Cách đo

- Đáp án của phần 1 đến 3 do một bộ giải viết riêng tạo ra bằng vét cạn. Nó không dùng bộ giải của engine và khớp 19 đáp án tính tay có từ trước. Nó **dùng chung** kiểu dữ liệu và file tham số với engine, nên không phát hiện được tham số sai, ví dụ trần nhóm 250 g.
- Giá ở phần 4 chia thành hai tập không chung nơi bán: 70 dòng để hiệu chỉnh, 58 dòng để kiểm. Trong 58 dòng, 31 dòng được dùng: 16 dòng bị loại vì ghi chú, 11 dòng không có món tương ứng để so. **19 dòng của hai nơi bán có điều khoản hạn chế sao chép đã được gỡ** theo quyết định của PO ngày 2026-12-28. Trước khi gỡ, kết quả là WAPE 23,5% và lệch +19,0% trên 10 nơi bán. Con số thấp đi là do mẫu nhỏ hơn, không phải do giá tốt hơn. Chưa có gì được hiệu chỉnh từ dữ liệu này, và 8 món hải sản của bộ mẫu lấy giá từ một cửa hàng, nên thực chất đây là phép so bộ mẫu với các nơi bán khác. Lấy trung vị theo từng nơi bán trước, rồi mới giữa các nơi.
- Phép đo có thể trượt: cố ý làm hỏng trần nhóm, quy tắc Cân bằng, điểm hòa vốn, ngưỡng kết luận và bộ lọc dị ứng thì benchmark đều phát hiện.

Số ở bảng trên là của lần chạy đầy đủ (`--thorough --seed 7`, 193 giây). Bản ngắn 27 giây chạy trong CI. Cách chạy ở [README](README.md).

## Giá đầu vào

| Nhóm | Sai số trung bình (đ/kg) | WAPE | Lệch | Số món | Nơi bán |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Tất cả | 84.950 | 21,1% | +16,6% | 13 | 8 |
| Giáp xác | 48.667 | 7,6% | +7,6% | 3 | 3 |
| Mực, ốc, sò | 100.500 | 25,5% | +15,3% | 3 | 5 |
| Cá | NOT MEASURABLE | | | 2 | 2 |
| Thịt | 16.504 | 8,7% | −3,3% | 5 | 4 |

- **Giá mẫu cao làm app nghiêng về phía "đáng tiền"**, là phía bất lợi cho người mua vé. Hạ mọi giá 20% thì kết luận đổi ở 6 trên 18 tình huống mẫu. Phân tích rủi ro khuyên nhầm: [báo cáo V2](PRICE_V2_REPORT.md).
- **Con số này còn lung lay.** Lấy mẫu lại theo món cho khoảng 95% là WAPE 10 đến 35%, độ lệch +3% đến +32%. Bỏ riêng cá hồi thì còn 14,4% và +9%.
- **Kết quả phụ thuộc cách loại dòng:**

| Cách tính | WAPE | Lệch |
| :--- | ---: | ---: |
| Như trên | 21,1% | +16,6% |
| Tính cả các dòng `KHÔNG TÍNH` | 24,2% | +19,7% |
| Bỏ thêm mọi dòng có đơn vị do suy luận hoặc quy đổi | 24,0% | +21,4% |

  Cách loại dòng chưa nhất quán: giá không ghi đơn vị thường bị loại, nhưng vài dòng của Hoàng Gia thì giữ vì suy được đơn vị; PH017 và PH066 cùng mơ hồ như nhau mà chỉ PH017 bị loại. Cả hai cách loại chặt hơn và lỏng hơn đều cho kết quả xấu hơn con số đang báo.
- Lệch nhiều nhất: cá hồi +58%, mực +33%, cá ngừ +29%, ốc hương +25%, sườn heo −19%. Một phần do khác cỡ và quy cách.
- Khoảng hệ số giá 0,65 đến 1,5 chứa 23 trên 27 cặp món và nơi bán. Mẫu này quá nhỏ để coi đó là tỷ lệ thật.
- Chưa kiểm được: rau, dim sum, tráng miệng, giá hàng hấp sẵn. Cá hồi, cá ngừ, ngao, ức gà và cánh gà chỉ có một nơi bán.
- Tỷ lệ ăn được: NOT MEASURABLE, mới có một quan sát dùng được.
- 13 món, 8 nơi bán là mẫu nhỏ, chủ yếu cửa hàng online ở Hà Nội và TP.HCM, và là giá bán lẻ. Không suy ra giá nhập của nhà hàng.

## Giới hạn đã biết của kết luận

- Kết luận dứt khoát được thử với việc xác minh từng món một (D-59). Xác minh nhiều món cùng lúc vẫn có thể làm nó đổi: 6 trên 197 ca ở seed 20, 0 trên 1.668 ở seed 7.
- Khi cách tính thận trọng cho kết quả cao hơn cách tính cơ sở, engine nới khoảng để luôn chứa giá trị cơ sở. Quy tắc này chỉ nằm trong mã. Bộ giải đối chiếu chép lại nó, và chép cả cách thử hai nhóm "chưa hỏi" và "không rõ" riêng nhau. Phần 2 không phán xét được hai quy tắc này đúng hay sai.
- Câu trả lời của nhà hàng có thật không, và nguy cơ nhiễm chéo: phần mềm không kiểm được.

## Ưu tiên cải thiện

Xếp theo mức làm đổi kết luận khi số đó lệch 10 đến 30%, và theo chất lượng nguồn hiện có.

| Ưu tiên | Đầu vào | Vì sao | Cần làm |
| :--- | :--- | :--- | :--- |
| 1 | Khối lượng một phần của tôm sú, mực, ghẹ | Cả 28 món đều là giả định | Cân tại quán |
| 2 | Giá ghẹ, tôm sú, mực | Đổi giá làm đổi kết luận sớm nhất; ghẹ và mực có nguồn mâu thuẫn | Chốt cỡ và dạng hàng, rồi lấy lại giá |
| 3 | Giá cá hồi | Lệch +58%, chỉ một nơi bán để so | Chốt quy cách phi lê hay cắt sẵn |
| 4 | Tỷ lệ ăn được của cua, ốc hương, nghêu | Nguồn đọc được đều thấp hơn số đang dùng | Cân trước và sau khi bóc |
| 5 | Rau muống, nguồn của sườn heo | Sai lệch giữa hai file của dự án | Sửa từ dữ liệu đã có |

## Đề xuất cho PO

Chưa tham số nào bị đổi. Đây là đề xuất, không phải quyết định.

| Mục | Evidence | Đề xuất |
| :--- | :--- | :--- |
| P-27, bộ giá ([V2 vẫn là ứng viên](PRICE_V2_REPORT.md), D-69) | 2 trên 28 món đủ chuẩn VERIFIED; giá lệch khoảng +17% | Không dùng bộ mẫu cho sản phẩm thật. Lập bộ giá mới theo trung vị nơi bán, mỗi món ghi rõ cỡ và dạng hàng. Dùng tập kiểm để lập giá thì phải thu tập kiểm mới |
| P-10, thuật toán | Bộ giải tối ưu với tham số hiện tại. Không có dữ liệu nào nói về trần nhóm 250 g, hệ số 0,6 và 0,8, hay sàn rau 80 g | Giữ tạm. Chỉ chốt sau khi có nhật ký bữa ăn thật |
| P-17, quy tắc kết luận | Khoảng giá chứa 23 trên 27 cặp, là evidence yếu; không có dữ liệu cho hệ số khối lượng và tỷ lệ ăn được | Tạm giữ khoảng 0,65 đến 1,5 cho tới khi có bộ giá mới. Chưa có cơ sở để đổi ngưỡng 5%, 70% và 80% |

Cách thu dữ liệu còn thiếu, miễn phí: [FIELD_PROTOCOL.md](FIELD_PROTOCOL.md).
