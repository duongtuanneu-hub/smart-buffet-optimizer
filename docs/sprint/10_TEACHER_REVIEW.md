# 10 — Teacher Review (AI đóng vai)

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu lịch sử, nội dung bên dưới giữ nguyên. Dự án nay là sản phẩm cá nhân độc lập: các ràng buộc quản trị, yêu cầu phê duyệt bên ngoài, giới hạn chỉ làm Backend và deadline cũ **hết hiệu lực** (D-26 đến D-29 trong [DECISIONS](../../DECISIONS.md)). Phạm vi hiện hành: [Product Scope](../planning/12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

**Đây là AI đóng vai giảng viên Python cơ bản. Không phải ý kiến của giảng viên thật và không thay thế việc giảng viên duyệt.** Đề bài không công bố thang điểm (Q-04), nên tài liệu này chỉ ghi mức rủi ro, không cho điểm. Dự án chưa có code, vì vậy đây là nhận xét về **kế hoạch**.

## 1. Nhận xét chung

- **Điểm mạnh:** bài toán có thật, kết quả kiểm chứng được, có tách ba thành phần, có tính tới dữ liệu thiếu.
- **Điểm lo nhất:** đây là bài Python cơ bản. Tôi sẽ hỏi code của bạn, không hỏi tài liệu. Nếu bạn không tự sửa được một hàm, phần thông minh phía sau không cứu được.
- **Khuyên:** làm chắc một luồng từ đầu đến cuối trước, rồi mới thêm.

## 2. Các điểm có thể bị trừ

Giờ là **ước lượng, chưa đo**. "Đã có" nghĩa là đã nằm trong [planning/06](../planning/06_EFFORT_ESTIMATION.md), không cộng thêm.

| # | Rủi ro | Mức | Mục đề bài | Cách khắc phục | Giờ |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Không giải thích hoặc không sửa được code | Rất cao | 2, 6 | Tự viết ba phần ở P-18; luyện sửa trực tiếp trước mỗi lần merge | Đã có |
| 2 | Viết code hàng loạt khi API Spec chưa duyệt | Cao | 3, 6 | Gửi bản Spec ngắn sớm; trong lúc chờ chỉ làm spike, dữ liệu, học | Đã có (G2) |
| 3 | Phạm vi quá lớn: 15–20 endpoint so với "MVP gọn, tránh lan man" | Cao | 1 | Đánh dấu 5–6 endpoint chính trong Spec. Còn lại ghi là phụ, cắt được | 1 |
| 4 | Thiếu WBS, bảng phân công, hoặc không theo template | Cao | 3 | Lấy template trên Slack và Classroom ngay; WBS đủ Tantou, Schedule, Risk, buffer | Đã có (G2) |
| 5 | Quy trình nhóm chỉ là hình thức: tự tạo và tự merge PR | Trung bình | 5 | Mỗi PR gắn Issue, có tự review thật và bằng chứng test. Hỏi cách chấm (Q-02) | 0,25 mỗi PR |
| 6 | Không thấy OOP, dù đề bài nêu OOP trong kiến thức của module | Trung bình | Phần mở đầu | Dùng một cặp class nhỏ có lý do thật: bộ phân tích menu bằng AI và bản giả để test, cùng một phương thức | 1 |
| 7 | Logic lọt vào `main.py`, hoặc tách `APIRouter` khi chưa hỏi | Trung bình | 4 | Mỗi hàm endpoint chỉ nhận, gọi service, trả về. Hỏi Q-07 | 0,5 |
| 8 | `schema.py` quá dài, khó tìm | Thấp | 4 | Chia khối bằng comment theo nhóm chức năng, tên kết thúc bằng `Request` / `Response` | 0,5 |
| 9 | Quên `typing.List`, sai `-` và `_`, thiếu Response Schema | Trung bình | 4 | Một checklist trước PR; test duyệt danh sách URL và kiểm tra có `response_model` | 1 |
| 10 | Dùng nhiều thư viện ngoài khi chưa được đồng ý | Trung bình | 4 | Hỏi Q-08 kèm danh sách và lý do từng cái | 0,25 |
| 11 | Máy giảng viên không chạy được vì thiếu Ollama | Cao | 3 | Mọi thứ trừ AI chạy khi không có Ollama. Thử README trên một thư mục mới | 1 |
| 12 | Không có quyền vào repo private | Cao, dễ sửa | 3 | Hỏi Q-09 và mời tài khoản giảng viên | 0,25 |
| 13 | Không chứng minh được đã kiểm thử **toàn bộ** API trên `/docs` | Trung bình | 1, 2 | Bảng: endpoint, ca đúng, ca lỗi, ngày, kết quả | Đã có (tuần 4) |
| 14 | Lỗi trả 500 thay vì thông báo rõ | Trung bình | 2 | Test 404, 422, danh sách rỗng, AI tắt | Đã có |
| 15 | Số liệu giả định bị nói như sự thật | Trung bình | – | Ghi "giả định" trong response; cân thật khoảng 10 món nếu có dịp | 3, tùy chọn |
| 16 | Tên "AI-powered" nhưng AI không chạy | Trung bình | – | Theo D-14: không đạt ngưỡng thì bỏ chữ này | 0,25 |
| 17 | Báo cáo tuần chỉ có tài liệu, không có gì chạy | Trung bình | 2 | Từ tuần 1 luôn có một endpoint chạy được để cho xem | Đã có (G3) |

**Phần giờ phát sinh:** khoảng 6 giờ, chưa tính mục 15 và phần 0,25 giờ mỗi PR. [11](11_EFFORT_REASSESSMENT.md) đã cộng phần này vào kế hoạch; sau đó chỉ còn khoảng 2 giờ trước đóng băng, nên phải làm **thay cho** mục có điều kiện. Với 15–20 PR, phần 0,25 giờ mỗi PR là thêm 4–5 giờ nếu chưa nằm trong giờ tính năng.

## 3. Rủi ro "quá phức tạp" và "AI viết hộ"

**Dấu hiệu khiến tôi nghi ngờ**

- Code dùng cú pháp chưa học trên lớp mà bạn không nói được vì sao.
- Một PR rất lớn, hoàn hảo ngay lần đầu, không có lần sửa nào.
- Bạn trả lời bằng câu trong tài liệu thay vì mở đúng dòng code.
- Tài liệu dày hơn code nhiều lần.

**Cách tự bảo vệ**

| Việc | Cách làm |
| :--- | :--- |
| Nói thật trước khi bị hỏi | "Em dùng AI để nháp và review. Ba phần này em tự viết: một endpoint, cái túi cơ bản, hàm kết luận." Chỉ nói câu này khi nó đúng |
| Có phần đơn giản để dựa vào | Bản cái túi chưa có trần nhóm phải chạy và có test riêng |
| Giữ dấu vết học | Commit nhỏ, ghi lỗi đã gặp và cách sửa. Không tạo lịch sử giả |
| Giới hạn cú pháp | Không giải thích được trong một phút thì viết lại bằng `for` và `if` |
| Tập sửa trực tiếp | Mỗi tuần nhờ người khác chọn một thay đổi nhỏ, làm trong 10 phút, không dùng AI |

**Thứ tự nên bỏ nếu thấy quá sức:** theo thứ tự cắt ở [planning/03](../planning/03_MVP_PRIORITIZATION.md), mục 5. Với góc nhìn người chấm, một sản phẩm nhỏ mà bạn hiểu hết tốt hơn một sản phẩm lớn mà bạn hiểu một nửa.

## 4. Ba mươi câu hỏi vấn đáp

Không lặp lại 28 câu ở [research/11](../research/11_ORAL_EXAM_PREPARATION.md) và 5 câu ở [planning/08](../planning/08_WOW_FEATURE_STRATEGY.md). Gợi ý về FastAPI là kiến thức chung, **chưa chạy thử trong dự án**; hãy thử lại khi có code.

### Mức 1 — Nền tảng

**1. `if __name__ == "__main__":` để làm gì?**
Khối này chỉ chạy khi mở trực tiếp `main.py`. Khi test import `main`, server không tự bật.

**2. FastAPI và uvicorn khác nhau thế nào?**
FastAPI là khung để viết API. Uvicorn là server nhận kết nối HTTP rồi chuyển cho FastAPI.

**3. Vì sao tính kết luận dùng POST, không dùng GET?**
Request có danh sách dị ứng và hồ sơ, cần gửi trong body. Để trên URL thì dễ lộ trong log.

**4. Path, query và body khác nhau chỗ nào?**
Path chỉ đúng một đối tượng, ví dụ ID nhà hàng. Query để lọc. Body chứa dữ liệu có cấu trúc.

**5. `class DinerProfile(BaseModel)` nghĩa là gì?**
Class này kế thừa `BaseModel`, nên có sẵn việc kiểm tra kiểu và chuyển sang JSON. Đây là OOP trong dự án.

**6. Khi nào dùng list, dict, set?**
List cho danh sách món có thứ tự. Dict để tra giá theo tên nguyên liệu. Set để kiểm tra nhanh một chất có trong nhóm dị ứng không.

**7. Trang `/docs` ở đâu ra?**
FastAPI đọc endpoint và schema, tạo mô tả OpenAPI, rồi Swagger UI hiển thị mô tả đó.

**8. Trường bắt buộc và trường tùy chọn khai báo thế nào?**
Không có giá trị mặc định là bắt buộc. `Optional[int] = None` là tùy chọn. Chỉ ghi `Optional[int]` thì được phép `None` nhưng vẫn phải gửi.

**9. Hàm trong `service/` trả về `None` hay báo lỗi khi không tìm thấy?**
Chọn một cách và dùng thống nhất. Ví dụ trả `None`, rồi `main.py` đổi thành 404. Nhờ vậy `service/` không phụ thuộc HTTP.

**10. Tính giá trị một phần ghẹ trên giấy.**
125 g × 769.000đ/kg = 96.125đ. Ăn được 125 × 35% = 43,75 g, làm tròn thành 45 g.

### Mức 2 — Hiểu cách code hoạt động

**11. `round()` của Python có làm tròn ghẹ, ngao đúng ý bạn không?**
Ngao có 52,5 g ăn được. `round(52.5 / 5) * 5` cho 50, vì `round(10.5)` làm tròn về số chẵn. Dự án cần 55. Vì vậy phải viết hàm làm tròn riêng và có test.

**12. Tiền nên dùng `int` hay `float`?**
Số thực có sai số nhỏ, ví dụ `0.1 + 0.2` không đúng bằng `0.3`. Tiền Việt không cần số lẻ nên lưu `int`, chỉ làm tròn khi hiển thị. Không làm tròn trước khi so với giá vé.

**13. Service trả thiếu một trường bắt buộc của Response Schema thì sao?**
FastAPI báo lỗi phía server, client nhận 500. Đó là lỗi của mình, không phải của người gửi, nên không phải 422.

**14. Vì sao không viết `def f(items=[])`?**
List mặc định chỉ được tạo một lần và bị dùng chung giữa các lần gọi. Dùng `None` rồi tạo list mới trong hàm.

**15. Vì sao bắt lỗi cụ thể, không viết `except:` trống?**
`except:` trống che cả lỗi lập trình. Khi gọi AI, chỉ bắt lỗi kết nối, quá giờ và JSON sai.

**16. Endpoint gọi AI nên là `def` hay `async def`?**
Nếu thư viện gọi kiểu chờ (blocking) thì dùng `def`; FastAPI chạy nó ở luồng riêng. Đặt lệnh chờ trong `async def` có thể làm cả server đứng.

**17. Vì sao vừa thử trên `/docs` vừa viết pytest?**
`/docs` để người xem thử. Pytest chạy lại hàng trăm ca sau mỗi lần sửa và báo ngay chỗ hỏng.

**18. Người dùng gửi tên món là `'; DROP TABLE dishes; --` thì sao?**
Dùng tham số `?` của `sqlite3`, không ghép chuỗi. Khi đó nó chỉ là một cái tên lạ.

**19. Hai chữ "ghẹ" nhìn giống nhau nhưng `==` ra `False`. Vì sao?**
Unicode có thể lưu chữ có dấu thành một hoặc nhiều ký tự. Chuẩn hóa bằng `unicodedata.normalize("NFC", text)` trước khi so.

**20. Hai món có cùng điểm, thực đơn nào được chọn?**
Cả hai đều tối ưu. Ở chế độ Balanced, đổi rau muống lấy rau củ luộc vẫn ra 635.000đ. Vì vậy test so giá trị và ràng buộc, không so đúng danh sách.

### Mức 3 — Thiết kế và phản biện

**21. Bỏ trần 250 g mỗi nhóm thì thực đơn của Người 1 có đổi không?**
Có. Thực đơn hiện có 225 g giáp xác, trông như chưa chạm trần, nhưng bỏ trần thì giá trị tăng từ 793.000đ lên 803.000đ, vì thêm được đủ ba phần tôm (270 g giáp xác). Kết luận không đổi. Bài học: chạy lại, không đoán.

**22. Vì sao mức chưa đủ rau phải là "không khả thi" chứ không phải 0?**
Số 0 nghĩa là một thực đơn hợp lệ có giá trị 0. Bước ghép nhóm có thể chọn nhầm nó và bỏ qua yêu cầu 80 g rau.

**23. Balanced ít hơn Max Value 158.000đ. Thuật toán sai à?**
Không. Balanced tối ưu *điểm* có tính chán dần và yêu cầu rau, không tối ưu tiền. Response có hai trường riêng cho điểm và giá trị bán lẻ.

**24. Tính ngưỡng −15% mà không chạy lại engine?**
Mọi giá giảm cùng tỷ lệ thì tổng cũng giảm cùng tỷ lệ. 675.000 ÷ 793.275 − 1 ≈ −14,9%. Cách này không đúng nếu chỉ một giá thay đổi.

**25. Muốn thêm chế độ thứ tư, ví dụ "ít thịt", sửa ở đâu?**
Thêm giá trị vào danh sách chế độ ở `schema.py`, thêm bộ tham số và ràng buộc ở `service/`, thêm test. Hàm tối ưu không cần chép lại.

**26. Ngưỡng 70%, 80%, 5% có cơ sở gì?**
Đó là lựa chọn thiết kế, chưa có cơ sở khoa học. Chúng nằm ở một chỗ trong code, có tên rõ, để dễ đổi và dễ thử.

**27. Kết quả AI đã lưu, khi nào không được dùng lại?**
Khi đổi nội dung, model, câu lệnh hoặc danh sách nhãn. Vì vậy cả bốn thứ nằm trong khóa lưu.

**28. Dự án làm tròn 5 g, vậy còn "tối ưu" không?**
Tối ưu với khối lượng đã làm tròn, không phải với gram thật. Sai số làm tròn nhỏ hơn sai số của khối lượng phần, vốn đang là giả định.

**29. Ba kịch bản cùng đạt thì chắc chắn đáng không?**
Không. Ba kịch bản chỉ phủ khoảng giả định đã chọn, không phải xác suất. Nếu số thật nằm ngoài khoảng thì kết luận có thể sai.

**30. Không dùng AI, viết lõi cái túi ngay bây giờ.**

```python
def max_value(portions, capacity):
    best = [0] * (capacity + 1)
    for weight, value in portions:
        for grams in range(capacity, weight - 1, -1):
            best[grams] = max(best[grams], best[grams - weight] + value)
    return best[capacity]
```

Thử với ba món 60 g/90, 50 g/70, 50 g/70 và sức ăn 100 g: kết quả 140. Câu hỏi tiếp theo thường là "đổi vòng lặp thành chạy xuôi thì sao?", đã có ở research/11, mục 1.

## 5. Năm việc nên làm trước

1. Lấy template và gửi giảng viên các câu Q-02, Q-05, Q-07, Q-08, Q-09 trong một lần.
2. Gửi API Spec ngắn, đánh dấu endpoint chính và phụ.
3. Tự viết câu 30 trên giấy và trên máy, không nhìn tài liệu.
4. Chọn chỗ dùng OOP có lý do thật.
5. Thử cài theo README trên thư mục mới, không có Ollama.
