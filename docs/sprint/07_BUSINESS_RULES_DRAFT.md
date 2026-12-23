# 07 — Business Rules (DRAFT)

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu lịch sử, nội dung bên dưới giữ nguyên. Dự án nay là sản phẩm cá nhân độc lập: các ràng buộc quản trị, yêu cầu phê duyệt bên ngoài, giới hạn chỉ làm Backend và deadline cũ **hết hiệu lực** (D-26 đến D-29 trong [DECISIONS](../../DECISIONS.md)). Phạm vi hiện hành: [Product Scope](../planning/12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

> **BẢN NHÁP. Chưa được giảng viên duyệt, chưa được chủ dự án duyệt.** Tài liệu này gom lại quy tắc đã có, không tạo quyết định mới. Ngày: 2026-12-23.

Endpoint (E): [06](06_API_CANDIDATES_DRAFT.md). Test (IT, ER, AL): [08](08_QA_TEST_CATALOG.md). Test thuật toán (TV) và lỗ hổng L1–L4: [05](05_ALGORITHM_VALIDATION.md).

**Cách đọc cột "Trạng thái":** `D-xx` là phần **nguyên tắc** đã được xác nhận trong [DECISIONS.md](../../DECISIONS.md). `P-xx` là phần **chi tiết** đang chờ duyệt. Quy tắc ghi cả hai thì nguyên tắc đã chốt, con số hoặc cách làm thì chưa.

Viết tắt nguồn: R04, R05 là research/04, research/05; PL03, PL04, PL05 là planning/03, 04, 05. Ví dụ số dùng case study 9 nguyên liệu, 450 g, giá thực trả 675.000đ, nếu không ghi khác.

## 1. Giá vé và giá trị món

| ID | Quy tắc | Ví dụ số | Nguồn | Trạng thái |
| :--- | :--- | :--- | :--- | :--- |
| BR-01 | Giá thực trả = giá niêm yết × (1 + phụ thu) × (1 + thuế) | 625.000 × 1,10 × 1,08 = 742.500đ | PL03 mục 3 | Chờ P-17 |
| BR-02 | Mọi so sánh dùng giá thực trả, không dùng giá niêm yết. So bằng số chưa làm tròn | 674.600đ không đạt vé 675.000đ | PL03; 05 mục 10 | Chờ P-17 |
| BR-03 | Giá trị một phần = giá/kg × khối lượng **mua** (gồm vỏ, xương) | Ghẹ: 769.000 × 0,125 = 96.125đ | R05 mục 5 | D-15; công thức chờ P-08 |
| BR-04 | Khối lượng ăn được = khối lượng mua × tỷ lệ ăn được, làm tròn 5 g, nửa thì lên. Tỷ lệ không quá 100% | Ghẹ: 125 × 35% = 43,75 → 45 g | R04 mục 5 | Chờ P-10, L4 |
| BR-05 | Ba kịch bản đổi cùng lúc giá, khối lượng, tỷ lệ ăn được: thận trọng × 0,65; 0,75; 1,25; lạc quan × 1,5; 1,25; 0,8 | Ghẹ: 46.861 / 96.125 / 180.234đ | R04 mục 5 | D-15; hệ số chờ P-17 |
| BR-06 | Thiếu giá hoặc khối lượng thì ghi "chưa có dữ liệu", không ghi 0đ | Món lạ: các số là null | PL04 C5 | D-05 |
| BR-07 | Mỗi giá có URL, ngày, mức tin cậy. Khối lượng mặc định theo nhóm luôn là "giả định", tin cậy Thấp | Ghẹ 125 g: giả định | PL04 C5 | D-05 |
| BR-08 | AI không tạo giá. Nguyên liệu do AI gợi ý chỉ được tra giá sau khi người dùng xác nhận | – | PL04 C5, I1 | Chờ P-11 |

## 2. Phân loại món cho một người

Xét theo thứ tự trên xuống. Mỗi món thuộc đúng một nhóm.

| ID | Quy tắc | Ví dụ | Nguồn | Trạng thái |
| :--- | :--- | :--- | :--- | :--- |
| BR-09 | **Loại hẳn:** món "không ăn", hoặc món **có** chất người đó dị ứng | Dị ứng giáp xác: tôm, ghẹ, cua | PL03 | D-16; chi tiết P-17 |
| BR-10 | **K:** nhà hàng trả lời "không biết". Loại trong lần này, chỉ đếm để ghi chú | Sáu món K, vé 675.000đ: hiện ra "Không đáng" | PL03 | Chờ P-17, L2 |
| BR-11 | **U:** thiếu giá hoặc khối lượng, kể cả khi cũng chưa rõ dị ứng | Thiếu cả hai thì là U, không phải B | PL03 | Chờ P-17 |
| BR-12 | **B:** có giá trị, còn ít nhất một nhóm dị ứng đã khai chưa được xác nhận | Khai 2 nhóm, mới xác nhận 1: vẫn là B | PL03 | D-16; chi tiết P-17 |
| BR-13 | **A:** có giá trị, và người đó không khai dị ứng hoặc món đã được xác nhận cho **mọi** nhóm đã khai | Chỉ A được dùng cho con số hiển thị | PL03 | D-16; chi tiết P-17 |

## 3. Kết luận vé

Đây là quy tắc **hiện tại** của PL03. L1–L4 chỉ là đề xuất sửa.

| ID | Quy tắc | Ví dụ số | Nguồn | Trạng thái |
| :--- | :--- | :--- | :--- | :--- |
| BR-14 | Giá vé trần = giá trị cao nhất trong sức ăn khi ăn theo Max Value, tính cho ba kịch bản | 426.099 / 793.275 / 1.487.391đ | PL03 | D-15; chờ P-17 |
| BR-15 | Đếm số kịch bản có giá trần ≥ giá thực trả: 3 Đáng, 2 Nghiêng về đáng, 1 Nghiêng về không đáng, 0 Không đáng | 2/3 → Nghiêng về đáng | PL03 | D-19; tiêu chí P-17 |
| BR-16 | Bước 1: hạng vé chưa có món → "Chưa đủ dữ liệu". Bước 2: có món nhưng A, B, U, K rỗng → "Không đáng", lý do "không còn món nào sau khi loại trừ" | – | PL03 | Chờ P-17 |
| BR-17 | Bước 3: tính trên A. "Đáng" thì trả luôn | Vé 420.000đ: 3/3 | PL03 | Chờ P-17 |
| BR-18 | Bước 4: có B thì tính lại trên A + B. Khác kết luận → "Chưa đủ dữ liệu" kèm câu nên hỏi | Dị ứng giáp xác, mới xác nhận ốc: A 0/3, A + B 1/3 | PL03 | Chờ P-17 |
| BR-19 | Bước 5: có U thì cần ≥ 70% món trong A + B + U có giá trị **và** A lấp được ≥ 80% sức ăn | 7/9 = 78% đạt; 6/9 = 67% không đạt | PL03 | Chờ P-17 |
| BR-20 | Bước 6: trả kết luận của bước 3. U hoặc K không rỗng thì phải ghi "chưa tính N món, kết luận có thể cao hơn" | Thiếu giá ghẹ: 1/3, kèm ghi chú 1 món | PL03 | Chờ P-17, L1 |
| BR-21 | Không hiển thị bất kỳ con số nào từ lần tính A + B | – | PL03 | Chờ P-17 |
| BR-22 | "Sát ngưỡng" khi giá trần ở bất kỳ kịch bản nào lệch giá thực trả không quá 5% | 672.758đ so với 675.000đ: lệch 0,3% | PL03 | Chờ P-17 |
| BR-23 | Điểm hoà vốn là mức gram nhỏ nhất đạt giá thực trả. Thực đơn vừa đủ là thực đơn ở mức đó, chỉ có ở Max Value | 360 g, 677.175đ | PL03 | Chờ P-17 |
| BR-24 | So hai hạng vé bằng `giá trần cơ sở − giá thực trả`. Một hạng "Chưa đủ dữ liệu" thì không so | 118.275 so với 50.775đ | PL03 | Chờ P-17 |
| BR-25 | Luôn kèm câu "chỉ xét giá trị nguyên liệu, nếu ăn theo Max Value" và chênh lệch của từng chế độ | +118.275 / −39.896 / −11.188đ | PL03; PL04 C8 | D-15; chi tiết P-17 |

## 4. Dị ứng và riêng tư

| ID | Quy tắc | Ví dụ | Nguồn | Trạng thái |
| :--- | :--- | :--- | :--- | :--- |
| BR-26 | Món chưa xác nhận đủ mọi nhóm đã khai không xuất hiện trong thực đơn nào, ở mọi chế độ | – | PL04 C6 AC5 | **D-16** |
| BR-27 | Chỉ người dùng xác nhận được "không ghi nhận". Xác nhận gắn với nhà hàng + món + **một** nhóm, kèm ngày | Xác nhận giáp xác không có tác dụng với nhuyễn thể | PL04 C6 AC6 | D-16; chi tiết P-17 |
| BR-28 | Đổi tên, đổi nguyên liệu hoặc import lại thì xác nhận cũ mất hiệu lực | – | PL04 C6 AC7 | Chờ P-17, GAP-09 |
| BR-29 | Không cho xác nhận "không ghi nhận" khi tên món đã cho thấy **có** chất đó | "Ghẹ hấp" với giáp xác → 409 | PL04 C6 AC8 | Chờ P-17 |
| BR-30 | Không dùng từ "an toàn" cho dị ứng. Luôn nhắc hỏi nhà hàng và nguy cơ nhiễm chéo | – | PL04 | D-16; câu chữ chờ duyệt |
| BR-31 | Dị ứng của người ăn chỉ nằm trong thân request. Không vào database, log, URL, câu lệnh AI hay nội dung lỗi | Lỗi 422 không có trường `input` | PL04 C6 AC4 | Chờ P-19 |

## 5. Ba chế độ, giải thích, độ nhạy

| ID | Quy tắc | Ví dụ số | Nguồn | Trạng thái |
| :--- | :--- | :--- | :--- | :--- |
| BR-32 | Cả ba chế độ tuân thủ sức ăn, số phần tối đa của món trong hạng vé, trần 250 g mỗi nhóm | – | R04 | D-03; số chờ P-10, GAP-18 |
| BR-33 | Max Value dùng giá trị bán lẻ thuần, không có hệ số | 793.275đ | PL03 | D-03; chờ P-10, GAP-01 |
| BR-34 | Balanced: phần thứ k nhân 0,6^(k−1), rau ≥ 80 g. Không đủ rau thì bỏ mức tối thiểu và cảnh báo | 635.104đ, 80 g rau | R04; PL04 C10 | D-03; số chờ P-10 |
| BR-35 | Personalized: nhân (sao/3)^s và 0,8^(k−1). Mặc định 3 sao | 663.812đ khi s = 1 | R04 | D-03; số chờ P-10 |
| BR-36 | Giá trị bán lẻ và điểm tối ưu là hai trường khác tên, không trộn | Balanced: 635.104đ, điểm khoảng 500.142 | PL04 C10 AC5 | Chờ P-10 |
| BR-37 | Không gợi ý ăn thêm để hoà vốn. Không đạt thì nói không đạt | Dị ứng giáp xác: không đạt | PL03; R04 mục 6 | Chờ P-17 |
| BR-38 | Món không được chọn có đúng **một** lý do, lấy lý do đầu tiên theo thứ tự 1–7 ở C9 AC2. Không tính số tiền giảm cho lý do dị ứng | Tôm: lý do 7, giảm 24.352đ | PL04 C9 | Chờ P-17 |
| BR-39 | Độ nhạy: biên thay đổi của **mọi** giá làm đổi kết luận, và ba con số ảnh hưởng nhất khi đổi ±25%. Không gọi là xác suất | −14,9% / +58,4%; giá ghẹ đứng đầu | PL04 I4 | Chờ P-08 |
| BR-40 | Hỏi trước món trong B làm giá trần cơ sở tăng nhiều nhất. Dừng khi hết "Chưa đủ dữ liệu" | Ốc hương → cá hồi → ngao → dừng | PL03; PL04 I5 | Chờ P-17, GAP-08 |

## 6. Nhập dữ liệu, AI, URL, sức ăn

| ID | Quy tắc | Ví dụ | Nguồn | Trạng thái |
| :--- | :--- | :--- | :--- | :--- |
| BR-41 | Mọi nguồn đều ra bản xem trước, không lưu. Khi xác nhận thì kiểm tra lại từ đầu. Xác nhận hai lần không tạo món trùng | – | PL04 C3 | Chờ P-08, P-12 |
| BR-42 | Dòng lỗi không chặn dòng đúng. Mỗi lỗi có số dòng, tên cột, lý do | 10 dòng, 3 lỗi → 7 món và 3 lỗi | PL04 C3 | Chờ P-08 |
| BR-43 | Từ điển chạy trước. Khớp không dấu đủ để **cảnh báo dị ứng**. Món chỉ chứa tên nguyên liệu như một phần thì không được định giá theo nguyên liệu đó | "Cháo tôm hùm": có cảnh báo, không có giá tôm hùm | PL04 C4 | Chờ P-08 |
| BR-44 | AI chỉ trả số dòng và nhãn trong danh sách cho trước. Tên món lấy từ dòng gốc. AI chỉ thêm được cảnh báo, không gỡ được. AI hỏng thì tách mỗi dòng một món. **Đề xuất chờ duyệt** ở [03](03_AI_BENCHMARK_PROTOCOL.md) mục 5–6: dùng **bộ luật** thay cho cách này | "Ghe hấp sả" giữ nguyên chữ | PL05 mục 3 | Chờ P-11; D-14 cho chữ "AI-powered" |
| BR-45 | URL: chỉ tên miền trong danh sách, so khớp chính xác, tắt chuyển hướng, tôn trọng `robots.txt` và điều khoản | `cuuvanlong.com.evil.vn` bị từ chối | PL04 I3 | Chờ P-12 |
| BR-46 | Sức ăn mặc định 300 / 450 / 650 g hoặc nhập số, ghi rõ là giả định | – | R05; PL04 C6 | D-18; số và khoảng chờ duyệt |

## 7. Validation rules

| ID | Trường | Quy tắc | Khi sai |
| :--- | :--- | :--- | :--- |
| VR-01 | `list_price` | Số nguyên > 0 | 422 |
| VR-02 | `surcharge_percent`, `tax_percent` | 0–100. Gửi 8 nghĩa là 8%, không phải 0,08 | 422 |
| VR-03 | Tên nhà hàng, hạng vé, món | Bỏ khoảng trắng hai đầu, chuẩn hóa Unicode NFC, không rỗng | 422 |
| VR-04 | `purchased_weight_g` | > 0 hoặc null | 422; dòng lỗi khi import |
| VR-05 | `max_portions` | Số nguyên ≥ 1 | 422; dòng lỗi khi import |
| VR-06 | `capacity_g` | 200–900 (đề xuất, GAP-13) | 422 |
| VR-07 | `stars`, `preference_strength` | 1–5; 0–2 | 422 |
| VR-08 | `allergen_groups` | Thuộc 14 nhóm, bỏ giá trị trùng | 422, không lặp lại giá trị |
| VR-09 | `dish_id` trong hồ sơ | Phải thuộc hạng vé đang xét | 422 |
| VR-10 | File | ≤ 2 MB, ≤ 500 dòng, đủ tiêu đề cột, đúng định dạng, nhận BOM | 413, 415 hoặc 422 |
| VR-11 | Văn bản dán vào | 1–20.000 ký tự | 422 kèm hướng dẫn chia nhỏ |
| VR-12 | `url` | HTTP/HTTPS, cổng mặc định, không tên đăng nhập, không phải IP, đúng tên miền trong danh sách | 422, không gửi request nào |
| VR-13 | Hạng vé trong `tiers` | Phải thuộc nhà hàng đang import | 422 |

Nếu một món "không ăn" cũng được chấm sao thì BR-09 thắng: món bị loại, số sao bị bỏ qua.

## 8. Mâu thuẫn và chỗ hở trong tài liệu cũ

### Đã phân tích ở tài liệu 05

| ID | Tóm tắt | Ảnh hưởng tới API và test |
| :--- | :--- | :--- |
| **L1** | Thiếu giá một món quan trọng là kết luận đảo chiều (TV-42) | Trường `is_minimum`; IT-14 |
| **L2** | Mọi món đều "không biết" thì ra "Không đáng" (TV-43). **Đề xuất:** K đã có giá thì tính lại trên A + B + K; khác kết luận thì "Chưa đủ dữ liệu". K thiếu giá thì coi như U. Không đếm K vào độ phủ (TV-53, TV-54) | BR-10, BR-18, BR-21; trường `insufficient_reasons`; AL-11, AL-20, AL-21 |
| **L3** | Thiếu quy tắc chọn khi nhiều thực đơn bằng nhau (TV-11, TV-12) | So giá trị, không so tên món |
| **L4** | Phần rất nhẹ thành 0 gram (TV-21) | BR-04 |

**L1 và L2 đi cùng nhau.** Bản L2 mới bắt được cả trường hợp chỉ **một** món đáng tiền là K, vì nó xét ảnh hưởng tới kết luận chứ không đếm món. Còn hai điểm cần chốt khi duyệt:

- **Câu chữ:** nếu tính lại với K mà kết luận không đổi, thì kết luận đã chắc đối với các món đó. TV-54 (vé 2.000.000đ) là "Không đáng" dứt khoát. Đề xuất: "ít nhất" và "chưa thấy đáng" của L1 chỉ dùng khi còn món **thiếu giá**; với K đã có giá thì chỉ ghi chú số món và nói giá trần có thể cao hơn.
- **Vừa có B vừa có K:** hỏi hết món B vẫn có thể vướng vì K. Khi đó phải nêu lý do "nhà hàng không trả lời được", không hứa "hỏi xong là có kết luận".

### Phát hiện thêm

| ID | Chỗ hở | Mức | Đề xuất (chờ duyệt) |
| :--- | :--- | :--- | :--- |
| GAP-01 | R04 gợi ý Max Value có r ≈ 0,9; PL03 nói dùng giá trị thuần. Với case study cả hai ra cùng thực đơn 793.275đ nên test case study **không** phát hiện được sai khác | Cao | Theo PL03. TV-52 bắt được lỗi này: đúng là 200, nhân nhầm 0,9 thì ra 195 |
| GAP-02 | Bước 3 trả "Đáng" ngay nên bỏ qua ghi chú ở bước 6, trong khi C8 AC3 yêu cầu luôn có ghi chú khi còn món chưa tính. TV-41 đang chờ đợi có ghi chú 4 món | Trung bình | Gắn ghi chú ở **mọi** đường trả kết quả |
| GAP-03 | Còn món B nhưng kết luận không đổi thì không có ghi chú nào. Sau khi hỏi ba món, giá trần hiện 434.250đ, còn xác nhận hết là 451.869đ. Khi chưa xác nhận món nào và vé quá đắt, màn hình có thể hiện "Không đáng, giá trần 0đ" (TV-35) | Cao | Thêm ghi chú "còn N món chưa xác nhận, giá trần có thể cao hơn". Kết luận vẫn đúng |
| GAP-04 | Bước 5 đo độ lấp đầy chỉ trên A. Nếu A ít vì chưa xác nhận dị ứng, hệ thống lại báo "thiếu giá trị món" | Trung bình | Thông báo nêu đúng nguyên nhân: thiếu xác nhận, thiếu giá, hoặc cả hai |
| GAP-05 | Danh sách 7 lý do ở C9 không có lý do cho món K | Thấp | Dùng lý do 3, đổi câu thành "đã hỏi, nhà hàng không biết" |
| GAP-06 | C9 không có lý do cho món nặng hơn sức ăn còn lại hoặc chạm số phần tối đa | Thấp | Gộp vào lý do 7, vì món đã đạt số phần tối đa là món **được chọn** |
| GAP-07 | R04 gắn từng mức với kịch bản cụ thể, PL03 chỉ đếm. Hai cách chỉ giống nhau khi thận trọng ≤ cơ sở ≤ lạc quan. Ngoại lệ có thật: một món nặng 310 g, sức ăn 300 g, thì kịch bản cơ sở không ăn được phần nào nhưng thận trọng (khoảng 233 g) lại ăn được | Thấp | Giữ cách đếm. Báo lỗi dữ liệu khi một phần nặng hơn sức ăn |
| GAP-08 | Thứ tự hỏi: xếp một lần hay tính lại sau mỗi món? Ba món đầu giống nhau, từ món thứ tư thì khác (mực so với sườn) | Thấp | Mỗi lần gọi E13 xếp theo các món đã xác nhận **lúc đó** |
| GAP-09 | C3 AC3 nói xác nhận hai lần không tạo món trùng. C6 AC7 nói import lại thì mất xác nhận dị ứng. Vậy bấm nhầm hai lần có mất xác nhận không? Trùng tên thì cập nhật hay bỏ qua? | **Cao** | Nội dung giống hệt: giữ nguyên, giữ xác nhận. Có khác tên hoặc nguyên liệu: cập nhật và xóa xác nhận |
| GAP-10 | "Không ăn" khai theo nguyên liệu hoặc nhóm không bắt được món mà từ điển trả "không rõ" | Trung bình | Kèm cảnh báo liệt kê món chưa phân loại. Không loại tự động, vì đây là sở thích, không phải dị ứng |
| GAP-11 | C5 AC1 nói mỗi giá trị có ba mức; R04 tạo ba mức bằng hệ số chung; R05 mục 6 lại lưu giá thấp – cơ sở – cao riêng | Trung bình | Bản đầu dùng hệ số chung (BR-05), chỉ lưu giá cơ sở |
| GAP-12 | C9 không nói giải thích cho chế độ nào. Mỗi chế độ có danh sách món không chọn khác nhau | Trung bình | Chỉ giải thích một chế độ mỗi lần gọi, mặc định Max Value |
| GAP-13 | C6 AC1 nói "khoảng cho phép" nhưng không có số | Trung bình | 200–900 g, là lựa chọn thiết kế, không có nguồn y tế |
| GAP-14 | R04 mục 6 nói thực đơn dừng khi đạt giá vé, áp dụng cho mọi chế độ. PL03 tách thành thực đơn tối đa và thực đơn vừa đủ | Trung bình | Theo PL03 |
| GAP-15 | "Có thể có" chất gây dị ứng: người dùng có được xác nhận "không ghi nhận" không? C6 AC8 chỉ cấm khi **có** | Trung bình | Cho phép, vì đây là lúc cần hỏi nhà hàng |
| GAP-16 | Khi A rỗng, giá trần tạm tính là 0đ hay để trống? | Thấp | Để null và ghi "chưa có món nào được xác nhận" |
| GAP-17 | Không quy tắc nào nói giá là của hàng **sống, hấp sẵn, ướp đá hay đông lạnh**. Theo 05 mục 6b, nếu ghẹ và cua là hàng hấp sẵn thì giá trần cơ sở còn khoảng 565 nghìn (549 nghìn khi tôm cũng là hàng ướp đá) và kết luận 450 g đảo thành "Nghiêng về không đáng" | **Cao** | Thêm trường `product_form`; không biết thì ghi rõ "tính theo hàng sống" cạnh kết luận |
| GAP-18 | Trần 250 g mỗi nhóm dùng nhóm nào? Dữ liệu mới có 15 nhóm món; dùng thẳng thì thịt bị tách làm bốn, trần thịt tăng từ 250 g lên 1.000 g (03 mục 6) | Trung bình | Tách `cap_group` (cho engine) khỏi nhóm món (để hiển thị). Lọc dị ứng không dựa vào nhóm nào trong hai nhóm này |

**Lưu ý dữ liệu, không phải lỗi:** thêm 2 món rau thì người dị ứng cả giáp xác và nhuyễn thể có giá trần cơ sở 230.207đ, thay vì 227.007đ ở case study 9 nguyên liệu. Kết luận không đổi. Test phải ghi rõ dùng bộ 9 hay 11 món.

## 9. Cần chủ dự án quyết định trước khi viết code

Theo thứ tự ảnh hưởng: L1, L2, GAP-17, GAP-03, GAP-09, GAP-18, GAP-02, GAP-01. Các mục còn lại có thể chốt cùng P-10 và P-17.
