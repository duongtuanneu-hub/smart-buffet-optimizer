# PROGRESS

Cập nhật: 2026-12-23

**Phase hiện tại:** Phase 1 — tổng hợp và chuẩn bị đưa lên GitHub
**Trạng thái:** Chủ dự án đã chọn phạm vi mục tiêu Maximum WOW (D-21). Tài liệu đã tổng hợp, đưa lên GitHub qua một PR do chủ dự án tạo và merge. Chưa có source code ứng dụng. Chưa bắt đầu Phase 2.

## Tổng quan

| Phase | Trạng thái | Evidence |
| :--- | :--- | :--- |
| 0. Project Initialization | **Đã nghiệm thu** 2026-12-23 | PR #2 đã merge (`ef42d03`); repo private |
| 1A. Research & Feasibility | **Đã nghiệm thu về mặt nghiên cứu** 2026-12-23 | [docs/research/](docs/research/) |
| 1B. Scope & MVP | **Phạm vi mục tiêu đã chọn** 2026-12-23 (D-21 đến D-25). Các quyết định khác còn chờ | [planning/11](docs/planning/11_MAXIMUM_WOW_SCOPE.md) |
| Sprint 1B+ | Xong; các đề xuất chưa được duyệt | [docs/sprint/](docs/sprint/), bắt đầu từ [bản tóm tắt](docs/sprint/13_SPRINT_EXECUTIVE_SUMMARY.md) |
| 2 trở đi | Chưa bắt đầu | – |

Tuần 1–4 chưa gắn ngày vì chưa có mốc chính thức (Q-05).

## Con số chính

| | Giá trị |
| :--- | :--- |
| Giờ kỳ vọng tuần 1–3 | 159 trên 168 giờ, buffer khoảng 9 giờ |
| Dư trước mốc đóng băng tính năng | Khoảng 0 giờ nếu không cắt gì |
| Dữ liệu đã chuẩn bị | 133 case thử AI, 54 test vector, 30 dòng giá, dữ liệu demo |
| Đã đo | Chưa đo model AI, chưa tải website bằng code, chưa có giờ làm thực tế |

## Blockers

| ID | Nội dung | Người xử lý |
| :--- | :--- | :--- |
| B-01 | Sandbox không cho Claude ghi vào `.git`; lệnh tạo nhánh, commit và push phải chạy trong terminal | Chủ dự án |
| B-02 | Giảng viên chưa xác nhận đề tài, thư viện ngoài, mốc thời gian. Hình thức cá nhân và dùng AI hỗ trợ đã được phép | Chủ dự án hỏi giảng viên |
| B-03 | Chưa có template API Spec, WBS và bảng phân chia công việc | Chủ dự án lấy từ Slack và Classroom |

## Rủi ro

Lớn nhất: buffer mỏng, AI có thể không đạt, API Spec duyệt chậm. Phương án khi trễ: [planning/11](docs/planning/11_MAXIMUM_WOW_SCOPE.md), mục 6. Danh sách đầy đủ: [planning/07](docs/planning/07_RISK_AND_FALLBACK_PLAN.md).

## Việc tiếp theo

1. Chủ dự án tạo Issue, nhánh, PR và merge cho tài liệu Phase 1A, 1B và Sprint 1B+.
2. Chủ dự án trả lời các mục "Trước Phase 2" trong [DECISIONS.md](DECISIONS.md).
3. Chủ dự án hỏi giảng viên các mục còn mở và lấy template.
4. Sau khi được duyệt mới bắt đầu Phase 2.

Technical debt: nhánh `docs/1-phase-0-acceptance` đã merge, có thể xóa ở local và remote.
