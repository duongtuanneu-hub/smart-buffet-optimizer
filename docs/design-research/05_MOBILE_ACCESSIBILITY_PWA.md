# 05 – Mobile, Accessibility, PWA và kiểm thử giao diện

Ngày nghiên cứu: 2026-12-24. Mọi khuyến nghị là **đề xuất của AI**, chưa phải quyết định của PO.

## Kết luận

1. PWA khả thi với chi phí 0 đồng, nhưng nên làm theo hai bước: trước hết là manifest và icon, sau đó mới thêm service worker chỉ cache app shell.
2. Nếu PO chọn Vite: đề xuất `vite-plugin-pwa` (82/100), cập nhật bằng cách hỏi người dùng. Nếu chọn Next.js: manifest có sẵn, thêm Serwist khi cần offline.
3. Không cache hồ sơ dị ứng và response cá nhân. Khi offline, không hiển thị kết luận dị ứng cũ như kết quả hiện hành.
4. Bộ kiểm thử tối thiểu: **Playwright + `@axe-core/playwright`**. Thêm Lighthouse CI khi đã có bản build. Storybook là tùy chọn.
5. Vướng mắc chính là B-04. Hai cách phối hợp tuân thủ được nêu ở mục 3.4; cả hai cần PO duyệt qua P-14.
6. Không có công cụ nào được cài hay chạy. Tài liệu này **không có kết quả benchmark**.

Nhãn: **VERIFIED** = đã đọc nguồn chính thức ngày 2026-12-24; **ESTIMATED** = suy luận; **UNKNOWN** = chưa rõ.

## 1. PWA và mobile

### 1.1 Cài đặt lên màn hình chính

| Nội dung | iOS Safari | Android Chrome | Nhãn |
| :--- | :--- | :--- | :--- |
| Cách cài | Thủ công: Share → Add to Home Screen, không có install prompt [S1] | Có giao diện cài của trình duyệt; tạo WebAPK trên máy có Google Mobile Services [S1][S2] | VERIFIED |
| Manifest | Từ iOS 26, mọi website thêm vào Home Screen mặc định mở như web app, không cần manifest [S3] | Cần `name` hoặc `short_name`, icon 192 và 512 px, `start_url`, `display` [S2] | VERIFIED |
| Service worker | Không bắt buộc để cài | Không bắt buộc để cài [S2] | VERIFIED |
| Nút cài trong trang | `beforeinstallprompt` không chạy trên Safari iOS [S4] | Dùng được; MDN xem đây là cơ chế cũ, chỉ nên làm fallback [S2] | VERIFIED |
| Storage | Mỗi lần cài có storage riêng [S1] | Nguồn đã đọc không nêu | VERIFIED / UNKNOWN |

Hệ quả: trên iOS, dữ liệu nhập trong Safari không tự xuất hiện trong bản đã cài. Trên iOS nên có hướng dẫn cài bằng tiếng Việt thay cho nút "Cài đặt".

### 1.2 Origin và test trên điện thoại

Service worker cần HTTPS. `localhost` và `127.0.0.0/8` được coi là tin cậy; MDN không liệt kê địa chỉ IP trong mạng LAN [S5][S2].

| Cách mở app do FastAPI phục vụ | Giao diện | Service worker | Ghi chú |
| :--- | :--- | :--- | :--- |
| `http://localhost` trên cùng máy | Được | Được | Phù hợp khi phát triển |
| `http://<IP LAN>` từ điện thoại | Được | **Không** (ESTIMATED theo [S5]) | Đủ để xem layout và thử chạm. Phải mở cổng ra mạng LAN: chỉ làm trên mạng tin cậy, dùng dữ liệu giả |
| Android qua USB port forwarding, mở `localhost` trên máy | Được [S6] | Nhiều khả năng được, vì origin là `localhost` (ESTIMATED) | Không cần mở cổng ra LAN |
| HTTPS origin công khai | Được | Được | Phụ thuộc P-29, chưa chốt |

iPhone không có đường tương đương USB port forwarding trong các nguồn đã đọc (UNKNOWN). Muốn thử PWA đầy đủ trên iPhone thì cần HTTPS.

Giới hạn quan trọng: cài PWA **không** đưa backend hay AI local lên điện thoại. Khi máy chạy FastAPI tắt, app chỉ mở được shell.

### 1.3 Được cache gì

web.dev khuyến nghị cache-first cho app shell, network-only cho nội dung phải luôn mới, và network rồi mới cache cho giá, kèm lưu ý về độ mới [S7]. Áp dụng vào sản phẩm (đề xuất):

| Dữ liệu | Chiến lược đề xuất | Lý do |
| :--- | :--- | :--- |
| HTML shell, JS, CSS, font, icon có hash | Precache | Không chứa dữ liệu cá nhân |
| Ảnh món dùng chung | Cache-first, giới hạn số lượng | Không nhạy cảm |
| Từ điển món, giá tham chiếu | Network-first; bản cache phải có `version` và ngày | Có thể cũ, phải ghi rõ ngày |
| Giá vé | Network-first hoặc không cache; nếu dùng bản cũ thì hiện "Giá lưu ngày …" | Giá sai làm sai kết luận |
| Hồ sơ dị ứng | **Không** đưa vào Cache Storage | Dữ liệu liên quan sức khỏe |
| Response `/analyze`, `/compare`, trích xuất menu | **Network-only**, server trả `Cache-Control: no-store` | Chứa dữ liệu cá nhân, dễ cũ |
| Kết luận loại hay giữ món theo dị ứng | **Không cache, không khôi phục** | D-16: chưa xác minh thì loại. Kết luận cũ có thể sai sau khi sửa món |

Nguyên tắc: service worker dùng **allowlist**. URL không có trong danh sách thì không cache. Khi offline, hiện "Đang ngoại tuyến, chưa thể phân tích", không hiện số cũ.

### 1.4 Cập nhật phiên bản

- `vite-plugin-pwa` mặc định dùng chế độ prompt: báo có bản mới, người dùng bấm thì trang tải lại [S8]. Nên giữ mặc định này vì tự tải lại có thể làm mất menu đang nhập (ESTIMATED).
- Phục vụ `sw.js` với `no-cache, no-store, must-revalidate`, theo ví dụ của Next.js [S4].
- Gửi `ruleset_version` và `catalog_version` trong mỗi kết quả. Client thấy version khác thì bỏ kết quả và yêu cầu tính lại (đề xuất).
- Khi sửa món hoặc hồ sơ dị ứng, đánh dấu kết quả cũ là hết hiệu lực ngay, trước khi có response mới.

### 1.5 Lưu trữ và quyền riêng tư

P-19 (có lưu hồ sơ hay không) **chưa được quyết định**. Các lựa chọn:

| Phương án | Còn sau khi tải lại trang | Còn sau khi đóng tab | Rủi ro và đánh đổi |
| :--- | :--- | :--- | :--- |
| A. Chỉ trong bộ nhớ | Không | Không | Ít dấu vết nhất; phải nhập lại, dễ bực trên mobile |
| B. `sessionStorage` | Có | Thường là không; trình duyệt có thể khôi phục phiên | Cân bằng; script trong trang vẫn đọc được nếu có XSS |
| C. IndexedDB, bật bằng opt-in | Có | Có | Tiện nhất; cần nút xóa, giải thích rõ, và rủi ro khi dùng chung máy |
| D. Lưu ở backend | Có | Có | Cần tài khoản, bảo mật và chính sách dữ liệu; phụ thuộc P-29 |

Cột hành vi là kiến thức nền, chưa kiểm trong app. Nếu PO chưa quyết định, A là phương án ít thu thập nhất và khớp đề xuất cũ ở P-19.

- Safari xóa dữ liệu do script tạo (IndexedDB, LocalStorage, service worker) sau 7 ngày dùng Safari mà không tương tác với site. Web app trên Home Screen có bộ đếm riêng [S9][S10]. VERIFIED.
- `navigator.storage.persist()` có thể xin giữ dữ liệu; WebKit quyết định theo heuristic, ví dụ site có mở như Home Screen app không [S11]. Vì vậy không coi storage trên trình duyệt là bản lưu duy nhất.
- Không ghi dị ứng vào URL, log, analytics, tên file ảnh chụp hoặc báo cáo test.

### 1.6 Chấm điểm công cụ PWA

Cột: Fit 20, Core 15, Claude 15, License và chi phí 15, Maintain 10, Perf 10, A11y 5, Tích hợp 5, Hệ sinh thái 5. Dấu `?` = chưa kiểm chứng, tối đa 60% điểm của cột.

| Công cụ | Fit | Core | Claude | Lic | Maint | Perf | A11y | Int | Eco | **Tổng** |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| vite-plugin-pwa 2.0.0 | 18 | 14 | 9? | 15 | 9 | 6? | 3? | 4 | 4 | **82** |
| Workbox 7.4.1 dùng trực tiếp | 15 | 13 | 9? | 15 | 8 | 6? | 3? | 3 | 5 | **77** |
| Serwist 9.5.12 | 14 | 13 | 9? | 15 | 6 | 6? | 3? | 3 | 3 | **72** |
| Service worker tự viết | 14 | 9 | 9? | 15 | 6 | 6? | 3? | 3 | 2 | **67** |
| Next.js có sẵn | 10 | 6 | 9? | 15 | 9 | 6? | 3? | 3 | 4 | **65** |

- **vite-plugin-pwa** (MIT): dùng Workbox, có manifest và luồng hỏi cập nhật. `package.json` cho phép Vite 3 đến 8, cần Node từ 20.19.
- **Workbox** (MIT): README ghi nhóm Chrome Aurora là chủ mới. Dùng trực tiếp thì phải tự nối vào build.
- **Serwist** (MIT): fork của Workbox; tài liệu Next.js nêu đây là một lựa chọn cho offline, có ví dụ Turbopack và webpack [S4]. Cộng đồng nhỏ hơn.
- **Next.js**: có manifest; `useOffline` còn experimental. Không tự tạo offline cache đầy đủ. Điểm fit thấp vì chỉ có giá trị khi PO chọn Next.js.
- **Tự viết**: hợp lý nếu chỉ precache vài file. Rủi ro là tự xử lý version và dọn cache.

### 1.7 Tương tác cảm ứng

| Hạng mục | Căn cứ | Đề xuất |
| :--- | :--- | :--- |
| Kích thước vùng chạm | WCAG 2.5.8 AA: 24×24 CSS px, có ngoại lệ [S12]. Apple: 44×44 pt [S13]. Google: khoảng 48 px, cách nhau khoảng 8 px [S14] | Mặc định 48 px, không dưới 44 px cho nút chính |
| Slider sức ăn và cuộn trang | `touch-action: pan-y` giữ cuộn dọc cho trình duyệt, giao kéo ngang cho app; `none` có thể cản zoom [S15] | Slider ngang, `pan-y` chỉ trên track (component của shadcn đặt sẵn `touch-none`, phải thử rồi mới đổi). Thêm nút −/+ |
| Gọi API khi kéo | ESTIMATED | Cập nhật nhãn ngay; gọi API khi dừng khoảng 150 ms, hủy request cũ |
| Bottom sheet | ESTIMATED | Có nút Đóng, không chỉ vuốt; quản lý focus như dialog; đừng đặt slider ngang trong vùng vuốt ngang |
| Safe area | `viewport-fit=cover` và `env(safe-area-inset-*)` [S16][S17] | Cộng inset dưới vào thanh CTA cố định |
| Bàn phím ảo | `interactive-widget` mặc định là `resizes-visual` [S16]; mức hỗ trợ trên iOS: UNKNOWN | Dùng `inputmode="numeric"`; không để CTA che ô nhập; thử trên máy thật |
| Zoom | MDN khuyến cáo không chặn zoom [S16] | Không dùng `user-scalable=no` |

### 1.8 Hiệu năng

Ngưỡng "good" của Core Web Vitals, đo tại percentile 75: LCP ≤ 2,5 s; INP ≤ 200 ms; CLS ≤ 0,1 [S18]. VERIFIED.

Performance budget dưới đây là **đề xuất**, chưa đo và cần chỉnh sau bản build đầu tiên:

| Chỉ số trên trang đầu, mobile | Budget đề xuất |
| :--- | ---: |
| JavaScript nén | ≤ 170 KB |
| CSS nén | ≤ 40 KB |
| Font, có subset tiếng Việt | ≤ 100 KB, tối đa 2 file |
| Ảnh trong màn hình đầu | ≤ 200 KB |
| LCP / TBT trong Lighthouse mobile | ≤ 2,5 s / ≤ 200 ms |
| CLS | ≤ 0,05 |
| Nhãn slider phản hồi khi kéo | ≤ 100 ms |

Thư viện biểu đồ nên tải lazy. Thời gian AI xử lý không tính vào LCP nhưng cần trạng thái tiến trình riêng. Lighthouse không đo INP thực tế; TBT chỉ là chỉ số thay thế trong lab.

## 2. Accessibility: WCAG 2.2 AA

Nội dung tiêu chí đọc từ repo `w3c/wcag` [S12], vì trang w3.org trả 403.

| Tiêu chí | Mức | Áp dụng cho sản phẩm |
| :--- | :---: | :--- |
| 1.4.3 Contrast | AA | Chữ 4,5:1, chữ lớn 3:1; kiểm **riêng** light và dark |
| 1.4.11 Non-text contrast | AA | Track, thumb, viền input và đường biểu đồ cần thiết: 3:1 |
| 1.4.1 Use of color | A | Năm mức kết luận (Đáng, Nghiêng về đáng, Nghiêng về không đáng, Không đáng, Chưa đủ dữ liệu) phải có chữ và icon, không chỉ xanh đỏ |
| 1.4.4, 1.4.10 Resize, Reflow | AA | Chữ phóng 200%; dùng được ở rộng 320 px |
| 1.4.13 Hover or focus | AA | Tooltip biểu đồ phải đóng được và không mất khi rê vào |
| 2.4.11 Focus not obscured | AA | Thanh CTA cố định và sheet không che hết phần tử đang focus |
| 2.5.7 Dragging | AA | Mọi thao tác kéo cần cách bấm một điểm: nút −/+ hoặc ô số |
| 2.5.8 Target size | AA | Xem mục 1.7 |
| 3.1.1 Language | A | `<html lang="vi">`; đánh dấu `lang` riêng cho tên món nước ngoài khi hữu ích |
| 4.1.2, 4.1.3 Name/role, Status | A, AA | Component tự viết có name, role, value; kết quả mới được thông báo mà không cướp focus |
| 2.3.3 Animation | **AAA** | Không bắt buộc ở AA nhưng nên hỗ trợ `prefers-reduced-motion` |

**Slider sức ăn.** Ưu tiên `<input type="range">` thật, vì APG cảnh báo slider ARIA tự viết có thể khó dùng với công nghệ hỗ trợ trên màn hình cảm ứng [S19]. MDN khuyên dùng `aria-valuetext` khi con số tự nó chưa đủ nghĩa [S20]; đơn vị gram và mức ăn thuộc trường hợp đó:

```html
<label for="capacity">Sức ăn của bạn</label>
<input id="capacity" type="range" min="200" max="900" step="50" value="450"
       aria-valuetext="450 gam, mức ăn vừa">
<output for="capacity">450 g – mức ăn vừa</output>
```

Con số theo bản nháp business rules, chờ PO duyệt. Script phải cập nhật `aria-valuetext` khi giá trị đổi.

**Live region.** Có sẵn trong DOM một `role="status"`. Chỉ cập nhật sau khi kết quả ổn định, ví dụ: "Nghiêng về đáng. Nguyên liệu ước tính khoảng 793 nghìn đồng, vé 675 nghìn đồng." Không đọc từng bước kéo. Lỗi hoặc cảnh báo dị ứng cần hiện bằng chữ, không chỉ toast tự tắt.

**Biểu đồ.** Kèm một câu tóm tắt và bảng dữ liệu tương đương. **Dị ứng.** Dùng "Chưa xác minh – đã loại", không dùng dấu tích xanh hay chữ "an toàn".

## 3. Kiểm thử và tự review giao diện

### 3.1 So sánh cho Claude Code

| | Playwright CLI | Playwright MCP | Chrome DevTools MCP |
| :--- | :--- | :--- | :--- |
| Mục đích chính | Điều khiển trình duyệt bằng lệnh ngắn | Vòng lặp cần giữ trạng thái và khảo sát sâu | Debug, network, performance trace |
| Token | README nói CLI tiết kiệm hơn vì không nạp schema lớn và accessibility tree dài [S21] | Tốn hơn theo chính README [S22] | Có `--slim` (3 tool) và CLI riêng [S23] |
| Trình duyệt | Nhiều engine qua Playwright | Nhiều engine | Chỉ hỗ trợ chính thức Chrome và Chrome for Testing |
| Quyền | Cần shell và cài đặt | README: **không phải security boundary**; lọc origin cũng không phải | Client xem và sửa được mọi dữ liệu trong trình duyệt |
| Telemetry | Không thấy nhắc trong README (UNKNOWN) | Không thấy nhắc trong README (UNKNOWN) | **Bật mặc định**. Tắt bằng `--no-usage-statistics`; thêm `--no-performance-crux` để không gửi URL tới CrUX |

"Token ít hơn" là tuyên bố của nhà phát triển; ở đây chưa đo. Cả ba đều bị B-04 chặn trong môi trường hiện tại. Nếu sau này được phép, dùng profile tạm và dữ liệu giả.

### 3.2 Chấm điểm công cụ kiểm thử

| Công cụ | Fit | Core | Claude | Lic | Maint | Perf | A11y | Int | Eco | **Tổng** |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Playwright 1.66.1 | 20 | 15 | 9? | 15 | 10 | 6? | 4 | 4 | 5 | **88** |
| axe-core 4.14.1 + `@axe-core/playwright` | 19 | 14 | 9? | 14 | 9 | 6? | 5 | 4 | 5 | **85** |
| Storybook 11.1.0 | 15 | 14 | 9? | 15 | 9 | 4? | 5 | 2 | 5 | **78** |
| Lighthouse 13.9.1 + LHCI 0.18.0 | 15 | 13 | 9? | 15 | 9 | 6? | 3 | 3 | 5 | **78** |
| Playwright CLI 0.1.27 | 14 | 13 | 9? | 15 | 8 | 6? | 3? | 3 | 4 | **75** |
| Chrome DevTools MCP 1.17.0 | 12 | 14 | 9? | 14 | 9 | 5? | 4 | 3 | 5 | **75** |
| Vitest browser mode 5.1.2 | 13 | 12 | 9? | 15 | 9 | 6? | 3? | 3 | 4 | **74** |
| Playwright MCP 0.0.88 | 12 | 13 | 9? | 15 | 8 | 5? | 3? | 3 | 5 | **73** |
| Chromatic (dịch vụ) | 12 | 14 | 9? | 11 | 8 | 5? | 3? | 3 | 4 | **69** |
| Argos | 12 | 13 | 9? | 9? | 8 | 5? | 2? | 3 | 3 | **64** |
| BackstopJS 6.3.x | 10 | 11 | 9? | 15 | 2 | 5? | 1 | 3 | 2 | **58** |

- **Playwright** (Apache-2.0): giả lập thiết bị, `colorScheme`, `reducedMotion`, `locale`, `offline` [S24]; `toHaveScreenshot` và `toMatchAriaSnapshot`. Baseline khác nhau theo OS và môi trường, nên phải tạo và so trên **cùng** môi trường [S25]. Service worker chỉ test được trên Chromium [S26]. Giả lập iPhone không thay thế iPhone thật.
- **axe-core** (MPL-2.0): dùng làm dev dependency không sửa mã nguồn. README nêu trung bình tìm được 57% lỗi WCAG, phần còn lại cần kiểm tay. Có rule `target-size` gắn tag `wcag22aa`; phải bật tag này.
- **Storybook** (MIT): addon a11y dùng axe; chỉ làm fail CI khi đặt `parameters.a11y.test: 'error'`; addon Vitest cần framework dựa trên Vite [S27]. MCP chạy trong dev server; tài liệu khuyên dùng skills cho đa số trường hợp [S28]. Repo `storybookjs/mcp` đã archived, chuyển vào repo chính. Có telemetry; tắt bằng biến `STORYBOOK_DISABLE_TELEMETRY`, vì cấu hình trong file không chặn event `boot` [S29].
- **Lighthouse CI** (Apache-2.0): dùng `--upload.target=filesystem`. **Không** dùng `temporary-public-storage`: ai cũng xem được, do bên thứ ba vận hành. Lighthouse đã bỏ category PWA nên không dùng để chấm PWA.
- **Vitest browser mode** (MIT): có `toMatchScreenshot`, cũng phụ thuộc môi trường [S30]. Hữu ích cho component; trùng phần lớn với Playwright ở giai đoạn đầu.
- **BackstopJS** (MIT): README đang tìm maintainer mới. Không đề xuất.
- **Chromatic**: gói Free 5.000 snapshot/tháng, ghi rõ không cần thẻ [S31]. **Argos**: Hobby 5.000 screenshot/tháng, cho một cá nhân; có cần thẻ không: UNKNOWN; trial 14 ngày chỉ dành cho Pro [S32]. Cả hai gửi ảnh ra dịch vụ ngoài và chưa cần thiết.

### 3.3 Bộ tối thiểu đề xuất

| Giai đoạn | Công cụ |
| :--- | :--- |
| Màn hình đầu tiên | Playwright, `@axe-core/playwright` |
| Có bản build ổn định | Thêm Lighthouse CI với budget ở mục 1.8 |
| Trên khoảng 15 component dùng lại (ngưỡng gợi ý) | Cân nhắc Storybook |
| Trước khi phát hành | Kiểm tay: iPhone + VoiceOver, Android + TalkBack, chỉ bàn phím, zoom 200% |

### 3.4 Cách chạy khi còn B-04

Claude không cài dependency và không gọi localhost. Hai cách dưới đây không yêu cầu Claude làm hai việc đó, nhưng **đều cần PO chốt ở P-14** trước khi dùng.

| | Cách 1: PO chạy một lệnh | Cách 2: GitHub Actions |
| :--- | :--- | :--- |
| Luồng | PO chạy script test; kết quả ghi vào thư mục đã ignore, ví dụ `artifacts/ui-review/`; Claude đọc PNG và JSON | PR kích hoạt workflow; runner chạy app và Playwright, rồi upload artifact; Claude tải bằng `gh run download` |
| Chi phí | 0 đồng | Standard runner miễn phí cho repo public; larger runner **luôn tính phí** [S33] |
| Ưu điểm | Nhanh, ảnh không ra ngoài | Môi trường cố định, hợp để giữ baseline |
| Hạn chế | Cần PO ở mỗi vòng | Chậm hơn; mỗi vòng cần push; cần PO đồng ý thêm workflow |
| Chưa kiểm | Lệnh cụ thể, vì chưa có app | Claude có tải được artifact trong sandbox không: **NOT VERIFIED** |

Quy tắc cho Cách 2:

- Artifact và log của repo public giữ 1 đến 90 ngày, mặc định 90 [S34]. Đề xuất `retention-days: 7`.
- Gói GitHub Free có 500 MB artifact storage. Docs **không nói rõ** artifact của repo public có được miễn hay không, nên hãy coi như bị tính. Không thêm phương thức thanh toán: docs nói usage bị chặn khi hết phần compute kèm theo.
- Coi artifact là **công khai**: chỉ dùng menu giả và hồ sơ giả, không có tên, dị ứng thật hoặc secret.
- Workflow dùng `permissions: contents: read`, không dùng secret, tránh `pull_request_target`, pin action theo commit SHA.
- AI model không chạy trên CI. Dùng response giả cố định để ảnh ổn định.

### 3.5 Vòng tự review hình ảnh

Ma trận: 4 độ rộng (360, 390, 768, 1280) × 2 theme = **8 ảnh cho mỗi trạng thái**. Bắt đầu với 4 trạng thái: nhập menu, kết quả, so sánh hai hạng vé, lỗi hoặc offline. Tổng 32 ảnh mỗi vòng đầy đủ.

1. **Chạy:** PO hoặc CI khởi động app với fixture cố định, `locale: vi-VN`, đợi font tải xong, tắt animation khi chụp.
2. **Thu thập:** PNG, axe JSON, ARIA snapshot, lỗi console và kiểm tra tràn ngang (`scrollWidth > clientWidth`).
3. **Đọc JSON trước:** sửa lỗi axe mức critical và serious, lỗi console, tràn ngang. Việc này rẻ hơn xem ảnh.
4. **Xem ảnh:** 360 light và 1280 dark trước, rồi các ảnh còn lại nếu có thay đổi. Checklist: thứ bậc thông tin, kết luận thấy ngay không, dấu tiếng Việt bị cắt, số tiền xuống dòng, CTA bị che, tương phản, trạng thái chỉ dựa vào màu.
5. **Ghi finding:** mã, ảnh, vị trí, mức độ, cách sửa. Không ghi "đẹp hơn" nếu không có lý do cụ thể.
6. **Sửa** tối đa 5 finding quan trọng mỗi vòng, rồi chạy lại phần bị ảnh hưởng.

**Điều kiện dừng – đạt:** không còn lỗi axe critical/serious, console error hay tràn ngang; không còn finding mức cao; lần chạy đầy đủ cuối cùng không có regression.

**Điều kiện dừng – chưa đạt:** sau **3 vòng**, hoặc cùng một finding lặp lại 2 vòng. Khi đó dừng và báo PO kèm ảnh. Không tự cập nhật baseline để test pass; PO duyệt ảnh trước khi baseline đổi. Kết quả axe "incomplete" cần kiểm tay, không ghi PASS.

## 4. Quyết định cần PO

| Việc | Liên quan |
| :--- | :--- |
| Chọn Cách 1, Cách 2, hoặc cả hai | P-14 |
| Hồ sơ dị ứng: phương án A, B, C hay D | P-19 |
| Có origin HTTPS hay không; nếu không, PWA đầy đủ trên điện thoại chưa khả thi | P-29 |
| Framework, vì nó quyết định công cụ PWA | P-28 |

## 5. Giới hạn và chưa kiểm chứng

- Chưa cài, chạy hay đo công cụ nào. Mọi điểm Performance là `?`; điểm có tính phán đoán của AI.
- Chưa thử trên iPhone hoặc Android thật. Hành vi iOS dựa trên tài liệu; [S3] viết ở giai đoạn Safari 26 beta.
- Một số trang web được đọc qua công cụ tóm tắt, không đọc nguyên văn toàn bộ. Trang MDN `touch-action` và `env()` chỉ đọc phần đầu.
- Trang Apple HIG không đọc được nội dung; số 44 pt lấy từ kết quả tìm kiếm trên `developer.apple.com`.
- Tương thích giữa Storybook 11, Vitest 5 và phiên bản Vite sẽ chọn: UNKNOWN.
- Version và ngày phát hành lấy từ GitHub ngày 2026-12-24. GitHub Releases của BackstopJS dừng ở v3.8.8, còn `package.json` ghi 6.3.25.

## 6. Nguồn

Đọc ngày 2026-12-24.

- [S1] [web.dev – PWA installation](https://web.dev/learn/pwa/installation)
- [S2] [MDN – Making PWAs installable](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Making_PWAs_installable)
- [S3] [WebKit – Safari 26 beta](https://webkit.org/blog/16993/news-from-wwdc25-web-technology-coming-this-fall-in-safari-26-beta/)
- [S4] [Next.js – PWA guide](https://nextjs.org/docs/app/guides/progressive-web-apps)
- [S5] [MDN – Secure contexts](https://developer.mozilla.org/en-US/docs/Web/Security/Secure_Contexts)
- [S6] [Chrome – Access local servers](https://developer.chrome.com/docs/devtools/remote-debugging/local-server)
- [S7] [web.dev – Service worker và HTTP caching](https://web.dev/articles/service-worker-caching-and-http-caching)
- [S8] [Vite PWA – Prompt for update](https://vite-pwa-org.netlify.app/guide/prompt-for-update)
- [S9] [WebKit – 7-day cap](https://webkit.org/blog/10218/full-third-party-cookie-blocking-and-more/)
- [S10] [MDN – Storage quotas and eviction](https://developer.mozilla.org/en-US/docs/Web/API/Storage_API/Storage_quotas_and_eviction_criteria)
- [S11] [WebKit – Storage policy](https://webkit.org/blog/14403/updates-to-storage-policy/)
- [S12] [w3c/wcag – Success criteria source](https://github.com/w3c/wcag/tree/main/guidelines/sc)
- [S13] [Apple – UI Design Dos and Don'ts](https://developer.apple.com/design/tips/)
- [S14] [web.dev – Accessible tap targets](https://web.dev/articles/accessible-tap-targets)
- [S15] [MDN – touch-action](https://developer.mozilla.org/en-US/docs/Web/CSS/touch-action)
- [S16] [MDN – meta viewport](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/meta/name/viewport)
- [S17] [MDN – env()](https://developer.mozilla.org/en-US/docs/Web/CSS/env)
- [S18] [web.dev – Web Vitals](https://web.dev/articles/vitals)
- [S19] [w3c/aria-practices – Slider pattern](https://github.com/w3c/aria-practices/blob/main/content/patterns/slider/slider-pattern.html)
- [S20] [MDN – aria-valuetext](https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Reference/Attributes/aria-valuetext)
- [S21] [microsoft/playwright-cli](https://github.com/microsoft/playwright-cli)
- [S22] [microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp)
- [S23] [ChromeDevTools/chrome-devtools-mcp](https://github.com/ChromeDevTools/chrome-devtools-mcp)
- [S24] [Playwright – Emulation](https://playwright.dev/docs/emulation)
- [S25] [Playwright – Visual comparisons](https://playwright.dev/docs/test-snapshots); [Accessibility testing](https://playwright.dev/docs/accessibility-testing)
- [S26] [Playwright – Service workers](https://playwright.dev/docs/service-workers)
- [S27] [Storybook – Accessibility tests](https://storybook.js.org/docs/writing-tests/accessibility-testing)
- [S28] [Storybook – MCP](https://storybook.js.org/docs/ai/mcp/overview)
- [S29] [Storybook – Telemetry](https://storybook.js.org/docs/configure/telemetry)
- [S30] [Vitest – Visual regression testing](https://vitest.dev/guide/browser/visual-regression-testing)
- [S31] [Chromatic – Pricing](https://www.chromatic.com/pricing)
- [S32] [Argos – Pricing](https://argos-ci.com/pricing)
- [S33] [GitHub – Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)
- [S34] [GitHub – Artifact retention](https://docs.github.com/en/organizations/managing-organization-settings/configuring-the-retention-period-for-github-actions-artifacts-and-logs-in-your-organization); [Download artifacts](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/download-workflow-artifacts)
- README và mã nguồn: [vite-plugin-pwa](https://github.com/vite-pwa/vite-plugin-pwa), [Workbox](https://github.com/GoogleChrome/workbox), [Serwist](https://github.com/serwist/serwist), [axe-core](https://github.com/dequelabs/axe-core), [axe-core-npm](https://github.com/dequelabs/axe-core-npm), [Lighthouse](https://github.com/GoogleChrome/lighthouse), [Lighthouse CI](https://github.com/GoogleChrome/lighthouse-ci), [BackstopJS](https://github.com/garris/BackstopJS), [storybookjs/mcp](https://github.com/storybookjs/mcp)
