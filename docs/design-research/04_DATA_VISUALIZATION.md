# 04 – Data visualization

Ngày nghiên cứu: 2026-12-24. Đây là **đề xuất của AI**, không phải quyết định của Product Owner (PO). Không cài đặt hay chạy thư viện nào, **không có benchmark tự đo**.

## 1. Kết luận

1. **Phần lớn hình của sản phẩm không cần chart library.** Chỉ đường cong giá trị theo sức ăn thật sự cần. Các hình còn lại là thanh ngang, nên làm bằng HTML/CSS hoặc SVG nhỏ.
2. **Đề xuất chính, nếu frontend là React: Recharts 3**, dùng cùng component `chart` của shadcn/ui. Điểm 82/100.
3. **Nếu không chọn React:** Apache ECharts với SVG renderer là phương án chung cho mọi framework (77/100). Framework đang chờ P-28.
4. **Chưa cần thư viện thứ hai.** Mọi biểu đồ nằm sau component riêng của dự án, nên đổi thư viện chỉ sửa một thư mục.
5. **Đánh đổi lớn nhất của Recharts là dung lượng:** khoảng 109 KB gzip cho một line chart, chưa tính React (số do Unovis đo). Nên tải lười và hiện kết luận bằng chữ trước.

Nhãn: **VERIFIED** là đã đọc nguồn gốc ngày 2026-12-24. **ESTIMATED** là suy luận. **UNKNOWN** là chưa có nguồn.

## 2. Dữ liệu thật cần vẽ

Số lấy từ [05_ALGORITHM_VALIDATION](../sprint/05_ALGORITHM_VALIDATION.md) và [demo_scenarios.json](../sprint/data/demo_scenarios.json). Đây là dữ liệu mẫu, chưa được PO duyệt (P-27).

| Đầu ra | Ví dụ (người ăn đủ món, 450 g, vé 675.000đ) | Ảnh hưởng tới thiết kế |
| :--- | :--- | :--- |
| Giá trần theo ba kịch bản | 426 / 793 / 1.487 nghìn | Khoảng rất rộng và lệch, phải hiện cả khoảng |
| Điểm hoà vốn, kịch bản cơ sở | 360 g, giá trị 677.175đ | Một điểm trên đường cong |
| Không hoà vốn (dị ứng giáp xác, tới 900 g) | `null`, cao nhất 487.107đ | Cần trạng thái riêng, không vẽ điểm giả |
| Độ nhạy khi mọi giá cùng đổi | Đổi kết luận ở −14,9% và +58,4% | Hai ngưỡng trên một thước |
| Độ nhạy giá ghẹ ±25% | 721 – 865 nghìn | Mới có **một** thanh, chưa đủ vẽ tornado |
| So hai hạng vé (TV-51) | Dư 118.275đ và 67.000đ | Hạng đắt hơn chưa chắc tốt hơn |
| Chưa đủ dữ liệu | Giá trần tạm 0 → 179 → 354 → 434 nghìn khi hỏi thêm | Không hiện số tạm như kết luận |

Ba kịch bản là **giả định thận trọng, cơ sở, lạc quan**, không phải khoảng tin cậy thống kê. Giao diện không được viết "độ tin cậy 95%" hay "xác suất".

## 3. Mỗi nhu cầu nên vẽ bằng gì

| Nhu cầu | Dạng hình | Cách làm đề xuất |
| :--- | :--- | :--- |
| Hoà vốn | Đường bậc thang, trục ngang là gram, đường ngang giá vé, chấm hoà vốn | **Chart library** |
| Giá trị theo sức ăn (slider D-32) | Cùng biểu đồ trên, thêm vạch dọc chạy theo slider | **Chart library** + slider HTML |
| Mô phỏng what-if | Cùng biểu đồ, đường cũ vẽ mờ, đường mới vẽ đậm | **Chart library** |
| Độ bất định của giá trần | Một thanh khoảng, chấm cơ sở, vạch giá vé | HTML/CSS |
| So hai hạng vé | Hai thanh khoảng cùng thang đo, mỗi thanh có vạch giá riêng | HTML/CSS; bảng số đi kèm |
| Độ nhạy: mọi giá cùng đổi | Thước ngang có vùng kết luận và hai ngưỡng | SVG nhỏ hoặc HTML/CSS |
| Độ nhạy: từng món | Tornado, tối đa 5 thanh | HTML/CSS, **khi API trả đủ từng món** |
| Phân bổ theo nhóm món | Một thanh xếp chồng ngang, nhãn trực tiếp; không dùng pie | HTML/CSS |
| Chưa đủ dữ liệu | Không vẽ biểu đồ; hiện lý do, món thiếu, câu cần hỏi | HTML |

Lý do dùng HTML/CSS cho thanh ngang: chữ tiếng Việt tự xuống dòng, screen reader đọc được, theo dark mode bằng CSS variables, không tốn thêm JavaScript.

**Phụ thuộc API Spec:** muốn có tornado, server phải trả khoảng giá trị cho từng món. Dữ liệu mẫu hiện chỉ có món ảnh hưởng nhất.

### Tính năng tương ứng đã kiểm tra trong thư viện

| Cần | Recharts | ECharts |
| :--- | :--- | :--- |
| Đường bậc thang | `type="stepAfter"` [R1] | `step` của line series, **chưa đọc trang option** |
| Đường giá vé, vạch slider | `ReferenceLine`, có `label` [R2] | `markLine` [E1] |
| Điểm hoà vốn | `ReferenceDot` [R3] | `markPoint` [E1] |
| Vùng "chưa hoà vốn" | `ReferenceArea` với `x1`, `x2` [R4] | `markArea` [E1] |
| Dải thận trọng – lạc quan | `Area` nhận mảng `[thấp, cao]`, ví dụ BandedChart [R5] | Hai series xếp chồng, ví dụ confidence-band [E2] |
| Error bar | `ErrorBar` [R6] | Custom series, ví dụ custom-error-bar [E3] |

Hai cách làm dải khác nhau: Recharts nhận thẳng khoảng, còn ví dụ của ECharts phải xếp chồng hai series.

## 4. So sánh thư viện

License và phiên bản: **VERIFIED** qua GitHub. Tất cả miễn phí và cho phép dùng thương mại.

| Thư viện | License | Phiên bản, ngày | Render | Framework |
| :--- | :--- | :--- | :--- | :--- |
| Recharts | MIT | 3.11.3, 2026-11-29 | SVG | React 16.8 – 19 |
| Apache ECharts | Apache-2.0 | 6.1.0, 2026-05-19 | Canvas hoặc SVG | Mọi framework |
| visx | MIT | 4.0.0, 2026-06-11 | SVG | React 18, 19 |
| TanStack Charts | MIT | 1.6.1, 2026-12-22 | SVG, Canvas tùy chọn | React, Vue, Svelte và khác |
| D3 (module) | ISC | 7.9.2, 2026-11-03 | Tự vẽ | Mọi framework |
| Chart.js | MIT | 4.6.3, 2026-12-06 | Canvas | Mọi framework |
| Unovis | Apache-2.0 | 1.9.0, 2026-12-18 | SVG | React, Vue, Svelte và khác |
| LayerChart | MIT | 2.17.1, 2026-12-22 | SVG, Canvas, HTML | Chỉ Svelte 5 |
| Nivo | MIT | 0.99.0, 2025-05-23 | SVG, Canvas | React 16.14 – 19 |
| Observable Plot | ISC | 0.6.19, 2026-11-05 | SVG | Mọi framework |
| uPlot | MIT | 1.6.32, 2025-03-14 | Canvas | Mọi framework |
| Vega-Lite | BSD-3-Clause | 6.5.0, 2026-10-08 | SVG, Canvas | Mọi framework |

### Dung lượng

Nguồn S1 là phép đo do **dự án Unovis** công bố: line chart 3 series có tooltip, legend, animation; không tính React. Tác giả đo có lợi ích liên quan và một số phiên bản cũ hơn bản hiện tại. Không so trực tiếp cột S1 với S2.

| Thư viện (bản được đo) | gzip theo S1 | Nguồn khác |
| :--- | ---: | :--- |
| Unovis (bản build trong repo) | 52,4 KB | Bản phát hành 1.7.1: 67,1 KB (S1) |
| TanStack Charts 1.1.0 | 54,7 KB | – |
| Chart.js 4.5.1 | 56,8 KB | 46 – 60 kB (S2) |
| Observable Plot 0.6.17 | 88,8 KB | 85 – 94 kB (S2) |
| Nivo 0.99.0 | 93,6 KB | – |
| **Recharts 3.10.1** | **108,9 KB** | 97 – 113 kB, không tính React (S2) |
| ECharts 6.1.0 (kèm wrapper React) | 182,8 KB | 172,5 KB không wrapper (S1); 157 – 177 kB (S2) |
| Vega-Lite 6.5.0 | 284,5 KB | – |
| visx | UNKNOWN | 49 KB cho riêng `xychart`, số bên thứ ba dẫn lại ở S2 |
| uPlot | UNKNOWN | 22 KB, số Bundlephobia dẫn lại ở S2 |
| D3 theo module, LayerChart | UNKNOWN | Phụ thuộc phần được import |

S2 là bảng so sánh của **TanStack Charts**, cũng là bên có lợi ích liên quan. Hai nguồn gần khớp nhau về Recharts, Chart.js và ECharts.

### Accessibility, theme và chuyển động

| Thư viện | Bàn phím, screen reader | Dark mode | Reduced motion |
| :--- | :--- | :--- | :--- |
| Recharts | Bật sẵn từ 3.0: phím trái/phải, tooltip là live region | `var(--token)` trong theme | Có, giá trị `'auto'`; **trừ `ErrorBar`** |
| ECharts | Tự sinh `aria-label`, mặc định tắt; có decal. Không thấy tài liệu về duyệt điểm bằng phím | `setTheme` từ v6; CSS variables: chưa thấy tài liệu | Không thấy trong mã nguồn khi tìm kiếm |
| visx | Gói `@visx/a11y`: mô tả, bảng dữ liệu, phím | Tự gắn CSS | Tự làm |
| TanStack Charts | Bắt buộc `ariaLabel`, có điều hướng phím | CSS variables | Mặc định tôn trọng |
| Chart.js | Canvas không đọc được, phải tự thêm nội dung thay thế | Tự truyền màu | Không thấy khi tìm kiếm |
| Nivo | `isFocusable` và nhãn ARIA cho từng điểm | Theme object | Chưa kiểm chứng |
| Observable Plot | Nhãn ARIA, không thấy điều hướng phím | Chưa kiểm chứng | Không có animation sẵn |
| Unovis | Chưa kiểm chứng | CSS variables | Không thấy trong thư viện khi tìm kiếm |
| uPlot | Canvas; README không đề cập | Tự truyền màu | Chủ trương không có animation |

Tìm kiếm GitHub không ra kết quả **không chứng minh** tính năng không tồn tại.

### SSR, TypeScript và cảm ứng

- **SSR:** ECharts xuất SVG phía server từ 5.3, có runtime client dưới 4 KB nhưng không hỗ trợ tooltip. Observable Plot và TanStack Charts có hướng dẫn SSR. Recharts cần kích thước ban đầu; component của shadcn/ui có prop `initialDimension` cho việc này.
- **TypeScript:** Recharts, ECharts, visx, Nivo, Unovis, TanStack Charts viết chủ yếu bằng TypeScript. Mã nguồn Chart.js chủ yếu là JavaScript.
- **Cảm ứng:** Recharts có middleware riêng cho touch, bỏ qua thao tác hai ngón; 3.11.3 sửa lỗi tooltip biến mất sau khi chạm. ECharts có trang test touch. Chưa thử trên điện thoại thật.

## 5. Chấm điểm

Thang điểm theo brief chung. Dấu `?` là tiêu chí chưa kiểm chứng, bị giới hạn ở 60%. **Mức hợp với Claude Code chưa được thử cho thư viện nào**, nên cả cột tối đa 9/15; chênh lệch trong cột là ước đoán theo độ phổ biến và tuổi API.

| Thư viện | Product fit /20 | Core /15 | Claude Code /15 | Chi phí, license /15 | Bảo trì /10 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Recharts | 17 | 13 | 9? | 15 | 9 |
| ECharts | 15 | 14 | 9? | 15 | 9 |
| visx | 15 | 13 | 8? | 15 | 7 |
| TanStack Charts | 16 | 13 | 6? | 15 | 6 |
| D3 + SVG tự viết | 15 | 11 | 8? | 15 | 7 |
| Chart.js | 11 | 11 | 9? | 15 | 9 |
| Unovis | 14 | 11 | 6? | 15 | 8 |
| LayerChart | 15 | 12 | 6? | 15 | 7 |
| Nivo | 12 | 11 | 8? | 15 | 5 |
| Observable Plot | 11 | 12 | 7? | 15 | 7 |
| Vega-Lite | 9 | 9? | 7? | 15 | 8 |
| uPlot | 7 | 8 | 6? | 15 | 7 |

| Thư viện | Hiệu năng /10 | A11y /5 | Tích hợp /5 | Hệ sinh thái /5 | **Tổng** |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Recharts** | 6? | 4 | 4 | 5 | **82** |
| **ECharts** | 5? | 2 | 3 | 5 | **77** |
| **visx** | 6? | 4 | 3 | 4 | **75** |
| TanStack Charts | 6? | 5 | 4 | 2 | 73 |
| D3 + SVG tự viết | 6? | 3? | 2 | 5 | 72 |
| Chart.js | 6? | 1 | 4 | 5 | 71 |
| LayerChart | 6? | 2? | 4 | 3 | 70 |
| Unovis | 6? | 2? | 4 | 3 | 69 |
| Nivo | 6? | 4 | 4 | 4 | 69 |
| Observable Plot | 6? | 2 | 2 | 4 | 66 |
| Vega-Lite | 2? | 2? | 2? | 5 | 59 |
| uPlot | 6? | 0 | 3 | 4 | 56 |

Điểm hiệu năng suy từ dung lượng và cách render, chưa đo tốc độ, nên cả cột bị giới hạn ở 6/10. Chênh lệch dưới 5 điểm không đáng tin để kết luận hơn kém.

**Lý do chính**

- **Recharts:** có đủ mọi thành phần biểu đồ hoà vốn cần, accessibility bật sẵn, cập nhật đều, khớp shadcn/ui. Nhược điểm là dung lượng và chỉ dùng được với React.
- **ECharts:** mạnh và dùng được mọi framework, nhưng nặng nhất nhóm đầu và cấu hình tách khỏi HTML/CSS. Chọn SVG renderer cho mobile vì chính tài liệu ECharts nói SVG dùng ít bộ nhớ hơn.
- **visx:** kiểm soát tốt nhất và có gói a11y mới, đổi lại phải tự viết nhiều hơn.
- **TanStack Charts:** thiết kế rất hợp, nhưng repo tạo ngày 2026-07-28, bản 1.0 ngày 2026-10-03, và phần lớn commit do một người. Nên theo dõi, chưa nên làm nền.
- **Nivo:** chưa có bản phát hành mới từ 2025-05, dù repo còn commit.
- **uPlot, Vega-Lite:** giải quyết bài toán khác, là dữ liệu rất lớn và khám phá dữ liệu.

## 6. Dùng Recharts với shadcn/ui

- Tài liệu shadcn/ui ghi component `chart` **đã dùng Recharts v3**. Ứng dụng tài liệu của họ đang ghim 3.8.0, còn bản mới nhất là 3.11.3.
- shadcn/ui không bọc kín Recharts: vẫn import component trực tiếp, nên nâng cấp theo lộ trình của Recharts.
- Theme và pattern mới có từ 3.11.0. Cần chúng thì phải dùng bản từ 3.11.
- `ErrorBar` mặc định luôn chạy animation. Phải tắt tay khi người dùng chọn reduced motion.
- Chart mặc định có `role="application"` và nằm trong thứ tự Tab. Cần thử với VoiceOver, vì slider đã là điều khiển chính.
- Không dùng năm màu `--chart-1` đến `--chart-5` mặc định cho kết luận "đáng" hay "không đáng"; cần token riêng.

### Cô lập thư viện

```text
components/charts/
  AppetiteCurve      dùng chart library, tải lười
  ValueRangeBar      HTML/CSS
  TierComparison     dùng lại ValueRangeBar
  SensitivityRuler   SVG nhỏ
  GroupAllocation    HTML/CSS
  ChartFrame         tiêu đề, tóm tắt, nút "Xem bảng số", trạng thái thiếu dữ liệu
lib/format           định dạng tiền, gram, phần trăm
```

Quy tắc: chỉ `AppetiteCurve` được import Recharts; props dùng thuật ngữ của sản phẩm (`points`, `ticketPrice`, `breakEvenGrams`), không lộ kiểu dữ liệu của thư viện. Tên thư mục chỉ là gợi ý, không chốt kiến trúc.

**Khi nào nên đổi**

| Tình huống | Chuyển sang |
| :--- | :--- |
| PO không chọn React | ECharts; với Svelte thì so thêm LayerChart, với Vue thì so thêm Unovis |
| Chỉ còn đúng một biểu đồ và dung lượng là vấn đề | `d3-scale` + `d3-shape` + SVG tự viết, hoặc visx |
| Kéo slider bị giật trên điện thoại tầm trung | Tắt animation trước, sau đó tách vạch slider thành lớp SVG riêng |
| Cần hàng nghìn điểm | ECharts Canvas hoặc uPlot |
| TanStack Charts ổn định thêm khoảng một năm | Đánh giá lại |

## 7. Luồng dữ liệu cho slider sức ăn (phương án, chưa chốt)

Một lần chạy quy hoạch động cho được cả đường cong giá trị ([05, mục 4](../sprint/05_ALGORITHM_VALIDATION.md)). Với bước 5 g từ 0 đến 900 g là 181 điểm; ba kịch bản là 543 giá trị (ESTIMATED, tính từ bước gram).

| Phương án | Luồng | Ưu | Nhược |
| :--- | :--- | :--- | :--- |
| A. Tính sẵn | Server trả cả đường cong, kèm kết luận từng mức; kéo slider chỉ tra bảng | Kỳ vọng phản hồi nhanh vì không chờ mạng (chưa đo), ít request | Response lớn hơn; đổi menu phải tính lại |
| B. Gọi API khi kéo | Debounce khoảng 150 – 250 ms, hủy request cũ | API đơn giản, luôn mới | Có độ trễ, nhiều request, nguy cơ kết quả cũ đè kết quả mới |
| C. Kết hợp | Đường cong tính sẵn; khi **thả tay** mới gọi API lấy thực đơn chi tiết | Kéo không chờ mạng như A, vẫn có thực đơn (chưa đo) | Hai endpoint phải cùng phiên bản dữ liệu |

AI nghiêng về **C**, vì thực đơn chi tiết không nằm trong đường cong. Dù chọn cách nào:

- Quy tắc kết luận chỉ nằm ở server. Client không tự tính lại.
- Dùng slider có sẵn ngữ nghĩa, kèm ô nhập số. Phím mũi tên, Home, End phải chạy; `aria-valuetext` đọc "450 gam".
- Chỉ thông báo kết quả cho screen reader khi thả tay, không đọc liên tục khi kéo.
- Vạch dọc chạy theo tay không có animation.
- W3C cảnh báo slider có thể khó dùng với công nghệ hỗ trợ trên màn hình cảm ứng, nên nút − và + là cần thiết.

Mức debounce là con số khởi điểm, cần đo khi có prototype.

## 8. Quy tắc thiết kế

**Mobile 360 – 430 px**

- Một biểu đồ mỗi hàng, cao khoảng 220 – 280 px, tối đa 4 – 5 mốc trên mỗi trục.
- Câu kết luận bằng chữ đứng trước biểu đồ. Không để thông tin chỉ có trong tooltip.
- Vùng chạm tối thiểu 44 px. Kéo dọc trên biểu đồ vẫn phải cuộn được trang.
- Tên món dài đặt phía trên thanh, không đặt nghiêng.

**Màu và nhãn**

- Không phân biệt chỉ bằng đỏ và xanh lá. Luôn kèm chữ, biểu tượng, nét đứt hoặc pattern.
- Ghi nhãn trực tiếp cạnh đường. Bỏ legend khi có từ ba series trở xuống.
- Giá vé là nét đứt đậm; khoảng bất định là vùng nhạt; kịch bản cơ sở là nét liền.
- Kiểm tra contrast ở cả light và dark mode. Token màu là CSS variables.

**Trung thực với dữ liệu**

- Luôn hiện khoảng cạnh giá trị cơ sở, kèm chữ "ước tính" và đường tới nguồn, giả định, mức tin cậy (D-05, D-15).
- Làm tròn tới nghìn đồng khi hiển thị, nhưng **so sánh bằng số gốc**. Giá trần 674.600đ với vé 675.000đ phải ghi "sát ngưỡng, thiếu chưa tới 1.000đ".
- Trục tiền bắt đầu từ 0. Hai hạng vé dùng chung thang đo.
- Không hoà vốn thì viết "Không hoà vốn trong mức sức ăn đã xét". Không gợi ý ăn thêm (TV-47).
- Chưa đủ dữ liệu thì không vẽ đường cong mờ hay số 0. Hiện món còn thiếu và câu hỏi tiếp theo.
- Món chưa xác minh dị ứng ghi "đã loại", không vẽ chung với món dùng được và không ghi "an toàn".

**Nội dung thay thế:** mỗi hình có tiêu đề, một câu tóm tắt và bảng số mở được. Với đường cong, bảng chỉ cần các mốc 50 g cùng điểm hoà vốn và mức đang chọn.

**Chuyển động:** chỉ dùng khi dữ liệu đổi, khoảng 200 – 300 ms. Tắt khi có `prefers-reduced-motion`.

**Định dạng số tiếng Việt**

```ts
const vnd = new Intl.NumberFormat("vi-VN", {
  style: "currency",
  currency: "VND",
  maximumFractionDigits: 0,
});
```

- CLDR tiếng Việt dùng dấu chấm ngăn hàng nghìn, dấu phẩy thập phân, ký hiệu tiền đứng sau số.
- Không dùng `notation: "compact"` cho trục: dạng ngắn của CLDR là "N" và "Tr", người đọc dễ không hiểu. Nên tự viết "793 nghìn", "1,49 triệu".
- Có thể dùng `roundingIncrement: 1000`; khi đó `minimumFractionDigits` và `maximumFractionDigits` phải bằng nhau.

## 9. Giới hạn và chưa kiểm chứng

- Chưa dựng prototype, chưa thử trên thiết bị, chưa thử với screen reader. Độ mượt khi kéo slider là **UNKNOWN**.
- Mọi số dung lượng đến từ hai dự án là đối thủ của các thư viện được đo. Phải đo lại trên bundle thật.
- Trang tài liệu Observable Plot trả lỗi 429 và Bundlephobia trả lỗi 403, nên tài liệu Plot được đọc từ repo.
- Chưa kiểm chứng: `step` của ECharts trong trang option, accessibility của Unovis và LayerChart, reduced motion của Nivo.
- Vega-Lite và LayerChart chỉ được đánh giá ở mức metadata, README hoặc một hướng dẫn.
- Ngưỡng pixel, thời gian animation và debounce là kinh nghiệm thiết kế, chưa có kiểm chứng với người dùng.
- Phụ thuộc vào P-28 (framework, cách làm slider), P-10 và P-17 (thuật toán, quy tắc kết luận), P-35 (hai hạng vé).

## 10. Nguồn

Đọc ngày 2026-12-24, nhánh mặc định của từng repo trừ khi ghi khác.

- Recharts: [R1 Curve](https://github.com/recharts/recharts/blob/HEAD/src/shape/Curve.tsx), [R2 ReferenceLine](https://github.com/recharts/recharts/blob/HEAD/src/cartesian/ReferenceLine.tsx), [R3 ReferenceDot](https://github.com/recharts/recharts/blob/HEAD/src/cartesian/ReferenceDot.tsx), [R4 ReferenceArea](https://github.com/recharts/recharts/blob/HEAD/src/cartesian/ReferenceArea.tsx), [R5 BandedChart](https://github.com/recharts/recharts/blob/HEAD/www/src/docs/exampleComponents/ComposedChart/BandedChart.tsx), [R6 ErrorBar](https://github.com/recharts/recharts/blob/HEAD/src/cartesian/ErrorBar.tsx)
- Recharts, hướng dẫn: [Accessibility](https://github.com/recharts/recharts/blob/HEAD/storybook/stories/API/Accessibility.mdx), [reduced motion](https://github.com/recharts/recharts/blob/HEAD/src/util/usePrefersReducedMotion.ts), [Theming](https://recharts.github.io/en-US/guide/theming/), [Patterns](https://recharts.github.io/en-US/guide/patterns/), [Releases](https://github.com/recharts/recharts/releases)
- shadcn/ui: [Chart](https://github.com/shadcn-ui/ui/blob/HEAD/apps/v4/content/docs/components/radix/chart.mdx), [chart.tsx](https://github.com/shadcn-ui/ui/blob/HEAD/apps/v4/registry/new-york-v4/ui/chart.tsx)
- ECharts: [E1 marker](https://github.com/apache/echarts/tree/HEAD/src/component/marker), [E2 confidence-band](https://github.com/apache/echarts-examples/blob/HEAD/public/examples/ts/confidence-band.ts), [E3 custom-error-bar](https://github.com/apache/echarts-examples/blob/HEAD/public/examples/ts/custom-error-bar.ts), [ARIA](https://github.com/apache/echarts-doc/blob/HEAD/en/tutorial/aria.md), [Tree-shaking](https://echarts.apache.org/handbook/en/basics/import/), [SSR](https://echarts.apache.org/handbook/en/how-to/cross-platform/server/), [Canvas và SVG](https://echarts.apache.org/handbook/en/best-practices/canvas-vs-svg/), [Tính năng v6](https://echarts.apache.org/handbook/en/basics/release-note/v6-feature)
- Chart.js: [Accessibility](https://github.com/chartjs/Chart.js/blob/HEAD/docs/general/accessibility.md), [Area](https://github.com/chartjs/Chart.js/blob/HEAD/docs/charts/area.md)
- visx: [@visx/a11y](https://github.com/airbnb/visx/tree/HEAD/packages/visx-a11y), [v4.0.0](https://github.com/airbnb/visx/releases/tag/v4.0.0)
- TanStack Charts: [S2 so sánh](https://github.com/TanStack/charts/blob/HEAD/docs/comparison.md), [Accessibility](https://github.com/TanStack/charts/blob/HEAD/docs/guides/accessibility.md), [Animation](https://github.com/TanStack/charts/blob/HEAD/docs/guides/dynamic-data-and-animation.md)
- Unovis: [S1 đo dung lượng](https://github.com/f5/unovis/blob/HEAD/packages/website/scripts/why-unovis-build-sizes/RESULTS.md), [README](https://github.com/f5/unovis)
- Observable Plot: [Accessibility](https://github.com/observablehq/plot/blob/HEAD/docs/features/accessibility.md), [Area](https://github.com/observablehq/plot/blob/HEAD/docs/marks/area.md), [Getting started](https://github.com/observablehq/plot/blob/HEAD/docs/getting-started.md)
- Khác: [Nivo line types](https://github.com/plouc/nivo/blob/HEAD/packages/line/src/types.ts), [uPlot README](https://github.com/leeoniya/uPlot), [LayerChart bundle size](https://github.com/techniq/layerchart/blob/HEAD/docs/src/content/guides/bundle-size.md), [Vega-Lite](https://github.com/vega/vega-lite), [D3](https://github.com/d3/d3)
- Chuẩn: [WAI-ARIA slider](https://github.com/w3c/aria-practices/blob/HEAD/content/patterns/slider/slider-pattern.html), [Intl.NumberFormat](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Intl/NumberFormat/NumberFormat), [CLDR tiếng Việt](https://github.com/unicode-org/cldr-json/blob/HEAD/cldr-json/cldr-numbers-full/main/vi/numbers.json)
