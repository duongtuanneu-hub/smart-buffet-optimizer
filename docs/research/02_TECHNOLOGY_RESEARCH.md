# 02 — Technology Research

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu lịch sử, nội dung bên dưới giữ nguyên. Dự án nay là sản phẩm cá nhân độc lập: các ràng buộc quản trị, yêu cầu phê duyệt bên ngoài, giới hạn chỉ làm Backend và deadline cũ **hết hiệu lực** (D-26 đến D-29 trong [DECISIONS](../../DECISIONS.md)). Phạm vi hiện hành: [Product Scope](../planning/12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Ngày kiểm tra: 2026-12-23. Chưa cài hay chạy thử thư viện nào. Mọi lựa chọn ở đây là **đề xuất**, chưa chốt.

## 1. Python 3.14 và thư viện

Nguồn: trang PyPI của từng thư viện (`https://pypi.org/project/<tên>/`). Tin cậy: Cao với phiên bản và license; khả năng chạy thực tế chưa kiểm chứng.

| Thư viện | Phiên bản | License | Python 3.14 | Vai trò có thể |
| :--- | :--- | :--- | :--- | :--- |
| fastapi | 0.168.4 | MIT | Có | Bắt buộc theo đề bài |
| pydantic | 2.14.4 | MIT | Có | Bắt buộc theo đề bài |
| uvicorn | 0.58.0 | BSD-3 | Có | Bắt buộc theo đề bài |
| python-multipart | 0.0.37 | Apache-2.0 | Có | Upload file |
| openpyxl | 3.1.5 (06/2024) | MIT | **Không khai báo** | Đọc `.xlsx` |
| rapidfuzz | 4.0.1 | MIT | Có, có wheel | So khớp tên món |
| beautifulsoup4 | 4.15.0 | MIT | Khai báo chung Python 3 | Đọc HTML |
| pytest | 9.2.0 | MIT | Có | Test |
| httpx / httpx2 | 0.29.0 / 2.18.1 | BSD-3 | Có | TestClient, tải trang web |
| pandas | 3.1.2 | BSD-3 | Có | Không cần cho MVP |
| sqlmodel | 0.0.51 | MIT | Có | Một lựa chọn lưu trữ |
| ortools / scipy / pulp | 9.15 / 1.18.1 / 4.3.1 | Apache-2.0 / BSD / MIT | Có | Không cần cho MVP |

**Lưu ý**

- `openpyxl` không khai báo hỗ trợ 3.14. Điều này không có nghĩa là hỏng, nhưng phải thử ngay khi bắt đầu viết code. Dự phòng: CSV bằng thư viện chuẩn.
- FastAPI có nhiều thay đổi phá vỡ tương thích trong tháng 10–11/2026 ([release notes](https://fastapi.tiangolo.com/release-notes/)). Cần ghim phiên bản.
- Máy đang dùng Python 3.14.0, bản mới là 3.14.11 ([python.org](https://www.python.org/downloads/)). Nên cập nhật trước khi viết code, do chủ dự án quyết định.

## 2. FastAPI

| Nhận định | Nguồn | Tin cậy |
| :--- | :--- | :--- |
| Upload file cần `python-multipart` | [Request files](https://fastapi.tiangolo.com/tutorial/request-files/) | Cao |
| `TestClient` gọi thẳng ứng dụng, **không cần chạy server** | [Mã nguồn Starlette](https://raw.githubusercontent.com/Kludex/starlette/main/starlette/testclient.py) | Cao |
| Starlette ưu tiên `httpx2`, cảnh báo khi dùng `httpx` cũ | Cùng nguồn (nhánh main) | Trung bình |
| `typing.List` là alias cũ nhưng chưa có kế hoạch gỡ bỏ | [Python 3.14](https://docs.python.org/3.14/library/typing.html) | Cao |

`TestClient` giải quyết phần lớn rủi ro P-14: test tự động không cần truy cập localhost. Chủ dự án vẫn phải kiểm thử tay trên `/docs` theo đề bài.

## 3. Quản lý và nhập liệu

| Hướng | Cách làm | Rủi ro | Đề xuất |
| :--- | :--- | :--- | :--- |
| Nhập tay | JSON qua Pydantic, có ví dụ sẵn trên `/docs` | Thấp | MVP bậc 1 |
| CSV | `csv` chuẩn, đọc bằng `utf-8-sig` để xử lý BOM ([codecs](https://docs.python.org/3.14/library/codecs.html)) | Sai encoding, dấu phân cách `;` | MVP bậc 1 |
| Excel | `openpyxl`, `data_only=True` để lấy giá trị thay vì công thức ([docs](https://openpyxl.readthedocs.io/en/stable/tutorial.html)) | Ô gộp, file độc hại | MVP bậc 2, nếu thử nghiệm trên 3.14 đạt |

**An toàn khi import:** giới hạn dung lượng file và số dòng; `openpyxl` không tự chống tấn công XML và khuyến nghị `defusedxml` ([PyPI](https://pypi.org/project/openpyxl/)); nếu xuất CSV thì vô hiệu ô bắt đầu bằng `= + - @` ([OWASP](https://community.owasp.org/attacks/CSV_Injection)). Báo lỗi theo từng dòng thay vì từ chối cả file.

## 4. Trích xuất menu từ website

- Không thể hứa trích xuất từ **mọi** website. Menu có thể là HTML, ảnh, PDF hoặc trang dựng bằng JavaScript.
- Schema.org `Menu` và `MenuItem` xuất hiện trên 100 nghìn đến 1 triệu tên miền ([schema.org](https://schema.org/MenuItem)), nhưng không có số liệu cho nhà hàng Việt Nam.
- Website Cửu Vân Long có menu dạng danh sách HTML nên trích xuất được bằng BeautifulSoup. JSON-LD không thấy, chưa loại trừ hoàn toàn.

**Quy trình đề xuất:** dán HTML hoặc chọn URL trong danh sách cho phép → kiểm tra `robots.txt` → đọc JSON-LD, nếu không có thì đọc danh sách HTML → trả về **bản xem trước** → người dùng xác nhận mới lưu.

| Rủi ro | Cách giảm | Nguồn |
| :--- | :--- | :--- |
| SSRF khi server tải URL do người dùng nhập | Danh sách tên miền cho phép, chỉ HTTP/HTTPS, tắt redirect, giới hạn thời gian và dung lượng | [OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html) |
| `robots.txt` | `urllib.robotparser`; robots không phải giấy phép sử dụng dữ liệu | [RFC 9309](https://www.rfc-editor.org/rfc/rfc9309.html) |
| Bản quyền | Chỉ lưu tên món, giá, URL và ngày; không lưu ảnh, mô tả dài | Diễn giải của Claude, không phải tư vấn pháp lý |
| Dữ liệu cá nhân (Luật 91/2025/QH15) | Không có tài khoản, không lưu tên gắn với dị ứng | [Tóm tắt trên trang NHNN](https://sbv.gov.vn/documents/20117/1445080/T%C3%A0i%20li%E1%BB%87u%20gi%E1%BB%9Bi%20thi%E1%BB%87u%20Lu%E1%BA%ADt%20B%E1%BA%A3o%20v%E1%BB%87%20d%E1%BB%AF%20li%E1%BB%87u%20c%C3%A1%20nh%C3%A2n.docx.docx/1334c638-924f-58e2-f754-998f8ba38e5d) |

## 5. Lưu trữ

| Lựa chọn | Ưu điểm | Nhược điểm |
| :--- | :--- | :--- |
| File JSON | Dễ nhất, nhìn thấy dữ liệu | Không quan hệ, không truy vấn, dễ mất dữ liệu khi ghi đồng thời |
| `sqlite3` | Có sẵn, SQL thật, một file, dễ giải thích | Phải tự viết SQL |
| SQLModel | Gần với Pydantic, có trong tài liệu FastAPI | Thêm khái niệm session, model bảng và model API |

Nghiêng về `sqlite3` hoặc JSON cho MVP. Quyết định thuộc Phase 1B (P-09).

## 6. Thư viện tối ưu

| Lựa chọn | Đánh giá |
| :--- | :--- |
| Python thuần (quy hoạch động) | Không cần cài, giải thích được từng dòng, đủ nhanh. **Đề xuất** |
| OR-Tools CP-SAT | Mạnh với nhiều ràng buộc nhưng nặng và khó giải thích phần bên trong |
| PuLP 4 | Dễ đọc nhưng không còn kèm sẵn CBC ([PyPI](https://pypi.org/project/PuLP/)), hướng dẫn cũ dễ lỗi |
| `scipy.optimize.milp` | Chạy được nhưng dạng ma trận khó giải thích |

Chi tiết và số đo ở [04](04_OPTIMIZATION_ALGORITHMS.md).

## 7. Thành phần mã nguồn mở có thể học hoặc dùng lại

| Repo | License | Cách dùng |
| :--- | :--- | :--- |
| [RapidFuzz](https://github.com/rapidfuzz/RapidFuzz) | MIT | Dùng như thư viện |
| [full-stack-fastapi-template](https://github.com/fastapi/full-stack-fastapi-template) | MIT | Tham khảo cấu trúc; quá lớn để chép |
| [fastapi-best-practices](https://github.com/zhanymkanov/fastapi-best-practices) | Không thấy | Chỉ đọc, không chép |
| [frictionless-py](https://github.com/frictionlessdata/frictionless-py) | MIT | Học cách báo lỗi theo từng dòng |
| [Vietnamese-Food-Nutrition-Analysis](https://github.com/nguyenkhangme/Vietnamese-Food-Nutrition-Analysis) | MIT (repo) | Có bảng số liệu 2007; license có thể không bao gồm dữ liệu gốc |

Không tìm thấy thành phần sẵn có, đáng tin và đúng license cho: import có báo lỗi từng dòng bằng Pydantic, knapsack có giới hạn viết bằng Python thuần, hay trích menu từ JSON-LD. Ba phần này đủ nhỏ để tự viết, và tự viết thì dễ vấn đáp hơn.

## 8. Tác động tới đề bài

- `main.py`, `schema.py`, `service/` vẫn đủ cho mọi tính năng đề xuất. Mỗi nhóm chức năng là một file trong `service/`.
- Cần hỏi giảng viên về thư viện ngoài (Q-08). Upload file (cả CSV) cần `python-multipart`; đọc Excel cần `openpyxl` và nên có `defusedxml`; so khớp mờ cần `rapidfuzz`; test cần `pytest` và `httpx2` hoặc `httpx`; thêm `beautifulsoup4` nếu làm trích xuất website. Riêng lõi tối ưu **không cần** thư viện ngoài.
