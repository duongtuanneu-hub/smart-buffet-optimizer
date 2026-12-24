# Phase 2A – Progress checkpoint

Cập nhật: 2026-12-24. Issue: [#11](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/issues/11). Branch: `docs/11-ui-ux-technology-research`.

## Completed

| Nhóm | File | Trạng thái |
| :--- | :--- | :--- |
| Design skills | [01](01_DESIGN_SKILLS_AUDIT.md) | **PARTIAL**: chưa đọc mã nguồn `impeccable` và `ui-ux-pro-max` (BLOCKED) |
| Frontend framework, hosting | [02](02_FRONTEND_FRAMEWORK_COMPARISON.md) | Xong |
| Component, animation, token | [03](03_UI_COMPONENTS_AND_ANIMATION.md) | Xong |
| Data visualization | [04](04_DATA_VISUALIZATION.md) | Xong |
| Mobile, accessibility, PWA, testing | [05](05_MOBILE_ACCESSIBILITY_PWA.md) | Xong |
| Security, license, assets | [06](06_SECURITY_LICENSE_AUDIT.md) | Xong |
| Design directions | [07](07_DESIGN_DIRECTIONS.md) | Xong |
| Recommended stack | [08](08_RECOMMENDED_TECH_STACK.md) | Xong |
| Independent verification | [09](09_INDEPENDENT_VERIFICATION.md) | Một vòng: PARTIAL, 16 finding. Đã sửa, chưa verify lại |
| Executive summary | [10](10_EXECUTIVE_SUMMARY.md) | Xong |

## Pending

- PO review PR và quyết định P-14, P-28, P-29, P-37, P-38, P-39.
- Đọc mã nguồn hai design skill, nếu PO cho phép.
- Spike ở [08](08_RECOMMENDED_TECH_STACK.md), mục 6, nếu PO cho phép.

## Evidence đã xác minh

- License: đọc file LICENSE (hoặc điều khoản license) của 60 repo qua GitHub API, ngày 2026-12-24.
- Verifier kiểm lại 43 khẳng định từ nguồn gốc: 37 CONFIRMED, 5 PARTLY, 0 WRONG, 1 NOT VERIFIABLE.
- Số học của mọi bảng điểm và contrast của 44 cặp màu đã được tính lại.
- **Không có** benchmark, cài đặt hay prototype nào.

## Repository đã khảo sát: 94

**Đánh giá chính (69):** đọc README, docs, license hoặc source liên quan.

- Design skill: anthropics/skills, vercel-labs/agent-skills, vercel-labs/web-interface-guidelines, Leonxlnx/taste-skill, google-labs-code/design.md, Nutlope/hallmark
- Framework, API: react/react, vitejs/vite, vercel/next.js, vuejs/core, nuxt/nuxt, sveltejs/kit, sveltejs/svelte, withastro/astro, remix-run/react-router, TanStack/router, TanStack/query, fastapi/fastapi, fastapi/full-stack-fastapi-template, hey-api/hey-api, openapi-ts/openapi-typescript, orval-labs/orval, tailwindlabs/tailwindcss, mlc-ai/web-llm, huggingface/transformers.js
- Component, animation: shadcn-ui/ui, radix-ui/primitives, mui/base-ui, mantinedev/mantine, heroui-inc/heroui, saadeghi/daisyui, magicuidesign/magicui, DavidHDev/react-bits, adobe/react-spectrum, emilkowalski/vaul, motiondivision/motion, greensock/GSAP, juliangarnier/anime, formkit/auto-animate, pmndrs/react-spring, imskyleen/animate-ui
- Chart: recharts/recharts, apache/echarts, airbnb/visx, TanStack/charts, chartjs/Chart.js, f5/unovis, plouc/nivo, observablehq/plot, leeoniya/uPlot
- PWA, test: vite-pwa/vite-plugin-pwa, GoogleChrome/workbox, serwist/serwist, microsoft/playwright, microsoft/playwright-cli, microsoft/playwright-mcp, ChromeDevTools/chrome-devtools-mcp, storybookjs/storybook, storybookjs/mcp, dequelabs/axe-core, dequelabs/axe-core-npm, GoogleChrome/lighthouse, GoogleChrome/lighthouse-ci, vitest-dev/vitest, garris/BackstopJS
- Icon, font: lucide-icons/lucide, phosphor-icons/core, tabler/tabler-icons, google/fonts

**Xem nhẹ (25):** chỉ license, README, metadata hoặc cây thư mục.

- pbakaus/impeccable, nextlevelbuilder/ui-ux-pro-max-skill, anthropics/claude-code, anthropics/claude-plugins-official, upstash/context7
- chakra-ui/ark, chakra-ui/park-ui, cosscom/ui, tremorlabs/tremor, ibelick/motion-primitives, unovue/shadcn-vue, unovue/reka-ui, nuxt/ui, huntabyte/shadcn-svelte, huntabyte/bits-ui, LottieFiles/dotlottie-web, rive-app/rive-react
- d3/d3, techniq/layerchart, vega/vega-lite
- fontsource/fontsource, lovell/sharp, lovell/sharp-libvips, JonasKruckenberg/imagetools, nuxt/telemetry

Không tính các repo chỉ xem metadata, ví dụ style-dictionary, react-vis, vanilla-extract, react-hook-form.

## Việc tiếp theo

Chờ PO. Không tự bắt đầu phase tiếp theo.
