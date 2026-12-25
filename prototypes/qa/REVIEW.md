# Independent review, Phase 2B

Ngày 2026-12-24. Bốn subagent AI độc lập review, mỗi agent chỉ được đọc và không nhận kết luận của người viết. **Đây là review của AI bằng cách đọc mã, chưa ai nhìn giao diện chạy thật.** Không thay việc duyệt của Product Owner.

## Phạm vi và kết quả vòng 1

| Reviewer | Phạm vi | High | Medium | Low |
| :--- | :--- | ---: | ---: | ---: |
| QA và accessibility | Concept A, shared, portal, selftest | 3 | 11 | 8 |
| QA và accessibility | Concept C | 4 | 9 | 9 |
| QA và accessibility | Concept B | 3 | 10 | 11 |
| Design critic | Cả ba concept và portal | 22 vấn đề, không chia mức | | |

Không reviewer nào thấy lỗi syntax, hàm hoặc id không tồn tại, XSS, hay câu gọi món là "an toàn".

## Finding đáng chú ý nhất và cách xử lý

| Finding | Xử lý |
| :--- | :--- |
| Phương án thử ở C bỏ dị ứng đã khai mà không báo | Phương án thử luôn giữ dị ứng đã khai; lớp shared cũng chặn |
| C không gắn nhãn món có chất người dùng khai dị ứng | Thêm nhãn chữ ở thẻ món và chi tiết |
| B: chọn hồ sơ mẫu xóa lặng lẽ dị ứng tự khai | Hỏi lại trước khi thay; ở A và C là thông báo kèm nút Khôi phục |
| Hiện "0đ" khi chưa món nào xác minh | Ghi "Chưa có món nào tính được" kèm lý do |
| Selftest có thể báo đạt sai: bỏ qua chữ đang mờ dần, không thấy phần tràn bị cắt | Kết thúc animation trước khi đo, đếm số chữ không đo được, đo từng phần tử vượt mép |
| Thông báo bị dialog che và trình đọc màn hình không đọc | Thông báo nằm trong dialog đang mở |
| Portal ưu ái concept A: cột rộng hơn, hình lớn hơn, luôn mở trước | Ba cột bằng nhau; màn rộng mở cả ba cùng lúc |
| Trang chủ của A và C cùng một kịch bản | Viết lại phần giữa của cả hai |
| Mặt cân 1.000 g không phân biệt được món 15–75 g | Màn Thực đơn của C dùng thang 200 g |

## Trạng thái

Vòng 1: mọi finding High và Medium đã sửa trong mã. Các mục Low đã sửa gần hết.

Vòng 2 đọc lại bản cuối bằng ba subagent mới. Không ai tìm thấy lỗi khiến trang không khởi động. Hai finding High mới, đều đã sửa:

- A và C: bấm hồ sơ mẫu làm mất dị ứng tự khai mà không báo. Lớp shared giờ báo rõ và có nút Khôi phục.
- B: trang chủ kẹt ở bề rộng cũ khi thu hẹp cửa sổ.

Các sửa sau vòng 2 do người viết tự kiểm tra.

## Vòng 3: sau lần chạy thật trên Chrome

Product Owner chạy selftest trên Chrome và gửi các lỗi FAIL. Một subagent rà CSS và sửa; hai subagent khác review độc lập bản đã sửa, chỉ đọc mã, sau đó một reviewer đọc lại bản cuối. **Vẫn là review của AI, chưa chạy lại trên trình duyệt.**

| Finding của reviewer | Mức | Xử lý |
| :--- | :--- | :--- |
| Selftest bản 2: dòng tổng tính concept NOT VERIFIED là PASS | High | Đã sửa: chỉ PASS khi không còn mục nào chưa đo |
| Một mẫu thử vùng chạm luôn báo FAIL sai vì trang có `min-height` cho mọi nút | High | Đã sửa mẫu, giữ đáp án |
| Chữ không chạm tới được bị đo trên nền đoán | Medium | Cuộn tới rồi đo; vẫn không thấy thì ghi NOT VERIFIED |
| Placeholder và ô chọn rỗng có thể bị bỏ qua mà không báo | Medium | Ô chọn luôn được đo; trình duyệt không cho đọc placeholder thì ghi NOT VERIFIED |
| Chế độ xem ba concept cạnh nhau của portal không được đo | Medium | Đo từ màn rộng xuống hẹp |
| Portal không thấy lỗi JS trong khung con | Medium | Khung con báo lỗi lên, portal ghi lại |
| Tab ẩn hoặc cuộn đi khi đang chạy làm kết quả sai mà không báo | Low | Theo dõi và hạ PASS thành NOT VERIFIED |
| Lỗi trong chính bộ kiểm tra làm mất báo cáo | Low | Ghi thành FAIL, luôn xuất báo cáo |

Lượt đọc bản cuối còn một finding Medium (chữ chỉ dành cho trình đọc màn hình ở trang chủ của B luôn bị ghi NOT VERIFIED) và bốn Low về độ bền của selftest. Đã sửa cả năm; **phần sửa này do người viết tự kiểm tra**.

Reviewer xác nhận nguyên nhân ResizeObserver, không thấy chỗ nào che lỗi, không thấy test nào bị xóa hoặc nới ngưỡng.

## Vòng 4: sau khi PO chạy selftest bản 2

Ba subagent mới review song song, chỉ đọc: JavaScript và selftest, accessibility và CSS, độ tin cậy của runner. Sau khi sửa, một subagent khác đọc lại bản cuối. **Vẫn là review của AI bằng cách đọc mã.**

| Finding của reviewer | Mức | Xử lý |
| :--- | :--- | :--- |
| Một phép thử mới không bao giờ đạt được vì kết quả "trượt" thiếu hai trường | High | Bổ sung hai trường |
| Runner tính lỗi ResizeObserver cài sẵn thành FAIL | High | Chỉ bỏ qua lỗi này trên chính trang selftest; ở trang khác vẫn ghi nhận |
| Runner đo placeholder của A khi trang còn đang hiện dần | High | Kết thúc animation trước khi đo |
| Runner không bao giờ ra PASS vì selftest luôn chưa đo được placeholder | High | Chỉ trừ đúng các mục đó, và chỉ khi DevTools đã đo đủ mọi ô ở hai theme |
| Chữ SVG có thể đạt sai khi có tấm HTML phủ lên | Medium | Chỉ lấy lớp nằm dưới SVG, tấm phủ được báo là che. Có phép thử |
| Chạy lại riêng lượt lỗi có thể báo FAIL sai ở B | Medium | Luôn đi qua trang khác trước khi mở lại |
| Phép thử tự chuyển trang đạt dù màn Tính toán chưa mở; lỗi JS lúc đó có thể mất | Medium | Chưa mở được là FAIL; lấy lỗi JS ngay sau phép thử, giữ cả lỗi trong trả lời trễ |
| Runner lỗi ở bước sau làm mất báo cáo selftest | Medium | Lưu ngay sau selftest; bước sau hỏng thì ghi chưa xác minh |
| C ghi "Bạn nhập" cho 60 g điền sẵn khi thêm món | Medium | Ô để trống, ghi rõ 60 g là giả định |

Lượt đọc bản cuối không thấy đường nào báo PASS sai hay phép thử nào bị nới. Còn một finding High: runner so sai chuỗi nên luôn kết luận NOT VERIFIED. Đã sửa; **sửa cuối này do người viết tự kiểm tra**.

## Bảy mục Low từng để mở

| Mục | Nguyên nhân | Xử lý |
| :--- | :--- | :--- |
| B: nhãn ba kịch bản chồng nhau | Nhãn đặt theo giá trị, không xét khoảng cách | Gần nhau dưới 10% bề rộng thì chuyển thành một dòng bên dưới |
| A ở 375px: ghi chú che mép bàn | Câu dài hơn một dòng | Rút gọn câu, giữ đủ ba ý |
| A: đĩa ở mục lục không hiện từ 640 đến 1023px | Vị trí tính theo danh sách rộng 940px | Danh sách nhường một dải bên phải cho đĩa |
| A quanh 1024px: đĩa ốc hương chạm tiêu đề | Tiêu đề neo ở đáy, cao dần khi màn hẹp | Đĩa nhỏ hơn và lùi lên từ 960 đến 1439px |
| C: khối lượng từ CSV ghi là giả định | Bộ đọc CSV không ghi nguồn của khối lượng | Có số trong file thì ghi "Bạn nhập", để trống thì ghi giả định |
| Bộ lọc "Chưa xác minh" gần như trả về cả thực đơn | Chưa khai dị ứng thì xét mọi nhóm dị ứng. Đây là cách hiểu thận trọng, giữ nguyên | A và B nói rõ lý do ngay cạnh số món; C đã có sẵn |
| A: bàn vẽ tối đa 17 món | Bàn chỉ có 17 vị trí | Ghi rõ còn bao nhiêu món chỉ có trong danh sách chữ |

Cả bảy mục đã sửa trong mã. Các mục về bố cục cần nhìn ảnh mới kết luận được, nên trạng thái là **đã sửa, NOT VERIFIED**.

## Vòng 5: đánh giá trên ảnh chụp thật

Năm subagent mở trực tiếp 105/105 ảnh của commit `325e084`; kết quả ở [VISUAL_AUDIT](VISUAL_AUDIT.md). Sau khi sửa, một subagent khác đọc bản sửa mà không được cho biết kết luận của người viết. Reviewer này không xem được diff của `run_qa.py`, chỉ đọc bản hiện tại của file. **Vẫn là review của AI; bản sửa chưa chạy trên trình duyệt.**

| Finding của reviewer cuối | Mức | Xử lý |
| :--- | :--- | :--- |
| Selftest còn mong chiều cao biểu đồ cũ, chắc chắn báo FAIL sai | High | Cập nhật theo chiều cao mới |
| C: mặt cân đổi cỡ giữa lúc kéo vì câu chữ dài ngắn khác nhau | Medium | Giữ chỗ hai dòng |
| Câu "hòa vốn chưa chắc đáng" mâu thuẫn khi kết luận là "Đáng" hoặc "Không đáng" | Medium | C nói đúng kịch bản nào đạt; A dùng câu đúng với mọi kết luận |
| Kiểm tra font bỏ sót chữ xen giữa các thẻ và trạng thái thiếu dữ liệu, báo cáo không ghi phạm vi | Medium | Bổ sung cả hai và ghi phạm vi |
| B: biểu đồ chạy khỏi con trỏ khi câu trả lời đổi số dòng | Medium | Giữ chỗ cho câu dài nhất |
| B: hồ sơ đã khai bị ghi là "đang thử" | Low | Tách hai trường hợp |
| C trên mobile: nội dung nhảy ở lần thử đầu | Low | Chỉ hiện thước "Đang thử", so sánh nằm ở bảng |
| C: giá người dùng nhập bị ghi "giá tham chiếu" | Low | Chỉ ghi khi không phải giá người dùng nhập |
| C: số trên mặt cân có thể chạm cung chấm đỏ | Low, nghi ngờ | Thu nhỏ cung; cần nhìn ảnh |
| Đo 44px rộng hơn khoảng 1px so với con số ghi | Low | Giữ nguyên: chỉ ảnh hưởng ghi chú, mức FAIL 24px không đổi |

Các sửa sau lượt đọc này do **người viết tự kiểm tra**.

## Vòng 6: Concept D

Bốn subagent (Creative Direction, UX, Frontend, QA) đọc bản đầu; hai subagent khác đọc bản đã sửa mà không được cho biết kết luận trước đó. **Tất cả là review của AI, đọc mã và xem ảnh món; chưa ai thấy trang chạy trong trình duyệt.** Reviewer mã ở lượt hai không đọc được `run_qa.py` vì quy tắc quyền, nên phần runner chỉ có lượt một xem và người viết tự kiểm tra.

Điểm thị giác: 67/100 ở bản đầu, 66/100 ở bản sửa lần một, do hai người chấm khác nhau. **Chưa đạt mục tiêu 90** (chi tiết ở [VISUAL_AUDIT](VISUAL_AUDIT.md)).

| Finding | Mức | Xử lý |
| :--- | :--- | :--- |
| Câu trả lời dị ứng thiếu trường hợp chế biến chung | Critical | "Có dùng, hoặc có chế biến chung" cùng một lựa chọn, món bị loại |
| Nhãn "không chế biến chung" nói quá điều dữ liệu biết | Critical | Đổi thành "Nhà hàng nói không dùng, vẫn có thể nhiễm chéo" |
| "Đáng" dễ hiểu là chỉ vì đạt giá vé | Critical | Ghi ngay cạnh con số: chỉ xét giá trị món, chưa xét phục vụ hay sở thích. Tên năm mức là của engine dùng chung và còn chờ P-17, nên không tự đổi |
| Selftest và phép đo báo sai khi hộp thoại đang mở | Critical | Chỉ đo trong hộp thoại đang mở |
| Mất focus sau khi đóng hộp thoại hoặc ghi câu trả lời | High | Trả về nút tương đương trong cùng phần |
| Thông báo "món được đưa vào phép tính" sai khi món còn thiếu giá | High | Lấy lời theo kết quả thật của engine |
| Trang nhảy khi chọn "Một phần" | High | Giữ nút vừa bấm đứng yên; thêm phép thử |
| Bữa cân bằng khó hiểu; mốc sức ăn dễ thành chỉ tiêu ăn | High | Viết lại câu, thêm "Đừng xem đây là mức cần ăn cho đủ" |
| Cán cân khó hiểu: nhãn hai bên, độ nghiêng | High | Nhãn "Thấp hơn giá vé", "Cao hơn giá vé"; nói rõ cân nghiêng theo mức kết luận |
| Hình món chưa đạt mức ảnh thương mại | High | Dựng lại phần lớn món. **Chưa giải quyết hết**: tôm, ghẹ, thịt bò, há cảo vẫn thấy rõ là đồ họa |
| Phần trăm làm tròn xuống nên chưa đủ để đổi kết luận | Medium | Làm tròn lên |
| Kết luận đổi trong hộp thoại không được đọc | Medium | Đọc khi đóng hộp thoại |
| Câu hỏi sao chép liệt kê trùng món | Medium | Bỏ món đã có câu hỏi riêng |
| Hai nhãn dưới thanh cân có thể đè nhau | Medium, người viết tự thấy | Dời nhãn, kẻ nét nối; thêm phép thử |
| Bốn khung trên portal quá nhỏ dưới 1600px | Medium | Xếp hai hàng |
| Năm mức kết luận trông giống nhau | Medium | Giữ: phân biệt bằng chữ, dấu cộng trừ và hướng nghiêng, không tô màu khen chê |
| Mobile: cán cân đứng sau phần chữ | Medium | Giữ: hai lượt review trái ngược nhau, chờ ảnh thật |
| Chữ đẹp phụ thuộc font máy Apple | Medium | Chờ PO, trùng đề xuất nhúng font mở |

Các sửa sau lượt đọc thứ hai do **người viết tự kiểm tra**.

Bốn điểm thuộc phần dùng chung, để PO quyết định, không tự đổi vì ảnh hưởng A, B, C: thứ tự ưu tiên câu hỏi trong engine; câu hỏi gram xuất hiện cả khi món thiếu giá; tiêu đề so sánh "đều không đáng" khác mức "Nghiêng về không đáng"; dữ liệu dị ứng chưa có giá trị riêng cho nhiễm chéo.

## Vòng 7: ảnh thật của bốn concept, và bản thiết kế lại của D

**Lượt 1, trên ảnh.** Năm subagent (Creative Direction, Product Design, UX Research, Customer Growth, QA) xem trực tiếp ảnh của lần chạy `20261224-205430`. Điểm và finding: [VISUAL_AUDIT](VISUAL_AUDIT.md).

**Lượt 2, trên bản thiết kế lại.** Hai subagent khác đọc mã và xem toàn bộ ảnh món. Bản mới chưa được dựng thành ảnh nên không chấm điểm. **Tất cả là review của AI.**

| Finding của lượt 2 | Mức | Xử lý |
| :--- | :--- | :--- |
| Phép thử font luôn trượt vì `document.fonts` không phải mảng | High | Đổi sang mảng trước khi đếm |
| Điện thoại, không khai dị ứng: cán cân nhảy lên trước số chênh lệch | High | Ghi rõ hàng của từng phần; thêm phép thử |
| Sáu ảnh khác món trong dữ liệu; ba ảnh có thể gợi thịt heo hoặc đồ sống ở món không có | High | Thay ảnh ghẹ, cá ngừ, ba chỉ bò; cắt lại ốc; bỏ ảnh cơm rang và nghêu, để đĩa trống |
| Ảnh gà xiên và kem có thể gợi đậu phộng | High | Thay ảnh. Ảnh hàu giữ nguyên: lớp phủ là tỏi theo trang gốc |
| Không thấy lời "ảnh minh họa" ở chỗ đặt ảnh | High | Ghi ngay trên danh sách món |
| Nút hành động nằm dưới màn hình đầu | High | Điện thoại: đưa lên ngay sau số chênh lệch. Desktop: thu khoảng trống, lời dặn xuống dưới; vị trí thật cần xem ảnh |
| "Đáng" mâu thuẫn với "đạt giá vé chưa có nghĩa là đáng" | High | Câu dẫn mở đầu bằng "Xét riêng giá trị món". Tên năm mức chờ P-17 |
| "Mức thấp", "mức cao" dùng trước khi giải thích; câu phần trăm khó hiểu | Medium | Viết lại |
| Phần giả định vẫn ghi "hàng sống" sau khi người dùng chọn hàng hấp sẵn | Medium | Lấy theo câu trả lời |
| Bữa toàn hải sản dễ bị hiểu là lời khuyên ăn | Medium | "Đây là cách tính mức cao nhất để kết luận, không phải thực đơn nên ăn" |
| Tên món chật ở 320px | Low | Đĩa nhỏ lại |
| Ảnh cua, cánh gà, tôm, nấm, rau củ chưa thật sát cách chế biến | Low | Để lại: đúng nguyên liệu, có lời "ảnh minh họa" |

### Bốn điểm dùng chung của vòng 6, đã rà lại

| Điểm | Kết luận |
| :--- | :--- |
| Hỏi gram ở món vốn thiếu giá hoặc nhãn | **Lỗi kỹ thuật, đã sửa** ở `shared/simulation.js`. Bốn món liên quan đều đã có gram, nên câu trả lời không thể giúp gì. Với dữ liệu mẫu, câu này không còn hiện ở A, B, C |
| Câu hỏi được xếp "Cao" dù chỉ đổi giá trị rất ít | Chờ PO: ngưỡng là quy tắc nghiệp vụ. D tự đưa câu làm đổi kết luận lên đầu |
| Tiêu đề "đều không đáng" trong khi mức là "Nghiêng về không đáng" | Chờ PO, gắn với P-17. Đề xuất: "Ở cả hai hạng, mức tạm tính đều chưa đạt giá vé", như D đang dùng |
| Dữ liệu dị ứng chưa có giá trị riêng cho nhiễm chéo | Chờ PO: đổi cấu trúc dữ liệu. Hiện "có" gồm cả chế biến chung nên món vẫn bị loại, tức là thiên về an toàn |

Lỗi nhỏ đã sửa ngoài D: hình cân trên trang so sánh nghiêng ngược phía, và link ở B ghi "ba concept".

## Vòng 8: rà lại phần Antigravity đã làm

Ngày 2026-12-25. Ba subagent độc lập: hai người chấm ảnh (điểm và lỗi giao diện ở [VISUAL_AUDIT](VISUAL_AUDIT.md)), một người đọc mã. Một subagent khác đọc lại bản cuối. **Tất cả là review của AI.**

| Finding trong mã | Mức | Xử lý |
| :--- | :--- | :--- |
| Đổi hồ sơ mẫu hai lần thì thông báo "Khôi phục" dị ứng đầu tiên bị thay mất, không còn chỗ nào nhắc | High | Không gộp hai lời nhắc này; thông báo sticky không bao giờ bị đẩy ra. Có phép thử |
| Gộp thông báo trùng chữ làm mất nút hoàn tác còn hiệu lực | Medium | Chỉ gộp khi cả hai không có nút hành động. Có phép thử |
| Quy tắc thông báo mới không có phép thử nào | Medium | Thêm vào selftest |
| Khung rộng khoảng 540–710px: thanh cân nghiêng cắt qua nhãn | Low | Giới hạn góc nghiêng theo bề rộng; runner thêm cỡ 600px |
| Phép thử "chỉ hiện món được tính" bỏ qua món chỉ có đĩa trống | Low | Kiểm theo mã món |
| Câu hỏi gram không còn được dữ liệu mẫu nào kích hoạt | Low | Thêm phép thử riêng |
| Khôi phục hồ sơ cũ làm mất dị ứng vừa khai thêm. Có sẵn từ trước | Medium | Giữ cả hai. Có phép thử |
| Tự khai giáp xác, qua hồ sơ có sẵn giáp xác rồi đổi tiếp thì mất mà không nhắc. Có sẵn từ trước | Medium | Theo dõi riêng dị ứng tự khai. Có phép thử |
| Thông báo che nút xác nhận ở chân hộp thoại trên điện thoại | Low | Đẩy thông báo lên trên nút |
| "Vé này hơn giá" có thể hiểu là vé quá đắt | Low | "Giá trị món cao hơn giá vé" |

Bốn dòng cuối do reviewer bản cuối tìm ra; phần sửa của bốn dòng này **người viết tự kiểm tra**.

Giữ lại từ Antigravity: nút "Đổi" không rớt dòng, đủ hai nút hành động trên màn hình đầu 1440×900, đĩa tablet thẳng hàng, đĩa trống có vòng men, nguồn ảnh hai cột.

## Vòng 9: bộ quy tắc chung cho nhiều AI (D-44)

Một subagent độc lập đọc bản cuối của `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `HANDOVER.md`, so từng quy tắc với `CLAUDE.md` cũ và đối chiếu tài liệu chính thức của ba công cụ. **Review của AI, không thay duyệt của PO.** Không có finding High, không có quy tắc cũ nào bị mất hay yếu đi.

| Finding | Mức | Xử lý |
| :--- | :--- | :--- |
| Lệnh so với remote không báo gì vì nhánh không có upstream | Medium | Dùng `git rev-list --left-right --count` |
| Bàn giao chưa nêu thứ tự trả việc và commit | Medium | Ghi rõ ở `AGENTS.md`, mục 12 |
| Worktree khác không thấy mục "Đang giữ việc" | Medium | Phạm vi làm song song ghi ở Issue hoặc PR |
| WCAG 2.2 AA thành quy tắc chung khi chưa có Decision ID | Medium | Thu về đúng yêu cầu QA của PO cho Phase 2B |
| Lệnh kiểm tra mã bỏ sót file mới; hai quy tắc chung nằm ở file riêng | Low | Đã sửa cả hai |

Phần sửa do người viết tự kiểm tra. Chưa kiểm chứng việc nạp quy tắc trong phiên thật của Codex và Antigravity.

## Vòng 10: hệ thống ảnh món (D-45)

Hai subagent độc lập: một người xem ảnh, prompt và giấy phép (13 ảnh gốc, bảng so sánh trước và sau của cả 24 ảnh, hai ảnh chụp giao diện cũ); một người đọc mã và chạy công cụ trên bản sao. **Review của AI, không thay duyệt của PO. Chưa ai xem bản mới trong trình duyệt.**

| Finding | Mức | Xử lý |
| :--- | :--- | :--- |
| Prompt vẽ khẩu phần lớn hơn dữ liệu, ví dụ hai con ghẹ cho phần 125 g | High | Viết lại cả 28 mô tả theo một phần |
| "Satay" dễ ra sốt đậu phộng | High | Ghi rõ sa tế Việt Nam, không đậu phộng |
| Prompt tự mâu thuẫn; có nguyên liệu ngoài mô tả món | Medium | Đã sửa; món trắng dùng đĩa men ngọc |
| Phân loại quá nhẹ tay cho cá hồi, rau muống, mực | Medium | Hạ bậc cả ba |
| CC BY thiếu tên tác phẩm | Medium | Thêm cho tám ảnh, công cụ bắt buộc phải có |
| Một file hỏng làm kẹt ảnh khác; ảnh mới đè ảnh đã duyệt; xóa ảnh cũ trước khi ghi catalog | Medium | Đã sửa, thử lại trên bản sao |
| Phép thử "ảnh tải được" có thể đạt sai khi ảnh lỗi bị gỡ khỏi trang | Medium | Đếm đủ ảnh theo từng món |
| Không ghi rõ ảnh nào tạo bằng AI ở đầu trang và danh sách món | Medium | Ghi ở từng món và ngay dưới phần kết luận |
| Kiểm tra metadata, chọn cỡ ảnh, ghi công ảnh không tải được | Low | Đã sửa |

Chỉnh màu ảnh cũ chỉ tốt hơn một chút và **không** giải quyết được việc thiếu đồng nhất. Phần sửa sau review do người viết tự kiểm tra.

## Vòng 11: kết luận riêng cho từng phong cách ăn (D-46)

Ba subagent độc lập đọc mã: engine và thuật toán; UX và accessibility của Concept D; regression của A, B, C và portal. Người thứ tư đọc bản cuối. Hai người đầu tự viết mô hình Python riêng để kiểm số. **Review của AI bằng cách đọc mã. Chưa ai xem bản mới trong trình duyệt.**

| Finding | Mức | Xử lý |
| :--- | :--- | :--- |
| B: đổi sang phong cách chưa đủ dữ liệu thì trang vẫn giữ kết luận cũ | High | Dựng lại trang, trả focus về nút vừa chọn, có phép thử trong runner |
| D: chỗ chọn phong cách biến mất khi mọi món còn chờ nhà hàng, dù phong cách vẫn quyết định câu trả lời | High | Vẫn hiện khi lựa chọn làm đổi câu trả lời; câu dẫn nêu tên phong cách |
| A, B, C: trang "chưa đủ dữ liệu" không có chỗ đổi phong cách | Medium | Thêm vào cả ba |
| Max Value khác cách tính cũ khi khẩu phần rất lớn | Medium | Trả về đúng số cũ, có phép thử |
| Balanced đang "Đáng" thì không xét món chưa xác minh, trong khi thêm món có thể làm giá trị giảm | Medium | Xét ở mọi mức kết luận |
| Kết luận "đạt" đứng cạnh mốc "đạt giá vé từ 495 g" | Medium | Ghi "Đạt đều từ" và giải thích giá trị có thể tụt ở vài mức ăn cao hơn |
| D: "Theo sở thích" mở từ URL khi chưa có món thích | Medium | Về phong cách mặc định và báo rõ |
| D: lý do hai phong cách khác nhau nằm quá xa chỗ chọn; dấu đang chọn mờ | Medium | Một dòng lý do ngay dưới chỗ chọn; thêm nút tròn |
| Selftest chỉ đi qua Max Value | Medium | Thêm lượt quét ăn cân bằng |
| Bản cuối, reviewer thứ tư: hai phép thử sẽ FAIL oan vì số lượt mong đợi đã cũ và một ca thử còn món chưa có giá | High (phép thử) | Sửa số mong đợi thành 121 và 15; ca thử bỏ món chưa có giá. Không nới điều kiện nào |
| Câu chữ cũ, bảng của B ở 375px, lời ghi chú ở portal | Low | Đã sửa |

Còn mở: ở 1440×900, nút việc nên làm tiếp của D có thể rơi xuống dưới màn hình đầu vì thêm chỗ chọn phong cách; chờ ảnh thật. Xét từng tổ hợp câu trả lời dị ứng cho Balanced: chờ P-40.
