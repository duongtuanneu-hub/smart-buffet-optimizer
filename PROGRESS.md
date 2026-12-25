# PROGRESS

Cập nhật: 2026-12-25

**Giai đoạn hiện tại:** Phase 2B đã kết thúc, prototype đóng băng (D-47). Đang ở Phase 3: phát triển sản phẩm chính thức bằng Python, Issue #15 và #17.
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
| 2. API Spec, kiến trúc, UX | Kiến trúc và API đã duyệt (D-53 đến D-60). Giao diện chờ P-28, P-37 | [Kiến trúc và API](docs/03_ARCHITECTURE_AND_API_PROPOSAL.md) |
| 3. Phát triển Python | Backend chạy từ đầu đến cuối qua API và dòng lệnh, chờ PO review | [PR #16](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/16) (lõi), [PR #18](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/18) (API, SQLite), [backend](backend/README.md) |

## Checkpoint Phase 3

| Phần | Trạng thái |
| :--- | :--- |
| Domain, tối ưu ba phong cách ăn, kết luận, khoảng giá trị, điểm hòa vốn ổn định và đầu tiên (D-48) | Xong, có test |
| Mặc định Cân bằng, kèm Giá trị cao nhất để đối chiếu (D-49); sao cho từng món (D-50) | Xong, có test |
| Thử từng món chưa xác minh dị ứng, xếp lại câu hỏi sau mỗi câu trả lời (D-51) | Xong, có test |
| So sánh hạng vé, thử thay đổi, câu hỏi cho nhà hàng, giải thích | Xong, có test |
| Loại món theo dị ứng, mặc định từ chối (D-16) | Xong, có test. Món thuộc nhóm giáp xác, nhuyễn thể, cá luôn được coi là có chất đó, kể cả khi có câu trả lời ngược lại; PO xác nhận cùng P-17 (BR-29) |
| Import CSV có xem trước; nhập trùng thì báo, không tự ghi đè (D-57) | Xong, có test |
| Lưu bằng SQLite, migration theo phiên bản, seed chạy lại được (D-53) | Xong, có test |
| 14 endpoint `/api/v1`, chỉ nhận kết nối từ máy này (D-55, D-56) | Xong, có test |
| Demo 14 bước chạy tự động | Xong, chạy trong CI |
| CI: test trên Python 3.11 đến 3.14, lint, kiểu dữ liệu, lỗ hổng thư viện | Xong |
| Tốc độ với thực đơn lớn | Xong, số đo ở [backend/README.md](backend/README.md) |
| Giao diện web, đọc văn bản và URL, AI | Chưa làm: chờ P-11, P-12, P-28 |
| Tham số của bộ tính (`engine/policy.py`) | Giá trị tạm (D-60); chờ P-10, P-17, P-31. Phong cách mặc định đã chốt ở D-49 |

**Test:** lõi (PR #16) 112 test PASS tại `88deabc` trên Python 3.11 và 3.14. Backend (PR #18) 200 test PASS tại `158ccc1` trên Python 3.11 đến 3.14, kèm demo, server thật, `/docs`, lint, kiểu dữ liệu và lỗ hổng thư viện: [CI run 51756535867](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/actions/runs/51756535867).

**Lần chạy FAIL:** CI đầu tiên trên `03b3c65` FAIL cả 5 job. Phần lớn là định dạng, kiểu dữ liệu và một test sai kỳ vọng; có một lỗi thật là nhiều tiến trình cùng tạo database thì báo bận. Đã sửa ở `851dffd`. Job lint trên `3d56583` cũng FAIL vì định dạng, đã sửa ở `99e485b`.

**Review độc lập (của AI, không thay việc duyệt của PO):** lõi qua bốn vòng ở PR #16. Backend có hai review trên `851dffd`: một lỗi nặng, năm lỗi vừa. Lỗi nặng: với Giá trị cao nhất, vé đang lỗ có thể được kết luận "nghiêng về đáng" khi có món phần rất lớn; đã sửa. Không tìm thấy cách nào để món đã biết có chất gây dị ứng được gợi ý. Review lại bản sửa trên `99e485b` không thấy kết luận sai, có thêm một lỗi vừa về khóa database, đã sửa ở `efc5388`; bản sửa này có test nhưng chưa được review lại.

**NOT VERIFIED:** Windows, nhiều người dùng cùng lúc (load test), khả năng bắt lỗi của bộ test (mutation testing), cài đặt trên chính máy PO.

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
| B-04 | Claude Code không chạy được trình duyệt headless hay Node, không cài được dependency, không gọi được localhost | Phần API chạy trên GitHub Actions (D-54). Ở Phase 2B, PO chạy một lệnh runner, Claude đọc báo cáo và ảnh trong workspace |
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

1. PO review và merge theo thứ tự PR #14, #16, #18. Sau mỗi lần merge, đổi base của PR kế tiếp sang `main`.
2. PO quyết định stack giao diện (P-28), hướng thị giác (P-37), mức dùng ảnh và landing page (P-39), để làm giao diện web trên API này.
3. PO quyết định bảo vệ `main` (R19), secret scanning (S1), license (**P-36**), **P-29**, tham số của bộ tính (**P-10**, **P-17**).
4. Ước lượng lại, rồi PO mới chốt **P-08** và **P-30**.

Technical debt: nhánh `docs/1-phase-0-acceptance`, `docs/3-phase-1-consolidation`, `docs/5-product-governance-scope`, `docs/7-public-docs-cleanup`, `docs/9-historical-docs-cleanup` và `docs/11-ui-ux-technology-research` đã merge, có thể xóa.
