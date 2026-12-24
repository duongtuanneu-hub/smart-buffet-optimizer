# 10 – Executive Summary: Phase 2A

Ngày 2026-12-24. Nghiên cứu trên tài liệu và mã nguồn công khai. **Chưa cài, chạy hay đo công cụ nào.** Đề xuất là của AI, chờ Product Owner (PO) quyết định. Phần đã được PO chốt ghi rõ Decision ID.

**Trạng thái: READY FOR PRODUCT OWNER REVIEW.** Audit của `ui-ux-pro-max` và `impeccable` vẫn là **PARTIAL**, nhưng không còn là blocker vì PO đã quyết định không cài hai skill này (D-40).

## 1. Kết luận chính

**PO đã chốt:** phương án H, Custom Design System (D-40). Gồm `frontend-design` làm skill chính, `DESIGN.md` riêng, custom subagent review UI/UX, định hướng Playwright và axe-core. Hai skill kia chỉ để tham khảo. Chưa thêm thành phần nào vào repo. Chi tiết và workflow dự kiến: [01](01_DESIGN_SKILLS_AUDIT.md), mục 4.3.

**AI kết luận và đề xuất:**

1. **Stack đề xuất: B, Balanced Premium.** React, Vite, TypeScript, build tĩnh do FastAPI phục vụ; shadcn/ui trên Base UI; Tailwind 4; Recharts cho một biểu đồ; Motion khi cần.
2. **Hướng thiết kế đề xuất: Cân Đồng Hồ.** Kim cân là số gram ăn được, vạch vàng là điểm hoà vốn ở kịch bản cơ sở.
3. **Không cần Next.js hay server Node.** Phần tính toán nằm ở FastAPI.
4. **AI trên bản công khai chưa chốt** (P-11, P-29). Bản đầy đủ với model lớn chỉ chạy trên máy người dùng. Bản công khai luôn phải chạy được bằng bộ luật và sửa tay; AI trong trình duyệt khả thi về lý thuyết, có điều kiện trên desktop, rủi ro cao trên mobile, **chưa có kết quả đo**.
5. **Chưa có backend host miễn phí nào đáp ứng đủ D-39 cho sản phẩm thương mại.** Đây là rủi ro lớn nhất còn mở (P-29).

## 2. Đã khảo sát

94 repository: 71 đánh giá chính, 23 xem nhẹ. Danh sách ở [checkpoint](RESEARCH_PROGRESS.md).

**10 repo phù hợp nhất,** xếp theo vai trò trong Stack B. Điểm chỉ so được trong cùng nhóm, nên không dùng để xếp hạng chung.

| Repo | Vai trò | License | Điểm trong nhóm |
| :--- | :--- | :--- | :--- |
| [react/react](https://github.com/react/react) và [vitejs/vite](https://github.com/vitejs/vite) | Framework và build (2 repo) | MIT | 84 (React + Vite) |
| [shadcn-ui/ui](https://github.com/shadcn-ui/ui) và [mui/base-ui](https://github.com/mui/base-ui) | Component và phần nền (2 repo) | MIT | 85 (shadcn + Base UI) |
| [tailwindlabs/tailwindcss](https://github.com/tailwindlabs/tailwindcss) | Styling, token | MIT | Không chấm |
| [recharts/recharts](https://github.com/recharts/recharts) | Đường cong giá trị theo sức ăn | MIT | 82 |
| [motiondivision/motion](https://github.com/motiondivision/motion) | Animation khi CSS không đủ | MIT | 83 |
| [microsoft/playwright](https://github.com/microsoft/playwright) | Test và ảnh chụp giao diện | Apache-2.0 | 88 |
| [dequelabs/axe-core](https://github.com/dequelabs/axe-core) | Kiểm tra accessibility, chỉ khi test | MPL-2.0 | 85 |
| [anthropics/skills](https://github.com/anthropics/skills) | Skill `frontend-design` | Apache-2.0 | 81 |

Ngay sau: vite-plugin-pwa (82), Lucide (82), quy tắc review giao diện của Vercel (82).

**Ba repo bắt buộc:** shadcn/ui được AI đề xuất, chờ P-28. `ui-ux-pro-max` và `impeccable` **không cài**, chỉ làm nguồn tham khảo (D-40). Không thấy mã độc trong phần đã đọc, nhưng cài đầy đủ có rủi ro HIGH. So sánh các tổ hợp: [01](01_DESIGN_SKILLS_AUDIT.md), mục 4.1.

## 3. Ba stack

| | A. Lean | **B. Balanced Premium** | C. Maximum Premium |
| :--- | :--- | :--- | :--- |
| Khác biệt | CSS, SVG tự viết, manifest | Thêm Motion, Recharts, PWA, ảnh, TanStack | Thêm visx, Storybook, landing Astro |
| Gói việc (ESTIMATED) | 10 | 14 | 19 |
| Rủi ro chính | Thiếu một phần D-38 | Dung lượng, supply chain npm | Dàn trải, tốn công bảo trì |
| Điểm | 77 | **83** | 76 |

B chỉ hơn A 6 điểm, và chênh dưới 5 điểm đã là nhiễu. Cách đi an toàn: **bắt đầu từ lõi của A, thêm phần của B khi thử nghiệm đạt**. Vue + Vite (81) là phương án thay thế thật sự cho React (84). Chi tiết: [08](08_RECOMMENDED_TECH_STACK.md).

## 4. Ba hướng thiết kế

| Hướng | Điểm mạnh | Rủi ro |
| :--- | :--- | :--- |
| Men Ngọc (premium culinary) | Gợi món ăn | Phụ thuộc ảnh đẹp, dễ giống website nhà hàng |
| Đường Hoà Vốn (data-driven) | Rõ, nhẹ, dễ bảo trì | Dễ giống dashboard SaaS |
| **Cân Đồng Hồ** | Khác biệt, giải thích hoà vốn không cần đọc biểu đồ | Dễ thành đồ trang trí, chưa thử với người dùng |

Bảng màu, font và layout: [07](07_DESIGN_DIRECTIONS.md).

## 5. Bảo mật và license

- **Không dùng:** GSAP (license độc quyền), React Bits và Animate UI (Commons Clause), Aceternity UI (cấm phân phối lại source), Vaul (ngừng bảo trì), ảnh từ website nhà hàng.
- **npm:** ngày 2026-05-11, 42 package `@tanstack/*` bị chèn mã độc, gồm router mà Stack B dùng. Đã vá. Cần lockfile, ghim version, chờ 7 ngày, chặn install script.
- **shadcn:** chỉ dùng registry chính thức. Skill của họ tự chạy `npx shadcn@latest` không ghim version.
- **Hosting:** Vercel Hobby cấm thương mại. Hugging Face Docker Space cần gói trả phí. Koyeb, Fly.io và Cloud Run cần thẻ hoặc billing account.
- **Dị ứng:** không cache, không dùng xanh lá hay dấu tích, luôn ghi "chưa xác minh, đã loại".

Chi tiết: [06](06_SECURITY_LICENSE_AUDIT.md).

## 6. Đã và chưa kiểm chứng

| Đã kiểm chứng | Chưa kiểm chứng |
| :--- | :--- |
| License của 60 repo, đọc từ file gốc | Phần mã chưa đọc của `impeccable` và `ui-ux-pro-max` (không audit tiếp, D-40) |
| 43 khẳng định được verifier độc lập kiểm lại: 37 đúng, 5 đúng một phần, 0 sai, 1 không kiểm được. Vòng 2: 25 nhóm, 18 đúng, 6 đúng một phần, 0 sai, 1 không kiểm được | Hiệu năng, bundle size thật, độ mượt của slider |
| Font có subset tiếng Việt theo metadata của Google Fonts | Dấu tiếng Việt và số đều cột khi hiển thị |
| Contrast của 44 cặp màu | Accessibility với VoiceOver, TalkBack |
| Dung lượng và license của model chạy trong trình duyệt | Độ chính xác, tốc độ và RAM của AI trong trình duyệt |
| Điều khoản hosting chính, một phần đọc qua công cụ tóm tắt | License của dependency gián tiếp |

Verifier là subagent AI, không thay việc duyệt của PO. Vòng 1: **PARTIAL**, 16 finding. Vòng 2 trên bản đã sửa: 15/16 đã xử lý, F-01 còn sót một chỗ, thêm 11 finding mới (0 High, 4 Medium, 7 Low). Tất cả đã sửa và được kiểm lại: **PASS**, trừ hai lỗi Low cuối do người viết tự sửa. Xem [09](09_INDEPENDENT_VERIFICATION.md), mục 7.

## 7. PO cần quyết định

P-38 đã được giải quyết bởi D-40. Các mục sau vẫn mở:

| Mục | Câu hỏi | Đề xuất của AI |
| :--- | :--- | :--- |
| P-28 | Chọn stack nào | B, đi từ lõi của A; chốt sau spike |
| P-37 | Hướng thiết kế nào | Cân Đồng Hồ; dự phòng Đường Hoà Vốn |
| P-29 | Bản công khai chạy ở đâu | Làm bản local trước; hỏi rõ điều khoản FastAPI Cloud |
| P-11 | Có benchmark AI trong trình duyệt không, với ngưỡng nào | Có, sau khi PO chốt ngưỡng; bắt đầu bằng `multilingual-e5-small` |
| P-14 | Ai chạy ứng dụng và test | PO chạy một lệnh, Claude đọc ảnh và báo cáo; hoặc GitHub Actions |
| P-39 | Ảnh món và landing page | 20–40 ảnh theo nhóm món, landing trong app |
| P-19 | Có lưu hồ sơ dị ứng không | Chưa chốt thì chỉ giữ trong bộ nhớ |
| – | Có cho phép spike một màn hình không | Có, vì đây là cách duy nhất để có số đo thật |
