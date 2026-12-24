# 09 — Independent Review

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu nghiên cứu lịch sử. Ràng buộc quản trị, giới hạn phạm vi và deadline của giai đoạn đầu **hết hiệu lực** (D-26 đến D-29), phần không còn áp dụng đã được lược bỏ (D-37); xem [DECISIONS](../../DECISIONS.md). Phạm vi hiện hành: [Product Scope](12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

> **Ghi chú biên tập (2026-12-24, D-37):** tên vai reviewer, một số tiêu chí và câu gắn với bối cảnh quản trị cũ đã được diễn đạt lại hoặc lược bỏ; kết quả, mức độ và số liệu của phần còn lại giữ nguyên. Bản gốc còn trong lịch sử Git.

Ngày: 2026-12-23. **Đây là review của AI** (subagent Claude), không thay thế việc duyệt của chủ dự án.

## 1. Cách làm

Sáu subagent đọc bản đầu, mỗi người một góc nhìn, không thấy kết luận của nhau và không sửa file. Kiến trúc sư và BA tự viết lại phép tính; kỹ sư AI mở lại nguồn quan trọng.

| Góc nhìn | Đánh giá bản đầu |
| :--- | :--- |
| Senior Product Manager | Phạm vi nhất quán, nhưng thứ tự cắt âm thầm bỏ điều chủ dự án yêu cầu |
| Senior Business Analyst | Phải sửa trước khi duyệt: 4 lỗi quy tắc nghiệp vụ mức cao |
| Python/FastAPI Architect | Engine khả thi, số học đúng; estimate lạc quan |
| AI/ML Engineer | Phân vai AI hợp lý; bài kiểm tra AI chưa dùng được |
| QA & Security | PARTIAL: 6 vấn đề mức cao, chủ yếu về dị ứng |
| Phạm vi và độ dễ hiểu | Cấu trúc hợp lý, nhưng quá rộng nếu coi tất cả là cam kết |

## 2. Phát hiện và xử lý

Phát hiện số 13 là góp ý quản trị đã hết áp dụng nên được lược bỏ.

| # | Phát hiện | Ai nêu | Mức | Xử lý |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Estimate 147 giờ quá lạc quan; tuần 3 gần như không có khoảng trống trước khi đóng băng | Kiến trúc, PM, phạm vi, QA | **Cao** | Ước lượng lại 164 giờ; tách phần cam kết 145 giờ và phần có điều kiện 19 giờ |
| 2 | Dừng ở mức hoà vốn làm Personalized trông "đáng tiền" hơn Max Value, và mâu thuẫn với phép so vét cạn | Kiến trúc, BA, QA, phạm vi | **Cao** | Tách "thực đơn tối đa" và "thực đơn vừa đủ" |
| 3 | Món vừa chưa rõ dị ứng vừa thiếu giá trị lọt qua cả hai kiểm tra, có thể ra "Không đáng" tự tin | QA | **Cao** | Viết lại quy tắc theo từng bước, với các nhóm món rõ ràng |
| 4 | Quy tắc 80% chặn cả người đã có đủ dữ liệu | BA | **Cao** | Chỉ áp dụng khi còn món thiếu giá trị |
| 5 | Xác nhận dị ứng không có phạm vi và thời hạn | QA | **Cao, an toàn** | Gắn với nhà hàng, món, nhóm dị ứng; mất hiệu lực khi món thay đổi |
| 6 | Lý do loại món có thể sai hoặc ngụ ý món dị ứng ăn được | BA, kiến trúc, QA | **Cao, an toàn** | Bảy lý do theo thứ tự ưu tiên, dị ứng đứng đầu |
| 7 | "Hỏi 3 món là đủ" có thể bị hiểu là an toàn | QA, PM, phạm vi | **Cao, an toàn** | Ghi rõ "đủ về giá vé"; thêm trường hợp trả lời "có" và "không biết" |
| 8 | I2 không có ngưỡng chất lượng; bước đối chiếu tên có thể làm mất món dị ứng | AI, kiến trúc, PM | **Cao** | AI trả số dòng; ngưỡng tìm đủ và tìm đúng 90% |
| 9 | Bài kiểm tra AI bị rò dữ liệu, so sánh không công bằng, ngưỡng mâu thuẫn | AI | **Cao** | Tách phần chỉnh và phần chấm; một ngưỡng rõ ràng |
| 10 | Kết luận ngầm giả định ăn theo Max Value | PM | **Cao** | Hiển thị chênh lệch cho cả ba chế độ |
| 11 | Menu thật khó đi đến kết luận, tài liệu không nói rõ | PM | **Cao** | Nêu ở 01 và 10; thêm khối lượng mặc định và tỷ lệ phủ |
| 12 | Cắt I2 trước I1 trái với điểm ưu tiên; trượt cổng G2 là mất cả AI lẫn website | PM | **Cao** | I2 thành cam kết; cắt AI phải hỏi chủ dự án |
| 14 | "Không ăn", sức ăn, sao chưa có tiêu chí; bước xác nhận import chưa được mô tả | BA, kiến trúc | **Cao** | Bổ sung ở C6, C3 |
| 15 | Lời quảng bá quá mức: "copy trang nào cũng được", "mỗi con số có nguồn", biên 15% không nói là mọi giá | PM, phạm vi | Trung bình | Viết lại ở 08, 10 |
| 16 | Lỗi 422 lặp lại dữ liệu sức khỏe; file nén phình to; tên miền gần giống; chưa đọc điều khoản website | QA | Trung bình | Thêm tiêu chí ở C6, C3, C11, I3 |
| 17 | Giá thực trả, sát ngưỡng, so sánh hạng vé, thiếu rau chưa định nghĩa | BA | Trung bình | Định nghĩa ở 03 |
| 18 | Demo 8 phút quá dài, không cho xem code | Phạm vi | Trung bình | Bản 3 phút là chính; thêm bước xem code |

## 3. Đề xuất không làm theo hoàn toàn

| Đề xuất | Quyết định | Lý do |
| :--- | :--- | :--- |
| Phạm vi: chuyển toàn bộ AI, dán văn bản và URL thành tùy chọn | Giữ dán văn bản bằng AI trong phần cam kết | D-12 của chủ dự án. Đổi lại buffer nhỏ hơn, đã nói rõ ở 10 |
| Phạm vi: chuyển URL sang Stretch | Để "có điều kiện" | Như trên |
| Kiến trúc: estimate tới 190 giờ | Dùng 164 giờ | Một phần sửa lỗi chuyển sang tuần 4. Rủi ro lạc quan vẫn ghi ở R11 |
| AI: chạy bài kiểm tra ở tuần 2 | Chạy ngày 1–2 tuần 3, trước các tính năng khác; spike tuần 1 mở rộng thành 20 tên và một đoạn menu | Tuần 2 đã gần kín |

## 4. Kiểm tra lại sau khi sửa

Hai subagent **mới**, chưa đọc bản đầu, kiểm tra bản đã sửa.

**Đã xác nhận:** mọi giá trần, kết luận, ba chế độ, khoảng ±25%, biên −15%, thứ tự câu hỏi; mọi phép cộng trong estimate; điểm ưu tiên. Reviewer thử 300 menu ngẫu nhiên: engine khớp vét cạn, và thêm món không bao giờ làm giá trần giảm.

| # | Phát hiện | Mức | Xử lý |
| :--- | :--- | :--- | :--- |
| 1 | Cổng AI "ngày 2 tuần 3" không thể đạt vì AI xếp sau bốn tính năng khác | **Cao** | Đưa AI lên đầu tuần 3, giới hạn hai ngày |
| 2 | Nói "một, tối đa hai" mục có điều kiện, trong khi chỉ Excel là vừa | **Cao** | Nói thẳng ở 03 và 10, kèm cách đổi |
| 3 | Bài kiểm tra món lạ nằm trong giờ cam kết dù chỉ phục vụ mục có điều kiện; 100 tên không đủ 40 tên bị bỏ sót | **Cao** | Chuyển sang I1, tính lại giờ |
| 4 | Quy tắc cắt không bù đủ giờ thiếu | **Cao** | Thêm bảng số giờ giải phóng, hạ ngưỡng phải hỏi |
| 5 | Bản demo chính không có AI | **Cao** | Thêm 30 giây cho W4 |
| 6 | Món có nhãn "không có dấu hiệu" hoặc người có hai dị ứng chưa được định nghĩa | **Cao, an toàn** | Phải xác nhận mọi nhóm dị ứng đã khai mới được dùng |
| 7 | Trả lời "không biết" cho mọi món làm hệ thống kẹt ở "Chưa đủ dữ liệu"; menu rỗng ra "Không đáng" | **Cao** | Thêm nhóm K và bước 1 |
| 8 | Kết luận khi còn món thiếu giá trị không có cảnh báo | **Cao** | Ghi chú bắt buộc ở bước 6 |
| 9 | Thực đơn "vừa đủ" của Personalized tự mâu thuẫn | **Cao** | Chỉ còn ở Max Value |
| 10 | Hệ số đa dạng của Max Value chưa rõ; vài tiêu chí chưa kiểm tra được; quyết định 4, 5, 11 ở bản tóm tắt chưa đủ để duyệt | Trung bình | Đã sửa |

Các sửa đổi sau vòng này do người viết tự kiểm tra bằng phép tính, **chưa qua reviewer độc lập**. Bản cuối của quy tắc kết luận đã chạy đúng 8 ca khó. Trên 400 menu ngẫu nhiên, 163 trường hợp có kết luận chắc, và không trường hợp nào bị đảo khi xác nhận thêm món chưa rõ dị ứng.

## 5. Chưa kiểm chứng

- Mọi giờ công là phán đoán.
- Chất lượng AI, Ollama trên máy phát triển, thư viện trên Python 3.14.
- Tên món có trong HTML gốc của các website hay không; điều khoản của họ.
- Kết quả trên 200 menu giả lập do người viết tự chạy, chưa ai chạy lại.
- Giá bán lẻ và các nguồn từ Phase 1A không được mở lại ở phase này.

## 6. Bảo mật và riêng tư

Quét mẫu secret, email, số điện thoại, đường dẫn cá nhân trên `docs/` và các file `.md` ở thư mục gốc: không có kết quả. `robots.txt` được đọc trước ở mọi website khảo sát; Poseidon chặn công cụ của Claude nên được bỏ qua. Một trang tài liệu Ollama có chỉ dẫn dành cho công cụ AI; đã bỏ qua.
