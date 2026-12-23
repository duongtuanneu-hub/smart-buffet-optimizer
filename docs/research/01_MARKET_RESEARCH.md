# 01 — Market Research

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu lịch sử, nội dung bên dưới giữ nguyên. Dự án nay là sản phẩm cá nhân độc lập: các ràng buộc quản trị, yêu cầu phê duyệt bên ngoài, giới hạn chỉ làm Backend và deadline cũ **hết hiệu lực** (D-26 đến D-29 trong [DECISIONS](../../DECISIONS.md)). Phạm vi hiện hành: [Product Scope](../planning/12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Ngày truy cập nguồn: 2026-12-23. Phase 1A. Đây là tài liệu nghiên cứu, không phải quyết định sản phẩm.

**Độ tin cậy:** Cao = đọc trực tiếp nguồn gốc hoặc metadata; Trung bình = nguồn thứ cấp hoặc chỉ đọc abstract; Thấp = chỉ thấy trong kết quả tìm kiếm hoặc nguồn có vấn đề. Trang web được đọc qua công cụ trích xuất tự động, nên cần kiểm tra lại câu chữ trước khi trích dẫn chính thức.

## 1. Kết luận chính

1. **Ý tưởng không mới.** AYCE Damage Calculator (mã nguồn mở, MIT) đã có planner chọn món cho buffet nướng Hàn Quốc. Không được nói "đầu tiên" hay "chưa ai làm" khi demo.
2. **Khoảng trống còn lại hẹp nhưng thật:** buffet Việt Nam, giá trị có nguồn và khoảng sai số, ràng buộc dị ứng và sức ăn trước khi ăn, và tư vấn **có nên mua vé hay không**.
3. **Tín hiệu nhu cầu còn yếu.** Các repo buffet tìm được chỉ có 0–1 sao. Giá trị của dự án nằm ở bài toán quyết định rõ ràng và cách làm minh bạch, không phải ở thị trường lớn đã chứng minh.

## 2. Sản phẩm trực tiếp

| Sản phẩm | Làm được | Chưa thấy có | Tin cậy |
| :--- | :--- | :--- | :--- |
| [AYCE Damage Calculator](https://github.com/lorenzodarioben-lgtm/ayce-damage-calculator) | 18 phần thịt, món tự thêm, giá trị bán lẻ và giá vốn, dinh dưỡng, đồ thừa, kịch bản thay thế, planner nhiều chiến lược dùng quy hoạch động | Menu Việt Nam, ràng buộc dị ứng và sở thích trong planner, API backend (README không nhắc; mã nguồn chỉ đọc một phần) | Cao (README kiểm tra hai lần; thuật toán đọc từ một phần mã nguồn) |
| [Chinese-Buffet-Value](https://github.com/peterwzhang/Chinese-Buffet-Value) | Ghi lượng đã ăn, tính lời lỗ | Gợi ý món | Cao |
| [buffet-break-even](https://github.com/sans-jonny/buffet-break-even) | Tính hoà vốn cho 9 nhà hàng, 301 món | Bộ tối ưu | Trung bình |
| [Kappa Sushi calculator](https://github.com/masaya-aoy/kappasushi-tabeho-) | Đếm miếng, so với giá vé của một chuỗi | Gợi ý món | Cao |
| [beat-the-buffet](https://github.com/ezchung/beat-the-buffet) | Người dùng tự nhập món và giá | Bộ tối ưu | Trung bình |

Không tìm thấy công cụ hay bảng giá trị từng món cho buffet Việt Nam. Việc không tìm thấy không chứng minh là không tồn tại, vì mạng xã hội và Google Play chưa được khảo sát.

## 3. Sản phẩm liền kề

| Sản phẩm | Bài học |
| :--- | :--- |
| [Eat This Much](https://www.eatthismuch.com/faq) | Nhiều chế độ tối ưu là mẫu thiết kế người dùng đã quen |
| [AllerLens](https://apps.apple.com/app/id6802429618) | Khi thiếu dữ liệu dị ứng thì ghi "hỏi nhân viên", không ghi "an toàn". **Nên học theo** |
| [MenuScope](https://apps.apple.com/app/id6779367848) | Quét menu bằng AI đã đông đối thủ, nên không phải điểm khác biệt |

## 4. Repository tham khảo

| Repo | Sao | License | Dùng để học |
| :--- | :--- | :--- | :--- |
| [minxin88/mcd-meal-optimizer](https://github.com/minxin88/mcd-meal-optimizer) | 4 | MIT | LLM chỉ hiểu yêu cầu, Python thuần làm phép tính, có demo offline |
| [ayce-damage-calculator](https://github.com/lorenzodarioben-lgtm/ayce-damage-calculator) | 1 | MIT | Kịch bản giá, cách diễn đạt trung thực |
| [arutarimu/MenuParser](https://github.com/arutarimu/MenuParser) | 3 | Không có | OCR menu chỉ tốt với vùng nhỏ, tách rõ |
| [tomsontomno/DietProblem](https://github.com/tomsontomno/DietProblem) | 2 | Không có | Bài toán khẩu phần cổ điển |

Repo không có license thì không được sao chép mã. Dự án chỉ học ý tưởng, không chép code từ repo nào.

## 5. Hành vi người dùng

| Phát hiện | Nguồn | Tin cậy | Ý nghĩa cho sản phẩm |
| :--- | :--- | :--- | :--- |
| Trả tiền sau thay vì trước làm giảm khoảng 4,5 miếng sushi | [Siniver và cộng sự, 2013](https://econpapers.repec.org/RePEc:taf:applec:v:45:y:2013:i:35:p:4940-4948) | Trung bình | Chi phí chìm có thật, nên hỗ trợ quyết định **trước** khi mua vé |
| Đa dạng món làm ăn nhiều hơn (g = 0,405; 30 nghiên cứu, nguy cơ sai lệch cao) | [Embling và cộng sự, 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC7948867) | Trung bình | Điểm đa dạng phải đi kèm trần khẩu phần |
| Cảm giác ngon giảm dần khi ăn cùng một món | [Wilkinson & Brunstrom, 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC4910838) | Trung bình | Cơ sở cho giá trị giảm dần theo từng phần lặp lại |
| Đĩa nhỏ hoặc biển nhắc giảm khoảng 20% thức ăn thừa ở khách sạn | [Kallbekken & Sælen, 2013](https://econpapers.repec.org/RePEc:eee:ecolet:v:119:y:2013:i:3:p:325-327) | Trung bình | Gợi ý lượng vừa đủ có ích |

Không dùng nghiên cứu buffet của Wansink làm luận điểm: một bài liên quan đã bị [rút lại](https://retractionwatch.com/2017/09/19/another-retraction-hits-high-profile-food-researcher-fire).

## 6. Bối cảnh Việt Nam

| Nhà hàng | Giá người lớn (VND) | Nguồn | Tin cậy |
| :--- | :--- | :--- | :--- |
| Kichi-Kichi | 169.000 – 339.000 tùy gói | [Finhay, 01/2026](https://www.finhay.com.vn/review-kichi-kichi) | Trung bình |
| King BBQ | 299.000 / 399.000 / 449.000 | [Finhay, 03/2026](https://www.finhay.com.vn/danh-gia-buffet-king-bbq) | Trung bình |
| Poseidon | 528.000 / 598.000 / 648.000 | [Finhay, 08/2026](https://www.finhay.com.vn/an-buffet-hai-san-nen-chon-cuu-van-long-poseidon-hay-bay-seafood) | Trung bình |
| Cửu Vân Long | 555.000 – 725.000 | [Trang chính thức](https://cuuvanlong.com/bang-gia/), xem [05](05_DATA_STRATEGY.md) | Cao |

Nhiều nhà hàng bán nhiều hạng vé hoặc giá khác nhau theo buổi. Đây là cơ sở cho tính năng tư vấn vé.

## 7. Bằng chứng ngược lại với ý tưởng

| Phản biện | Cách xử lý |
| :--- | :--- |
| Ít người tính toán: trong [khảo sát 418 người Nhật](https://news.allabout.co.jp/articles/o/49809/), chỉ 4,07% luôn cố ăn vượt giá vé, 63,4% có để ý nhưng không bắt buộc | Định vị là chọn vé và lên kế hoạch, không phải "đánh bại nhà hàng" |
| Hoà vốn có thể phi thực tế: ví dụ tính theo giá vốn cần khoảng 3 kg thịt ([Financial Field](https://financial-field.com/household/entry-280549)) | Nói rõ dùng thước đo giá bán lẻ, và cho phép kết luận "không đáng" |
| Quy tắc "ăn hải sản, bỏ tinh bột" có thể đã đủ | Dùng thuật toán tham lam làm mốc so sánh khi trả lời câu hỏi kỹ thuật; giá trị chính nằm ở tư vấn vé và giải thích |
| Dễ khuyến khích ăn quá mức và lãng phí | Trần khẩu phần ở mọi chế độ, có điểm dừng |
| Backend khó dùng tại bàn | Tập trung vào lúc **trước khi đi ăn** |

## 8. Định vị đề xuất

> Giúp bạn biết vé buffet có đáng với **chính bạn** hay không trước khi trả tiền, rồi gợi ý thực đơn vừa sức, kèm nguồn của từng con số.
