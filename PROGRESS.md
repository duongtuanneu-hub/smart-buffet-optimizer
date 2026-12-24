# PROGRESS

Cập nhật: 2026-12-24

**Giai đoạn hiện tại:** Phase 2A, nghiên cứu công nghệ UI/UX (PO cho phép ngày 2026-12-24, chỉ trong phạm vi nghiên cứu và đề xuất).
**Trạng thái:** PO đã chốt governance (D-26 đến D-29), scope (D-30 đến D-35), repository public (D-36), làm sạch tài liệu (D-37), định hướng Premium UI/UX (D-38) và điều kiện chọn công nghệ (D-39). Chưa có source code ứng dụng. **Phần còn lại của Phase 2 chưa bắt đầu và chỉ bắt đầu khi PO cho phép.**

## Tổng quan

| Phase | Trạng thái | Evidence |
| :--- | :--- | :--- |
| 0. Project Initialization | Đã nghiệm thu | [PR #2](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/2), merge `ef42d03` |
| 1. Research, scope, sprint 1B+ | Đã merge; dùng làm dữ liệu nghiên cứu | [PR #4](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/4), merge `40e6d08` |
| Governance, scope và repo public | Đã merge; Issue #5 đã đóng | [Issue #5](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/issues/5), [PR #6](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/6), merge `1fe0210` |
| Làm sạch tài liệu công khai, phần 1 (S2, S3) | Đã merge; Issue #7 đã đóng | [Issue #7](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/issues/7), [PR #8](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/8), merge `56bd5ce` |
| Làm sạch tài liệu công khai, phần 2 (S4, S5, S6) | Đã merge; Issue #9 đã đóng | [Issue #9](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/issues/9), [PR #10](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/10), merge `ee671a3` |
| 2A. Nghiên cứu công nghệ UI/UX | Nghiên cứu xong **một phần**: audit tĩnh hai design skill còn PARTIAL. Chờ PO review; trạng thái merge xem trên PR liên kết với Issue | [Issue #11](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/issues/11), [Executive Summary](docs/design-research/10_EXECUTIVE_SUMMARY.md) |
| 2. Thiết kế: API Spec, kiến trúc, UX | Chưa bắt đầu | – |

## Đã có sẵn

- [Product Requirements](docs/00_PRODUCT_REQUIREMENTS.md) có dẫn Decision ID và [Developer Environment Guide](docs/02_DEVELOPER_ENVIRONMENT_GUIDE.md). S2 đến S6 đã xử lý ở bản hiện hành; bản cũ vẫn còn trong lịch sử Git.
- 133 case thử AI, 54 test vector, 30 dòng giá, dữ liệu demo.
- Nháp API, business rules và test catalog. Phải cập nhật theo D-30 đến D-35 trước khi dùng.

**Chưa đo:** model AI, tải website bằng code, giao diện, deployment, giờ làm thực tế.

## Blockers

| ID | Nội dung | Phân loại |
| :--- | :--- | :--- |
| B-01 | Sandbox không cho Claude ghi vào `.git` | Phần lớn đã hết: tạo nhánh, commit và push chạy được (evidence: PR #6). Còn `.git/config` bị chặn, nên Claude không đặt được upstream cho nhánh. Không ảnh hưởng tới push |
| B-02, B-03 | Xác nhận và biểu mẫu từ bên ngoài | Obsolete (D-26, D-27) |
| B-04 | Claude không cài được dependency và không gọi được localhost | Still pending (P-14). Chặn việc chạy ứng dụng và benchmark AI, không chặn thiết kế |
| B-05 | Hai lệnh đọc nhóm script phụ của `ui-ux-pro-max` bị từ chối, hệ thống không nêu lý do. PO đã cho phép đọc mã công khai của hai design skill; phần còn lại đọc được | Còn mở, không chặn việc khác. Chỉ cần xử lý nếu PO muốn dùng cả plugin (P-38) |

## Rủi ro lớn nhất

1. AI có thể không đạt chất lượng hoặc không hơn bộ luật đơn giản.
2. Kết luận sai khi thiếu giá, sai loại hàng hoặc sai khối lượng phần.
3. Gợi ý nhầm món gây dị ứng sau khi AI phân loại hoặc sau khi sửa món.
4. AI local có thể không chạy được trên free hosting.
5. Estimate cũ chưa tính frontend hoàn chỉnh và deployment.
6. Chưa có backend host miễn phí nào đáp ứng đủ D-39 cho sản phẩm thương mại (P-29).
7. Repo public: nội dung đã push coi như công khai vĩnh viễn. `main` chưa được GitHub bảo vệ (R19 ở [Open Findings](docs/planning/13_OPEN_FINDINGS.md)).

## Việc tiếp theo

1. PO review PR của Issue #11: chọn stack (P-28), hướng thiết kế (P-37), design skills (P-38), ảnh và landing page (P-39).
2. PO quyết định cấu hình bảo vệ `main` (R19), secret scanning (S1) và license (P-36); chi tiết ở [Open Findings](docs/planning/13_OPEN_FINDINGS.md).
3. PO chọn cách phối hợp khi Claude không chạy được ứng dụng (P-14) và quyết định có cho phép phần tiếp theo của Phase 2 không, gồm spike ở [Recommended Tech Stack](docs/design-research/08_RECOMMENDED_TECH_STACK.md), mục 6.
4. PO nêu định hướng cho P-29. Chưa thấy backend host miễn phí nào chắc chắn dùng được cho thương mại. AI trong trình duyệt khả thi về lý thuyết nhưng chưa đo; muốn benchmark thì PO chốt ngưỡng trước (P-11, D-23).
5. Ước lượng lại, rồi PO mới chốt P-08 và P-30.

Technical debt: nhánh `docs/1-phase-0-acceptance`, `docs/3-phase-1-consolidation`, `docs/5-product-governance-scope`, `docs/7-public-docs-cleanup` và `docs/9-historical-docs-cleanup` đã merge, có thể xóa.
