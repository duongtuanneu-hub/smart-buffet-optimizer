# Sản phẩm chính xác đến đâu

Đo ngày 2026-12-28 trên engine 0.2.0. Tham số còn tạm (D-60). Năm câu hỏi khác nhau, năm câu trả lời; **không có một con số "độ chính xác" chung**.

| Câu hỏi | Trả lời |
| :--- | :--- |
| 1. Thuật toán tính đúng không? | Đúng trong phạm vi đã kiểm: 0 thực đơn kém tối ưu trong 4.518 |
| 2. Kết luận có theo đúng quy tắc không? | Có: 56.224 trên 56.224, gồm 18.665 ca cách ngưỡng không quá 1đ |
| 3. Lọc dị ứng có để lọt món cấm không? | Không: 0 trong 123.750 lượt phải loại |
| 4. Giá đầu vào có sát thị trường không? | Sai lệch trung bình có trọng số (WAPE) 23,5%, nghiêng về **cao hơn 19%** |
| 5. Lời khuyên có đúng ngoài đời không? | **NOT MEASURABLE.** Chưa có dữ liệu thật để so |

Phần 1 đến 3 nói engine làm đúng quy tắc đã viết. Chúng không nói quy tắc đó hợp với đời thật.

## Cách đo

- Đáp án của phần 1 đến 3 do một bộ giải viết riêng tạo ra bằng vét cạn. Nó không dùng mã của engine và khớp 19 đáp án tính tay có từ trước.
- Giá ở phần 4 chia thành hai tập không chung nơi bán: 70 dòng để hiệu chỉnh, 77 dòng để kiểm. Chỉ tập kiểm được dùng để tính sai số. Lấy trung vị theo từng nơi bán trước, rồi mới giữa các nơi.
- Phép đo có thể trượt: cố ý làm hỏng trần nhóm, quy tắc Cân bằng, điểm hòa vốn, ngưỡng kết luận và bộ lọc dị ứng thì benchmark đều phát hiện.

Số ở bảng trên là của lần chạy đầy đủ (`--thorough --seed 7`, 193 giây). Bản ngắn 27 giây chạy trong CI. Cách chạy ở [README](README.md).

## Giá đầu vào

| Nhóm | Sai số trung bình (đ/kg) | WAPE | Lệch | Số món | Nơi bán |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Tất cả | 92.741 | 23,5% | +19,0% | 13 | 10 |
| Giáp xác | 75.333 | 12,3% | +12,3% | 3 | 4 |
| Mực, ốc, sò | 113.667 | 29,8% | +19,3% | 3 | 6 |
| Cá | 279.416 | 46,8% | +46,8% | 2 | 3 |
| Thịt | 15.960 | 8,4% | −3,5% | 5 | 5 |

- **Giá mẫu cao làm app nghiêng về phía "đáng tiền"**, là phía bất lợi cho người mua vé.
- Lệch nhiều nhất: cá hồi +55%, mực +42%, cá ngừ +29%, ốc hương +29%, sườn heo −19%.
- Khoảng hệ số giá 0,65 đến 1,5 chứa 28 trên 33 cặp món và nơi bán (85%).
- Chưa kiểm được: rau, dim sum, tráng miệng, giá hàng hấp sẵn. Cá ngừ, ngao, ức gà và cánh gà chỉ có một nơi bán.
- Tỷ lệ ăn được: NOT MEASURABLE, mới có một quan sát dùng được.
- 13 món, 10 nơi bán là mẫu nhỏ, chủ yếu cửa hàng online ở Hà Nội và TP.HCM, và là giá bán lẻ. Không suy ra giá nhập của nhà hàng.

## Giới hạn đã biết của kết luận

- Kết luận dứt khoát được thử với việc xác minh từng món một (D-59). Xác minh nhiều món cùng lúc vẫn có thể làm nó đổi: 6 trên 197 ca ở seed 20, 0 trên 1.668 ở seed 7.
- Khi cách tính thận trọng cho kết quả cao hơn cách tính cơ sở, engine nới khoảng để luôn chứa giá trị cơ sở. Quy tắc này chỉ nằm trong mã. Bộ giải đối chiếu chép lại nó, nên phần 2 không phán xét được nó đúng hay sai.
- Câu trả lời của nhà hàng có thật không, và nguy cơ nhiễm chéo: phần mềm không kiểm được.

## Ưu tiên cải thiện

Xếp theo mức làm đổi kết luận khi số đó lệch 10 đến 30%, và theo chất lượng nguồn hiện có.

| Ưu tiên | Đầu vào | Vì sao | Cần làm |
| :--- | :--- | :--- | :--- |
| 1 | Khối lượng một phần của tôm sú, mực, ghẹ | Cả 28 món đều là giả định | Cân tại quán |
| 2 | Giá ghẹ, tôm sú, mực | Đổi giá làm đổi kết luận sớm nhất; ghẹ và mực có nguồn mâu thuẫn | Chốt cỡ và dạng hàng, rồi lấy lại giá |
| 3 | Giá cá hồi | Lệch +55% | Chốt quy cách phi lê hay cắt sẵn |
| 4 | Tỷ lệ ăn được của cua, ốc hương, nghêu | Nguồn đọc được đều thấp hơn số đang dùng | Cân trước và sau khi bóc |
| 5 | Rau muống, nguồn của sườn heo | Sai lệch giữa hai file của dự án | Sửa từ dữ liệu đã có |

## Đề xuất cho PO

Chưa tham số nào bị đổi. Đây là đề xuất, không phải quyết định.

| Mục | Evidence | Đề xuất |
| :--- | :--- | :--- |
| P-27, bộ giá | 2 trên 28 món đủ chuẩn VERIFIED; giá lệch +19% | Không dùng bộ mẫu cho sản phẩm thật. Lập bộ giá mới theo trung vị nơi bán, mỗi món ghi rõ cỡ và dạng hàng. Dùng tập kiểm để lập giá thì phải thu tập kiểm mới |
| P-10, thuật toán | Bộ giải tối ưu với tham số hiện tại. Không có dữ liệu nào nói về trần nhóm 250 g, hệ số 0,6 và 0,8, hay sàn rau 80 g | Giữ tạm. Chỉ chốt sau khi có nhật ký bữa ăn thật |
| P-17, quy tắc kết luận | Khoảng giá chứa 85% quan sát; không có dữ liệu cho hệ số khối lượng và tỷ lệ ăn được | Giữ khoảng 0,65 đến 1,5. Chưa có cơ sở để đổi ngưỡng 5%, 70% và 80% |

Cách thu dữ liệu còn thiếu, miễn phí: [FIELD_PROTOCOL.md](FIELD_PROTOCOL.md).
