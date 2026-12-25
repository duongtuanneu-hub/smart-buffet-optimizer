# PROGRESS

Cập nhật: 2026-12-25

**Giai đoạn hiện tại:** Phase 2B, interactive prototypes (D-41, D-42, D-43). Quy tắc chung cho nhiều AI: D-44. Nguồn ảnh món: D-45. Kết luận riêng theo phong cách ăn: D-46.
**Trạng thái:** Đủ ba concept A, B, C (8 màn hình) và Concept D (một màn Kết quả, đã thiết kế lại với font nhúng và ảnh có giấy phép). QA tự động PASS cho commit `06d7d656`. Sau đó engine và cả bốn concept đổi theo D-46 nên **bản hiện tại NOT VERIFIED**. Hai reviewer AI độc lập chấm D ở `06d7d656` **78 và 79/100**; mục tiêu 90 của D-42 chưa đạt. Chưa có source code ứng dụng. **Phần thiết kế API, kiến trúc của Phase 2 chưa bắt đầu và chỉ bắt đầu khi PO cho phép.**

## Tổng quan

| Phase | Trạng thái | Evidence |
| :--- | :--- | :--- |
| 0. Project Initialization | Đã nghiệm thu | [PR #2](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/2), merge `ef42d03` |
| 1. Research, scope, sprint 1B+ | Đã merge; dùng làm dữ liệu nghiên cứu | [PR #4](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/4), merge `40e6d08` |
| Governance, scope và repo public | Đã merge; Issue #5 đã đóng | [Issue #5](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/issues/5), [PR #6](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/6), merge `1fe0210` |
| Làm sạch tài liệu công khai, phần 1 (S2, S3) | Đã merge; Issue #7 đã đóng | [Issue #7](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/issues/7), [PR #8](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/8), merge `56bd5ce` |
| Làm sạch tài liệu công khai, phần 2 (S4, S5, S6) | Đã merge; Issue #9 đã đóng | [Issue #9](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/issues/9), [PR #10](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/10), merge `ee671a3` |
| 2A. Nghiên cứu công nghệ UI/UX | Đã nghiệm thu; Issue #11 đã đóng | [PR #12](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/12), merge `42dd42f` |
| 2B. Interactive prototypes | QA tự động PASS; chờ PO xem và chọn hướng (P-37); trạng thái merge xem trên PR liên kết với Issue | [Issue #13](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/issues/13), [prototypes](prototypes/README.md) |
| 2. Thiết kế: API Spec, kiến trúc, UX | Chưa bắt đầu | – |

## Checkpoint Phase 2B

| Phần | Trạng thái |
| :--- | :--- |
| Dữ liệu, engine mô phỏng, trạng thái phiên (`prototypes/shared`) | Engine tính giá trị, khoảng, điểm hòa vốn và kết luận riêng cho từng phong cách ăn (D-46). NOT VERIFIED trong trình duyệt |
| Portal, selftest, runner | Selftest 388 lượt. Runner thêm 120 lượt riêng cho D và 31 phép thử đổi phong cách ăn |
| Concept A, B, C | Đủ 8 màn hình mỗi concept; PASS ở `20261225-095911`, sau đó đổi theo D-46 |
| Concept D | Một màn Kết quả, 24 ảnh chụp có giấy phép, 4 món dùng đĩa trống. Hệ thống ảnh PASS ở `20261225-095911`. Chỗ chọn phong cách ăn mới thêm chưa chạy thật. Chưa ảnh nào đạt trọn [chuẩn hình ảnh](docs/design/FOOD_ART_DIRECTION.md) |
| Independent review | Mười một vòng. [REVIEW](prototypes/qa/REVIEW.md), [TEST_RESULTS](prototypes/qa/TEST_RESULTS.md), [VISUAL_AUDIT](prototypes/qa/VISUAL_AUDIT.md) |
| Pull Request | Liên kết với Issue #13 |

## Đã có sẵn

- [Product Requirements](docs/00_PRODUCT_REQUIREMENTS.md) có dẫn Decision ID và [Developer Environment Guide](docs/02_DEVELOPER_ENVIRONMENT_GUIDE.md). S2 đến S6 đã xử lý ở bản hiện hành; bản cũ vẫn còn trong lịch sử Git.
- 133 case thử AI, 54 test vector, 30 dòng giá, dữ liệu demo.
- Nháp API, business rules và test catalog. Phải cập nhật theo D-30 đến D-35 trước khi dùng.

**Chưa đo / NOT VERIFIED:** model AI, tải website bằng code, Safari/Firefox/Windows/điện thoại thật, screen reader thật, kéo thả bằng tay, deployment, giờ làm thực tế.

## Blockers

| ID | Nội dung | Phân loại |
| :--- | :--- | :--- |
| B-01 | Sandbox của Claude Code chặn ghi `.git/config` | Giữ nguyên cho Claude Code; không ảnh hưởng nhánh/commit |
| B-02, B-03 | Xác nhận và biểu mẫu từ bên ngoài | Obsolete (D-26, D-27) |
| B-04 | Claude Code không chạy được trình duyệt headless hay Node, không cài được dependency, không gọi được localhost | Chờ P-14. Ở Phase 2B, PO chạy một lệnh runner, Claude đọc báo cáo và ảnh trong workspace |
| B-05 | Chưa đọc hết mã nguồn `ui-ux-pro-max` và `impeccable` | Không còn là blocker: PO quyết định không cài (D-40) |

## Rủi ro lớn nhất

1. AI có thể không đạt chất lượng hoặc không hơn bộ luật đơn giản.
2. Kết luận sai khi thiếu giá, sai loại hàng hoặc sai khối lượng phần.
3. Gợi ý nhầm món gây dị ứng sau khi AI phân loại hoặc sau khi sửa món.
4. AI local có thể không chạy được trên free hosting.
5. Estimate cũ chưa tính frontend hoàn chỉnh và deployment.
6. Chưa có backend host miễn phí nào đáp ứng đủ D-39 cho sản phẩm thương mại (P-29).
7. Repo public: nội dung đã push coi như công khai vĩnh viễn. `main` chưa được GitHub bảo vệ (R19 ở [Open Findings](docs/planning/13_OPEN_FINDINGS.md)).

## Việc tiếp theo

1. PO chạy lại QA cho D-46, agent đọc báo cáo và xem ảnh. PO trả lời P-40. Ảnh món xử lý riêng sau: PO tạo thử 4 ảnh theo [prompt](docs/design/FOOD_IMAGE_PROMPTS.md), agent duyệt, rồi làm 24 ảnh còn lại. Sau đó chấm lại Concept D.
2. PO xem bốn concept và quyết định hướng thiết kế (P-37), stack (P-28), mức dùng ảnh và landing page (P-39). Ba điểm dùng chung còn chờ ở [REVIEW](prototypes/qa/REVIEW.md), vòng 7.
3. PO quyết định bảo vệ `main` (R19), secret scanning (S1), license (**P-36**), **P-14**, **P-29**, và cho phép bắt đầu Phase 2 (gồm spike ở [Recommended Tech Stack](docs/design-research/08_RECOMMENDED_TECH_STACK.md), mục 6).
4. Ước lượng lại, rồi PO mới chốt **P-08** và **P-30**.

Technical debt: nhánh `docs/1-phase-0-acceptance`, `docs/3-phase-1-consolidation`, `docs/5-product-governance-scope`, `docs/7-public-docs-cleanup`, `docs/9-historical-docs-cleanup` và `docs/11-ui-ux-technology-research` đã merge, có thể xóa.
