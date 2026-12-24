# 08 – Ba technology stack và đề xuất

Ngày 2026-12-24. **Đề xuất của AI. PO chưa duyệt stack nào.** Riêng cách làm design system đã chốt ở D-40 và áp dụng cho mọi stack. P-08, P-09, P-28 và P-29 vẫn mở. Chưa cài hay chạy thư viện nào, nên không có số đo hiệu năng.

## 1. Kết luận

**Đề xuất duy nhất: Stack B, Balanced Premium.**

React, Vite và TypeScript, build ra file tĩnh do FastAPI phục vụ. Component là shadcn/ui trên Base UI. Chỉ một biểu đồ dùng thư viện, là Recharts. Animation dùng CSS trước, Motion khi cần.

- Đủ cho mọi hạng mục của định hướng Premium (D-38) mà không cần server Node.
- Chi phí 0 đồng cho code. Hosting công khai còn điều kiện phải làm rõ, xem mục 5.
- Bắt đầu được bằng phần lõi của Stack A rồi thêm dần, không phải viết lại.

## 2. Phần chung của cả ba stack

| Lớp | Lựa chọn | Vì sao |
| :--- | :--- | :--- |
| Framework | React 19, Vite 8, TypeScript | [02](02_FRONTEND_FRAMEWORK_COMPARISON.md) |
| Styling | Tailwind CSS 4, token bằng CSS variables | [03](03_UI_COMPONENTS_AND_ANIMATION.md), phần 3 |
| Component | shadcn/ui, base Base UI, chỉ registry chính thức | [03](03_UI_COMPONENTS_AND_ANIMATION.md), mục 1.1 |
| Form và validation | Server (Pydantic) là nơi kiểm tra cuối cùng; CSV gửi lên server để đọc. Form dài dùng React Hook Form (MIT, v7.94.0), form ngắn dùng form gốc | Một bộ quy tắc duy nhất. Thư viện này mới kiểm license và trạng thái repo |
| Icon | Lucide, tự vẽ vài icon món còn thiếu | [06](06_SECURITY_LICENSE_AUDIT.md), mục 2.1 |
| Kết nối FastAPI | FastAPI phục vụ `dist` bằng `app.frontend()`; TypeScript client sinh từ OpenAPI | [02](02_FRONTEND_FRAMEWORK_COMPARISON.md), mục 4 |
| Test | **Định hướng đã chốt** (D-40): Playwright và axe-core, chưa cài. AI đề xuất nối hai công cụ bằng `@axe-core/playwright` | [05](05_MOBILE_ACCESSIBILITY_PWA.md), mục 3 |
| Design system | **Đã chốt** (D-40): `frontend-design`, `DESIGN.md` riêng, custom subagent review UI/UX. Chưa tạo hay thêm gì vào repo | [01](01_DESIGN_SKILLS_AUDIT.md), mục 4.3 |
| Package | pnpm, lockfile, ghim version, chờ 7 ngày, chặn install script | [06](06_SECURITY_LICENSE_AUDIT.md), mục 3.3 |

Ba stack dùng chung nền vì React và Vite dẫn đầu cả khi ưu tiên ít dependency. **Vue + Vite là phương án thay thế thật sự**: 81 so với 84 điểm, nằm trong sai số của cách chấm.

## 3. Ba stack

| Hạng mục | A. Lean | B. Balanced Premium | C. Maximum Premium |
| :--- | :--- | :--- | :--- |
| Router, server state | React Router declarative, `fetch` | TanStack Router, TanStack Query | Như B |
| Animation | Chỉ CSS | CSS, thêm Motion (33 kB, tải cùng màn hình kết quả) | Như B, thêm View Transitions và NumberFlow |
| Charts | SVG tự viết với `d3-scale`, `d3-shape` | HTML/CSS cho thanh khoảng; Recharts cho đường cong, tải lười | visx cho biểu đồ thiết kế riêng, **thay** Recharts |
| Typography | Một font: Hanken Grotesk | Theo concept được chọn, tối đa hai font | Như B, thêm optical size và chữ lớn theo concept |
| Hình ảnh | Icon và SVG | 20–40 ảnh tự host, tối ưu lúc build | Bộ ảnh chỉnh màu thống nhất, illustration tự vẽ |
| Test thêm | – | Lighthouse CI | Lighthouse CI, Storybook, visual regression |
| PWA | Manifest và icon | `vite-plugin-pwa`, chỉ cache app shell | Như B, thêm trang offline và hướng dẫn cài |
| Landing page | Trong app | Trong app, prerender khi cần | Site Astro riêng |

**Không ghép trùng chức năng:** mỗi stack có đúng một thư viện chart, một bộ icon, một bộ component. Motion chỉ lo phần CSS khó làm: đổi vị trí danh sách và exit animation.

**Không dùng ở cả ba:** GSAP, React Bits, Animate UI, Aceternity UI, Vaul (license hoặc bảo trì); Next.js (không cần SSR). PO đã quyết định không cài `impeccable` và `ui-ux-pro-max`, chỉ dùng làm nguồn tham khảo (D-40).

## 4. Đánh giá

| Khía cạnh | A. Lean | B. Balanced Premium | C. Maximum Premium |
| :--- | :--- | :--- | :--- |
| Effort: số gói việc | 10 | 14 | 19 |
| Complexity | Thấp | Trung bình | Cao |
| Rủi ro hiệu năng | Thấp | Recharts khoảng 109 KB gzip, phải tải lười | Ảnh, font, nhiều lớp hiệu ứng |
| Bảo trì | Ít dependency; tự bảo trì chart | Vừa phải, có tài liệu tốt | Hai site, Storybook, ảnh chuẩn để so |
| Rủi ro kỹ thuật | Tự lo accessibility của chart | TanStack từng dính mã độc; CSP với inline style | Như B, thêm tương thích nhiều công cụ |
| Một người với Claude Code | Rất khả thi | Khả thi | Khả thi nhưng dễ dàn trải |
| Mở rộng thương mại | Phải bổ sung nhiều | Tốt | Tốt, tốn công giữ |

**Cách đếm gói việc (ESTIMATED).** A có 10: nền dự án và token, API client, nhập menu, sửa món, hồ sơ và slider sức ăn, kết quả, độ nhạy giá, so hạng vé, câu hỏi cho nhà hàng, test. B thêm 4: animation, PWA, ảnh, budget hiệu năng. C thêm 5: chart riêng, Storybook, visual regression, landing riêng, illustration.

Các gói không bằng nhau, nên đây là thước đo tương đối. **Chưa đổi ra giờ**, vì dự án chưa có dữ liệu giờ làm thực tế. Nên làm một màn hình trọn vẹn, đo, rồi ước lượng lại cho P-30.

### Chấm điểm

`?` là chưa kiểm chứng, tối đa 60% số điểm của cột.

| Stack | Fit 20 | Core 15 | Claude 15 | Cost, license 15 | Maint 10 | Perf 10 | A11y 5 | Integ 5 | Eco 5 | **Tổng** |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A. Lean | 15 | 11 | 9? | 15 | 9 | 6? | 3? | 5 | 4 | **77** |
| **B. Balanced Premium** | 19 | 14 | 9? | 15 | 8 | 6? | 3? | 4 | 5 | **83** |
| C. Maximum Premium | 18 | 15 | 9? | 15 | 5 | 5? | 3? | 2 | 4 | **76** |

- **A** trừ ở product fit và chất lượng: thiếu PWA đầy đủ, ảnh và animation mà D-38 nêu.
- **B** phủ đủ D-38 với số dependency vừa phải.
- **C** có chất lượng cao nhất nhưng tăng mạnh việc bảo trì; phần thêm chủ yếu là hình thức.

## 5. Deployment và AI local

Áp dụng cho cả ba stack. Chi tiết và nguồn ở [02](02_FRONTEND_FRAMEWORK_COMPARISON.md), mục 8 và 9.

| Chế độ | Cách chạy | AI | Ứng viên |
| :--- | :--- | :--- | :--- |
| **Local đầy đủ** | FastAPI phục vụ frontend và gọi model trên cùng máy | Có | Máy của người dùng |
| **Công khai** | Frontend tĩnh, backend miễn phí | Không có AI phía server. Bộ luật và sửa tay luôn có; AI trong trình duyệt là tùy chọn **chờ benchmark** | Frontend: Cloudflare Workers static assets. Backend: Render Free (chỉ demo) hoặc FastAPI Cloud |

- Một codebase, hai chế độ. API cho biết AI có sẵn hay không để giao diện hiện đúng.
- Host miễn phí đã khảo sát có khoảng 512 MB RAM, không chạy được model 3–5 GB.
- Bản công khai không được gọi là "AI-powered" khi không có model nào thật sự chạy (D-14).
- AI trong trình duyệt: ứng viên đo đầu tiên là `multilingual-e5-small` (MIT, 118 MB). Chưa có kết quả đo; iPhone là rủi ro lớn nhất. Chi tiết ở [02](02_FRONTEND_FRAMEWORK_COMPARISON.md), mục 9, phần C. Không thuộc stack nào cho tới khi có benchmark.
- **Chưa có backend công khai nào đáp ứng đủ D-39.** Render ghi không dùng cho production, và tính tiền phần vượt băng thông nếu tài khoản có phương thức thanh toán. Điều khoản FastAPI Cloud chỉ cho "internal use" và không cho dùng vì lợi ích của bên thứ ba. Hiện chỉ chế độ local đạt mọi hard constraint. Đây là rủi ro mở của P-29.
- Cài PWA trên điện thoại cần HTTPS, và không tự đưa backend hay model của backend lên điện thoại.

## 6. Cần thử trước khi chốt P-28

Đề xuất một spike nhỏ, chỉ làm khi PO cho phép:

1. Màn hình kết quả có slider sức ăn, mặt cân hoặc đường cong, dữ liệu giả.
2. Đo JavaScript tải lần đầu so với budget 170 KB, và độ mượt khi kéo trên điện thoại thật.
3. Thử CSP với Base UI, Motion và Recharts.
4. Thử slider bằng bàn phím, VoiceOver và TalkBack; thử `touch-none` mặc định của shadcn so với `pan-y` khi cuộn trang.
5. Xem dấu tiếng Việt và số đều cột của font.

**Đổi đề xuất khi:** PO quen Vue hơn (chọn Vue + Vite, đổi chart); bundle vượt budget dù đã tải lười (dùng SVG của Stack A, hoặc khảo sát Preact); không chấp nhận rủi ro TanStack (dùng React Router).

## 7. Giới hạn và chưa kiểm chứng

- Performance, accessibility và mức hợp với Claude Code của **toàn bộ** stack chưa được thử.
- Số 109 KB của Recharts do dự án Unovis công bố, đo trên bản 3.10.1.
- Điểm số có phần chủ quan. Chênh lệch dưới 5 điểm không đủ để kết luận hơn kém. B hơn A 6 điểm, chỉ vừa vượt ngưỡng này. Cách đi an toàn là bắt đầu từ lõi của A và chỉ thêm phần của B khi spike đạt.
- Chưa kiểm license của dependency gián tiếp. Phải chạy kiểm tra license khi có lockfile.
