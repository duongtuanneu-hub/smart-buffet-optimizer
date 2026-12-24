# 09 – Kiểm chứng độc lập

Ngày 2026-12-24. Đối tượng: tài liệu 01 đến 08, đối chiếu với `CLAUDE.md`, `DECISIONS.md` và [Product Scope](../planning/12_PRODUCT_SCOPE.md).

**Đây là review của AI, không thay việc duyệt của Product Owner (PO).** Người review không tham gia viết 01 đến 08 và tự mở nguồn gốc. Không cài hay chạy thư viện nào.

## 1. Kết luận: PARTIAL

- **Dữ kiện: tốt.** Phần lớn dữ kiện được kiểm khớp nguồn gốc. Không có dữ kiện nào sai hẳn; vài điểm thiếu một điều kiện quan trọng.
- **Stack B: có cơ sở để đem đi thử**, chưa đủ để chốt P-28. Hiệu năng, accessibility và độ hợp với Claude Code chưa ai đo.
- **Chưa PASS vì:** cách diễn đạt điểm hoà vốn ở 03 và 07 có thể làm người dùng hiểu sai kết luận vé (F-01), và có tám finding mức Medium.
- Không thấy đề xuất nào của AI bị ghi thành quyết định của PO. Không khuyến nghị chính nào cần trả tiền, nhập thẻ hoặc dùng trial.

## 2. Phần A: kiểm tra dữ kiện

CONFIRMED: nguồn gốc khớp. PARTLY: đúng nhưng thiếu ý quan trọng hoặc chỉ đúng một phần. NOT VERIFIABLE: không có nguồn đủ để kết luận.

### 2.1 Framework, component, chart

| # | Khẳng định | File | Nguồn đã mở | Kết quả | Ghi chú |
| ---: | :--- | :--- | :--- | :--- | :--- |
| 1 | `app.frontend()` có từ FastAPI 0.138.0 | 02 | [release notes](https://github.com/fastapi/fastapi/blob/master/docs/en/docs/release-notes.md) | CONFIRMED | Bản ngày 2026-06-20 |
| 2 | Tự trả `index.html`, API được ưu tiên | 02, 08 | [frontend.md](https://github.com/fastapi/fastapi/blob/master/docs/en/docs/tutorial/frontend.md) | CONFIRMED | Chỉ với `GET`, `HEAD` chấp nhận HTML. Nếu có `404.html` thì file đó được dùng trước |
| 3 | FastAPI template dùng React, Vite, Tailwind, TanStack, Hey API | 02 | [package.json](https://github.com/fastapi/full-stack-fastapi-template/blob/HEAD/frontend/package.json) | CONFIRMED | TypeScript 6, Hey API ghim 0.97.3 |
| 4 | shadcn/ui mặc định dùng Base UI từ 2026-07 | 03 | [changelog](https://github.com/shadcn-ui/ui/blob/main/apps/v4/content/docs/changelog/2026-07-base-ui-default.mdx) | CONFIRMED | Radix không bị bỏ |
| 5 | Drawer: base Base UI không cần Vaul, base Radix cần | 03 | [base](https://github.com/shadcn-ui/ui/blob/main/apps/v4/registry/bases/base/ui/drawer.tsx), [radix](https://github.com/shadcn-ui/ui/blob/main/apps/v4/registry/bases/radix/ui/drawer.tsx) | CONFIRMED | Đọc dòng import |
| 6 | Thumb của slider không nhận props ARIA | 03 | [slider.tsx](https://github.com/shadcn-ui/ui/blob/main/apps/v4/registry/bases/base/ui/slider.tsx) | CONFIRMED | Props chỉ vào `Root` |
| 7 | Skill của shadcn tự chạy `npx shadcn@latest`, không ghim | 01, 03 | [SKILL.md](https://github.com/shadcn-ui/ui/blob/main/skills/shadcn/SKILL.md) | CONFIRMED | Có cả lệnh inline và `allowed-tools` |
| 8 | Vaul ngừng bảo trì | 03 | [README](https://github.com/emilkowalski/vaul) | CONFIRMED | "This repo is unmaintained" |
| 9 | Recharts 3.11.3, MIT, React 16.8 đến 19 | 04 | [package.json](https://github.com/recharts/recharts/blob/HEAD/package.json) | CONFIRMED | |
| 10 | Recharts bật accessibility mặc định từ 3.0 | 04 | [Accessibility](https://github.com/recharts/recharts/blob/HEAD/storybook/stories/API/Accessibility.mdx) | CONFIRMED | |
| 11 | Recharts khoảng 109 KB gzip | 04, 08 | [phép đo Unovis](https://github.com/f5/unovis/blob/HEAD/packages/website/scripts/why-unovis-build-sizes/RESULTS.md) | CONFIRMED | 108,9 KB cho bản 3.10.1, bên đo là đối thủ |
| 12 | `vite-plugin-pwa` 2.0.0, Vite 3 đến 8, Node từ 20.19 | 05 | [package.json](https://github.com/vite-pwa/vite-plugin-pwa/blob/HEAD/package.json) | CONFIRMED | |
| 13 | `@hey-api/openapi-ts` 0.99.0, `main` không có code mới từ 2026-09-30 | 02 | [releases](https://github.com/hey-api/hey-api/releases) | CONFIRMED | |

### 2.2 Animation và license

| # | Khẳng định | File | Nguồn đã mở | Kết quả | Ghi chú |
| ---: | :--- | :--- | :--- | :--- | :--- |
| 14 | Motion theo MIT | 03, 06 | [LICENSE](https://github.com/motiondivision/motion/blob/main/LICENSE.md) | CONFIRMED | Bản 15.0.3 |
| 15 | Reduced motion của Motion mặc định `"never"` | 03 | [MotionConfigContext](https://github.com/motiondivision/motion/blob/main/packages/framer-motion/src/context/MotionConfigContext.tsx) | CONFIRMED | |
| 16 | Kích thước 33, 5, 24, 38 và 3,3 kB | 03 | [bundle size](https://motion.dev/docs/react-reduce-bundle-size) | CONFIRMED | |
| 17 | Dùng `LazyMotion` để đổi vị trí danh sách | 08 | [features-max.ts](https://github.com/motiondivision/motion/blob/main/packages/framer-motion/src/render/dom/features-max.ts) | PARTLY | Layout animation chỉ có trong `domMax`, xem F-05 |
| 18 | GSAP: license riêng của Webflow, miễn phí, có điều khoản cấm | 03, 06 | [license](https://gsap.com/community/standard-license/) | CONFIRMED | Sửa lần cuối 2025-05-30 |
| 19 | React Bits: MIT + Commons Clause, cấm phân phối lại cả bản port | 03, 06 | [LICENSE](https://github.com/DavidHDev/react-bits/blob/main/LICENSE.md) | CONFIRMED | |
| 20 | Animate UI: MIT + Commons Clause | 03 | [LICENSE](https://github.com/imskyleen/animate-ui/blob/main/LICENSE.md) | CONFIRMED | Cấm phân phối "in their original form" |
| 21 | Aceternity: app thương mại "Được", không nên commit | 03 | [licence](https://ui.aceternity.com/licence), [terms](https://ui.aceternity.com/terms) | PARTLY | Trang terms còn giới hạn ở "personal use", 03 chưa nêu. Kết luận loại vẫn đúng |
| 22 | axe-core theo MPL-2.0 | 05, 06 | [LICENSE](https://github.com/dequelabs/axe-core/blob/HEAD/LICENSE) | CONFIRMED | |
| 23 | Lucide: ISC, phần gốc Feather theo MIT | 06 | [LICENSE](https://github.com/lucide-icons/lucide/blob/main/LICENSE) | CONFIRMED | |
| 24 | Lucide có 2.212 icon và bảy icon "off" cho dị ứng | 06 | [icons](https://github.com/lucide-icons/lucide/tree/HEAD/icons) | CONFIRMED | Có đủ bảy file; không có cua, mực |
| 25 | Newsreader, Geist, Hanken Grotesk, Bricolage Grotesque, Onest có subset `vietnamese` | 06, 07 | [google/fonts](https://github.com/google/fonts/tree/HEAD/ofl) | CONFIRMED | Cả năm theo OFL. DM Sans và Figtree đúng là không có |
| 26 | `frontend-design`: Apache-2.0, 9.390 byte, trùng hash ở hai repo | 01 | [skills](https://github.com/anthropics/skills/tree/HEAD/skills/frontend-design) | CONFIRMED | Không còn trong `anthropics/claude-code` |
| 27 | Bộ quy tắc của Vercel trùng hash, repo gốc có LICENSE | 01 | [web-interface-guidelines](https://github.com/vercel-labs/web-interface-guidelines) | CONFIRMED | Chỉ so hash và sự tồn tại của file |

### 2.3 Bảo mật và telemetry

| # | Khẳng định | File | Nguồn đã mở | Kết quả | Ghi chú |
| ---: | :--- | :--- | :--- | :--- | :--- |
| 28 | Next.js có 59 advisory (5 critical, 20 high) | 02, 06 | [advisories](https://github.com/vercel/next.js/security/advisories) | CONFIRMED | Tự đếm lại bằng API. React, Vite, Vue, TanStack Router, React Router cũng khớp |
| 29 | CVE-2026-126187 không ảnh hưởng app không dùng React trên server | 02, 06 | [GHSA-xqc2-xf4c-x3h3](https://github.com/advisories/GHSA-xqc2-xf4c-x3h3) | CONFIRMED | |
| 30 | CVE-2026-140097 của Vite cần dev server mở ra mạng | 02, 06 | [GHSA-p4f5-76q4-ffq7](https://github.com/advisories/GHSA-p4f5-76q4-ffq7) | CONFIRMED | |
| 31 | Sự cố TanStack: 84 version, 42 package; `react-query` không dính | 02, 06 | [GHSA-g7cv-rxg3-hmpx](https://github.com/advisories/GHSA-g7cv-rxg3-hmpx) | CONFIRMED | `@tanstack/react-router`, thứ Stack B chọn, **có** trong danh sách |
| 32 | chrome-devtools-mcp bật thống kê mặc định, tắt được | 05, 06 | [README](https://github.com/ChromeDevTools/chrome-devtools-mcp) | CONFIRMED | Còn tắt được bằng biến môi trường |
| 33 | impeccable gửi những gì ra ngoài | 01 | [privacy](https://impeccable.style/privacy) | PARTLY | Chính sách khớp. Hành vi thật chưa kiểm được vì mã nguồn bị chặn |

### 2.4 Hosting

| # | Khẳng định | File | Nguồn đã mở | Kết quả | Ghi chú |
| ---: | :--- | :--- | :--- | :--- | :--- |
| 34 | Vercel Hobby chỉ cho cá nhân hoặc phi thương mại | 02 | [terms](https://vercel.com/legal/terms) | CONFIRMED | |
| 35 | GitHub Pages không cho kinh doanh online, SaaS | 02 | [limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) | CONFIRMED | |
| 36 | Render Free: 750 giờ, ngủ sau 15 phút, không dùng cho production | 02, 08 | [free](https://render.com/docs/free) | PARTLY | Thiếu điều khoản tính tiền khi vượt băng thông, xem F-06 |
| 37 | FastAPI Cloud Hobby: 180 giờ, 0,1 CPU, 500 MiB, không cần thẻ | 02 | [pricing](https://fastapicloud.com/pricing) | CONFIRMED | |
| 38 | Điều khoản FastAPI Cloud "chỉ nói internal use" | 08 | [terms](https://fastapicloud.com/legal/terms) | PARTLY | Còn cấm dùng "for the benefit of any third party". 02 ghi đủ, 08 ghi thiếu, xem F-06 |
| 39 | Hugging Face Docker Space cần gói trả phí | 02 | [overview](https://huggingface.co/docs/hub/spaces-overview) | CONFIRMED | |
| 40 | Koyeb bắt buộc thẻ, giữ trước 29 USD | 02 | [FAQ](https://www.koyeb.com/docs/faqs/pricing) | CONFIRMED | |
| 41 | Request file tĩnh trên Cloudflare Workers miễn phí, không giới hạn | 02 | [billing](https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/) | CONFIRMED | |
| 42 | Cloudflare không cần thẻ | 02 | Trang trên | NOT VERIFIABLE | Trang không nêu. 02 đã ghi đúng giới hạn này |
| 43 | GitHub Actions: runner chuẩn miễn phí cho repo public, larger runner tính phí | 05 | [billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions) | CONFIRMED | Không nói rõ về artifact, đúng như 05 ghi |

**Tổng: 43 khẳng định. CONFIRMED 37, PARTLY 5, WRONG 0, NOT VERIFIABLE 1.**

## 3. Phần B: findings

### High

**F-01. Vượt điểm hoà vốn bị trình bày như đổi kết luận thành "Đáng".**

- **Vị trí:** 03 mục 2.4, dòng "Vượt điểm hoà vốn khi kéo" (nhãn từ "Chưa đáng" sang "Đáng"); 07 mục 2, dòng "Câu trả lời đứng đầu"; 07 mục 5; 03 phần 3, token `--verdict-*`.
- **Vấn đề:** [Quy tắc nháp BR-15](../sprint/07_BUSINESS_RULES_DRAFT.md) đếm số kịch bản đạt giá vé: Đáng, Nghiêng về đáng, Nghiêng về không đáng, Không đáng, cộng thêm Chưa đủ dữ liệu. Vạch hoà vốn chỉ tính ở kịch bản cơ sở. Trong dữ liệu demo, 450 g đã qua vạch 360 g nhưng kết luận chỉ là "Nghiêng về đáng". 07 lại liệt kê bốn mức khác và 03 chỉ có ba token.
- **Hậu quả:** giao diện nói mạnh hơn engine, đúng ở câu hỏi quan trọng nhất của sản phẩm.
- **Cách sửa:** dùng đủ năm nhãn, ghi "chờ P-17"; "sát ngưỡng" chỉ là nhãn phụ. Khi kim qua vạch, chỉ nói "qua điểm hoà vốn ở kịch bản cơ sở"; kết luận lấy từ server.

### Medium

| ID | Vị trí | Vấn đề | Cách sửa |
| :--- | :--- | :--- | :--- |
| F-02 | 03 mục 1.3; 05 mục 2, ví dụ slider | "900 gram, mức vừa" và khoảng 400–2000 g. Bản nháp dùng 300, 450, 650 g và khoảng 200–900 g (BR-46, VR-06). Gọi 900 g là "vừa" làm vé có vẻ đáng hơn, và người đọc dễ chép nguyên ví dụ | Đổi sang 450 g, khoảng 200–900 g, ghi "chờ duyệt" |
| F-03 | 05 mục 2, Live region | Mẫu "Vé này đáng tiền. Bạn lời khoảng 85.000 đồng" bỏ khoảng bất định và biến giá trị tham chiếu thành tiền lời, trái D-05, D-15 và quy tắc của 04, 07 | Ví dụ: "Nghiêng về đáng. Nguyên liệu ước tính khoảng 793 nghìn đồng, vé 675 nghìn đồng" |
| F-04 | 07 mục 7; 08 mục 4 | **Độ nhạy giá** đã chốt (D-21) nhưng không có trong bảng màn hình và danh sách gói việc. Dòng 9 còn ghi biến khác sức ăn "là scope mới". Slider sở thích (D-24, P-31) cũng không được nhắc | Thêm một dòng cho độ nhạy giá, dẫn 04 mục 3; ghi slider sở thích "chờ P-31"; đếm lại gói việc |
| F-05 | 08 mục 3 | Đổi vị trí danh sách cần `domMax`: 5 + 38 = 43 kB, nhiều hơn `motion` đầy đủ (33 kB) nếu cuối cùng vẫn tải hết. Lợi ích của `LazyMotion` chỉ là tải muộn | Ghi rõ con số. Cân nhắc AutoAnimate hoặc View Transitions, hoặc chỉ dùng `domAnimation` |
| F-06 | 08 mục 5; 02 mục 8 | Render ghi: hết băng thông thì **tính tiền** nếu đã thêm phương thức thanh toán, chưa thêm thì tạm dừng. 02 và 08 không nêu. 08 cũng bỏ vế "không vì lợi ích bên thứ ba" của FastAPI Cloud, vế gây khó nhất cho app công khai | Thêm cả hai. Nói thẳng: chưa có backend công khai nào đạt đủ D-39 |
| F-07 | 06 mục 4, "Xanh" | "Toàn bộ repo ở mục 1.1" gồm cả `impeccable`, `ui-ux-pro-max` (chưa audit xong), Vaul (ngừng bảo trì), react-vis (nằm trong bảng Đỏ), và sharp, Next.js, TanStack, chrome-devtools-mcp (nằm trong Vàng) | Đổi thành "xanh **về license**" và loại các repo trên khỏi danh sách dùng được |
| F-08 | 01 mục 4; 05 mục 3.2; 03 mục 1.6 và 2.3 | Trần 60% cho mục chưa kiểm chứng áp dụng không đều. 02, 04, 06, 08 giới hạn cột Claude Code ở 9; 01 cho tới 15, 05 tới 14, 03 cho 12, dù chưa chạy gì. Vì vậy **không so điểm giữa các tài liệu được** | Áp cùng trần, hoặc ghi rõ ngoại lệ. Tính lại với trần 9 thì hạng đầu của từng bảng không đổi (shadcn/ui 88 còn 85, Playwright 92 còn 88) |
| F-09 | 08 mục 2 và 3 | Thiếu lớp **form và validation**, và cách đọc CSV, trong khi nhập menu, sửa món và hồ sơ là phần lớn thao tác. FastAPI template có `react-hook-form` | Thêm một dòng cho form; nói rõ CSV do server xử lý hay client |

### Low

| ID | Vị trí | Vấn đề | Cách sửa |
| :--- | :--- | :--- | :--- |
| F-10 | 07 mục 6 | "Viền control đạt từ 3,51:1 trở lên" chỉ đúng trên nền chính. Viền `#5F8791` trên mặt cân tối `#14323B` là 3,46:1, vẫn đạt mức 3:1 | Ghi rõ phạm vi, hoặc sửa số thấp nhất |
| F-11 | 01 mục 1 và 06 mục 1.1 | 01 ghi với hai repo bị chặn chỉ đọc cây thư mục; 06 ghi đã đọc file LICENSE của **từng** repo, gồm hai repo đó | Ghi rõ license của hai repo được đọc bằng cách nào |
| F-12 | 06 mục 5 | "Audit code của ui-ux-pro-max, impeccable và taste-skill nằm ở tài liệu 01" dễ hiểu là đã audit | Thêm "chưa hoàn tất" |
| F-13 | 05 mục 1.7 và 03 mục 1.3 | 05 đề xuất `pan-y` và lưu ý `none` có thể cản zoom; component của shadcn đặt sẵn `touch-none`. 08 không nhắc | Đưa vào danh sách thử ở 08 mục 6 |
| F-14 | 07 mục 5, hình phác | Màn hình kết quả không có chỗ cho "đã loại N món chưa xác minh", dù con số đã bị ảnh hưởng (D-16, BR-20) | Thêm một dòng ghi chú món bị loại |
| F-15 | 02 mục 5 | Không nhắc Preact, Solid hay Angular. Preact đáng nêu vì dung lượng là rủi ro chính của Stack B | Thêm một câu lý do loại |
| F-16 | `RESEARCH_PROGRESS.md` | Chưa có danh sách repo đã khảo sát và evidence đã xác minh | Bổ sung để có thể resume |

## 4. Nhận xét theo tiêu chí

| Tiêu chí | Kết quả | Nhận xét |
| :--- | :--- | :--- |
| Số học của bảng điểm | PASS | Cộng lại mọi bảng ở 01 đến 06 và 08, tất cả đúng |
| Tuân thủ rubric | PARTIAL | F-08. Cột "Core" ở 08 cũng là phán đoán, chưa có kiểm chứng |
| Stack B có cơ sở | PARTIAL | Hợp lý để thử. B hơn A 6 điểm, nhưng ngưỡng nhiễu tự đặt đã là 5. Nên coi A là điểm bắt đầu, B là đích, đúng như 08 mục 1 gợi ý |
| Hướng Cân Đồng Hồ có cơ sở | PARTIAL | Lập luận rõ, có nêu nhược điểm. Chưa có người dùng nào thử, và phải sửa F-01 trước |
| Hard constraint | PARTIAL | Chế độ local đạt. Chế độ công khai chưa có backend đạt D-39; 08 có nói nhưng chưa đủ mạnh (F-06) |
| Đề xuất của AI không bị ghi thành quyết định | PASS | 01 đến 08 đều ghi là đề xuất. P-28, P-29, P-37 vẫn mở |
| D-16, dị ứng | PASS | Không chỗ nào ngụ ý món an toàn. 07 tách màu và cấm dấu tích xanh. Còn F-14 |
| D-14, chữ "AI-powered" | PASS | 02 và 08 cấm dùng khi AI tắt |
| Cột Scope ở 07 | PARTIAL | Các dòng có ghi đều hợp lý; thiếu độ nhạy giá (F-04) |
| Internal link | PASS | Mọi link tương đối trong 01 đến 08 trỏ tới file có thật. Không có link dùng anchor |
| Giới hạn về hai repo bị chặn | PASS | 01 ghi rõ BLOCKED, không đề xuất dùng, và nói điểm thấp là do thiếu bằng chứng. Còn F-11, F-12 |

## 5. Giới hạn của lần kiểm chứng này

- **Không đọc** nội dung file của `impeccable` và `ui-ux-pro-max-skill`, vì quyền đọc đã bị chặn. Mọi khẳng định về mã nguồn của hai repo này là chưa kiểm chứng.
- Các trang hosting, GSAP và Aceternity được đọc qua công cụ tóm tắt có trích nguyên văn, có thể sót điều khoản.
- Không đo bundle, tốc độ, accessibility hay hiển thị dấu tiếng Việt. Không kiểm số đều cột của font.
- Không kiểm lại: hỗ trợ trình duyệt ở 03, số VRAM ở 02, hành vi iOS ở 05, điều khoản ảnh ở 06, giá các gói Pro, và license của dependency gián tiếp.
- Contrast được tính lại cho 43 cặp màu của 07. Khớp với số đã công bố, trừ F-10.
- Finding dựa trên nội dung file lúc review. Nếu file được sửa sau đó, cần kiểm lại phần đã sửa.

## 6. Xử lý sau review

Phần này do **người viết** bổ sung, không phải verifier. Kết quả kiểm lại các sửa đổi này nằm ở mục 7. Số dòng, điểm số và trích dẫn ở mục 1 đến 5 phản ánh bản trước khi sửa.

| Finding | Xử lý |
| :--- | :--- |
| F-01 | Đã sửa 03, 05, 07: đủ năm mức kết luận; qua điểm hoà vốn không tự đổi kết luận |
| F-02, F-03 | Đã sửa ví dụ ở 03 và 05 theo bản nháp business rules, ghi chờ duyệt |
| F-04 | Đã thêm độ nhạy giá và slider sở thích vào 07; đếm lại gói việc ở 08 (10, 14, 19) |
| F-05 | Đã sửa 03 và 08: tải `motion` muộn thay cho `LazyMotion` |
| F-06 | Đã sửa 02 và 08; ghi rõ chưa có backend công khai nào đạt D-39 |
| F-07 | Đã sửa danh sách xanh ở 06 |
| F-08 | Đã áp cùng trần 9 cho cột Claude Code ở 01, 03, 05 và tính lại tổng. Thứ hạng đầu không đổi |
| F-09 | Đã thêm dòng form, validation và CSV vào 08 |
| F-10 đến F-15 | Đã sửa ở 01, 02, 05, 06, 07, 08 |
| F-16 | Đã bổ sung danh sách repo và evidence vào [checkpoint](RESEARCH_PROGRESS.md) |

## 7. Vòng 2

Ngày 2026-12-24. Verifier là một subagent AI mới, không tham gia vòng 1 hay phần viết. Người viết tóm tắt lại báo cáo ở đây. Review của AI không thay việc duyệt của PO.

**Kết luận trên bản đã sửa sau vòng 1: PARTIAL.** Sau khi sửa tiếp, chính verifier đó kiểm lại phần sửa: **PASS**, còn hai lỗi Low.

### 7.1 16 finding của vòng 1

| Finding | Kết quả |
| :--- | :--- |
| F-01 | **PARTLY RESOLVED**: các chỗ đã nêu đều sửa, còn sót danh sách token ở 01 chỉ có ba mức kết luận. Đã sửa (F-21) |
| F-02 đến F-16 | RESOLVED. Riêng F-08 chỉ đạt cho cột Claude Code; cột Hiệu năng có lỗi cùng loại, đã sửa (F-22) |

### 7.2 Năm kiểm tra

| Kiểm tra | Lần đầu | Sau khi sửa |
| :--- | :--- | :--- |
| Hoà vốn khác kết luận "Đáng" | FAIL, một chỗ ở 07 | PASS |
| Không khuyến khích ăn quá sức | PASS, có bảo lưu về hiệu ứng kim qua vạch | PASS |
| AI không suy ra món an toàn | PASS | Không kiểm lại |
| Đề xuất không thành quyết định của PO | PASS | Không kiểm lại |
| Không nêu công nghệ chưa đo như sự thật | FAIL nhẹ, hai câu ở 04 | PASS |

### 7.3 Khẳng định mới

25 nhóm: 18 CONFIRMED, 6 PARTLY, 0 WRONG, 1 NOT VERIFIABLE.

| Phần | CONFIRMED | PARTLY | NOT VERIFIABLE |
| :--- | ---: | ---: | ---: |
| ui-ux-pro-max | 3 | 2 | 1 |
| impeccable | 7 | 1 | 0 |
| AI trong trình duyệt | 8 | 3 | 0 |

Nhóm NOT VERIFIABLE gồm: CLI gửi `GITHUB_TOKEN`, `npx --yes` khi phát hành, 36/74 cặp font thiếu tiếng Việt, 20 preset đều dùng GSAP, palette đỏ. Các điểm này **chỉ dựa vào subagent audit**.

### 7.4 Finding mới

| ID | Mức | Vấn đề | Xử lý |
| :--- | :--- | :--- | :--- |
| F-17 | Medium | 07 gợi ý "không mua" dựa trên điểm hoà vốn | Gợi ý theo kết luận từ server |
| F-18 | Medium | Vạch đổi trạng thái khi kim qua, trái quy tắc không thưởng | Vạch đứng yên; chỉ đổi dòng chữ trung tính |
| F-19 | Medium | Số RAM của WebKit thiếu version | Ghi rõ 18.2 và 27.2 |
| F-20 | Medium | Tổ hợp được đề xuất không có trong bảng, chưa nêu đánh đổi | Thêm dòng và đoạn đánh đổi |
| F-21 | Low | Token thiếu hai mức kết luận | Đủ năm mức |
| F-22 | Low | Cột Hiệu năng ở 03, 04 vượt trần 60% | Áp trần, tính lại tổng. Recharts vẫn đầu bảng |
| F-23 | Low | "Tức thì", "mượt mà" chưa đo | Ghi là kỳ vọng, chưa đo |
| F-24 đến F-26 | Low | Thiếu ba chỉ dẫn đáng chú ý, lỗ hổng kiểm hash, phạm vi chưa đọc | Đã bổ sung ở 01 |
| F-27 | Low | Thiếu nguồn và một repo tham chiếu | Đã bổ sung; phần cuối do người viết tự sửa |
| F-28 | Low | Một câu cũ ở 03 còn ngụ ý đổi màu, phát hiện khi kiểm lại | Người viết tự sửa, **chưa** kiểm lại |

### 7.5 Giới hạn

- Verifier cũng bị từ chối một lệnh đọc gộp, hệ thống không nêu lý do, và không thử lại. Lệnh này gồm cây thư mục của hai repo và 11 file của `ui-ux-pro-max`. Vì vậy phần audit repo đó được kiểm yếu hơn.
- Chưa xác minh độc lập: số 23 script, 15,6 MB mã Rust, và mức LOW của skill chính.
- Một số trang web đọc qua công cụ tóm tắt. Không cài, chạy hay đo gì.
