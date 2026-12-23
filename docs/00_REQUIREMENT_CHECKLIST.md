# 00 — Requirement Checklist

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu lịch sử, nội dung bên dưới giữ nguyên. Dự án nay là sản phẩm cá nhân độc lập: các ràng buộc quản trị, yêu cầu phê duyệt bên ngoài, giới hạn chỉ làm Backend và deadline cũ **hết hiệu lực** (D-26 đến D-29 trong [DECISIONS](../DECISIONS.md)). Phạm vi hiện hành: [Product Scope](planning/12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Nguồn: `de-bai-mini-project-python-co-ban.md` (đề bài chính thức, chỉ lưu ở local). Cột "Mục" trỏ tới số mục trong đề bài.

**Mức độ**

- **Bắt buộc**: đề bài nói rõ là yêu cầu.
- **Khuyến khích**: đề bài dùng từ "khuyến khích" hoặc "nên".
- **Diễn giải**: suy ra khi áp dụng đề bài cho dự án cá nhân, cần giảng viên xác nhận.

**Trạng thái**: ☐ chưa làm · ◐ đang làm · ☑ xong và có evidence. Evidence và tiến độ theo phase ghi ở [PROGRESS.md](../PROGRESS.md).

## 1. Mandatory requirements

| ID | Yêu cầu | Mức độ | Mục | Trạng thái |
| :--- | :--- | :--- | :--- | :--- |
| MR-01 | Xây dựng MVP hoàn chỉnh ở tầng Backend | Bắt buộc | 1 | ☐ |
| MR-02 | Dùng FastAPI và kiểm thử API trên giao diện `/docs` | Bắt buộc | 1, 6 | ☐ |
| MR-03 | Giới hạn chức năng gọn ở mức MVP, tránh lan man | Bắt buộc | 1 | ☐ |
| MR-04 | Hoàn thành trong 4 tuần: tuần 1–3 phát triển, tuần 4 đánh giá | Bắt buộc | 2 | ☐ |
| MR-05 | Trong tuần 1–3: chốt đề tài và phạm vi từ rất sớm, hoàn thiện API Spec, dựng khung code, lập trình các feature và xử lý lỗi | Bắt buộc | 2 | ☐ |
| MR-06 | Kiểm thử toàn bộ API ở tuần 4 | Bắt buộc | 2 | ☐ |
| MR-07 | Báo cáo tiến độ hằng tuần trước lớp, khoảng 5 phút: việc đã làm, mức độ hoàn thiện, kết quả | Bắt buộc | 2, 6 | ☐ |
| MR-08 | Vấn đáp trực tiếp ở tuần 4, giải thích được phần code mình làm | Bắt buộc | 2, 6 | ☐ |
| MR-09 | Làm việc theo nhóm nhỏ | Bắt buộc; chủ dự án báo giảng viên đã cho phép làm cá nhân (Q-01) | 1 | ☐ |
| MR-10 | Đề tài do nhóm tự chọn, phù hợp thời lượng ngắn | Bắt buộc | 1, 6 | ◐ |

UI/Frontend **không** nằm trong yêu cầu. Trợ giảng có thể hỗ trợ mock UI nếu cuối kỳ còn thời gian (mục 1).

## 2. Technical constraints

| ID | Yêu cầu | Mức độ | Mục | Trạng thái |
| :--- | :--- | :--- | :--- | :--- |
| TC-01 | Có `main.py`: khởi tạo `FastAPI`, khai báo toàn bộ endpoint, nhận request, gọi `service/` | Bắt buộc | 4 | ☐ |
| TC-02 | `main.py` chạy server bằng `uvicorn` trong khối `if __name__ == "__main__":` | Bắt buộc | 4 | ☐ |
| TC-03 | Có `schema.py`: các class kế thừa `BaseModel` cho Request và Response của từng API | Bắt buộc | 4 | ☐ |
| TC-04 | Có thư mục `service/`: logic nghiệp vụ chia file theo nhóm chức năng, tách khỏi tầng khai báo API | Bắt buộc | 4 | ☐ |
| TC-05 | Không dồn toàn bộ logic vào một file. Được thêm module nhưng không thiếu 3 thành phần trên | Bắt buộc | 4 | ☐ |
| TC-06 | URL endpoint bắt đầu bằng `/`, nối từ bằng `-` (ví dụ `/apply-discount`) | Bắt buộc | 4 | ☐ |
| TC-07 | Tên biến và tên hàm Python dùng `_` (ví dụ `apply_discount`) | Bắt buộc | 4 | ☐ |
| TC-08 | Danh sách đối tượng khai báo bằng `typing.List` kết hợp schema trong `schema.py` | Bắt buộc | 4 | ☐ |
| TC-09 | Ba thư viện trọng tâm: `fastapi`, `pydantic`, `typing` | Bắt buộc | 4 | ☐ |
| TC-10 | Dùng Response Schema thay vì trả về dictionary thô | Khuyến khích; dự án đề xuất coi là bắt buộc (P-15) | 4 | ☐ |

Đề bài mô tả `schema.py` chứa schema đầu ra (bảng kiến trúc) nhưng phần quy tắc chỉ "khuyến khích" Response Schema. Dự án đề xuất cách hiểu chặt hơn (P-15) và sẽ hỏi lại giảng viên (Q-11).

## 3. Required deliverables

| ID | Deliverable | Mức độ | Mục | Trạng thái |
| :--- | :--- | :--- | :--- | :--- |
| DL-01 | API Spec: danh sách API kèm đầu vào, đầu ra của MVP | Bắt buộc | 3 | ☐ |
| DL-02 | WBS khung 4 tuần, trên Google Sheet hoặc GitHub | Bắt buộc | 3 | ☐ |
| DL-02a | WBS có đủ: Category, Task, công số ước lượng, Tantou, Schedule, trạng thái, Risk (thấp / trung bình / cao) | Bắt buộc | 3 | ☐ |
| DL-02b | Có buffer cho các task khó dựa trên Risk | Bắt buộc | 3 | ☐ |
| DL-03 | Bảng phân chia công việc theo biểu mẫu trên slide | Bắt buộc | 3 | ☐ |
| DL-04 | Repository GitHub `private` chứa toàn bộ mã nguồn, đặt tên theo dự án hoặc nhóm | Bắt buộc | 3 | ◐ |
| DL-05 | Tài liệu theo template được cung cấp trên Slack và Classroom | Bắt buộc | 3 | ☐ |
| DL-06 | Mã nguồn chạy được | Bắt buộc | 3 | ☐ |
| DL-07 | Báo cáo tiến độ hằng tuần | Bắt buộc | 2 | ☐ |

## 4. GitHub workflow requirements

| ID | Yêu cầu | Mức độ | Mục | Trạng thái |
| :--- | :--- | :--- | :--- | :--- |
| GH-01 | Pull code mới nhất từ nhánh chính trước khi push | Bắt buộc | 5 | ☐ |
| GH-02 | Giải quyết toàn bộ conflict ở local rồi mới push | Bắt buộc | 5 | ☐ |
| GH-03 | Push lên nhánh, tạo Pull Request để Leader kiểm tra | Bắt buộc | 5 | ☐ |
| GH-04 | Leader review: chưa đạt thì yêu cầu sửa hoặc đóng PR, đạt thì merge vào nhánh chính | Bắt buộc | 5 | ☐ |
| GH-05 | Theo dõi lỗi và tính năng mới bằng GitHub Issues, mô tả rõ và assign người phụ trách | Bắt buộc | 3, 5 | ☐ |
| GH-06 | Leader dựng sẵn khung `main.py`, `schema.py`, `service/` trên repo | Bắt buộc | 5, 6 | ☐ |
| GH-07 | Một người đảm nhận cả vai Leader và Member | Diễn giải (Q-01, Q-02) | 5 | ☐ |
| GH-08 | Leader thêm các thành viên vào repo | Bắt buộc khi làm nhóm; không áp dụng nếu được làm cá nhân | 6 | ☐ |
| GH-09 | Chủ động kiểm thử API cục bộ | Bắt buộc | 5 | ☐ |
| GH-10 | Theo trình tự 6 bước: chốt đề tài → duyệt API Spec → WBS → repo và khung code → phát triển và kiểm thử → báo cáo | Khuyến khích | 6 | ☐ |

Trách nhiệm Leader theo mục 5: chốt đề tài và API Spec với giảng viên, lập WBS và đánh giá Risk, tạo repo và khung code, phân chia feature, review và merge PR, đánh giá mức độ hoàn thành của thành viên. Trách nhiệm Member: kéo khung code, viết `service/` và `schema.py`, kiểm thử cục bộ, theo đúng quy trình đẩy code.

## 5. Evaluation criteria

| ID | Tiêu chí | Mục |
| :--- | :--- | :--- |
| EV-01 | Phải đạt **trên 5 điểm** để sang Module 2; không đạt phải học lại cùng khóa sau | 1 |
| EV-02 | Vấn đáp để xác minh phần việc từng người đảm nhận | 2 |
| EV-03 | Đánh giá cả kết quả kỹ thuật lẫn khả năng phối hợp nhóm | 5 |
| EV-04 | Đánh giá của Leader về từng thành viên là thông tin tham khảo khi chấm | 5 |

Đề bài **không** công bố thang điểm chi tiết hay trọng số từng tiêu chí (Q-04).

## 6. Approval gates

| Gate | Điều kiện | Người duyệt | Nguồn |
| :--- | :--- | :--- | :--- |
| G-1 | API Spec được duyệt **trước khi** lập trình hàng loạt | Giảng viên | Đề bài mục 3, 6 |
| G-2 | PR được review và đạt trước khi merge | Leader (chủ dự án) | Đề bài mục 5 |
| G-3 | Kết thúc mỗi phase, trước khi sang phase tiếp theo | Chủ dự án | Quy tắc dự án |
| G-4 | Chốt kiến trúc, database, thuật toán, công nghệ AI | Chủ dự án | Quy tắc dự án |

## 7. Tính năng mở rộng do dự án đề xuất

Các mục sau **không phải** yêu cầu của giảng viên. Danh sách hiện hành: [planning/11](planning/11_MAXIMUM_WOW_SCOPE.md). Phạm vi MVP chính thức chỉ được chốt khi API Spec được duyệt (G-1).

- Restaurant Management, Menu Management, User Preferences.
- Nhập tay, import CSV (Excel đã ra khỏi MVP, D-22).
- Lấy menu từ văn bản dán vào và từ URL của 1–2 website được hỗ trợ.
- AI local đọc menu tiếng Việt, giữ lại nếu đạt benchmark (D-23).
- Optimization Engine: Max Value, Balanced, Personalized.
- Hoà vốn, độ nhạy giá, giải thích kết quả.

## 8. Những điểm cần xác nhận với giảng viên

| ID | Câu hỏi | Vì sao cần hỏi | Ưu tiên |
| :--- | :--- | :--- | :--- |
| Q-01 | Có được làm dự án **cá nhân** thay vì theo nhóm không? | **Đã được phép**, theo chủ dự án báo ngày 2026-12-23 | Xong |
| Q-02 | Nếu được, làm một mình thì PR review và bảng phân chia công việc được chấm thế nào? | Một người giữ cả vai Leader và Member | Cao |
| Q-03 | Đề tài Smart Buffet Optimizer có được chấp nhận không? | Đề tài khác các ví dụ trong đề bài | Cao |
| Q-04 | Thang điểm và trọng số cụ thể? | Đề bài chỉ nêu ngưỡng trên 5 điểm | Trung bình |
| Q-05 | Ngày bắt đầu, ngày kết thúc 4 tuần và lịch vấn đáp? | Cần để lập WBS | Cao |
| Q-06 | Có được dùng công cụ AI hỗ trợ lập trình không, cần khai báo thế nào? | **Đã được phép dùng**, theo chủ dự án báo ngày 2026-12-23. Còn hỏi cách khai báo | Trung bình |
| Q-07 | Endpoint có bắt buộc nằm hết trong `main.py`, hay được tách bằng `APIRouter`? | Đề bài ghi khai báo toàn bộ endpoint ở `main.py` | Trung bình |
| Q-08 | Có được dùng thêm thư viện ngoài `fastapi`, `pydantic`, `typing` không? | Nhận file CSV, đọc website và AI đều cần thư viện khác | Trung bình |
| Q-09 | Giảng viên có cần quyền truy cập repo private không, dùng tài khoản nào? | Repo private nên người ngoài không xem được | Trung bình |
| Q-10 | Có được lưu file đề bài gốc trên repo private không? | Đang được giữ ở local | Thấp |
| Q-11 | Response Schema là bắt buộc cho mọi API hay chỉ khuyến khích? | Hai chỗ trong mục 4 của đề bài có mức độ khác nhau | Thấp |

Việc chủ dự án cần tự làm: lấy template API Spec, WBS và bảng phân chia công việc từ Slack và Classroom.
