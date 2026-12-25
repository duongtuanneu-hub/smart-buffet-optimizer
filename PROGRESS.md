# PROGRESS

Cập nhật: 2026-12-25

**Giai đoạn hiện tại:** Phase 2B đã kết thúc, prototype đóng băng (D-47). Chuyển sang phát triển sản phẩm chính thức bằng Python, làm ở Issue và PR riêng.
**Trạng thái:** QA tự động của prototype PASS cho commit `f80b9b8`, bản mã cuối cùng. Mục tiêu thị giác 90 điểm của D-42 chưa đạt (78 và 79 ở `06d7d656`); không theo đuổi tiếp trên prototype. PR #14 chờ PO review và merge.

## Tổng quan

| Phase | Trạng thái | Evidence |
| :--- | :--- | :--- |
| 0. Project Initialization | Đã nghiệm thu | [PR #2](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/2), merge `ef42d03` |
| 1. Research, scope, sprint 1B+ | Đã merge; dùng làm dữ liệu nghiên cứu | [PR #4](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/4), merge `40e6d08` |
| Governance, scope và repo public | Đã merge; Issue #5 đã đóng | [Issue #5](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/issues/5), [PR #6](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/6), merge `1fe0210` |
| Làm sạch tài liệu công khai, phần 1 (S2, S3) | Đã merge; Issue #7 đã đóng | [Issue #7](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/issues/7), [PR #8](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/8), merge `56bd5ce` |
| Làm sạch tài liệu công khai, phần 2 (S4, S5, S6) | Đã merge; Issue #9 đã đóng | [Issue #9](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/issues/9), [PR #10](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/10), merge `ee671a3` |
| 2A. Nghiên cứu công nghệ UI/UX | Đã nghiệm thu; Issue #11 đã đóng | [PR #12](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/12), merge `42dd42f` |
| 2B. Interactive prototypes | Kết thúc, đóng băng (D-47); QA tự động PASS; trạng thái merge xem trên PR liên kết với Issue | [Issue #13](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/issues/13), [prototypes](prototypes/README.md) |
| 2. API Spec, kiến trúc, UX | Chưa có bản được PO duyệt (P-09, P-15, P-28) | – |
| 3. Phát triển Python | Bắt đầu theo D-47, tách khỏi PR #14 | – |

## Checkpoint Phase 2B

| Phần | Trạng thái |
| :--- | :--- |
| Dữ liệu, engine mô phỏng, trạng thái phiên (`prototypes/shared`) | Engine tính giá trị, khoảng, điểm hòa vốn và kết luận riêng cho từng phong cách ăn (D-46). PASS ở `20261225-113724` |
| Portal, selftest, runner | Selftest 388 lượt. Runner thêm 120 lượt riêng cho D và 31 phép thử đổi phong cách ăn |
| Concept A, B, C | Đủ 8 màn hình mỗi concept; PASS ở `20261225-113724` |
| Concept D | Một màn Kết quả, 24 ảnh chụp có giấy phép, 4 món dùng đĩa trống. PASS ở `20261225-113724`, gồm chỗ chọn phong cách ăn. Chưa ảnh nào đạt trọn [chuẩn hình ảnh](docs/design/FOOD_ART_DIRECTION.md) |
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

1. PO review và merge PR #14. PO gửi nội dung bốn quyết định P-40 và mô tả Premium Minimalism (P-37).
2. Viết lõi Python: domain, engine, dữ liệu mẫu, luồng chạy từ đầu đến cuối. Sau đó PO quyết định stack giao diện (P-28), mức dùng ảnh và landing page (P-39).
3. PO quyết định bảo vệ `main` (R19), secret scanning (S1), license (**P-36**), **P-14**, **P-29**, kiến trúc và database (**P-09**).
4. Ước lượng lại, rồi PO mới chốt **P-08** và **P-30**.

Technical debt: nhánh `docs/1-phase-0-acceptance`, `docs/3-phase-1-consolidation`, `docs/5-product-governance-scope`, `docs/7-public-docs-cleanup`, `docs/9-historical-docs-cleanup` và `docs/11-ui-ux-technology-research` đã merge, có thể xóa.
