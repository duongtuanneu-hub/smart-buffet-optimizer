# 13 — Tóm tắt Sprint 1B+

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu lịch sử, nội dung bên dưới giữ nguyên. Dự án nay là sản phẩm cá nhân độc lập: các ràng buộc quản trị, yêu cầu phê duyệt bên ngoài, giới hạn chỉ làm Backend và deadline cũ **hết hiệu lực** (D-26 đến D-29 trong [DECISIONS](../../DECISIONS.md)). Phạm vi hiện hành: [Product Scope](../planning/12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Ngày 2026-12-23. Đọc file này trước; các file khác mở khi cần. Mọi nội dung là **đề xuất**, chưa có quyết định nào được duyệt thay bạn.

## 1. Thời gian

Bắt đầu 20:10, kết thúc 20:35 (+07), deadline 21:10. Kết thúc sớm vì phần còn lại cần bạn quyết định hoặc cần chạy trên máy bạn.

## 2. Đã hoàn thành

- Đủ tám workstream A–H ở mức nghiên cứu và bản nháp, cùng sáu lượt review bằng AI độc lập.
- Không viết code ứng dụng, không cài gì, không commit, không sửa file nào ngoài `docs/sprint/`.

## 3. Deliverables

| File | Nội dung |
| :--- | :--- |
| [01](01_WEBSITE_EXTRACTION_DEEP_DIVE.md) | Lấy menu từ website |
| [02](02_LOCAL_AI_DEEP_DIVE.md) · [03](03_AI_BENCHMARK_PROTOCOL.md) | Chọn AI chạy trên máy · cách chấm AI |
| [04](04_FOOD_DATA_RESEARCH.md) · [05](05_ALGORITHM_VALIDATION.md) | Giá nguyên liệu · kiểm tra thuật toán |
| [06](06_API_CANDIDATES_DRAFT.md) · [07](07_BUSINESS_RULES_DRAFT.md) · [08](08_QA_TEST_CATALOG.md) | Nháp API · quy tắc nghiệp vụ · kịch bản test |
| [09](09_DEMO_STORYBOARD.md) · [10](10_TEACHER_REVIEW.md) | Demo 5 phút · góc nhìn giảng viên, 30 câu vấn đáp |
| [11](11_EFFORT_REASSESSMENT.md) · [12](12_INDEPENDENT_VERIFICATION.md) | Đánh giá lại giờ · kiểm chứng |

## 4. Dataset và test cases

| Bộ dữ liệu | Số lượng | Lưu ý |
| :--- | :--- | :--- |
| Menu để thử AI | 133 case (52 development, 81 holdout) | Tự viết, không thay được trang thật |
| Test vectors thuật toán | 54 | Có sẵn đáp án |
| Bảng giá nguyên liệu | 30 dòng | 1 tin cậy Cao, 10 Trung bình, 19 Thấp |
| Kịch bản demo | Ba người, ba chế độ, thiếu dữ liệu, AI | Nhà hàng hư cấu |

## 5. Kết quả kiểm chứng

- Không test vector nào có đáp án sai: 51/54 khớp khi AI khác tính tay, một khớp một phần, hai không có số để tính.
- Thuật toán đề xuất cho cùng kết quả với cách vét cạn ở 400/400 ca ngẫu nhiên.
- **Chỉ kiểm được một phần:** nhãn dị ứng, nguồn giá, nguồn tài liệu AI. **Chưa kiểm:** model AI, tải website bằng code, FastAPI. Chưa có người nào kiểm bằng mắt.

## 6. Phát hiện có thể đổi scope hoặc kiến trúc

1. **Giờ gần như hết chỗ.** Cộng việc mới lộ ra, cần khoảng 151 giờ. Khả năng vừa 168 giờ khoảng 80%; ở nhịp 50 giờ/tuần chỉ khoảng 40%.
2. **Thiếu dữ liệu có thể làm kết luận sai chiều.** Quy tắc hiện tại có thể nói "không đáng" chỉ vì thiếu giá của một món như ghẹ. Có hai cách sửa rẻ (L1, L2 ở 05).
3. **Kết luận của demo dựa trên giá hàng sống.** Nếu ghẹ và cua là hàng hấp sẵn, giá trần từ khoảng 831 nghìn xuống 565 nghìn, và vé 675 nghìn đổi từ "nghiêng về đáng" sang "nghiêng về không đáng".
4. **Bộ luật đơn giản có thể đã đủ tốt.** AI phải giảm ít nhất 30% số dòng người dùng phải sửa so với bộ luật thì mới đáng giữ.
5. **Lấy menu từ URL không chứng minh được "AI-powered"**, vì phần lớn việc do luật làm.

## 7. AI đề xuất

AI chỉ trả về **số thứ tự dòng** là món ăn; tên món luôn lấy từ văn bản gốc nên AI không bịa được tên. Thử trước: Nemotron-SEA-LION-v5-E4B qua Ollama; dự bị: qwen3.5:4b. Dự phòng khi AI không chạy hoặc không đạt: bộ luật. Chưa chạy model nào.

## 8. Website extraction đề xuất

Chỉ nhận URL trong danh sách hỗ trợ: Cửu Vân Long trước, Hoàng Yến sau. Dùng `httpx` và `beautifulsoup4`, không Playwright, không OCR. Khoảng 7,7 giờ cho hai website, nên con số 7,5 giờ cũ vẫn hợp lý. Theo kết quả đọc web, tên món có vẻ nằm sẵn trong HTML; bạn cần kiểm khoảng 5 phút bằng View Source.

## 9. Scope tối ưu

**Phương án B:** core, ba chế độ, độ nhạy, câu nên hỏi nhà hàng, và AI đọc văn bản dán vào. URL và Excel chỉ mở khi còn ít nhất 10 giờ trước đóng băng. Theo kế hoạch chuẩn thì **không vừa cả hai**. Tôi biết bạn chưa hài lòng với việc chỉ copy và dán: muốn chắc chắn có URL thì phải bỏ Excel, thanh trượt sở thích, phần sửa và xóa, **và thêm một mục nữa**.

## 10. Việc giúp tiết kiệm thời gian cho phase sau

Bộ dữ liệu, test vectors, bảng giá và nháp API có thể giảm vài giờ ở mỗi phần, nhưng **chưa có bằng chứng** nên kế hoạch chưa trừ giờ nào. Ngược lại, làm hết mọi đề xuất của sprint sẽ **thêm** 14–25 giờ. Cột "Khuyên" ở 11 mục 4b cho biết nên bỏ gì.

## 11. Cần bạn quyết định

11 quyết định của Phase 1B vẫn chờ duyệt. Năm việc nên quyết trước:

| # | Câu hỏi | Đề xuất |
| :--- | :--- | :--- |
| 1 | Nhịp làm việc và phạm vi (P-08, P-20) | 56 giờ/tuần với phương án B. Nếu chọn 50 giờ thì cắt ngay phần sửa, xóa và thanh trượt |
| 2 | Gửi giảng viên bao nhiêu endpoint (P-07) | 11, đánh dấu 6 endpoint chính. Gửi sớm vì đang chặn việc viết code |
| 3 | Quy tắc chấm AI, chốt trước khi chạy (P-11, D-12) | 90/90 và phải hơn bộ luật. Trượt thì bỏ AI, dù việc này đụng D-12 |
| 4 | Quy tắc kết luận (P-17) | Duyệt L1, L2 và câu "tính theo giá hàng sống" cạnh kết luận |
| 5 | Dữ liệu website thật (P-12, D-17) | Chấp nhận rủi ro khi website không ghi điều khoản; demo AI dùng đoạn copy từ trang thật |

Ngoài ra nên chốt việc cho Claude chạy Python tạm hay không: quy tắc máy đang chặn file `.py`, và cách các script chạy trong sprint nằm ở vùng xám ([12](12_INDEPENDENT_VERIFICATION.md), mục 5).

## 12. Chưa làm được

| Việc | Vì sao |
| :--- | :--- |
| Đo model AI, tốc độ, RAM | Sprint không cho cài đặt hay tải model |
| Chấm trên ba website thật | Cần bạn copy và gán nhãn. Đã có ba trang đề xuất và một trang dự phòng ở 03 mục 7 |
| Khối lượng thật của một phần buffet | Không tìm được nguồn công khai; cần cân thật |
| Bảng thành phần thực phẩm Việt Nam 2007 | Đường dẫn FAO trả về 404 |
| Cập nhật `PROGRESS.md` | Sprint cấm sửa ngoài `docs/sprint/` |

## 13. Việc tiếp theo khi bạn quay lại

1. Đọc file này, trả lời năm câu ở mục 11.
2. Mở View Source của Cửu Vân Long và Hoàng Yến, tìm một tên món (5 phút).
3. Mở bốn trang ứng viên ở 03 mục 7, kiểm số món.
4. Lấy template và hỏi giảng viên các câu còn mở (Q-07, Q-08, Q-09).
5. Sau khi bạn duyệt: tôi cập nhật `PROGRESS.md`, `DECISIONS.md`, rồi tạo Issue và nhánh để commit tài liệu.
6. Nếu có dịp đi buffet: cân bốn món ghẹ, cua, ốc hương, cá hồi.
