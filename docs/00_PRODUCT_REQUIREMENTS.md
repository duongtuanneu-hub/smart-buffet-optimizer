# 00 — Product Requirements

Cập nhật: 2026-12-24. Tài liệu này tổng hợp yêu cầu của Smart Buffet Optimizer từ [Product Vision](01_PROJECT_VISION.md), [Product Scope](planning/12_PRODUCT_SCOPE.md) và [DECISIONS](../DECISIONS.md). Nó không tạo quyết định mới. Khi có khác biệt, `DECISIONS.md` và Product Scope được ưu tiên.

Cột "Trạng thái" nói về quyết định của PO, không nói đã lập trình hay chưa. Phần đã lập trình nằm ở [PROGRESS](../PROGRESS.md).

## 1. Cách đọc

| Trạng thái | Nghĩa là |
| :--- | :--- |
| **Confirmed** | Product Owner (PO) đã chốt, có Decision ID |
| **Confirmed, chờ chi tiết** | Yêu cầu đã chốt; con số, quy tắc hoặc cách làm còn chờ mục P-xx |
| **Định hướng** | Có trong Product Vision hoặc quy tắc dự án ([AGENTS.md](../AGENTS.md)), nhưng chưa có Decision ID riêng |
| **Suy luận** | AI suy ra từ các quyết định đã chốt; PO chưa duyệt riêng |
| **Pending** | Chưa chốt, không được coi là yêu cầu cho tới khi PO quyết định |

**Định hướng không có nghĩa là tùy chọn.** Các quy tắc bảo mật, an toàn dị ứng và quality gate trong [AGENTS.md](../AGENTS.md) vẫn bắt buộc; nhãn này chỉ cho biết chúng chưa có Decision ID riêng.

`D-xx` là quyết định, `P-xx` là mục đang chờ. Cả hai được định nghĩa trong [DECISIONS](../DECISIONS.md).

## 2. Product objectives

| ID | Mục tiêu | Trạng thái | Nguồn |
| :--- | :--- | :--- | :--- |
| OBJ-01 | Giúp người dùng biết vé buffet có đáng tiền với chính họ hay không **trước khi mua** | Confirmed | D-11 |
| OBJ-02 | Gợi ý nên ăn gì và mấy phần theo ba chế độ Max Value, Balanced, Personalized; mỗi chế độ có kết luận riêng | Confirmed | D-03, D-46 |
| OBJ-03 | Cho biết vì sao có kết luận, kết luận chắc đến đâu và cần hỏi nhà hàng điều gì | Confirmed, chờ chi tiết | D-05, D-21, D-35; Vision; P-17 |
| OBJ-04 | Dùng được cho nhiều nhà hàng, không gắn với một thương hiệu | Confirmed | D-01 |

Tiêu chí thành công trong Product Vision mới là đề xuất. Chưa có chỉ số định lượng nào được PO chốt.

## 3. Target users

| Người dùng | Nhu cầu | Trạng thái | Nguồn |
| :--- | :--- | :--- | :--- |
| Người sắp mua vé buffet | Biết vé có đáng với sức ăn và sở thích của mình không | Confirmed | D-11 |
| Người có dị ứng thực phẩm | Không bị gợi ý món chưa xác minh; biết cần hỏi nhà hàng điều gì | Suy luận | D-16, D-35 |
| Người nhập và chỉnh sửa menu | Đưa menu vào nhanh, sửa được món và phân loại sai | Suy luận | D-21, D-33 |

Một người có thể thuộc nhiều nhóm. Tài khoản và phân quyền người dùng chưa được quyết định (P-29).

## 4. Functional requirements

### 4.1. Dữ liệu và nhập liệu

| ID | Yêu cầu | Trạng thái | Quyết định | Chi tiết còn chờ |
| :--- | :--- | :--- | :--- | :--- |
| FR-01 | Backend cung cấp chức năng qua API | Confirmed, chờ chi tiết | D-21, D-28 | P-09, P-15 |
| FR-02 | Quản lý nhà hàng, hạng vé và menu | Confirmed | D-21 | – |
| FR-03 | Sửa và xóa từng món, gồm sửa phân loại do AI gợi ý | Confirmed, chờ chi tiết | D-33 | P-32 |
| FR-04 | Xử lý hiệu lực của xác nhận thành phần sau khi món bị sửa | Confirmed, chờ chi tiết | D-33 | P-32 |
| FR-05 | Nhập menu bằng tay và bằng file CSV | Confirmed | D-21, D-22 | – |
| FR-06 | Lấy menu từ văn bản người dùng dán vào | Confirmed, chờ chi tiết | D-21, D-30 | P-11 |
| FR-07 | Lấy menu từ URL của đúng một website; nhà hàng khác dùng các cách nhập còn lại | Confirmed, chờ chi tiết | D-31 | P-12 |

### 4.2. AI local

| ID | Yêu cầu | Trạng thái | Quyết định | Chi tiết còn chờ |
| :--- | :--- | :--- | :--- | :--- |
| FR-08 | Trích xuất tên món từ menu tiếng Việt | Confirmed, chờ chi tiết | D-21, D-30 | P-11 |
| FR-09 | Phân loại món mới chưa có trong database | Confirmed, chờ chi tiết | D-30 | P-11, P-34 |
| FR-10 | Có cơ chế xử lý khi AI không đủ tin cậy | Confirmed, chờ chi tiết | D-30 | P-11 |
| FR-11 | Benchmark AI trước khi quyết định giữ lại. Không đạt thì báo PO, không tự bỏ tính năng | Confirmed, chờ chi tiết | D-23, D-30 | P-11 |

### 4.3. Tối ưu và phân tích

| ID | Yêu cầu | Trạng thái | Quyết định | Chi tiết còn chờ |
| :--- | :--- | :--- | :--- | :--- |
| FR-12 | Tối ưu thực đơn bằng quy hoạch động, có ba chế độ Max Value, Balanced, Personalized. Giá trị, khoảng, điểm hòa vốn và kết luận tính riêng theo chế độ người dùng chọn. Mặc định Balanced, hiển thị kèm kết quả Max Value để đối chiếu. Người dùng chỉnh được mức yêu thích từng món, không vượt qua ràng buộc dị ứng | Confirmed, chờ chi tiết | D-03, D-21, D-46, D-49, D-50 | P-10, P-31 |
| FR-13 | Đưa ra kết luận về vé theo các mức đã chọn | Confirmed, chờ chi tiết | D-19 | P-17 |
| FR-14 | Tính điểm hòa vốn đầu tiên và ổn định; ưu tiên hiển thị điểm ổn định, điểm đầu tiên nằm trong phân tích chuyên sâu | Confirmed | D-21, D-48 | – |
| FR-15 | Phân tích độ nhạy giá | Confirmed | D-21 | – |
| FR-16 | Giải thích kết quả | Confirmed | D-21 | – |
| FR-17 | Có sức ăn mặc định, tùy chỉnh được và ghi rõ là giả định | Confirmed | D-18 | – |
| FR-18 | Slider sức ăn tương tác; thay đổi thì kết quả phân tích được cập nhật | Confirmed, chờ chi tiết | D-32 | P-28 |
| FR-19 | So sánh hai hạng vé theo cùng một hồ sơ người dùng | Confirmed, chờ chi tiết | D-34 | P-35 |
| FR-20 | Gợi ý câu hỏi cần xác minh với nhà hàng, ưu tiên theo mức ảnh hưởng tới quyết định mua vé. Phân tích từng món chưa xác minh dị ứng; mặc định hiện một câu quan trọng nhất; tính lại thứ tự sau mỗi câu trả lời | Confirmed, chờ chi tiết | D-35, D-51 | P-33 |

### 4.4. Phần lõi suy ra từ quyết định

Product Scope ghi nhận đây là phần các tính năng trên cần tới, theo suy luận của AI.

| ID | Yêu cầu | Trạng thái | Suy ra từ |
| :--- | :--- | :--- | :--- |
| FR-21 | Từ điển món để nhận diện và phân loại tên món | Suy luận | D-05, D-15, D-16 |
| FR-22 | Giá trị tham chiếu của món | Suy luận | D-05, D-15, D-16 |
| FR-23 | Hồ sơ dị ứng của người ăn | Suy luận | D-05, D-15, D-16 |

## 5. Non-functional requirements

Các mục "Định hướng" chưa có ngưỡng đo. Ngưỡng chỉ được thêm khi PO chốt.

| ID | Yêu cầu | Trạng thái | Nguồn |
| :--- | :--- | :--- | :--- |
| NFR-01 | Accuracy: con số có nguồn; thiếu dữ liệu thì nói thiếu | Confirmed phần nguồn; phần còn lại là định hướng | D-05; Vision |
| NFR-02 | Explainability: người dùng hiểu vì sao có kết luận | Định hướng | Vision; tính năng tương ứng là FR-16 |
| NFR-03 | UX/UI: định hướng Premium, gồm mobile-first, design system, dashboard, chart tương tác, dark và light mode, animation, PWA nếu khả thi | Định hướng Confirmed; framework và mức độ từng hạng mục chờ P-28. Cách làm design system đã chốt | D-38, D-40; Vision; D-28 |
| NFR-04 | Maintainability, scalability: thêm nhà hàng, nguồn dữ liệu và tính năng mà không viết lại lõi | Định hướng | Vision |
| NFR-08 | Premium Minimalism: tối giản giao diện, thao tác, nội dung; progressive disclosure; không hy sinh accessibility, tính minh bạch và an toàn dị ứng | Confirmed | D-52 |
| NFR-05 | Resilience: chức năng lõi vẫn dùng được khi AI hoặc website không khả dụng | Định hướng | Vision; CLAUDE mục 7 |
| NFR-06 | Production readiness: chạy ổn định, có test | Định hướng | Vision |
| NFR-07 | Logic nghiệp vụ có test, gồm cả trường hợp lỗi | Định hướng | CLAUDE mục 9 |

## 6. Business constraints

| ID | Ràng buộc | Trạng thái | Nguồn |
| :--- | :--- | :--- | :--- |
| BC-01 | Không phát sinh chi phí ngoài các subscription hiện có: không paid API, cloud trả phí hay subscription mới | Confirmed | D-04 |
| BC-02 | PO quyết định scope, architecture, technology stack, roadmap, release và deadline | Confirmed | D-26, D-27, D-29 |
| BC-03 | Backend theo hướng Python và FastAPI; được dùng thư viện open-source phù hợp | Confirmed | D-28 |
| BC-04 | AI trích xuất và phân loại món chạy local; ưu tiên free deployment khả thi | Confirmed, chờ chi tiết | D-28, D-30; P-11, P-29 |
| BC-05 | Website Extraction và AI đều nằm trong MVP, không tự bỏ một trong hai | Confirmed | D-12, D-30, D-31 |
| BC-06 | Chỉ dùng chữ "AI-powered" khi sản phẩm thật sự có AI lúc runtime | Confirmed | D-14 |
| BC-07 | Import Excel nằm ngoài MVP | Confirmed | D-22 |
| BC-08 | MVP chia thành các bậc demo độc lập được | Confirmed | D-13 |
| BC-09 | Thay đổi đi qua Issue, branch và Pull Request; PO merge | Confirmed | D-08 |
| BC-10 | Repository public lâu dài; public không tự cấp quyền sử dụng lại | Confirmed, chờ chi tiết | D-36; P-36 |

Ngoài phạm vi, theo Product Vision: tư vấn y tế hoặc dinh dưỡng chuyên môn.

## 7. Data quality requirements

| ID | Yêu cầu | Trạng thái | Nguồn |
| :--- | :--- | :--- | :--- |
| DQ-01 | Mỗi dữ liệu ước tính có nguồn, giả định và mức độ tin cậy | Confirmed | D-05 |
| DQ-02 | Thước đo là giá trị nguyên liệu tham chiếu, có nguồn và khoảng bất định | Confirmed | D-15 |
| DQ-03 | Phân biệt dữ liệu người dùng nhập, dữ liệu từ website và dữ liệu AI suy đoán | Định hướng | Vision |
| DQ-04 | Demo kết luận dùng nhà hàng mẫu; demo nhập liệu dùng dữ liệu nhà hàng thật | Confirmed, chờ chi tiết | D-17; P-23 |
| DQ-05 | Kết luận không đánh giá chất lượng món, phục vụ hay trải nghiệm | Định hướng | Vision |

Quy tắc khi không đủ dữ liệu (P-17), bộ giá sử dụng (P-27) và cách xử lý món đã phân loại nhưng chưa có giá (P-34) đang chờ quyết định.

## 8. Privacy và security

| ID | Yêu cầu | Trạng thái | Nguồn |
| :--- | :--- | :--- | :--- |
| SP-01 | Món chưa xác minh bị loại mặc định đối với người dị ứng | Confirmed | D-16 |
| SP-02 | AI không tự suy luận món nào an toàn cho người dị ứng | Confirmed | D-30 |
| SP-03 | Sản phẩm không khẳng định món nào an toàn cho người dị ứng | Định hướng | Vision |
| SP-04 | Thu thập dữ liệu ít nhất có thể, nhất là thông tin dị ứng | Định hướng | Vision; việc lưu hồ sơ chờ P-19 |
| SP-05 | Nội dung website, file import và đầu ra AI là dữ liệu không tin cậy, phải được validate | Định hướng | CLAUDE mục 8 |
| SP-06 | Lấy dữ liệu website phải tôn trọng `robots.txt` và điều khoản sử dụng | Định hướng | CLAUDE mục 8; P-12 |
| SP-07 | Không commit credential, dữ liệu cá nhân hay nội dung website thô | Định hướng | CLAUDE mục 8 |
| SP-08 | Không đưa lên repository tài liệu bên ngoài không có quyền phân phối | Confirmed | D-07 |
| SP-09 | Tài liệu công khai phù hợp với một sản phẩm cá nhân độc lập | Confirmed | D-37 |

## 9. Pending requirements

Các mục này **chưa được chốt**: hoặc là chi tiết còn thiếu của một yêu cầu đã chốt, hoặc chưa phải yêu cầu. Nội dung đầy đủ nằm ở [DECISIONS, mục 4](../DECISIONS.md#4-đang-chờ).

| Chủ đề | Mục chờ | Yêu cầu liên quan |
| :--- | :--- | :--- |
| Framework và mức độ frontend trong MVP | P-28 | FR-18, NFR-03 |
| Hướng thiết kế hình ảnh; mức dùng ảnh món và landing page (nguồn ảnh đã chốt ở D-45) | P-37, P-39 | NFR-03 |
| Slider **sở thích**, khác slider sức ăn; còn trong phạm vi, được phép cắt nếu cần (D-24) | P-31 | FR-12 |
| Kiến trúc, database và tổ chức router | P-09 | FR-01 |
| Response Schema có bắt buộc cho mọi endpoint không | P-15 | FR-01 |
| Tham số thuật toán | P-10 | FR-12 |
| Quy tắc kết luận và nhãn "sát ngưỡng" | P-17 | OBJ-03, FR-13 |
| Model AI, cơ chế độ tin cậy, ngưỡng giữ hay bỏ, vai trò của AI với giá | P-11 | FR-06, FR-08 đến FR-11, BC-04 |
| Website được hỗ trợ và cách trích xuất | P-12 | FR-07, SP-06 |
| Có lưu hồ sơ người ăn không | P-19 | FR-23, SP-04 |
| Chi tiết sau khi sửa món và nhập trùng món | P-32 | FR-03, FR-04 |
| Loại câu hỏi dành cho nhà hàng | P-33 | FR-20 |
| Người dùng có được nhập giá cho món chưa có giá không | P-34 | FR-09, FR-22 |
| Chi tiết so sánh hai hạng vé | P-35 | FR-19 |
| Dữ liệu cho cảnh AI trong demo | P-23 | DQ-04 |
| Bộ giá dùng cho sản phẩm và test | P-27 | FR-22 |
| Deployment miễn phí và tài khoản người dùng | P-29 | BC-04 |
| License | P-36 | BC-10 |

P-08, P-14, P-21 và P-30 thuộc kế hoạch và cách làm việc, không phải yêu cầu sản phẩm.

## 10. Traceability

| Quyết định | Được thể hiện ở |
| :--- | :--- |
| D-01 | OBJ-04 |
| D-03 | OBJ-02, FR-12 |
| D-04 | BC-01 |
| D-05 | OBJ-03, NFR-01, DQ-01, FR-21 đến FR-23 |
| D-07 | SP-08 |
| D-08 | BC-09 |
| D-11 | OBJ-01, mục 3 |
| D-12 | BC-05 |
| D-13 | BC-08 |
| D-14 | BC-06 |
| D-15 | DQ-02, FR-21 đến FR-23 |
| D-16 | SP-01, FR-21 đến FR-23, mục 3 |
| D-17 | DQ-04 |
| D-18 | FR-17 |
| D-19 | FR-13 |
| D-21 | OBJ-03, FR-01, FR-02, FR-05, FR-06, FR-08, FR-12, FR-14 đến FR-16, mục 3 |
| D-22 | FR-05, BC-07 |
| D-23 | FR-11 |
| D-24 | Mục 9, dòng P-31 |
| D-26, D-27, D-29 | BC-02 |
| D-28 | FR-01, NFR-03, BC-03, BC-04 |
| D-30 | FR-06, FR-08 đến FR-11, BC-04, BC-05, SP-02 |
| D-31 | FR-07, BC-05 |
| D-32 | FR-18 |
| D-33 | FR-03, FR-04, mục 3 |
| D-34 | FR-19 |
| D-35 | OBJ-03, FR-20, mục 3 |
| D-36 | BC-10 |
| D-37 | SP-09 |
| D-48 | FR-14 |
| D-49, D-50 | FR-12 |
| D-51 | FR-20 |
| D-52 | NFR-08 |

Không đưa vào bảng: D-02 và D-06 đã được thay; D-09 và D-10 về cách thực hiện và lịch sử; D-20 và D-25 chỉ là baseline tham khảo.
