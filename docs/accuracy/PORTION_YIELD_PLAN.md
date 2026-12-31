# Kế hoạch kiểm chứng miễn phí: tỷ lệ ăn được và khối lượng một phần

Ngày 2026-12-28, do AI thu thập, PO chưa duyệt. Số liệu ở [yield_observations.csv](data/yield_observations.csv) (YV) và [portion_evidence.csv](data/portion_evidence.csv) (BP). Mã YC, YH, PC, PH là dữ liệu đã có trong repo.

## Hai đầu vào tác động khác nhau

Theo công thức trong `modules/optimizer/engine/use_cases/portions.py`: giá trị = giá × khối lượng mua, còn sức ăn bị trừ = khối lượng mua × tỷ lệ ăn được.

- **Tỷ lệ ăn được** quyết định giá trị trên mỗi gram sức ăn (giá / tỷ lệ). Tỷ lệ thật thấp hơn thì món đó lợi hơn app đang tính, và ngược lại.
- **Khối lượng một phần** nhân đều vào cả hai vế. Khi sức ăn là giới hạn, nó gần như triệt tiêu. Nó quan trọng khi số phần bị giới hạn. Đây là suy ra từ công thức, chưa chạy thử solver.

## 1. Tỷ lệ ăn được: đã có gì

| Món | App | Khoảng đọc được, trên cả con sống | Nguồn độc lập | Nhận xét |
| :--- | ---: | :--- | :--- | :--- |
| Cua | 0,30 | 0,25-0,37 | 3: YC003, YV013-014, YV015-016 | App nằm trong khoảng. Nghiên cứu cua Cà Mau cho 0,31-0,37, không tính gạch |
| Ghẹ xanh | 0,35 | 0,26-0,38 | 4, trong đó 2 thứ cấp: YC002, YV001-002, YV003, YV006 | App nằm trong khoảng, hơi cao. YV001-002 cân thịt đã hấp nên thấp hơn thịt sống |
| Tôm sú | 0,45 | Dưới 0,60 (cận trên) | 1: YV009 | Chưa có số đo trực tiếp đúng loài. Bằng chứng gián tiếp nghiêng về 0,54-0,57, tức app có thể thấp |
| Mực ống | 0,70 | 0,70-0,80 | 1 (MEXT): YC004, YV017-018 | App ở đáy khoảng. Loài gần mực ống nhất cho 0,80 |
| Ốc hương | 0,45 | 0,30-0,40 | 1, đã có: YH002 | App cao hơn khoảng. Không tìm được nguồn mới đọc được |
| Nghêu, ngao | 0,35 | 0,06-0,26 | 2: YV025, YH004 (cận trên) | App cao hơn cả hai. YV025 là nghêu hoang dã gầy, coi là cận dưới |
| Hàu | 0,25 | 0,06-0,25 | 2: YV022, YC005 | Mâu thuẫn. YV022 là hàu đá hoang dã, không giống hàu sữa nuôi |
| Cánh gà | 0,65 | Không có thêm | 1, đã có: YC012 | Giữ nguyên |
| Sườn heo | 0,70 | Không có thêm | 1, đã có: YC017 | Giữ nguyên |

Theo định nghĩa ở DATA_AUDIT, chưa món nào đạt VERIFIED: cần 3 nguồn **cùng loài**, lệch không quá ±20%. Ghẹ gần nhất nhưng hai nguồn là thứ cấp.

## 2. Khối lượng một phần: đã có gì

- **Không tìm thấy** trang nào ghi gram của một phần buffet hải sản, lẩu hay nướng ở Việt Nam. `portion_g` vẫn là giả định.
- Tính được bằng số học từ cỡ con/kg (BP009-BP017): tôm sú 33-50 g/con, ghẹ 250-333, cua 300-400, hàu sữa 50-67, ốc hương 17-20, nghêu 18-22, mực 83-125. Đây là khối lượng một con, **không phải** một phần.
- Tổng một bữa: hướng dẫn dự trù buffet cộng lại 450-625 g/người (BP004, blog, không phải số đo). Khảo sát lẩu Trùng Khánh ghi 588,7 g (BP005, chỉ là snippet). Mức mặc định 450 g của app không mâu thuẫn, nhưng cũng chưa được chứng minh.

## 3. Việc nên làm, xếp theo tác động

| # | Việc | Cách làm miễn phí | Ai làm |
| :--- | :--- | :--- | :--- |
| 1 | Tôm sú: 0,45 hay khoảng 0,55 | Đọc toàn văn YV009; tìm thêm một nghiên cứu cân thịt bóc sạch trên cả con. Giá cao nên lệch 0,10 làm giá trị trên mỗi gram sức ăn đổi khoảng 18% | AI |
| 2 | Nghêu, ốc hương: app cao hơn mọi nguồn cùng loài hoặc cùng chi | PO xem xét hạ số, hoặc mở rộng khoảng. Khoảng ±20-25% hiện tại không phủ tới 0,26 của nghêu và 0,30 của ốc hương | PO quyết |
| 3 | Đổi `portion_g` sang số con × khối lượng một con | Người dùng đếm con dễ hơn đoán gram. Dùng bảng BP, không cần cân | AI đề xuất, PO quyết |
| 4 | Mực: 0,70 hay 0,75-0,80 | Tìm nguồn ngoài MEXT cho chi Uroteuthis | AI |
| 5 | Hàu | Chốt loài và cỡ hàu của món trước, rồi mới tìm nguồn | PO chốt, AI tìm |
| 6 | Bảng thành phần thực phẩm Việt Nam, cột thải bỏ | Tìm kiếm không ra bản đọc được. PO có sách hoặc PDF hợp lệ thì tra 9 món trong một lần | PO, tùy chọn |

## 4. Đo ở nhà, khi nào tiện mua

Không mua riêng để đo. Lần nào vốn đã mua thì cân thêm hai lần: **cả con trước khi nấu**, và **vỏ, xương, đầu bỏ lại**. Với món đã nấu, cân cả phần thịt chín vì nước mất khi nấu làm phép trừ bị sai.

| Hàng | Số lượng đủ dùng | Trả lời được |
| :--- | :--- | :--- |
| Tôm sú | 10 con | Tỷ lệ ăn được, và khối lượng mỗi con so với cỡ ghi |
| Nghêu | 0,5 kg | Tỷ lệ thật của nghêu Việt Nam; ghi cả nước chảy ra |
| Ốc hương | 0,5 kg | Tỷ lệ ăn được |
| Mực ống | 2-3 con | Tỷ lệ sau khi bỏ nội tạng, mắt, mai |
| Cánh gà, sườn heo | Một lần mua | Xương bỏ lại |

## 5. Chỉ đến quán mới biết

- Một phần trên quầy hoặc một đĩa gọi thêm là bao nhiêu con, bao nhiêu gram.
- Cỡ con quán dùng: có thể nhỏ hơn cỡ bán lẻ, nhất là ghẹ và tôm.
- Có giới hạn số phần hay không. Khi đó `portion_g` mới thành đầu vào quan trọng.

Rẻ nhất là **đếm con và chụp ảnh đĩa cạnh một vật chuẩn**, không cần cân, rồi nhân với khối lượng một con. Cân ghẹ hấp ở quán thì chia cho khoảng 0,70 để về khối lượng mua (YV008: hấp 30 phút và để nguội, nên hệ số này là tạm).
