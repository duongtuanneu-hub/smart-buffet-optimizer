# 03 – UI component, animation và design token

Ngày 2026-12-24. Đây là **đề xuất của AI, chưa phải quyết định của PO**. Framework còn chờ P-28 trong [DECISIONS.md](../../DECISIONS.md); phạm vi tính năng xem [planning/12](../planning/12_PRODUCT_SCOPE.md).

**Kết luận**

- **Component:** nếu chọn React, dùng **shadcn/ui với base là Base UI**. Bộ này có gần đủ những gì sản phẩm cần, license MIT, code nằm trong repo của mình.
- **Animation:** dùng **CSS thuần trước**, thêm **Motion** (gói MIT miễn phí) cho gesture và layout. Không thêm thư viện animation thứ ba.
- **Token:** CSS variables, Tailwind v4 `@theme`, màu OKLCH. Chưa cần Style Dictionary.
- **Loại:** React Bits, Animate UI và Aceternity UI vì license không hợp với repo public; Vaul vì tác giả đã ngừng bảo trì.
- **Rủi ro lớn nhất** của shadcn là registry bên thứ ba: một lệnh `add` có thể ghi file cấu hình, hoặc cả file hướng dẫn cho AI agent, vào project.
- Nếu chọn Vue hoặc Svelte thì vẫn có bộ tương đương. Component không phải lý do đủ mạnh để ép chọn React.

Nhãn: **VERIFIED** là đã đọc nguồn gốc ngày 2026-12-24. **ESTIMATED** là suy luận. **UNKNOWN** là chưa có số liệu. Không có benchmark nào được chạy.

---

# Phần 1 – UI component

## 1.1 shadcn/ui

Mọi dòng trong bảng đều VERIFIED từ docs hoặc source trong repo `shadcn-ui/ui` [S1].

| Chủ đề | Thực tế |
| :--- | :--- |
| Mô hình | CLI chép source component vào project. Mình sở hữu và sửa trực tiếp |
| Base | **Base UI là mặc định từ 2026-07**. Radix vẫn được hỗ trợ. React Aria thành base chính thức từ 2026-07. Skill của shadcn còn nhắc base `ui-sdk`, nhưng trang docs chính chưa có tài liệu cho base này |
| Tailwind | Project mới dùng Tailwind v4 và React 19, màu OKLCH |
| Theming | Token theo cặp nền và chữ (`primary` / `primary-foreground`). Dark mode ghi đè cùng token trong `.dark` |
| Dependency | Vẫn cần npm: `@base-ui/react`, `cn` (từ 2026-09, thay `clsx` và `tailwind-merge`), `shadcn/tailwind.css`. Lệnh `eject` bỏ được gói `shadcn` nhưng không đảo ngược được |
| MCP | `shadcn mcp init --client claude`: AI tìm, xem và cài component từ registry |
| Skill | Có skill chính thức cho Claude Code, và skill chuyển từ Radix sang Base UI |

**Cập nhật sau khi đã chép code:**

- Logic tương tác và accessibility nằm trong `@base-ui/react`, nên nâng version npm là nhận được bản sửa.
- Phần giao diện đã chép **không tự cập nhật**. Dùng `add <tên> --diff` hoặc `--dry-run` để xem khác biệt rồi gộp tay. Cờ `--overwrite` sẽ xoá phần mình đã sửa.
- Để dễ gộp: giữ file trong `components/ui/` gần bản gốc, đặt phần riêng của sản phẩm ở component bọc ngoài.

**Rủi ro supply chain:**

- CLI kiểm tra schema và không chạy code trong registry item. Tuy vậy item vẫn khai báo được npm dependency và chọn nơi ghi file. Docs có ví dụ ghi `~/AGENTS.md` và `~/.env`, trong đó `~` là gốc project.
- Vì thế một registry xấu có thể cài gói độc hại, sửa file cấu hình build, hoặc cài chỉ dẫn cho Claude Code. Một bài viết đã mô tả cách tấn công qua `vite.config.ts` [S2]. Kết quả tìm kiếm **không** cho thấy registry chính thức từng bị xâm nhập.
- shadcn ghi rõ registry cộng đồng do bên thứ ba duy trì và người dùng phải tự review.
- Skill chính thức chạy `npx shadcn@latest info` khi được nạp và cho phép sẵn `npx shadcn@latest *`, tức là chạy version không ghim.

Đề xuất kiểm soát: chỉ dùng registry chính thức; ghim version CLI; chạy `--dry-run` trước; review diff và lockfile như code thường; không dùng `--overwrite`; chưa bật MCP hay skill khi PO chưa duyệt.

## 1.2 Đối chiếu nhu cầu với component

Cột shadcn tính theo base Base UI, VERIFIED.

| Nhu cầu | shadcn + Base UI | Ghi chú |
| :--- | :--- | :--- |
| Slider sức ăn | Có | Xem 1.3 |
| Bottom sheet | Có, Drawer của Base UI | Vuốt để đóng, snap point, xử lý bàn phím ảo |
| Tìm món | Có, Combobox | Chọn nhiều, chip, tìm bất đồng bộ. Xem lưu ý tiếng Việt |
| Command palette | Có, dùng `cmdk` | Release gần nhất 2025-03. Ít giá trị trên mobile, nên bỏ khỏi MVP |
| Bảng món | Hướng dẫn, không phải component | Tự ghép với TanStack Table (MIT). Trên mobile nên dùng danh sách thẻ |
| Chip, chọn chế độ | Có, Toggle Group | Hợp với Max Value / Balanced / Personalized |
| Upload CSV | Có ví dụ và `Attachment` để hiển thị file | Không thấy primitive kéo thả. `<input type="file">` là đủ cho CSV |
| Toast | Có, Toast của Base UI (2026-07) | Vuốt để đóng, phím F6, trạng thái promise. Base Radix và Aria dùng Sonner |

**Lưu ý tìm món tiếng Việt:**

- Bộ lọc của Base UI dùng `Intl.Collator` với `sensitivity: 'base'` (VERIFIED), nên gõ "pho" nhiều khả năng khớp "phở" (ESTIMATED).
- "đ" và "d" nhiều khả năng vẫn bị coi là hai chữ khác nhau (ESTIMATED).
- Hàm chấm điểm của `cmdk` không có bước bỏ dấu (VERIFIED trong `command-score.ts`).
- Nên tự viết hàm chuẩn hoá: NFC, bỏ dấu, đổi "đ" thành "d", rồi test với dữ liệu thật.

## 1.3 Slider sức ăn: touch và bàn phím

| Thư viện | Cách làm | Bàn phím | Touch |
| :--- | :--- | :--- | :--- |
| Base UI | `<input type="range">` ẩn trong mỗi thumb | Mũi tên, Page Up/Down, Shift + mũi tên theo `largeStep` | Có xử lý touch riêng; shadcn đặt sẵn `touch-none` |
| Radix | ARIA slider tự dựng | Mũi tên, Page, Home, End | `touch-action: none` |
| React Aria | Có `onChange` khi kéo và `onChangeEnd` khi thả | Chưa đọc source | Chưa đọc source |
| Mantine | Component tự dựng | Mũi tên, Home, End | Chưa kiểm chứng |

Slider mặc định của shadcn **chưa đủ dùng ngay** (VERIFIED trong `slider.tsx`): props chỉ truyền vào Root, còn thumb không nhận `aria-label` hay `getAriaValueText`. Cần sửa hoặc bọc lại:

1. Thêm nhãn "Sức ăn" và `aria-valuetext` có nghĩa, ví dụ "450 gram, mức vừa" (các mức 300, 450, 650 g và khoảng 200–900 g là bản nháp, chờ PO duyệt).
2. Vùng chạm của thumb nên khoảng 44 px, dù phần nhìn thấy nhỏ hơn.
3. Thêm nút − / + hoặc ô nhập số. WCAG 2.5.7 yêu cầu có cách không cần kéo; chạm lên track đáp ứng được, còn ô nhập giúp chỉnh chính xác [S3].
4. Cập nhật số ngay khi kéo, chỉ gọi API khi thả tay hoặc sau debounce.
5. Nếu đặt slider trong Drawer, gắn `data-base-ui-swipe-ignore` để kéo slider không làm đóng sheet.

## 1.4 Các thư viện khác

| Thư viện | License code | Bảo trì | Nhận xét |
| :--- | :--- | :--- | :--- |
| Base UI | MIT | v1.10.0, 2026-12-18 | Headless, đủ slider, drawer, combobox, toast |
| React Aria Components | Apache-2.0 | 1.23.0, 2026-12-02 | Có Sheet vuốt đóng, DropZone, FileTrigger. Lựa chọn thay thế tốt nhất |
| Radix UI | MIT | Có commit ngày 2026-12-24 | Ổn định. Trong shadcn, drawer của base này vẫn phụ thuộc Vaul |
| Mantine | MIT | 9.9.1, 2026-12-10 | Trọn bộ, có gói dropzone. Hệ style riêng, không theo Tailwind |
| HeroUI v3 | Apache-2.0 | v3.2.9, 2026-12-08 | Xây trên React Aria và Tailwind v4, có MCP và skill. Là package npm, khó sửa sâu hơn code tự sở hữu |
| DaisyUI | MIT | v5.8.3, 2026-11-26 | Class CSS dùng với mọi framework. Hành vi phức tạp phải tự viết |
| Ark UI | MIT | 2026-12-10 | Headless đa framework, đáng xem nếu không chọn React |
| Park UI | MIT | Push 2026-12-15 | Dùng Panda CSS, lệch hướng Tailwind |
| coss ui (Origin UI cũ) | MIT | Push 2026-12-04 | Repo đã thành `cosscom/ui`, design system của Cal.com |
| Tremor | Apache-2.0 | Commit cuối 2025-10-10 | Hơn 14 tháng không có commit. Không chọn |
| Vaul | MIT | v1.1.2, 2024-12-14 | README ghi **"This repo is unmaintained"**. Không chọn |

## 1.5 Miễn phí, trả phí và license

| Bộ | Miễn phí | Trả phí (chỉ để biết, không mua) |
| :--- | :--- | :--- |
| Magic UI | Component trong repo, MIT | Pro 199 USD: section, template; cấm bán lại code |
| React Bits | Component trong repo, MIT + Commons Clause | Pro từ 129 USD |
| Aceternity UI | Hơn 100 component; trang giá ghi được dùng thương mại | All-Access từ 169 USD: block, template |
| Motion | Thư viện, MIT | Motion+ 399 USD, gồm `AnimateNumber`, `splitText` |
| HeroUI | Thư viện, Apache-2.0 | Có bản Pro hay không và giá: UNKNOWN, trang trả lỗi 404 |

**License không chuẩn, đã đọc nguyên văn hoặc trang điều khoản** (diễn giải của AI, không phải tư vấn pháp lý):

| Bộ | Điều khoản chính | App thương mại | Repo public |
| :--- | :--- | :--- | :--- |
| React Bits | Được dùng và phân phối "as part of an application, website, or product". Cấm bán, sublicense, phân phối lại component, kể cả bản port | Được | **Không rõ ràng.** Người khác chép được component từ repo. Cũng không thể cấp lại phần đó theo MIT |
| Animate UI | MIT + Commons Clause, cấm phân phối lại component ở dạng gốc | Được | Rủi ro tương tự |
| Aceternity UI | Trang licence cấm phân phối lại source "regardless of modifications". Trang terms cấm phân phối lại nội dung và có câu giới hạn ở "personal use". Không có điều khoản riêng cho component miễn phí | Được | **Không nên commit** |

Cả ba bộ đều không phải open source đúng nghĩa. Repo này public lâu dài và chưa chọn license, nên cách an toàn là không chép code từ ba bộ đó. Có thể xem để lấy ý tưởng rồi tự viết.

## 1.6 Chấm điểm component

Điểm tối đa ghi ở tiêu đề. Dấu "?" là chưa kiểm chứng, tối đa 60% số điểm.

| Bộ | Fit 20 | Core 15 | Claude 15 | Cost 15 | Maint 10 | Perf 10 | A11y 5 | Integ 5 | Eco 5 | **Tổng** |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **shadcn/ui + Base UI** | 19 | 14 | 9? | 15 | 9 | 6? | 4 | 4 | 5 | **85** |
| React Aria Components | 15 | 14 | 9? | 15 | 9 | 6? | 5 | 3 | 5 | 81 |
| Mantine | 16 | 13 | 9? | 15 | 9 | 6? | 4 | 4 | 5 | 81 |
| Base UI dùng trực tiếp | 15 | 14 | 9? | 15 | 9 | 6? | 5 | 3 | 4 | 80 |
| HeroUI v3 | 15 | 13 | 9? | 14 | 8 | 6? | 4 | 4 | 4 | 77 |
| Radix UI | 13 | 11 | 9? | 15 | 8 | 6? | 4 | 3 | 5 | 74 |
| DaisyUI | 11 | 8 | 9? | 15 | 9 | 6? | 2? | 4 | 5 | 69 |
| coss ui | 12? | 9? | 9? | 15 | 7 | 6? | 3? | 4 | 3 | 68 |
| Ark UI | 12? | 9? | 8? | 15 | 8 | 6? | 3? | 3 | 3 | 67 |
| Motion Primitives | 8 | 8 | 8? | 15 | 5 | 5? | 2? | 4 | 3 | 58 |
| Magic UI | 6 | 7 | 9? | 13 | 7 | 3? | 2? | 4 | 4 | 55 |

- Cột Claude giới hạn ở 9 cho mọi bộ vì chưa bộ nào được chạy thử. shadcn và HeroUI có MCP và skill chính thức (VERIFIED); lợi thế này chưa tính vào điểm.
- shadcn dẫn đầu nhờ đủ component, có MCP và skill chính thức, và cho sửa code tự do.
- React Aria nhỉnh hơn Base UI khi dùng trực tiếp. Nhưng base Aria của shadcn vẫn lấy Drawer từ Base UI và toast từ Sonner, nên chọn base Base UI sẽ ít dependency chồng nhau hơn.
- Magic UI và Motion Primitives (tự ghi là beta) chủ yếu là hiệu ứng, không giải quyết nhu cầu cốt lõi.
- **Không chấm điểm vì đã loại:** React Bits, Animate UI, Aceternity UI (license); Vaul, Tremor (bảo trì); Park UI (Panda CSS).

## 1.7 Nếu chọn Vue hoặc Svelte

| Framework | Bộ tương đương | Tình trạng (VERIFIED) |
| :--- | :--- | :--- |
| Vue | shadcn-vue + Reka UI, đều MIT | v2.9.0 và v2.12.0. Đủ trang slider, drawer, combobox, command, data table, toast. Drawer dùng thẳng Reka UI, không qua Vaul |
| Vue / Nuxt | Nuxt UI, MIT | v4.13.3. Có sẵn Slider, Drawer, **FileUpload**, CommandPalette, Table, Toast. Chạy được với Vue + Vite. `package.json` có `vaul-vue` |
| Svelte | shadcn-svelte + Bits UI, đều MIT | 1.8.2 và 2.24.3. Bản port của cộng đồng, đủ slider, combobox, data table. Drawer dựa trên `vaul-svelte` |

Vue gần như ngang React về độ phủ, và Nuxt UI còn có sẵn upload. Svelte phụ thuộc bản port của Vaul cho drawer. React có lợi thế về skill, MCP chính thức và ba base để chọn.

---

# Phần 2 – Animation

## 2.1 CSS thuần

Version trình duyệt đầu tiên hỗ trợ, VERIFIED từ MDN browser-compat-data [S4]. Dữ liệu ghi iOS Safari theo Safari desktop.

| Tính năng | Chrome | Safari / iOS | Firefox | Dùng thế nào |
| :--- | ---: | ---: | ---: | :--- |
| `linear()` easing | 113 | 17.2 | 112 | Dùng được, tạo cảm giác spring |
| `@starting-style` | 117 | 17.5 | 129 | Dùng cho hiệu ứng xuất hiện. Máy cũ chỉ mất hiệu ứng |
| View Transitions, cùng trang | 111 | 18 | 144 | Progressive enhancement |
| `@view-transition`, giữa các trang | 126 | 18.2 | 162 | Progressive enhancement |
| `animation-timeline` (theo scroll) | 115 | 26 | 159 | Chỉ để trang trí, app này gần như không cần |
| `interpolate-size` | 129 | Chỉ bản preview | Không | Chưa dùng làm nền tảng |

Firefox ghi `transition-behavior` là hỗ trợ một phần, chưa chuyển tiếp được `display`. Hiệu ứng đóng popup bằng CSS nên để thư viện component lo.

## 2.2 Thư viện

| Thư viện | License | Kích thước theo trang chính thức | Reduced motion |
| :--- | :--- | :--- | :--- |
| Motion 15.0.3 | MIT | `motion` khoảng 33 kB; `m` + `LazyMotion` khoảng 5 kB, cộng `domAnimation` 24 kB hoặc `domMax` 38 kB; `useAnimate` mini 3,3 kB | Có, nhưng **mặc định là `"never"`** |
| GSAP 3.15.1 | Riêng của Webflow | UNKNOWN | Tự làm qua `gsap.matchMedia()` |
| Anime.js 5.1.0 | MIT | Tổng 49,42 KB; Engine 3,58, Animation +7,28 | Không tìm thấy trong source (tìm bằng code search) |
| AutoAnimate 0.11.0 | MIT | UNKNOWN | Tự tắt |
| React Spring 10.1.2 | MIT | UNKNOWN | Có hook `useReducedMotion` |
| Lottie (`dotlottie-web`) | Runtime MIT | UNKNOWN; dùng lõi WASM | Chưa kiểm chứng |
| Rive (`rive-react` 4.45.0) | Runtime MIT | UNKNOWN; dùng lõi WASM | Chưa kiểm chứng |

**License GSAP** (sửa lần cuối 2025-05-30 [S5]):

- Miễn phí, kể cả plugin trước đây trả phí và dự án thương mại.
- **Cấm** dùng trong công cụ cho người dùng tự dựng animation trực quan không cần code, cạnh tranh với Webflow. Smart Buffet Optimizer không thuộc loại này.
- Đây không phải license open source. Webflow giữ quyền sở hữu, được sửa điều khoản cho version sau, và được chấm dứt nếu người dùng vi phạm. Vì dự án ưu tiên open source và Motion đã đủ, không cần GSAP.

**Lottie và Rive:** runtime miễn phí không có nghĩa là editor miễn phí hoàn toàn. Gói free của Rive xuất `.riv` **kèm splash screen**; muốn bỏ phải trả từ 9 USD mỗi seat mỗi tháng. File Lottie tải từ thư viện có license riêng cho từng asset. Cả hai không cần cho MVP.

## 2.3 Chấm điểm animation

| Lựa chọn | Fit 20 | Core 15 | Claude 15 | Cost 15 | Maint 10 | Perf 10 | A11y 5 | Integ 5 | Eco 5 | **Tổng** |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **CSS thuần** | 17 | 12 | 9? | 15 | 10 | 6? | 4 | 5 | 5 | **83** |
| **Motion** | 18 | 14 | 9? | 14 | 9 | 6? | 4 | 4 | 5 | **83** |
| AutoAnimate | 14 | 9 | 9? | 15 | 8 | 6? | 5 | 5 | 4 | 75 |
| Anime.js | 12 | 12 | 9? | 15 | 8 | 6? | 2? | 3 | 4 | 71 |
| GSAP | 12 | 14 | 9? | 9 | 8 | 6? | 3 | 3 | 5 | 69 |
| React Spring | 12 | 10 | 9? | 15 | 6 | 6? | 4 | 3 | 4 | 69 |
| Lottie | 7 | 8 | 7? | 12 | 8 | 4? | 2? | 3 | 4 | 55 |
| Rive | 7 | 8 | 7? | 8 | 8 | 4? | 2? | 3 | 4 | 51 |

**Phân vai để không chồng nhau:**

- **CSS** lo hover, nhấn, focus, fade, skeleton, đổi màu, và đóng mở overlay theo trạng thái của Base UI.
- **Motion** chỉ dùng khi phần tử đổi vị trí trong danh sách hoặc cần exit animation. Đổi vị trí danh sách cần `domMax`, tổng 5 + 38 = 43 kB, nhiều hơn `motion` đầy đủ (33 kB). Vì vậy tải `motion` muộn cùng màn hình kết quả thay vì dùng `LazyMotion`. Đặt `MotionConfig reducedMotion="user"` ngay từ đầu vì mặc định là `"never"`.
- Vue có `motion-v` (Nuxt UI đang dùng). Svelte có transition sẵn trong framework (chưa kiểm chứng ở vòng này).
- Muốn số chạy từng chữ số thì NumberFlow là bản MIT thay cho `AnimateNumber` trả phí. Thời lượng mặc định 900 ms quá chậm, phải giảm. Đây là tuỳ chọn, không cần cho MVP.

## 2.4 Animation có giá trị với sản phẩm này

Thời lượng và easing là đề xuất ESTIMATED, cần thử trên điện thoại thật.

| Tình huống | Animation | Thời lượng, easing | Giúp người dùng |
| :--- | :--- | :--- | :--- |
| Kéo slider sức ăn | Số và thanh giá trị bám tay, không trễ | 0 ms khi kéo | Thấy ngay quan hệ nhân quả |
| **Vượt điểm hoà vốn khi kéo** | Vạch đứng yên, không đổi màu. Chỉ đổi dòng chữ trung tính "Trước điểm hoà vốn" hoặc "Qua điểm hoà vốn", kèm "ở kịch bản cơ sở"; hai chiều kéo như nhau. **Không** tự đổi kết luận: kết luận lấy từ server vì phụ thuộc cả ba kịch bản. Không ăn mừng, không gợi ý ăn thêm | Không có | Hiểu mức hoà vốn, không phải mục tiêu phải đạt |
| Kết quả tính lại | Giữ kết quả cũ, giảm nhẹ opacity, rồi cross-fade | 150–200 ms, ease-out | Không bị giật layout |
| Danh sách món gợi ý đổi thứ tự | Món di chuyển tới vị trí mới | 250–300 ms, ease-in-out | Biết món nào lên, xuống, bị loại |
| AI đọc menu | Các bước thật và số món đã đọc; món hiện dần | 150 ms mỗi món, trễ tối đa 30 ms | Biết app còn chạy. Không bịa phần trăm |
| Sửa món AI nhận sai | Dòng vừa sửa sáng nền rồi tắt; toast có nút hoàn tác | Nền tắt trong 600 ms | Xác nhận đã lưu |
| So sánh hai hạng vé | Hai thanh cùng thang đo, chuyển đồng thời | 250 ms, ease-in-out | So sánh công bằng |
| Bottom sheet | Bám theo ngón tay, thả thì về snap point | 250–350 ms, gần giống spring | Quen thuộc trên mobile |
| Nhấn nút | Scale 0,98 hoặc đổi nền | 80–120 ms | Phản hồi chạm |

**Quy tắc chung:**

- Hiệu ứng ra nhanh hơn hiệu ứng vào khoảng 25%. Không animation giao diện nào quá 400 ms, trừ nền sáng báo đã lưu.
- Chỉ animate `transform` và `opacity`; tránh `width`, `height`, `top`, `filter`.
- Animation không được chặn thao tác. Kéo tiếp thì hiệu ứng cũ phải nhường ngay.
- Khi qua điểm hoà vốn, chỉ đổi dòng chữ, không đổi màu. Dùng `aria-live="polite"` có debounce để screen reader không đọc liên tục.
- Nếu slider dao động quanh ngưỡng, chờ giá trị đứng yên rồi mới đổi nhãn để tránh nhấp nháy.
- Reduced motion: bỏ di chuyển và scale, giữ fade ngắn hoặc đổi tức thì. Thông tin không được mất.

**Nên tránh:**

- Nền aurora, particle, beam, spotlight, thẻ nghiêng 3D, viền gradient chạy: tốn GPU trên điện thoại và trông giống mẫu AI sinh ra.
- Chữ xuất hiện từng ký tự, mọi khối đều fade-up khi scroll, số đếm từ 0 mỗi lần mở trang.
- Scroll-jacking, parallax, con trỏ tuỳ biến.
- Confetti khi vé "đáng": tạo cảm giác thúc mua, trong khi app cần trung lập.
- Mọi hiệu ứng ăn mừng hoặc dấu tích xanh quanh thông tin **dị ứng**: dễ bị hiểu là "an toàn" (D-16). Cảnh báo dị ứng phải hiện ngay, không animation.

---

# Phần 3 – Design token và theming

| Chủ đề | Thực tế | Đề xuất |
| :--- | :--- | :--- |
| Tailwind v4 | `@theme` vừa tạo CSS variable vừa tạo utility. `@theme inline` dùng khi token trỏ tới biến khác (VERIFIED) | Giá trị ở `:root` và `.dark`, ánh xạ bằng `@theme inline` |
| DTCG format | Bản 2025.10 là Community Group Report, ghi "intended for implementation". **Không phải chuẩn W3C**. Bản draft mới hơn thì ghi không nên triển khai (VERIFIED) | Theo cách đặt tên, chưa cần file JSON |
| Style Dictionary v5 | Hỗ trợ DTCG, nhưng **chưa hỗ trợ đủ** bản 2025.10 (VERIFIED) | **Chưa cần**: chỉ có một nền tảng web. Xem lại nếu có app native |
| OKLCH | Chrome 111, Safari 15.4, Firefox 113 (VERIFIED) | Dùng cho mọi màu. Vẫn phải đo contrast từng cặp |
| Dark mode | shadcn ghi đè token trong `.dark` | Ba lựa chọn: theo hệ thống, sáng, tối. Không viết `dark:` rải rác |

**Ba lớp token:**

1. **Primitive**: `--green-600`. Chỉ file theme được dùng.
2. **Semantic**: `--primary`, `--muted-foreground`. Component dùng lớp này.
3. **Domain**: `--verdict-worth`, `--verdict-leaning-worth`, `--verdict-leaning-not`, `--verdict-not-worth`, `--verdict-insufficient` (năm mức kết luận, tiêu chí chờ P-17), `--dish-unverified`, `--break-even`. Mỗi token có cặp `-foreground`.

Màu kết luận vé phải tách khỏi màu trạng thái dị ứng, để màu xanh "đáng tiền" không bị hiểu thành "an toàn để ăn".

**Thang mặc định đề xuất (ESTIMATED):**

| Nhóm | Giá trị |
| :--- | :--- |
| Cỡ chữ | 12, 14, 16, 18, 20, 24, 32, 40 px. Body tối thiểu 16 px để iOS không tự zoom ô nhập |
| Line-height | Tối thiểu 1,5 cho body và 1,25 cho tiêu đề, vì dấu tiếng Việt chồng cao (ví dụ "Ế", "Ỗ") |
| Số tiền, gram | `font-variant-numeric: tabular-nums` để số không nhảy khi kéo slider |
| Spacing | Bội số của 4 px; khoảng cách khối 16 hoặc 24 px |
| Motion | `--duration-fast` 120 ms, `--duration-base` 200 ms, `--duration-slow` 300 ms; `--ease-out`, `--ease-in-out` |

**Quy ước giúp Claude Code làm nhất quán:**

- Một file theme là nguồn token duy nhất. Một trang tài liệu ngắn ghi token, khi nào dùng và ví dụ đúng, sai.
- Không dùng màu thô (`bg-green-500`, mã hex), giá trị tuỳ ý (`p-[13px]`) hay thời lượng tự đặt trong component.
- `components/ui/` là bản gốc shadcn; component nghiệp vụ như `CapacitySlider`, `VerdictCard` nằm ở thư mục khác.
- Tìm component có sẵn trước khi viết mới. Mỗi chức năng chỉ một thư viện.
- Có trang preview hiển thị mọi trạng thái ở cả light và dark để review.

---

## Giới hạn và chưa kiểm chứng

- **Chưa cài hay chạy** thư viện nào. Hiệu năng, bundle size thật và cảm giác trên điện thoại đều chưa đo.
- Bundle size của Base UI, React Aria, Radix, Mantine, HeroUI, GSAP, AutoAnimate, React Spring, Lottie, Rive: **UNKNOWN**.
- Accessibility đánh giá qua docs và source, chưa thử với VoiceOver hay TalkBack.
- Tìm món không dấu, nhất là "đ" và "d", là suy luận, cần test.
- Ark UI, coss ui, Park UI và Motion Primitives chỉ được xem ở mức license, README và metadata.
- Trang web (giá, license GSAP, Aceternity) được đọc qua công cụ tóm tắt, có thể sót điều khoản. Đọc lại bản gốc trước khi dựa vào.
- Phần license là cách hiểu của AI, không thay ý kiến luật sư.

## Nguồn (truy cập 2026-12-24)

- [S1] shadcn/ui: [docs](https://github.com/shadcn-ui/ui/tree/main/apps/v4/content/docs), gồm changelog [Base UI default](https://github.com/shadcn-ui/ui/blob/main/apps/v4/content/docs/changelog/2026-07-base-ui-default.mdx), [React Aria](https://github.com/shadcn-ui/ui/blob/main/apps/v4/content/docs/changelog/2026-07-react-aria.mdx), [registry namespace](https://github.com/shadcn-ui/ui/blob/main/apps/v4/content/docs/registry/namespace.mdx); [slider.tsx](https://github.com/shadcn-ui/ui/blob/main/apps/v4/registry/bases/base/ui/slider.tsx); [SKILL.md](https://github.com/shadcn-ui/ui/blob/main/skills/shadcn/SKILL.md)
- [S2] [Registry injection với shadcn](https://dev.to/ademkouki/the-risk-of-registry-injection-attacks-with-shadcn-4cjl): blog cộng đồng, chỉ đọc qua kết quả tìm kiếm
- [S3] [WCAG 2.2, Understanding 2.5.7](https://github.com/w3c/wcag/blob/main/understanding/22/dragging-movements.html)
- [S4] [MDN browser-compat-data](https://github.com/mdn/browser-compat-data)
- [S5] [GSAP Standard License](https://gsap.com/community/standard-license/), [gsap.matchMedia](https://gsap.com/docs/v3/GSAP/gsap.matchMedia()/)
- Base UI: [slider](https://base-ui.com/react/components/slider), [drawer](https://base-ui.com/react/components/drawer), [repo](https://github.com/mui/base-ui). [React Aria](https://github.com/adobe/react-spectrum), [Radix](https://github.com/radix-ui/primitives), [Mantine](https://github.com/mantinedev/mantine), [HeroUI](https://github.com/heroui-inc/heroui), [DaisyUI](https://github.com/saadeghi/daisyui)
- License: [React Bits](https://github.com/DavidHDev/react-bits/blob/main/LICENSE.md), [Animate UI](https://github.com/imskyleen/animate-ui/blob/main/LICENSE.md), [Magic UI](https://github.com/magicuidesign/magicui/blob/main/LICENSE.md), [Aceternity licence](https://ui.aceternity.com/licence), [Aceternity terms](https://ui.aceternity.com/terms), [Vaul README](https://github.com/emilkowalski/vaul)
- Giá: [Aceternity](https://ui.aceternity.com/pricing), [Magic UI Pro](https://pro.magicui.design/), [React Bits Pro](https://pro.reactbits.dev/), [Motion+](https://motion.dev/plus), [Rive](https://rive.app/pricing)
- Motion: [bundle size](https://motion.dev/docs/react-reduce-bundle-size), [accessibility](https://motion.dev/docs/react-accessibility), [giá trị mặc định trong source](https://github.com/motiondivision/motion/blob/main/packages/framer-motion/src/context/MotionConfigContext.tsx). [Anime.js](https://animejs.com/), [AutoAnimate](https://auto-animate.formkit.com/), [React Spring](https://github.com/pmndrs/react-spring), [NumberFlow](https://github.com/barvian/number-flow)
- Vue, Svelte: [shadcn-vue](https://github.com/unovue/shadcn-vue), [Reka UI](https://github.com/unovue/reka-ui), [Nuxt UI](https://github.com/nuxt/ui), [shadcn-svelte](https://github.com/huntabyte/shadcn-svelte), [Bits UI](https://github.com/huntabyte/bits-ui)
- Token: [Tailwind theme](https://tailwindcss.com/docs/theme), [DTCG 2025.10](https://www.designtokens.org/tr/2025.10/format/), [Style Dictionary và DTCG](https://styledictionary.com/info/dtcg/)
- Metadata version và ngày push: GitHub API, 2026-12-24
