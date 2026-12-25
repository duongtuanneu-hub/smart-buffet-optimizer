# Kết quả kiểm tra, Phase 2B

Cập nhật 2026-12-25. Chỉ ghi thứ đã chạy thật.

**Trạng thái: PASS cho commit `f80b9b8`**, là bản prototype cuối cùng. Prototype đã đóng băng (D-47). Những phần runner không bao phủ nằm ở mục "Chưa kiểm chứng".

## Vòng 11: PASS, chạy hai lần trên mã đã commit

Commit `f80b9b80f551ecb26de79b5f60a81f4658d4a2eb`, không có thay đổi chưa commit, lần chạy `20261225-105731` và `20261225-113724`, mỗi lần 658 giây, Chrome 159.0.8154.113. Hai lần cho cùng số liệu dưới đây, đối chiếu với `report.md` và `report.json`.

| Hạng mục | Đạt | Trượt | Đã đo bù bằng DevTools | Chưa đo được |
| :--- | ---: | ---: | ---: | ---: |
| Lượt màn hình, tổng 388 | 343 | 0 | 45 | 0 |
| Concept D: 120 lượt, phép thử trạng thái và thao tác | 1.944 | 0 | – | 0 |
| Concept D: contrast | 23.728 | 0 | – | 0 |
| Đổi phong cách ăn ở màn Kết quả | 31 | 0 | – | 0 |

Phép tính và bộ đo: 115 đạt, 0 trượt, 1 dòng ghi chung về placeholder đã được đo bù. Không có lỗi console. **Ảnh của hai lần chạy này chưa được chấm lại về thẩm mỹ**, và không chấm thêm vì prototype đã đóng băng.

## Phép thử mới cho D-46, chạy lần đầu ở vòng 11

- Selftest: ba nhóm phép thử "phong cách ăn". Có trường hợp hai kết luận trái chiều, sát ngưỡng, điểm hòa vốn, sức ăn quanh chỗ giá trị chạm giá vé rồi tụt, không có rau, giới hạn phần, thực đơn trống, dị ứng chưa hỏi, đổi hồ sơ, thử thay đổi, và thêm một phong cách bằng dữ liệu.
- Số kỳ vọng được tính lại bằng một mô hình Python viết riêng, không chạy mã JavaScript của prototype.
- Concept D: thêm hai trạng thái Cân bằng, từ 104 lên 120 lượt; đổi phong cách phải đổi kết luận, cán cân, mốc trên slider sức ăn và phần so sánh, mà không mất hồ sơ hay dị ứng.
- Selftest quét thêm mọi màn hình với cách ăn Cân bằng ở 375px và 1440px: từ 338 lên 388 lượt.
- Runner thêm 31 phép thử bấm đổi phong cách ngay trên màn Kết quả của A, B, C, D, gồm ca một phong cách kết luận được còn phong cách kia chưa đủ dữ liệu.

## Vòng 10: PASS, PO chạy trên mã đã commit

Commit `06d7d656655db1acdf6e5820e2600366ce33bd5a`, không có thay đổi chưa commit, lần chạy `20261225-095911`, 592 giây, Chrome 159.0.8154.113. Đối chiếu trực tiếp với `report.json`.

| Hạng mục | Đạt | Trượt | Đã đo bù bằng DevTools | Chưa đo được |
| :--- | ---: | ---: | ---: | ---: |
| Lượt màn hình, tổng 338 | 299 | 0 | 39 | 0 |
| Concept D: 104 lượt, phép thử trạng thái và thao tác | 1.320 | 0 | – | 0 |
| Concept D: contrast | 19.584 | 0 | – | 0 |

Phép tính và bộ đo: 89 đạt, 0 trượt, 1 dòng ghi chung về placeholder đã được đo bù. Không có lỗi console. 424 ảnh trong `screenshots/`, 156 ảnh trong `concept-d/`. Lần chạy trước đó trên cùng commit, `20261225-094252`, là **NOT VERIFIED**: phần Concept D dừng ở 39/104 lượt vì Chrome không trả lời trong 120 giây.

## Vòng 9: PASS, PO chạy trên mã đã commit

Commit `04c3a6e6107a9f0d063e9df2d368ebc0f6c87c34`, không có thay đổi chưa commit trong mã được thử, lần chạy `20261225-074346`, 576 giây, Chrome 159.0.8154.113. Số liệu đối chiếu trực tiếp với `report.md` và `report.json`.

| Hạng mục | Đạt | Trượt | Đã đo bù bằng DevTools | Chưa đo được |
| :--- | ---: | ---: | ---: | ---: |
| Lượt màn hình, tổng 338 | 299 | 0 | 39 | 0 |
| Placeholder | 39 | 0 | – | 0 |
| Concept D: 104 lượt, phép thử trạng thái và thao tác | 1.168 | 0 | – | 0 |
| Concept D: contrast | 19.584 | 0 | – | 0 |

Phép tính và bộ đo: 89 đạt, 0 trượt, 1 dòng ghi chung về placeholder, đã được 39 phép đo DevTools trả lời. Không có lỗi console. 424 ảnh trong `screenshots/`, thêm 156 ảnh trong `concept-d/`. **Ảnh của lần chạy này chưa được chấm lại về thẩm mỹ.**

## Vòng 8: FAIL, vì máy ngủ giữa lúc chạy

Lần chạy `20261224-222540`, mã sau `c43f2b4` lúc 22:22, kèm 60 mục chưa commit.

| Hạng mục | Đạt | Trượt | Ghi chú |
| :--- | ---: | ---: | :--- |
| Lượt màn hình của selftest, tổng 338 | 299 | 0 | 39 lượt còn lại được đo bù bằng DevTools, đạt |
| Concept D: phép thử | 541 | 3 | Dừng ở 52/78 lượt |
| Concept D: contrast | 9.776 | 0 | |

- **Ba phép thử trượt** đều thuộc thanh sức ăn ở 768px nền tối. Cùng phép thử đó đạt ở 375px sáng, 375px tối và 768px sáng với đúng bản mã này.
- **Nguyên nhân:** nhật ký nguồn điện của macOS ghi máy ngủ do gập nắp lúc 22:27:03, đúng lúc ảnh của lượt này ngừng. Sau đó máy chỉ thức vài giây mỗi lần, tới khi `Runtime.evaluate` hết giờ. Không thấy dấu hiệu lỗi của prototype.
- **Kết quả vẫn giữ là FAIL**, không đổi thành PASS. 1440px và nền tối 768px của bản 22:22 chưa được xác minh.

### Chạy lại sáng 2026-12-25: NOT VERIFIED

Lần chạy `20261225-073019`, 536 giây, 0 FAIL, không có lỗi console. Mã được sửa trong lúc chạy nên runner tự kết luận **NOT VERIFIED**, và không phần nào của lần chạy này dùng để nghiệm thu bản hiện tại. Phần thử riêng của Concept D xong 78/78 lượt lúc 07:32, trước khi file prototype đầu tiên được sửa, và không trượt phép thử nào; điều này củng cố kết luận rằng ba lỗi ở vòng 8 là do máy ngủ.

### Runner và selftest sau vòng 8, đã chạy ở vòng 9

- Runner nhận ra máy đã ngủ trong lúc chạy và ghi vào báo cáo. FAIL đã có vẫn là FAIL.
- Concept D thêm cỡ 600px: từ 78 lên 104 lượt.
- Phép thử mới: thanh cân không cắt qua nhãn, câu "dễ thay đổi" phải nói rõ mức nào, món chỉ có đĩa trống cũng bị kiểm xem có được tính không.
- Selftest thêm phép thử cho thông báo: gộp trùng không được làm mất nút hoàn tác, lời nhắc khôi phục dị ứng không bị đẩy ra, dị ứng tự khai không mất mà không được nhắc. Thêm phép thử chỉ hỏi gram khi món thiếu gram.

## Vòng 7: PASS, chạy bởi Antigravity

Commit gốc `c43f2b4ca90fe38c052f2e9c2988d35c2178fe21` **kèm 58 file chưa commit trong `prototypes/`**, lần chạy `20261224-220740`, 541 giây, Chrome 159.0.8154.113, tỉ lệ điểm ảnh 1,8. Số liệu đối chiếu trực tiếp với `report.md`.

| Hạng mục | Đạt | Trượt | Đã đo bù bằng DevTools | Chưa đo được |
| :--- | ---: | ---: | ---: | ---: |
| Lượt màn hình, tổng 338 | 299 | 0 | 39 | 0 |
| Placeholder | 39 | 0 | – | 0 |
| Concept D: 78 lượt, phép thử trạng thái và thao tác | 816 | 0 | – | 0 |
| Concept D: đoạn chữ đo contrast | 14.682 | 0 | – | 0 |

Phép tính và bộ đo: 79 đạt, 0 trượt, 1 ghi chú chung về placeholder (đã được 39 phép đo DevTools trả lời). Font tiếng Việt kiểm đạt (0 vá font): A 884, B 1.264, C 1.248, D 424 đoạn. Không có lỗi console hay exception. 424 ảnh trong `screenshots/` và 116 ảnh trong `concept-d/`.

## Vòng 6: lần đầu chạy bản D thiết kế lại, PASS, chạy bởi Antigravity

Commit gốc `c43f2b4ca90fe38c052f2e9c2988d35c2178fe21` **kèm 57 file chưa commit trong `prototypes/`**, lần chạy `20261224-215654`, 541 giây, Chrome 159.0.8154.113.

| Hạng mục | Đạt | Trượt | Đã đo bù bằng DevTools | Chưa đo được |
| :--- | ---: | ---: | ---: | ---: |
| Lượt màn hình, tổng 338 | 299 | 0 | 39 | 0 |
| Concept D: 78 lượt, phép thử trạng thái và thao tác | 816 | 0 | – | 0 |
| Concept D: đoạn chữ đo contrast | 14.616 | 0 | – | 0 |

Xem ảnh thật ở vòng 6 phát hiện 5 vấn đề UI/UX (cắt CTA 1440×900, toast trùng lặp giống hệt nhau, đĩa lệch hàng trên tablet, tên món đầu bị chật ở 375px, thiếu hairline sticky header/footer trong dialog). Phần lớn đã xử lý ở vòng 7.

Kiểm chứng riêng do Antigravity báo cáo, **không có log trong repo để đối chiếu lại**:
- 24/24 ảnh JPEG của Concept D đều kích thước `720×720`, khớp 100% với `credits.js` (2,48 MB); 4 món thiếu ảnh hiển thị đĩa gốm trống.
- 2 bộ font woff2 (`Newsreader`, `Be Vietnam Pro`) + 2 file giấy phép OFL (`220,9 KB`).
- 0 lời gọi mạng (`fetch`/`XHR`/`WebSocket`/`sendBeacon`) trong `prototypes/`; 0 link Markdown tương đối hỏng.
- Thuật toán DP cài đặt độc lập bằng Python trên 28 món từ `prototypes/shared/data.js`: khớp 9/9 số Premium P1 (`426.099 / 793.275 / 1.487.391`), P2 (`230.930 / 451.869 / 847.254`), P3 (`311.195 / 580.299 / 1.088.061`); Finding #11 (`187.5 * 0.28`) làm tròn đúng thành `55`.

**PASS này không bao gồm:** Safari, Firefox, Windows, điện thoại thật; trình đọc màn hình thật; thao tác kéo thả bằng tay/cảm ứng.

## Vòng 5: lần đầu Concept D chạy thật, PASS

Commit `c43f2b4ca90fe38c052f2e9c2988d35c2178fe21`, lần chạy `20261224-205430`, 513 giây, Chrome 159. Không có file nào chưa commit lúc chạy. Số liệu đối chiếu trực tiếp với `report.json`.

| Hạng mục | Đạt | Trượt | Đã đo bù bằng DevTools | Chưa đo được |
| :--- | ---: | ---: | ---: | ---: |
| Lượt màn hình, tổng 338 | 299 | 0 | 39 | 0 |
| Placeholder | 39 | 0 | – | 0 |
| Concept D: 78 lượt, phép thử trạng thái và thao tác | 564 | 0 | – | 0 |
| Concept D: đoạn chữ đo contrast | 8.154 | 0 | – | 0 |

Phép tính và bộ đo: 79 đạt, 0 trượt, 1 dòng ghi chung NOT VERIFIED về placeholder, đã được 39 phép đo DevTools trả lời. Không có lỗi console, không có chữ bị vá bằng font khác. 423 ảnh trong `screenshots/` và 54 ảnh trong `concept-d/`.

**PASS này không bao gồm:** Safari, Firefox, Windows, điện thoại thật; trình đọc màn hình; thao tác kéo bằng tay. Máy cũng không bắt được bốn lỗi mà người xem ảnh thấy: chữ bị cắt trong ô chọn, điểm trên cân đè lên chữ, tổng tiền lệch 1.000đ, nút "Đổi" rớt dòng. Bộ thử mới có thêm phép thử cho hai lỗi giữa; hai lỗi kia được bỏ ở gốc.

### Runner sau vòng 5, đã chạy ở vòng 6

Thêm ảnh cả trang với mọi phần giải thích đang mở, bữa cân bằng và câu trả lời dị ứng đã ghi, ở 3 cỡ và 2 nền. Thêm phép thử: font đi kèm tải được, mọi ảnh món có ghi nguồn, lời nhắc dị ứng nằm trong màn hình đầu, điều đã biết không bị hỏi lại. Không đổi ngưỡng, không bỏ phép thử nào.

## Vòng 4: chạy lại sau khi sửa, PASS

Commit `a0140b83eb7a9865a941f27ef19f9b821a457bf6`, lần chạy `20261224-193704`, 408 giây, Chrome 159.0.8154.113, tỉ lệ điểm ảnh 1,8. Không có file nào chưa commit lúc chạy. Số liệu đối chiếu trực tiếp với `report.json`.

| Hạng mục | Đạt | Trượt | Đã đo bù bằng DevTools | Chưa đo được |
| :--- | ---: | ---: | ---: | ---: |
| Lượt màn hình, tổng 325 | 286 | 0 | 39 | 0 |
| Placeholder | 39 | 0 | – | 0 |

Phép tính và bộ đo: 77 đạt, 0 trượt, 1 dòng NOT VERIFIED (giải thích ngay dưới).

| Phần | Contrast đạt | Trượt | Đoạn chữ đã kiểm font |
| :--- | ---: | ---: | ---: |
| Men Ngọc | 7.669 | 0 | 893 |
| Đường Hòa Vốn | 9.755 | 0 | 1.270 |
| Cân Đồng Hồ | 10.147 | 0 | 1.254 |
| Trang so sánh | 814 | 0 | – |

Không có lỗi console, không có lượt phải làm lại, không có chữ bị vá bằng font khác. 399 ảnh.

**Vì sao báo cáo ghi 40 chỗ placeholder mà chỉ có 39 phép đo?** Số đo thật là 39, khớp đủ 39 chỗ. Chỗ thứ 40 là một dòng ghi chung của selftest ("trình duyệt không cho đọc màu placeholder"), không phải một ô nhập. Runner cộng nhầm dòng này vào số chỗ. Kết luận PASS không bị ảnh hưởng. Runner đã sửa để chỉ đếm chỗ đo thật.

**Những sửa đổi của vòng 3 đã được xác nhận khi chạy:** 7 đoạn chữ ở hồ sơ A, chữ ẩn trên mặt cân C, đủ 39 placeholder, vùng chạm 44px, chữ vá font ở C. Dấu tiếng Việt với font mới: đã xem hai ảnh (`a-results-1440-light`, `c-results-1440-light`), dấu nằm đúng chỗ. Phần còn lại của 399 ảnh chưa được xem lại.

## Vòng 3: runner tự động chạy thật trên Chrome, TRƯỚC khi sửa

Cột "Chạy lại" ghi trạng thái lúc đó. Kết quả chạy lại nằm ở vòng 4.

Commit `325e0840361382064f290166d368c7191328ef6a`, lần chạy `20261224-185831`, tỉ lệ điểm ảnh 1,8. Số liệu đối chiếu trực tiếp với `report.json`.

| Hạng mục | PASS | FAIL | NOT VERIFIED |
| :--- | ---: | ---: | ---: |
| Phép tính và bộ đo | 74 | 0 | 1 |
| Lượt màn hình, tổng 325 | 276 | 4 | 45 |
| Men Ngọc, 105 lượt | 88 | 4 | 13 |
| Đường Hòa Vốn, 105 lượt | 79 | 0 | 26 |
| Cân Đồng Hồ, 105 lượt | 99 | 0 | 6 |
| Trang so sánh, 10 lượt | 10 | 0 | 0 |
| Placeholder đo bằng DevTools | 6 | 0 | 0 |

Đoạn chữ đo contrast: 28.186 đạt, 7 trượt, 67 chưa đo được. Chụp được 105/105 ảnh.

| Vấn đề | Loại | Nguyên nhân | Cách xử lý | Chạy lại |
| :--- | :--- | :--- | :--- | :--- |
| 7 đoạn chữ trượt ở hồ sơ A, 1440px | **Lỗi ứng dụng** (bố cục) | Màu chữ đúng. Khung tóm tắt bám màn hình trượt xuống đè lên lựa chọn "Cân bằng" và "Nhiều món khác nhau và có rau", nên chữ nằm trên nút màu ngọc. Hai ảnh hồ sơ chỉ chụp màn hình đầu nên không thấy chỗ này | Khung có vùng bao riêng, dừng trước phần lựa chọn | NOT VERIFIED |
| 28 chữ trên mặt cân C ở trang So sánh | **Lỗi bộ kiểm thử** | Các chữ này được ẩn có chủ ý ở màn hẹp, giá trị có ở dòng chữ bên dưới. Chrome vẫn trả về khung chữ cũ của phần tử đã ẩn | Bỏ qua chữ có phần tử cha bị ẩn. Có phép thử riêng | NOT VERIFIED |
| 39 placeholder | **Giới hạn đo của trình duyệt** | JavaScript không đọc được màu placeholder | Runner đo bằng DevTools ở đủ 39 tổ hợp ô, bề rộng, theme, trạng thái; chỉ khớp hoàn toàn mới ghi là đã có phép đo độc lập | NOT VERIFIED |
| `input#fl-all` 41px, chip "Cá" 43px | Cải thiện nhỏ, trên mức tối thiểu 24px | Chữ ngắn | Rộng tối thiểu 44px | NOT VERIFIED |
| `button.tip` 28px, skip link chồng lấn | Ghi chú sai của bộ kiểm thử | Vùng bấm thật của nút là 47px. Skip link chỉ chồng khi nằm ngoài mép trên của trang | Đo vùng bấm thật; bỏ điểm nằm ngoài trang. Mức FAIL 24px không đổi | NOT VERIFIED |
| Chữ tiếng Việt vỡ ở A và C | **Lỗi ứng dụng**, máy không bắt được, người xem ảnh thấy | A: trong Palatino của macOS, dấu của "ế" thò ra ngoài ô chữ 0,19em, dấu của "ề" lùi trái 0,2em. C: Avenir Next Condensed Bold và Heavy không có ư, ơ, ế, ạ. Đã đo trong file font | A dùng Baskerville. C dùng Demi Bold cho mọi độ đậm | NOT VERIFIED |

Các lỗi thị giác khác: [VISUAL_AUDIT](VISUAL_AUDIT.md).

### Runner sau vòng 3

- Vẫn một lệnh. Báo cáo ghi commit được kiểm tra và cảnh báo nếu có file chưa commit, để không dùng ảnh cũ nghiệm thu bản mới.
- Tách năm loại: đạt, trượt, đã có phép đo độc lập, chưa đo được bằng máy, cần người xem.
- Chụp cả phần phải cuộn, thêm C ở 390 và 768px, thêm trường hợp dị ứng và chưa đủ dữ liệu.
- Kiểm tra font: chữ phải vẽ bằng hai font là FAIL. Phép này không phát hiện dấu đặt lệch trong một font, nên vẫn cần nhìn ảnh.

## Vòng 2: selftest bản 2 chạy thật trên Chrome

Commit `b17b0bd`, tỉ lệ điểm ảnh 1,8. Số liệu lấy từ tin nhắn của PO; file báo cáo đầy đủ không tới được phiên làm việc.

| Hạng mục | Kết quả thật |
| :--- | :--- |
| Phép tính | 30/30 PASS |
| ResizeObserver | PASS. Lỗi ở bản 1 đã hết |
| Contrast | 28.318 đạt, 0 trượt, 71 chưa đo được |
| Phép thử của bộ đo | 1 FAIL (kích thước 24px và 44px) |
| Màn hình | 1 FAIL (B, mong `optimize`, thực tế `results`, 1440 sáng, sau khi đổi cỡ) |
| Cảnh báo | `button.hp` chồng lấn 36 lần; cả bốn phần báo tab bị ẩn |

| Vấn đề | Kết luận sau điều tra | Cách xử lý | Chạy lại |
| :--- | :--- | :--- | :--- |
| 23,993px thay vì 24px | **Phép thử sai.** Chrome lưu kích thước theo bước 1/64 điểm ảnh thiết bị và làm tròn xuống: 24 × 1,8 = 43,2 thành 43,1875, chia lại 1,8 được 23,99306. 44px cũng vậy. 20px không lệch vì 20 × 1,8 = 36 chẵn | Dung sai đúng một bước lưu (0,0087px ở tỉ lệ 1,8). Ngưỡng vẫn 24 và 44. Có phép thử cho 20; 23; 23,5; 23,99; 24; 43,99; 44; 48px | NOT VERIFIED |
| B ở `results` thay vì `optimize` | **Selftest sai.** B chủ ý tự chuyển sau 3,3 giây; vòng đổi cỡ của selftest đo sau mốc đó | Đo trễ thì mở lại màn hình và đo lại, tối đa 3 lần. Chuyển sớm hơn 3,3 giây, sang màn khác, hoặc A và C tự chuyển vẫn là FAIL. Thêm phép thử riêng cho việc tự chuyển. Không đổi concept B | NOT VERIFIED |
| `button.hp` chồng lấn | **Có lỗi thật ở ứng dụng.** Phần lớn cảnh báo là hai khung chữ nhật giao nhau trong khi hai đĩa tròn cách nhau. Nhưng hình đĩa là khung vuông và cũng nhận bấm, nên bấm gần mép đĩa này có thể chọn nhầm đĩa bên cạnh | Hình bên trong không nhận bấm, nút tròn tự bắt đúng hình tròn. Dời ba đĩa 2 đến 6% để hai cặp còn chạm mép tách ra. Selftest hỏi trình duyệt từng điểm thay vì so khung | NOT VERIFIED |
| 39 placeholder | **Trình duyệt giới hạn.** Chrome không cho JavaScript đọc màu placeholder. Tính tay từ mã màu: thấp nhất 6,22 (B sáng), ngưỡng 4,5 | Selftest giữ NOT VERIFIED. Runner đọc màu đã tính bằng DevTools rồi đo | NOT VERIFIED |
| 32 chữ SVG ở C (`d-unit`, `d-be-num`) | **Chưa xác định được nguyên nhân chắc chắn.** Cả hai loại nằm trong nhóm có `transform`; giả thuyết là điểm hỏi không trúng chữ. Không thấy lỗi hiển thị khi đọc mã | Khi hỏi điểm không trúng, đo theo thứ tự vẽ của SVG, chỉ khi điểm đo nằm trong khung chữ. Bị cắt hoặc có hình ghép phủ lên thì vẫn NOT VERIFIED kèm tọa độ. Chữ đơn vị được ẩn khi mặt cân đã bị che kín | NOT VERIFIED |
| Cảnh báo tab bị ẩn ở cả bốn phần | **Selftest sai ở cách ghi.** Chỉ một lần mất hiển thị là cả bốn phần bị đánh dấu. Không thấy chỗ nào selftest tự cuộn sau khi bắt đầu; nguyên nhân có thể là cửa sổ khác che kín Chrome hoặc trang bị cuộn | Khung xem thử được ghim khi chạy. Tab ẩn thì tạm dừng, chỉ làm lại đúng lượt bị ảnh hưởng, ghi thời điểm và lý do, có nút chạy lại riêng các lượt đó | NOT VERIFIED |

### Selftest bản 3

- 325 lượt: ba concept mỗi concept 105, trang so sánh 10. Một phần chỉ PASS khi đủ số lượt, không lỗi và không còn gì chưa đo.
- Không xóa phép thử nào. Ngưỡng contrast vẫn 4,5 và 3. Ba chỗ đổi cách đo: dung sai một bước lưu, chồng lấn theo điểm bấm thật, và đánh dấu mất hiển thị theo từng lượt.
- Thêm mẫu tái hiện từng lỗi ở trên, gồm cả mẫu phải trượt.
- Thêm nút tải báo cáo JSON.

### Runner tự động

[run_qa.py](run_qa.py) dùng thư viện chuẩn của Python và Chrome có sẵn, không cần cài gì. Nó chạy Chrome ẩn với hồ sơ tạm, chạy toàn bộ selftest, đo placeholder bằng DevTools, gom lỗi console và exception, chụp 105 ảnh, rồi ghi `report.json` và `report.md` vào `prototypes/qa/out/` (không commit). Claude không chạy được Python hay Chrome trong phiên này, nên **runner mới chỉ được đọc và kiểm tra cú pháp bằng trình soạn thảo**. Playwright không có trên máy và không cần tới.

## Vòng 1: selftest bản 1

### Lần chạy thật trên Chrome, TRƯỚC khi sửa

Phép tính: **30/30 PASS**. Đây là lần đầu `simulation.js` chạy thật. Giao diện: cả ba concept FAIL, mỗi concept 96 lượt.

| Concept | Lỗi được báo | Số lần báo | Kết luận sau điều tra |
| :--- | :--- | ---: | :--- |
| B | `ResizeObserver loop completed with undelivered notifications` | 96 | **Lỗi thật của ứng dụng**, nhưng chỉ xảy ra một lần ở trang chủ, khi khung đổi từ 1440 sang 375px. Selftest gửi lại toàn bộ lỗi cũ ở mỗi lượt nên thành 96 |
| B | Vùng chạm dưới 24px, nút "Món" | 5 | **Lỗi CSS thật** |
| A | Vùng chạm dưới 24px, nút "Sửa" | 7 | **Lỗi CSS thật** |
| A | Contrast 1.00, "Giá vé 675.000đ" và "Giá vé 459.000đ" | 40 và 10 | **Selftest đo sai.** Nhãn nằm ngoài vạch giá rộng 2px; selftest lấy màu của vạch làm nền. Tính lại trên nền thật: thấp nhất 10,46 |
| C | Contrast 1.35, "Giá trị cao nhất" | 5 | **Selftest đo sai.** Nền thật là cần gạt màu men, một phần tử anh em mà selftest không xét. Tính lại: 7,92 nền sáng, 5,59 nền tối |
| A | 394 đoạn chữ không đo được | – | Chữ trên nền gradient, trong suốt hoặc nhóm có opacity. Bản 2 tính được các trường hợp này |

### Sau khi sửa

Cột "Chạy thật" ghi theo lần chạy bản 2 ở trên.

| Lỗi | Cách sửa | Kiểm tra tĩnh | Chạy thật |
| :--- | :--- | :--- | :--- |
| ResizeObserver, B | Quan sát phần tử dò cao 0px, callback không còn đổi cỡ thứ đang được quan sát. Sửa cả chỗ cùng kiểu ở bản đồ của màn Thử thay đổi | Reviewer độc lập lần theo mô hình xử lý của đặc tả: không còn vòng lặp | PASS ở bản 2 |
| Nút "Món", "Sửa" | `min-width: 44px` | Không có rule nào ghi đè | PASS ở bản 2, không còn FAIL dưới 24px |
| Vùng chạm khác | Các điều khiển chính lên 44px ở màn hẹp hoặc thiết bị cảm ứng | Đọc CSS | NOT VERIFIED |
| Contrast thật, tìm thêm khi rà | A: bước đang chờ ở màn Tính toán (khoảng 2,0 lên 4,6) và chữ phụ trên mặt bàn (4,34 lên 4,62); viền điều khiển ở A và C lên trên 3 | Reviewer tính lại khoảng 110 cặp, thấp nhất 4,61 | Chữ: PASS ở bản 2, 0 trượt. Viền: selftest không đo |

### Selftest bản 2

- Không xóa test nào, ngưỡng contrast giữ 4,5 và 3. Mục tiêu 24px chặt hơn trước.
- Contrast đo theo thứ thật sự nằm dưới chữ, tính cả lớp trong suốt, gradient và opacity. Đo thêm chữ SVG, giá trị trong ô nhập và placeholder.
- Có mẫu dựng sẵn biết trước đáp án, gồm cả mẫu phải trượt, để chứng minh bộ đo không đạt nhờ bỏ qua lỗi. Có mẫu tái hiện lỗi ResizeObserver theo cách viết cũ.
- Thêm bước đổi cỡ khi từng màn hình đang mở, và đo cả trang so sánh. Tổng 322 lượt.
- Kết quả có ba trạng thái. Concept còn phần chưa đo được thì ghi NOT VERIFIED, không ghi PASS.
- Không đo: dialog, thông báo, trạng thái hover, mục lục của A, tab nhập liệu không mở mặc định, viền và hình không phải chữ.

## Vì sao Claude không tự render

| Cách | Kết quả |
| :--- | :--- |
| Chrome headless | **BLOCKED.** Sandbox chặn tạo unix socket (`Failed to bind() … Operation not permitted`) |
| Firefox headless | **BLOCKED.** Tiến trình crash khi khởi động trong sandbox |
| Node | **BLOCKED.** Không có trên máy và bị cấm trong cấu hình; không dùng interpreter khác để thay |

## Đã kiểm tra tĩnh

| Kiểm tra | Kết quả | Evidence |
| :--- | :--- | :--- |
| Ngoặc, chuỗi, template của 10 file JS và script trong 2 file HTML | PASS | 12/12 cân; ba mẫu cố ý làm hỏng đều bị phát hiện. Đây không phải JS parser |
| Ngoặc CSS ba concept | PASS | Số ngoặc mở bằng số ngoặc đóng ở cả ba file |
| Link và script nội bộ | PASS | Mọi `src`, `href` tương đối trỏ tới file có thật |
| Không gọi mạng, không ghi storage | PASS | Tìm `fetch`, `XMLHttpRequest`, `localStorage`, `sessionStorage`, `cookie`, `WebSocket`, `sendBeacon`: không có trong ba concept |
| Phép tính, tính lại bằng chương trình DP độc lập | PASS cho **dữ liệu và công thức** | Bảng dưới. Chính `simulation.js` đã PASS 30/30 trên Chrome của PO |
| Đọc mã độc lập | Xem [REVIEW.md](REVIEW.md) | Review của AI |

Premium trên menu 27 món, tính bằng chương trình awk riêng, khớp số đã công bố ở `docs/sprint/data/optimization_test_vectors.json`:

| Hồ sơ | Thận trọng | Cơ sở | Lạc quan | So với test vector |
| :--- | ---: | ---: | ---: | :--- |
| 450 g | 426.099 | 793.275 | 1.487.391 | Khớp |
| 450 g, dị ứng giáp xác | 230.930 | 451.869 | 847.254 | Cơ sở, lạc quan khớp. Thận trọng cao hơn 1.181đ vì menu có thêm món |
| 300 g | 311.195 | 580.299 | 1.088.061 | Khớp |

## Chưa kiểm chứng

| Hạng mục | Trạng thái |
| :--- | :--- |
| Concept D: thẩm mỹ sau lượt sửa cuối | NOT VERIFIED, chưa chấm lại trên ảnh của vòng 9 |
| Safari | NOT VERIFIED |
| Giao diện dưới màn hình đầu và trường hợp khai dị ứng của A, B, C | Máy đo PASS ở vòng 4; ảnh đã có, chưa xem hết |
| Hộp thoại của A, B, C | NOT VERIFIED |
| Dấu tiếng Việt với font mới ở A và C | Đã xem hai ảnh, đúng chỗ; các màn khác chưa xem |
| Kéo thả bằng chuột, cảm ứng; độ mượt | NOT VERIFIED |
| Bàn phím, trình đọc màn hình | NOT VERIFIED |
| Portal: đồng bộ ba khung, đổi cỡ màn hình | NOT VERIFIED |

## Cách kiểm tra

```bash
python3 prototypes/qa/run_qa.py --open
```

`--open` mở trang so sánh ở màn Kết quả sau khi chạy xong.

Runner in ra đường dẫn báo cáo khi xong. Claude đọc được báo cáo và ảnh trong `prototypes/qa/out/` ở phiên sau, không cần chép tay. Mặc định chạy ở tỉ lệ điểm ảnh 1,8, đúng tỉ lệ đã gây lỗi; đổi bằng `--dpr`.

Chưa rõ Chrome mô tả lỗi ResizeObserver cài sẵn ra sao qua DevTools. Nếu báo cáo có một dòng chỉ ghi "Uncaught" ở `qa/selftest.html`, đó nhiều khả năng là lỗi cài sẵn này, cần xem lại bộ lọc của runner chứ không phải prototype.

Nếu runner báo BLOCKED, mở `prototypes/qa/selftest.html` bằng Chrome, bấm "Chạy phần hai", rồi bấm "Tải báo cáo JSON". Mẫu tái hiện lỗi cũ cố ý sinh dòng "ResizeObserver loop" trong Console của trang này.
