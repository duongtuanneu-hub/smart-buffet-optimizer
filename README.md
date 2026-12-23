# Smart Buffet Optimizer

Hệ thống Backend giúp người dùng biết vé buffet có đáng với chính mình không **trước khi mua**, rồi gợi ý thực đơn vừa sức, cân bằng và hợp sở thích. Thiết kế dùng được cho nhiều nhà hàng.

Tên đề tài là "AI-powered Smart Buffet Optimizer". Chữ "AI-powered" chỉ được dùng khi sản phẩm thật sự có AI chạy bên trong.

Đây là Mini Project Module 1 (Python cơ bản) của chương trình BrSE AI tại Shintech Academy.

> **Trạng thái:** Đã chọn phạm vi mục tiêu Maximum WOW, chờ giảng viên duyệt API Spec. Chưa có mã nguồn ứng dụng. Xem [PROGRESS.md](PROGRESS.md).

## Phạm vi mục tiêu

Đây là các chức năng do dự án đề xuất, không phải yêu cầu của giảng viên. Chưa chức năng nào được lập trình.

- **Dữ liệu nền:** quản lý nhà hàng và menu; nhận hồ sơ người ăn, gồm dị ứng, khi tính toán.
- **Nhập liệu:** nhập tay, import CSV, dán văn bản từ trang menu, và lấy menu từ URL của 1–2 website được hỗ trợ.
- **AI chạy trên máy:** tìm món ăn trong văn bản menu tiếng Việt. Chỉ giữ nếu đạt bài kiểm tra; AI không tạo giá.
- **Tối ưu:** quy hoạch động với ba chế độ Max Value, Balanced và Personalized.
- **Phân tích:** điểm hoà vốn, độ nhạy khi giá thay đổi, và giải thích kết quả.

Chi tiết, giờ dự kiến và phương án khi trễ: [Phạm vi Maximum WOW](docs/planning/11_MAXIMUM_WOW_SCOPE.md). Phạm vi chính thức được chốt khi giảng viên duyệt API Spec.

## Nguyên tắc

- Chỉ xây dựng Backend bằng FastAPI, kiểm thử trên `/docs`.
- Không phát sinh chi phí.
- Dữ liệu ước tính luôn kèm nguồn, giả định và mức độ tin cậy.

## Tài liệu

| File | Nội dung |
| :--- | :--- |
| [Requirement Checklist](docs/00_REQUIREMENT_CHECKLIST.md) | Yêu cầu của giảng viên và các điểm cần xác nhận |
| [Project Vision](docs/01_PROJECT_VISION.md) | Mục tiêu và phạm vi sản phẩm |
| [Environment Audit](docs/02_ENVIRONMENT_AUDIT.md) | Kết quả kiểm tra môi trường |
| [Phạm vi Maximum WOW](docs/planning/11_MAXIMUM_WOW_SCOPE.md) | **Phạm vi hiện hành**, giờ, điều kiện giữ AI |
| [Nghiên cứu Phase 1A](docs/research/12_FINAL_EXECUTIVE_SUMMARY.md) | Lịch sử: 12 tài liệu nghiên cứu |
| [Kế hoạch Phase 1B](docs/planning/10_PHASE_1B_EXECUTIVE_SUMMARY.md) | Lịch sử: đề xuất phạm vi và estimate đầu tiên |
| [Sprint 1B+](docs/sprint/13_SPRINT_EXECUTIVE_SUMMARY.md) | Nháp API, quy tắc, test, dữ liệu mẫu, demo |
| [PROGRESS.md](PROGRESS.md) | Tiến độ từng phase |
| [DECISIONS.md](DECISIONS.md) | Quyết định đã xác nhận và đang chờ duyệt |
| [CLAUDE.md](CLAUDE.md) | Quy tắc làm việc với Claude Code |

## Cài đặt và chạy

Sẽ bổ sung khi có mã nguồn.
