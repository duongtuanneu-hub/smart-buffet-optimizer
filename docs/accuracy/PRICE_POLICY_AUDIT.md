# Dữ liệu giá theo chính sách D-80 đến D-83

Ngày kiểm tra: 2026-12-29. Không thu thêm giá, không duyệt nguồn, không mở tập kiểm chứng. Cách dùng sổ: [PRICE_LEDGER.md](PRICE_LEDGER.md).

## 1. Hiện dùng được bao nhiêu

| | **Thật** | GIẢ ĐỊNH mọi nguồn "chưa rõ" cho phép và mỗi nơi bán là một chủ đã xác minh |
| :--- | ---: | ---: |
| Nguồn được duyệt | 0 / 36 | 32 / 36 |
| Chủ sở hữu đã xác minh | 0 / 36 | 36 / 36 |
| Quan sát hiệu chỉnh dùng được | 0 / 128 | 42 / 128 |
| Quy cách có giá phát hành được | **0 / 25** | **6 / 25** |

Cột phải là mức trần của dữ liệu đang có, không phải dự báo. Sáu quy cách đó là SEA01 tôm sú, SEA03 ghẹ, SEA05 cua thịt, SEA07L mực lớn, FIS01 cá hồi và MEA01 ba chỉ bò.

- **Không nguồn nào có điều khoản cho phép.** 20 nguồn không tìm thấy điều khoản, 11 nguồn có trang nhưng không nhắc tới sao chép, 1 nguồn không đọc được, 4 nguồn cấm. Vì vậy hôm nay chỉ có thể duyệt nguồn bằng văn bản đồng ý.
- **Loại giá khuyến mãi** làm số dòng ở cột phải giảm từ 54 xuống 42.
- **Chỉ tính lần đọc mới nhất (D-83)** không đổi con số nào ở đây: mỗi sản phẩm mới được đọc trong một ngày. Hai cặp cùng tên, cùng trang nhưng khác khối lượng gói hoặc khác cỡ (`PH060`/`PH061`, `PV079`/`PV080`) vẫn được coi là hai sản phẩm.
- **Mọi giá đọc ngày 2026-12-28:** cần đọc lại từ 2027-01-04, và không phát hành được từ 2027-01-12.
- Giá kiểm chứng (166 dòng) không góp vào bảng này.

Tái lập (bỏ `--ledger` thì dùng sổ của máy):

```bash
sogia report --as-of 2026-12-29
sogia draft --as-of 2026-12-29 --simulate silent not_found unreadable --assume-owners
```

## 2. Nguyên liệu nào cần giá đúng trước

Đổi giá từng món ±10%, ±20%, ±30% trong 18 tình huống mẫu, với engine và giá V1 hiện tại (`accuracy.sensitivity`). Đây là **độ nhạy trên dữ liệu mẫu**, không phải accuracy, và thứ tự có thể khác với thực đơn thật.

| Ưu tiên | Món | Số lần kết luận đổi / số lần thử | Đổi từ mức | Nơi bán có giá đạt (giả định) | Còn thiếu |
| :--- | :--- | ---: | ---: | ---: | :--- |
| 1 | Ghẹ | 4 / 36 | 10% | 3 | Đồng ý, xác minh chủ |
| 1 | Tôm sú | 5 / 72 | 10% | 4 | Đồng ý, xác minh chủ |
| 1 | Ba chỉ bò | 5 / 72 | 10% | 3 | Đồng ý, xác minh chủ |
| 1 | Mực | 7 / 108 | 10% | 3 (lớn), 1 (nhỏ) | Như trên, và **cỡ mực nhà hàng dùng** |
| 2 | Cua | 2 / 36 | 20% | 3 | Đồng ý, xác minh chủ |
| 2 | Hàu | 2 / 108 | 20% | 2 | Thêm 1 nơi bán |
| 3 | Ốc hương | 1 / 54 | 30% | 0 | Có 8 nơi bán đăng nhưng không dòng nào đạt |
| 3 | Cá hồi | 1 / 54 | 30% | 3 | Đồng ý, xác minh chủ |
| 3 | Ngao, nghêu | 1 / 108 | 30% | 2 (sần), 1 (trắng) | Thêm nơi bán, và **loại ngao nhà hàng dùng** |

Ở món ngao và nghêu, chỉ nghêu làm đổi kết luận. 15 món có giá còn lại không làm đổi kết luận ở mức ±30%, nên chưa cần công sức. Ghẹ hấp sẵn (SEA04) và cua hấp sẵn (SEA06) chỉ có một nơi bán; chúng cần giá riêng nếu nhà hàng dùng loại này.

## 3. Nguồn cần xác minh trước

| Đợt | Nguồn | Mở được quy cách nào, nếu cả đợt đồng ý và là các chủ khác nhau |
| :--- | :--- | :--- |
| 1 | `daohaisan`, `haisanhoanggia`, `haisan24h`, `camudo` | SEA01, SEA03, SEA05, SEA07L: 4 trong 5 món đầu bảng |
| 2 | `kingfoodmart`, `homefarm`, `winmart` | MEA01 |
| 2 | `haisanbiendong`, cùng `homefarm` và `daohaisan` (đợt 1) | FIS01 |
| Dự phòng | `24hseamart` | Nơi bán thứ tư của SEA01 |
| 3 | Thêm nơi bán mới cho hàu, ốc hương, ngao | Chưa có tên; chọn khi hai đợt đầu có kết quả |

Đợt 1 không có dự phòng: mỗi quy cách có đúng ba nơi bán (giá SEA01 của `camudo` là khuyến mãi nên không tính), một nơi từ chối hoặc hai nơi cùng chủ là mất giá đó.

Mỗi nguồn cần hai thứ:

1. **Quyền:** văn bản đồng ý, nêu rõ dùng nội bộ hay được công khai trong sản phẩm thương mại.
2. **Chủ:** tên pháp nhân hoặc mã số thuế ở chân trang hay trang giới thiệu, đối chiếu với cổng thông tin đăng ký doanh nghiệp. Hộ kinh doanh có mã số thuế 12 số trùng số định danh cá nhân thì ghi bằng `ownership_proof`, không ghi con số.

## 4. Kế hoạch ít công sức PO nhất (đề xuất)

| Bước | Ai làm | Việc |
| :--- | :--- | :--- |
| 1 | AI | Soạn một mẫu thư xin phép, và phiếu xác minh chủ cho 4 nguồn đợt 1 |
| 2 | **PO** | Gửi 4 thư; ghi câu trả lời |
| 3 | **PO** | Chạy một lệnh `owner` cho mỗi chủ và một lệnh `rights --consent` cho mỗi lô |
| 4 | AI | Chỉ sau khi có đồng ý: đọc lại giá 4 quy cách của các nguồn đó, trong một ngày, lưu trên máy (D-74) |
| 5 | **PO** | Đối chiếu một mẫu ngẫu nhiên khoảng 5 dòng (`sample`, `review`) |
| 6 | AI, **PO** | AI lập bản nháp; PO duyệt |

Không đọc lại giá trước khi có đồng ý, vì giá hết hạn sau 14 ngày và công sẽ mất. Song song, có thể tìm nguồn có điều khoản mở, ví dụ bản tin giá của cơ quan nhà nước; **chưa kiểm tra** nguồn nào như vậy có đúng quy cách cần.

## 5. Dữ liệu đã công khai từ 32 nguồn chưa rõ quyền

Repo là công khai nên các dòng sau ai cũng đọc được. **Chưa xóa gì.**

| File | Dòng từ nguồn chưa rõ quyền | Ai dùng |
| :--- | ---: | :--- |
| `docs/accuracy/data/v2/price_evidence.csv` | 128 / 128 | Lập V2, test, file mô tả của sổ |
| `docs/accuracy/data/v2/price_verification.csv` | 166 / 166 | So sánh V1 và V2, test |
| `docs/accuracy/data/price_observations.csv` | 128 / 128 | Kiểm chứng accuracy lần đầu |
| `docs/sprint/data/food_reference.csv` | 30 / 30 | Tài liệu lịch sử, nguồn của V1 |
| `docs/accuracy/data/portion_evidence.csv` | 8 / 17 | Khẩu phần, không phải giá |
| `docs/sprint/data/demo_scenarios.json` | 8 giá | Tài liệu lịch sử |
| `docs/research/05_DATA_STRATEGY.md`, `docs/sprint/04_FOOD_DATA_RESEARCH.md` | Bảng giá và các giá nêu trong bài | Tài liệu lịch sử |
| `backend/src/smart_buffet/data/demo_catalog.json` (V1 trong app) | 8 giá ghi tên trang, 2 giá hấp sẵn "từ một cửa hàng", 12 giá là trung vị của `food_reference.csv` | App |
| `prototypes/shared/data.js` | 8 giá ghi tên trang, 2 giá hấp sẵn, các giá trung vị | Prototype đã đóng băng |

`price_reference_v2.csv` là số tổng hợp từ file đầu. Dữ liệu của 4 nguồn cấm không còn dòng giá nào ở bản hiện hành (D-72). Bảng liệt kê các chỗ tìm được bằng cách dò tên trang và đối chiếu số; khi làm phương án B cần dò lại. Lịch sử Git vẫn giữ mọi bản cũ.

| Phương án | Được | Mất |
| :--- | :--- | :--- |
| A. Giữ nguyên, ghi rõ tình trạng | Ai cũng tái lập được benchmark | Tiếp tục phân phối dữ liệu chưa có quyền, trái tinh thần D-82 |
| **B. Chuyển dòng thô về máy, repo chỉ giữ danh sách nguồn, quy tắc và kết quả tổng hợp** | Bản hiện hành không còn dòng thô; PO vẫn tái lập được trên máy | Người ngoài không tái lập được; test đọc các file này phải dùng dữ liệu giả lập; lịch sử Git vẫn còn |
| C. Như B, và viết lại lịch sử Git | Sạch hơn | Trái D-72 và quy tắc không rewrite history; bản đã bị sao chép thì không thu lại được |
| D. Xin phép trước, nguồn nào từ chối hoặc im lặng thì làm như B | Giữ được phần được phép | Dữ liệu vẫn công khai trong lúc chờ |

**PO đã chọn B (D-84).** Các bước và việc còn cần PO quyết: [PUBLIC_PRICE_MIGRATION_PLAN.md](PUBLIC_PRICE_MIGRATION_PLAN.md). Đây là đánh giá kỹ thuật, không phải tư vấn pháp lý.
