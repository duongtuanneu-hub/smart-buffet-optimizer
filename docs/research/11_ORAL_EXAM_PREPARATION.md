# 11 — Oral Exam Preparation

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu lịch sử, nội dung bên dưới giữ nguyên. Dự án nay là sản phẩm cá nhân độc lập: các ràng buộc quản trị, yêu cầu phê duyệt bên ngoài, giới hạn chỉ làm Backend và deadline cũ **hết hiệu lực** (D-26 đến D-29 trong [DECISIONS](../../DECISIONS.md)). Phạm vi hiện hành: [Product Scope](../planning/12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Tài liệu này để **hiểu**, không phải để học thuộc. Câu trả lời về code sẽ bổ sung khi có code thật.

**Nguồn tham khảo cách hỏi:** [vấn đáp mini-project của NUS](https://sps.nus.edu.sg/sp2273/docs/assessment/assessment_viva.html) (phần ứng dụng và tư duy mở rộng chiếm 40–50% tùy đợt), [rubric của UW](https://courses.cs.washington.edu/courses/cse163/23su/grading_rubric), [vấn đáp CS1114](https://hemann.pl/26SP-CS1114/viva). Đây không phải tiêu chí của giảng viên chương trình này.

## 1. Bài tính tay phải làm được

Sức ăn 100 g, mỗi món một phần.

| Món | Gram | Giá trị (nghìn) | Giá trị/gram |
| :--- | :--- | :--- | :--- |
| A | 60 | 90 | 1,5 |
| B | 50 | 70 | 1,4 |
| C | 50 | 70 | 1,4 |

- **Tham lam** chọn A trước (cao nhất trên gram), còn 40 g, không đủ cho B hay C. Tổng **90**.
- **DP** tìm ra B + C, đúng 100 g. Tổng **140**.

Bảng `best` sau từng món (bước 10 g):

| Gram | 0–40 | 50 | 60 | 70 | 80 | 90 | 100 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Sau A | 0 | 0 | 90 | 90 | 90 | 90 | 90 |
| Sau B | 0 | 70 | 90 | 90 | 90 | 90 | 90 |
| Sau C | 0 | 70 | 90 | 90 | 90 | 90 | **140** |

Ô cuối: không lấy C thì được 90; lấy C thì được `best[50] + 70 = 140`. Chọn 140.

**Truy ngược để biết đã chọn món nào:** bắt đầu ở ô 100 g, xét từ món cuối về món đầu. Sau C, ô 100 đổi từ 90 thành 140 nên **có lấy C**, lùi về ô 50. Sau B, ô 50 đổi từ 0 thành 70 nên **có lấy B**, lùi về ô 0. Hết sức ăn nên không có A. Kết quả: B và C.

**Vì sao duyệt từ 100 về 0?** Thử một phần tôm 30 g, giá trị 60, sức ăn 120 g. Duyệt ngược cho 60, đúng. Duyệt xuôi cho 240, vì cùng một phần tôm bị tính bốn lần.

Các con số trên đã được chạy kiểm tra.

## 2. Câu hỏi về thuật toán

**1. Vì sao không dùng tham lam cho đơn giản?**
Tham lam gần đúng: trong case của tôi, xếp theo đ/gram kém 0–3,3% ở ba mức sức ăn mặc định; xếp theo đ/phần còn sát hơn, nhưng có trường hợp sai như ví dụ trên. DP bảo đảm tối ưu và cho luôn đáp án ở mọi mức sức ăn để tìm điểm hoà vốn. Khi có thêm bước ghép nhóm, nó xử lý được cả mức tối thiểu rau.

**2. Làm sao biết DP đúng?**
So với vét cạn trên nhiều bộ dữ liệu nhỏ ngẫu nhiên. Đó là kiểm chứng trên các ca thử, không phải chứng minh toán học.

**3. Độ phức tạp?**
Số phần món × số mức gram. 60 món, 3 phần, 180 mức là khoảng 32.400 phép so sánh. Gấp đôi số món thì phần này gấp đôi.

**4. "Phần thứ k" nghĩa là gì?**
Mỗi phần ăn thêm của cùng món là một vật riêng, giá trị nhỏ dần. Nhờ vậy bài toán vẫn là cái túi 0/1 và thực đơn tự đa dạng.

**5. Hệ số giảm dần lấy ở đâu?**
Hiện tượng chán dần có trong nghiên cứu; con số 0,6 / 0,8 / 0,9 là lựa chọn thiết kế và có thể chỉnh.

**6. Không có thực đơn nào thỏa ràng buộc thì sao?**
Trả về thông báo rõ ràng và chỉ ra ràng buộc gây ra, không trả danh sách rỗng khó hiểu.

**7. Nếu một món chỉ được gọi một lần?**
Đổi số phần tối đa của món đó thành 1. Thuật toán không cần sửa.

## 3. Câu hỏi về dữ liệu

**8. Giá này ở đâu ra, sai thì sao?**
Từ trang bán lẻ, có URL và ngày. Vì có thể sai nên tính ba kịch bản và ghi mức tin cậy.

**9. Vì sao dùng giá bán lẻ, không dùng giá vốn nhà hàng?**
Giá vốn không ai công bố. Giá bán lẻ là số tiền chính người ăn sẽ trả nếu tự mua, và kiểm tra được.

**10. Tỷ lệ ăn được của cua lấy từ đâu?**
Từ một bản sao không chính thức của bảng thực phẩm Nhật, cho cua tuyết và cua hoàng đế, nên độ tin cậy chỉ thấp đến trung bình. Ghẹ thì có trang chính thức của MEXT. Bảng Việt Nam 2007 phù hợp hơn nếu đọc được.

**11. Con số nào yếu nhất?**
Khối lượng một phần. Muốn chính xác phải cân thật.

**12. Kết luận nghiêng về không đáng thì nhà hàng này tệ à?**
Không. Chỉ xét giá trị nguyên liệu với hồ sơ đó; không tính chế biến, phục vụ và trải nghiệm.

## 4. Câu hỏi về Python và FastAPI

**13. Vì sao tách `main.py`, `schema.py`, `service/`?**
`main.py` nhận và trả request, `schema.py` quy định dữ liệu vào ra, `service/` tính toán. Nhờ tách riêng, có thể test thuật toán mà không cần chạy server.

**14. Pydantic làm gì cho bạn?**
Kiểm tra kiểu và khoảng giá trị trước khi vào logic. Ví dụ gửi chữ vào ô số thì FastAPI tự trả lỗi 422. Số âm chỉ bị chặn nếu trường có khai báo ràng buộc như `Field(gt=0)`; chỉ ghi `float` thì số âm vẫn lọt.

**15. Khi nào trả 404, 422, 400?**
404 khi không tìm thấy nhà hàng; 422 khi dữ liệu sai định dạng; 400 khi đúng định dạng nhưng yêu cầu không hợp lệ về nghiệp vụ. Phân biệt 400 và 422 là quy ước của dự án.

**16. Vì sao dùng `List` từ `typing` khi Python mới có `list`?**
Theo quy ước của khóa học. `typing.List` là tên cũ, Python 3.14 vẫn hỗ trợ và cho cùng ý nghĩa.

**17. Response Schema có lợi gì?**
Bảo đảm đầu ra đúng kiểu, `/docs` hiển thị rõ cấu trúc, và không lộ trường nội bộ.

**18. Hai người gọi API cùng lúc thì sao?**
Hồ sơ người ăn nằm trong request nên không lẫn nhau. Phần ghi dữ liệu phụ thuộc cách lưu trữ, sẽ trả lời khi chốt database.

## 5. Câu hỏi khó nhất

**19. Bạn mới định giá 9 nguyên liệu trong khoảng 172 món. Thiếu dữ liệu có đẩy kết luận về "không đáng" không?**
Có, vì món thiếu dữ liệu không thể được chọn. Vì vậy khi quá ít món có giá trị, hệ thống trả "Chưa đủ dữ liệu". Tôi đã thử thêm hai món giả định cho người dị ứng giáp xác: giá trị tăng từ 452.000 lên 494.000đ, vẫn dưới giá vé.

**20. Sao so nguyên liệu sống bán lẻ với bữa ăn đã nấu và phục vụ?**
Đúng là không cùng loại. Tôi chọn thước đo kiểm tra được và ghi rõ nó **thấp hơn** giá trị trải nghiệm. Kết luận trả lời câu "riêng nguyên liệu có đáng tiền không", không phải "bữa ăn có đáng không".

**21. Hệ số 0,65, 0,75, 1,25 ở đâu ra?**
Hệ số giá dựa trên khoảng giá tôm sú quan sát được. Hai hệ số kia là lựa chọn thiết kế. Tôi đã thử bộ hẹp hơn và rộng hơn: phía "nghiêng về đáng" hay "không đáng" không đổi, chỉ mức độ của người dị ứng đổi.

**22. Ai xác nhận món này không có giáp xác? Nếu chưa ai xác nhận thì API trả gì?**
Chỉ người dùng xác nhận, sau khi hỏi nhà hàng. Nếu chưa có, API trả "Chưa đủ dữ liệu" cùng danh sách món nên hỏi. Phần mềm không được tự đoán.

## 6. Câu hỏi khó về cách làm

**23. AI viết phần nào? Bạn sửa ngay một chỗ được không?**
Trả lời thật và chỉ đúng file. Chuẩn bị sẵn ba chỗ có thể sửa trực tiếp: hệ số giảm dần, số phần tối đa, thêm một món. Quy định khai báo AI phải theo giảng viên (Q-06).

**24. Tên là "AI-powered", vậy AI ở đâu?**
Nếu có Ollama: chỉ ra phần gợi ý nhóm món. Nếu không có: nói thẳng đây là thuật toán tối ưu và luật, và không dùng chữ "AI-powered".

**25. Đã có app tương tự rồi?**
Đúng, AYCE Damage Calculator cho buffet nướng. Của tôi tập trung vào trước khi mua vé, có dị ứng, hạng vé và dữ liệu Việt Nam. Tôi không chép code của họ.

**26. Người dị ứng tin theo rồi gặp sự cố thì sao?**
Hệ thống không bao giờ nói "an toàn". Món không rõ thành phần bị loại mặc định, và luôn nhắc hỏi nhà hàng.

**27. Làm một mình thì quy trình nhóm đâu?**
Vẫn dùng Issue, nhánh, Pull Request và review trước khi merge. Review của AI được ghi rõ là của AI.

**28. Nếu có thêm một tháng?**
Cân phần thật, so sánh nhiều hạng vé, trích xuất menu từ website.

## 7. Cách luyện

1. Viết lại bảng ở mục 1 ra giấy mà không nhìn, ba lần vào ba ngày khác nhau.
2. Giải thích luồng `main.py` → `schema.py` → `service/` cho một người không biết lập trình.
3. Mỗi feature xong: chọn 5 dòng code bất kỳ và nói vì sao cần chúng.
4. Nhờ Claude đóng vai giảng viên và hỏi ngẫu nhiên từ danh sách này.

**Nguyên tắc:** không giải thích được đoạn nào thì đơn giản hóa đoạn đó trước khi merge.
