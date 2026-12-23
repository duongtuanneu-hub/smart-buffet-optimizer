# 02 — Local AI Deep Dive

> **SUPERSEDED MỘT PHẦN (2026-12-23).** Tài liệu lịch sử, nội dung bên dưới giữ nguyên. Dự án nay là sản phẩm cá nhân độc lập: các ràng buộc quản trị, yêu cầu phê duyệt bên ngoài, giới hạn chỉ làm Backend và deadline cũ **hết hiệu lực** (D-26 đến D-29 trong [DECISIONS](../../DECISIONS.md)). Phạm vi hiện hành: [Product Scope](../planning/12_PRODUCT_SCOPE.md). Số liệu và kết quả nghiên cứu vẫn tham khảo được, trong giới hạn tài liệu tự ghi.

Ngày kiểm tra: 2026-12-23. Trạng thái: **đề xuất**, chưa được duyệt (P-11). Chưa cài Ollama, chưa tải hay chạy model nào.
Nền: [research/03](../research/03_AI_FEASIBILITY.md), [planning/05 mục 3](../planning/05_TECHNICAL_FEASIBILITY.md). Tài liệu này chỉ ghi phần mới hoặc phần cần sửa.

Nhãn bằng chứng: **[Đã xác minh]** đọc trên trang chính thức; **[Benchmark công khai]** số do bên khác đo; **[Giả định]** suy luận hoặc ước tính của tài liệu này; **[Cần đo]** chỉ biết sau khi chạy trên máy. Số trong ngoặc vuông là nguồn ở mục 11.

## 1. Kết luận

1. **Có ứng viên tốt hơn ứng viên cũ.** `Nemotron-SEA-LION-v5-E4B` nhỏ hơn và có điểm tiếng Việt ngang bản 9B: 69,46 so với 68,13, khoảng tin cậy chồng nhau, nên chỉ được nói "ngang", không nói "hơn". [Benchmark công khai] [1]
2. **Có loại model mới hợp với bài toán: decision model.** Nó không viết chữ, chỉ trả xác suất cho câu hỏi có/không hoặc chọn nhãn. Ollama hỗ trợ từ 0.35.0. [Đã xác minh] [5][6] Khả năng tiếng Việt: không tìm thấy số đo nào.
3. **Luật có thể thắng AI ở I2.** Đo thử trên dữ liệu AI tự viết, với bộ luật viết **sau khi** đã xem dữ liệu: 95%/95% trên các đoạn menu (19/20 món, mẫu rất nhỏ), nhưng chỉ tìm được 74% món trên các dòng bẫy (mục 6). Số này lạc quan. Vì vậy AI phải thắng **bộ luật**, không chỉ thắng cách "mỗi dòng là một món" như ngưỡng cũ.
4. **Không tìm thấy bài đo nào về tên món Việt hay việc lọc dòng menu.** Mọi thứ hạng dưới đây là thứ tự để thử, không phải kết quả.
5. RAM 32 GB không phải điểm nghẽn. Điểm cần đo là tốc độ và việc tắt chế độ suy nghĩ.

## 2. Xác minh lại tài liệu cũ

| Nội dung cũ | Kết quả kiểm tra lại |
| :--- | :--- |
| Qwen-SEA-LION-v5-9B: MIT, 5,8 GB | Đúng (Q4_K_M 5,78 GB) [Đã xác minh] [2]. Không còn là lựa chọn đầu: bản E4B ngang điểm |
| qwen3.5:9b 6,6 GB; bge-m3 MIT, 1,2 GB | Đúng [Đã xác minh] [7][12][13]. SEA-HELM vẫn không có điểm cho qwen3.5 bản 4B/9B |
| Lỗi #14645 đã sửa từ 0.31.2 | Đúng, đóng ngày 07/07/2026 [Đã xác minh] [8]. Nhưng còn lỗi khác, xem mục 5 |
| Chưa rõ Ollama tắt được suy nghĩ với SEA-LION v5 không | **Vẫn chưa rõ.** Trang model chỉ hướng dẫn `enable_thinking: false` qua `chat_template_kwargs`, không nhắc tham số `think` của Ollama [2][3] |
| SEA-LION v4.5 E2B là ứng viên nhỏ | Đã có bản mới: Gemma-SEA-LION-v5-E2B, MIT, 3,43 GB [Đã xác minh] [4] |
| M1 Pro 32 GB đạt 31,5 token/giây với Qwen3.5-9B 4-bit | Đúng, đo bằng oMLX tháng 03/2026, không phải Ollama [Benchmark công khai] [11] |
| Ngữ cảnh mặc định của Ollama tùy bộ nhớ | Hai trang chính thức nói khác nhau: một trang ghi 4k/32k/256k theo bộ nhớ, FAQ ghi 4096 [9][10]. **Luôn đặt `num_ctx` rõ ràng** |

## 3. Model sinh văn bản

RAM ước tính = dung lượng file + 1 đến 2 GB cho ngữ cảnh 4k và phần chạy kèm. [Giả định] Điểm tựa duy nhất: Qwen3.5-9B 4-bit dùng tối đa 7,0 GB ở ngữ cảnh 4k trên oMLX [11].

### Ứng viên nghiêm túc

| Model | License | File | RAM ước tính | Tiếng Việt (SEA-HELM: chung / hiểu ngôn ngữ / văn hóa) | Nhận xét |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **[Nemotron-SEA-LION-v5-E4B-GGUF](https://huggingface.co/aisingapore/Nemotron-SEA-LION-v5-E4B-GGUF)** Q4_K_M | MIT (theo trang SEA-LION); model gốc: OpenMDW 1.1 và Apache-2.0 | 5,34 GB | 6,5–7,5 GB | 69,5 / 70,2 / 45,1 | Ứng viên 1. Gốc là gemma-4-E4B, qua bản Nemotron của NVIDIA |
| **[qwen3.5:4b](https://ollama.com/library/qwen3.5/tags)** | [Apache-2.0](https://huggingface.co/Qwen/Qwen3.5-4B) | 3,3–4,0 GB | 4,5–6 GB | Không có | Ứng viên 2. Có trong thư viện Ollama, nhỏ hơn |
| [Qwen-SEA-LION-v5-9B-GGUF](https://huggingface.co/aisingapore/Qwen-SEA-LION-v5-9B-GGUF) Q4_K_M | MIT | 5,78 GB | 7–8 GB | 68,1 / 68,4 / 40,5 | Dự bị khi bản nhỏ trượt |
| [Gemma-SEA-LION-v5-E2B-GGUF](https://huggingface.co/aisingapore/Gemma-SEA-LION-v5-E2B-GGUF) Q4_K_M | MIT | 3,43 GB | 4,5–5,5 GB | 61,5 / 69,9 / 16,7 | Dự bị nếu E4B quá chậm. Chỉ hợp I2, không hợp I1 |
| [gemma4:e4b](https://ollama.com/library/gemma4/tags) | Chưa kiểm tra lại | 6,1–9,5 GB | 7–11 GB | Không có cho E4B | Không ưu tiên: đã có bản SEA-LION cùng gốc |

Điểm chung: chạy trên Apple Silicon qua Ollama [9][14], chạy offline sau khi tải, nhận JSON schema qua Ollama. Effort nối vào ứng dụng gần như nhau vì chỉ đổi tên model.

**Đọc điểm SEA-HELM cho đúng**

- Nhóm làm SEA-LION tự công bố bảng này, nên không độc lập. Trang không nói model được đo khi bật hay tắt suy nghĩ [1].
- Trang model E4B ghi bản INT4 lệch tối đa 1,3 điểm trên trung bình khu vực [3b]. Đó không phải file GGUF Q4 ta sẽ dùng.
- Điểm "văn hóa" thấp nghĩa là model biết ít về văn hóa Việt. Việc này ảnh hưởng I1 (món lạ thuộc nhóm nào) nhiều hơn I2 (dòng này có phải tên món không). [Giả định]
- Qwen công bố bản 4B kém bản 9B khoảng 2–6 điểm trên các bài đa ngữ, ví dụ MMMLU 76,1 và 81,2 [15]. Không có số riêng cho tiếng Việt.

### Model 2–5B có đủ không?

**Có khả năng đủ cho I2**, vì bài này là chọn dòng, không cần suy luận dài. Bằng chứng gián tiếp: bản E2B có điểm hiểu ngôn ngữ 69,9, ngang bản 9B (68,4). [Benchmark công khai] Kết luận cho menu thật: [Cần đo]. Với I1 thì rủi ro hơn vì cần biết món Việt.

### Đã loại

| Model | Lý do |
| :--- | :--- |
| [Qwen4](https://ollama.com/library/qwen4/tags) | Bản nhỏ nhất 36 GB, không vừa máy [Đã xác minh] |
| [gpt-oss:20b](https://ollama.com/library/gpt-oss/tags) | 14 GB; quá nặng cho việc chọn dòng |
| [Ministral 3](https://ollama.com/library/ministral-3) (3B 3,0 GB; 8B 6,0 GB; Apache-2.0) | Trang chính thức liệt kê ngôn ngữ nhưng không nêu tiếng Việt |
| [Llama 3.2](https://ollama.com/library/llama3.2) 3B, [Phi-4-mini](https://ollama.com/library/phi4-mini) | Llama: tiếng Việt không nằm trong danh sách hỗ trợ. Phi: không xác minh được |
| [Arcee-VyLinh](https://huggingface.co/arcee-ai/Arcee-VyLinh) (3B, Apache-2.0) | Gốc Qwen2.5-3B, cũ hơn các ứng viên trên. Điểm do chính Arcee công bố, chỉ có dạng ảnh |
| [PhoGPT-4B-Chat](https://huggingface.co/vinai/PhoGPT-4B-Chat) (BSD-3) | Bài báo từ 2023, phải đồng ý chia sẻ thông tin mới tải được |
| [PhoBERT v2](https://huggingface.co/vinai/phobert-base-v2) | Trang ghi AGPL-3.0; phải tự huấn luyện thêm, quá sức dự án |
| Vistral, VinaLLaMA, ViT5 | **Không xác minh được** license từ trang gốc. Không dùng |

## 4. Decision model

**Là gì?** Ta gửi văn bản và câu hỏi, ví dụ "Dòng này có phải tên món ăn không?". Model trả một số từ 0 đến 1. Nó cũng chọn được một nhãn trong danh sách và trả xác suất từng nhãn. Không có văn bản sinh ra, nên không thể bịa tên món, không hỏng JSON do model viết sai và không có phần suy nghĩ.

| Model | License | File | Ghi chú |
| :--- | :--- | :--- | :--- |
| **[pplx-decider-flash](https://ollama.com/library/pplx-decider-flash)** | Apache-2.0 | 5,6 GB | 4B, dựa trên Qwen3.5-4B. Tối đa 64 câu hỏi mỗi lần gọi |
| [tev1](https://ollama.com/library/tev1/tags) | Không ghi trên trang | 4B: 4,4–4,6 GB; 0.8B: từ 0,8 GB | Ollama gọi là bản thử nghiệm [6] |
| [nimble](https://ollama.com/library/nimble) | Apache-2.0 | 9,3–9,5 GB | 9B, mỗi lần tối đa 8.192 token |
| [nemotron-3.5-decision](https://ollama.com/library/nemotron-3.5-decision) | OpenMDW 1.1 | 7,2–8,9 GB | 8B |

- Thư viện Python `ollama` 0.6.5 có hàm `ollama.systemone` để gọi loại này. [Đã xác minh] [16] Trang đó chỉ nêu ví dụ `nimble` và `clef`, chưa rõ với pplx-decider-flash.
- **Không trang nào nói về tiếng Việt.** Đây là rủi ro lớn nhất.
- `confidence` cao không có nghĩa là đúng; tài liệu Ollama nói rõ điều này [5].
- **Chưa chắc nhanh hơn.** Tài liệu ghi token ngữ cảnh có thể được **đếm** lại khi model chấm từng câu hỏi riêng [5]; chưa rõ có phải tính toán lại hay không. Nếu có, 30 câu hỏi trên cùng đoạn văn có thể chậm. Cách tránh: mỗi dòng một lần gọi, chỉ kèm một dòng trước và một dòng sau. [Cần đo]
- Lợi ích cho sản phẩm: xác suất cho phép xếp các dòng "không chắc" lên đầu bản xem trước để người dùng kiểm tra.
- Loại này mới có trong Ollama từ 29/09/2026 [6], nên ít ví dụ và có thể còn thay đổi.

## 5. JSON schema và tắt suy nghĩ trong Ollama

| Tình trạng | Nguồn |
| :--- | :--- |
| Tắt `think` thì Qwen3.5 bỏ qua `format`: đã sửa, xác nhận ở 0.31.2 | [8] |
| 0.34.4: JSON schema trên model có suy nghĩ chạy một lượt, "nhanh và tin cậy hơn" | [17] |
| **Còn mở:** Gemma 4 bản MLX trả nội dung rỗng khi `think: false`, báo ở 0.32.14 | [18] |
| Bản mới nhất: 0.40.25, ngày 19/12. Ollama ra bản mới nhiều lần mỗi tháng | [19] |

Quy tắc đề xuất:

1. Dùng bản Ollama mới nhất lúc làm spike, rồi **ghi lại phiên bản và không nâng cấp** cho đến khi demo xong.
2. Không dùng tag có chữ `mlx` cho Gemma 4. Nemotron-SEA-LION-E4B cùng gốc Gemma 4 nhưng là GGUF, nên có thể không dính lỗi [Giả định]; vẫn phải thử đầu tiên.
3. Schema chỉ bảo đảm **dạng**, không bảo đảm **nội dung**. Code phải bỏ số dòng trùng, bỏ số ngoài phạm vi và kiểm tra `done_reason` để biết kết quả bị cắt.
4. Nội dung rỗng hoặc JSON sai: thử lại một lần, rồi chuyển sang bộ luật.
5. Nếu SEA-LION không tắt được suy nghĩ trong 30 phút thử, bỏ nó và dùng `qwen3.5:4b`.

**Đổi thiết kế I2 để nhanh hơn:** AI chỉ trả hai danh sách số, ví dụ `{"mon": [3,4,5], "tieu_de": [2]}`. Code tự gán khu vực: món thuộc tiêu đề gần nhất phía trên. Đầu ra ngắn hơn nhiều so với một đối tượng JSON cho mỗi dòng.

Ước tính cho 30 dòng, dùng tốc độ bản 9B trên oMLX (đọc 159 token/giây, viết 31,5 token/giây) [11]. Giả định đầu vào 850 token:

| Cách trả | Token viết ra | Thời gian ước tính |
| :--- | :--- | :--- |
| Một đối tượng cho mỗi dòng | khoảng 450 | 5 + 14 = **19 giây** |
| Hai danh sách số | khoảng 90 | 5 + 3 = **8 giây** |

Đây là phép tính, không phải số đo trên Ollama. [Giả định] Model 4B có thể nhanh hơn. [Cần đo]

## 6. Luật có thể thắng AI không?

**Có, và nên tính trước khả năng đó.**

Bộ luật đề xuất, chấm điểm từng dòng:

- Cộng điểm: có từ khóa món trong từ điển; dài 2–8 từ; đứng gần các dòng cũng giống món.
- Trừ điểm: có số điện thoại, email, đường dẫn, giờ mở cửa; có từ như "đặt bàn", "chi nhánh", "trang chủ", "khuyến mãi", "điều khoản"; là câu dài có dấu chấm; chỉ có giá.
- Kết quả ba mức: món, không phải món, **không chắc**.

| Tình huống | Ai có lợi thế? [Giả định, cần đo] |
| :--- | :--- |
| Danh sách món sạch; điều hướng, chân trang, giá có mẫu rõ | Luật: nhanh, giải thích được, không cần cài gì |
| Tên món không có từ khóa quen: "California maki", tên tiếng Anh, tiếng Nhật | AI |
| Tiêu đề khu vực giống tên món: "Hải sản tươi sống", "Món cuốn & gỏi" | AI, nhờ đọc các dòng xung quanh |
| Khẩu hiệu có từ khóa món; website mới, bố cục lạ | AI |

### Đo thử bộ luật

Script tạm, khoảng 60 từ khóa, chạy trên [ai_menu_development.json](data/ai_menu_development.json): 92 dòng, 55 dòng là món (theo nhãn bản 0.1.0; bản 0.2.0 đổi một dòng nên còn 54). **Đọc trước khi dùng số này:** dữ liệu và nhãn đều do AI tự viết, chưa có người kiểm tra, sạch hơn trang thật. Bộ luật được viết **sau khi** đã xem dữ liệu, nên kết quả lạc quan. Tập holdout chưa bị đụng tới.

| Cách làm | 47 dòng rời (nhiều ca bẫy): recall / precision | 45 dòng trong 5 đoạn menu: recall / precision |
| :--- | :--- | :--- |
| Mỗi dòng một món | 100% / 74% | 100% / 44% |
| Luật, "không chắc" coi là không phải món | 74% / 96% | 95% / 95% |
| Luật, "không chắc" coi là món | 97% / 92% | 100% / 71% |

- Trên đoạn menu giống thật, luật sai 2/45 dòng. Khoảng tin cậy Wilson 95% của recall 19/20 là khoảng 76–99%, nên chưa suy ra được cho trang thật. Script không được lưu, nên con số này **chưa được tái lập độc lập**.
- Luật trả "không chắc" cho 18/92 dòng: tên tiếng Anh, tiếng Nhật, không dấu, và tiêu đề khu vực. Đây là đúng chỗ AI nên làm.
- Luật tự tin mà sai 3/92 dòng, ví dụ "Khai vị & Salad". Với cách lai, AI không thấy và không sửa được ba dòng này.
- Nếu AI đúng hết 18 dòng không chắc, số dòng phải sửa giảm từ 12 xuống 3. Đây là mức tốt nhất có thể, không phải dự báo.

**Nói thẳng:** nếu bản demo chỉ dùng danh sách món sạch thì AI gần như không thêm giá trị. AI có ích khi văn bản copy cả trang, lẫn điều hướng và quảng cáo. Bộ kiểm tra phải có loại văn bản này.

**Kiến trúc lai (đề xuất):** luật xử lý dòng rõ ràng, AI chỉ xử lý dòng "không chắc" nhưng được đọc các dòng xung quanh. Cách này nhanh hơn và vẫn chạy khi không có Ollama. Nếu đủ giờ thì đo cả ba: chỉ luật, chỉ AI, lai. Bản rút gọn ở mục 9 chỉ đo hai cách đầu.

**Đề xuất sửa ngưỡng I2** (thay cho "precision cao hơn cách tách mỗi dòng một món"):

- Giữ recall ≥ 90% và precision ≥ 90%.
- Thêm: số dòng người dùng phải sửa tay (chọn nhầm + bỏ sót) **giảm ít nhất 30% so với bộ luật**. Con số 30% là đề xuất thiết kế. [Protocol 03 mục 6](03_AI_BENCHMARK_PROTOCOL.md) dùng cùng ngưỡng này, và nêu cách xử lý khi bộ luật sai quá ít để so sánh.

**Về chữ "AI-powered" (D-14):** chỉ dùng khi bản chạy thật có gọi model và model thắng bộ luật theo ngưỡng trên. Nếu luật thắng thì dùng luật, bỏ chữ này và hỏi chủ dự án (D-12). Chuyển sang I1 chỉ khi chủ dự án chấp nhận thêm 5,3–8,7 giờ. Từ điển, rapidfuzz và quy hoạch động không được gọi là AI.

## 7. Embedding + kNN cho I1

**Cách làm:** đổi tên món thành dãy số, tìm vài món đã gán nhãn gần nhất, lấy nhãn chiếm đa số. Nếu món gần nhất vẫn quá xa thì trả "không rõ".

| Model | License | File | Phân loại tiếng Việt, VN-MTEB [20] |
| :--- | :--- | :--- | :--- |
| **[bge-m3](https://ollama.com/library/bge-m3)** | MIT | 1,2 GB | 69,09 |
| multilingual-e5-large-instruct | Chưa kiểm tra | Chưa kiểm tra | 73,39 (cao nhất trong nhóm so sánh ở đây) |
| [Vietnamese_Embedding](https://huggingface.co/AITeamVN/Vietnamese_Embedding) | Apache-2.0 | 0,6B tham số | 69,06 |
| [qwen3-embedding:0.6b](https://ollama.com/library/qwen3-embedding/tags) | Apache-2.0 | 639 MB | Không tìm thấy |
| [embeddinggemma](https://ollama.com/library/embeddinggemma) | Trang Ollama không ghi | 622 MB | Không tìm thấy |

VN-MTEB do GreenNode AI và một tác giả ở VNU-HCMC công bố; số lấy từ bản arXiv v1 (07/2025). Bộ này **không có dữ liệu món ăn**, nên chênh lệch vài điểm không nói được model nào hợp với tên món.

| Ưu | Nhược |
| :--- | :--- |
| Không bịa nhãn, không cần prompt hay JSON | Cần khoảng 100 món có nhãn làm mẫu [Giả định] |
| File nhỏ, RAM ít hơn LLM | Tên giống chữ nhưng khác loại dễ nhầm: "nấm bào ngư" và "bào ngư" |
| Dễ giải thích: "giống nhất với món X" | Ngưỡng "không rõ" phải chỉnh bằng dữ liệu riêng |
| Kết quả ổn định, dễ viết test | Không đọc được ngữ cảnh, nên kém hợp với I2 |

Chọn bge-m3 trước vì có license rõ, có trong thư viện Ollama và không cần viết thêm câu chỉ dẫn [12]. Kết quả embedding **không được** dùng để gỡ nhãn dị ứng.

## 8. Runtime và công cụ truyền thống

| Công cụ | Đánh giá |
| :--- | :--- |
| **Ollama** | **Chọn.** Cần macOS 14 trở lên [14] (máy này 26.6.2, chưa cài Ollama). Có JSON schema, embedding và decision model trong một chỗ |
| LM Studio | Dự phòng. Hỗ trợ JSON schema, nhưng tự cảnh báo model dưới 7B có thể không hỗ trợ [21] |
| llama.cpp | Có JSON schema, nhưng bỏ qua âm thầm phần schema không hỗ trợ [22]. Khó hơn cho người mới |
| mlx-lm 0.32.2 | MIT. Trang PyPI không nhắc JSON schema và chỉ khai báo tới Python 3.13 [23]. Bỏ qua |
| [rapidfuzz](https://pypi.org/project/rapidfuzz/) 4.0.1 | MIT, có bản cài cho Python 3.14 trên Apple Silicon. Bản 4.x mới ra 18/12/2026, nên ghim phiên bản |
| `difflib` | Có sẵn trong Python, dự phòng nếu giảng viên không cho thư viện ngoài (Q-08) |
| [underthesea](https://pypi.org/project/underthesea/) 9.5.0, [pyvi](https://pypi.org/project/pyvi/) 0.1.1 | Bỏ qua: tên món ngắn không cần tách từ. pyvi không có bản mới từ 2021 |

**RAM khi demo.** Lúc kiểm tra, máy còn khoảng 14,6 GB trống hẳn (`vm_stat`, một thời điểm). Model 4B cần khoảng 4,5–7,5 GB nên vừa. [Giả định] Đề xuất:

- Chỉ nạp một model LLM. Đặt `num_ctx` 4096.
- Ollama giữ model trong bộ nhớ 5 phút theo mặc định [10]. Trước demo, nạp sẵn và đặt `keep_alive` dài hơn.
- Đo bằng `ollama ps` và Activity Monitor khi đang mở VS Code và trình duyệt.

## 9. TOP 3 và benchmark tuần 1

| Hạng | Phương án | Lý do | Đổi khi |
| :--- | :--- | :--- | :--- |
| **1** | Luật + LLM nhỏ qua Ollama, AI trả số dòng (Nemotron-SEA-LION-v5-E4B, sau đó qwen3.5:4b) | Có số đo tiếng Việt, license thoáng, đọc được ngữ cảnh, có tài liệu JSON schema | Không tắt được suy nghĩ; quá 15 giây cho 30 dòng; không thắng bộ luật |
| **2** | Luật + decision model (pplx-decider-flash) | Không bịa, có xác suất, đơn giản để giải thích | Tiếng Việt kém, hoặc chậm vì phải đọc lại từng câu hỏi |
| **3** | Từ điển + embedding + kNN (bge-m3), cho I1 | Rẻ nhất, dễ giải thích. Giữ được AI thật nếu I2 trượt | Dưới 28/40 trên bộ I1 |

Lối thoát luôn có: chỉ dùng luật, bỏ chữ "AI-powered".

### Ma trận benchmark, tối đa 5 giờ

**Bản rút gọn nên dùng:** I0 chỉ có 5,8 giờ, nên chạy đủ ma trận thì còn 0,8 giờ cho code nối Ollama, bộ nhớ đệm và test. Tuần 1 chỉ làm **lượt 0**. Khi làm I0 (tuần 3) chỉ so **bộ luật** (lượt 1) với **chỉ AI** (lượt 2, bỏ phần lai), khoảng 2,5 giờ. Chế độ lai ở mục 6 để sau, vì làm nó cần thêm giờ. Lượt 3 thay lượt 2 nếu Nemotron không qua lượt 0. Lượt 4 chỉ làm khi dư giờ.

Dữ liệu tự viết của sprint chỉ dùng để chỉnh và thử. Quyết định đạt hay trượt phải dựa trên ba website thật. Dùng cùng dữ liệu đã gán nhãn trước, cùng câu lệnh, `temperature` 0, mỗi cấu hình chạy hai lần. Chỉ chỉnh câu lệnh trên đoạn dành riêng cho việc chỉnh. So các model trên phần này; chỉ model được chọn mới chạy phần chấm, một lần (protocol 03 mục 7).

| Lượt | Cấu hình | Đo gì | Giới hạn |
| :--- | :--- | :--- | :--- |
| 0 | Cài đặt, thử tắt suy nghĩ + JSON schema trên 5 dòng | Đạt hay không | 1 giờ |
| 1 | Bộ luật, và cách "mỗi dòng một món" | Recall, precision, số dòng phải sửa | 1 giờ |
| 2 | Nemotron-SEA-LION-v5-E4B: chỉ AI, và lai | Như trên + giây cho 30 dòng, RAM, số lần JSON lỗi | 1 giờ |
| 3 | qwen3.5:4b: chỉ AI, và lai | Như lượt 2 | 45 phút |
| 4 | pplx-decider-flash: từng dòng có/không | Như lượt 2 | 45 phút |
| – | Tổng hợp, chọn một | – | 30 phút |

- **Dừng sớm:** nếu lượt 2 đạt mọi ngưỡng thì bỏ lượt 4. Bản 9B chỉ thử khi lượt 2 và 3 đều trượt nhẹ.
- bge-m3 không nằm trong ma trận này. Chỉ đo khi quyết định làm I1.
- Claude không gọi được localhost trong dự án này (P-14), nên chủ dự án phải tự chạy.
- **Cách chọn:** loại model không đạt ngưỡng, rồi lấy model có ít dòng phải sửa nhất. Nếu chênh dưới 5 dòng thì lấy model nhanh hơn.

### Lệnh sẽ dùng — CHƯA chạy

Các lệnh có trong tài liệu chính thức. Lần tải đầu cần mạng và tổng khoảng 14–15 GB cho ba model.

```bash
# CHƯA chạy. Cài Ollama bằng file .dmg theo docs.ollama.com/macos
ollama run hf.co/aisingapore/Nemotron-SEA-LION-v5-E4B-GGUF:Q4_K_M
ollama run qwen3.5:4b
ollama pull pplx-decider-flash
ollama run pplx-decider-flash --ask "Is a refund being requested?" < ticket.txt   # ví dụ gốc, đổi câu hỏi và file
ollama ps                  # xem model đang nạp, chạy trên GPU hay CPU
ollama stop qwen3.5:4b     # giải phóng RAM
```

Tắt suy nghĩ bằng tham số `think` là `false` trong lời gọi API hoặc thư viện Python [9]. Không tìm thấy cờ dòng lệnh tương ứng trong hai trang tài liệu đã đọc.

Để tắt hẳn tính năng cloud của Ollama, đặt `OLLAMA_NO_CLOUD=1` rồi khởi động lại [10]. Nên làm, để chắc chắn không phát sinh chi phí và dữ liệu không rời máy.

### Effort (giờ), công thức (O + 4M + P) / 6

| Mục | Cũ | O / M / P mới | Mới | Vì sao đổi |
| :--- | :--- | :--- | :--- | :--- |
| I0 | 5,8 | 3 / 5,5 / 10 | **5,8** | Giữ nguyên. Chỉ đủ cho bản rút gọn, và chỉ khi dữ liệu có nhãn đã sẵn sàng |
| I2 | 7,0 | 4 / 7 / 12 | **7,3** | Thêm bộ luật ba mức; bớt phần AI gán khu vực |
| I1 bằng LLM | 8,7 | 5 / 8 / 15 | **8,7** | Không đổi |
| I1 bằng embedding | – | 3 / 5 / 9 | **5,3** | Không cần prompt và JSON. Giả định dùng lại phần nối Ollama và có sẵn dữ liệu nhãn để chủ dự án rà |

I0 + I2 = **13,2 giờ**, so với 12,8 giờ cũ. Đây là ước lượng, chưa có số đo thực tế. Nếu làm I1, nên thử embedding trước: rẻ hơn khoảng 3,3 giờ.

## 10. Chưa kiểm chứng

- Độ chính xác của mọi model: **chưa chạy model nào**. Bộ luật mới đo trên dữ liệu tự viết, chưa đo trên website thật.
- Tham số `think: false` của Ollama có tác dụng với file GGUF của SEA-LION v5 hay không.
- Decision model hiểu tiếng Việt đến đâu; `ollama.systemone` có chạy với pplx-decider-flash không. Trang Hugging Face của model này không truy cập được (lỗi 401). Nguồn bên thứ ba nói đã có bản 1.3; trang Ollama dẫn tới model card v1.2.
- Tốc độ và RAM thật trên Ollama. Mọi số ở mục 5 và 8 là ước tính.
- License của tev1 và embeddinggemma; license và dung lượng của multilingual-e5. Nhãn MIT của SEA-LION có thay được nghĩa vụ của license gốc (OpenMDW 1.1) khi phân phối lại hay không; dự án chỉ chạy local, không phát tán file model.
- Lỗi #17823 có ảnh hưởng bản GGUF hay không.

## 11. Nguồn

Tất cả truy cập ngày 2026-12-23. Ngày trong bảng là ngày ghi trên trang, nếu có.

| # | Nguồn | Ngày trên trang |
| :--- | :--- | :--- |
| 1 | [SEA-HELM tiếng Việt](https://leaderboard.sea-lion.ai/detailed/VI) | 24/11/2026 |
| 2 | [Qwen-SEA-LION-v5-9B-GGUF](https://huggingface.co/aisingapore/Qwen-SEA-LION-v5-9B-GGUF) | 23/11/2026 |
| 3 | [Nemotron-SEA-LION-v5-E4B-GGUF](https://huggingface.co/aisingapore/Nemotron-SEA-LION-v5-E4B-GGUF); 3b: [trang model gốc](https://huggingface.co/aisingapore/Nemotron-SEA-LION-v5-E4B) | 23/11/2026 |
| 4 | [Gemma-SEA-LION-v5-E2B-GGUF](https://huggingface.co/aisingapore/Gemma-SEA-LION-v5-E2B-GGUF) | 23/11/2026 |
| 5 | Ollama: [decision models](https://docs.ollama.com/capabilities/decision.md), [API systemone](https://docs.ollama.com/api/systemone.md) | – |
| 6 | [Ollama blog về decision models](https://ollama.com/blog/decision-models) | 29/09/2026 |
| 7 | [Các tag qwen3.5](https://ollama.com/library/qwen3.5/tags) | – |
| 8 | [Ollama issue #14645](https://github.com/ollama/ollama/issues/14645) | Đóng 07/07/2026 |
| 9 | Ollama: [context length](https://docs.ollama.com/context-length), [structured outputs](https://docs.ollama.com/capabilities/structured-outputs), [thinking](https://docs.ollama.com/capabilities/thinking), [API chat](https://docs.ollama.com/api/chat) | – |
| 10 | [Ollama FAQ](https://docs.ollama.com/faq) | – |
| 11 | [oMLX: Qwen3.5-9B trên M1 Pro 32 GB](https://omlx.ai/benchmarks/iha3k32k) | 09/03/2026 |
| 12 | [BAAI/bge-m3](https://huggingface.co/BAAI/bge-m3) | – |
| 13 | [bge-m3 trên Ollama](https://ollama.com/library/bge-m3) | – |
| 14 | [Ollama trên macOS](https://docs.ollama.com/macos) | – |
| 15 | [Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B) | 02/2026 |
| 16 | [ollama trên PyPI](https://pypi.org/project/ollama/) | 03/12/2026 |
| 17 | [Ollama 0.34.4](https://github.com/ollama/ollama/releases/tag/v0.34.4) | 23/09 |
| 18 | [Ollama issue #17823](https://github.com/ollama/ollama/issues/17823) | Mở 17/08/2026 |
| 19 | [Các bản phát hành Ollama](https://github.com/ollama/ollama/releases) | 19/12 |
| 20 | [VN-MTEB](https://arxiv.org/html/2507.21500v1) | 07/2025 |
| 21 | [LM Studio structured output](https://lmstudio.ai/docs/developer/openai-compat/structured-output) | – |
| 22 | [llama.cpp grammars](https://github.com/ggml-org/llama.cpp/blob/master/grammars/README.md) | – |
| 23 | [mlx-lm trên PyPI](https://pypi.org/project/mlx-lm/) | 16/10/2026 |
