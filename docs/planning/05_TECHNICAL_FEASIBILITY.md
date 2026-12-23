# 05 — Technical Feasibility

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu lịch sử, nội dung bên dưới giữ nguyên. Dự án nay là sản phẩm cá nhân độc lập: các ràng buộc quản trị, yêu cầu phê duyệt bên ngoài, giới hạn chỉ làm Backend và deadline cũ **hết hiệu lực** (D-26 đến D-29 trong [DECISIONS](../../DECISIONS.md)). Phạm vi hiện hành: [Product Scope](12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Trạng thái: công nghệ **ứng viên**, chưa chốt. Ngày kiểm tra nguồn: 2026-12-23. Chưa cài hay chạy phần mềm nào; độ chính xác của AI và trích xuất **chưa đo**. Nền tảng đã có ở [research/02](../research/02_TECHNOLOGY_RESEARCH.md) và [research/03](../research/03_AI_FEASIBILITY.md); tài liệu này chỉ ghi phần mới.

## 1. Tóm tắt

| Phần | Khả thi? | Tin cậy | Điều kiện |
| :--- | :--- | :--- | :--- |
| Engine, kết luận, độ nhạy, câu nên hỏi | Có | Cao, đã thử bằng script tạm | – |
| CSV | Có | Cao | `python-multipart` |
| Excel | Có thể | Trung bình | `openpyxl` không khai báo hỗ trợ 3.14, phải thử |
| Văn bản dán vào → menu | Có thể | Trung bình | Phải qua bài kiểm tra ở mục 3; có dự phòng theo dòng |
| URL của 2–3 website chọn trước | Có thể | Trung bình | Phải xác nhận tên món có trong HTML gốc |
| URL bất kỳ | **Không** | Cao | – |
| AI phân loại món Việt | Chưa biết | Thấp | Phải qua bài kiểm tra ở mục 3 |

## 2. Website Menu Extraction

### Khảo sát

Đọc `robots.txt` trước ở mọi trang. Mẫu thuận tiện, không đại diện thị trường. Công cụ trả về văn bản đã chuyển đổi, nên không thấy HTML gốc.

| Nhóm | Thương hiệu | Số |
| :--- | :--- | :--- |
| Đủ tên món dạng chữ | [Cửu Vân Long](https://cuuvanlong.com/menu-buffet-cuu-van-long/), [Hoàng Yến](https://hoangyengroup.com/pages/hoang-yen-buffet), [D'Maris](https://www.dmaris.vn/menu-seafood) | 3/15 |
| PDF có chữ | [Anantara Mũi Né](https://www.anantara.com/uploads/minor/anantara/documents/anantara-mui-ne-resort/offer/2025/27-decseafood-buffet.pdf) (sự kiện năm 2025) | 1/15 |
| Ảnh | [Chef Dzung](https://chefdzung.com.vn/menu-buffet-nuong-lau-239k.html), [Lẩu Phan](https://lauphan.com/thuc-don), [Chao Xian](https://chaoxian.com.vn/thuc-don), [Dookki](https://dookkivietnam.com/menu/) (một phần) | 4/15 |
| Nghi cần JavaScript | Gogi, iSushi, Hutong, Kichi-Kichi, King BBQ, Maison Sen | 6/15 |
| Không có menu | Hotel Nikko Saigon | 1/15 |

`robots.txt` của Poseidon chặn công cụ của Claude nên không khảo sát.

### Các cách trích xuất

| Cách | Tái sử dụng | Điểm yếu | Đề xuất |
| :--- | :--- | :--- | :--- |
| Dán nội dung + AI sắp xếp | Cao nhất: mọi trang copy được chữ | Người dùng phải copy | **I2, cam kết** |
| Bộ quy tắc riêng từng website | Một website hoặc một mẫu | Hỏng khi đổi giao diện | **I3**, có điều kiện, 2–3 website |
| JSON-LD | Cao về lý thuyết | Chưa thấy ở trang nào | Thử vài dòng trong I3 |
| Luật nhận dạng chung | Trung bình | Lấy nhầm điều hướng, chi nhánh | Stretch S1 |
| Trình duyệt tự động | Cao | Nặng; có thể chỉ lộ ra ảnh | Không làm |

**Tái sử dụng nằm ở đâu?** Mọi nguồn (tay, CSV, Excel, văn bản, URL) đổ về **cùng một dạng bản xem trước** rồi đi chung một đường. Thêm website mới là thêm một mục cấu hình, không sửa phần còn lại.

Thư viện: [beautifulsoup4](https://pypi.org/project/beautifulsoup4/) là đủ. [trafilatura](https://pypi.org/project/trafilatura/) và [extruct](https://pypi.org/project/extruct/) không cần.

### An toàn

- **SSRF:** so khớp **chính xác** tên miền trong danh sách, chỉ HTTP/HTTPS, tắt chuyển hướng, giới hạn thời gian và dung lượng ([OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)).
- **robots.txt:** lỗi 5xx hoặc mất mạng thì coi như bị cấm; 404 nghĩa là không có hạn chế ([RFC 9309](https://www.rfc-editor.org/rfc/rfc9309.html)). Dự án chặt hơn chuẩn: gặp 401, 403, 429 thì cũng dừng. `robots.txt` không phải giấy phép sử dụng; điều khoản của ba website **chưa được đọc**, và phải đọc trước khi thêm từng website.
- **Prompt injection:** không có cách chặn tuyệt đối ([OWASP LLM01](https://genai.owasp.org/llmrisk/llm01-prompt-injection/)). Giảm hậu quả: AI không có công cụ, chỉ trả số dòng và nhãn trong danh sách đóng, người dùng xác nhận. Trang của [SEA-LION v5](https://huggingface.co/aisingapore/Qwen-SEA-LION-v5-9B-GGUF) ghi model chưa được căn chỉnh về an toàn, nên không dựa vào việc model tự từ chối.

## 3. AI Menu Intelligence

### Việc nào giao cho AI

| Việc | Ai làm | Vì sao |
| :--- | :--- | :--- |
| Tìm dòng nào là món, thuộc khu vực nào | **AI (I2)** | Trang mỗi nơi một kiểu, khó viết luật |
| Sửa dấu, lỗi chính tả | Từ điển, khớp mờ, khớp không dấu | Nhanh, giải thích được |
| Nhóm món, nguyên liệu chính | Từ điển trước, **AI cho phần còn lại (I1)** | Thử nghiệm: từ điển bỏ sót 33/172 món, nhập nhằng 14/172 |
| Dị ứng | Luật; AI chỉ được thêm cảnh báo | Bỏ sót nguy hiểm hơn báo thừa |
| Giá, kết luận, giải thích | Bảng giá, thuật toán, mẫu câu | AI có thể làm sai số |

### Công cụ

| Lựa chọn | Đánh giá |
| :--- | :--- |
| **Ollama** | MIT, có [thư viện Python](https://pypi.org/project/ollama/), nhận [JSON schema](https://docs.ollama.com/capabilities/structured-outputs). **Ứng viên chính** |
| LM Studio | [Điều khoản riêng](https://lmstudio.ai/app-terms), không mã nguồn mở. Dự phòng |
| mlx-lm | Trang PyPI không nhắc JSON schema. Bỏ qua |
| Apple Foundation Models | [SDK Python](https://pypi.org/project/apple-fm-sdk/) còn alpha, khai báo tới 3.12, cần Xcode. Bỏ qua |

### Model ứng viên

| Model | Dung lượng | License | Điểm tiếng Việt chung / văn hóa ([SEA-HELM](https://leaderboard.sea-lion.ai/detailed/VI)) |
| :--- | :--- | :--- | :--- |
| [Qwen-SEA-LION-v5-9B](https://huggingface.co/aisingapore/Qwen-SEA-LION-v5-9B-GGUF) | 5,8 GB | MIT | 68,1 / 40,5 |
| [qwen3.5:9b](https://ollama.com/library/qwen3.5/tags) | 6,6 GB | Apache-2.0 | Không tìm thấy |
| [bge-m3](https://ollama.com/library/bge-m3) (embedding, dự phòng) | 1,2 GB | MIT | Không áp dụng |

- Bảng SEA-HELM do chính nhóm làm SEA-LION công bố, nên không hoàn toàn độc lập.
- **Không tìm thấy bài đo nào về tên món Việt.** Vì vậy phải tự đo.
- Tốc độ ước tính từ [số đo cộng đồng](https://omlx.ai/benchmarks/9pxweajq) trên M1 Pro 32 GB, không phải trên Ollama: khoảng 40 giây cho 33 món. Đủ cho lúc import, không đủ cho từng request.

**Embedding là gì?** Biến tên món thành dãy số sao cho tên gần nghĩa thì gần nhau, rồi lấy nhãn của món đã gán nhãn gần nhất. Nó vẫn là AI chạy lúc runtime, không bịa ra nhãn mới, nhưng không sắp xếp được văn bản.

### I2: AI trả số dòng, không trả tên món

1. Code đánh số từng dòng của văn bản dán vào, gửi mỗi lần khoảng 30 dòng.
2. AI trả: dòng nào là món, thuộc khu vực nào.
3. Code lấy tên món **từ dòng gốc**.

Nhờ vậy AI không thể bịa hay "sửa" tên món. Nếu AI trả tên, việc nó sửa "Ghe" thành "Ghẹ" có thể khiến bước đối chiếu làm mất một món giáp xác. Dòng bị bỏ qua vẫn hiện trong bản xem trước để người dùng lấy lại.

Giới hạn ngữ cảnh mặc định của Ollama [tùy theo bộ nhớ](https://docs.ollama.com/context-length), nên phải đặt rõ và phát hiện kết quả bị cắt. Cả menu 172 món có thể mất vài phút; khi demo chỉ dán một đoạn ngắn.

### Spike và bài kiểm tra đi tiếp hay dừng

**Spike tuần 1 (thuộc G4):** cài Ollama (0.31.2 trở lên, vì bản cũ [bỏ qua schema khi tắt suy nghĩ](https://github.com/ollama/ollama/issues/14645)), chạy 20 tên món và một đoạn menu. Chưa có bằng chứng Ollama tắt được chế độ suy nghĩ với SEA-LION v5; nếu không được thì dùng qwen3.5:9b.

**Dữ liệu kiểm tra của I2 (cam kết).** Một đoạn văn bản để chỉnh câu lệnh, và **ba đoạn khác** từ ba website để chấm, mỗi đoạn khoảng 50–80 dòng, tổng cộng ít nhất 100 dòng là món. Gán nhãn từng dòng "món / không phải món" trước khi chạy.

**Dữ liệu kiểm tra của I1 (chỉ làm khi làm I1).** Chạy từ điển trên khoảng 200–250 tên món từ các website đã khảo sát, trừ Cửu Vân Long vì từ điển được viết dựa trên menu này. Chỉ gán nhãn **40 tên từ điển bỏ sót** và **30 tên có chất gây dị ứng đã biết**, cộng 30 tên riêng để chỉnh. Lần thử trước từ điển bỏ sót khoảng 19%, nên 100 tên là không đủ.

| Tính năng | Chỉ số | Ngưỡng đạt |
| :--- | :--- | :--- |
| **I2** | Tìm được món thật (recall) | ≥ 90% |
| | Dòng được chọn đúng là món (precision) | ≥ 90%, và cao hơn cách tách mỗi dòng một món |
| **I1** | Đúng nhóm, trên 40 tên từ điển bỏ sót | ≥ 28/40 |
| | Sai mà không nói "không rõ" | ≤ 6/40 |
| | Món có chất gây dị ứng đã biết mà không được cảnh báo | 0/30. Dù có lọt, món vẫn bị loại vì chưa được người dùng xác nhận |
| Cả hai | JSON sai sau một lần thử lại | Báo số lần, không đặt ngưỡng |

**Đọc kết quả cho đúng**

- Ba đoạn văn bản và 40 tên là mẫu nhỏ. Ví dụ với 40 tên: model đúng thật 70% vẫn trượt khoảng 4 trên 10 lần thử. Ngưỡng này để ra quyết định, không phải để tuyên bố độ chính xác.
- 0/30 chỉ cho phép nói tỷ lệ bỏ sót có thể vẫn tới khoảng 10%, và chỉ với tên tương tự. Nó không nói gì về chất ẩn trong món như bánh khọt.

**Nếu trượt**

| Kết quả | Hành động |
| :--- | :--- |
| I2 đạt | Giữ AI, được dùng chữ "AI-powered" |
| I2 trượt | Dùng cách tách theo dòng. Hỏi chủ dự án có đổi sang I1 để giữ AI không |
| I1 trượt | Thử `bge-m3` trên cùng bộ, dùng 30 tên chỉnh cùng từ điển làm mẫu có nhãn và một ngưỡng giống nhau để trả "không rõ" |
| Không phần nào đạt | Bỏ AI và chữ "AI-powered" |

### Cách ghép vào FastAPI (gợi ý)

Gọi AI trong một file riêng ở `service/`; có thời gian chờ tối đa; lưu kết quả theo nội dung gửi đi, model, phiên bản câu lệnh và phiên bản danh sách nhãn; test bằng bộ phân loại giả nên không cần model.

## 4. Engine và phần suy luận

Đã thử bằng script tạm trên 9 nguyên liệu ở [research/04](../research/04_OPTIMIZATION_ALGORITHMS.md), giá thực trả 675.000đ, tối đa 3 phần mỗi món, trần 250 g mỗi nhóm:

| Người ăn | Giá vé trần: thận trọng / cơ sở / lạc quan | Kết luận |
| :--- | :--- | :--- |
| 450 g, đủ món | 426.000 / 793.000 / 1.487.000 | Nghiêng về đáng |
| 450 g, dị ứng giáp xác | 230.000 / 452.000 / 847.000 | Nghiêng về không đáng |
| 300 g, đủ món | 311.000 / 580.000 / 1.088.000 | Nghiêng về không đáng |
| 450 g, dị ứng giáp xác và nhuyễn thể | 111.000 / 227.000 / 426.000 | Không đáng |

Các dòng dị ứng giả định người dùng đã xác nhận mọi món còn lại.

**Độ nhạy**, người ăn đủ món, từng số đổi ±25%: giá ghẹ làm giá trần dao động 721.000–865.000đ, tiếp theo là tỷ lệ ăn được của ghẹ (723.000–839.000đ) và giá cua (741.000–846.000đ). Không số đơn lẻ nào làm kịch bản cơ sở đổi; phải **mọi** giá cùng thấp hơn 15%. Toàn bộ 60 lần chạy hết khoảng 0,03 giây.

**Nên hỏi gì trước**, người dị ứng giáp xác, chưa xác nhận món nào:

| Sau khi xác nhận | Giá trần cơ sở | Số kịch bản đạt | Hỏi tiếp? |
| :--- | :--- | :--- | :--- |
| Ốc hương | 179.000 | 0/3 | Có |
| + Cá hồi | 354.000 | 0/3 | Có |
| + Ngao | 434.000 | 1/3 | **Dừng**: hỏi hết cả sáu món cũng vẫn 1/3 |

Trong case này không có cách nào chỉ hỏi hai món mà đủ. Trên 200 menu giả lập 30 món, trung vị là 2 câu hỏi, nhiều nhất 16. Cách chọn món là tham lam, **không** bảo đảm luôn ít câu nhất. Bảng trên cũng giả định nhà hàng trả lời thuận lợi cho cả ba món.

**Ba chế độ**, 9 nguyên liệu và 2 món rau, thực đơn tối đa ở 450 g:

| Chế độ | Giá trị | Số món | Số nhóm | Sao trung bình |
| :--- | :--- | :--- | :--- | :--- |
| Max Value | 793.000đ | 4 | 3 | 2,30 |
| Balanced | 635.000đ | 7 | 4 | 2,58 |
| Personalized (s = 1) | 664.000đ | 5 | 3 | 3,80 |

## 5. Phù hợp với đề bài

- `main.py` khai báo toàn bộ endpoint, ước chừng 15–20, chưa chốt. **Không** dùng `APIRouter` khi chưa hỏi giảng viên (Q-07).
- `schema.py` chứa mọi schema; `service/` chia theo nhóm: dữ liệu, import, hiểu món, AI, trích xuất, giá trị, tối ưu, tư vấn.
- Core cần ngoài FastAPI: `python-multipart`, `rapidfuzz`; Excel thêm `openpyxl`, `defusedxml`. Test cần `pytest` và `httpx2` hoặc `httpx`. Intelligence thêm `ollama`; I3 thêm `beautifulsoup4`. **Giảng viên chưa xác nhận thư viện ngoài** (Q-08); phương án thay thế ở [07](07_RISK_AND_FALLBACK_PLAN.md).
- **Xem trước rồi xác nhận:** hướng gợi ý là client gửi lại danh sách đã sửa, server kiểm tra lại từ đầu rồi mới lưu, nên không cần lưu bản nháp.
- Lưu trữ: `sqlite3` có sẵn là ứng viên chính (P-09).

## 6. Chưa kiểm chứng

Tên món có trong HTML gốc của ba website hay không; điều khoản sử dụng của họ; độ chính xác AI; Ollama trên máy này; `openpyxl` trên Python 3.14.
