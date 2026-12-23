# 05 — Kiểm chứng thuật toán và quy tắc kết luận

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu lịch sử, nội dung bên dưới giữ nguyên. Dự án nay là sản phẩm cá nhân độc lập: các ràng buộc quản trị, yêu cầu phê duyệt bên ngoài, giới hạn chỉ làm Backend và deadline cũ **hết hiệu lực** (D-26 đến D-29 trong [DECISIONS](../../DECISIONS.md)). Phạm vi hiện hành: [Product Scope](../planning/12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Trạng thái: đề xuất, chưa duyệt (P-10, P-17). Ngày 2026-12-23. Số liệu lấy từ script tạm (Python 3.14, chỉ thư viện chuẩn), **không phải** kiểm thử ứng dụng, vì ứng dụng chưa tồn tại. Nền: [research/04](../research/04_OPTIMIZATION_ALGORITHMS.md), [planning/03](../planning/03_MVP_PRIORITIZATION.md). Dữ liệu test: [optimization_test_vectors.json](data/optimization_test_vectors.json), gọi tắt là TV.

## 1. Kết luận

1. **Thuật toán đề xuất cho kết quả đúng trên các ca đã thử.** Hai script tạm, quy hoạch động (DP) và vét cạn, cùng kết quả ở 400/400 ca ngẫu nhiên và khớp mọi con số đã công bố được kiểm lại (mục 2). Engine của ứng dụng chưa được viết.
2. **Quy tắc kết luận có hai lỗ hổng (L1, L2)** có thể khiến sản phẩm nói "không đáng" chỉ vì thiếu dữ liệu. Cả hai sửa rẻ, cần bạn duyệt.
3. **Chữ "Đáng" gần như không xuất hiện** với bộ hệ số hiện tại: giá trần phải gấp khoảng 1,9 lần giá vé. Nên biết trước khi demo.
4. **Kết luận "Nghiêng về đáng" dựa trên giả định ghẹ và cua là hàng sống.** Nếu là hàng hấp sẵn thì đảo chiều (mục 6b).
5. **Ba lỗi lập trình dễ mắc** đã có test riêng: `round()` của Python, phần ăn 0 gram, chia cho 0.

## 2. Đã tái lập

| Số đã công bố | Kết quả tính lại |
| :--- | :--- |
| Giá trần 450 g đủ món: 426 / 793 / 1.487 nghìn | 426.099 / 793.275 / 1.487.391 |
| Dị ứng giáp xác: 230 / 452 / 847 | 229.749 / 451.869 / 847.254 |
| 300 g: 311 / 580 / 1.088 | 311.195 / 580.299 / 1.088.061 |
| Dị ứng cả hai nhóm: 111 / 227 / 426 | 110.666 / 227.007 / 425.638 |
| Ba chế độ: 793 / 635 / 664 | 793.275 / 635.104 / 663.812 |
| Hoà vốn 360 g, 677 nghìn; lạc quan 180 g và 295 g | Khớp |
| Tối đa 2 phần: sát ngưỡng | 672.758đ, thiếu 2.242đ |

Trên 86 ca ngẫu nhiên nhỏ có nghiệm ở chế độ Max Value, tham lam thua ở 10 ca, trung bình 1,3%, xấu nhất 38%. Menu nhỏ và trần nhóm chặt là lúc tham lam dễ sai nhất.

## 3. Mục tiêu và ràng buộc của từng chế độ

Ký hiệu: phần thứ `k` của món `i`; `v` là giá trị bán lẻ một phần; `sao` từ 1 đến 5.

| Chế độ | Tối đa hóa tổng của | Ràng buộc thêm |
| :--- | :--- | :--- |
| Max Value | `v` | – |
| Balanced | `v × 0,6^(k-1)` | Nhóm rau ≥ 80 g; không khả thi thì bỏ sàn và cảnh báo |
| Personalized | `v × (sao/3)^s × 0,8^(k-1)` | Bỏ món "không ăn" |

Chung cho cả ba: tổng gram ≤ sức ăn; số phần ≤ mức tối đa của món; gram mỗi nhóm ≤ trần nhóm; món không thuộc nhóm A bị loại **trước** khi tối ưu.

**Mâu thuẫn trong tài liệu cũ.** research/04 gợi ý Max Value có `r ≈ 0,9`; planning/03 nói Max Value dùng giá trị thuần. Phải theo planning/03: có hệ số thì "giá trị thực đơn Max Value = giá trần" không còn luôn đúng. **Case study không phát hiện được lỗi này**, vì hai cách cho cùng thực đơn 793.275đ; TV-52 được thêm riêng để bắt.

**`s = 0` không phải Max Value.** Personalized với `s = 0` vẫn còn hệ số giảm dần 0,8 (TV-18). Với case study hai kết quả tình cờ trùng nhau, nên dễ viết test sai. Mô tả thanh trượt là "bỏ qua sở thích", không phải "chỉ đáng tiền".

## 4. Chọn thuật toán

| Thuật toán | Dùng vào việc gì | Đánh giá |
| :--- | :--- | :--- |
| **DP theo nhóm** | Engine chính | Giữ đề xuất. Một lần chạy cho cả đường cong giá trị và điểm hoà vốn |
| Vét cạn | Đáp án đối chiếu trong test | Đủ nhanh: 11 món, 450 g mất khoảng 1 giây |
| Tham lam | Mốc so sánh khi vấn đáp | Không dùng làm engine: sai ở TV-01 |

"Mỗi món tối đa `n` phần" là bounded knapsack. Tách thành `n` vật riêng thì thành cái túi 0/1, vẫn đúng vì phần sau không bao giờ đáng hơn phần trước.

## 5. Lỗ hổng cần duyệt

### L1 — Thiếu giá một món là kết luận có thể đảo chiều

Quy tắc hiện tại cho kết luận khi ≥ 70% số món đã có giá. Nhưng đếm **số món** không cho biết món thiếu **quan trọng đến đâu**.

| Người ăn (vé 675.000đ) | Kết luận khi đủ dữ liệu | Xóa giá 1–2 món (45 cách) |
| :--- | :--- | :--- |
| 450 g | Nghiêng về đáng | **13/45 cách ra kết luận thấp hơn** |
| 650 g | Nghiêng về đáng | 4/45, thêm 1/45 ra "Chưa đủ dữ liệu" |
| 300 g | Nghiêng về không đáng | 0/45 |

Ví dụ rõ nhất: chỉ thiếu giá **ghẹ**, độ phủ 89%, kết luận từ "Nghiêng về đáng" thành "Nghiêng về không đáng" (TV-42).

| Cách sửa | Ưu | Nhược |
| :--- | :--- | :--- |
| **(a) Đổi cách nói: "Ít nhất là: Nghiêng về không đáng"**, kèm tên các món còn thiếu giá | Luôn đúng, vì thêm món chỉ làm giá trần tăng hoặc giữ nguyên. Gần như không tốn giờ | Kết luận kém dứt khoát |
| (b) Thử gán cho món thiếu giá **giá/kg cao nhất** trong menu, kết luận đổi thì báo thiếu dữ liệu | Bắt được 13/13 ca sai ở 450 g | Báo thừa nhiều: 33/45 ca ở mức 300 g vốn không sai |
| (c) Giữ nguyên, ghi chú nhỏ | Không tốn giờ | Ghi chú dễ bị bỏ qua, câu chính vẫn sai chiều |

**Đề xuất: (a).** Giữ ngưỡng 70% và 80%, chỉ đổi câu chữ khi còn món **thiếu giá**, và nêu rõ tên món. Với "Không đáng" thì viết "Chưa thấy đáng, còn N món chưa có giá", vì "ít nhất là không đáng" không có nghĩa. "Đáng" không cần chữ "ít nhất" vì đã là mức cao nhất. Món nhà hàng không trả lời được nhưng đã có giá thì theo L2, chỉ cần ghi chú.

### L2 — Nhà hàng trả lời "không biết" cho mọi món thì ra "Không đáng"

Nhóm K (đã hỏi, không ai biết) không được tính vào độ phủ. Nếu mọi món đều là K, hệ thống kết luận "Không đáng" dù không biết gì (TV-43). Tương tự khi 5/6 món là K.

**Đề xuất:** xử lý K giống cách xử lý B ở bước 4. Món K **đã có giá** thì tính lại trên A + B + K; kết luận khác đi thì trả "Chưa đủ dữ liệu", lý do "nhà hàng không trả lời được". Món K thiếu giá thì coi như U. Món K vẫn không bao giờ được đưa vào thực đơn, và số từ lần tính lại này không được hiển thị.

| Trường hợp (dị ứng giáp xác, 450 g) | Quy tắc hiện tại | Đề xuất |
| :--- | :--- | :--- |
| Cả sáu món là K, vé 675.000đ | Không đáng | **Chưa đủ dữ liệu** |
| Hàu và sườn là K | Nghiêng về không đáng | Nghiêng về không đáng (TV-53) |
| Cả sáu món là K, vé 2.000.000đ | Không đáng | Không đáng: có dùng được hết cũng không bù nổi (TV-54) |

Khi vừa có món chưa hỏi (B) vừa có món K, hỏi hết B vẫn có thể chưa kết luận được. Phải nêu đúng lý do, không hứa "hỏi xong là có câu trả lời".

Bản đầu của tài liệu này đề xuất đếm K vào độ phủ 70%. Reviewer độc lập chỉ ra cách đó chặn cả những ca đã đủ rõ, như dòng thứ ba, nên đã bỏ.

### L3 — Thiếu quy tắc chọn khi nhiều thực đơn bằng nhau

Balanced trên case study có **hai** nghiệm bằng điểm, vì hai món rau giống hệt nhau. Không có quy tắc thì sửa code nhỏ cũng làm kết quả nhảy, test lúc đạt lúc trượt.

**Đề xuất:** điểm cao hơn → giá trị bán lẻ cao hơn → ít gram hơn → món đứng trước trong menu (TV-11, TV-12). Test nên so **giá trị**, chỉ so tên món khi nghiệm là duy nhất. Trường `number_of_optimal_menus` cho biết điều này.

### L4 — Phần rất nhẹ thành 0 gram

Phần ăn được dưới 2,5 g bị làm tròn về 0, nên món đó "miễn phí" với sức ăn và luôn được chọn (TV-21). **Đề xuất:** tối thiểu 5 g mỗi phần.

## 6. Vì sao hiếm khi ra "Đáng"

Kịch bản thận trọng nhân dồn các yếu tố bất lợi: giá × 0,65 và tỷ lệ ăn được × 1,25 làm giá trị trên mỗi gram ăn được chỉ còn khoảng một nửa (0,65 ÷ 1,25 = 0,52). Kết quả với người ăn đủ món, 450 g:

| Giá thực trả | Kết luận |
| :--- | :--- |
| Tới 426.099đ | Đáng |
| Tới 793.275đ | Nghiêng về đáng |
| Tới 1.487.391đ | Nghiêng về không đáng |
| Cao hơn | Không đáng |

Với bộ hệ số hẹp đã thử ở research/04, giá trần là 586 / 793 / 1.047 nghìn: vé 675.000đ vẫn "Nghiêng về đáng".

**Đề xuất:** giữ hệ số hiện tại, vì dữ liệu phần ăn đang ở mức tin cậy Thấp nên dè dặt là đúng. Khi demo cần nói rõ lý do, và chuẩn bị một vé rẻ để cho thấy mức "Đáng" (TV-30, vé 420.000đ).

## 6b. Chạy lại với bảng giá mới

Dùng giá ở [food_reference.csv](data/food_reference.csv) và cua ăn được 25%, giữ nguyên khối lượng phần của case study. Người ăn đủ món, 450 g, vé 675.000đ. Giá trần tính bằng nghìn đồng.

| Bộ giá | Thận trọng / cơ sở / lạc quan | Kết luận |
| :--- | :--- | :--- |
| Cũ (Phase 1A) | 426 / 793 / 1.487 | Nghiêng về đáng |
| Mới, hàng sống, trung vị nhiều cửa hàng | 444 / 831 / 1.558 | Nghiêng về đáng |
| Tôm, ghẹ, cua **sống**, giá của riêng một cửa hàng | 393 / 729 / 1.367 | Nghiêng về đáng |
| Chỉ ghẹ là hàng **hấp sẵn** | 368 / 690 / 1.293 | Nghiêng về đáng, **sát ngưỡng** |
| Ghẹ và cua hấp sẵn | 305 / 565 / 1.060 | **Nghiêng về không đáng** |
| Ghẹ, cua hấp sẵn và tôm ướp đá, cùng cửa hàng trên | 293 / 549 / 1.030 | **Nghiêng về không đáng** |

Ba dòng hấp sẵn dùng ghẹ 349.000đ/kg, cua 269.000đ/kg, tôm ướp đá 229.000đ/kg: cùng cửa hàng, cùng cỡ với hàng sống để so cho công bằng.

**Đọc bảng**

- Đổi giá trong khoảng các cửa hàng **không** làm đổi kết luận. **Đổi loại hàng thì có:** chỉ cần ghẹ và cua là hàng hấp sẵn.
- Mọi kết luận "Nghiêng về đáng" ở các tài liệu trước đều ngầm giả định ghẹ và cua là hàng **sống**. Chưa ai xác nhận điều này, và cũng không có bằng chứng nhà hàng dùng loại rẻ hơn. Không được suy đoán theo hướng nào.
- Hàng hấp sẵn là sản phẩm khác, không chỉ là giá khác: chính người bán ghi chất lượng 50–70% so với hàng sống. Giá này chỉ từ một cửa hàng, và cua đang hết hàng.
- Người dị ứng giáp xác không bị ảnh hưởng, vì đã loại ba món này: vẫn "Nghiêng về không đáng".

**Đề xuất:** (1) mỗi nguyên liệu ghi rõ loại hàng; (2) khi không biết, hiện giả định "tính theo hàng sống" ngay cạnh kết luận; (3) thêm câu "Ghẹ, cua là hàng sống hay làm sẵn?" vào danh sách nên hỏi. Hai mục đầu gần như không thêm giờ. Mục (3) để sau, vì quy tắc xếp câu hỏi hiện chỉ xử lý dị ứng.

## 6c. Giả định nào về phần ăn thật sự quan trọng?

Khối lượng phần là dữ liệu yếu nhất của dự án, nên đã thử làm sai nó. Dùng giá mới, hàng sống, người ăn đủ món, 450 g, vé 675 nghìn; giá trần cơ sở gốc là 831 nghìn.

| Thay đổi | Giá trần cơ sở (nghìn) | Dưới giá vé? |
| :--- | :--- | :--- |
| Sai khối lượng phần của **một** món, từ một nửa đến gấp đôi | 768 – 873 | Không, với cả 9 món |
| **Mọi** phần nhỏ hơn 30% | 716 | Không |
| **Mọi** phần nhỏ hơn 40% | 668 | **Có** |
| Tối đa 3 phần mỗi món (đang dùng) | 831 | Không |
| Tối đa 2 phần | 692 | Không, nhưng sát ngưỡng |
| Tối đa 1 phần | 408 | **Có** |
| Trần nhóm 150 g thay vì 250 g | 719 | Không |

- **Số phần tối đa quan trọng hơn khối lượng từng phần.** Đây là điều người dùng tự biết ("tôi có ăn ba phần ghẹ không?"), không cần cân. Nên cho người dùng chỉnh, và ghi rõ mức 3 là giả định.
- Với người ăn đủ món, sai khối lượng hoặc bỏ hẳn **hàu, ngao, mực, sườn** không làm giá trần cơ sở thay đổi. Vì vậy nếu có dịp đo thực địa, cân bốn món là đủ: **ghẹ, cua, ốc hương, cá hồi**. Với người dị ứng giáp xác thì ngao và sườn lại có trong thực đơn tối ưu.
- Đây là kết quả của một menu 9 nguyên liệu, một mức sức ăn, chỉ kịch bản cơ sở.

## 7. Các trường hợp bạn yêu cầu kiểm tra

| Trường hợp | Hành vi mong đợi | Test |
| :--- | :--- | :--- |
| Giá vé bằng 0 | Từ chối 422 | TV-25 |
| Menu rỗng | Engine trả rỗng; kết luận "Chưa đủ dữ liệu" | TV-08, TV-32 |
| Sức ăn bằng 0 | API từ chối; engine không lỗi | TV-09 |
| Không có món phù hợp | "Không đáng", nêu lý do | TV-33 |
| Thiếu giá, thiếu khối lượng | Vào nhóm U, không coi là 0đ | TV-37 đến TV-40 |
| Món trùng | Gộp trước khi tối ưu; không gộp thì giá trị bị nhân đôi | TV-19 |
| Món chỉ lấy một lần | Số phần tối đa = 1 | TV-02 |
| Nhiều phương án bằng nhau | Quy tắc phá hoà | TV-11, TV-12 |
| Kết luận đổi khi bổ sung dữ liệu | Nói "ít nhất" (L1) | TV-42 |
| Menu tối ưu cao, thực đơn hợp gu thấp | Hiện cả hai: dư 118.275đ và thiếu 11.188đ | TV-50 |
| Mọi món chưa xác minh dị ứng | "Chưa đủ dữ liệu" kèm câu nên hỏi; vé quá đắt thì kết luận luôn | TV-34, TV-35 |

## 8. Giá vé tối đa nên trả

Giá trần so với giá **thực trả**. Người dùng nhìn thấy giá **niêm yết**, nên cần chia ngược: `giá trần ÷ (1 + thuế) ÷ (1 + phụ thu)`. Ví dụ 793.275 ÷ 1,08 = 734.513đ (TV-24). **Đề xuất** hiển thị cả hai; chỉ là một phép chia.

## 9. Mức tin cậy của kết quả

Đề xuất cách đơn giản, giải thích được: tính **phần giá trị của thực đơn đến từ món có tin cậy Thấp**. Ví dụ "72% giá trị dựa trên khối lượng phần giả định" (số minh họa). Không gộp thành một điểm 0–100, vì không có cơ sở để đặt trọng số.

## 10. Ba lỗi lập trình dễ mắc

| Lỗi | Chi tiết | Cách tránh |
| :--- | :--- | :--- |
| `round()` làm tròn về số chẵn | `round(42.5 / 5) * 5` ra 40, quy ước dự án là 45 | `math.floor(x / 5 + 0.5) * 5` |
| So sánh sau khi làm tròn tiền | Giá trần 674.600đ hiển thị "675.000đ" nhưng không đạt vé 675.000đ | So bằng số gốc, chỉ làm tròn khi hiển thị |
| Chia cho giá trần bằng 0 | Độ nhạy lỗi 500 khi không còn món | Trả `null` (TV-49) |

## 11. Bộ test vectors

54 vector: knapsack 8, biên 3, hoà 2, Balanced 3, Personalized 3, trùng 1, làm tròn 2, giá trị 1, giá vé 3, kết luận 18, lỗ hổng 4, hoà vốn 2, độ nhạy 2, ba chế độ 1, so sánh hạng vé 1. Trường `verified_by` ghi cách xác nhận từng vector; không phải vector nào cũng chạy được qua hai solver (ví dụ TV-25 chỉ đối chiếu tài liệu).

TV-42 và TV-43 ghi hành vi của quy tắc **hiện tại**. Nếu bạn duyệt L1, L2 thì phải sửa expected của hai vector này và TV-37; giá trị mới đã ghi sẵn trong các trường `proposed_*`.

**Review độc lập:** một AI khác tính tay lại 48 trong 51 vector đầu, không thấy số nào sai, nhưng tìm ra input thiếu trần nhóm và mức tối đa 100% của tỷ lệ ăn được. Cả hai đã bổ sung. TV-52 đến TV-54 thêm sau, đã được một AI khác tính tay lại và đều khớp.

## 12. Chưa kiểm chứng

- Các hệ số 0,6, 0,8, trần 250 g, ngưỡng 70%, 80%, 5% là lựa chọn thiết kế, không có cơ sở thực nghiệm.
- Con số 13/45 và 4/45 chỉ đúng với menu 9 nguyên liệu; menu lớn có thể khác.
- Hao hụt khi nấu chưa được tính.
- Trần nhóm phụ thuộc cách chia nhóm. Bộ dữ liệu AI có 15 nhóm, chia thịt thành bốn, nên cần trường `cap_group` riêng; xem [03](03_AI_BENCHMARK_PROTOCOL.md), mục 6.
