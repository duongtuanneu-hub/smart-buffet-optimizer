# PROGRESS

Cập nhật: 2026-12-25

**Giai đoạn hiện tại:** Phase 2B đã kết thúc, prototype đóng băng (D-47). Đang ở Phase 3: phát triển sản phẩm chính thức bằng Python, Issue #15.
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
| 2. API Spec, kiến trúc, UX | Có đề xuất kiến trúc và API, chờ PO duyệt (P-09, P-14, P-15, P-19). Giao diện chờ P-28 | [Đề xuất](docs/03_ARCHITECTURE_AND_API_PROPOSAL.md) |
| 3. Phát triển Python | Lõi chạy từ đầu đến cuối qua dòng lệnh | [Issue #15](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/issues/15), [backend](backend/README.md) |

## Checkpoint Phase 3

| Phần | Trạng thái |
| :--- | :--- |
| Domain, tối ưu ba phong cách ăn, kết luận, khoảng giá trị, điểm hòa vốn ổn định và đầu tiên (D-48) | Xong, có test |
| Mặc định Cân bằng, kèm Giá trị cao nhất để đối chiếu (D-49); sao cho từng món (D-50) | Xong, có test |
| Thử từng món chưa xác minh dị ứng, xếp lại câu hỏi sau mỗi câu trả lời (D-51) | Xong, có test |
| So sánh hạng vé, thử thay đổi, câu hỏi cho nhà hàng, giải thích | Xong, có test |
| Loại món theo dị ứng, mặc định từ chối (D-16) | Xong, có test. Món thuộc nhóm giáp xác, nhuyễn thể, cá luôn được coi là có chất đó, kể cả khi có câu trả lời ngược lại; PO xác nhận cùng P-17 (BR-29) |
| Import CSV có xem trước; sửa và xóa món | Xong trong lõi. Sửa và xóa chưa có lệnh để dùng |
| Lưu dữ liệu | Chỉ đọc file JSON và giữ trong bộ nhớ; database chờ P-09 |
| API, giao diện web, đọc văn bản và URL, AI | Chưa làm: chờ PO duyệt API và P-11, P-12, P-28 |
| Tham số của bộ tính (`engine/policy.py`) | Giá trị tạm, lấy từ prototype; chờ P-10, P-17, P-31. Phong cách mặc định đã chốt ở D-49 |

**Test:** PASS, 104 test trên Python 3.14.0 và 3.11.15 (`PYTHONPATH=src python3 -m unittest` trong `backend/`). Gồm 54 test vector và 400 thực đơn ngẫu nhiên đối chiếu với cách thử mọi tổ hợp.

**Review độc lập (của AI, không thay việc duyệt của PO):** hai review trên `76a12b7`. Bộ tính: không có lỗi nặng, khớp cách thử mọi tổ hợp ở 6.000 bài ngẫu nhiên. Phần nhập dữ liệu và trình bày: 1 lỗi nặng về dị ứng, 9 lỗi vừa. Review thứ hai trên bản sửa `10d7a6a`: 8 lỗi, không có món chưa xác minh nào lọt vào kết quả; đã sửa cả 8. Review thứ ba trên `894b6ae`: D-16 đạt ở khoảng 19.000 thực đơn ngẫu nhiên; 6 lỗi vừa và nhỏ, đã sửa cả 6; bản sửa này có test nhưng chưa được review lại. Đã sửa lỗi nặng và các lỗi vừa của vòng đầu; phần còn lại ghi ở Giới hạn trong [backend/README.md](backend/README.md).

**NOT VERIFIED:** cài bằng `pip install -e .`, lệnh `smart-buffet`, chạy trên Windows, khả năng bắt lỗi của bộ test (mutation testing bị chặn quyền).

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

1. PO review và merge PR #14.
2. PO duyệt [đề xuất kiến trúc và API](docs/03_ARCHITECTURE_AND_API_PROPOSAL.md). Sau đó làm nơi lưu SQLite, lệnh sửa thực đơn và API. PO quyết định stack giao diện (P-28), mức dùng ảnh và landing page (P-39).
3. PO quyết định bảo vệ `main` (R19), secret scanning (S1), license (**P-36**), **P-14**, **P-29**, tham số của bộ tính (**P-10**, **P-17**).
4. Ước lượng lại, rồi PO mới chốt **P-08** và **P-30**.

Technical debt: nhánh `docs/1-phase-0-acceptance`, `docs/3-phase-1-consolidation`, `docs/5-product-governance-scope`, `docs/7-public-docs-cleanup`, `docs/9-historical-docs-cleanup` và `docs/11-ui-ux-technology-research` đã merge, có thể xóa.
