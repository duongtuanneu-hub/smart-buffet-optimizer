# 01 — Website Extraction Deep Dive

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu lịch sử, nội dung bên dưới giữ nguyên. Dự án nay là sản phẩm cá nhân độc lập: các ràng buộc quản trị, yêu cầu phê duyệt bên ngoài, giới hạn chỉ làm Backend và deadline cũ **hết hiệu lực** (D-26 đến D-29 trong [DECISIONS](../../DECISIONS.md)). Phạm vi hiện hành: [Product Scope](../planning/12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Trạng thái: **đề xuất**, chưa được chủ dự án duyệt. Ngày kiểm tra: 2026-12-23. Tiếp nối [planning/05, mục 2](../planning/05_TECHNICAL_FEASIBILITY.md); tiêu chí I2, I3 ở [planning/04](../planning/04_USER_STORIES_ACCEPTANCE_CRITERIA.md).

Nhãn: **[Đã xác minh]** đã đọc nguồn hoặc đã chạy thử · **[Suy ra]** kết luận từ bằng chứng gián tiếp · **[Giả định]** · **[Cần đo]**.

## 1. Kết luận nhanh

1. **Câu hỏi lớn nhất gần như đã có lời giải.** Tên món của cả ba website nằm trong HTML máy chủ trả về, không cần JavaScript [Suy ra, tin cậy cao]. Chủ dự án xác nhận lại trong 5 phút (mục 3).
2. **Không cần viết bộ quy tắc HTML riêng cho từng website.** Lấy chữ thành từng dòng, cắt đúng đoạn menu, rồi đi tiếp chung đường với I2. Mỗi website chỉ là vài dòng cấu hình.
3. **Estimate giữ khoảng 7,5 giờ** cho 2 website (tính lại: 7,7). Cách mới rẻ hơn cách cũ khoảng 1 giờ, nhưng phần tốn giờ là an toàn, tải trang và test, không phải đọc HTML.
4. **Đề xuất:** Cửu Vân Long trước, Hoàng Yến thứ hai, D'Maris để Stretch. I3 vẫn là mục **có điều kiện**.
5. **Còn chặn:** không tìm thấy điều khoản nói về việc sao chép hay truy cập tự động ở cả ba website. Không tìm thấy không có nghĩa là được phép. Chủ dự án phải quyết định.

## 2. Ba website

### 2.1. Vì sao kết luận được "không cần JavaScript"?

Công cụ đọc web của Claude chỉ trả văn bản đã chuyển đổi. Vì vậy đã làm một phép thử đối chứng [Đã xác minh]:

| Trang thử (trang luyện tập scraping công khai) | Kết quả |
| :--- | :--- |
| `quotes.toscrape.com/` (chữ nằm sẵn trong HTML) | Đọc được tên tác giả |
| `quotes.toscrape.com/js/` (chữ do JavaScript tạo ra) | Không có câu trích hay tác giả nào |

Công cụ không chạy JavaScript, mà vẫn đọc được tên món ở ba website. Vậy tên món có trong HTML gốc. Tài liệu của công cụ web fetch trên Claude API cũng ghi không hỗ trợ trang dựng bằng JavaScript; đó có thể không phải cùng một công cụ, nên bằng chứng chính là phép thử trên.

Chưa loại trừ: website trả nội dung khác cho máy của chủ dự án (chống bot, theo vùng).

### 2.2. Kết quả từng website

| | [Cửu Vân Long](https://cuuvanlong.com/menu-buffet-cuu-van-long/) | [Hoàng Yến Buffet](https://hoangyengroup.com/pages/hoang-yen-buffet) | [D'Maris](https://www.dmaris.vn/menu-seafood) |
| :--- | :--- | :--- | :--- |
| `robots.txt` cho phép trang menu | Có | Có | Có |
| Nền tảng | WordPress | Haravan [Suy ra từ `cdn.hstatic.net`] | Wix [Suy ra từ `static.wixstatic.com`] |
| Số món đọc được (đếm bằng AI, gần đúng) | 172, 9 khu vực | 126, 4 nhóm, cộng 17 đồ uống | 12 món ở trang hải sản |
| Dạng lặp | Tiêu đề cấp 3, rồi gạch đầu dòng, mỗi dòng một món | Tiêu đề cấp 3 in đậm, mỗi đoạn một món | Ảnh rồi chú thích chữ, mỗi chú thích một món |
| Số trang cần tải để đủ menu | 1 | 1 | 9 trang thực đơn, cộng 1 trang tổng |
| Giá vé trên cùng trang | Không | Có | Không |
| Cái bẫy | Tên khu vực xuất hiện hai lần: ở menu điều hướng và ở nội dung | Tên món kèm giờ phục vụ: "Cua rang me (tối các ngày trong tuần…)"; có đánh giá khách và form đặt bàn | Menu bị chia nhỏ; chỉ mới đọc 1 trang |
| JSON-LD | Không thấy, **chưa loại trừ** | Không thấy, **chưa loại trừ** | Không thấy, **chưa loại trừ** |

Công cụ bỏ thẻ `<script>` nên không thể kết luận về JSON-LD. Tên thẻ HTML thật (`li`, `p`, `h3`) cũng là suy ra.

### 2.3. Địa chỉ JSON công khai

| Thử | Kết quả | Kết luận |
| :--- | :--- | :--- |
| `cuuvanlong.com/wp-json/wp/v2/pages?slug=…` | Có trả JSON, `robots.txt` không cấm, nhưng **nội dung rỗng** (`content.rendered = ""`), sửa lần cuối 17/10/2026 | Không dùng được để lấy món. Có thể menu nằm ở trường riêng của giao diện |
| `hoangyengroup.com/pages/hoang-yen-buffet.json` | 404 | Không có |
| D'Maris (Wix) | Không thử | Không biết địa chỉ công khai nào |

Vậy phải đọc HTML. Không quét thêm địa chỉ khác.

### 2.4. Điều khoản sử dụng

| Website | Tìm thấy gì |
| :--- | :--- |
| Cửu Vân Long | Chỉ có "Chính sách thành viên", không nói về sao chép hay truy cập tự động. Không thấy dòng bản quyền |
| Hoàng Yến | Chân trang: "Copyright © 2026 Hoang Yen Group. All rights reserved." Không có link điều khoản. Trang chính sách bảo mật cũ trả 404. Điều khoản của **kênh giao hàng** `deli.hoangyengroup.com` không nói về sao chép, robot hay sở hữu trí tuệ, và áp dụng cho kênh đó |
| D'Maris | "All rights reserved". Không thấy link điều khoản. `robots.txt` có dòng `Content-Signal: search=yes, ai-input=yes, ai-train=yes`, kèm chú thích đây là cách báo cho hệ thống AI biết được dùng nội dung ra sao |

Đây là điều **quan sát được**, không phải tư vấn pháp lý. Cách dùng thận trọng nếu chủ dự án đồng ý:

- Chỉ lấy khi người dùng bấm, mỗi lần một trang, không chạy định kỳ.
- Chỉ lưu tên món, khu vực, URL và thời điểm lấy. Không lưu ảnh, mô tả hay HTML.
- Không commit bản chép của website. Demo là bài học, không công khai dữ liệu.
- Muốn chắc chắn hơn thì chủ dự án tự hỏi nhà hàng.

## 3. Chủ dự án tự kiểm tra (5 phút mỗi website)

Làm trên Chrome:

1. Mở trang menu. Bấm `Cmd + Option + U` (View Source). Đây là HTML gốc, chưa chạy JavaScript.
2. `Cmd + F`, gõ một tên món: "Thăn bò ngoại steak" (Cửu Vân Long), "Nghêu hấp" (Hoàng Yến), "Sò Huyết Hấp" (D'Maris).
   - **Có** → đạt. Chép lại thẻ bao quanh, ví dụ `<li>…</li>`.
   - **Không** → thử gõ một phần không dấu của tên, ví dụ "steak". Vẫn không có thì website đó bị loại.
   - Không dùng tab Elements của DevTools: tab đó hiện trang **sau khi** chạy JavaScript.
3. Tìm `application/ld+json`. Nếu có, xem bên trong có chữ `MenuItem` hay không.
4. Tìm một câu ngay **trước** món đầu và một câu ngay **sau** món cuối. Chọn câu chỉ xuất hiện một lần. Đây là hai mốc cắt.
5. Kéo xuống chân trang, tìm "Điều khoản" hoặc "Chính sách". Ghi ngày xem và kết quả.

## 4. So sánh công cụ

### 4.1. Thư viện

Phiên bản, license, Python đọc trên PyPI ngày 23/12/2026 [Đã xác minh]. **Chưa cài thư viện nào**, nên "khai báo 3.14" không phải là "đã chạy được".

| Công cụ | Bản mới nhất | License | Python 3.14 | Apple Silicon / phụ thuộc | Hợp người mới | Dùng cho dự án |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `html.parser` | Có sẵn trong Python | PSF | Có, đã chạy thử | Không cần gì | Trung bình | **Dự phòng** nếu không được dùng thư viện ngoài |
| [beautifulsoup4](https://pypi.org/project/beautifulsoup4/) | 4.15.0 (06/2026) | MIT | Khai báo chung Python 3 | `soupsieve`, `typing-extensions` | **Cao** | **Chọn** |
| [trafilatura](https://pypi.org/project/trafilatura/) | 2.4.0 (11/2026) | Apache-2.0 | Khai báo | Chưa kiểm tra phụ thuộc | Cao | Không: thiết kế để lấy bài viết [Giả định: có thể bỏ sót danh sách ngắn] |
| [readability-lxml](https://pypi.org/project/readability-lxml/) | 0.9 (08/2026) | Apache-2.0 | Khai báo | Dùng `lxml`, có [bản cho 3.14 trên Mac ARM](https://pypi.org/project/lxml/) | Trung bình | Không, cùng lý do |
| [extruct](https://pypi.org/project/extruct/) (JSON-LD) | 0.18.0 (11/2024) | BSD | Chỉ khai báo tới 3.12 | `rdflib`, `mf2py` | Trung bình | Không: nếu có JSON-LD thì `json` có sẵn là đủ |
| [playwright](https://pypi.org/project/playwright/) | 1.66.1 (12/2026) | Apache-2.0 | Khai báo | Có gói ARM 49 MB, còn phải tải thêm trình duyệt | Thấp | Không: ba website đã chọn không cần JavaScript (suy ra, chờ mục 3) |
| [pypdf](https://pypi.org/project/pypdf/) | 7.4.2 (12/2026) | BSD-3 | Khai báo | Python, không cần chương trình ngoài | **Cao** | **Stretch**, cho PDF có chữ |
| [pdfplumber](https://pypi.org/project/pdfplumber/) | 0.11.11 (11/2026) | MIT | Khai báo | Dựa trên `pdfminer.six` | Trung bình | Chỉ khi PDF nhiều cột làm pypdf đọc lẫn dòng |

### 4.2. OCR (đọc chữ trong ảnh)

| Công cụ | Bản, license | Python 3.14 | Tiếng Việt | Vấn đề |
| :--- | :--- | :--- | :--- | :--- |
| Tesseract + [pytesseract](https://pypi.org/project/pytesseract/) | 0.3.13 (08/2024), Apache-2.0 | Khai báo tới 3.12 | [Có dữ liệu `vie`](https://tesseract-ocr.github.io/tessdoc/Data-Files-in-different-versions.html) | Phải cài chương trình ngoài. Một [khảo sát 2025](https://arxiv.org/html/2506.05061v1) ghi độ chính xác tiếng Việt còn hạn chế do dấu và ảnh nhiễu |
| Apple Vision qua [ocrmac](https://pypi.org/project/ocrmac/) | 1.0.1 (01/2026), MIT | Khai báo tới 3.12 | **Không tìm thấy xác nhận** | Chỉ chạy trên Mac |
| [PaddleOCR](https://pypi.org/project/paddleocr/) | 3.8.0 (12/2026), Apache-2.0 | Khai báo tới 3.13 | [Có mã `vi`](https://www.paddleocr.ai/v3.6.0/en/version3.x/algorithm/PP-OCRv5/PP-OCRv5_multi_languages.html) | Có [bản chỉnh của cộng đồng](https://essamamdani.com/ai-models/hf-vphuc-pp-ocrv5-mobile-rec-vi) nói bản gốc thiếu một số chữ có dấu. Nặng |
| [EasyOCR](https://pypi.org/project/easyocr/) | 1.7.2 (09/2024), Apache-2.0 | Không ghi | [Có `vi`](https://www.jaided.ai/easyocr/) | Hơn hai năm chưa có bản mới |

**Rủi ro riêng của dự án:** OCR sai dấu có thể biến "Ghẹ" thành "Ghe". Từ điển phải khớp không dấu và người dùng phải xác nhận. Không đưa OCR vào MVP.

**Cách rẻ hơn:** mở ảnh menu bằng Preview trên Mac, bôi đen chữ (Live Text), copy, dán vào I2. Không cần viết code. Chưa rõ Live Text đọc tiếng Việt tốt đến đâu **[Cần đo]**, thử mất khoảng 1 phút.

### 4.3. Khả năng theo loại menu

| | HTML có chữ | Dựng bằng JS | Ảnh | PDF có chữ | Hỗn hợp |
| :--- | :--- | :--- | :--- | :--- | :--- |
| BeautifulSoup | **Tốt** | Không | Không | Không | Chỉ phần chữ |
| Trafilatura, Readability | Không chắc với danh sách | Không | Không | Không | Không chắc |
| JSON-LD | Chỉ khi website có khai báo | Chỉ khi nằm trong HTML gốc | Không | Không | Chỉ phần khai báo |
| Playwright | Tốt nhưng thừa | **Có** | Không | Không | Phần chữ |
| pypdf, pdfplumber | Không | Không | Không | **Tốt**, nhiều cột có thể lẫn | Chỉ phần chữ |
| OCR | Không cần | Phải chụp màn hình | Có, cần đo | Cho bản scan | Phần ảnh |
| **I2: người dùng dán** | **Tốt** | **Tốt**, nếu bôi đen được chữ | Qua Live Text, cần đo | **Tốt** | Phần copy được |

I2 vẫn phủ rộng nhất. I3 không thay I2 mà bớt thao tác cho website quen.

### 4.4. Repo mở trên GitHub

Đã tìm một lượt. **Không thấy repo nào vừa nhận URL, vừa trả menu có cấu trúc, vừa phù hợp.** Phần lớn kết quả là dịch vụ trả phí trên Apify.

| Repo | License | Nhận xét |
| :--- | :--- | :--- |
| [devapurva/zomato-menu-scraper](https://github.com/devapurva/zomato-menu-scraper) | GPL-3.0 | Chỉ cho Zomato, 2 commit. Không chép code vì GPL kéo theo nghĩa vụ license |
| [markitdown](https://pypi.org/project/markitdown/) 0.1.10 | MIT | Đổi nhiều loại file thành Markdown, khai báo 3.14, còn beta. Ý tưởng "mọi nguồn thành văn bản" giống đề xuất ở đây. Tác giả cảnh báo phải lọc đầu vào không tin cậy. Thừa cho MVP |
| [crawl4ai](https://pypi.org/project/crawl4ai/) 0.9.6 | Apache-2.0 | Dùng trình duyệt, khai báo tới 3.13. Quá nặng |

## 5. Pipeline đề xuất

```text
URL ─► có trong danh sách? ─► robots.txt ─► tải an toàn ─► HTML thành dòng ─► cắt đoạn menu ─┐
Dán văn bản (I2) ────────────────────────────────────────────────────────────► tách dòng ───┤
PDF có chữ (Stretch) ─► pypdf ───────────────────────────────────────────────► tách dòng ───┤
                                                                                             ▼
                           phân loại dòng (AI hoặc luật) ─► xem trước ─► người dùng xác nhận ─► lưu
```

### 5.1. Mỗi website là cấu hình, không phải code

| Trường | Ví dụ (mốc cuối phải kiểm tra lại ở mục 3) |
| :--- | :--- |
| `url` | `https://cuuvanlong.com/menu-buffet-cuu-van-long/` |
| `start_text` | "*Thực đơn có thể điều chỉnh tùy theo tình hình thực tế tại nhà hàng" |
| `end_text` | "Hệ Thống Cửu Vân Long" |
| `terms_checked_on` | Ngày chủ dự án đọc điều khoản |

Không thấy một trong hai mốc thì **báo lỗi "trang đã thay đổi, hãy dán nội dung"**, không đoán. Nhờ vậy khi website đổi giao diện, lỗi hiện rõ thay vì lấy nhầm dữ liệu.

### 5.2. Đã chạy thử phần nào?

Script tạm, thư viện chuẩn, Python 3.14.0, HTML **tự tạo** mô phỏng ba dạng ở mục 2.2 (không phải HTML thật):

| Thử | Kết quả |
| :--- | :--- |
| Một hàm tách dòng chung cho cả ba dạng, rồi cắt theo hai mốc | Ra đúng danh sách mong đợi ở cả ba mẫu |
| Chữ trong `<script>` | Bị bỏ, đúng ý |
| 11 URL xấu (tên miền gần giống, IP, `user:pass@`, cổng lạ, `file://`, thêm `?utm=`…) so với danh sách URL chính xác | Chặn cả 11 |
| `robotparser` với quy tắc của ba website (đã rút gọn) | Cho phép cả ba trang menu |
| `robotparser` với quy tắc có dấu `*` ở giữa đường dẫn | **Sai:** cho phép đường dẫn đáng lẽ bị cấm |

Ba bài học cho lúc viết code:

1. **Tách dòng theo thẻ khối** (`p`, `li`, `h3`, `br`…), không theo từng mẩu chữ. `stripped_strings` của BeautifulSoup sẽ cắt `Ghe hấp <b>sả</b>` thành hai dòng, làm hỏng tên món.
2. **Danh sách URL chính xác** đơn giản và chặt hơn danh sách tên miền: chỉ cần `if url not in SUPPORTED_PAGES`. Đổi lại, URL dư dấu `/` hay `?utm=` cũng bị từ chối, nên thông báo lỗi phải liệt kê URL được hỗ trợ.
3. `robotparser` trên máy này không hiểu dấu `*` ở giữa. Không ảnh hưởng ba trang đã chọn, nhưng thêm website mới thì phải đọc `robots.txt` bằng mắt.

### 5.3. Tải an toàn

- `httpx` [mặc định không theo chuyển hướng và chờ tối đa 5 giây khi mạng im](https://www.python-httpx.org/quickstart/). 5 giây này **không phải tổng thời gian**, nên cần thêm giới hạn riêng.
- Đọc từng phần (stream), dừng khi quá dung lượng, ví dụ 2 MB [Giả định, đo lại với trang thật].
- Chỉ nhận `text/html`. Không chạy JavaScript, không tải ảnh.
- URL cố định cộng HTTPS làm rủi ro SSRF còn thấp. Phần DNS rebinding đã chấp nhận ở [planning/07](../planning/07_RISK_AND_FALLBACK_PLAN.md).

### 5.4. Có cần AI cho URL không?

**Không bắt buộc, và nên nói thật điều đó.** Sau khi cắt, Cửu Vân Long và Hoàng Yến gần như mỗi dòng một món. Nếu giữ dấu hiệu dòng nào là tiêu đề thì có luôn khu vực. Luật đơn giản có thể đủ [Cần đo].

Theo tốc độ ước tính ở planning/05 (40 giây cho 33 món), gửi AI cả trang mất khoảng **3,5 phút** cho 172 món và **2,5 phút** cho 126 món. Quá lâu để demo trực tiếp. Con số này theo thiết kế cũ (mỗi dòng một đối tượng JSON). Với cách trả danh sách số ở [02](02_LOCAL_AI_DEEP_DIVE.md), mục 5, ước tính còn khoảng 46 giây cho 172 dòng, chưa đo. Lý do chính để dùng luật cho URL vì vậy là văn bản sau khi cắt đã gần như mỗi dòng một món.

Đề xuất: **URL dùng luật trước**, AI là lựa chọn thêm. **AI chạy ở I2**, nơi văn bản lộn xộn và luật kém. I3 vẫn chạy khi Ollama tắt. Hệ quả: I3 không được tính là bằng chứng cho chữ "AI-powered".

## 6. Đánh giá lại 7,5 giờ

Giờ của chủ dự án, đã gồm đọc hiểu code. `E = (O + 4M + P) / 6`, tính bằng script. Độ tin cậy: thấp – trung bình, chưa có số liệu quá khứ.

**Giả định:** C3 (xem trước, xác nhận) và I2 (tách dòng) đã xong; 2 website đều đạt mục 3; `httpx` và `beautifulsoup4` được giảng viên cho phép; Claude viết nháp.

| # | Việc con | O | M | P | E |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | View Source, đọc điều khoản, ghi lại (2 website) | 0,5 | 0,75 | 1,5 | 0,8 |
| 2 | Endpoint và schema: URL vào, xem trước ra, kèm nguồn và thời điểm | 0,5 | 0,75 | 1,5 | 0,8 |
| 3 | Danh sách URL và test từ chối (chống SSRF) | 0,25 | 0,5 | 1 | 0,5 |
| 4 | Đọc `robots.txt`, xử lý lỗi theo AC4 | 0,5 | 0,75 | 1,5 | 0,8 |
| 5 | Tải an toàn: thời gian, dung lượng, chuyển hướng, loại nội dung | 0,5 | 1 | 2 | 1,1 |
| 6 | HTML thành dòng, cắt theo mốc | 0,5 | 1 | 2 | 1,1 |
| 7 | Nối vào bản xem trước, thông báo trang chỉ có ảnh | 0,25 | 0,5 | 1,25 | 0,6 |
| 8 | Test với HTML tự tạo và mạng giả | 0,5 | 1 | 2 | 1,1 |
| 9 | Thử thật trên `/docs`, sửa, PR, tập giải thích | 0,5 | 0,75 | 1,5 | 0,8 |
| | **Tổng, 2 website** | **4,0** | **7,0** | **14,25** | **7,7** |

| Phương án | E (giờ) |
| :--- | :--- |
| Bộ quy tắc HTML riêng cho 2 website (việc 6 thành 1/2/4) | 8,8 |
| **Lấy chữ rồi vào đường I2, 2 website** | **7,7** |
| Như trên, chỉ Cửu Vân Long (giảm việc 1 và 6) | 7,2 |
| Thêm mỗi website cùng dạng về sau | Khoảng 0,6 |

**Đọc bảng**

- Ý tưởng "không cần adapter" đúng và tiết kiệm khoảng 1 giờ, nhưng khi tách việc ra thì cách cũ là 8,8 chứ không phải 7,5. **Không có cơ sở để giảm 7,5 giờ.**
- Bỏ một website chỉ bớt khoảng 0,5 giờ, vì việc 2–5 và 7–9 là phần cố định.
- Lợi ích chính là giảm rủi ro: ẩn số "có chữ trong HTML không" gần như đã gỡ, và thêm website về sau rẻ.
- I3 vẫn nằm trong 19 giờ có điều kiện, dùng khoảng một phần ba của 23 giờ buffer.

## 7. Khuyến nghị

| Hạng mục | Đề xuất |
| :--- | :--- |
| Website 1 | **Cửu Vân Long**: một trang, 9 khu vực rõ ràng, mỗi dòng một món |
| Website 2 | **Hoàng Yến**: một trang, có cả giá vé để người dùng tự nhập. Ghi chú giờ phục vụ giữ nguyên trong tên món |
| Website 3 | **D'Maris: Stretch.** Tín hiệu cho AI trong `robots.txt` rõ nhất, nhưng phải tải nhiều trang và mới đọc một trang |
| Cách làm | `httpx` + `beautifulsoup4`, cấu hình theo mục 5.1, luật trước, AI tùy chọn |
| Khi giảng viên không cho thư viện ngoài | `urllib` + `html.parser`. Phải tự tắt chuyển hướng, vì `urllib` mặc định đi theo |
| Khi demo | Chuẩn bị sẵn văn bản để dán (I2) phòng khi mất mạng hoặc website lỗi |

**Đi tiếp** khi đủ cả bốn: mục 3 đạt trên máy chủ dự án · chủ dự án chấp nhận rủi ro điều khoản · I2 đã merge · buffer còn ít nhất 10 giờ sau phần cam kết [ngưỡng đề xuất].

**Dừng** khi gặp một trong các điều: tên món không có trong View Source · trang trả 401, 403, 429 · tìm thấy điều khoản cấm · quá **10 giờ** mà chưa xong. Dừng thì quay về I2, không mất gì của phần cam kết.

**Stretch, theo thứ tự:** D'Maris → PDF có chữ bằng `pypdf` (chưa estimate) → JSON-LD nếu mục 3 tìm thấy. **Không làm:** Playwright, OCR trong server, URL bất kỳ.

**Cần chủ dự án quyết định:** (1) chấp nhận rủi ro điều khoản khi website không nói gì? (2) đổi I3 từ "bộ quy tắc riêng" sang "lấy chữ rồi vào đường I2"? (3) chấp nhận I3 mặc định không dùng AI?

**Khi vấn đáp**

- *Vì sao không nhận mọi URL?* Menu có thể là ảnh hoặc dựng bằng JavaScript, và server tải URL tùy ý thì có thể bị lợi dụng gọi vào mạng nội bộ (SSRF).
- *Website đổi giao diện thì sao?* Không thấy mốc cắt thì báo lỗi và mời dán nội dung, không lấy bừa.

## 8. Nguồn

Tất cả truy cập ngày 2026-12-23. Link thư viện và OCR nằm ngay trong bảng ở mục 4.

| Nội dung | URL |
| :--- | :--- |
| robots.txt | https://cuuvanlong.com/robots.txt · https://hoangyengroup.com/robots.txt · https://www.dmaris.vn/robots.txt · https://deli.hoangyengroup.com/robots.txt |
| Trang menu | https://cuuvanlong.com/menu-buffet-cuu-van-long/ · https://hoangyengroup.com/pages/hoang-yen-buffet · https://www.dmaris.vn/menu-seafood |
| Chính sách | https://cuuvanlong.com/chinh-sach-thanh-vien/ · https://deli.hoangyengroup.com/blogs/chinh-sach-chung/dieu-khoan-dich-vu |
| Phép thử JavaScript | https://quotes.toscrape.com/ · https://quotes.toscrape.com/js/ |
| Công cụ web fetch | https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-fetch-tool |
| httpx, BeautifulSoup | https://www.python-httpx.org/quickstart/ · https://www.crummy.com/software/BeautifulSoup/bs4/doc/ |

## 9. Chưa kiểm chứng

- HTML gốc của ba website: chưa nhìn trực tiếp. Thẻ thật, JSON-LD, và mốc cắt có duy nhất hay không đều chờ mục 3.
- Mã Python tải được ba trang này: chưa thử. Website có thể xử lý `httpx` khác với công cụ của Claude.
- Số món là do AI đếm trên văn bản đã chuyển đổi, chưa đếm tay.
- Các trang thực đơn khác của D'Maris (mới đọc một trang): chưa đọc.
- Cửu Vân Long có thêm dòng "Hệ thống Cửu Vân Long" gần mốc cuối, nên so mốc phải phân biệt chữ hoa, chữ thường.
- Luật "mỗi dòng một món" trên trang thật: chưa đo precision và recall.
- Chưa cài và chưa chạy thư viện nào ở mục 4; chưa đo OCR hay Live Text với tiếng Việt.
- Ý nghĩa chính thức của `Content-Signal`: trang định nghĩa không đọc được, chỉ dựa vào chú thích trong `robots.txt`.
