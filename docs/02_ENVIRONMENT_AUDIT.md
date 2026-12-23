# 02 — Environment Audit

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu lịch sử, nội dung bên dưới giữ nguyên. Dự án nay là sản phẩm cá nhân độc lập: các ràng buộc quản trị, yêu cầu phê duyệt bên ngoài, giới hạn chỉ làm Backend và deadline cũ **hết hiệu lực** (D-26 đến D-29 trong [DECISIONS](../DECISIONS.md)). Phạm vi hiện hành: [Product Scope](planning/12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Ngày kiểm tra: 2026-12-23. Kết quả lấy từ lệnh chạy thực tế, trừ khi ghi chú khác. Không cài thêm phần mềm nào.

## 1. Môi trường

| Hạng mục | Kết quả | Đánh giá |
| :--- | :--- | :--- |
| Workspace | `~/Projects/smart-buffet-optimizer` | Đúng |
| Nội dung ban đầu | File đề bài và thư mục `.claude/`, chưa có Git repository | Đạt |
| Hệ điều hành | macOS 26.6.2, Apple M1 Pro (arm64), RAM 32 GB, trống 557 GB | Đạt |
| Python | 3.14.0, có sẵn `venv` và `sqlite3` | Đạt, xem R-03 |
| Git | 2.50.1, nhánh mặc định `main` | Đạt |
| GitHub CLI | 2.97.0 | Đạt |
| GitHub account | `duongtuanneu-hub`, đang active, giao thức HTTPS | Đúng |
| Quyền token GitHub | `repo`, `workflow`, `read:org`, `gist` | Đủ cho dự án |
| Repo `smart-buffet-optimizer` | Chưa tồn tại tại thời điểm kiểm tra ban đầu; sau đó chủ dự án đã tạo ở chế độ private | Không có nguy cơ ghi đè |

Chưa cài trên Python hệ thống: `fastapi`, `pydantic`, `uvicorn`, `pytest`, `httpx`, `openpyxl`, `pandas`, `beautifulsoup4`. Không tìm thấy lệnh `ollama`, `docker`, `uv`.

## 2. Claude Code capabilities

| Loại | Khả dụng | Dùng cho dự án |
| :--- | :--- | :--- |
| Công cụ lõi | Đọc, ghi, sửa file; terminal trong sandbox | Mọi phase |
| Research | WebSearch, WebFetch (có trong phiên, chưa chạy thử) | Tra cứu tài liệu, phương án AI miễn phí |
| Subagent có sẵn | `general-purpose`, `Explore`, `Plan`, `claude-code-guide` | Review độc lập, khảo sát, lập kế hoạch |
| Subagent riêng của dự án | Chưa có | Có thể tạo ở `.claude/agents/` nếu được duyệt |
| Skill cho phát triển | `code-review`, `simplify`, `security-review`, `run` | Quality gates |
| Skill cho tài liệu | `diagram-design`, `xlsx`, `pptx`, `docx`, `humanizer` | Sơ đồ, WBS, slide, tài liệu |
| Skill cho phân tích | `grill-me`, `problem-framing-canvas` | Phản biện ý tưởng, luyện vấn đáp |
| Plugin | Có plugin được cấp trong phiên, đều phục vụ công việc khác | Không dùng |
| MCP | Có các connector công việc và Claude Artifacts | Không dùng connector công việc cho dự án |

Skill và subagent ở trên được ghi nhận từ danh sách của phiên làm việc, chưa phải tất cả đều đã chạy thử.

## 3. Giới hạn quyền thực thi

| Giới hạn | Ảnh hưởng | Hướng xử lý |
| :--- | :--- | :--- |
| Claude không được chạy `pip`, `npm`, `brew`, `curl`, `wget` | Không tự cài dependency | Chủ dự án tự chạy lệnh cài trong terminal |
| Claude không được chạy một số lệnh có file `.py` hoặc `.sh` kèm tham số | Hạn chế chạy script trực tiếp | Chủ dự án chạy, hoặc điều chỉnh quyền nếu muốn |
| Truy cập localhost và IP nội bộ bị chặn, trừ khi chủ dự án yêu cầu cụ thể | Không tự gọi API đang chạy hoặc Ollama local | Chủ dự án kiểm thử trên `/docs`; bàn cách test tự động ở phase sau |
| Gửi dữ liệu ra dịch vụ ngoài bị chặn, trừ khi chủ dự án yêu cầu cụ thể | Push, tạo Issue và PR cần có yêu cầu rõ | Ghi rõ thao tác GitHub trong yêu cầu của từng phase |
| Sandbox không cho ghi vào `.git` (đã thử `git init` và tạo nhánh, đều bị từ chối) | Claude đọc được trạng thái Git nhưng không tạo nhánh, commit được | Claude chuẩn bị lệnh, chủ dự án chạy trong terminal |
| Gói GitHub hiện tại không hỗ trợ branch protection cho repo private (API trả về 403) | Không chặn được push thẳng lên `main` | Mọi thay đổi đi qua PR theo `CLAUDE.md` |
| Không đọc được `.env`, khóa và credential | Đây là lớp bảo vệ mong muốn | Giữ nguyên |
| Sandbox chỉ cho ghi trong workspace và thư mục tạm | Không thay đổi được dự án khác | Giữ nguyên |

Không tìm cách lách các giới hạn này. Khi bị chặn thì báo cáo và để chủ dự án quyết định.

## 4. Rủi ro môi trường

| ID | Rủi ro | Mức độ | Hướng xử lý |
| :--- | :--- | :--- | :--- |
| R-01 | Claude không tự cài dependency và không gọi được localhost | Cao | Thống nhất cách phối hợp trước phase viết code |
| R-02 | Máy có connector công việc, có thể lẫn dữ liệu công ty | Trung bình | Cấm dùng cho dự án, đã ghi trong `CLAUDE.md` |
| R-03 | Python 3.14 khá mới, một số thư viện có thể chưa hỗ trợ tốt | Trung bình | Kiểm tra tương thích trước khi chọn thư viện |

## 5. Chi phí

Phase 0 không mua dịch vụ, không gọi API trả phí và không cài phần mềm.
