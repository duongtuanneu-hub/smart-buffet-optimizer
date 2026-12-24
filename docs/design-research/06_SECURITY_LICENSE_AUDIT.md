# 06 – Kiểm tra license, asset và bảo mật

Ngày kiểm tra: 2026-12-24. Đây là đánh giá của AI, **không phải tư vấn pháp lý** và không phải quyết định của Product Owner (PO).

**Kết luận**

- Phần lớn ứng viên dùng MIT, ISC, BSD-3-Clause hoặc Apache-2.0. Các license này cho phép dùng thương mại và dùng trong repo public, miễn là giữ copyright và license.
- Không nên đưa vào lõi: **GSAP** (license độc quyền của Webflow) và **React Bits** (MIT kèm Commons Clause). Không sao chép nội dung từ repo `anthropics/claude-code` (all rights reserved).
- Icon: đề xuất **Lucide**, vì có đủ cặp icon "có/không" cho nhiều nhóm dị ứng. Font: nên chọn font có subset tiếng Việt **và** số đều cột. Không tìm thấy số đều cột (`tnum`) trong mã nguồn Be Vietnam Pro và Lexend.
- Ảnh món ăn: tải thủ công một bộ nhỏ, tự host, ghi nguồn từng ảnh, gắn nhãn "Ảnh minh họa". Không dùng ảnh từ website nhà hàng.
- Rủi ro lớn nhất là supply chain npm. Trong năm 2026 có ít nhất hai đợt mã độc chạm tới hệ sinh thái frontend (TanStack và @antv). Cần lockfile, chặn install script và chờ vài ngày trước khi nhận version mới.

Nhãn: **VERIFIED** = đã đọc nguồn gốc ngày 2026-12-24. **ESTIMATED** = suy luận. **UNKNOWN** = chưa có dữ liệu. Nếu không ghi nhãn thì thông tin license và advisory là VERIFIED.

## 1. License

### 1.1 Nhóm thông thường

Đã đọc file LICENSE của từng repo qua GitHub API, không chỉ dựa vào trường SPDX. Với cả nhóm này: dùng thương mại **được**, phân phối trong repo public **được**.

| License | Repo | Nghĩa vụ chính |
| :--- | :--- | :--- |
| MIT – framework, build | react/react, vitejs/vite, vercel/next.js, vuejs/core, nuxt/nuxt, sveltejs/kit, TanStack/router, tailwindlabs/tailwindcss | Giữ copyright và nội dung license |
| MIT – component | shadcn-ui/ui, radix-ui/primitives, mui/base-ui, mantinedev/mantine, saadeghi/daisyui, magicuidesign/magicui, emilkowalski/vaul | Như trên. Code copy vào repo (shadcn, Magic UI) cũng phải giữ notice |
| MIT – animation | motiondivision/motion, juliangarnier/anime, formkit/auto-animate, pmndrs/react-spring | Như trên |
| MIT – chart | recharts/recharts, chartjs/Chart.js, plouc/nivo, airbnb/visx, uber/react-vis, leeoniya/uPlot | Như trên |
| MIT – icon, PWA, test | phosphor-icons/core, tabler/tabler-icons, fontsource/fontsource, vite-pwa/vite-plugin-pwa, GoogleChrome/workbox, serwist/serwist, storybookjs/storybook, vitest-dev/vitest, garris/BackstopJS | Như trên. License của Fontsource là cho code; mỗi font có license riêng |
| MIT – design skill | nextlevelbuilder/ui-ux-pro-max-skill, Leonxlnx/taste-skill, vercel-labs/web-interface-guidelines | Như trên |
| ISC | d3/d3, observablehq/plot | Giữ copyright và nội dung license |
| BSD-3-Clause | ChromeDevTools/chrome-devtools-mcp | Giữ notice; không dùng tên tác giả để quảng bá |
| Apache-2.0 | heroui-inc/heroui, lovell/sharp, microsoft/playwright-mcp, microsoft/playwright-cli, GoogleChrome/lighthouse, GoogleChrome/lighthouse-ci, google-labs-code/design.md | Kèm license, ghi rõ file đã sửa; có điều khoản bằng sáng chế |
| Apache-2.0, có file NOTICE | apache/echarts, adobe/react-spectrum, pbakaus/impeccable, microsoft/playwright, style-dictionary/style-dictionary | Như trên, thêm: khi phân phối lại phải giữ các attribution liên quan trong NOTICE |

ECharts còn chứa một số file từ d3 theo BSD-3-Clause, nên cần kèm `licenses/LICENSE-d3`.

### 1.2 Nhóm cần chú ý

| Repo | License thực tế | Dùng thương mại | Trong repo public | Đánh giá |
| :--- | :--- | :--- | :--- | :--- |
| greensock/GSAP | "Standard no-charge license", chủ sở hữu là Webflow; không có file LICENSE trong repo | Được cho website và web app | Không thấy điều khoản về phân phối lại | **Không dùng** |
| DavidHDev/react-bits | MIT + Commons Clause | Được, khi nằm trong sản phẩm | Không được phân phối lại chính component, kể cả bản port | **Không dùng** |
| lucide-icons/lucide | ISC; các icon gốc Feather theo MIT | Được | Được | Dùng được; giữ cả hai notice |
| withastro/astro | MIT; kèm notice MIT cho phần gốc từ SvelteKit và Vite | Được | Được | Dùng được |
| anthropics/skills | Không có license chung. 18 trong 19 skill có `LICENSE.txt` và đều là Apache-2.0, gồm `frontend-design` | Được, theo từng skill | Được, theo từng skill | Dùng được, trừ `doc-coauthoring` (không có license) |
| anthropics/claude-code | "All rights reserved", theo Commercial Terms | Dùng công cụ theo điều khoản | **Không** sao chép nội dung repo | Chỉ dùng như công cụ |
| vercel-labs/agent-skills | README ghi "MIT", không có file LICENSE. Metadata của `web-design-guidelines` không ghi license | Có vẻ được | Chưa chắc vì thiếu copyright và license đầy đủ | Vàng: chỉ tham khảo, không copy vào repo |
| dequelabs/axe-core | MPL-2.0 (copyleft theo từng file) | Được | Được | Dùng làm công cụ test. Nếu sửa file của axe rồi phân phối thì phải công khai file đó. Không đưa vào bundle production |

**GSAP.** License cấm dùng trong công cụ tạo animation không cần code cạnh tranh với Webflow. Webflow có thể chấm dứt license nếu người dùng vi phạm. Smart Buffet Optimizer không phải công cụ như vậy nên có vẻ được phép dùng (ESTIMATED), nhưng đây không phải open source và đã có lựa chọn MIT thay thế.

**React Bits.** License cho phép dùng thương mại "so long as you do not sell, sublicense, or redistribute the components themselves". Repo public chứa source của component nên khó tách khỏi việc phân phối lại. Điều này cũng cản trở PO nếu sau này chọn license mở cho dự án.

**sharp.** Bản thân sharp là Apache-2.0, nhưng binary dựng sẵn chứa libvips, glib, libheif, librsvg, pango theo LGPLv3. Chỉ chạy lúc build thì sản phẩm web không phân phối các thư viện này. Nếu đóng gói server hoặc Docker image có sharp thì phải kèm notice LGPL (ESTIMATED).

**License của dự án.** Repo hiện chưa có file LICENSE và PO chưa chọn. Khi chọn, cần ghi rõ license đó **không** áp dụng cho ảnh, font và icon của bên thứ ba.

## 2. Asset

### 2.1 Icon

Số lượng đếm từ danh sách file SVG trong repo.

| Bộ | Số icon | Icon món ăn đáng chú ý | Thiếu |
| :--- | ---: | :--- | :--- |
| Lucide | 2.212 | beef, ham, drumstick, bacon, fish, **shrimp**, egg-fried, soup, bowl-chopsticks, salad, dessert | cua, mực, sushi, nướng, nấm |
| Tabler | 5.654 outline, 1.373 filled | **meat, grill, sausage, mushroom**, fish, egg-fried, soup, bowl-chopsticks, salad | tôm, cua, mực, sushi |
| Phosphor | 1.512 × 6 kiểu nét | shrimp, fish, onigiri, bowl-steam, cooking-pot, pepper | thịt, nướng, mực, cua, sushi |

- **Nhóm dị ứng:** Lucide có `shrimp-off`, `fish-off`, `egg-off`, `milk-off`, `nut-off`, `wheat-off`, `bean-off`. Tabler có fish, egg, milk, wheat nhưng không có tôm và `nut-off`.
- Icon "off" chỉ được mang nghĩa "người dùng cần tránh". Không dùng để ngụ ý món an toàn (D-16). Luôn có chữ đi kèm.
- Không bộ nào phủ đủ buffet Việt Nam. Nên dùng một bộ duy nhất và tự vẽ vài icon còn thiếu theo cùng lưới và độ dày nét. Không trộn nhiều bộ.

| Tiêu chí (tối đa) | Lucide | Tabler | Phosphor |
| :--- | ---: | ---: | ---: |
| Product fit (20) | 18 | 16 | 14 |
| Chức năng chính (15) | 13 | 13 | 14 |
| Claude Code (15) | 9? | 9? | 9? |
| Chi phí, license (15) | 14 | 15 | 15 |
| Bảo trì (10) | 9 | 9 | 5 |
| Performance (10) | 6? | 6? | 6? |
| Accessibility (5) | 3? | 3? | 3? |
| Tích hợp (5) | 5 | 4 | 4 |
| Độ trưởng thành (5) | 5 | 5 | 4 |
| **Tổng** | **82** | **80** | **74** |

"?" = chưa kiểm chứng, tối đa 60% số điểm. Lucide hơn nhờ nhóm dị ứng. Phosphor có nhiều kiểu nét nhất nhưng release gần nhất là 2024-02-01.

### 2.2 Font

Tất cả font dưới đây theo SIL OFL 1.1 và có subset `vietnamese` trong `METADATA.pb` của google/fonts. Cột "Số đều cột" dựa trên feature `tnum` trong **mã nguồn** font hoặc trang chính thức, chưa kiểm trên file WOFF2 phát hành.

| Font | Variable | Số đều cột | Ghi chú |
| :--- | :--- | :--- | :--- |
| Hanken Grotesk | Có | Có | Chữ số mặc định đã gần như đều nhau |
| Onest | Có | Có | Không có italic |
| Plus Jakarta Sans | Có | Có | |
| Manrope | Có | Có | Không có italic |
| Geist, Geist Mono | Có | Có (Geist) | |
| Inter | Có | Có | Rất phổ biến nên ít bản sắc |
| Space Grotesk | Có | Có | Không có italic |
| Bricolage Grotesque | Có, có optical size | Có | Hợp làm tiêu đề |
| Newsreader | Có, có optical size | Có | Serif |
| Fraunces | Có, 4 trục | Không tìm thấy | Chỉ dùng cho tiêu đề |
| Playfair Display | Có | Không tìm thấy | Có Reserved Font Name |
| Lexend | Có | **Không tìm thấy** | Có Reserved Font Name |
| Be Vietnam Pro | **Không** (18 file tĩnh) | **Không tìm thấy** | Số 1 và 0 rộng khác nhau, ví dụ 461 và 716 đơn vị trong nguồn |
| JetBrains Mono | Có | Monospace | |

**Không có subset `vietnamese` trên Google Fonts:** DM Sans, Figtree, Outfit, Sora, Instrument Sans, Instrument Serif. Loại các font này dù rất hay xuất hiện trong gợi ý của AI.

Số đều cột quan trọng vì giá vé và điểm hòa vốn thay đổi liên tục khi kéo slider sức ăn. Nếu chữ số rộng hẹp khác nhau thì con số sẽ bị giật ngang.

| Cặp font | Fit 20 | Lõi 15 | Claude 15 | License 15 | Bảo trì 10 | Perf 10 | A11y 5 | Tích hợp 5 | Trưởng thành 5 | Tổng |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Bricolage Grotesque + Onest | 18 | 13 | 9? | 15 | 6? | 6? | 3? | 4 | 3 | **77** |
| Fraunces + Hanken Grotesk | 17 | 12 | 9? | 15 | 6? | 6? | 3? | 4 | 4 | **76** |
| Newsreader + Geist | 16 | 14 | 9? | 15 | 6? | 6? | 3? | 4 | 3 | **76** |
| Plus Jakarta Sans (một font) | 14 | 13 | 9? | 15 | 6? | 6? | 3? | 5 | 4 | **75** |
| Inter (một font) | 11 | 15 | 9? | 15 | 6? | 6? | 3? | 5 | 5 | **75** |
| Be Vietnam Pro (một font) | 14 | 8 | 9? | 15 | 6? | 5? | 3? | 5 | 4 | **69** |
| Space Grotesk + JetBrains Mono | 11 | 12 | 9? | 15 | 6? | 5? | 3? | 4 | 4 | **69** |

Chênh lệch dưới 5 điểm không có ý nghĩa. Cần chọn theo visual direction và xem thử dấu tiếng Việt chồng (ế, ổ, ữ) ở cỡ lớn.

**Tự host, không dùng Google CDN.** Khi tải font từ CDN, trình duyệt phải kết nối tới bên thứ ba và lộ địa chỉ IP (ESTIMATED; không đọc được trang privacy của Google Fonts). Tự host còn giúp CSP chặt hơn và PWA chạy offline.

**Nghĩa vụ OFL.** Kèm copyright và nội dung OFL cho từng font. Theo OFL FAQ, cắt subset được xem là sửa font; font có Reserved Font Name thì bản sửa không được giữ tên đó. Trong các cặp ở trên không font nào khai báo Reserved Font Name.

### 2.3 Ảnh món ăn

| Nguồn | Thương mại | Ghi công | Hạn chế chính | Commit vào repo public |
| :--- | :--- | :--- | :--- | :--- |
| Unsplash | Được | Không bắt buộc | Không gom ảnh để tạo dịch vụ cạnh tranh; không gồm quyền với thương hiệu, người, tác phẩm trong ảnh; không dùng làm dataset AI; cấm tải bằng script | **Xanh:** license cho phép "distribute" |
| Pexels | Được | Không bắt buộc | Không bán hoặc phân phối ảnh ở dạng "standalone"; cấm tải hàng loạt | **Vàng:** ảnh gốc nằm riêng trong repo có thể bị coi là standalone |
| Pixabay | Được | Không bắt buộc | Cấm phân phối "standalone"; cấm dùng ảnh có logo cho mục đích thương mại | **Vàng:** như Pexels |
| Wikimedia Commons | Tùy từng file | Thường bắt buộc | Có file CC BY-SA; Wikimedia không bảo đảm thông tin license | **Xanh** với CC0/public domain; **vàng** với CC BY; tránh BY-SA |
| Openverse | Tùy từng file | Tùy từng file | Chỉ là công cụ tìm kiếm; "cannot make any claims about the accuracy of license information" | Phải kiểm lại ở trang gốc |
| Website nhà hàng | – | – | Không có quyền sử dụng | **Đỏ:** không dùng |

API, nếu sau này cần:

| API | Key | Giới hạn | Yêu cầu |
| :--- | :--- | :--- | :--- |
| Unsplash | Có | 50 request/giờ (demo), 1.000 (production) | **Bắt buộc hotlink**, ghi công, gọi endpoint download |
| Pexels | Có | 200/giờ, 20.000/tháng | Link nổi bật tới Pexels |
| Pixabay | Có | 100 request/60 giây | Cache 24 giờ, cấm tải hàng loạt |
| Openverse | Không bắt buộc | Con số: UNKNOWN | Đăng ký để có hạn mức cao hơn |

Chưa xác minh các API có đòi thẻ thanh toán không (**UNKNOWN**). **Đề xuất: không dùng API ảnh.** Yêu cầu hotlink của Unsplash trái với chính sách không CDN, còn key trong frontend sẽ bị lộ.

**Cách làm đề xuất**

1. Chọn thủ công khoảng 20–40 ảnh theo **nhóm món** (hải sản, bò, lẩu, tráng miệng), không theo món cụ thể của nhà hàng.
2. Ưu tiên Unsplash và CC0. Tránh ảnh có người, logo hoặc tên quán. Cắt và chỉnh màu thống nhất.
3. Luôn ghi "Ảnh minh họa". Ảnh stock cạnh tên món có thể khiến người dùng tưởng đó là món thật của nhà hàng.
4. Không dùng ảnh để thể hiện thành phần hay mức an toàn dị ứng.
5. Không dùng ảnh Unsplash hay hình unDraw để train hoặc test model AI.

**Ảnh do AI tạo.** Có thể dùng làm phương án phụ nếu chạy model local miễn phí. Phải kiểm license của model, ghi nhãn "Ảnh minh họa do AI tạo" và không mô tả món của nhà hàng thật. Tình trạng bản quyền của ảnh AI: UNKNOWN.

### 2.4 Illustration

| Nguồn | License | Đánh giá |
| :--- | :--- | :--- |
| Open Doodles | CC0 | Xanh |
| unDraw | Miễn phí cho thương mại; cấm phân phối thành bộ và cấm dùng cho AI/ML | Vàng: chỉ dùng vài hình. Phong cách quá phổ biến, dễ trông generic |
| Tự vẽ SVG | Của dự án | Đề xuất chính cho empty state và onboarding |

### 2.5 Tối ưu ảnh

- Xử lý **lúc build**, không resize ảnh lúc chạy. Cách này tránh hẳn lớp lỗi image optimization đã gây RCE ở Next.js và Astro (mục 3.1).
- Xuất AVIF và WebP, kèm JPEG dự phòng, 3–4 kích thước (ví dụ 320, 640, 960, 1280 px) với `srcset`, `sizes`, `width`, `height` và `loading="lazy"`.
- Nếu dùng Vite: `vite-imagetools` 12.0.2 (MIT, cần Vite 8 trở lên, dùng sharp). Trang Releases trên GitHub dừng ở năm 2022, nhưng repo vẫn có commit ngày 2026-12-23.
- Không xử lý ảnh người dùng tải lên trong scope hiện tại. sharp có 3 advisory mức high trong năm 2026, đều từ thư viện con, nên luôn cập nhật.

### 2.6 Sổ ghi nguồn asset

Mỗi asset một dòng trong file như `ASSETS.csv`, thêm **cùng commit** với asset:

`file, loai, nguon_url, tac_gia, license, license_url, ngay_tai, da_chinh_sua, ghi_cong_bat_buoc, ghi_chu`

Nên lưu ngày tải vì điều khoản có thể đổi. Nên có test CI báo lỗi nếu một file trong thư mục asset không có trong sổ, và một trang "Giấy phép" trong app.

## 3. Bảo mật và supply chain

### 3.1 Security advisory

Số lượng lấy từ GitHub Security Advisories của từng repo, công bố từ 2026-01-01. **Nhiều advisory không có nghĩa là kém an toàn hơn:** nó còn phụ thuộc vào quy mô và mức độ công khai.

| Repo | Critical | High | Medium | Low | Phiên bản hiện tại đã vá các lỗi đã đọc? |
| :--- | ---: | ---: | ---: | ---: | :--- |
| vercel/next.js | 5 | 20 | 31 | 3 | Có (16.5.3; bản vá 16.5.2) |
| nuxt/nuxt | 1 | 6 | 21 | 12 | Có (4.7.1; bản vá 4.7.0) |
| withastro/astro | 1 | 3 | 22 | 12 | Có (7.5.3; bản vá 7.4.14) |
| sveltejs/kit | 0 | 6 | 23 | 5 | Có (3.7.0; bản vá 3.4.1) |
| vitejs/vite | 1 | 1 | 8 | 1 | Có (8.4.5) |
| react/react | 1 | 5 | 0 | 0 | Có (19.3.1) |
| TanStack/router | 2 | 0 | 1 | 0 | Có với `react-start` (1.170.3; bản vá XSS 1.168.60) |
| vuejs/core | 0 | 2 | 0 | 0 | Có (3.5.48; bản vá 3.5.46; lỗi còn lại ảnh hưởng đến 3.5.41) |
| storybookjs/storybook | 1 | 2 | 0 | 0 | Có (11.1.0) |

Các điểm chính:

- **Next.js:** 4 trong 5 lỗi critical năm 2026 là RCE không cần đăng nhập (SVG, AVIF, `use cache`, server Windows); lỗi còn lại là RCE ở `next/og`. Phần lớn nằm ở tính năng chạy trên server.
- **React Server Components:** hai lỗi RCE critical là CVE-2025-55182 (2025-12) và CVE-2026-126187 (2026-10). Advisory năm 2026 ghi rõ app không dùng React trên server thì không bị ảnh hưởng.
- **Vite:** CVE-2026-140097 cho phép RCE khi dev server mở ra mạng. Không chạy `--host` trên mạng không tin cậy.
- **Storybook:** website độc hại có thể chèn code vào dev server (CVE-2026-114125). Không duyệt web lạ khi Storybook đang chạy.
- **Vitest:** 3 trong 4 lỗi critical năm 2026 liên quan Browser Mode, lỗi còn lại liên quan UI server. Không mở các server này ra mạng.
- **ECharts:** CVE-2026-45249, XSS qua tooltip của Lines series, đã vá ở 6.1.0. Tên món là dữ liệu không tin cậy nên mọi tooltip HTML phải escape.
- **playwright-mcp:** CVE-2025-9611 (DNS rebinding), đã vá ở 0.0.40. Tài liệu ghi rõ công cụ này "is not a security boundary".
- **chrome-devtools-mcp:** 5 advisory mức low hoặc medium trong năm 2026, bản vá mới nhất là 1.7.0; bản hiện tại là 1.17.0.
- **Không có advisory trong repo:** shadcn-ui/ui, recharts, motion, tailwindcss, base-ui, workbox, vite-plugin-pwa. Điều này không chứng minh là không có lỗi.

**Hệ quả cho việc chọn stack:** frontend tĩnh gọi FastAPI có ít bề mặt tấn công trên server hơn framework có SSR (ESTIMATED). Nếu chọn Next.js, cần quy trình vá lỗi trong vài ngày.

### 3.2 Sự cố supply chain npm

| Thời gian | Sự cố | Liên quan |
| :--- | :--- | :--- |
| 2025-09 | Chalk, Debug và 16 package khác bị chèn mã; sau đó worm Shai-Hulud lây hơn 500 package (CISA) | Dependency gián tiếp rất phổ biến |
| 2025-11 | Đợt Shai-Hulud thứ hai | Hệ sinh thái chung |
| 2026-03 | Axios bị chiếm quyền (Unit 42) | HTTP client phổ biến |
| 2026-04-29 | Mini Shai-Hulud chèn `.claude/settings.json` vào repo nạn nhân (Unit 42) | **Nhắm vào người dùng Claude Code** |
| 2026-05-11 | 84 version độc hại của 42 package `@tanstack/*`, CVE-2026-45321 | Ứng viên frontend trực tiếp |
| 2026-05-19 | 639 version của 323 package trong đợt @antv (Unit 42) | Thư viện chart |
| 2026-08 | ChainDrop: hơn 1.300 version, gồm keyv, flat-cache, file-entry-cache (CSA Singapore) | Dependency gián tiếp của công cụ dev |

Ở vụ TanStack, mã độc được phát hành qua trusted publisher hợp lệ. Vì vậy **provenance hợp lệ không đủ** để coi một package là an toàn.

### 3.3 Chính sách đề xuất

| Hạng mục | Đề xuất |
| :--- | :--- |
| Package manager | pnpm. Mặc định hiện nay: chờ 1 ngày (`minimumReleaseAge: 1440`), chặn dependency gián tiếp từ git hoặc tarball, báo lỗi khi có build script chưa duyệt |
| Thời gian chờ | Tăng lên 7 ngày (`10080`); bản vá bảo mật khẩn cấp được duyệt riêng |
| Trust | Đặt `trustPolicy: no-downgrade` |
| Install script | Chỉ cho phép package cần thiết trong `allowBuilds` |
| Nếu dùng npm | npm 12 tắt install script, git dependency và URL dependency theo mặc định. Đặt thêm `min-release-age` vì theo tài liệu npm 11 mặc định là `null` |
| Lockfile | Commit; CI dùng `--frozen-lockfile` hoặc `npm ci` |
| Pinning | Ghim version chính xác cho dependency trực tiếp; ghim GitHub Actions theo commit SHA |
| MCP, CLI | Ghim version, không dùng `@latest` |
| File `.claude/` | Mọi thay đổi trong `.claude/`, hooks, workflow phải được đọc kỹ khi review |
| Số lượng | Mỗi dependency mới cần lý do; ưu tiên ít dependency |

**shadcn và registry bên thứ ba.** Tài liệu nói CLI không chạy code từ registry và có `--dry-run`, `--diff`, `--view`. Tuy vậy, code được chép vào repo rồi sẽ chạy trong app, và item có thể kéo theo dependency từ registry khác hoặc ghi đè file. Chỉ dùng registry chính thức; với registry khác, phải xem code và license từng item trước.

**Không CDN.** Font, icon, ảnh và script đều tự host. CSP khởi điểm cho app tĩnh:

`default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'`

- Thư viện animation và chart có thể cần inline style; phải thử trước khi nới `style-src`. Chưa thử trên code thật.
- Không cho phép `data:` trong `script-src` (khuyến cáo của Vite).
- Next.js: CSP dùng nonce buộc mọi trang render động; cách thay bằng SRI vẫn là experimental.
- `frame-ancestors` cần được gửi qua HTTP header, nên hosting phải cho đặt header.
- Nếu sau này dùng AI trong trình duyệt: phải thêm `'wasm-unsafe-eval'` vào `script-src`, và tự host model để giữ `connect-src 'self'` (xem [02](02_FRONTEND_FRAMEWORK_COMPARISON.md), mục 9).

### 3.4 Telemetry

| Công cụ | Mặc định | Cách tắt theo tài liệu |
| :--- | :--- | :--- |
| Next.js | Bật | `NEXT_TELEMETRY_DISABLED=1` hoặc `next telemetry disable` |
| Nuxt | Hỏi ở lần đầu | `telemetry: false`, `NUXT_TELEMETRY_DISABLED=1` hoặc `DO_NOT_TRACK` |
| Astro | Bật | `ASTRO_TELEMETRY_DISABLED=1` hoặc `astro telemetry disable` |
| Storybook | Bật | `STORYBOOK_DISABLE_TELEMETRY=true`. Chỉ đặt `disableTelemetry` trong config thì vẫn gửi sự kiện `boot` |
| chrome-devtools-mcp | **Bật** | `--no-usage-statistics`; thêm `--no-performance-crux` để không gửi URL của trace tới CrUX API |
| Vite | Không tìm thấy | Tìm từ "telemetry" trong repo: 0 kết quả |
| SvelteKit | Không thấy telemetry gửi về nhà phát triển | Code "telemetry" đã xem là tích hợp OpenTelemetry cho app; mới xem một phần |
| playwright-mcp | Không thấy đề cập trong README | UNKNOWN |

## 4. Tổng hợp đỏ, vàng, xanh

**Xanh về license** (không phải khuyến nghị dùng)

- Các repo ở mục 1.1, **trừ** những repo nằm ở Vàng hoặc Đỏ dưới đây, `impeccable`, `ui-ux-pro-max`, `taste-skill` (audit mã nguồn chưa đầy đủ, xem [01](01_DESIGN_SKILLS_AUDIT.md), mục 2) và Vaul (ngừng bảo trì).
- Lucide, Astro, `frontend-design` trong anthropics/skills.
- Các font OFL có subset tiếng Việt, tự host.
- Ảnh Unsplash và CC0 chọn thủ công; Open Doodles; SVG tự vẽ.

**Vàng – có điều kiện**

- axe-core: chỉ dùng khi dev và test.
- sharp: chỉ dùng lúc build, cập nhật thường xuyên.
- Next.js: license tốt, nhưng cần kỷ luật vá lỗi.
- TanStack: đã xử lý sự cố, nhưng phải ghim version và có thời gian chờ.
- vercel-labs/agent-skills: chỉ tham khảo vì thiếu file LICENSE.
- Pexels, Pixabay, Wikimedia CC BY, unDraw, ảnh AI.
- chrome-devtools-mcp: phải tắt thống kê sử dụng.
- Registry shadcn bên thứ ba.

**Đỏ – không dùng**

| Không dùng | Lý do |
| :--- | :--- |
| GSAP | Không phải open source, có điều khoản hạn chế; đã có lựa chọn MIT |
| React Bits | Commons Clause cấm phân phối lại component, không hợp với repo public |
| Nội dung repo `anthropics/claude-code` | All rights reserved |
| `doc-coauthoring` của anthropics/skills | Không có license |
| Ảnh từ website, app hay mạng xã hội của nhà hàng | Không có quyền sử dụng |
| Ảnh CC BY-SA, NC, ND | Ràng buộc license hoặc cấm thương mại, cấm chỉnh sửa |
| Google Fonts CDN và CDN script | Lộ IP người dùng, nới CSP, thêm điểm phụ thuộc |
| API ảnh Unsplash | Bắt buộc hotlink, cần key |
| DM Sans, Figtree, Outfit, Sora, Instrument Sans/Serif | Thiếu subset tiếng Việt trên Google Fonts |
| uber/react-vis | License ổn, nhưng release cuối từ 2019 |

## 5. Giới hạn và chưa kiểm chứng

- Không cài, không chạy và không benchmark công cụ nào. Chưa đo dung lượng font, icon hay ảnh.
- Chỉ kiểm license ở cấp repo, **chưa quét dependency gián tiếp**. Cần quét license và lỗ hổng khi đã có lockfile.
- Chưa xem thử dấu tiếng Việt và số đều cột trên file font phát hành.
- **Không truy cập được (HTTP 429):** trang API docs và điều khoản đầy đủ của Pixabay. Giới hạn API lấy từ kết quả tìm kiếm trích tài liệu chính thức.
- Không đọc được nội dung trang privacy của Google Fonts và con số giới hạn của Openverse.
- Một số trích dẫn điều khoản đi qua công cụ tóm tắt trang web. Cần đọc lại bản gốc trước khi phát hành thương mại.
- Audit code của ui-ux-pro-max và impeccable thuộc tài liệu 01, trạng thái **PARTIAL**; script của taste-skill chưa đọc. Ở đây chỉ kiểm license.
- Số liệu sự cố của Unit 42 là của hãng bảo mật; các nguồn có thể đếm khác nhau.

## 6. Nguồn

Truy cập ngày 2026-12-24. License, advisory và danh sách icon đọc qua GitHub API từ chính các repo đã nêu.

- License: [GSAP](https://gsap.com/community/standard-license/), [React Bits](https://github.com/DavidHDev/react-bits/blob/main/LICENSE.md), [Lucide](https://github.com/lucide-icons/lucide/blob/main/LICENSE), [anthropics/skills](https://github.com/anthropics/skills), [sharp-libvips](https://github.com/lovell/sharp-libvips/blob/main/THIRD-PARTY-NOTICES.md)
- Font: [google/fonts](https://github.com/google/fonts), [Fontsource API](https://api.fontsource.org/v1/fonts/be-vietnam-pro), [OFL FAQ](https://openfontlicense.org/ofl-faq/), [Inter](https://rsms.me/inter/)
- Ảnh: [Unsplash License](https://unsplash.com/license), [Unsplash Terms](https://unsplash.com/terms), [Unsplash API](https://unsplash.com/documentation), [Pexels License](https://www.pexels.com/license/), [Pexels Terms](https://www.pexels.com/terms-of-service/), [Pexels API](https://www.pexels.com/api/documentation/), [Pixabay](https://pixabay.com/service/license-summary/), [Wikimedia Commons](https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia), [Openverse](https://docs.openverse.org/api/reference/made_with_ov.html)
- Illustration: [unDraw](https://undraw.co/license), [Open Doodles](https://www.opendoodles.com/about)
- Advisory: [React CVE-2026-126187](https://github.com/advisories/GHSA-xqc2-xf4c-x3h3), [Vite CVE-2026-140097](https://github.com/advisories/GHSA-p4f5-76q4-ffq7), [ECharts CVE-2026-45249](https://github.com/advisories/GHSA-fgmj-fm8m-jvvx), [Storybook CVE-2026-114125](https://github.com/advisories/GHSA-f2ph-cmg5-wxc8), [TanStack CVE-2026-45321](https://github.com/advisories/GHSA-g7cv-rxg3-hmpx)
- Supply chain: [CISA](https://www.cisa.gov/news-events/alerts/2025/09/23/widespread-supply-chain-compromise-impacting-npm-ecosystem), [Unit 42](https://unit42.paloaltonetworks.com/monitoring-npm-supply-chain-attacks/), [CSA Singapore](https://csa.gov.sg/alerts-and-advisories/advisories/ad-2026-009), [pnpm](https://pnpm.io/supply-chain-security), [npm 12](https://github.blog/changelog/2026-06-09-upcoming-breaking-changes-for-npm-v12/), [npm config](https://docs.npmjs.com/cli/v11/using-npm/config)
- shadcn, CSP: [registry](https://ui.shadcn.com/docs/registry/namespace), [CLI](https://ui.shadcn.com/docs/cli), [Next.js CSP](https://nextjs.org/docs/app/guides/content-security-policy), [Vite](https://vite.dev/guide/features.html)
- Telemetry: [Next.js](https://nextjs.org/telemetry), [Nuxt](https://github.com/nuxt/telemetry), [Astro](https://astro.build/telemetry/), [Storybook](https://storybook.js.org/docs/configure/telemetry), [chrome-devtools-mcp](https://github.com/ChromeDevTools/chrome-devtools-mcp)
