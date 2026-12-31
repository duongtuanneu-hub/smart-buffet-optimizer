# 02 — Developer Environment Guide

Cập nhật: 2026-12-24. Hướng dẫn chuẩn bị môi trường phát triển Smart Buffet Optimizer.

Mã nguồn nằm ở `backend_core/`, cần Python 3.11 trở lên và chưa dùng thư viện ngoài nào. Lệnh cài, chạy và kiểm thử: [backend_core/README.md](../backend_core/README.md).

| Nhãn | Nghĩa là |
| :--- | :--- |
| **Đã kiểm chứng** | Lệnh đã chạy thành công trên một máy macOS arm64 ngày 2026-12-23 |
| **Dự kiến** | Có trong định hướng hoặc nghiên cứu, chưa cài hay chạy thử |

## 1. Technology stack

| Thành phần | Lựa chọn | Trạng thái |
| :--- | :--- | :--- |
| Backend | Python và FastAPI | Đã dùng (D-28, D-53) |
| AI | Chạy local | Đã chốt hướng (D-28, D-30); model và runtime chờ P-11 |
| Frontend | Được phép phát triển | Framework và mức độ chờ P-28 |
| Database, kiến trúc | SQLite, modular monolith | Đã chốt (D-53) |
| Deployment | Ưu tiên phương án miễn phí | Chờ P-29 |

Quyết định và mục đang chờ nằm ở [DECISIONS](../DECISIONS.md).

## 2. Prerequisites

| Công cụ | Dùng để | Phiên bản đã kiểm chứng |
| :--- | :--- | :--- |
| Python 3, kèm `venv` và `sqlite3` | Backend, môi trường ảo | 3.14.0 (SQLite 3.50.4) |
| Git | Quản lý phiên bản | 2.50.1 |
| GitHub CLI (`gh`) | Issue và Pull Request; có thể dùng giao diện web thay thế | 2.97.0 |

Đây là các phiên bản đã thử, **không phải** yêu cầu tối thiểu. Phiên bản Python chính thức của dự án chưa được chốt; theo [Technology Research](research/02_TECHNOLOGY_RESEARCH.md), 3.14 đã có bản vá mới hơn 3.14.0 và nên cập nhật trước khi viết code. Linux, Windows và macOS Intel chưa được kiểm tra.

## 3. Kiểm tra môi trường

Các lệnh dưới đây đã kiểm chứng, không cài thêm phần mềm:

```bash
python3 --version
git --version
gh --version
python3 -c "import venv, sqlite3; print(sqlite3.sqlite_version)"
```

Kiểm tra việc tạo môi trường ảo trong một thư mục tạm:

```bash
check_dir="$(mktemp -d "${TMPDIR:-/tmp}/venv-check.XXXXXX")" &&
python3 -m venv --without-pip "$check_dir/venv" &&
"$check_dir/venv/bin/python" -c "import sys; print(sys.prefix != sys.base_prefix)"
```

Lệnh cuối in ra `True` nếu môi trường ảo hoạt động. Phép thử này không kiểm tra `pip` hay việc cài dependency. Có thể xóa thư mục tạm sau khi thử.

## 4. Công cụ và thư viện dự kiến

Web API, upload CSV và test đã dùng trong `backend_core/` (D-53, D-54), phiên bản ghim ở `backend_core/requirements.lock`. Các dòng còn lại là ứng viên từ nghiên cứu, **chưa được PO chốt**.

| Nhóm | Ứng viên | Ghi chú |
| :--- | :--- | :--- |
| Web API | `fastapi`, `pydantic`, `uvicorn` | FastAPI theo D-28 |
| Upload CSV | `python-multipart` | FastAPI cần thư viện này để nhận file upload |
| Đọc HTML | `beautifulsoup4` | Phụ thuộc P-12 |
| So khớp tên món | `rapidfuzz` | Có thể thay bằng `difflib` của Python |
| Test | `unittest` có sẵn, `httpx`; `ruff` và `mypy` để kiểm tra mã | `TestClient` của FastAPI không cần chạy server |
| AI runtime | Ollama | Phụ thuộc P-11 |

Phiên bản, license và nguồn: [Technology Research](research/02_TECHNOLOGY_RESEARCH.md). Kiểm tra lại license và mức độ bảo trì trước khi thêm dependency.

## 5. Compatibility considerations

- **Python 3.14:** theo khảo sát PyPI ngày 2026-12-23, `fastapi`, `pydantic`, `uvicorn`, `python-multipart`, `rapidfuzz` và `pytest` có khai báo hỗ trợ. Khai báo không thay cho việc chạy thử.
- **FastAPI:** có thay đổi phá vỡ tương thích trong tháng 10–11/2026 theo [release notes](https://fastapi.tiangolo.com/release-notes/). Nên ghim phiên bản khi thêm dependency.
- **AI local:** hai model 4B ứng viên chính được ước tính cần khoảng 4,5–7,5 GB RAM. Đây là ước tính, chưa đo; xem [Local AI Deep Dive](sprint/02_LOCAL_AI_DEEP_DIVE.md).

## 6. Known technical limitations

| Giới hạn | Ảnh hưởng |
| :--- | :--- |
| Chưa đo chất lượng và tốc độ của model AI nào | Chưa biết cấu hình máy tối thiểu |
| Chưa xác nhận AI local chạy được trên free hosting | Chưa chọn được cách deploy (P-29) |
| Chưa thử tải menu từ website bằng code | Chưa chọn được cách trích xuất (P-12) |

## 7. An toàn khi thiết lập

- Đặt secret trong file `.env` ở local. `.gitignore` đã loại trừ file này, nhưng không bảo vệ được file đã track.
- Kiểm tra địa chỉ email của commit trước khi commit; nên dùng địa chỉ noreply của GitHub vì lịch sử Git là công khai.
- Không đưa đường dẫn máy cá nhân, thông tin tài khoản hay kết quả lệnh có chứa chúng vào tài liệu, Issue và Pull Request.

Quy trình đóng góp và các quy tắc khác nằm ở [AGENTS.md](../AGENTS.md).
