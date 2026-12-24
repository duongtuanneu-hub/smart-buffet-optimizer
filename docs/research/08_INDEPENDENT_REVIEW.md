# 08 — Independent Review

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu nghiên cứu lịch sử. Ràng buộc quản trị, giới hạn phạm vi và deadline của giai đoạn đầu **hết hiệu lực** (D-26 đến D-29), phần không còn áp dụng đã được lược bỏ (D-37); xem [DECISIONS](../../DECISIONS.md). Phạm vi hiện hành: [Product Scope](../planning/12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

> **Ghi chú biên tập (2026-12-24, D-37):** tên vai reviewer, một số tiêu chí và câu gắn với bối cảnh quản trị cũ đã được diễn đạt lại hoặc lược bỏ; kết quả, mức độ và số liệu của phần còn lại giữ nguyên. Bản gốc còn trong lịch sử Git.

Ngày: 2026-12-23. **Đây là review của AI** (subagent Claude), không thay thế việc duyệt của chủ dự án.

> **Lưu ý:** vòng 1 và 2 (mục 2–5) kiểm tra bản đầu. Sau đó tỷ lệ ăn được, giá vé và số phần tối đa đã đổi và bảng case study được tính lại. Kết quả kiểm tra các số **hiện tại** nằm ở vòng 3 (mục 6).

## 1. Cách review

| Vòng | Người review | Phạm vi |
| :--- | :--- | :--- |
| Kiểm tra chéo trước khi viết | Claude (người viết) | Đọc lại giá vé, menu, giá hải sản, giới hạn Gemini và README đối thủ |
| Review A | Subagent độc lập | Mở lại nguồn, tự viết lại thuật toán, kiểm tra số liệu |
| Review B | Subagent độc lập | Phạm vi, tính nhất quán, an toàn, demo, góc nhìn người đọc mới |
| Vòng 3, số liệu | Subagent mới | Tính lại số, đối chiếu chéo tài liệu 01–12, mở lại một số nguồn |
| Vòng 3, người đọc | Subagent mới | Đóng vai người phản biện và người đọc lần đầu |
| Vòng 4, bản cuối | Subagent mới | Tính lại bảng ở 04, tìm mâu thuẫn giữa các tài liệu sau khi sửa |

Reviewer A và B làm vòng 1 độc lập với nhau, rồi kiểm tra lại ở vòng 2. Không reviewer nào sửa file.

## 2. Kết quả review A

- **Nguồn:** các URL quan trọng đã mở đều khớp nội dung hoặc khớp một phần. Không phát hiện nguồn bịa.
- **Thuật toán:** DP khớp vét cạn 150/150 ca. Tái lập đúng cả 15 ô của bảng hoà vốn bản đầu.

| # | Phát hiện | Mức | Xử lý |
| :--- | :--- | :--- | :--- |
| A1 | Bảng hoà vốn không tái lập được vì thiếu dữ liệu vào | Cao | Đã thêm bảng dữ liệu vào và thiết lập |
| A2 | Kết luận bỏ qua sở thích: người không thích cua vẫn nhận "Đáng" | Cao | Loại món "không ăn" khỏi đường cong; hiển thị giá trị thật của thực đơn |
| A3 | Kịch bản chỉ đổi giá, bỏ qua khẩu phần và tỷ lệ ăn được | Cao | Đã đổi cả ba yếu tố và **tính lại toàn bộ bảng** |
| A4 | Ba nguyên liệu không có trên menu chính thức | Trung bình | Đã bỏ khỏi phép tính |
| A5 | Nói "một lần chạy cho mọi đáp án" gây hiểu lầm | Trung bình | Đã sửa |
| A6 | Tóm tắt có chọn lọc ở tài liệu 07 | Trung bình | Đã sửa theo kết quả mới |
| A7 | Độ phức tạp chưa tính bước ghép nhóm | Thấp | Đã bổ sung |
| A8 | Giới hạn Groq là của gói Developer | Trung bình | Đã sửa thành "chưa rõ" |
| A9 | Điều kiện tuổi, EEA của Gemini; số bảng giá; mô tả dữ liệu giả lập | Thấp | Đã bổ sung |

## 3. Kết quả review B

| # | Phát hiện | Mức | Xử lý |
| :--- | :--- | :--- | :--- |
| B1 | Món "không rõ" dị ứng vẫn có thể được gợi ý; quy tắc cụm dài có thể làm mất nhãn dị ứng | **Cao, an toàn** | Loại mặc định; tách nhận diện dị ứng khỏi định giá |
| B2 | Kết luận tự tin quá mức, thiếu "chưa đủ dữ liệu" | Cao | Thêm bốn mức và ngưỡng dữ liệu |
| B3 | "Điểm dừng" mâu thuẫn với engine luôn lấp đầy sức ăn | Cao | Đã định nghĩa, sửa lại lần nữa ở vòng 2 |
| B4 | MVP quá lớn, thứ tự cắt không giảm được việc | Cao | Chia hai bậc, viết lại thứ tự cắt |
| B5 | Phạm vi AI mâu thuẫn, câu "không chức năng nào bị loại" gây hiểu lầm | Trung bình | Đã nêu rõ phần sẽ thiếu nếu không kịp |
| B6 | Demo chỉ có bản 8 phút | Trung bình | Thêm bản 3 phút |
| B7 | Rủi ro khi kết luận về nhà hàng thật | Trung bình | Đề xuất ẩn tên ở phần kết luận |
| B8 | Thiếu một số quyết định cần duyệt | Trung bình | Đã bổ sung ở tài liệu 07 |
| B9 | Thiếu `defusedxml`; CSV upload cũng cần thư viện; cách diễn đạt | Thấp | Đã sửa |

Bảng trên gộp 13 phát hiện của reviewer B. Reviewer B cũng độc lập nêu các vấn đề A1, A2, A3 và A6.

Reviewer B kiểm tra đủ 17 dòng điểm ở tài liệu 06: đúng công thức.

## 4. Vòng 2: kiểm tra lại phần đã sửa

Cả hai reviewer tính lại bảng hoà vốn và độ nhạy mới từ dữ liệu in trong tài liệu 04: **khớp mọi ô**. Điều này xác nhận phép tính, không xác nhận các giả định đầu vào.

| # | Phát hiện | Xử lý |
| :--- | :--- | :--- |
| C1 | Quy tắc dị ứng mới loại hết mọi món vì không có trạng thái nào để giữ lại | Thêm trạng thái chỉ do người dùng xác nhận |
| C2 | Quy tắc dừng chưa nói rõ hoà vốn của thực đơn nào | Dùng giá trị của chính thực đơn, kịch bản cơ sở |
| C3 | Bậc 1 thiếu trần nhóm nên demo có thể mất cao trào | Chuyển trần nhóm vào bậc 1 |
| C4 | Thiếu quy tắc làm tròn; bước 10 g và 5 g không nhất quán | Thống nhất 5 g, ghi rõ cách làm tròn |
| C5 | Việc thay đổi D-02 chưa nêu rõ trong danh sách duyệt; thứ tự cắt thiếu các chế độ | Đã bổ sung |
| C6 | Vài câu cũ còn sót | Đã sửa |

## 5. Thay đổi kết luận sau review

| Trước | Sau |
| :--- | :--- |
| Người ăn được mọi món (4 phần): "Đáng" | "Nghiêng về đáng" |
| Ba mức kết luận | Bốn mức, cộng "Chưa đủ dữ liệu" |
| MVP một khối 8 mục | MVP hai bậc |

## 6. Vòng 3: review bản đủ 12 tài liệu

Tài liệu 11 lúc đó nay đã được gỡ; phần kỹ thuật chuyển sang [04](04_OPTIMIZATION_ALGORITHMS.md), mục 8.

**Đã xác nhận.** Reviewer số liệu tính lại bảng hoà vốn, bảng độ bền, bảng sở thích, bài tính tay và điểm ưu tiên: khớp, trừ các lỗi dưới đây. Reviewer người đọc cũng tự tính lại các kết luận chính và khớp. Các trang MEXT, PMC4899290, SEA-HELM và Ollama được mở lại đều khớp số đã ghi.

| # | Phát hiện | Mức | Xử lý |
| :--- | :--- | :--- | :--- |
| D1 | Demo dị ứng dùng Cửu Vân Long trái với quy tắc an toàn của chính dự án, vì chưa ai xác nhận thành phần | **Cao** | Phần có kết luận chuyển sang "Nhà hàng Mẫu"; thêm danh sách món nên hỏi nhà hàng |
| D2 | Câu "kết quả khá bền" quá mức: mọi giá thấp hơn 15% là đổi kết luận | **Cao** | Viết lại, thêm dòng vào bảng độ bền và cảnh báo ở tài liệu 12 |
| D3 | So sánh DP với quy tắc đơn giản nêu không rõ quy tắc nào; một ô sai (955, đúng là 943) | Trung bình | Sửa ô, thêm mức 560 g, nêu rõ từng quy tắc |
| D4 | Nói tỷ lệ ăn được "có nguồn chính thức" cho mọi món, trong khi cua và sườn thì chưa | Trung bình | Đã sửa ở 04, 05, 12 |
| D5 | Bảng sở thích không tái lập được vì thiếu thiết lập | Trung bình | Đã ghi đủ dữ liệu vào |
| D6 | Danh sách quyết định ở 07 và 12 đánh số khác nhau | Trung bình | Chỉ giữ một danh sách ở 12 |
| D7 | Câu giải thích về Pydantic sai: số âm không tự bị chặn nếu thiếu ràng buộc | Trung bình | Đã sửa; nội dung nay ở [sprint/06](../sprint/06_API_CANDIDATES_DRAFT.md), mục 9 |
| D8 | Nói đổi hướng sản phẩm "không làm mất công nghiên cứu" là quá mức | Trung bình | Đã sửa ở 09 |
| D9 | Mô tả nghiên cứu buffet 442–492 g thiếu bối cảnh; số liệu cũ ở 04 và RESEARCH_PROGRESS; mâu thuẫn về "AI-powered" | Thấp | Đã sửa |

**Tự bác bỏ giữa vòng 2 và 3:** có lúc người viết kết luận trộn thang sao tốt hơn nhân hệ số sở thích. Phép thử trên 150 hồ sơ cho kết quả ngược lại, nên đề xuất đã đổi.

### Vòng 4: đọc lại bản cuối

Reviewer tính lại mọi bảng của case study, bảng so sánh quy tắc đơn giản, bảng sở thích và 17 dòng điểm ưu tiên: khớp. Còn tám lỗi, đều đã sửa:

| # | Phát hiện | Mức |
| :--- | :--- | :--- |
| E1 | Biên sai số chỉ tính theo kịch bản cơ sở nhưng trình bày như của kết luận bốn mức. Người dị ứng đổi mức ở −20%, không phải chỉ ở +49% | **Cao** |
| E2 | Câu giải thích về cua ghi sai nguồn | Trung bình |
| E3 | Quyết định về chữ "AI-powered" chưa nói là đụng tới D-01 | Trung bình |
| E4 | Tài liệu 07 và 12 không nêu sửa, xóa và mức rau tối thiểu nằm ở bậc 2 | Trung bình |
| E5 | Kết luận "Không đáng" khi mới xác nhận 2 nguyên liệu là quá chắc | Trung bình |
| E6 | File lỗi để demo là Excel trong khi demo thuộc bậc 1; điều kiện bắt đầu Ollama khác nhau giữa 03 và 09; bảng ở mục 1 bị vỡ | Thấp |

## 7. Phần chưa được kiểm chứng

- Các sửa đổi sau vòng 4 do người viết tự tính lại, chưa qua reviewer độc lập.
- **Khối lượng phần** gần như toàn bộ là giả định. Tỷ lệ ăn được là của loài tương đương, thực phẩm sống.
- Chưa có reviewer nào chạy lại: phép thử 150 hồ sơ sở thích, đo thời gian ở vòng 3, và đo từ điển trên 172 món.
- Chất lượng tiếng Việt của mọi model AI và OCR.
- Việc cài đặt thực tế trên Python 3.14.0.
- Giới hạn gói Free của Groq và Gemini (chỉ xem được sau khi đăng nhập).
- Thuế, phí, thời gian ăn và phụ thu đồ thừa của Cửu Vân Long.
- Các trang chưa được mở lại lần hai: Finhay, Financial Field, trang gói subscription, OWASP, Retraction Watch, luật dữ liệu cá nhân và một phần PyPI.

## 8. Ghi nhận về bảo mật khi nghiên cứu

- Một trang luật (hethongphapluat.com) có chèn chỉ dẫn dành cho công cụ AI. Đã bỏ qua và không dùng trang này làm nguồn.
- Trang tài liệu của USDA FoodData Central, Open Food Facts và ghi chú phát hành Ollama có hiển thị khóa hoặc thông tin đăng nhập mẫu hay tạm thời. Không giá trị nào được chép lại.
- Một subagent đã mở hai trang của SUMOGOYA **trước khi** đọc `robots.txt`; file này chặn công cụ của Claude. Subagent dừng ngay sau khi biết. Không nên thu thập tự động trang này.
- Không đăng ký dịch vụ, không cài phần mềm.
