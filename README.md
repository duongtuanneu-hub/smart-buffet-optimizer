# Smart Buffet Optimizer

Giúp người dùng biết vé buffet có đáng tiền với chính mình không **trước khi mua**, rồi gợi ý thực đơn vừa sức, cân bằng và hợp sở thích. Thiết kế dùng được cho nhiều nhà hàng.

Đây là sản phẩm cá nhân độc lập, đang ở giai đoạn phát triển.

> **Trạng thái:** backend chạy được trên máy cá nhân qua API và dòng lệnh. Chưa có giao diện web hay AI. Xem [PROGRESS.md](PROGRESS.md).

## Phạm vi MVP

Phần đã chạy được qua API: quản lý nhà hàng, hạng vé và món, import CSV, tối ưu và phân tích. Phần còn lại chưa lập trình.

- **Dữ liệu nền:** quản lý nhà hàng, hạng vé và menu; sửa và xóa từng món, sửa cả phân loại của AI.
- **Nhập liệu:** nhập tay, import CSV, dán văn bản, và lấy menu từ URL của đúng 1 website được hỗ trợ.
- **AI chạy trên máy:** trích xuất tên món và phân loại món mới. Có cơ chế xử lý khi không đủ tin cậy; chi tiết chưa chốt. AI phải được đo chất lượng trước khi quyết định giữ lại.
- **Tối ưu:** quy hoạch động với ba chế độ Max Value, Balanced, Personalized.
- **Phân tích:** hoà vốn, độ nhạy giá, giải thích kết quả, slider sức ăn (khác slider sở thích, đang chờ quyết định), so sánh hai hạng vé, câu hỏi nên xác minh với nhà hàng.

Chi tiết: [Product Scope](docs/planning/12_PRODUCT_SCOPE.md).

## Nguyên tắc

- Backend dùng Python và FastAPI. Frontend được phép phát triển; framework và mức độ chưa chốt.
- Không phát sinh chi phí ngoài các subscription hiện có.
- Dữ liệu ước tính luôn kèm nguồn, giả định và mức độ tin cậy.
- Không tuyên bố món nào an toàn cho người dị ứng. Món chưa xác minh bị loại mặc định.
- Chữ "AI-powered" chỉ được dùng khi sản phẩm thật sự có AI chạy bên trong.

## Tài liệu

**Đang có hiệu lực**

| File | Nội dung |
| :--- | :--- |
| [Product Vision](docs/01_PROJECT_VISION.md) | Vấn đề, giá trị, mục tiêu |
| [Product Requirements](docs/00_PRODUCT_REQUIREMENTS.md) | Yêu cầu đã chốt và đang chờ, dẫn về Decision ID |
| [Product Scope](docs/planning/12_PRODUCT_SCOPE.md) | Phạm vi hiện hành và lỗ hổng thiết kế cần xử lý |
| [Developer Environment Guide](docs/02_DEVELOPER_ENVIRONMENT_GUIDE.md) | Công cụ cần có và cách kiểm tra môi trường |
| [Kiến trúc và API](docs/03_ARCHITECTURE_AND_API_PROPOSAL.md) | Đã duyệt (D-53 đến D-60) |
| [Open Findings](docs/planning/13_OPEN_FINDINGS.md) | Các vấn đề review còn mở |
| [DECISIONS.md](DECISIONS.md) | Quyết định đã chốt và đang chờ |
| [PROGRESS.md](PROGRESS.md) | Tiến độ và việc tiếp theo |
| [AGENTS.md](AGENTS.md) | Quy tắc làm việc chung cho mọi AI agent; `CLAUDE.md` và `GEMINI.md` dẫn về đây |
| [Food Art Direction](docs/design/FOOD_ART_DIRECTION.md) | Chuẩn hình ảnh món ăn, quyền sử dụng và quy trình duyệt ảnh |
| [HANDOVER.md](HANDOVER.md) | Trạng thái bàn giao giữa các phiên và các AI |

**Lịch sử và dữ liệu nghiên cứu** (chỉ để tham khảo, không phải quy định đang có hiệu lực)

| Nơi | Nội dung |
| :--- | :--- |
| [docs/research/](docs/research/) | Thị trường, công nghệ, thuật toán, chiến lược dữ liệu |
| [docs/planning/](docs/planning/) 01–11 | Phạm vi, tiêu chí, estimate của các vòng trước |
| [docs/sprint/](docs/sprint/) | Nháp API, quy tắc nghiệp vụ, test, benchmark AI |
| [docs/sprint/data/](docs/sprint/data/) | Dữ liệu mẫu và test fixtures; còn vài lỗi nhỏ phải sửa, xem findings 23 và 24 |
| [docs/design-research/](docs/design-research/10_EXECUTIVE_SUMMARY.md) | Nghiên cứu công nghệ UI/UX của Phase 2A; đề xuất chờ PO duyệt |

## Cài đặt và chạy

Cần Python 3.11 trở lên. Lệnh dưới cài thư viện vào môi trường ảo riêng và mở API ở http://127.0.0.1:8000/docs:

```bash
cd backend
python3 -m venv .venv && .venv/bin/python -m pip install -c requirements.lock -e ".[api,dev]"
.venv/bin/smart-buffet serve
```

Dòng lệnh, kiểm thử, cấu trúc và giới hạn: [backend/README.md](backend/README.md).

## License

Repository này công khai để xem. **Chưa có license**: ngoài những quyền mà điều khoản của GitHub dành cho người dùng GitHub, chủ dự án chưa cấp quyền sao chép, sửa đổi hay phân phối lại source code và nội dung.

Tên nhà hàng, thương hiệu và giá tham khảo thuộc về chủ sở hữu tương ứng, chỉ dùng cho nghiên cứu. Dự án không liên kết với các đơn vị đó.
