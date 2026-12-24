# RESEARCH_PROGRESS — Checkpoint Phase 1A

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu nghiên cứu lịch sử. Ràng buộc quản trị, giới hạn phạm vi và deadline của giai đoạn đầu **hết hiệu lực** (D-26 đến D-29), phần không còn áp dụng đã được lược bỏ (D-37); xem [DECISIONS](../../DECISIONS.md). Phạm vi hiện hành: [Product Scope](../planning/12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

> **Ghi chú biên tập (2026-12-24, D-37):** tên vai reviewer, một số tiêu chí và câu gắn với bối cảnh quản trị cũ đã được diễn đạt lại hoặc lược bỏ; kết quả, mức độ và số liệu của phần còn lại giữ nguyên. Bản gốc còn trong lịch sử Git.

Mục đích: resume được ngay nếu phiên bị gián đoạn. Giờ Việt Nam (UTC+7), ngày 2026-12-23. Tài liệu 11 nhắc ở dưới đã được gỡ; phần kỹ thuật chuyển sang 04, mục 8.

## Cách resume

1. Đọc mục "Next action" của vòng mới nhất.
2. Ràng buộc: không commit, không cài đặt, không viết code ứng dụng, không sang Phase 1B, không tự duyệt quyết định.

## Vòng 0 — Phạm vi ban đầu (trước 16:29)

- **Xong:** tài liệu 01–08, hai vòng review độc lập.
- **Vấn đề còn tồn tại:** tỷ lệ ăn được và khối lượng phần là giả định; chưa đo từ điển phân loại trên menu thật; chưa có nhà hàng thứ hai; chất lượng tiếng Việt của AI local chưa có bằng chứng; chưa có 09–12.

## Vòng 1 — bắt đầu 16:29

- **Đang làm:** (a) tỷ lệ ăn được và khối lượng phần; (b) nhà hàng thứ hai và dữ liệu mở; (c) bằng chứng tiếng Việt của AI local; (d) đo từ điển trên menu thật; (e) so sánh ba chế độ và các thuật toán đơn giản hơn.
- **Next action:** gộp kết quả vào 03, 04, 05; viết 09, 10, 11, 12; review; cập nhật file này.

### Checkpoint 16:35 — evidence mới (thử nghiệm bằng script tạm, không lưu repo)

1. **Từ điển trên menu thật (172 món, 8 nhóm từ khóa):** 125 món khớp một nhóm, 14 khớp nhiều nhóm, 33 không khớp. "Khớp một nhóm" chưa chắc đúng.
2. **Lỗi thật trên menu:** "Ghe hấp sả" (sai chính tả của ghẹ) làm từ điển bỏ sót giáp xác; "Rau càng cua" và "Nấm bào ngư" bị nhận nhầm là hải sản. Khớp không dấu bắt được "Ghe", nhưng gây 8 nhầm lẫn với từ "bò"/"bơ".
3. *(Đã thay thế, xem vòng 1b)* **Tham lam = DP** trong case Cửu Vân Long ở 500 g (cùng 1.006k). Không được quảng cáo DP "tốt hơn" ở case này.
4. *(Đã bác bỏ, xem vòng 1b)* **Personalized kiểu nhân hệ số bị hỏng:** kết quả trùng Max Value ở 500 g. Thay bằng trộn thang sao 1–5 giá trị và sở thích, kết quả khác nhau rõ.
5. *(Số cũ, tính trước khi có tỷ lệ ăn được từ MEXT)* Quy tắc dừng hoạt động: Max dừng ở 300 g, Balanced ở 460 g khi đủ giá vé 742.500đ.

**Next action:** cập nhật 04 (mục 2, 3) và 03 (mục 5) theo 1–4; chờ ba subagent (tỷ lệ ăn được; AI tiếng Việt; nhà hàng thứ hai); viết 09, 10, 11, 12.

### Checkpoint vòng 1b — sửa kết luận sai và thêm nguồn

- **Tự bác bỏ:** kết luận 4 ở checkpoint trước (trộn sao tốt hơn) là **sai**. So sánh có hệ thống trên 150 hồ sơ cho thấy nhân hệ số `(sao/3)^s` tốt hơn. Kết luận 3 cũng đổi: với tỷ lệ ăn được có nguồn, tham lam theo đ/gram kém DP 3,3% ở 450 g.
- **Evidence mới:** tỷ lệ ăn được từ MEXT; phần 10% của vé nhiều khả năng là phụ thu lễ; mặc định sức ăn 300/450/650 g.
- **Đã cập nhật:** 04 (mục 2, 3, 5), 05 (mục 2, 5), 07. Bảng case study tính lại toàn bộ.
- **Sự cố:** hai subagent dừng do mất mạng, đã cho chạy tiếp.
- **Next action:** nhận kết quả hai subagent (nhà hàng thứ hai; AI tiếng Việt); viết 09–12; review vòng 3 cho bảng mới.

### Checkpoint vòng 1c

- **Evidence mới:** không có benchmark nào cho tên món Việt; hạng vé thật không lồng nhau hoàn toàn (SUMOGOYA); danh sách edge cases có nguồn.
- **Đã cập nhật:** 02 (mục 7), 03 (mục 4, 5, 6, 8), 05 (mục 6, 7), 07.
- **Còn thiếu:** thực đơn chính thức theo hạng vé (cần người mở trình duyệt); quy định số khách tối thiểu, giờ gọi món cuối.
- **Next action:** viết 09, 10, 11, 12, rồi review vòng 3.

### Checkpoint vòng 1d

- **Đã tạo:** 09, 10, 11, 12 (bản đầu).
- **Evidence mới:** `/docs` của FastAPI tải giao diện từ CDN; đã sửa câu "chạy hoàn toàn offline" ở 03, 07, 09, 10.
- **Next action:** review vòng 3 bằng hai subagent **mới** (số liệu và nhất quán 01–12; đóng vai người phản biện và người đọc), sửa lỗi, cập nhật 08.

### Checkpoint vòng 2a — review đóng vai người phản biện

- **Lỗi lớn đã sửa:** demo dị ứng trái với quy tắc an toàn của chính dự án (chưa ai xác nhận thành phần thì không còn món nào). Chuyển phần kết luận sang "Nhà hàng Mẫu"; thêm danh sách món nên hỏi nhà hàng.
- **Evidence mới:** mức chịu sai số của kết luận (15% / 49% / 16%); kết luận giữ phía khi đổi hệ số kịch bản hẹp và rộng.
- **Đã cập nhật:** 04, 05, 06, 07, 09, 10, 11, 12. Kịch bản demo gộp về 10; danh sách quyết định gộp về 12.
- **Next action:** nhận kết quả kiểm toán số liệu; cập nhật 08 thêm vòng 3; kiểm tra lại lần cuối.

### Checkpoint vòng 2b — 17:28, kiểm toán số liệu

- **Xong:** tính lại và sửa 11 nhóm phát hiện; 08 có thêm vòng 3.
- **Evidence mới:** kết luận chính đổi nếu mọi giá thấp hơn 15%; sai lệch ±25% ở một nguyên liệu thì không đổi; quy tắc đ/phần kém DP tối đa 1,4%.
- **File cập nhật:** 04, 05, 07, 08, 09, 10, 11, 12.
- **Next action:** kiểm tra link, secret, số cũ; một lượt review ngắn cho các sửa đổi sau vòng 3; báo cáo.

### Checkpoint cuối — 17:30

- **Xong:** review vòng 4 trên bản cuối, sửa cả tám lỗi. Đủ 12 tài liệu.
- **Evidence mới:** cả ba kết luận chính chỉ chịu được sai số giá chung khoảng 15–20%.
- **Còn tồn tại, cần con người:** cân khối lượng phần; bảng thực phẩm Việt Nam 2007; thuế và phụ thu của nhà hàng; số giờ mỗi tuần.
- **Lý do dừng:** các vấn đề còn lại không giải quyết được bằng nghiên cứu thêm trên web.
- **Next action:** chờ chủ dự án duyệt 10 quyết định ở mục 5 của 12. Không tự sang Phase 1B.
