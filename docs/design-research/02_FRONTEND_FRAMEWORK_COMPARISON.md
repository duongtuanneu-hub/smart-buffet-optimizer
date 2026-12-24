# 02 – So sánh frontend framework và cách deploy miễn phí

Ngày kiểm tra: 2026-12-24. Đây là **đề xuất của AI**, chưa phải quyết định của Product Owner. P-09, P-28 và P-29 vẫn đang mở.

## 1. Kết luận

1. **Đề xuất: React 19 + Vite 8, TypeScript, build ra file tĩnh.** Không cần server Node khi chạy. Điểm 84/100, hơn Vue + Vite (81) không nhiều. Khác biệt chính là hệ component premium quanh React.
2. **FastAPI tự phục vụ được frontend tĩnh** bằng `app.frontend()`, có từ bản 0.138.0. Một process, một địa chỉ, không cần CORS.
3. **Next.js không hợp với sản phẩm này.** Phần tính toán nằm ở FastAPI nên không cần SSR. Next.js có 59 security advisory trong 12 tháng qua, 5 ở mức critical.
4. **AI local chạy đầy đủ nhất khi mọi thứ ở trên máy người dùng (phương án A).** Bản công khai luôn phải chạy được bằng bộ luật và sửa tay (phương án B). AI chạy trong trình duyệt (phương án C) khả thi về lý thuyết, có điều kiện trên desktop và rủi ro cao trên mobile; chưa có kết quả đo.
5. **Hosting backend miễn phí đã thu hẹp.** Hugging Face Docker Space nay cần gói trả phí. Koyeb, Fly.io và Cloud Run cần thẻ hoặc billing account. Còn Render và FastAPI Cloud ghi là không cần thẻ.
6. **Không thiết kế trang HTTPS công khai gọi về backend ở `localhost`.** Safari chặn, còn Chrome và Firefox hỏi quyền người dùng.

Nhãn: **VERIFIED** là đã đọc nguồn chính thức ngày 2026-12-24. **ESTIMATED** là suy luận. **UNKNOWN** là chưa biết. Không có benchmark nào được chạy.

## 2. Phiên bản, license, bảo mật

Dữ liệu từ GitHub API, VERIFIED. Cột advisory đếm số advisory đã công bố trên repo từ 2025-12-24 đến 2026-12-24.

| Repo | Bản ổn định | License | Advisory 12 tháng (critical / high) |
| :--- | :--- | :--- | :--- |
| react/react | 19.3.1 | MIT | 6 (1 / 5) |
| vitejs/vite | 8.4.5 | MIT | 11 (1 / 1) |
| vercel/next.js | 16.5.3 | MIT | 59 (5 / 20) |
| vuejs/core | 3.5.48 | MIT | 2 (0 / 2) |
| nuxt/nuxt | 4.7.1 | MIT | 40 (1 / 6) |
| sveltejs/kit | 3.7.0 | MIT | 34 (0 / 6) |
| sveltejs/svelte | 5.63.0 | MIT | 14 (0 / 1) |
| withastro/astro | 7.5.3 | MIT | 38 (1 / 3) |
| remix-run/react-router | 8.5.5 | MIT | 26 (1 / 12) |
| TanStack/router | 1.x, ra bản rất thường xuyên | MIT | 3 (2 / 0) |

Số advisory nhiều không tự động nghĩa là kém an toàn, vì dự án lớn được soi kỹ hơn. Điều quan trọng là lỗi nằm ở phần nào:

- **React:** hai lỗi critical gần nhất (CVE-2025-55182 và CVE-2026-126187) nằm ở React Server Components. Advisory của CVE-2026-126187 ghi rõ app không dùng server thì không bị ảnh hưởng.
- **Next.js:** các lỗi critical trong 12 tháng nằm ở phần chạy trên server: Image Optimization, `next/og`, `use cache`, server trên Windows. Static export không chạy các phần này lúc runtime (ESTIMATED), nhưng cũng làm mất lý do chọn Next.js.
- **Vite:** CVE-2026-140097 cho chạy mã từ xa khi **dev server** được mở ra mạng bằng `--host`. Thử trên điện thoại qua Wi-Fi hay dùng đúng tùy chọn này. Bản 8.4.5 đã có bản vá. File build tĩnh không chứa dev server.
- **TanStack Router:** ngày 2026-05-11, 42 package `@tanstack/*` bị chèn mã độc lấy credential lúc cài (CVE-2026-45321). Đã có bản vá. `@tanstack/react-query` không có trong danh sách package bị ảnh hưởng.
- **SvelteKit, Nuxt, React Router:** phần lớn advisory gần đây thuộc server, SSR hoặc dev server.

**Bài học supply chain áp dụng cho mọi framework:** commit lockfile, ghim phiên bản, chờ vài ngày trước khi nâng cấp, tắt install script khi có thể.

## 3. Sản phẩm này có cần SSR không?

**Không, cho phần ứng dụng** (ESTIMATED, dựa trên [Product Scope](../planning/12_PRODUCT_SCOPE.md)). Kết quả phụ thuộc vào hồ sơ từng người, nên không cần Google lập chỉ mục. Slider sức ăn cũng cần xử lý ngay trên trình duyệt.

SSR hoặc prerender chỉ có ích cho trang giới thiệu. Khi cần, có thể prerender riêng trang đó hoặc làm bằng Astro.

Đổi lại, SPA phải tải JavaScript trước khi hiện nội dung. [Tài liệu SvelteKit](https://github.com/sveltejs/kit/blob/main/documentation/docs/25-build-and-deploy/55-single-page-apps.md) cảnh báo rõ điều này với điện thoại có mạng chậm. Cách giảm: chia nhỏ bundle, tải thư viện chart khi cần, có khung chờ trong `index.html`.

## 4. Cách nối với FastAPI

| Cách | Khi nào dùng | Nhận xét |
| :--- | :--- | :--- |
| **FastAPI phục vụ file tĩnh** | Mặc định | Một process, cùng origin, không cần CORS. `app.frontend("/", directory="dist")` tự trả `index.html` cho đường dẫn của SPA. API luôn được ưu tiên |
| Frontend ở host tĩnh, backend ở origin khác | Phương án B | Cần cấu hình CORS và địa chỉ API |
| Thêm server Node (Next.js, Nuxt, SvelteKit SSR) | Không đề xuất | Hai runtime, hai nơi cần vá lỗi, khó tìm host miễn phí hơn |

[Tài liệu FastAPI](https://github.com/fastapi/fastapi/blob/master/docs/en/docs/tutorial/frontend.md) nêu tên React với Vite, TanStack Router, Astro, Vue và Svelte cho `app.frontend()`. [Template chính thức của FastAPI](https://github.com/fastapi/full-stack-fastapi-template) dùng React, Vite, TypeScript, Tailwind, shadcn/ui, TanStack Router, TanStack Query và Hey API, và frontend do FastAPI phục vụ. Template này có thêm PostgreSQL và JWT, nên chỉ nên **tham khảo**, không sao chép nguyên.

### Sinh TypeScript client từ OpenAPI

| Repo | Trạng thái (VERIFIED) | Đánh giá |
| :--- | :--- | :--- |
| **hey-api/hey-api** (`@hey-api/openapi-ts`) | MIT, bản 0.99.0 ngày 2026-06-22. FastAPI docs dùng làm ví dụ | **Đề xuất, có theo dõi.** `main` không có commit code mới từ 2026-09-30, vài lỗi của 0.99 còn mở. Maintainer có phản hồi ngày 2026-12-14 |
| openapi-ts/openapi-typescript | MIT, chuyển sang **maintenance mode** ngày 2026-11-29 | Không chọn cho dự án mới |
| orval-labs/orval | MIT, v8.55.0 ngày 2026-12-21, phát triển rất nhanh | Dự phòng. Hơn 40 advisory năm 2026, chủ yếu là chèn mã qua file OpenAPI. Rủi ro thấp hơn khi file do chính FastAPI của mình tạo (ESTIMATED) |

Cách giảm rủi ro: ghim phiên bản, **commit code đã sinh**, chỉ sinh từ `openapi.json` của chính dự án. Nếu công cụ ngừng phát triển, code đã sinh vẫn chạy.

## 5. So sánh framework

| Tiêu chí | React + Vite | Next.js | Vue + Vite | Nuxt | SvelteKit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Build tĩnh | Mặc định | `output: 'export'`, nhiều giới hạn | Mặc định | `nuxt generate` hoặc `ssr: false` | `adapter-static` |
| Cần Node lúc chạy | Không | Không nếu export | Không | Không nếu tĩnh | Không nếu tĩnh |
| PWA | `vite-plugin-pwa` 2.0.0 | Manifest có sẵn; offline cần Serwist | `vite-plugin-pwa` 2.0.0 | `@vite-pwa/nuxt` 2.0.5 | Service worker có sẵn, `@vite-pwa/sveltekit` 2.0.6 |
| shadcn/ui | Bản gốc | Bản gốc | Bản cộng đồng, MIT | Bản cộng đồng | Bản cộng đồng, MIT |
| Độ phức tạp vận hành (ESTIMATED) | Thấp | Cao | Thấp | Trung bình | Thấp – trung bình |
| Claude Code quen thuộc (ESTIMATED) | Cao | Cao | Khá cao | Trung bình | Trung bình |
| Độ khó học với Owner (ESTIMATED) | Trung bình | Cao | Thấp – trung bình | Trung bình | Thấp |
| Lock-in (ESTIMATED) | Thấp | Trung bình – cao | Thấp | Trung bình | Trung bình |

**Next.js static export không hỗ trợ** (VERIFIED, [tài liệu Next.js](https://github.com/vercel/next.js/blob/canary/docs/01-app/02-guides/static-exports.mdx)): Server Actions, cookies, rewrites, redirects, headers, proxy, ISR, Image Optimization với loader mặc định, Intercepting Routes, và dynamic route không có `generateStaticParams()`. Bỏ các phần này thì Next.js gần như chỉ còn là một SPA nặng cấu hình hơn.

**Các lựa chọn khác:**

- **Astro 7.5:** hợp với trang nội dung, không hợp làm khung cho dashboard nhiều trạng thái. Đáng giữ cho trang giới thiệu sau này.
- **HTMX + Jinja:** đơn giản nhất cho người viết Python. Bị loại vì chart tương tác, slider, animation và PWA offline vẫn phải viết nhiều JavaScript riêng.
- **Preact, Solid, Angular:** chưa khảo sát. Preact đáng thử nếu dung lượng React vượt budget; mức tương thích với Base UI và Recharts là UNKNOWN.

### Router

| | TanStack Router | React Router 8 |
| :--- | :--- | :--- |
| Ưu | Type-safe cả query string, hợp để lưu mức sức ăn và hạng vé vào URL. FastAPI template đang dùng | Lâu đời, API declarative đơn giản |
| Nhược | Sự cố supply chain tháng 5/2026; ra bản rất dày | Nhiều advisory, phần lớn ở framework mode và SSR |

Đề xuất TanStack Router, ghim phiên bản. Nếu Owner không chấp nhận rủi ro từ sự cố trên thì dùng React Router ở declarative mode. App chỉ có ít màn hình nên việc đổi router không lớn (ESTIMATED).

## 6. TypeScript, styling, server state

| Phần | Đề xuất | Lý do | Khi nào đổi |
| :--- | :--- | :--- | :--- |
| Ngôn ngữ | TypeScript, strict | Bắt lỗi lệch với API, giúp Claude tự kiểm tra code. TypeScript 7.1.2 đã ra, nhưng FastAPI template vẫn dùng 6.x và Hey API phát triển trên 6.0.3 | Lên 7.x sau khi thử các công cụ |
| Styling | Tailwind CSS 4.3.5 (MIT) | shadcn/ui dựa trên nó, token bằng CSS variables hợp với dark và light mode | Bỏ shadcn/ui |
| Server state | TanStack Query 5.108 (MIT) | Cache, thử lại, hủy request cũ khi kéo slider sức ăn | App chỉ còn vài request đơn giản |
| Client state | State của React và URL | Chưa có nhu cầu dùng store riêng | Trạng thái dùng chung nhiều màn hình |

Tailwind 4 cần tối thiểu Chrome 111, Safari 16.4, Firefox 128 (VERIFIED, [compatibility](https://tailwindcss.com/docs/compatibility)).

So với các lựa chọn khác: **CSS Modules** có sẵn trong Vite và ít lock-in nhất, nhưng phải tự dựng design system. **vanilla-extract** 1.21 (MIT) có type-safe, nhưng ít component dựng sẵn hơn (ESTIMATED).

## 7. Chấm điểm

Tiêu chí chưa kiểm chứng được giới hạn ở 60% số điểm và ghi "?". Claude Code, performance và accessibility thuộc nhóm này với **mọi** framework, vì chưa chạy thử.

| Tiêu chí (tối đa) | React + Vite | Vue + Vite | SvelteKit tĩnh | Nuxt tĩnh | Next.js export |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Product fit (20) | 19 | 17 | 16 | 15 | 14 |
| Chất lượng chức năng chính (15) | 14 | 14 | 13 | 13 | 12 |
| Claude Code (15) | 9? | 8? | 7? | 7? | 9? |
| Chi phí và license (15) | 15 | 15 | 15 | 15 | 15 |
| Bảo trì (10) | 8 | 9 | 7 | 6 | 5 |
| Performance (10) | 6? | 6? | 6? | 5? | 5? |
| Accessibility (5) | 3? | 3? | 3? | 3? | 3? |
| Độ phức tạp tích hợp (5) | 5 | 5 | 4 | 3 | 3 |
| Độ trưởng thành hệ sinh thái (5) | 5 | 4 | 3 | 4 | 5 |
| **Tổng** | **84** | **81** | **74** | **71** | **71** |

- **React + Vite:** hệ component và chart lớn nhất, có template chính thức của FastAPI làm mẫu. Bị trừ vì phải tự ghép nhiều thư viện.
- **Vue + Vite:** lựa chọn thay thế nghiêm túc. Lõi ổn định, ít advisory nhất. Thua vì shadcn và component animation chủ yếu là bản port.
- **SvelteKit:** code gọn, nhưng hệ component nhỏ hơn và SvelteKit 3 còn mới.
- **Nuxt, Next.js:** phần mạnh nhất là server, thứ sản phẩm này không dùng.

Khoảng cách 84 và 81 nằm trong sai số của cách chấm chủ quan này.

### Điều gì sẽ đổi đề xuất

| Nếu | Thì xem xét |
| :--- | :--- |
| Owner đã quen Vue, hoặc không cần shadcn/ui | Vue + Vite |
| Cần nhiều trang công khai để SEO, ví dụ mỗi nhà hàng một trang | Astro cho trang nội dung, hoặc React Router với prerender |
| Bundle React chậm trên điện thoại tầm trung khi đo thật | SvelteKit |
| Bỏ dashboard và animation, chỉ cần form | HTMX + Jinja |

**Khả năng thay thế:** logic nằm ở FastAPI và hợp đồng là OpenAPI. Đổi framework thì viết lại giao diện, không viết lại engine. Vì vậy không nên đặt quy tắc tính toán chính trong frontend.

## 8. Hosting miễn phí

### Frontend tĩnh

| Dịch vụ | Giới hạn miễn phí (VERIFIED) | Dùng thương mại | Thẻ |
| :--- | :--- | :--- | :--- |
| **Cloudflare Workers static assets** | Request file tĩnh miễn phí, không giới hạn; 20.000 file, 25 MiB mỗi file | Trang đã đọc không nêu hạn chế; điều khoản đầy đủ UNKNOWN | Render viết là không cần; trang Cloudflare đã đọc không nêu |
| Cloudflare Pages | 500 build/tháng, 20.000 file, 25 MiB mỗi file | Như trên | Như trên |
| GitHub Pages | Site 1 GB, 100 GB/tháng (mềm), 10 build/giờ (mềm) | **Không** cho chạy kinh doanh online, giao dịch thương mại hoặc SaaS | Trang giới hạn không nêu |
| Netlify Free | 300 credit/tháng, hard limit. Mỗi deploy production 15, mỗi GB 20. Hết credit thì **mọi site tạm dừng** tới chu kỳ sau | UNKNOWN: chưa đọc được hợp đồng PDF | Render viết là không cần |
| Vercel Hobby | 100 GB/tháng, 1 triệu function call, 4 giờ CPU | **Không:** chỉ "personal or non-commercial use" | Render viết là không cần |

Đề xuất **Cloudflare Workers static assets**. GitHub Pages dùng được cho bản demo portfolio. **Loại Vercel Hobby** khỏi hướng chính vì trái với mục tiêu thương mại sau này. Với Netlify, 300 credit chỉ tương đương 15 GB nếu không deploy lần nào.

### Backend FastAPI

| Dịch vụ | Miễn phí (VERIFIED) | Thẻ | Kết luận |
| :--- | :--- | :--- | :--- |
| **FastAPI Cloud Hobby** | 180 giờ replica/tháng, 0,1 CPU, 500 MiB, 5 GB outbound, tự về 0 khi rảnh | "No credit card required" | Ứng viên 1. Terms chỉ cho "internal use", **không vì lợi ích bên thứ ba**: phải hỏi rõ trước khi công khai |
| **Render Free** | 750 giờ/tháng, 0,1 CPU, 512 MB, ngủ sau 15 phút, thức dậy khoảng 1 phút, đĩa không bền | Trang chính thức ghi không cần; một số người dùng báo vẫn bị hỏi để xác minh | Ứng viên 2, chỉ để demo. Render ghi "Do not use them for production applications" |
| Cloudflare Python Workers | 100.000 request/ngày, **10 ms CPU** mỗi request, 128 MB. Có hỗ trợ FastAPI | Như Cloudflare ở trên | Quy hoạch động dễ vượt 10 ms (ESTIMATED) |
| PythonAnywhere | 100 giây CPU/ngày, 512 MB, chỉ ra được một số website | Không nêu | Không hợp: import URL bị chặn; hỗ trợ ASGI UNKNOWN |
| Hugging Face Spaces | Chỉ Static Space miễn phí. **Docker và Gradio cần gói trả phí**, trừ tối đa 2 Gradio Space trên ZeroGPU | – | **Loại** cho FastAPI |
| Koyeb | 1 service 512 MB, 0,1 vCPU | **Bắt buộc**, giữ trước 29 USD | **Loại** |
| Fly.io | 1 USD trong 7 ngày; 5 USD/tháng sau khi thêm thẻ | Cần để dùng tiếp | **Loại** |
| Google Cloud Run | 180.000 vCPU-giây, 2 triệu request/tháng | Cần billing account; đăng ký trial phải có phương thức thanh toán | **Loại** |

- Render Free khi vượt băng thông: **tính tiền** nếu tài khoản đã có phương thức thanh toán, tạm dừng dịch vụ nếu chưa có. Vì vậy không thêm thẻ vào tài khoản này.
- **Chưa có backend công khai nào ở bảng trên đáp ứng đủ D-39** (miễn phí, không thẻ, dùng được cho thương mại).
- Postgres miễn phí của Render **hết hạn sau 30 ngày**, nên không dùng làm database chính.
- Không host nào ở bảng trên chạy được model 3–5 GB của [nghiên cứu AI local](../sprint/02_LOCAL_AI_DEEP_DIVE.md): RAM miễn phí tối đa khoảng 512 MB.
- Gói miễn phí có thể đổi bất kỳ lúc nào. Nên đóng gói backend thành ứng dụng Python chuẩn, không dùng API riêng của host.

## 9. Kiến trúc khi có AI local

| | A. Tất cả trên máy | B. Web công khai, không có AI phía server | C. AI trong trình duyệt | D. Tunnel về máy nhà |
| :--- | :--- | :--- | :--- | :--- |
| Cách chạy | FastAPI phục vụ `dist`, gọi Ollama cùng máy | Frontend tĩnh + backend miễn phí, dùng bộ luật | Cộng thêm vào B: model nhỏ bằng WASM hoặc WebGPU | Máy Owner mở ra Internet |
| AI | Đầy đủ | Không; người dùng tự sửa món | Model nhỏ, chất lượng tiếng Việt UNKNOWN | Đầy đủ |
| Chi phí | 0 đồng | 0 đồng trong hạn mức | 0 đồng cho server | 0 đồng, nhưng máy phải luôn bật |
| Điện thoại | Cần HTTPS cho PWA, xem dưới | Tốt nhất | Rủi ro cao | Được |
| Rủi ro chính | Người dùng phải cài đặt | Backend ngủ; điều khoản host | File tải lớn, thiếu RAM | Bảo mật, độ ổn định |
| Đề xuất | **Bản đầy đủ** | **Nền của bản công khai** | Tùy chọn, chờ benchmark | Chỉ demo ngắn |

**Đề xuất: một codebase, hai chế độ A và B.** Backend trả về trạng thái AI đang có hay không, giao diện hiện đúng trạng thái đó. Việc này cũng đáp ứng yêu cầu có phương án dự phòng. Ở chế độ B, không được quảng cáo là "AI-powered" (D-14). Phương án C là phần thêm vào B, không thay B; chỉ xét sau benchmark.

### A: dùng trên điện thoại

PWA chỉ cài được khi trang chạy qua HTTPS, hoặc `localhost` và `127.0.0.1` (VERIFIED, [MDN](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Making_PWAs_installable)). Điện thoại mở `http://192.168.x.x` qua Wi-Fi sẽ **không cài được**. Tailscale Serve cung cấp HTTPS chỉ trong mạng riêng, hợp để Owner thử nghiệm. Gói Personal của Tailscale là 0 đồng nhưng **chỉ cho phi thương mại**.

### C: AI trong trình duyệt

Bổ sung ngày 2026-12-24 theo yêu cầu của PO. **Chưa có kết quả đo nào của dự án**; chưa tải hay chạy model nào. "Có điều kiện" nghĩa là khả thi về lý thuyết và phải benchmark trước (D-23, P-11). Mục này không đổi kiến trúc hay D-30.

**Bản công khai không bắt buộc phải tắt AI.** Một model nhỏ có thể chạy ngay trên thiết bị người dùng, không cần paid API hay AI server. Bộ luật và sửa tay vẫn luôn phải có.

| Việc | Cách làm | Desktop | Mobile |
| :--- | :--- | :--- | :--- |
| Phân loại món mới | Embedding `multilingual-e5-small`, so với món mẫu hoặc linear head | Có điều kiện | Có điều kiện, rủi ro cao trên iPhone |
| Trích xuất dòng nào là món | Bộ luật trước; embedding chỉ xử lý dòng không chắc | Có điều kiện | Có điều kiện, rủi ro cao trên iPhone |
| Cả hai | LLM nhỏ, ví dụ Qwen3.5-0.8B qua WebGPU | Có điều kiện, chỉ ưu tiên cho trích xuất | Không phù hợp |
| Cả hai | Bộ luật và sửa tay | Khả thi | Khả thi |

**Runtime (VERIFIED):**

- [Transformers.js 4.3.2](https://github.com/huggingface/transformers.js/releases/tag/4.3.2), Apache-2.0: chạy bằng WASM hoặc WebGPU. Mặc định tải model từ Hugging Face và WASM từ jsDelivr ([mã nguồn](https://github.com/huggingface/transformers.js/blob/4.3.2/packages/transformers/src/backends/onnx.js)), nên muốn tự host phải [cấu hình lại](https://github.com/huggingface/transformers.js/blob/main/packages/transformers/src/env.js).
- ONNX Runtime Web, MIT: bản [npm](https://registry.npmjs.org/onnxruntime-web/latest) mới nhất là 1.31.1. WASM chỉ chạy đa luồng khi trang ở trạng thái `crossOriginIsolated` ([tài liệu](https://onnxruntime.ai/docs/tutorials/web/env-flags-and-session-options.html)), thường bật bằng header COOP và COEP ([MDN](https://developer.mozilla.org/en-US/docs/Web/API/Window/crossOriginIsolated)). Thiếu thì chạy một luồng.
- WebGPU theo [MDN](https://github.com/mdn/browser-compat-data/blob/main/api/GPU.json): Chrome và Edge 113+ trên Windows và macOS (Chrome Linux từ 144), Chrome Android 121+ tùy GPU, Safari macOS và iOS 26+, Firefox trên Windows và Mac Apple Silicon. Firefox Android chưa có. Phải dò tính năng lúc chạy.
- Với embedding nhỏ nên thử WASM trước: bản int8 chỉ 118 MB, bản cho WebGPU từ 205 MB.

**Model.** Dung lượng lấy từ danh sách file trên Hugging Face (VERIFIED). Điểm tiếng Việt do tác giả [VN-MTEB](https://arxiv.org/html/2507.21500v1) đo, không có tên món ăn.

| Model | License | Bản ONNX nhỏ nhất | Điểm phân loại tiếng Việt | Đánh giá |
| :--- | :--- | ---: | ---: | :--- |
| [multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small) | MIT | 118 MB | 60,27 | **Nên đo đầu tiên** |
| [paraphrase-multilingual-MiniLM-L12-v2](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) | Apache-2.0 | 118 MB | 45,57 | Đối chứng |
| [bge-m3](https://huggingface.co/Xenova/bge-m3/tree/main/onnx) | MIT | 568 MB | 69,09 | Chỉ desktop |
| [Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) | Apache-2.0 | 567 MB | Chưa có trong nguồn đã đọc | Chỉ desktop |
| [Qwen3.5-0.8B](https://huggingface.co/onnx-community/Qwen3.5-0.8B-ONNX/tree/main/onnx) | Apache-2.0 | 584 MB, phần văn bản | Chưa có | Chỉ desktop mạnh |

- **Loại vì license:** [PhoBERT v2](https://huggingface.co/vinai/phobert-base-v2) (AGPL-3.0); [bkai bi-encoder](https://huggingface.co/bkai-foundation-models/vietnamese-bi-encoder) (ghi Apache nhưng xây trên PhoBERT); NER của NlpHUST (không có license); MiniLMv2 NLI (huấn luyện trên [XNLI](https://github.com/facebookresearch/XNLI/blob/main/LICENSE), CC BY-NC).
- **Không ưu tiên:** EmbeddingGemma, vì phải chấp nhận [điều khoản riêng](https://gemma.ai/resources/terms/).
- **Rủi ro commercial của e5-small:** trọng số là MIT, nhưng có fine-tune trên [MS MARCO](https://microsoft.github.io/msmarco/), bộ dữ liệu chỉ cho nghiên cứu phi thương mại. Hệ quả pháp lý là UNKNOWN, phải làm rõ trước khi phát hành thương mại.

**RAM và mobile:**

- Một kỹ sư WebKit (tháng 3/2024) nói tiến trình của mỗi tab có giới hạn khoảng 1,5 GB trên phần lớn iPhone, có thể vượt khi máy còn nhiều RAM ([bug 268816](https://bugs.webkit.org/show_bug.cgi?id=268816)). Không tìm thấy tài liệu chính thức của Apple.
- Bên thứ ba đo với model 36 MB trên WebKit cho Linux ([issue 33516](https://github.com/microsoft/onnxruntime/issues/33516)). WebKit **18.2**: bản JSEP cần 5,6–6,0 GB, bản WASM thường 0,9–1,0 GB. WebKit **27.2**: 1,56 GB và 0,92 GB. Cùng nguồn dẫn báo cáo lỗi vẫn tái hiện trên Safari 26.6.1. Vì vậy nên thử bản WASM thường trước. Bản sửa phía ONNX Runtime nằm trong 1.32.0, chưa có trên npm. Chưa ai trong dự án đo trên iPhone.
- Ước tính cho e5-small (ESTIMATED): 0,8–0,9 GB trên Chromium desktop; 1,1–1,3 GB trên Safari, sát giới hạn.

**Tải file và quyền riêng tư:**

- Lần đầu khoảng 150 MB (ESTIMATED: model 118, tokenizer 17, WASM 15). AI phải là tùy chọn, hiện dung lượng trước khi tải, và cho dùng bộ luật ngay.
- Cloudflare giới hạn [25 MiB mỗi file](https://developers.cloudflare.com/workers/platform/limits/), nên phải chia model thành 5 phần. Hugging Face không cần chia nhưng thấy IP người dùng.
- Safari có thể xóa cache, nên không hứa "chỉ tải một lần".
- Bước AI không gửi văn bản ra ngoài. Tuy vậy menu đã xác nhận vẫn gửi tới FastAPI, nên không được viết "dữ liệu không bao giờ rời máy". Không đưa hồ sơ dị ứng vào model.
- CSP cần thêm `'wasm-unsafe-eval'`.

**Phối hợp với FastAPI (đề xuất):**

- Chuỗi dự phòng: model trên thiết bị, rồi bộ luật, rồi sửa tay. Hết thời gian hay thiếu RAM đều phải chuyển bước.
- Client gửi nhãn gợi ý, nguồn và phiên bản model. Server kiểm nhãn trong danh sách đóng và lưu là **chưa xác nhận**, vì client có thể giả dữ liệu.
- D-16 không đổi: nhãn AI, điểm cao hay việc người dùng xác nhận nhóm món **không** làm món được coi là an toàn hay đã xác minh về dị ứng.
- Chỉ dùng chữ "AI-powered" khi model thật sự chạy (D-14).

**Cần đo trước khi quyết định:** PO chốt ngưỡng trước (D-23), gồm cả dung lượng tải và tỷ lệ tab bị đóng. Dùng lại 133 case có sẵn để so bộ luật, e5-small và MiniLM trên cùng dữ liệu. Thử trên iPhone cũ và mới, Android tầm trung, laptop 8 GB RAM.

### D: tunnel

- **Cloudflare Quick Tunnel:** không cần tài khoản, nhưng chỉ để thử nghiệm: không cam kết uptime, tối đa 200 request đồng thời, không có SSE, đổi địa chỉ mỗi lần tạo.
- **Tailscale Funnel:** có trên mọi gói, đang beta, có giới hạn băng thông.
- **Rủi ro:** máy cá nhân lộ ra Internet. Tính năng import URL có thể bị lợi dụng để quét mạng nhà (SSRF), và người lạ có thể chiếm GPU. Chỉ bật trong lúc demo, có mật khẩu, không để chạy lâu dài.

### Trang HTTPS công khai gọi `http://localhost`

| Trình duyệt | Hành vi (VERIFIED) |
| :--- | :--- |
| Chrome | Hỏi quyền Local Network Access từ bản 142. Từ bản 145 tách thành `local-network` và `loopback-network`. Trang gọi phải là HTTPS; iframe khác origin bị chặn mặc định. Có thể khai `targetAddressSpace: 'loopback'` |
| Firefox desktop | Hỏi quyền, bật mặc định cho mọi người dùng từ bản 153 (2026-07-21) |
| Safari | Chặn vì coi là mixed content. [WebKit bug 171934](https://bugs.webkit.org/show_bug.cgi?id=171934) vẫn mở; bình luận tháng 3/2026 xác nhận vẫn không chạy |

Ngoài ra, `localhost` trên điện thoại là chính điện thoại đó, không phải máy tính chạy Ollama. Kiến trúc này cũng buộc backend local nhận request từ một website bên ngoài. **Không chọn.** Phương án A tránh được toàn bộ vấn đề vì frontend và API cùng origin.

## 10. Giới hạn và chưa kiểm chứng

- AI trong trình duyệt: chưa đo độ chính xác trên tên món Việt, tốc độ và RAM thật. Nhiều trang được đọc qua công cụ tóm tắt.
- Chưa cài, build hay chạy framework nào. Bundle size, tốc độ slider và Lighthouse: UNKNOWN.
- Mức quen thuộc của Claude Code và độ khó học là ESTIMATED.
- FastAPI Cloud: ý nghĩa của "internal use" với app công khai, region gần Việt Nam và lưu trữ bền là UNKNOWN.
- Render: có bị hỏi thẻ khi đăng ký từ Việt Nam không, chỉ biết khi thử. Hạn mức băng thông không có trên trang đã đọc.
- Điều khoản thương mại của Cloudflare và Netlify chưa đọc đầy đủ. Thông tin "không cần thẻ" của Vercel, Netlify và Cloudflare lấy từ bài so sánh của Render (2026-04-23), không phải trang của chính họ.
- Hey API với TypeScript 7 và OpenAPI 3.1 của dự án: chưa thử.
- Phần lớn trang web được đọc qua công cụ tóm tắt. Nên mở lại trang gốc trước khi đăng ký dịch vụ.

## 11. Nguồn

Truy cập ngày 2026-12-24.

- **Advisory:** trang `security/advisories` của các repo ở mục 2; [CVE-2026-126187](https://github.com/react/react/security/advisories), [CVE-2026-45321](https://github.com/TanStack/router/security/advisories), [CVE-2026-140097](https://github.com/vitejs/vite/security/advisories), [Orval](https://github.com/orval-labs/orval/security/advisories).
- **FastAPI:** [frontend](https://github.com/fastapi/fastapi/blob/master/docs/en/docs/tutorial/frontend.md), [generate clients](https://github.com/fastapi/fastapi/blob/master/docs/en/docs/advanced/generate-clients.md), [release notes](https://github.com/fastapi/fastapi/blob/master/docs/en/docs/release-notes.md).
- **OpenAPI client:** [hey-api issue 4525](https://github.com/hey-api/hey-api/issues/4525), [openapi-typescript README](https://github.com/openapi-ts/openapi-typescript).
- **Framework:** [Nuxt deployment](https://nuxt.com/docs/4.x/getting-started/deployment), [React Router modes](https://github.com/remix-run/react-router/blob/main/docs/start/modes.md), [Next.js PWA](https://github.com/vercel/next.js/blob/canary/docs/01-app/02-guides/progressive-web-apps.mdx).
- **Host tĩnh:** [Cloudflare static assets](https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/), [Workers limits](https://developers.cloudflare.com/workers/platform/limits/), [Pages limits](https://developers.cloudflare.com/pages/platform/limits/), [GitHub Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits), [Vercel Terms](https://vercel.com/legal/terms), [Vercel Hobby](https://vercel.com/docs/plans/hobby), [Netlify pricing](https://www.netlify.com/pricing/), [Netlify paused projects](https://docs.netlify.com/manage/billing/resume-paused-projects/).
- **Host backend:** [FastAPI Cloud pricing](https://fastapicloud.com/pricing), [FastAPI Cloud terms](https://fastapicloud.com/legal/terms), [Render free](https://render.com/docs/free), [Render so sánh free tier](https://render.com/articles/platforms-with-a-real-free-tier-for-developers-in-2026), [Render: phản hồi về thẻ](https://feedback.render.com/features/p/credit-card-information-is-required-while-your-public-offer-says-its-not), [Hugging Face Spaces](https://huggingface.co/docs/hub/spaces-overview), [Koyeb FAQ](https://www.koyeb.com/docs/faqs/pricing), [Fly.io pricing](https://docs.fly.io/about/pricing), [Cloud Run pricing](https://cloud.google.com/run/pricing), [Google Cloud Free Tier](https://docs.cloud.google.com/free/docs/free-cloud-features), [Python Workers FastAPI](https://developers.cloudflare.com/workers/languages/python/packages/fastapi/), [PythonAnywhere](https://www.pythonanywhere.com/pricing/).
- **Trình duyệt, tunnel:** [Chrome LNA](https://developer.chrome.com/blog/local-network-access), [Chrome LNA guide](https://developer.chrome.com/docs/modern-web-guidance/guides/security/local-network-access), [Chrome 145](https://developer.chrome.com/release-notes/145), [Firefox 153](https://www.firefox.com/en-US/firefox/153.0/releasenotes/), [Quick Tunnels](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/do-more-with-tunnels/trycloudflare/), [Tailscale Funnel](https://tailscale.com/kb/1223/funnel), [Tailscale Serve](https://tailscale.com/kb/1312/serve), [Tailscale pricing](https://tailscale.com/pricing).
