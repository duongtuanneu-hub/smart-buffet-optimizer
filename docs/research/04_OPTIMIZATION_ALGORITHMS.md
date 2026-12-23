# 04 — Optimization Algorithms

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu lịch sử, nội dung bên dưới giữ nguyên. Dự án nay là sản phẩm cá nhân độc lập: các ràng buộc quản trị, yêu cầu phê duyệt bên ngoài, giới hạn chỉ làm Backend và deadline cũ **hết hiệu lực** (D-26 đến D-29 trong [DECISIONS](../../DECISIONS.md)). Phạm vi hiện hành: [Product Scope](../planning/12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Trạng thái: đề xuất, chưa chốt (P-10). Tin cậy: Cao với tính đúng của DP và bảng hoà vốn (subagent độc lập tự viết lại và cho cùng kết quả với bảng hiện tại); Trung bình với số đo trên dữ liệu giả lập; Trung bình với tỷ lệ ăn được (phần lớn có nguồn chính thức, nhưng là loài tương đương); Thấp với khối lượng phần. Các số đo lấy từ script thử nghiệm tạm, Python 3.14.0 trên M1 Pro, ngày 2026-12-23. Script không nằm trong repo và không phải source code ứng dụng.

## 1. Phát biểu bài toán

> Với sức ăn giới hạn, chọn món nào và mấy phần để tổng giá trị lớn nhất, trong khi vẫn tôn trọng dị ứng, sở thích, giới hạn khẩu phần và sự đa dạng?

Đây là **bài toán cái túi (knapsack)**: sức ăn (gram ăn được) là túi, mỗi phần món là một vật.

| Yếu tố | Cách đưa vào | Loại |
| :--- | :--- | :--- |
| Dị ứng, món không ăn | Loại món **trước** khi tối ưu | Ràng buộc cứng |
| Sức ăn | Dung lượng túi | Ràng buộc cứng |
| Số phần tối đa mỗi món | Số bản sao của món | Ràng buộc cứng |
| Trần theo nhóm (ví dụ giáp xác) | Trần gram mỗi nhóm | Ràng buộc cứng |
| Tối thiểu rau | Sàn gram mỗi nhóm (Balanced) | Ràng buộc cứng |
| Đa dạng | Phần thứ k của cùng món có giá trị nhân `r^(k-1)`, 0 < r ≤ 1 | Mục tiêu |
| Sở thích | Nhân `(sao / 3)^s` (mục 2) | Mục tiêu |

**Giá trị giảm dần** có cơ sở từ nghiên cứu cảm giác ngon giảm khi ăn lặp ([nguồn](https://pmc.ncbi.nlm.nih.gov/articles/PMC4910838)). Hệ số `r` cụ thể là lựa chọn thiết kế, không phải số đo khoa học.

**Mẹo làm bài toán đơn giản:** coi mỗi phần thứ k là một vật riêng. Vì phần sau luôn có giá trị không cao hơn phần trước và cùng khối lượng, thuật toán tự chọn phần 1 trước phần 2. Bài toán trở thành cái túi 0/1 quen thuộc.

## 2. Ba chế độ dùng chung một engine

| Chế độ | Điểm của món | Hệ số giảm dần (gợi ý) | Ràng buộc thêm |
| :--- | :--- | :--- | :--- |
| Max Value | Giá trị ước tính | Nhẹ, r ≈ 0,9 | Trần mỗi món, trần nhóm |
| Balanced | Giá trị ước tính | Mạnh, r ≈ 0,6 | Tối thiểu 80 g rau (một phần) |
| Personalized | Giá trị × `(sao sở thích / 3)^s` | r ≈ 0,8 | Theo hồ sơ người dùng |

Dị ứng, sức ăn và trần khẩu phần áp dụng cho **cả ba** chế độ. Viết một hàm, đổi tham số.

**Quan trọng:** thuật toán tối ưu theo *điểm*, nhưng kết quả phải hiển thị thêm *giá trị bán lẻ thật*. Hai con số này khác nhau và không được trộn.

### Personalized: nhân hệ số, có thanh trượt độ mạnh

Người dùng cho mỗi món 1–5 sao, mặc định 3. Hệ số là `(sao / 3)^s`:

| | s = 0 (chỉ đáng tiền) | s = 1 (vừa) | s = 2 (mạnh) |
| :--- | :--- | :--- | :--- |
| 1 sao | 1,00 | 0,33 | 0,11 |
| 3 sao | 1,00 | 1,00 | 1,00 |
| 5 sao | 1,00 | 1,67 | 2,78 |

`s` là **thanh trượt "đáng tiền ↔ đúng gu"**. Món "không ăn" bị loại hẳn, không dùng sao.

**Đã so với phương án khác.** Phương án trộn hai thang sao (`w × sao giá trị + (1 − w) × sao sở thích`) nghe dễ hiểu nhưng cho kết quả kém hơn. Trên 150 hồ sơ sở thích ngẫu nhiên, 11 món, sức ăn 450 g:

| | Bị phương án kia vượt cả về giá trị lẫn sở thích |
| :--- | :--- |
| Nhân hệ số | 1/450 thực đơn |
| Trộn sao | 269/450 thực đơn |

Với phép nhân, giá trị giảm dần khi tăng `s` ở 148/150 hồ sơ, nên thanh trượt hoạt động đúng trực giác trong hầu hết trường hợp.

Ví dụ người thích cá hồi, mực, sườn; ít thích cua, ghẹ, ngao; không thích ốc (450 g, tối đa 3 phần):

| Độ mạnh s | Giá trị bán lẻ | Sao trung bình của thực đơn |
| :--- | :--- | :--- |
| 0 | 793.000đ | 2,30 |
| 1 | 664.000đ | 3,80 |
| 3 | 516.000đ | 4,13 |
| 4 | 367.000đ | 4,48 |

Thiết lập: 9 nguyên liệu ở mục 5 và 2 món rau (mỗi phần 80 g, 40.000đ/kg, ăn được 100%); r = 0,8; trần 250 g mỗi nhóm; giá/gram tính theo khối lượng đã làm tròn 5 g. Số sao: cá hồi 5, mực 5, sườn 4, ghẹ 2, cua 2, ngao 2, ốc 1, còn lại 3. "Sao trung bình" tính theo gram.

Đọc bảng này: đổi khoảng 130.000đ giá trị ước tính để thực đơn hợp gu hơn hẳn. s = 2 cho cùng thực đơn với s = 1, vì thực đơn thay đổi theo từng bậc.

## 3. So sánh thuật toán

| Thuật toán | Đúng tối ưu? | Dễ giải thích | Thêm thư viện | Vai trò |
| :--- | :--- | :--- | :--- | :--- |
| Tham lam theo giá trị/gram | Không | Rất dễ | Không | Mốc so sánh |
| Vét cạn | Có | Rất dễ | Không | Kiểm tra đáp án trong test |
| **Quy hoạch động (DP)** | Có (với đơn vị gram đã làm tròn) | Vừa | Không | **Đề xuất** |
| CP-SAT / MILP | Có | Khó | Có | Khi có thêm nhiều ràng buộc |
| Di truyền, mô phỏng luyện kim | Không đảm bảo | Khó | Tùy | Không cần |

### Số đo trên dữ liệu giả lập

Thiết lập: khối lượng phần ngẫu nhiên 40–150 g, giá trị ngẫu nhiên khoảng 50–840đ/g, tối đa 3 phần mỗi món, r = 0,7, bước 10 g. Phép đo thời gian: 8 nhóm, trần 300 g mỗi nhóm, sức ăn 900 g, 30 lần. Phép đo 300 g: 6 nhóm, trần 200 g, 200 lần.

| Thử nghiệm | Kết quả |
| :--- | :--- |
| DP so với vét cạn, 100 ca ngẫu nhiên (6 món, tối đa 3 phần, có trần nhóm) | Khớp 100/100 |
| Thời gian DP, 60 món | Trung vị 0,9 ms |
| Thời gian DP, 300 món | Trung vị 1,6 ms |
| Tham lam kém DP, 60 món, 900 g | Trung bình 0,8%, xấu nhất 2,9% |
| Tham lam kém DP, 20 món, 300 g | Trung bình 1,7%, xấu nhất 13,8% (subagent đo riêng, phân phối khác: 1,5% và 8,8%) |

**Trong case study, quy tắc đơn giản gần như ngang DP** (nghìn đồng, tối đa 3 phần, trần nhóm 250 g):

| Sức ăn | DP | Tham lam theo đ/gram ăn được | Tham lam theo đ/phần | Chọn món có giá/kg cao nhất |
| :--- | :--- | :--- | :--- | :--- |
| 300 g | 580 | 580 | 580 | 532 |
| 450 g | 793 | 767 | 793 | 763 |
| 560 g | 904 | 904 | 892 | 904 |
| 650 g | 955 | 943 | 955 | 943 |

Xếp hạng theo khối lượng đã làm tròn 5 g. DP không bao giờ thua, nhưng thường thắng ít. Quy tắc đ/phần sát DP nhất: bằng DP ở ba mức mặc định và kém tối đa 1,4% trong khoảng 300–650 g. Quy tắc đ/gram kém tối đa 4,6% (ở 320 g). Quy tắc "giá/kg cao nhất" kém 8,3% ở 300 g. Không quy tắc nào ngang DP ở mọi mức.

**Đọc đúng số liệu:** tham lam gần tốt bằng DP trong đa số trường hợp. Không nên nói DP "vượt trội" về giá trị. Lý do chọn DP là:

1. Kết quả chắc chắn tối ưu theo mô hình, kiểm chứng được bằng vét cạn.
2. Xử lý đúng trần và sàn theo nhóm.
3. **Một lần chạy cho đáp án ở mọi mức sức ăn** với một mục tiêu, nên có ngay đường cong giá trị và điểm hoà vốn.

Ảnh hưởng của hệ số giảm dần lên đa dạng (40 món giả lập, 900 g): số món thiết yếu trung bình tăng từ 5,2 (r = 1,0) lên 8,2 (r = 0,6).

## 4. DP hoạt động thế nào

Chia sức ăn thành bước 5 g. Bước nhỏ cho kết quả sát hơn: với bước 10 g, một trường hợp trong lần thử đầu đổi hẳn kết luận. `best[g]` là điểm cao nhất khi ăn tối đa `g` gram.

1. Ban đầu `best[g] = 0` với mọi `g`.
2. Với mỗi phần món nặng `w`, điểm `v`, xét `g` từ lớn xuống nhỏ: so sánh **không lấy** (`best[g]`) với **lấy** (`best[g - w] + v`), giữ số lớn hơn.
3. Ghi lại lựa chọn để truy ngược danh sách món.

Duyệt từ lớn xuống nhỏ để mỗi phần chỉ được dùng một lần. Độ phức tạp: số phần × số mức gram; 60 món × 3 phần × 180 mức (900 g) ≈ 32.400 phép so sánh cho lớp 1. Lớp 2 có thêm bước ghép bảng, tốn gần như cố định theo số nhóm, nên thời gian đo được không tăng đúng 5 lần khi số món tăng 5 lần.

**Làm theo hai lớp để dễ hiểu:** lớp 1 là cái túi cơ bản như trên. Lớp 2 thêm trần và sàn nhóm: giải từng nhóm riêng rồi ghép các bảng. Khi có sàn (mức tối thiểu), các mức chưa đạt phải đánh dấu "không khả thi" thay vì bằng 0. Trần theo nhóm cần có ngay từ bậc 1 của MVP: không có nó, thực đơn dễ dồn vào một nhóm, và case study cho người dị ứng giáp xác (4 phần) có thể đổi kết luận (bỏ trần thì hoà vốn ở 645 g, tức là đạt trong mức ăn nhiều). Sàn theo nhóm có thể làm sau.

## 5. Đường cong giá trị và điểm hoà vốn

Chạy DP với giá trị bán lẻ thuần (không giảm dần, không nhân sở thích), sau khi đã **loại món người dùng dị ứng hoặc không ăn**. Kết quả là giá trị **tối đa về lý thuyết** ở từng mức gram.

- **Điểm hoà vốn:** mức gram nhỏ nhất mà giá trị tối đa đạt giá vé thực trả.
- **Không đạt:** trả lời rõ "không hoà vốn trong sức ăn này".
- **Thực đơn gợi ý khác với đường cong:** thực đơn của từng chế độ còn tính sở thích và đa dạng nên giá trị thường thấp hơn. Phải hiển thị cả giá trị thật của thực đơn đó so với giá vé.
- Mỗi mục tiêu hoặc kịch bản cần một lần chạy riêng. Một câu trả lời đầy đủ cần khoảng 4–6 lần chạy; 5 lần chạy đo được dưới 5 ms.

### Kết luận theo ba kịch bản

Kịch bản phải thay đổi cả **giá, khối lượng phần và tỷ lệ ăn được**.

| Thận trọng | Cơ sở | Lạc quan | Kết luận đề xuất |
| :--- | :--- | :--- | :--- |
| Đạt | Đạt | Đạt | Đáng |
| Không | Đạt | Đạt | Nghiêng về đáng |
| Không | Không | Đạt | Nghiêng về không đáng |
| Không | Không | Không | Không đáng, nếu chỉ xét giá trị nguyên liệu |

"Đạt" nghĩa là hoà vốn trong **sức ăn người dùng đã chọn**. Nếu quá ít món có dữ liệu giá trị thì trả về **"Chưa đủ dữ liệu"**. Ngưỡng cụ thể cần được duyệt.

### Thử với case study Cửu Vân Long

**Dữ liệu vào.** Giá và tỷ lệ ăn được có nguồn ở [05](05_DATA_STRATEGY.md); tỷ lệ là loài tương đương. **Khối lượng phần vẫn là giả định** (riêng cá hồi 3 lát × 15 g có nguồn tham khảo). Đây là 9 nguyên liệu, không phải 9 món trong menu.

| Nguyên liệu | Nhóm | Giá/kg | Phần, gồm vỏ (g) | Tỷ lệ ăn được |
| :--- | :--- | :--- | :--- | :--- |
| Tôm sú | Giáp xác | 598.000 | 38 | 45% |
| Ghẹ | Giáp xác | 769.000 | 125 | 35% |
| Cua | Giáp xác | 698.000 | 100 | 30% |
| Hàu | Nhuyễn thể | 89.000 | 100 | 25% |
| Ốc hương | Nhuyễn thể | 598.000 | 100 | 45% |
| Ngao | Nhuyễn thể | 269.000 | 150 | 35% |
| Mực | Nhuyễn thể | 498.000 | 60 | 70% |
| Sashimi cá hồi | Cá | 1.290.000 | 45 | 100% |
| Sườn heo | Thịt | 176.190 | 100 | 70% |

**Thiết lập:** bước 5 g; khối lượng ăn được làm tròn tới 5 g gần nhất (x,5 làm tròn lên) sau khi nhân hệ số; tỷ lệ ăn được không quá 100%; trần 250 g mỗi nhóm; chưa tính hao hụt khi nấu. Thận trọng = giá × 0,65, phần × 0,75, tỷ lệ × 1,25. Lạc quan = giá × 1,5, phần × 1,25, tỷ lệ × 0,8. Hệ số giá theo khoảng quan sát của tôm sú; hệ số phần và tỷ lệ là lựa chọn thiết kế.

**Vé tối hoặc cuối tuần 625.000đ, cộng VAT 8% (suy ra) = 675.000đ. Tối đa 3 phần mỗi món.**

| Người dùng | Hoà vốn cơ sở | Hoà vốn lạc quan | Ăn ít (300 g) | Ăn vừa (450 g) | Ăn nhiều (650 g) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Ăn được tất cả | 360 g | 180 g | Nghiêng về không đáng | **Nghiêng về đáng** | Nghiêng về đáng |
| Không ăn cua, ghẹ | Không đạt | 270 g | Nghiêng về không đáng | Nghiêng về không đáng | Nghiêng về không đáng |
| Dị ứng giáp xác | Không đạt | 295 g | Nghiêng về không đáng | **Nghiêng về không đáng** | Nghiêng về không đáng |
| Dị ứng giáp xác và nhuyễn thể | Không đạt | Không đạt | Không đáng | Không đáng | Không đáng |

Kịch bản thận trọng không đạt ở mọi dòng.

**Kiểm tra độ bền ở mức ăn vừa (450 g)**

| Thay đổi | Ăn được tất cả | Dị ứng giáp xác |
| :--- | :--- | :--- |
| Gốc: 675.000đ, 3 phần | Nghiêng về đáng | Nghiêng về không đáng |
| Tối đa 4 phần | Nghiêng về đáng | Nghiêng về không đáng |
| Tối đa 2 phần | **Nghiêng về không đáng** (hoà vốn 455 g) | Nghiêng về không đáng |
| Vé ngày lễ 742.500đ | Nghiêng về đáng | Nghiêng về không đáng |
| Giá **mọi** nguyên liệu thấp hơn 15% | **Nghiêng về không đáng** (674.000đ, sát ngưỡng) | Nghiêng về không đáng |

Với người ăn được tất cả, đổi giá, khối lượng phần hoặc tỷ lệ ăn được của **một** nguyên liệu ±25% không làm kịch bản cơ sở đổi (thấp nhất còn khoảng 721.000đ).

**Dòng dị ứng giả định người dùng đã xác nhận** sáu nguyên liệu còn lại không có giáp xác. Nếu chưa xác nhận món nào thì theo quy tắc ở [05](05_DATA_STRATEGY.md) kết quả phải là "Chưa đủ dữ liệu". Nếu chỉ xác nhận cá hồi và sườn thì phép tính ra "Không đáng", nhưng có thể phải trả "Chưa đủ dữ liệu" tùy ngưỡng được duyệt.

### Kết luận chịu được sai số bao nhiêu?

Với mỗi kịch bản, lấy `giá vé ÷ giá trị tối đa − 1`. Vì giá mọi món tăng cùng tỷ lệ thì giá trị cũng tăng đúng tỷ lệ đó, phép tính này cho biết giá chung phải lệch bao nhiêu thì kịch bản đó đổi giữa đạt và không đạt. Kết luận bốn mức phụ thuộc **cả ba** kịch bản, nên phải lấy ngưỡng gần nhất mỗi phía, không chỉ nhìn kịch bản cơ sở.

| Người ăn (3 phần, vé 675.000đ) | Kết luận hiện tại | Giá chung thấp hơn | Giá chung cao hơn |
| :--- | :--- | :--- | :--- |
| 450 g, đủ món | Nghiêng về đáng | **15%** thì thành "Nghiêng về không đáng" | 58% thì thành "Đáng" |
| 450 g, dị ứng giáp xác | Nghiêng về không đáng | **20%** thì thành "Không đáng" | 49% thì thành "Nghiêng về đáng" |
| 300 g, đủ món | Nghiêng về không đáng | 38% thì thành "Không đáng" | **16%** thì thành "Nghiêng về đáng" |

Cả ba kết luận chỉ chịu được sai số giá chung khoảng 15–20%. Riêng phía "không đáng" của người dị ứng vững hơn: giá phải cao hơn 49% mới đảo sang "nghiêng về đáng". Con số này dễ hiểu, gần như không tốn công tính, nên đưa vào kết quả.

**Thử thay hệ số kịch bản** (số kịch bản đạt trên 3):

| Bộ hệ số: thận trọng / lạc quan (giá, phần, tỷ lệ) | Đủ món 450 g | Dị ứng giáp xác 450 g | Đủ món 300 g |
| :--- | :--- | :--- | :--- |
| Hẹp: 0,8; 0,9; 1,1 / 1,2; 1,1; 0,9 | 2 | 0 | 1 |
| **Đang dùng:** 0,65; 0,75; 1,25 / 1,5; 1,25; 0,8 | 2 | 1 | 1 |
| Rộng: 0,5; 0,6; 1,4 / 1,8; 1,4; 0,7 | 2 | 1 | 1 |

Phía "nghiêng về đáng" hay "không đáng" không đổi; chỉ mức độ của người dị ứng đổi.

**Đọc kết quả**

- Cùng một vé, kết luận khác nhau theo người ăn **và** theo sức ăn. Đây là lý do tồn tại của sản phẩm.
- Kết quả bền khi sai lệch một nguyên liệu, nhưng **không bền khi sai lệch chung**: người ăn được tất cả đổi kết luận nếu mọi giá thấp hơn 15%, hoặc nếu chỉ được 2 phần mỗi món (thiếu 5 g). Sai lệch cỡ này có thể xảy ra: riêng tôm sú đã có nguồn thấp hơn 35%. Trường hợp sát ngưỡng như vậy phải được hiển thị là "sát ngưỡng".
- Không thể nói chắc "Đáng" cho ai với dữ liệu hiện tại. Cân phần thật là cách giảm sai số tốt nhất.
- Đây **không** phải đánh giá về nhà hàng.

## 6. Không khuyến khích ăn quá mức

- Người dùng chọn sức ăn (ít / vừa / nhiều); mức gram tương ứng có trần cứng.
- **Vì mọi món đều có giá trị dương, engine luôn có xu hướng lấp đầy sức ăn.** Do đó cần quy tắc dừng: thực đơn dừng khi **giá trị bán lẻ của chính thực đơn đó** (kịch bản cơ sở) đạt giá vé, hoặc khi chạm sức ăn người dùng đã chọn, **điều kiện nào đến trước**. Không dùng điểm hoà vốn trên đường cong lý thuyết để dừng, vì thực đơn Balanced ở mức đó có thể vẫn chưa đủ giá vé.
- Nếu chạm sức ăn mà chưa hoà vốn thì nói rõ là không đạt. Không bao giờ gợi ý ăn thêm để hoà vốn.
- Không dùng từ ngữ thách thức như "đánh bại nhà hàng".
- Điểm đa dạng luôn đi cùng trần, vì đa dạng làm tăng lượng ăn ([Embling 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC7948867)).
- Không tìm thấy mức gram tối đa cho một bữa buffet từ nguồn y tế. Các trần là lựa chọn thiết kế và phải ghi như vậy.

## 7. Giải thích kết quả

| Câu hỏi | Cách tính |
| :--- | :--- |
| Vì sao chọn món này? | Giá trị trên gram, sở thích, phần thứ mấy |
| Vì sao không chọn món kia? | Bị loại do dị ứng, chạm trần, thiếu dữ liệu, hoặc giá trị trên gram thấp hơn |
| Ràng buộc này làm mất bao nhiêu? | Chạy lại không có ràng buộc đó rồi lấy hiệu. **Không áp dụng cho dị ứng** để tránh gợi ý ăn món gây dị ứng |
| Kết quả có chắc không? | So sánh ba kịch bản (giá, khẩu phần, tỷ lệ ăn được); món nào xuất hiện ở cả ba thì ổn định |

## 8. Vấn đáp

Bài tính tay và câu hỏi: [11](11_ORAL_EXAM_PREPARATION.md).
