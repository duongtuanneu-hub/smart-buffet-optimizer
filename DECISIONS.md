# DECISIONS

Product Owner (PO) là người quyết định duy nhất (D-27). Nội dung gốc của các quyết định đã thay đổi nằm trong lịch sử Git, tại commit `40e6d08`.

## 1. Governance

| ID | Ngày | Quyết định |
| :--- | :--- | :--- |
| D-26 | 2026-12-23 | Smart Buffet Optimizer là **sản phẩm cá nhân độc lập**. Hiệu lực ngay, ưu tiên cao hơn mọi ràng buộc quản trị cũ có mâu thuẫn |
| D-27 | 2026-12-23 | PO có toàn quyền về scope, architecture, technology stack, roadmap và release. Không cần phê duyệt bên ngoài. Claude Code là AI development assistant chính |
| D-28 | 2026-12-23 | Backend tiếp tục theo hướng Python và FastAPI. Cho phép frontend hoàn chỉnh, framework chưa chốt. Cho phép thư viện open-source phù hợp. Ưu tiên local AI và free deployment khả thi |
| D-29 | 2026-12-23 | PO quyết định deadline. Kế hoạch 4 tuần chỉ là baseline tham khảo cho tới khi PO xác nhận lại. Không tự động cắt tính năng vì deadline cũ |
| D-36 | 2026-12-23 | Repository `duongtuanneu-hub/smart-buffet-optimizer` ở chế độ **PUBLIC lâu dài**. Đây là quyết định có chủ đích, thay D-06. Public **không** tự động cấp quyền sử dụng lại source code hay nội dung; license chờ P-36 |
| D-37 | 2026-12-23 | **Làm sạch tài liệu công khai** của repository, đảm bảo phù hợp với một sản phẩm cá nhân độc lập và có thể sử dụng làm portfolio chuyên nghiệp. Bảo toàn toàn bộ quyết định sản phẩm đã chốt, kết quả nghiên cứu hợp lệ và Git history |

## 2. Scope MVP mới nhất

| ID | Ngày | Quyết định | Thay đổi so với trước |
| :--- | :--- | :--- | :--- |
| D-30 | 2026-12-23 | AI local **trích xuất tên món và phân loại món mới** chưa có trong database. Có cơ chế khi không đủ tin cậy. Không tự suy luận món an toàn cho người dị ứng | Mở rộng D-21, trả lời P-26 |
| D-31 | 2026-12-23 | Import URL từ **đúng 1 website** trong MVP. Nhà hàng khác dùng các cách nhập còn lại | Thay "1–2 website" ở D-21 |
| D-32 | 2026-12-23 | **Slider tương tác điều chỉnh sức ăn** và cập nhật kết quả phân tích | Khác thanh trượt sở thích ở D-24, xem P-31 |
| D-33 | 2026-12-23 | **Sửa và xóa từng món**, gồm sửa phân loại của AI. Xử lý hiệu lực xác nhận thành phần sau khi sửa | Trả lời một phần P-24 |
| D-34 | 2026-12-23 | **So sánh hai hạng vé** theo cùng một hồ sơ người dùng | Trả lời phần còn lại của P-24 |
| D-35 | 2026-12-23 | **Gợi ý câu hỏi cần xác minh với nhà hàng**, ưu tiên theo mức ảnh hưởng tới quyết định mua vé | Trả lời P-25 |
| D-38 | 2026-12-24 | Chọn định hướng **Premium UI/UX**: giao diện web hoàn chỉnh; mobile-first, responsive; design system đồng bộ; dashboard; interactive charts; slider sức ăn tương tác; dark mode và light mode; animation và micro-interactions; ảnh món chất lượng cao, có quyền sử dụng; hướng tới sản phẩm thương mại; hỗ trợ PWA **nếu khả thi** | Mở rộng D-28. Framework, thư viện, cách triển khai và thứ tự ưu tiên từng hạng mục **chưa chốt** (P-28, P-37). Giữ nguyên D-30 đến D-35 |
| D-39 | 2026-12-24 | Điều kiện chọn công nghệ: không yêu cầu nhập thông tin thanh toán, không phụ thuộc dịch vụ trial có thời hạn, ưu tiên open-source, có khả năng dùng cho sản phẩm thương mại sau này | Làm rõ D-04, D-28 |
| D-40 | 2026-12-24 | Chọn **phương án H, Custom Design System**: (1) `frontend-design` của Anthropic là design skill chính, theo cách môi trường cho phép; (2) `ui-ux-pro-max` chỉ để tham khảo visual design, typography, color, layout, **không cài**; (3) `impeccable` chỉ để tham khảo design critique, UI audit, design quality, **không cài**; (4) `DESIGN.md` riêng cho sản phẩm; (5) custom subagent chuyên review UI/UX; (6) định hướng Playwright để kiểm thử, chụp và review giao diện thật; (7) định hướng axe-core cho accessibility testing; (8) design system, subagent và checklist hợp lệ quản lý trên GitHub cá nhân; (9) không sao chép nguyên bộ skill bên ngoài, tuân thủ license và attribution; (10) chi phí phát sinh 0 đồng | Giải quyết P-38. Không chốt P-11, P-14, P-19, P-28, P-29, P-37, P-39. Chi tiết và workflow dự kiến: [Design Skills Audit](docs/design-research/01_DESIGN_SKILLS_AUDIT.md), mục 4.3 |
| D-41 | 2026-12-24 | Cho phép **Phase 2B** với mức đầu tư **Maximum WOW Interactive Prototypes**: 3 visual concept độc lập (Men Ngọc, Đường Hòa Vốn, Cân Đồng Hồ), 8 màn hình tương tác cho mỗi concept, 1 portal để trải nghiệm và so sánh. HTML, CSS, JavaScript thuần, mở bằng `file://`, không dependency | Prototype chỉ phục vụ quyết định thiết kế. **Không** chốt frontend framework, kiến trúc, database, deployment hay visual direction (P-09, P-28, P-29, P-37 vẫn mở) |
| D-42 | 2026-12-24 | Thử nghiệm **Concept D, Premium Culinary Intelligence**, chỉ một màn hình Kết quả: kế thừa bản sắc ẩm thực của Men Ngọc, cách giải thích dữ liệu của Đường Hòa Vốn, chiếc cân của Cân Đồng Hồ khi có giá trị UX. Mục tiêu chất lượng thị giác từ 90/100, chấm có evidence | Là thử nghiệm để so sánh, **không** phải chọn hướng thiết kế. P-37, P-28, P-39 vẫn mở. Không đổi business rules. Giữ nguyên ba concept A, B, C |
| D-43 | 2026-12-24 | Với Concept D: cho phép **nhúng font mã nguồn mở** hỗ trợ đủ tiếng Việt, miễn phí thương mại, self-hosted, lưu đủ license; và **dùng ảnh món từ nguồn hợp lệ**, miễn phí thương mại, không dùng asset chưa xác minh quyền | Chỉ áp dụng cho thử nghiệm D. Nguồn và mức dùng ảnh trong MVP vẫn chờ P-39. P-37, P-28 vẫn mở |
| D-44 | 2026-12-25 | Chọn **phương án A, Multi-Agent Governance**: một bộ quy tắc thống nhất cho Claude Code, Antigravity, Codex và AI khác sau này. `AGENTS.md` là nguồn quy tắc chung duy nhất; `CLAUDE.md` và `GEMINI.md` nạp hoặc dẫn về đó, chỉ giữ điểm riêng của từng công cụ, không hướng dẫn vượt sandbox; `HANDOVER.md` dùng để bàn giao | Bổ sung D-27: Claude Code vẫn là trợ lý chính, quyền quyết định của PO không đổi. Không chốt pending decision nào |
| D-45 | 2026-12-25 | Nguồn ảnh món: chọn **phương án D, kết hợp** ảnh thật có quyền sử dụng phù hợp và ảnh tạo bằng AI (ComfyUI trên máy nếu model đủ điều kiện thương mại, hoặc ChatGPT Images do PO tạo theo prompt). Theo một chuẩn hình ảnh chung, có metadata và giấy phép từng ảnh, ghi rõ ảnh minh họa và ảnh AI, chi phí phát sinh 0 đồng | Giải quyết **phần nguồn ảnh** của P-39. Landing page và mức dùng ảnh trong MVP vẫn chờ. P-37 vẫn mở. Chuẩn: [Food Art Direction](docs/design/FOOD_ART_DIRECTION.md) |
| D-46 | 2026-12-25 | Chọn **phương án C: tính và hiển thị kết luận riêng cho từng phong cách ăn**. Max Value và Balanced mỗi chế độ có giá trị ước tính, chênh lệch, khoảng bất định, điểm hòa vốn và kết luận riêng; người dùng chọn phong cách ăn; kết quả, thử thay đổi, slider sức ăn và so sánh đi theo chế độ đang chọn. Không dùng kết luận Max Value cho Balanced | Thay cách làm của prototype trước đó (mọi kết luận lấy từ Max Value). Giữ nguyên ngưỡng, quy tắc dị ứng và phong cách mặc định đang dùng. Không chốt P-10, P-17, P-37. Phần còn phải quyết định: P-40 |
| D-47 | 2026-12-25 | **Dừng cải tiến prototype, đóng băng A, B, C, D và bắt đầu viết sản phẩm chính thức bằng Python ngay.** Chỉ đổi thứ tự triển khai; giữ nguyên scope, business decisions và tiêu chuẩn chất lượng. Làm vertical slice chạy được trước rồi mở rộng; test viết song song; công việc production tách khỏi PR prototype. Kiến trúc modular, không microservices sớm, chi phí phát sinh 0 đồng | Cho phép bắt đầu viết engine khi P-10, P-17, P-40 còn chờ: giá trị tạm phải nằm ở cấu hình và ghi rõ là tạm. **Không** chốt mục P-xx nào. Hướng giao diện "Premium Minimalism": xem P-37 |
| D-48 | 2026-12-25 | **Điểm hòa vốn** (P-40.1): tính cả điểm hòa vốn **đầu tiên** và điểm hòa vốn **ổn định**. Ưu tiên hiển thị điểm ổn định; điểm đầu tiên nằm trong phân tích chuyên sâu | Giải quyết P-40 (a). Ổn định: lượng ăn mà từ đó trở lên luôn đạt giá vé. Đầu tiên: lượng ăn nhỏ nhất đạt giá vé |
| D-49 | 2026-12-25 | **Phong cách ăn mặc định là Cân bằng** (P-40.2). Hiển thị đồng thời kết quả Giá trị cao nhất để đối chiếu và chuyển đổi nhanh | Giải quyết P-40 (b). Thay mặc định Max Value mà D-46 giữ tạm |
| D-50 | 2026-12-25 | **Theo sở thích** (P-40.3) có giá trị, khoảng bất định, điểm hòa vốn và kết luận riêng. Cho phép điều chỉnh mức độ yêu thích từng món, cập nhật kết quả trực tiếp. Không vượt qua ràng buộc dị ứng | Giải quyết P-40 (c), mở rộng D-46. Mức yêu thích **từng món** khác thanh trượt sở thích chung ở D-24, vẫn chờ P-31 |
| D-51 | 2026-12-25 | **Câu hỏi về dị ứng** (P-40.4): phân tích tác động của từng món chưa xác minh dị ứng; tự động ưu tiên câu hỏi có khả năng thay đổi kết luận nhiều nhất; mặc định hiển thị một câu quan trọng nhất, các câu còn lại mở rộng; tính lại thứ tự sau mỗi câu trả lời. Giữ nguyên D-16 | Giải quyết P-40 (d), bổ sung D-35. Loại câu hỏi vẫn chờ P-33 |
| D-52 | 2026-12-25 | **Premium Minimalism** là nguyên tắc thiết kế xuyên suốt sản phẩm: tối giản giao diện, thao tác, nội dung; progressive disclosure; không hy sinh accessibility, tính minh bạch và an toàn dị ứng | Bổ sung D-38. Phần còn lại của P-37 vẫn mở |
| D-53 | 2026-12-25 | **Kiến trúc** (P-09): modular monolith, FastAPI, SQLite cho giai đoạn local và MVP ban đầu. Repository interface tách database khỏi business logic, để có thể chuyển PostgreSQL sau này. Chưa làm microservices, Redis hay infrastructure phức tạp | Duyệt [kiến trúc và API](docs/03_ARCHITECTURE_AND_API_PROPOSAL.md) |
| D-54 | 2026-12-25 | **Môi trường phát triển** (P-14): cho phép tạo `backend/.venv` và cài dependency miễn phí cần thiết trong đó, bằng phương thức được cấp quyền. Không cài global, không sudo, không vượt sandbox. Bị chặn thì vẫn viết mã, kiểm thử phần chạy được, và chuẩn bị một lệnh để PO chạy. Cho phép GitHub Actions miễn phí: quyền tối thiểu, không tự deploy, không tự merge | Giải quyết P-14 |
| D-55 | 2026-12-25 | **API** (P-15): duyệt contract và endpoint trong [docs/03](docs/03_ARCHITECTURE_AND_API_PROPOSAL.md). Bắt buộc có request và response schema, OpenAPI đầy đủ, tiền tố `/api/v1`. Đọc văn bản và URL vẫn chờ P-11, P-12 | Giải quyết P-15 |
| D-56 | 2026-12-25 | **Riêng tư** (P-19): không lưu hồ sơ cá nhân, dị ứng, sở thích, sức ăn; không để chúng vào URL, log, exception, analytics hay database. Dữ liệu xác minh thành phần của nhà hàng tách khỏi hồ sơ cá nhân. Chỉ bind `127.0.0.1`; chưa cho phép public deployment hay truy cập qua mạng LAN | Giải quyết P-19. Mở công khai cần quyết định mới, cùng P-29 |
| D-57 | 2026-12-25 | **Nhập trùng món** (P-32): không tự ghi đè; phát hiện trùng và trả danh sách conflict; người dùng chọn bỏ qua, cập nhật có chủ đích, hoặc tạo món mới khi phù hợp. Thay đổi ảnh hưởng thành phần thì phải kiểm tra lại trạng thái xác minh dị ứng. Không làm mất dữ liệu âm thầm | Giải quyết phần nhập trùng của P-32 |
| D-58 | 2026-12-25 | **An toàn dị ứng**: món giáp xác, nhuyễn thể, cá đã được xác định luôn được coi là chứa dị nguyên tương ứng. Câu trả lời phủ định không ghi đè bằng chứng thành phần đã biết. Chuyển nhóm món không tự xóa cảnh báo. Có mâu thuẫn thì loại món khỏi gợi ý và yêu cầu xác minh lại. Không tuyên bố món nào an toàn tuyệt đối | Bổ sung D-16 |
| D-59 | 2026-12-25 | **Làm rõ D-51**: nếu xác minh riêng một món có thể đổi kết luận thì trả "Chưa đủ dữ liệu". Phân tích từng món và trường hợp xác minh toàn bộ; không khẳng định đã xét mọi tổ hợp. Ưu tiên câu hỏi có tác động lớn nhất | Bổ sung D-51 |
| D-60 | 2026-12-25 | **Tham số và dữ liệu tạm** (P-10, P-17, P-27): giữ giá trị hiện hành để phát triển và kiểm thử, tách khỏi thuật toán, ghi rõ là tạm. **Chưa duyệt cho production** | P-10, P-17, P-27 vẫn mở |
| D-61 | 2026-12-28 | **Frontend** (P-28): React, TypeScript strict, Vite, Tailwind CSS, shadcn/ui tùy biến; Motion khi thực sự cần; Recharts khi phù hợp. FastAPI phục vụ bản build tĩnh; SQLite ở giai đoạn local | Giải quyết P-28 |
| D-62 | 2026-12-28 | **Hướng thị giác** (P-37): Concept D là nền tảng thiết kế chính thức, theo Premium Minimalism (D-52), giữ bản sắc ẩm thực cao cấp với xanh ngọc, kem và champagne. Được cải tiến dựa trên evidence; không sao chép nguyên xi prototype | Giải quyết P-37 |
| D-63 | 2026-12-28 | **Dị ứng**: chấp nhận kết luận chuyển thành "Chưa đủ dữ liệu" sau khi có câu trả lời mới, nếu dữ liệu còn thiếu có thể làm đổi kết quả | Bổ sung D-51, D-59. Giữ nguyên D-16 và các quyết định an toàn dị ứng |
| D-64 | 2026-12-28 | **Độ chính xác**: triển khai hệ thống kiểm chứng độc lập. P-10, P-17, P-27 vẫn tạm cho tới khi có evidence; dữ liệu demo không tự trở thành dữ liệu production | Bổ sung D-60 |
| D-65 | 2026-12-28 | **Bộ giá V2** (P-27): lập bộ giá tham chiếu mới, ghi rõ quy cách, kích thước, dạng hàng, khu vực, thời gian và nguồn. **Chưa thay bộ giá hiện hành** trước khi kiểm chứng độc lập. Không giảm đồng loạt, không dùng dữ liệu giả làm ground truth, không bỏ mẫu bất lợi. Mục tiêu nghiên cứu: WAPE dưới 10%, bias tuyệt đối dưới 5%; chưa đạt thì báo trung thực | Bổ sung D-60, D-64. P-27 vẫn mở ở phần thay bộ giá trong app |
| D-66 | 2026-12-28 | **P-10, P-17 giữ tạm** cho đến khi có evidence thực tế | Bổ sung D-60 |
| D-67 | 2026-12-28 | Cho phép cập nhật `AGENTS.md` theo D-61 | Đã sửa mục 4 |
| D-68 | 2026-12-28 | **V1 là dữ liệu demo tạm thời**, chưa duyệt cho production | Bổ sung D-60 |
| D-69 | 2026-12-28 | **V2 vẫn là candidate dataset**, chưa thay V1. P-10, P-17 và việc duyệt bộ giá production vẫn chờ | Bổ sung D-65, D-66 |
| D-70 | 2026-12-28 | **Tách ngao trắng và ngao sần.** Chưa xác định được loại thì ghi `UNKNOWN`, không suy đoán | Áp dụng trong V2 |
| D-71 | 2026-12-28 | **Tách mực ống theo kích cỡ**, dựa trên quy cách thương mại có evidence | Áp dụng trong V2; ranh giới cỡ ở [quy trình V2](docs/accuracy/PRICE_V2_PROTOCOL.md), mục 7 |
| D-72 | 2026-12-28 | **Gỡ dữ liệu giá của `haisantrungnam` và `gofood`** khỏi bản hiện hành của repo công khai. Không rewrite Git history | Lịch sử Git vẫn còn các dòng cũ |
| D-73 | 2026-12-28 | **Sổ quan sát giá** trong SQLite, chỉ cho thêm, tách khỏi database của app | [Thiết kế](docs/accuracy/PRICE_LEDGER_DESIGN.md) |
| D-74 | 2026-12-28 | **Dữ liệu giá thô mới chỉ lưu trên máy**, có sao lưu, không đưa lên repo | Áp dụng cho dữ liệu thu từ nay về sau |
| D-75 | 2026-12-28 | **Nguồn chưa rõ quyền sử dụng phải cách ly**, không vào bản giá phát hành | Không tìm thấy điều khoản không có nghĩa là được phép |
| D-76 | 2026-12-28 | **Thời hạn của giá cấu hình được**; chưa chốt số ngày mặc định khi chưa có evidence | Con số thử nghiệm ở D-80 |
| D-77 | 2026-12-28 | **PO duyệt** nguồn theo lô, mẫu đối chiếu ngẫu nhiên, ngoại lệ và từng bản phát hành | |
| D-78 | 2026-12-28 | **Phải benchmark 1.000 món, 100 nhà hàng** trước khi tuyên bố đạt khả năng mở rộng | [Số đo](docs/accuracy/PRICE_LEDGER_DESIGN.md#benchmark) |
| D-79 | 2026-12-28 | **Chưa đưa bộ giá mới vào app.** Giữ V1 demo và engine hiện tại | Bổ sung D-68, D-69 |
| D-80 | 2026-12-29 | **Thời hạn giá (P-41):** kiểm tra lại sau 7 ngày, tối đa 14 ngày kể từ ngày quan sát, loại giá khuyến mãi. Ngưỡng cấu hình được, áp dụng **thử nghiệm** cho tới khi hiệu chỉnh bằng evidence thực tế | Bổ sung D-76. Cấu hình lỏng hơn chỉ dùng để mô phỏng |
| D-81 | 2026-12-29 | **Chủ sở hữu (P-42):** mỗi giá phát hành cần ít nhất 3 chủ độc lập đã xác minh bằng pháp nhân, mã số thuế hoặc bằng chứng sở hữu đáng tin cậy. Nhiều website cùng chủ góp một giá. Nguồn chưa xác minh không ảnh hưởng tới giá phát hành | |
| D-82 | 2026-12-29 | **Quyền sử dụng (P-43):** chỉ duyệt nguồn có điều khoản cho phép hoặc văn bản đồng ý rõ ràng; tách quyền nội bộ và quyền công khai thương mại; cách ly nguồn chưa rõ quyền | Bổ sung D-75. Dữ liệu đã công khai: [audit](docs/accuracy/PRICE_POLICY_AUDIT.md), xử lý theo D-84 |
| D-83 | 2026-12-29 | **Đọc lại giá (P-44):** chỉ tính lần quan sát mới nhất của cùng sản phẩm tại cùng nguồn và quy cách. Giữ toàn bộ lịch sử. Lần mới không hợp lệ thì không quay về giá cũ. Không gộp nhầm các sản phẩm khác nhau | [Cách nhận ra cùng sản phẩm](docs/accuracy/PRICE_LEDGER_DESIGN.md) |
| D-84 | 2026-12-29 | **Giá đã công khai từ nguồn chưa rõ quyền (P-45): chọn phương án B.** Đưa dòng thô về máy; repo chỉ giữ danh sách nguồn, quy tắc và kết quả tổng hợp. Chưa xóa hay di chuyển gì | [Kế hoạch](docs/accuracy/PUBLIC_PRICE_MIGRATION_PLAN.md), làm ở Issue riêng |
| D-85 | 2026-12-29 | **Duyệt kế hoạch gỡ giá thô (D-84).** Repo công khai không giữ giá tổng hợp chỉ có 1 hoặc 2 nguồn. Chưa thay đổi V1 và prototype. Không rewrite Git history. Dừng trước bước gỡ dữ liệu để CTO nghiệm thu | [Kế hoạch, lệnh, checklist](docs/accuracy/PUBLIC_PRICE_MIGRATION_PLAN.md) |
| D-86 | 2026-12-29 | **Chưa công khai giá trung vị từ nguồn chưa rõ quyền, kể cả từ 3 nơi bán trở lên** (CTO, PO chuyển). Giữ metadata, số nguồn và chỉ số benchmark tổng thể. V1, prototype và dữ liệu gốc không đổi | Chặt hơn D-85. [Kế hoạch](docs/accuracy/PUBLIC_PRICE_MIGRATION_PLAN.md) |
| D-87 | 2026-12-30 | **Duyệt kế hoạch refactor và bắt đầu R0.** Giữ `frontend/`, hướng tới `backend_core/app/modules/`, `gateway/` và `ai_service/`. Tách tác vụ nhập menu qua Redis ở giai đoạn sau. R0 chỉ cập nhật tài liệu và kiểm thử. | [Thiết kế hệ thống](docs/system-design-smart-buffet-optimizer.md). D-53 vẫn mô tả bản đang chạy. D-55, D-56, D-58 và D-79 giữ nguyên. API mới chờ duyệt. |
| D-88 | 2026-12-30 | **Đưa đủ bảy điểm đối chiếu vào R0.** Migration tác vụ ở R6 phải tránh trùng với `0002_release_policy.sql`. PO cho phép tách riêng lịch sử migration. | Kế hoạch dùng kho tác vụ độc lập, đánh số liên tục từ `0001` trong kho đó. Không sửa migration đã phát hành. |
| D-89 | 2027-01-01 | **Duyệt R5: Nginx là cổng vào tùy chọn trên máy cá nhân** (PO và CTO). Chạy trực tiếp vẫn là mặc định. Khi bật, Core chỉ nghe ở Unix socket trong thư mục riêng 0700. Gateway lỗi thì dừng, không tự chuyển sang chạy trực tiếp. PO tự cài Nginx bằng Homebrew. | [Cách chạy, giới hạn](gateway/README.md). D-56 giữ nguyên: chỉ bind `127.0.0.1`. Không đổi API. |

## 3. Quyết định trước đó

| ID | Ngày | Quyết định | Hiệu lực |
| :--- | :--- | :--- | :--- |
| D-01 | 2026-12-23 | Sản phẩm Smart Buffet Optimizer, áp dụng cho mọi nhà hàng. Cách dùng chữ "AI-powered" theo D-14 | Còn |
| D-02 | 2026-12-23 | Danh sách chức năng ban đầu | Đã thay bởi D-21, D-22, D-30 đến D-35 |
| D-03 | 2026-12-23 | Optimization Engine có ba chế độ: Max Value, Balanced, Personalized | Còn |
| D-04 | 2026-12-23 | Không phát sinh chi phí: không API, cloud hay subscription trả phí | Còn. PO làm rõ: ngoài các subscription hiện có |
| D-05 | 2026-12-23 | Dữ liệu ước tính phải có nguồn, giả định và mức độ tin cậy | Còn |
| D-06 | 2026-12-23 | Repo private `duongtuanneu-hub/smart-buffet-optimizer` | Đã thay bởi D-36 |
| D-07 | 2026-12-23 | Tài liệu gốc bên ngoài không có quyền phân phối chỉ giữ ở local, có trong `.gitignore` | Còn |
| D-08 | 2026-12-23 | Dùng Issues, branches và Pull Requests; PO merge, Claude không tự merge | Còn |
| D-09 | 2026-12-23 | PO thực hiện một mình với hỗ trợ của Claude Code | Phần điều kiện cũ hết hiệu lực, xem D-26, D-27 |
| D-10 | 2026-12-23 | Nghiệm thu Phase 0, và Phase 1A về mặt nghiên cứu; không phải duyệt mọi đề xuất | Lịch sử |
| D-11 | 2026-12-23 | Định vị: tư vấn **trước khi mua vé** | Còn |
| D-12 | 2026-12-23 | **Không** loại đồng thời Website Extraction và AI khỏi MVP | Phạm vi đã thay bởi D-30 và D-31: **cả hai** đều nằm trong MVP, không được tự bỏ một trong hai |
| D-13 | 2026-12-23 | MVP chia thành các bậc demo độc lập được | Còn |
| D-14 | 2026-12-23 | Chỉ dùng chữ "AI-powered" nếu sản phẩm thật sự có AI lúc runtime | Còn |
| D-15 | 2026-12-23 | Thước đo là giá trị nguyên liệu tham chiếu, có nguồn và khoảng bất định | Còn |
| D-16 | 2026-12-23 | An toàn dị ứng: loại mặc định món chưa xác minh | Còn |
| D-17 | 2026-12-23 | Demo kết luận dùng nhà hàng mẫu; demo nhập liệu dùng dữ liệu nhà hàng thật | Còn |
| D-18 | 2026-12-23 | Sức ăn mặc định tùy chỉnh được và ghi rõ là giả định | Còn, D-32 bổ sung slider |
| D-19 | 2026-12-23 | Dùng các mức kết luận đã đề xuất; tiêu chí cụ thể ở P-17 | Còn |
| D-20 | 2026-12-23 | Nguồn lực dự kiến 56 giờ/tuần, 224 giờ trong 4 tuần | Baseline tham khảo (D-29) |
| D-21 | 2026-12-23 | Phạm vi **Maximum WOW**. Gồm FastAPI Backend; quản lý nhà hàng và menu; nhập tay và CSV; quy hoạch động; Max Value, Balanced, Personalized; hoà vốn; độ nhạy giá; giải thích kết quả; AI local xử lý menu tiếng Việt; AI lấy menu từ văn bản dán vào; tự lấy menu từ URL (gốc: 1–2 website, nay theo D-31) | Còn, cập nhật bởi D-28, D-30, D-31 |
| D-22 | 2026-12-23 | Import Excel **ra khỏi MVP**; giữ CSV | Còn |
| D-23 | 2026-12-23 | AI phải được benchmark **trước khi** quyết định giữ lại | Còn. D-30 là mục tiêu; nếu benchmark không đạt thì hỏi PO, không tự bỏ |
| D-24 | 2026-12-23 | Thanh trượt **sở thích** được phép cắt nếu cần | Còn, chưa cắt. Không áp dụng cho slider sức ăn (D-32) |
| D-25 | 2026-12-23 | Nhịp làm việc 56 giờ/tuần | Baseline tham khảo (D-29) |

## 4. Đang chờ

Các mục "Still pending" và "Requires technical validation" **chưa được chốt**. Đề xuất của AI trong tài liệu không phải quyết định. Chọn một plan ở P-08 không tự động chốt P-11, P-28 hay P-31.

### Still pending — chờ PO quyết định

| ID | Nội dung | Cần trước khi |
| :--- | :--- | :--- |
| P-08 | Chọn Plan A, B hay C và thứ tự ưu tiên khi thiếu nguồn lực. Tham khảo: [Product Scope](docs/planning/12_PRODUCT_SCOPE.md), mục 5 | Lập roadmap |
| P-10 | Tham số thuật toán: trần nhóm, hệ số Balanced và Personalized, bước 5 g | Viết engine |
| P-17 | Quy tắc "Chưa đủ dữ liệu", nhãn "sát ngưỡng", sửa đổi L1, L2 ở [sprint/05](docs/sprint/05_ALGORITHM_VALIDATION.md) | Viết engine |
| P-21 | Các cổng kiểm soát chất lượng mới; bản cũ gắn với deadline cũ nên phải viết lại | Lập roadmap |
| P-23 | Cảnh AI trong demo dùng đoạn copy từ trang thật (đúng D-17) hay đoạn tự tạo (phải sửa D-17) | Chuẩn bị demo |
| P-27 | Duyệt bộ giá cho production: V2 có thay V1 không, sau khi kiểm chứng độc lập (D-65, D-69) | Mở cho người dùng thật |
| P-30 | Deadline, nhịp làm việc và roadmap mới | Lập kế hoạch |
| P-31 | Giữ thanh trượt sở thích bên cạnh slider sức ăn, hay cố định một mức | Thiết kế UX |
| P-32 | Phần còn lại của D-33: ngoài tên và nhóm món, sửa trường nào nữa thì mất xác nhận thành phần; xác nhận có thời hạn không. Phần nhập trùng đã chốt ở D-57 | Mở cho người dùng thật |
| P-33 | Loại câu hỏi của D-35: chỉ dị ứng, hay cả loại hàng, khối lượng và số phần tối đa | Chốt API Spec |
| P-34 | Món AI phân loại được nhưng chưa có giá: người dùng có được nhập giá không | Chốt API Spec |
| P-35 | Chi tiết của D-34: hiển thị gì khi cả hai hạng đều không đáng; món khai trong hồ sơ chỉ có ở một hạng | Chốt API Spec |
| P-36 | License cho repository public. Hiện chưa có license, nên chưa cấp quyền sử dụng lại | Nhận đóng góp hoặc cho phép người khác dùng lại |
| P-39 | Mức dùng ảnh món ăn trong MVP; landing page có thuộc MVP không. Phần nguồn ảnh đã chốt ở D-45 | Thiết kế UX |

### Requires technical validation

| ID | Nội dung | Cần kiểm chứng |
| :--- | :--- | :--- |
| P-11 | Model AI, cơ chế độ tin cậy, ngưỡng giữ hay bỏ cho **cả** trích xuất và phân loại; quy tắc "AI không tạo giá" (BR-08). PO chốt ngưỡng trước khi benchmark (D-23). Bản công khai có dùng AI trong trình duyệt không: [nghiên cứu feasibility](docs/design-research/02_FRONTEND_FRAMEWORK_COMPARISON.md), mục 9, chưa đo | Chạy model trên máy thật, đo trên menu thật |
| P-12 | Website được hỗ trợ (đề xuất Cửu Vân Long) và cách trích xuất | Tên món có trong HTML gốc; tải được bằng code. PO quyết định riêng về rủi ro khi website không ghi điều khoản |
| P-29 | Deployment miễn phí: nơi chạy backend, frontend, database và AI; có cần tài khoản người dùng không | AI local có chạy được trên free hosting không; phương án khi không |

### Resolved by Owner decision

| ID | Nội dung | Giải quyết bởi |
| :--- | :--- | :--- |
| P-02 | Chấp nhận định hướng sản phẩm | D-26 |
| P-05 | Dùng thư viện ngoài và cách tổ chức router | D-28; tổ chức router: D-53 |
| P-07 | Ai duyệt API Spec | D-27: PO. API Spec vẫn phải viết |
| P-20 | Nhịp làm việc | D-25, nay là baseline (D-29); nhịp mới ở P-30 |
| P-24 | Sửa, xóa món và so sánh hai hạng vé | D-33, D-34: giữ cả hai |
| P-25 | Câu nên hỏi nhà hàng | D-35: giữ |
| P-26 | AI phân loại món lạ | D-30: có |
| P-38 | Design skills cho Claude Code | D-40: phương án H, Custom Design System |
| P-40 | Chi tiết của D-46: điểm hòa vốn, phong cách mặc định, Theo sở thích, tổ hợp câu trả lời dị ứng | D-48, D-49, D-50, D-51 |
| P-09 | Kiến trúc, database, tổ chức router | D-53 |
| P-14 | Cách phối hợp khi Claude không cài được dependency | D-54 |
| P-15 | Response Schema | D-55 |
| P-19 | Lưu hồ sơ người ăn | D-56: không lưu |
| P-28 | Frontend framework | D-61 |
| P-37 | Hướng thị giác | D-62 |

### Obsolete

| ID | Nội dung | Vì sao |
| :--- | :--- | :--- |
| P-01, P-03, P-04, P-06, P-16 | Câu hỏi về điều kiện quản trị bên ngoài | Không còn áp dụng (D-26, D-27) |
| P-13 | Nơi đặt bảng theo dõi công việc theo mẫu cũ | Theo dõi bằng GitHub Issues (D-08) |
| P-18 | Phần code PO phải tự viết | Không còn là điều kiện |
| P-22 | Số endpoint gửi đi duyệt | Không còn giới hạn bên ngoài; danh sách endpoint chốt trong API Spec |
