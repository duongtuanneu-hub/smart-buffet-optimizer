# 03 — AI Feasibility

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu nghiên cứu lịch sử. Ràng buộc quản trị, giới hạn phạm vi và deadline của giai đoạn đầu **hết hiệu lực** (D-26 đến D-29), phần không còn áp dụng đã được lược bỏ (D-37); xem [DECISIONS](../../DECISIONS.md). Phạm vi hiện hành: [Product Scope](../planning/12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Ngày kiểm tra: 2026-12-23. Chưa gọi API, chưa tải model, chưa đo chất lượng tiếng Việt.

## 1. Kết luận

1. **Lõi sản phẩm không cần LLM.** Từ điển món ăn, so khớp mờ và người dùng xác nhận là đủ, miễn phí, chạy offline và giải thích được.
2. **AI hợp lý nhất cho phần tùy chọn là model local qua Ollama**, dùng để đọc menu lộn xộn và gợi ý phân loại món lạ.
3. **AI không bao giờ được tạo ra giá.** Giá chỉ lấy từ bản ghi có nguồn và ngày.
4. Cloud free-tier chỉ là phương án phụ, tắt mặc định.

**Cảnh báo về tên gọi:** sản phẩm có chữ "AI-powered". Nếu MVP không có LLM thì phần "AI" là phân loại theo luật và thuật toán tối ưu. Nên nói đúng như vậy khi demo, hoặc đưa trợ lý AI local vào nhóm Should-have. Đây là quyết định cần chủ dự án duyệt.

## 2. API có gói miễn phí

| Nhà cung cấp | Dùng được với 0đ, không thẻ? | Giới hạn | Dùng dữ liệu để huấn luyện? | Tin cậy |
| :--- | :--- | :--- | :--- | :--- |
| Gemini API | Có | Trang chính thức **không công bố số** cho model văn bản, phải xem trong AI Studio ([nguồn](https://aistudio.google.com/docs/rate-limits), đã kiểm tra hai lần). Bên thứ ba ghi nhận 20–500 lượt/ngày tùy model ([nguồn](https://www.scriptbyai.com/gemini-api-free-tier-limits/)) | **Có**, người có thể đọc ([điều khoản](https://aistudio.google.com/docs/terms)) | Cao / Trung bình với con số |
| Groq | Có | **Chưa rõ.** Bảng công khai (khoảng 100 lượt/ngày/model) ghi cho gói Developer, không phải gói Free ([nguồn](https://console.groq.com/docs/rate-limits)) | Không, nếu khách hàng chưa cho phép ([thỏa thuận](https://console.groq.com/docs/legal/services-agreement)) | Trung bình |
| Cloudflare Workers AI | Có, tình trạng thẻ theo bên thứ ba | 10.000 Neurons/ngày ([nguồn](https://developers.cloudflare.com/workers-ai/platform/pricing/)) | Không ([nguồn](https://developers.cloudflare.com/workers-ai/platform/data-usage/)) | Cao |
| OpenRouter `:free` | Có, tình trạng thẻ theo bên thứ ba | 20 lượt/phút, 50 lượt/ngày ([nguồn](https://openrouter.ai/docs/api-reference/limits)) | Tùy nhà cung cấp phía sau | Cao |
| Cerebras | **Không**, cần thẻ, hết hạn sau 30 ngày ([nguồn](https://www.cerebras.ai/pricing)) | – | – | Cao |
| Mistral | **Không**, gói Free không có API ([nguồn](https://docs.mistral.ai/admin/billing-usage/usage-limits)) | – | – | Cao |
| GitHub Models | **Không**, đã ngừng 30/07/2026 ([nguồn](https://docs.github.com/en/github-models/use-github-models/prototyping-with-ai-models)) | – | – | Cao |
| Hugging Face Inference | **Không**, tài khoản Free không có credit ([nguồn](https://huggingface.co/docs/inference-providers/pricing)) | – | – | Cao |

Bốn trong tám lựa chọn từng được nhắc nhiều nay không còn dùng miễn phí. Đây là lý do chính để không phụ thuộc cloud. Tình trạng "không cần thẻ" của Groq, Cloudflare và OpenRouter dựa trên [nguồn bên thứ ba](https://freeinference.dev/), tin cậy Trung bình; cột Tin cậy ở trên chỉ áp dụng cho giới hạn. Gemini và Groq yêu cầu người dùng từ 18 tuổi; Gemini không cho dùng gói miễn phí với ứng dụng phục vụ người dùng EEA, Anh và Thụy Sĩ.

## 3. Subscription không phải là API

| Gói | Có API để ứng dụng gọi không? |
| :--- | :--- |
| Claude Pro | Không, API tính tiền riêng ([Anthropic](https://support.claude.com/en/articles/9876003-i-have-a-paid-claude-subscription-pro-max-team-or-enterprise-plans-why-do-i-have-to-pay-separately-to-use-the-claude-api-and-console)). Một số gói cao hơn có credit hằng tháng. API không có gói miễn phí ([giá](https://platform.claude.com/docs/en/about-claude/pricing)) |
| ChatGPT Plus | Không, tính tiền riêng ([OpenAI](https://help.openai.com/en/articles/8156019-is-api-usage-included-in-chatgpt-subscriptions)) |
| Google AI Pro | Hạn mức chỉ cho giao diện web AI Studio; credit kèm theo cần API key trả phí ([Google](https://aistudio.google.com/docs/google-ai-plans)). Free tier của Gemini API là chương trình riêng |

Claude Code đang dùng để **phát triển** dự án. Nó không phải là AI chạy bên trong sản phẩm.

## 4. AI local trên máy phát triển

Cấu hình dùng để đánh giá: Apple Silicon, RAM 32 GB. Cột đánh giá là ước tính từ dung lượng model, **chưa chạy model nào**.

| Model (Ollama) | Dung lượng | License | Đọc ảnh | Đánh giá với 32 GB |
| :--- | :--- | :--- | :--- | :--- |
| [qwen3.5:9b](https://ollama.com/library/qwen3.5/tags) | 6,6 GB | Apache-2.0 | Có | Thoải mái, ứng viên số 1 |
| [gemma4:12b](https://ollama.com/library/gemma4/tags) | 8,0 GB | Apache-2.0 | Có | Thoải mái, ứng viên số 2 |
| gemma4:26b | 16–18 GB | Chưa kiểm tra | Có | Vừa, sát hơn |
| [qwen3.8:27b](https://ollama.com/library/qwen3.8) | 18–19 GB | Apache-2.0 | Có | Chật, có thể chậm |

- Ollama: license MIT, cần macOS 14 trở lên, chạy local không giới hạn, hỗ trợ JSON Schema từ Pydantic ([macOS](https://docs.ollama.com/macos), [structured outputs](https://docs.ollama.com/capabilities/structured-outputs)).
- **Tốc độ:** cộng đồng đo Qwen3.5-9B 4-bit trên M1 Pro 32 GB đạt 31,5 token/giây, bằng oMLX chứ không phải Ollama ([nguồn](https://omlx.ai/benchmarks/iha3k32k)). **Ước tính:** menu 60 món mất khoảng 50–80 giây. Phù hợp để chạy khi import rồi lưu lại, không phù hợp cho từng request.
- **Chất lượng tiếng Việt với tên món chưa được chứng minh.** Không tìm thấy bài kiểm tra công khai nào về tên món, nguyên liệu hay dị ứng tiếng Việt.
- [SEA-HELM tiếng Việt](https://leaderboard.sea-lion.ai/detailed/VI) (11/2026) chưa có điểm cho qwen3.5 4B/9B hay gemma4 12B. Gemma 4 E2B (2B) đạt 62 điểm hiểu ngôn ngữ nhưng chỉ **0,31/100** ở mục văn hóa, so với 78,52 của bản 31B. Mục này không riêng về ẩm thực, nhưng là lý do không nên tin kiến thức món Việt của model quá nhỏ.
- Việc xếp qwen3.5:9b đầu bảng dựa trên dung lượng, license và tốc độ, **không** dựa trên chất lượng tiếng Việt. Nếu thử, nên so ba model: qwen3.5:4b (3,3 GB), qwen3.5:9b, và [SEA-LION v4.5 E2B](https://ollama.com/aisingapore/Gemma-SEA-LION-v4.5-E2B-IT/tags) (4,4 GB, cần kiểm tra license).
- Có lỗi đã biết: một số phiên bản Ollama bỏ qua JSON Schema khi tắt chế độ suy nghĩ ([issue #14645](https://github.com/ollama/ollama/issues/14645)); người báo lỗi xác nhận đã sửa từ 0.31.2.

## 5. Phương án không dùng LLM

| Công cụ | Vai trò | Python 3.14 |
| :--- | :--- | :--- |
| Từ điển từ khóa | "tôm", "ghẹ", "ba chỉ bò" → nhóm món, nguyên liệu chính, gợi ý nhóm dị ứng | Python thuần |
| [rapidfuzz](https://pypi.org/project/rapidfuzz/) | Bắt lỗi chính tả, tên gần giống | Có |
| [underthesea](https://pypi.org/project/underthesea/) | Tách từ tiếng Việt, chỉ khi thật cần | Có |

So khớp **có dấu trước**, vì bỏ dấu dễ gây nhầm. Khớp theo cụm dài trước cụm ngắn: "đầu cá hồi" khác "cá hồi", "cháo tôm hùm" không được định giá như tôm hùm.

**Quy tắc cụm dài chỉ dùng cho định giá.** Nhận diện dị ứng phải chạy riêng: gặp bất kỳ từ khóa nào là gắn nhãn, nên "cháo tôm hùm" vẫn là giáp xác. Kết quả so khớp mờ hoặc AI chỉ được **thêm** nhãn dị ứng, không được gỡ.

### Đo thử trên menu thật

Từ điển khoảng 60 từ khóa, 8 nhóm món, chạy trên 172 tên món của Cửu Vân Long. Từ điển do người đã xem menu viết, nên kết quả hơi lạc quan.

| Kết quả | Số món | Ghi chú |
| :--- | :--- | :--- |
| Khớp đúng một nhóm | 125 (73%) | Chưa chắc đúng: "Miến xào hải sản" chỉ khớp "miến" |
| Khớp nhiều nhóm | 14 (8%) | "Nộm ngó sen tôm thịt", cần quy tắc ưu tiên |
| Không khớp | 33 (19%) | "California maki", "Tiểu long bao", "Bánh khọt" |

**Lỗi thật đáng chú ý**

| Tên trên menu | Vấn đề | Bài học |
| :--- | :--- | :--- |
| "Ghe hấp sả" | Menu viết sai "ghẹ", từ điển có dấu **bỏ sót giáp xác** | Dị ứng phải khớp thêm lượt không dấu |
| "Rau càng cua gân bò" | Rau, bị nhận là cua | Cần danh sách ngoại lệ, nhưng ngoại lệ cho dị ứng phải do người xác nhận |
| "Nấm bào ngư" | Nấm, bị nhận là bào ngư | Như trên |
| "Bánh khọt", "Hoành thánh" | Thường có tôm nhưng tên không ghi | Tên món không đủ để kết luận về dị ứng |

Khớp không dấu cho giáp xác chỉ thêm đúng một món ("Ghe"), rất tốt. Nhưng với "bò" nó thêm 8 món sai vì "bơ" và "bỏ". Vì vậy **chỉ dùng khớp không dấu cho dị ứng**, nơi báo thừa an toàn hơn bỏ sót.

### Lựa chọn giữa từ điển và LLM: học máy cổ điển

TF-IDF theo cụm ký tự cộng Logistic Regression (scikit-learn) dễ giải thích hơn LLM. Trên câu tiếng Việt, mô hình tuyến tính chỉ kém mạng nơ-ron khoảng 2,5–4,5 điểm F1 ([UIT-VSFC](https://ar5iv.labs.arxiv.org/html/1911.07223), [UIT-ViOCD](https://ar5iv.labs.arxiv.org/html/2104.11969)). Chưa có số liệu cho tên món ngắn, và cần khoảng vài trăm nhãn (ước lượng). Chỉ nên dùng cho nhóm món, không dùng cho dị ứng.

### Dữ liệu món Việt có thể dùng lại

Không có bộ dữ liệu nào vừa có license rõ ràng vừa có trường dị ứng. [ViFoodRec](https://aclanthology.org/2024.paclic-1.4/) lớn nhưng chưa rõ license. [Wikidata](https://www.wikidata.org/wiki/Wikidata:Licensing) dùng CC0 nhưng chưa kiểm tra độ phủ. **Đề xuất: tự viết từ điển.**

## 6. OCR ảnh menu

Apple Vision nhận diện được tiếng Việt trên macOS (subagent đã kiểm tra danh sách ngôn ngữ, chưa đo độ chính xác), nhưng thư viện [ocrmac](https://pypi.org/project/ocrmac/) chưa khai báo Python 3.14 và chỉ chạy trên macOS. [PaddleOCR](https://pypi.org/project/paddlepaddle/) chưa có bản cài cho 3.14 trên macOS. OCR chỉ trả về chữ, chưa phải cấu trúc menu. Với ảnh tiếng Việt, một nghiên cứu cho thấy model mở có tỷ lệ lỗi ký tự trung bình 74,59%, so với 6,59% của model đóng ([VMMU](https://arxiv.org/html/2508.13680v4)). Không tìm thấy số đo cho Tesseract hay Apple Vision trên menu. Xếp vào Stretch.

## 7. Kiến trúc phân tầng đề xuất (chưa chốt)

1. Người dùng nhập tay hoặc import file.
2. Từ điển và rapidfuzz phân loại, kèm mức tin cậy.
3. Tùy chọn: Ollama xử lý món chưa nhận ra. Kết quả gắn nhãn "AI gợi ý".
4. Tùy chọn: cloud, tắt mặc định, chỉ gửi tên món.
5. Người dùng xác nhận rồi lưu, mỗi món chỉ xử lý một lần.

Giải thích kết quả dùng **mẫu câu điền số thật** từ thuật toán, không dùng LLM.

## 8. Bài kiểm tra đi tiếp hay dừng cho Ollama

Chỉ làm khi MVP bậc 2 xong trước khi hết tuần 3 (xem [09](09_ALTERNATIVE_SOLUTIONS.md)). Gán nhãn **trước** khi chạy model: 100 tên món từ ít nhất 3 nhà hàng, trong đó khoảng 30 món có dị ứng đã biết và 10 tên mơ hồ. So từ điển với Ollama trên cùng dữ liệu.

| Chỉ số | Ngưỡng đề xuất |
| :--- | :--- |
| JSON đúng schema | Từ 99%, cho thử lại một lần |
| Đúng nhóm món | Từ 85%, **và** hơn từ điển ít nhất 10 điểm ở các món từ điển không nhận ra |
| Bỏ sót dị ứng | 0/30. Kể cả đạt cũng không được nói "an toàn" |
| Bịa món hoặc giá | 0 |
| Thời gian | Tối đa 5 giây/món, 90 giây/menu |

Các ngưỡng là đề xuất thiết kế. Với 100 mẫu, sai số khoảng ±7 điểm; nếu sát ngưỡng thì chọn phương án đơn giản hơn.

## 9. Rủi ro

| Rủi ro | Cách giảm |
| :--- | :--- |
| AI bịa giá | Schema đầu ra của AI không có trường giá |
| JSON đúng dạng nhưng sai nội dung | Enum, giá trị "không rõ", người dùng duyệt |
| Bỏ sót dị ứng | Không bao giờ ghi "an toàn"; luôn nhắc hỏi nhà hàng |
| Mất mạng khi demo | Lõi tính toán chạy offline, dữ liệu mẫu có sẵn; giao diện `/docs` cần chuẩn bị riêng ([10](10_DEMO_STRATEGY.md)) |
| Lộ dữ liệu sức khỏe | Không gửi hồ sơ dị ứng ra ngoài máy |

**Lập luận mạnh nhất chống lại LLM:** dữ liệu nhỏ và dùng lại được; vài trăm món có thể gán nhãn tay một lần. Khó khăn thật nằm ở giá có nguồn và bộ tối ưu, LLM không giải quyết được cả hai. LLM chỉ đáng dùng cho menu lạ và lộn xộn.
