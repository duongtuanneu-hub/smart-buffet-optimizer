# 11 — Đánh giá lại effort

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu nghiên cứu lịch sử. Ràng buộc quản trị, giới hạn phạm vi và deadline của giai đoạn đầu **hết hiệu lực** (D-26 đến D-29), phần không còn áp dụng đã được lược bỏ (D-37); xem [DECISIONS](../../DECISIONS.md). Phạm vi hiện hành: [Product Scope](../planning/12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Trạng thái: đề xuất, chưa duyệt. Ngày 2026-12-23. Không phải lịch cam kết. Nền: [planning/06](../planning/06_EFFORT_ESTIMATION.md). Người đánh giá là AI, vai Senior Project Manager. **Độ tin cậy: Thấp – Trung bình**, vì dự án chưa có giờ thực tế nào để đối chiếu.

## 1. Kết luận

1. **145 giờ hợp lý cho danh sách việc cũ, nhưng đã thiếu việc.** Cộng việc mới lộ ra, kỳ vọng khoảng **151 giờ**. Muốn chắc khoảng 80% thì cần **167 giờ**, tức gần hết 168 giờ đang có.
2. **Chọn phương án B (Balanced delivery):** phần cam kết của Phase 1B, có AI ở phần dán văn bản. URL và Excel chỉ mở khi đi trước kế hoạch.
3. **Không giữ được cả bốn thứ** (AI local, URL, Excel, ba chế độ) một cách đáng tin: xác suất đủ giờ chỉ khoảng 60% ở nhịp 56 giờ/tuần và 20% ở nhịp 50 giờ/tuần.
4. **Nhịp 50 giờ/tuần không đủ cho B:** khả năng đủ chỉ khoảng 40%. Chọn nhịp này thì phải cắt ngay, không chờ cuối tuần 1.
5. **Không làm hết các đề xuất của sprint.** Làm hết có thể thêm 14–25 giờ (mục 4b).
6. Sprint này giảm **rủi ro** nhiều hơn giảm **giờ**. Chưa trừ giờ nào khỏi kế hoạch.

## 2. Kiểm tra lại 145 giờ

| Kiểm tra | Kết quả |
| :--- | :--- |
| Cộng lại các dòng | Đúng: phần cam kết 145,1; toàn bộ 164,4 |
| Cộng ba kịch bản của phần cam kết | Lạc quan 86,5 · thường gặp 139,5 · bi quan 226 |
| Tính năng nào mới lộ ra trong sprint | Khoảng 6 giờ việc nhỏ lộ ra khi rà kế hoạch (ước lượng, cộng đủ là 5,75): chọn endpoint chính 1; tách giao diện AI thật và bản giả 1; tách tầng API và nghiệp vụ 0,5; sắp xếp schema 0,5; checklist trước PR 1; chạy không cần Ollama và thử README 1; đổi tên nếu AI không đạt 0,25; hai việc quản trị cũ không còn cần 0,5; I2 thêm 0,3 giờ cho bộ luật ([02](02_LOCAL_AI_DEEP_DIVE.md)) |
| URL (I3) | Tính lại từng việc con: 7,7 giờ, gần như không đổi ([01](01_WEBSITE_EXTRACTION_DEEP_DIVE.md)) |

Cộng 6,3 giờ vừa lộ ra, phần cam kết thành khoảng **151 giờ** kỳ vọng. Một phần của 6 giờ này có thể đã nằm trong giờ tích hợp (G6), nên đây là cách tính thận trọng.

### Mô phỏng rủi ro

**Đọc bảng cho đúng:** các phần trăm chỉ đúng nếu ba mức O/M/P đúng. Chúng cho biết *phạm vi nào rủi ro hơn*, không phải lời hứa. Người mới thường ước lượng thấp, nên thực tế có thể xấu hơn.

Mỗi việc lấy ngẫu nhiên giữa mức lạc quan và bi quan, 8.000 lần. Giả định các việc **trễ cùng nhau một phần**, vì cùng một người làm. Cách tính: giờ mỗi việc = trung bình của một lần rút độc lập (phân bố beta-PERT) và một lần rút theo hệ số trễ chung (phân bố tam giác). **Đã cộng 6,3 giờ việc mới** như một số cố định.

| Phạm vi | Kỳ vọng | 50% đủ | 80% đủ | 90% đủ | Vừa 168 giờ | Vừa 150 giờ |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Không AI | 138 | 140 | 152 | 159 | trên 95% | khoảng 75% |
| **Cam kết Phase 1B** | **151** | **153** | **167** | **175** | **khoảng 80%** | **khoảng 40%** |
| + Excel | 154 | 156 | 170 | 178 | khoảng 75% | khoảng 35% |
| + Excel + URL | 162 | 164 | 180 | 187 | khoảng 60% | khoảng 20% |
| Toàn bộ, thêm AI món lạ | 171 | 173 | 189 | 198 | khoảng 40% | dưới 10% |

Phần trăm đã làm tròn 5%. Nếu **không** cộng 6,3 giờ thì phần cam kết là 89% (168 giờ) và 57% (150 giờ).

**Phát hiện quan trọng nhất:** nhịp 50 giờ/tuần được đề xuất ở Phase 1B thấp hơn cả giờ kỳ vọng.

## 3. Tách giờ theo loại công việc

Đây là cách **chia lại** 145 giờ theo phán đoán, không phải giờ cộng thêm và không khớp một–một với các mã việc ở planning/06 (ví dụ một phần G4, G5 nằm ở dòng đọc hiểu và tài liệu).

| Loại | Giờ của bạn (tuần 1–3) | Ghi chú |
| :--- | :--- | :--- |
| Học | 16 | Đúng bằng G1; việc học khi làm tính năng nằm ở các dòng dưới |
| Viết code và sửa nháp của Claude | 45 | – |
| Đọc hiểu, review, PR | 31 | Phần dễ bị đánh giá thấp nhất |
| Kiểm thử, thử trên `/docs` | 25 | – |
| Dữ liệu và spike | 13 | Cân nhắc, đọc nguồn, chạy model |
| Tài liệu, API Spec, kế hoạch, báo cáo | 15 | G2 và G3 |
| **Tổng** | **145** | |
| Buffer | 23 | 168 − 145 |

**Phần Claude làm** (viết nháp, chạy script, review) không cộng vào 145 giờ. Nó chạy trong lúc bạn làm việc khác, và mỗi tính năng chỉ tốn vài phút. Nút thắt là bạn đọc, hiểu và kiểm tra. Vì vậy chạy nhiều agent song song **không** làm 145 giờ giảm theo.

**Thời gian trôi qua (elapsed):** 3 tuần dù chỉ cần 145 giờ công. Trong lúc chờ duyệt API Spec có thể làm dữ liệu, spike AI, học, tức khoảng 33 giờ (G1, G4, G5). Chờ quá khoảng 4 ngày làm việc là hết việc không phụ thuộc.

## 4. Giữ được bao nhiêu thứ cùng lúc?

| Thành phần | Giờ | Giá trị cho bạn | Đánh giá |
| :--- | :--- | :--- | :--- |
| Ba chế độ (C10) | 5,3 | Đã chốt ở D-03, dễ demo | Giữ |
| AI local (I0 + I2) | 13,2 | Điều kiện để dùng chữ "AI-powered" | Giữ, tối đa hai ngày |
| Excel (C11) | 3,2 | Thấp: CSV làm được cùng việc | Mở đầu tiên **chỉ khi** không theo đuổi URL |
| URL (I3) | 7,7 | Trực quan khi demo; không chứng minh AI | Có điều kiện |

Bạn từng nói chưa hài lòng với việc chỉ copy và dán. Nếu URL quan trọng hơn Excel, cách đổi rẻ nhất: **bỏ Excel, thanh trượt sở thích, phần sửa và xóa** (khoảng 6,7 giờ, trong đó Excel vốn ngoài phần cam kết), làm URL cho **chỉ Cửu Vân Long** (7,2 giờ). Phần cam kết khi đó tăng khoảng 3,7 giờ, thành khoảng **155 giờ** (đã cộng việc mới). Trước đóng băng chỉ còn khoảng 2 giờ, nên cách này chỉ vừa khi đi trước kế hoạch hoặc bỏ thêm một mục.

## 4b. Đề xuất của sprint tốn thêm bao nhiêu?

Ước lượng của reviewer độc lập, **tin cậy thấp**. Mới có 6,3 giờ được tính vào kế hoạch, và một phần có thể trùng với giờ tính năng.

| Đề xuất | Giờ thêm | Khuyên |
| :--- | :--- | :--- |
| Năm trang thật, vùng xám, trang dự phòng | 2–4 | Giữ ba trang chấm; vùng xám coi là trượt |
| Bộ luật ba mức, chế độ lai | 2–4 | Luật hai mức; hoãn chế độ lai |
| `product_form` | 1–1,5 | Hoãn; ghi câu "tính theo giá hàng sống" |
| `cap_group` và 15 nhóm món | 1–2 | Dùng một bộ nhóm cho cả hai việc |
| L1–L4 và các GAP mức Cao | 2–4 | Giữ L1, L2, L4, GAP-03, GAP-09 |
| Hai nhà hàng mẫu, `summary`, ví dụ sẵn, `/docs` khi mất mạng | 2–3 | Giữ ba thứ đầu; mất mạng thì phát mạng từ điện thoại |
| So sánh hạng vé, xem bảng giá, `/health` | 1,5–2,5 | Hoãn |
| Đọc và bảo trì khoảng 80 kịch bản test | 2–4 | Giữ các ca chính |
| **Tổng** | **14–25** | Theo cột "Khuyên" còn khoảng 5–8 |

Nếu phần 5–8 giờ này nằm **ngoài** 6,3 giờ đã tính thì khả năng vừa 168 giờ của B giảm còn khoảng 70%.

## 5. Ba phương án

| | A. Safe | **B. Balanced (đề xuất)** | C. Maximum WOW |
| :--- | :--- | :--- | :--- |
| Gồm | Core, độ nhạy, nên hỏi gì; dán văn bản tách bằng **luật** | A + **AI** đọc văn bản dán vào | B + URL + Excel |
| Kỳ vọng | Khoảng 137 giờ (132 + 5 cho bộ luật và bước dán) | 145 giờ | 156 giờ |
| Cộng việc mới lộ ra | 143 | 151 | 162 |
| Vừa 168 giờ (đã tính việc mới lộ ra) | Trên 90% [suy ra] | Khoảng 80% | Khoảng 60% |
| Demo tối thiểu hoàn chỉnh | Một vé, ba người, ba chế độ, giải thích, tự nêu điểm yếu | Như A, thêm AI sắp trang lộn xộn | Như B, thêm dán URL |
| Chữ "AI-powered" | **Không được dùng** (D-14) | Được, nếu qua ngưỡng | Được, nếu qua ngưỡng |
| Đụng quyết định nào | D-12: không còn AI | D-02: phải chấp nhận URL và Excel có thể không có | Không, nhưng dễ trễ đóng băng |

5 giờ ở phương án A là ước lượng mới, chưa phân tích chi tiết.

**Vì sao chọn B:** đạt D-12, còn chỗ cho trễ, và **hạ xuống A được bất kỳ lúc nào** mà không bỏ phí việc đã làm, vì bộ luật cũng là phương án dự phòng của AI. C chỉ nên là kết quả của việc đi nhanh hơn dự kiến.

**So với lịch đóng băng (hết ngày 5 tuần 3):** kế hoạch cũ còn khoảng 8 giờ trống trước mốc này. Trừ 6 giờ việc mới lộ ra thì còn khoảng 2 giờ. Vì vậy ở kế hoạch chuẩn, **không mục có điều kiện nào vừa**, kể cả Excel.

### Điểm quyết định

| Khi nào | Nếu | Thì |
| :--- | :--- | :--- |
| Cuối tuần 1 | Giờ thực tế ÷ kỳ vọng trên 1,05 | Bỏ hẳn mục có điều kiện, cắt nhỏ theo planning/06 |
| Hết ngày 2 tuần 3 | AI không đạt, hoặc chưa đủ trang để chấm | Dùng bộ luật, bỏ chữ "AI-powered", **hỏi chủ dự án** vì đụng D-12. Mặc định không chuyển sang I1: cần thêm 5,3–8,7 giờ chưa có trong kế hoạch |
| Sau khi I2 đã merge | Còn ít nhất 10 giờ trước đóng băng | Mở **một** mục: URL hoặc Excel |

Tuần 1 chủ yếu là học và viết Spec, nên tỷ lệ giờ tuần 1 chỉ dùng để cắt bớt, không dùng để mở thêm.

## 6. Sprint này tiết kiệm được gì?

**Không trừ giờ nào khỏi kế hoạch**, vì mọi file đều cần bạn đọc và kiểm tra lại, và chưa có số đo.

| Đã chuẩn bị | Việc sẽ bớt | Có thể giảm (chưa chứng minh) | Vẫn phải làm |
| :--- | :--- | :--- | :--- |
| Bộ dữ liệu AI, protocol | Một phần G5, I0 | 1–2 giờ | Rà nhãn; gán nhãn ba trang thật |
| Test vectors | Một phần C7, C8 | 1–2 giờ | Hiểu từng đáp án |
| Bảng giá có nguồn | Một phần G5 | 1–3 giờ | Mở lại từng link, cân phần ăn |
| Nháp API, business rules, QA | Một phần G2 | 1–3 giờ | Viết lại thành API Spec, PO review |
| Kịch bản demo | Tuần 4 | 1 giờ | Tập nói |

Cách kiểm chứng: ghi giờ thật của G2 và G5, so với 10,3 và 12,2 giờ. Đồng thời, đọc hết `docs/sprint/` cũng tốn giờ: chỉ nên đọc [bản tóm tắt](13_SPRINT_EXECUTIVE_SUMMARY.md) trước, các file khác mở khi cần.

## 7. Rủi ro lớn nhất của kế hoạch

1. **56 giờ mỗi tuần, không ngày nghỉ, trong ba tuần.** Mất một ngày là mất 8 giờ, hơn một phần ba buffer.
2. **Chờ duyệt API Spec.** Không có giờ công nhưng đẩy lùi lịch.
3. **Quá nhiều tài liệu so với code.** Đã có hơn 30 file tài liệu và chưa có dòng code nào. Từ Phase 2 nên ngừng viết thêm tài liệu, trừ thứ thật sự cần.
