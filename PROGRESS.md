# PROGRESS

Cập nhật: 2026-12-23

**Phase hiện tại:** Phase 0 — Project Initialization
**Trạng thái:** PARTIAL — tài liệu đã xong ở local. Tại thời điểm viết file này, chưa khởi tạo Git, chưa commit và chưa có repo GitHub.

## Phase 0

| Task | Trạng thái | Evidence |
| :--- | :--- | :--- |
| 1. Environment Audit | Xong | [docs/02_ENVIRONMENT_AUDIT.md](docs/02_ENVIRONMENT_AUDIT.md) |
| 2. Requirement Analysis | Xong | [docs/00_REQUIREMENT_CHECKLIST.md](docs/00_REQUIREMENT_CHECKLIST.md) |
| 3. Project Governance | Xong | `CLAUDE.md`, `README.md`, `.gitignore`, `DECISIONS.md`, `docs/01_PROJECT_VISION.md` |
| 4. GitHub Initialization | Bị chặn | Đã xác minh account và repo chưa tồn tại. `git init` bị sandbox từ chối (`.git: Operation not permitted`) |
| 5. Independent Verification | Đang làm | Subagent AI đã review tài liệu, các lỗi đã được sửa. Còn kiểm tra visibility và đồng bộ sau khi push |

## Các phase tiếp theo

Chưa bắt đầu. Kế hoạch chi tiết sẽ đề xuất ở Phase 1. Tuần 1–4 chưa gắn ngày vì chưa có mốc chính thức (Q-05).

## Blockers

| ID | Nội dung | Người xử lý |
| :--- | :--- | :--- |
| B-01 | Sandbox không cho Claude tạo `.git`; cần chạy lệnh khởi tạo và push trong terminal | Chủ dự án |
| B-02 | Giảng viên chưa xác nhận hình thức làm cá nhân và đề tài | Chủ dự án hỏi giảng viên |
| B-03 | Chưa có template API Spec, WBS và bảng phân chia công việc | Chủ dự án lấy từ Slack và Classroom |

## Rủi ro chính

| Rủi ro | Mức độ | Hướng xử lý |
| :--- | :--- | :--- |
| Phạm vi 10 nhóm chức năng quá lớn cho một người trong 4 tuần | Cao | Chia MVP và phần mở rộng ở Phase 1 |
| Không giải thích được code khi vấn đáp | Cao | Code đơn giản, ôn tập sau từng feature |
| Claude không cài được dependency và không gọi được localhost | Cao | Thống nhất cách phối hợp (P-14) |
| Giá trị món ăn do AI ước tính không chính xác | Trung bình | Kèm nguồn, giả định, độ tin cậy; cho phép nhập tay |
| Website nhà hàng khó trích xuất hoặc không cho phép | Trung bình | Dự phòng bằng nhập tay và import file |

## Việc tiếp theo

1. Chủ dự án chạy lệnh khởi tạo Git và push; Claude kiểm tra visibility và đồng bộ.
2. Chủ dự án hỏi giảng viên Q-01, Q-02, Q-03, Q-05, Q-06.
3. Chủ dự án duyệt Phase 0 rồi mới bắt đầu Phase 1.
