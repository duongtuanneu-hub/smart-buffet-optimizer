# 11 — Phạm vi Maximum WOW

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu lịch sử, nội dung bên dưới giữ nguyên. Dự án nay là sản phẩm cá nhân độc lập: các ràng buộc quản trị, yêu cầu phê duyệt bên ngoài, giới hạn chỉ làm Backend và deadline cũ **hết hiệu lực** (D-26 đến D-29 trong [DECISIONS](../../DECISIONS.md)). Phạm vi hiện hành: [Product Scope](12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Ngày 2026-12-23. **Các chức năng trong bảng ở mục 1 đã được chủ dự án chọn** (D-21 đến D-25 trong [DECISIONS](../../DECISIONS.md)). Phần diễn giải dưới bảng, giờ, thứ tự cắt và điều kiện là **đề xuất, chưa duyệt**. Phạm vi chỉ thành chính thức khi giảng viên duyệt API Spec (P-07).

Tài liệu này thay phần phạm vi và tổng giờ ở [03](03_MVP_PRIORITIZATION.md), [06](06_EFFORT_ESTIMATION.md), [10](10_PHASE_1B_EXECUTIVE_SUMMARY.md) và [sprint/11](../sprint/11_EFFORT_REASSESSMENT.md). Các tài liệu đó giữ nguyên làm lịch sử.

## 1. Phạm vi đã chọn

| Chức năng | Mã | Trạng thái |
| :--- | :--- | :--- |
| FastAPI Backend, nhà hàng và menu | C1, C2 | Trong MVP |
| Nhập tay, CSV | C2, C3 | Trong MVP |
| Quy hoạch động; Max Value, Balanced, Personalized | C7, C10 | Trong MVP |
| Hoà vốn, độ nhạy giá, giải thích | C8, I4, C9 | Trong MVP |
| AI local xử lý menu tiếng Việt; AI lấy menu từ văn bản dán vào | I0, I2 (I1 chưa rõ, P-26) | Trong MVP; **giữ hay bỏ sau benchmark** |
| Tự lấy menu từ URL của 1–2 website được hỗ trợ | I3 | Trong MVP |
| Thanh trượt sở thích (độ mạnh), vẫn giữ số sao từng món | C10 | Cắt được nếu cần |
| Import Excel | C11 | **Ngoài MVP** |

Từ điển món (C4), giá trị tham chiếu (C5) và dị ứng (C6) không có tên trong danh sách, nhưng engine cần chúng và D-15, D-16 đã chốt, nên người viết vẫn để trong kế hoạch.

**Khác với phương án C ở sprint/11:** bản cũ có cả Excel.

**Người viết hiểu là ngoài phạm vi:** URL bất kỳ, đọc ảnh, nhóm nhiều người.

**Cần bạn làm rõ (P-26):** "AI local xử lý menu tiếng Việt" ở đây được hiểu là AI đọc văn bản dán vào (I2). Nếu bạn muốn cả AI phân loại món lạ (I1) thì thêm 5,3 giờ (embedding) đến 8,7 giờ (LLM). Buffer còn 3,6 đến 0,2 giờ, và không kịp trước đóng băng. Estimate dưới đây chưa tính I1.

**Chưa được nhắc tới, cần bạn xác nhận (P-24, P-25):** "nên hỏi nhà hàng món nào" (I5), so sánh hai hạng vé, sửa và xóa món. Estimate dưới đây **vẫn tính cả ba**, vì chưa có lệnh cắt.

## 2. Tổng giờ

| Khoản | Giờ kỳ vọng | Nguồn |
| :--- | :--- | :--- |
| Phần cam kết Phase 1B | 145,1 | [06](06_EFFORT_ESTIMATION.md) |
| Bộ luật tách dòng | 0,3 | [sprint/02](../sprint/02_LOCAL_AI_DEEP_DIVE.md) |
| Việc nhỏ mới lộ ra | 6,0 | [sprint/10](../sprint/10_TEACHER_REVIEW.md) |
| URL, 2 website | 7,7 | [sprint/01](../sprint/01_WEBSITE_EXTRACTION_DEEP_DIVE.md), mục 6 |
| Excel | 0 | Đã bỏ |
| **Tổng tuần 1–3** | **159,1** | |

| | Giờ |
| :--- | :--- |
| Nguồn lực tuần 1–3 (56 giờ/tuần) | 168 |
| **Buffer còn lại** | **8,9 (5,6%)** |
| Chỉ làm 1 website | Tổng 158,6; buffer 9,4 |
| Khả năng vừa 168 giờ | Khoảng 65% |
| Mức có 80% khả năng đủ | Khoảng 177 giờ |
| Tuần 4 (kiểm thử, sửa lỗi, vấn đáp) | 56, tính riêng |

Hai con số 65% và 177, cùng cột phần trăm ở mục 3, được **nội suy** từ mô phỏng ở sprint/11, chưa chạy lại cho đúng phạm vi này. Độ tin cậy của mọi giờ: **Thấp – Trung bình**, vì chưa có giờ thực tế.

**Chưa tính:** nếu giữ các đề xuất khác của sprint (hai nhà hàng mẫu, quy tắc L1–L2, luật hai mức…) có thể thêm 5–8 giờ. Khi đó gần như không còn buffer.

### Trước mốc đóng băng thì chặt hơn

Đóng băng tính năng ở hết ngày 5 tuần 3, tức có 56 + 56 + 40 = **152 giờ**. Việc phải xong trước đó là 159,1 − 7,2 (tích hợp, làm sau) = **151,9 giờ**. Còn dư **khoảng 0 giờ**.

**Kết luận:** nếu không cắt gì, khả năng xong hết trước đóng băng chỉ khoảng 45–50% (nội suy).

## 3. Cắt gì để giữ URL?

Tổng giờ của C2, C8, C10, I4, I5 lấy từ [06](06_EFFORT_ESTIMATION.md). Phần chia nhỏ có dấu (*) là phán đoán mới.

| # | Cắt | Giải phóng | Mất gì | Quyền |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Chỉ 1 website (Cửu Vân Long) | 0,5 | Ít ví dụ hơn | Trong phạm vi "1–2 website" |
| 2 | Thanh trượt sở thích | 1,2 (*) | Mức "thích" cố định | Bạn đã cho phép cắt nếu cần |
| 3 | Sửa và xóa món | 2,3 (*) | Sai thì nhập lại | **Cần duyệt** |
| 4 | So sánh hai hạng vé | 1,0 (*) | Tự gọi hai lần rồi so | **Cần duyệt** |
| | **Cộng 1–4** | **5,0** | | |
| 5 | Độ nhạy rút gọn: chỉ "mọi giá lệch bao nhiêu thì đổi kết luận" | 1,5 (*) | "Giá nào ảnh hưởng nhất" | **Cần duyệt** |
| 6 | "Nên hỏi gì trước" (I5) | 3,2 | Một điểm nhấn rẻ và chắc chắn | **Cần duyệt**, không khuyến nghị |

| Lựa chọn | Tổng giờ | Buffer | Dư trước đóng băng | Vừa 168 giờ |
| :--- | :--- | :--- | :--- | :--- |
| Không cắt | 159,1 | 8,9 | 0,1 | ~65% |
| **Cắt 1–4 (đề xuất)** | **154,1** | **13,9** | **5,1** | **~75%** |
| Cắt 1–5 | 152,6 | 15,4 | 6,6 | ~75% |
| Cắt 1–6 | 149,4 | 18,6 | 9,8 | ~80% |

**Đề xuất:** duyệt trước mục 3 và 4 ngay bây giờ; giữ I5. Chưa mục nào được tự cắt.

**Không cắt:** dị ứng, giá trị có nguồn, engine, ba chế độ, kết luận, giải thích.

## 4. Giữ hay bỏ AI

AI được chấm **trước khi** quyết định giữ (D-23). Các ngưỡng dưới đây vẫn chờ duyệt (P-11). Cách chấm: [sprint/03](../sprint/03_AI_BENCHMARK_PROTOCOL.md).

| Giữ AI khi đạt **tất cả** | Bỏ AI khi có **một** điều |
| :--- | :--- |
| Trên ba trang thật: recall ≥ 90% và precision ≥ 90%, mỗi trang recall ≥ 80% | Không đạt một trong các ngưỡng bên trái |
| Số dòng người dùng phải sửa ít hơn bộ luật ít nhất 30% | Bộ luật sai dưới 10 dòng trên cả ba trang: không cần AI |
| Không quá 15 giây cho 30 dòng trên máy của bạn | Chưa đủ ba trang có nhãn khi đến cổng G2b |
| Tắt AI thì ứng dụng vẫn chạy bằng bộ luật | I0 và I2 quá hai ngày làm việc |

**Hậu quả nếu bỏ AI**

| AI | URL | Kết quả |
| :--- | :--- | :--- |
| Đạt | Có | Đủ phạm vi mục tiêu |
| Trượt | Có | Dán văn bản dùng bộ luật. Vẫn đúng D-12 vì còn lấy menu từ website, nhưng **phải bỏ chữ "AI-powered"** (D-14) |
| Đạt | Không | Vẫn đúng D-12; phải hỏi bạn vì thiếu một phần D-21 |
| Trượt | Không | **Trái D-12.** Dừng và hỏi bạn |

Khác với sprint/03: ở đây **bỏ vùng xám 85–89%** và trang dự phòng để tiết kiệm giờ, nên 88% là không đạt. Đây là đề xuất, chờ P-11.

URL dùng bộ luật nên không phụ thuộc AI, và cũng không được tính là bằng chứng "AI-powered".

Model thử trước: Nemotron-SEA-LION-v5-E4B, dự bị qwen3.5:4b (đề xuất mới nhất, thay hai model 9B ở [05](05_TECHNICAL_FEASIBILITY.md)). Chưa tải, chưa chạy model nào.

## 5. Critical path

Vì chỉ có một người làm, **mọi giờ đều nối tiếp nhau**: trễ ở đâu cũng đẩy lùi đóng băng. Hai chuỗi phụ thuộc cần giữ đúng thứ tự:

| Chuỗi | Thứ tự | Giờ |
| :--- | :--- | :--- |
| **Kết luận vé và độ nhạy** (dài nhất) | C1 → C2 → C4 → C5 → C6 → C7 → C8 → I4 | 56,2; tính cả dữ liệu giá G5 là 68,4 |
| Nhập menu từ web | C1 → C2 → C3, C4 → bộ luật + I0 → I2 → I3 | 47,7 |

- URL chỉ cần phần bộ luật và bước dán của I2, không cần AI đạt.
- **Trước cả hai chuỗi:** giảng viên duyệt API Spec (G0). Chưa duyệt thì chỉ được học, thử công nghệ và chuẩn bị dữ liệu.
- **C5 cần dữ liệu giá** (G5, 12,2 giờ); **I2 cần ba trang đã gán nhãn**. Nên làm cả hai trong lúc chờ duyệt.
- C7 (14,5 giờ) là việc lớn nhất và phải tự hiểu được.

**Thứ tự tuần 3 (đề xuất):** I0, I2 → C9, C10, I4 → **URL** → I5. URL đứng trước I5 vì bạn ưu tiên URL. Nếu bạn coi I5 quan trọng hơn thì đổi chỗ.

## 6. Khi không kịp tiến độ

| Thời điểm | Dấu hiệu | Hành động đề xuất |
| :--- | :--- | :--- |
| Quá ngày 3 tuần 1 | API Spec chưa gửi được | Gửi bản nháp 12 endpoint, không đợi template |
| Cuối tuần 1 | Giờ thực tế ÷ kỳ vọng từ 1,0 đến 1,05 | Cắt thanh trượt; chỉ làm 1 website |
| Cuối tuần 1 | 1,05–1,10 | **Hỏi bạn**: cắt mục 3–5 ở bảng trên, còn 152,6 giờ |
| Cuối tuần 1 | 1,10–1,15 | **Hỏi bạn**: bỏ URL và cắt mục 2–5, còn 145,4 giờ |
| Cuối tuần 1 | Trên 1,15 | **Hỏi bạn**: cắt thêm I5, còn 142,2 giờ, chịu được tới 1,18. Cao hơn nữa thì phải bàn việc bỏ AI |
| Hết tuần 2 | Chưa có kết luận vé chạy được | Xong C8 rồi mới làm AI và URL |
| Hết ngày 2 tuần 3 | AI không đạt | Tạm dùng bộ luật và làm tiếp việc khác; **báo và hỏi bạn** việc bỏ AI cùng chữ "AI-powered" |
| Đầu ngày 4 tuần 3 | Còn dưới 8 giờ cho URL | **Hỏi bạn**: bỏ URL, hoặc dời I5 thành "hướng phát triển" |
| Đang làm URL | Quá 10 giờ, hoặc tới giờ đóng băng | Dừng, tạm dùng dán văn bản, rồi **hỏi bạn** theo bảng ở mục 4 |
| Hết ngày 5 tuần 3 | Còn việc dở | Không thêm tính năng. **Hỏi bạn** việc nào chuyển thành "hướng phát triển" |

**Đọc bảng cho đúng:** không cắt gì thì 168 giờ chỉ chịu được trễ khoảng 5% (tỷ lệ 1,05). Mốc đóng băng còn chặt hơn, gần như không chịu được trễ. Các mức trên giả định tỷ lệ trễ giữ nguyên cả ba tuần.

**Bản tối thiểu luôn demo được:** nhà hàng mẫu, một vé, ba người, ba chế độ, hoà vốn, giải thích. Không cần AI, URL hay mạng (trừ giao diện `/docs`).

## 7. Điều kiện để làm URL

1. Tên món có trong View Source của website (bạn kiểm khoảng 5 phút). Hiện mới là suy ra.
2. Đã đọc điều khoản của website, và bạn chấp nhận rủi ro khi họ không nói gì (P-12).
3. `robots.txt` cho phép; chỉ URL trong danh sách; không theo chuyển hướng.
4. Giảng viên cho dùng thư viện ngoài (Q-08). Nếu không, dùng thư viện chuẩn và phải tính lại giờ.
5. Bộ luật của I2 đã merge, vì URL dùng chung đường đó.

## 8. Khi các phase nói khác nhau, dùng bản nào?

Tài liệu cũ được giữ nguyên. Bảng này cho biết bản đang dùng.

| Nội dung | Bản cũ | Đang dùng | Tình trạng |
| :--- | :--- | :--- | :--- |
| Tổng giờ | 145 (planning/06), 151 hoặc 162 (sprint/11) | 159, ở mục 2 | Ước lượng |
| Nhịp làm việc | 50 giờ/tuần (planning/06, 10) | 56 giờ/tuần | **Đã chốt** (D-25) |
| Excel | Có điều kiện | Ngoài MVP | **Đã chốt** (D-22) |
| URL | Có điều kiện, 2–3 website, bị cắt đầu tiên, chỉ mở khi còn 10 giờ | Trong MVP, 1–2 website | **Đã chốt** (D-21) |
| Cách làm URL | Quy tắc HTML riêng (planning/05) | Lấy chữ rồi đi chung đường với văn bản dán (sprint/01) | Chờ P-12 |
| Model AI | qwen3.5:9b, gemma4 (research/03); bản 9B (planning/05) | Nemotron-SEA-LION-v5-E4B, dự bị qwen3.5:4b (sprint/02) | Chờ P-11 |
| Ngưỡng AI | 85% (research/03); 90/90 (planning/05) | 90/90 và hơn bộ luật (sprint/03), nhưng bỏ vùng xám 85–89% | Chờ P-11 |
| AI quá chậm | Chỉ ghi lại (sprint/03) | Trên 15 giây cho 30 dòng thì không đạt (sprint/02) | Chờ P-11 |
| Khi AI trượt | Tách mỗi dòng, xét I1 (planning/05) | Dùng bộ luật, không tự chuyển sang I1 | Chờ P-11 |
| Hệ số Max Value | r ≈ 0,9 (research/04) | Không giảm giá trị (planning/03) | Chờ P-10 |
| Khi nào dừng ăn | Mọi thực đơn dừng khi đủ giá vé (research/04) | Chỉ Max Value có "thực đơn vừa đủ" (planning/03) | Chờ P-17 |
| Kết luận khi thiếu giá | Có thể nói "Không đáng" (planning/03) | Vẫn theo planning/03 đến khi duyệt L1, L2 | Chờ P-17 |
| Người thứ ba khi demo | Ăn ít (research/10) | Dị ứng giáp xác và nhuyễn thể (sprint/09) | Đề xuất |
| Số endpoint | 15–20 (planning/05); 11 tối thiểu (sprint/06) | 12 tối thiểu, vì URL (E10) nay thuộc MVP | Chờ P-22 |

**Hai bộ giá không được trộn.** Demo và phần lớn test vector dùng bộ cũ (giá trần cơ sở 793 nghìn). [food_reference.csv](../sprint/data/food_reference.csv) là bộ mới (831 nghìn). Chọn một bộ trước khi viết code (P-27).

**Tên dễ nhầm:** "phương án C" ở research/09, research/07 và sprint/11 là ba thứ khác nhau; hãy gọi phạm vi này là **Maximum WOW**. C1–C11 là mã tính năng. "Cổng G1" khác với việc G1 trong bảng giờ và khác G-1 (giảng viên duyệt API Spec).

## 9. Giới hạn của tài liệu

- Đề bài yêu cầu MVP gọn (MR-03). Phạm vi này rộng, nên API Spec cần đánh dấu rõ 6 endpoint chính và phần mở rộng.
- 56 giờ/tuần là 8 giờ mỗi ngày, không nghỉ. Mất một ngày là gần hết buffer.
