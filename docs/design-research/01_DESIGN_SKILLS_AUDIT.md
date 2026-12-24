# 01. Đánh giá skill, plugin và MCP hỗ trợ thiết kế UI

Ngày: 2026-12-24. Phạm vi: công cụ giúp Claude Code **thiết kế và review** UI, không phải dependency của ứng dụng. Khuyến nghị trong tài liệu là đề xuất của AI. Riêng **phương án H ở mục 4.3 là quyết định của PO** (D-40).

## Kết luận

**PO đã chọn phương án H, Custom Design System** (D-40, mục 4.3). Các điểm dưới đây là kết quả nghiên cứu của AI trước quyết định đó.

1. **Skill chính:** `frontend-design` của Anthropic. Một file Markdown 9.390 byte, Apache-2.0, không script, không hook.
2. **Chỉ dùng khi review:** `web-design-guidelines` của Vercel. Bộ quy tắc MIT, đi kèm sẵn, không tải từ mạng.
3. **Nguồn sự thật về thiết kế:** `DESIGN.md` và một skill riêng của dự án, do ta tự viết. Nội dung riêng của sản phẩm (tiếng Việt, dị ứng, độ tin cậy) không công cụ nào có sẵn.
4. **Không đề xuất cài `impeccable` và `ui-ux-pro-max-skill`.** Đã đọc một phần mã nguồn ưu tiên, không thấy mã độc trong phần đó. Nhưng audit còn PARTIAL, cách cài đầy đủ ở mức rủi ro HIGH, và cả hai trùng vai trò với `frontend-design`.
5. Chưa cài đặt hay chạy công cụ nào. Không có benchmark.

## 1. Mức độ bằng chứng

| Nhãn | Nghĩa |
| :--- | :--- |
| VERIFIED | Đã đọc nguồn gốc ngày 2026-12-24 |
| ESTIMATED | Suy luận, có ghi cách tính. Token = byte / 4 |
| UNKNOWN | Chưa xác minh được |
| BLOCKED | Bị chặn quyền, không tìm đường khác |

| Repo | HEAD | Đã đọc | Trạng thái |
| :--- | :--- | :--- | :--- |
| anthropics/skills | `719bc4d770` | SKILL.md của frontend-design, webapp-testing; license | VERIFIED, trừ script Python |
| anthropics/claude-code | `c0b4966359` | Cây thư mục, LICENSE.md | VERIFIED |
| anthropics/claude-plugins-official | `c9308d8f85` | Cây thư mục và hash của plugin frontend-design | VERIFIED |
| vercel-labs/agent-skills | `18e8440f8e` | SKILL.md của web-design-guidelines, README | VERIFIED |
| vercel-labs/web-interface-guidelines | `434b7f9136` | command.md, một phần AGENTS.md và README | VERIFIED, trừ `install.sh` |
| Leonxlnx/taste-skill | `bada7b70eb` | 6 SKILL.md, một phần SECURITY.md | PARTIAL, chưa đọc script |
| google-labs-code/design.md | `326ec860e5` | README, package.json của CLI | PARTIAL, chưa đọc mã linter |
| shadcn-ui/ui (skill, MCP) | `b37b8de86a` | Phần lớn SKILL.md, mcp.md, docs | PARTIAL |
| Nutlope/hallmark | `04977e15f3` | 16.000/18.239 byte SKILL.md, SECURITY.md, package.json | PARTIAL, chưa đọc script |
| upstash/context7 | `2c64c49ad2` | Tìm từ khóa trong README, trang giá | PARTIAL |
| pbakaus/impeccable | `3c761b60f7` | Launcher, hook, installer, SKILL.md; grep phần Rust về network và telemetry | PARTIAL, xem mục 2.3 |
| nextlevelbuilder/ui-ux-pro-max-skill | `96cb393334` | Skill chính, CLI, workflow phát hành, 7 SKILL.md | PARTIAL, 23 script phụ **BLOCKED** |

Stars, license và ngày push lấy từ snapshot chung ngày 2026-12-24. Stars không dùng để xếp hạng.

## 2. Hai repo bắt buộc: static audit

PO cho phép đọc mã nguồn hai repo này ngày 2026-12-24. Audit chỉ **đọc** mã ở commit đã ghim, không cài, không chạy. Hành vi được suy từ mã, chưa quan sát lúc chạy. "Không thấy" nghĩa là không có kết quả trong phần đã đọc hoặc grep.

| Mức rủi ro (đánh giá của AI) | ui-ux-pro-max | impeccable |
| :--- | :--- | :--- |
| Chép tay một phần tối thiểu | **LOW**: skill chính | **LOW**: chỉ vài file Markdown |
| Dùng công cụ kèm theo | **MEDIUM**: npm CLI | **MEDIUM**: launcher và engine, không hook |
| Cài đầy đủ | **HIGH** cho tới khi audit xong | **HIGH**: plugin hoặc `npx` có hook |
| Trạng thái audit | **PARTIAL** | **PARTIAL** |

HIGH nói về **mức phơi nhiễm và phần chưa đọc**. Không phát hiện mã độc trong phần đã đọc.

### 2.1 nextlevelbuilder/ui-ux-pro-max-skill

Commit `96cb393334889490f551333ebbc0257852df712e`, v2.15.0. Tên file dưới đây tính từ thư mục skill hoặc `cli/`.

| Hạng mục | Kết quả từ mã nguồn |
| :--- | :--- |
| Cấu trúc | 7 skill: `ui-ux-pro-max` (chính), `design`, `design-system`, `ui-styling`, `brand`, `banner-design`, `slides` |
| Hook, quyền | 7 file SKILL.md không có `hooks` hay `allowed-tools`. `stack/.claude/settings.json` có tồn tại nhưng **chưa đọc được** |
| Dependency | Skill chính: chỉ Python 3 và thư viện chuẩn. CLI: 4 package npm, không có `postinstall` |
| Network, telemetry | Skill chính: không thấy. Riêng `preview.html` tải Google Fonts khi mở (`preview.py:214`). CLI: gọi `api.github.com` khi dùng `versions` hoặc `update`, và **tự gửi `GITHUB_TOKEN` nếu biến này có trong môi trường** (`github.ts:70`) |
| Dịch vụ ngoài | Tài liệu của skill `design` nêu Gemini, Atlas Cloud, MuAPI và vài dịch vụ khác, cần API key. Script chưa đọc được |
| Filesystem | Skill chính chỉ ghi khi có `--persist` hoặc `--preview`; tên file được lọc (`design_system.py:1560-1582`). CLI ghi `.claude/skills/`, hoặc thư mục home khi dùng `--global` |
| Auto-update | Không chạy ngầm. Lệnh `update` chạy `npm install -g` rồi ghi đè (`update.ts:110-124`) |
| Supply chain | Bước phát hành chạy `npx --yes` không ghim version, trong môi trường có `NPM_TOKEN` (`release.yml:78-90`) |
| Offline, project scope | Theo mã, skill chính chạy offline và đặt được trong `.claude/skills/`. Chưa chạy thử |
| Context (ESTIMATED) | SKILL.md khoảng 4.700 token; hai file reference thêm khoảng 9.800 khi đọc; bản do CLI tạo có thể tới 15.000 |
| License | MIT, đưa được vào repo public nếu giữ notice. `ui-styling` ghi MIT nhưng kèm văn bản Apache-2.0. Nguồn dữ liệu của phần lớn palette và cặp font ghi chưa đầy đủ |

**Độ hợp với dự án: thấp đến trung bình.**

- Mạnh ở checklist UX và accessibility.
- 36 trong 74 cặp font có ít nhất một font thiếu subset tiếng Việt, và không thấy cảnh báo ở phần đã đọc. Chỉ một cặp nhắm tới tiếng Việt.
- Cả 20 preset chuyển động dùng GSAP, thư viện mà nghiên cứu này đề xuất không dùng.
- Palette nhà hàng dùng cùng một màu đỏ cho màu chính và màu lỗi.
- Không có hướng dẫn về dị ứng thực phẩm. `--persist` tạo `MASTER.md`, thành nguồn sự thật thứ hai bên cạnh `DESIGN.md`.

### 2.2 pbakaus/impeccable

Commit `3c761b60f7ef4c27c8254692b7138b63ff9a90df`, skill 4.13.20, engine 0.1.55. `main` đã có commit mới hơn, chưa audit.

| Hạng mục | Kết quả từ mã nguồn |
| :--- | :--- |
| Cấu trúc | 1 skill với 24 lệnh, launcher, engine Rust, plugin có hook, npm CLI, extension trình duyệt |
| Launcher | Lần chạy đầu tải binary khoảng 25 MB từ GitHub Releases vào `~/.impeccable/bin`, **ngoài project**. Có kiểm SHA-256 và từ chối khi sai (launcher:688-742). Nhưng binary **có sẵn** ở `~/.impeccable/bin` hoặc `PATH` chỉ được hỏi version, không kiểm hash (launcher:538-541, 567-568). Chưa xác minh binary được build từ đúng mã nguồn này |
| Hook | SessionStart, PostToolUse (`Edit\|Write`) và Stop đều gọi launcher (`hooks.json:3-54`), nên hook có thể kích hoạt việc tải binary. Tài liệu của tác giả nói hook chạy ngoài sandbox |
| `npx install` | Không có `postinstall`. Khi không có terminal, cài vào project sẽ thêm hook **mà không hỏi** (`commands.rs:559-564`), trừ khi dùng `--no-hooks`. Có thể đăng ký kết nối với Chrome, Edge, Brave (`host_setup.rs:141-193`) |
| Telemetry | Mặc định tắt cho tới khi người dùng đồng ý (`telemetry.rs:184-191`) |
| Network khác | Kiểm tra cập nhật tối đa mỗi 24 giờ, và request lấy ý tưởng thiết kế, đều tới impeccable.style. Tắt telemetry **không** chặn hai loại này; `IMPECCABLE_OFFLINE` chặn được |
| Offline | `IMPECCABLE_OFFLINE` **không** chặn việc tải engine lần đầu, trái với README. Khi đã có engine thì chạy được |
| Upload | Chỉ sau khi đăng nhập và đồng ý từng loại. Không thấy upload mã nguồn khi chưa đăng nhập |
| Server cục bộ | Các server đã xem chỉ bind `127.0.0.1` |
| Dịch vụ trả phí | Gói Pro, và `generate-image` dùng OpenAI key. Không cần cho phần miễn phí |
| Auto-update | Không tự cập nhật; chỉ nhắc |
| Context (ESTIMATED) | Audit khoảng 5.100 token; màn hình mới khoảng 11.100; hướng thiết kế mới khoảng 18.500 |
| License | Apache-2.0, kèm NOTICE. Không chép `modern-screenshot.umd.js` vì không thấy license |

**Điểm trái với quy tắc dự án:** `new-work-world.md:15` bảo agent dùng đường chạy lệnh ít bị sandbox nhất. `CLAUDE.md` mục 8 yêu cầu khi bị chặn thì báo cáo, không lách.

**Độ hợp với dự án: trung bình.** Checklist có slider cảm ứng, contrast, dark mode. Nhưng luồng redesign thay luôn `DESIGN.md` (`SKILL.md:17`), và `font-fetch` không lấy subset tiếng Việt (`font_fetch.rs:16`).

### 2.3 Phạm vi còn thiếu

| | ui-ux-pro-max | impeccable |
| :--- | :--- | :--- |
| Đã đọc hết | SKILL.md và `search.py` của skill chính, toàn bộ `cli/src`, workflow phát hành, LICENSE. SKILL.md của 6 skill phụ được đọc với dòng dài bị cắt | Launcher (sh), `hooks.json`, `cli.js`, SKILL.md, NOTICE, vài reference |
| Đọc một phần hoặc grep | Các script còn lại của skill chính, README, CSV | Các phần Rust về telemetry, network, hook, installer, server |
| Chưa đọc | 23 script của skill phụ; `stack/` (settings, MCP, setup.sh); `skill.json`; `CLAUDE.md`, `AGENTS.md`; `gallery/`, `projects/`, `preview/`, `scripts/` ở gốc, `cli/scripts/`; 22 CSV theo stack; test | Phần lớn khoảng 15,6 MB mã Rust; `impeccable.cmd`; JavaScript của live mode; extension; workflow |
| Lý do | Hai lệnh `gh api` qua Bash bị từ chối, **hệ thống không nêu lý do**, không thử lại | Khối lượng. Không lệnh đọc nào bị từ chối |

Chưa so package đã phát hành trên npm với mã nguồn, và chưa quét lỗ hổng của dependency.

## 3. Các ứng viên khác

### 3.1 frontend-design (Anthropic)

- **Vị trí:** thư mục này **không còn** trong `anthropics/claude-code` tại HEAD đã ghim. Plugin hiện nằm ở `anthropics/claude-plugins-official`. File SKILL.md ở đó trùng hash với bản trong `anthropics/skills` (`a5333457c4`) (VERIFIED).
- **Nội dung:** lập kế hoạch token, tự phê bình rồi mới viết code. Nêu tên các dấu hiệu "AI-generated": nền kem với serif, nền đen với một màu chói, card bo góc giống hệt nhau, eyebrow viết hoa.
- **An toàn:** chỉ có Markdown và license. Không script, hook hay network. Khoảng 2.350 token khi dùng (ESTIMATED).
- **License:** Apache-2.0 cho skill này. Lưu ý repo `anthropics/claude-code` lại là "All rights reserved", nên không copy từ đó.
- **Hạn chế:** thiên về landing page và "hero". Không có quy tắc cho dashboard hay tiếng Việt.

### 3.2 web-design-guidelines và web-interface-guidelines (Vercel)

- Skill chỉ gồm SKILL.md 2.077 byte và `references/command.md` 8.055 byte, khoảng 2.500 token (ESTIMATED).
- Bản kèm theo trùng hash với bản gốc (`3eb3a212b7`) (VERIFIED). SKILL.md ghi rõ không tải quy tắc từ mạng.
- Kết quả theo dạng `file:line`. Có mục accessibility, form, focus, dark mode, safe area, `Intl.NumberFormat`.
- **License:** `web-interface-guidelines` có file MIT. `agent-skills` chỉ ghi "MIT" trong README, không có file LICENSE. Nên vendor `command.md` từ repo thứ nhất và tự viết phần bọc.
- **Cần sửa cho dự án:** quy tắc Title Case và ưu tiên `&` không hợp tiếng Việt. Ngưỡng chạm 44px và input 16px trên mobile chỉ có ở `AGENTS.md`, không có trong `command.md`.

### 3.3 google-labs-code/design.md (Apache-2.0)

- Định dạng gồm token YAML và phần giải thích Markdown. CLI có `lint`, `diff`, `export` ra Tailwind hoặc DTCG; lint kiểm tra tương phản WCAG AA 4,5:1.
- Trạng thái ghi rõ là **alpha**, định dạng có thể đổi. README không mô tả cách khai báo cặp light/dark.
- `package.json` của CLI không có `postinstall`. Cần Node 18 trở lên.
- Dùng được định dạng mà không cần CLI. CLI là bước tùy chọn về sau.

### 3.4 shadcn skill và MCP server (MIT)

- Chỉ có ích **nếu PO chọn shadcn/ui** (P-28 chưa chốt).
- **Rủi ro cần biết:** SKILL.md chứa lệnh inline `npx shadcn@latest info --json`, chạy ngay khi skill được nạp. Frontmatter còn cấp sẵn quyền cho mọi lệnh `npx shadcn@latest *`. `@latest` không ghim phiên bản, nên code chạy có thể thay đổi giữa hai lần dùng.
- SKILL.md 22.307 byte, khoảng 5.600 token, vượt mức 5.000 token được giữ lại sau khi compact.
- MCP server chạy local qua stdio, có 7 tool. Docs không nêu chi phí. Tra cứu registry cần mạng.
- Nếu dùng: vendor phần `rules/`, bỏ lệnh inline và `allowed-tools`, ghim phiên bản CLI.

### 3.5 taste-skill (MIT, v2.6.0)

- Có **Stop hook** trong frontmatter, chạy `gate.mjs` khi kết thúc lượt, timeout 600 giây. SECURITY.md nói hook thoát ngay nếu chưa có build được kích hoạt, và script không gửi telemetry. Chưa đối chiếu với code.
- Thư mục skill có 3.531 file, **117 MB**. Không phù hợp để vendor.
- Trigger rất rộng, trùng `frontend-design`. Quy tắc "ít nhất tám section" dành cho landing page.
- Đáng tham khảo: `operations` (phân biệt pending, stale, unavailable và số 0) và `data-picture` (nhãn trực tiếp, không bắt đầu trục cột khác 0).

### 3.6 Hallmark và nhóm phát hiện giao diện AI

- Hallmark (MIT, v2.0.0) có `sloplint.mjs` kiểm tra kết quả render. Kho rule ở `references/gates.md`.
- Skill 187 file, 7,1 MB. SKILL.md khoảng 4.600 token (ESTIMATED), kèm yêu cầu nạp nhiều reference mỗi lần dựng trang.
- Có script cài hook `install-hook.mjs` sửa settings của agent; `imagegen.mjs` dùng `TOGETHER_API_KEY` (dịch vụ ngoài). Cả hai là tùy chọn, không dùng.
- Tập trung vào website. Quy tắc cấm animate `width`/`height` và cấm chữ hoa giãn cách trùng với các skill trên.
- `nate-zz/DeSlop` (MIT, 1 star), `lcsxu/zero-slop` (Apache-2.0, 17 stars, URL cũ chuyển hướng) và `borghei/Claude-Skills` (license không xác định): chỉ xem metadata, không đề xuất.

### 3.7 webapp-testing, context7, Figma MCP

| Công cụ | Kết quả | Đề xuất |
| :--- | :--- | :--- |
| webapp-testing | Apache-2.0. Viết script Playwright bằng Python, hợp backend. SKILL.md bảo Claude không đọc source trước khi chạy script | Để sau, cần duyệt script và cài Playwright |
| context7 | MCP từ xa. Free 1.000 lượt gọi mỗi tháng, hết thì dừng. Câu truy vấn gửi ra bên thứ ba | Không cần lúc này |
| Figma MCP | Gói Starter: **tối đa 20 lượt đọc mỗi tháng** (VERIFIED). Bài viết cũ ghi 6 lượt là lỗi thời | Loại: quá ít để làm việc |

## 4. Chấm điểm

Tổng 100. "?" nghĩa là chưa xác minh, bị giới hạn tối đa 60% số điểm. Cột Claude Code giới hạn ở 9 cho mọi ứng viên vì chưa skill nào được nạp thử. Cột Hiệu năng tính theo chi phí context.

| Ứng viên | Phù hợp 20 | Lõi 15 | Claude Code 15 | Chi phí, license 15 | Bảo trì 10 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| web-design-guidelines | 15 | 13 | 9? | 15 | 8 |
| frontend-design | 15 | 12 | 9? | 15 | 8 |
| DESIGN.md | 17 | 12 | 9? | 14 | 6 |
| shadcn skill | 14 | 13 | 9? | 14 | 8 |
| shadcn MCP | 11 | 11 | 9? | 14 | 8 |
| webapp-testing | 12 | 11 | 9? | 15 | 7 |
| context7 | 9 | 11 | 9? | 11 | 8 |
| Hallmark | 10 | 9? | 9? | 13 | 7 |
| taste-skill | 9 | 11 | 9? | 14 | 7 |
| impeccable | 12 | 9? | 9? | 12 | 8 |
| ui-ux-pro-max | 10 | 9? | 9? | 12 | 7 |

| Ứng viên | Hiệu năng 10 | A11y 5 | Tích hợp 5 | Trưởng thành 5 | **Tổng** | Vai trò |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| web-design-guidelines | 9 | 4 | 5 | 4 | **82** | Review |
| frontend-design | 10 | 3 | 5 | 4 | **81** | Chính |
| DESIGN.md | 8 | 4 | 4 | 3 | **77** | Nguồn sự thật |
| shadcn skill | 6 | 4 | 3 | 5 | **76** | Có điều kiện |
| shadcn MCP | 7 | 3 | 3 | 5 | **71** | Có điều kiện |
| webapp-testing | 9 | 2 | 3 | 4 | **72** | Để sau |
| context7 | 8 | 1 | 4 | 5 | **66** | Không cần |
| Hallmark | 5 | 4 | 3 | 4 | **64** | Tham khảo |
| taste-skill | 4 | 3 | 2 | 4 | **63** | Tham khảo |
| impeccable | 4 | 3? | 2 | 4 | **63** | Tham khảo |
| ui-ux-pro-max | 4 | 3? | 3 | 4 | **61** | Tham khảo |

Điểm của hai repo cuối là cho cách dùng đầy đủ tính năng. Điểm license của `ui-ux-pro-max` tăng từ 9 lên 12 sau khi đọc license và mã; phần còn lại giữ nguyên. Chất lượng thiết kế của cả hai chưa được thử. Figma MCP không chấm vì đã loại.

### 4.1 So sánh 7 tổ hợp

**Chưa chạy benchmark nào.** Mức Cao, Trung bình, Thấp là kỳ vọng suy từ nội dung skill (ESTIMATED), không phải kết quả đo. Token là ước tính cho một màn hình mới, chưa tính output của lệnh và `DESIGN.md`.

FD = `frontend-design`, UP = `ui-ux-pro-max` (skill chính), IM = `impeccable`.

| Tổ hợp | Chất lượng kỳ vọng | Consistency | Tránh generic UI | Trùng lặp | Xung đột instruction | Token |
| :--- | :--- | :--- | :--- | :--- | :--- | ---: |
| A. FD | Trung bình – cao | Trung bình | Cao | Không | Thấp | 2.350 |
| B. UP | Trung bình | Trung bình – cao | Thấp – trung bình | Không | Trung bình | 4.700 – 14.500 |
| C. IM | Cao | Cao | Cao | Không | Trung bình | 11.100 – 18.500 |
| D. FD + UP | Trung bình – cao | Trung bình | Trung bình | Trung bình | Trung bình – cao | 7.050 – 16.850 |
| E. FD + IM | Cao | Trung bình | Cao | Cao | Cao | 13.450 – 20.850 |
| F. UP + IM | Trung bình – cao | Thấp – trung bình | Trung bình | Cao | Cao | 15.800 – 33.000 |
| G. Cả ba + `DESIGN.md` | Không rõ | Trung bình | Trung bình | Rất cao | Rất cao | 18.150 – 35.350 |
| **Đề xuất:** A + `DESIGN.md` | Trung bình – cao | Cao | Cao | Không | Thấp, vì `DESIGN.md` quyết định | 2.350, chưa tính `DESIGN.md` |

| Tổ hợp | Security khi dùng đủ tính năng | Bảo trì | Chi phí | Hợp với Claude Code (chưa chạy thử) |
| :--- | :--- | :--- | :--- | :--- |
| A | **LOW** | Thấp, một file | 0 đồng | Cao: chỉ Markdown |
| B | LOW nếu chỉ skill chính; HIGH nếu cả plugin | Trung bình, cần Python và cập nhật dữ liệu | 0 đồng với skill chính | Trung bình – cao |
| C | MEDIUM không hook; HIGH có hook | Cao, engine đổi nhanh | 0 đồng với phần miễn phí | Cao về tính năng, phụ thuộc hook và engine |
| D | Như B | Trung bình | 0 đồng | Hai skill cùng tự kích hoạt |
| E | Như C | Cao | 0 đồng với phần miễn phí | Hai skill cùng tự kích hoạt |
| F | Mức cao hơn của B và C | Cao | 0 đồng với phần miễn phí | Hai hệ lưu thiết kế khác nhau |
| G | Mức cao hơn của B và C | Rất cao | 0 đồng với phần miễn phí | Ba skill tranh trigger; ba nơi ghi quy tắc |
| **A + `DESIGN.md`** | **LOW** | Thấp, thêm một file do ta viết | 0 đồng | Cao: chỉ Markdown |

- **Trùng lặp và xung đột:** cả ba tự kích hoạt khi làm UI. FD tự tìm hướng riêng, UP tra mẫu theo loại sản phẩm, IM có quy trình và file riêng. Dùng chung thì agent phải chọn giữa ba lời khuyên.
- **G không tốt hơn chỉ vì có nhiều skill hơn.** `DESIGN.md` giúp consistency, nhưng IM có thể thay nó và UP tạo thêm `MASTER.md`.

### 4.2 Recommendation về design skills

*Đề xuất của AI trước D-40. Quyết định hiện hành ở mục 4.3.*

**Đề xuất: tổ hợp A cộng `DESIGN.md` riêng của dự án** và bộ quy tắc review của Vercel, như ở mục 7. Đây là biến thể của A, **không phải** một trong bảy tổ hợp PO nêu, nên có dòng riêng trong bảng.

**Đánh đổi:** bảng trên xếp `impeccable` (C, E) cao hơn A về chất lượng kỳ vọng. Đề xuất này chấp nhận mức kỳ vọng thấp hơn để đổi lấy rủi ro bảo mật, context và công bảo trì thấp hơn. Mức "Cao" về consistency của A + `DESIGN.md` cũng chỉ là kỳ vọng.

- **Không đề xuất cài** `ui-ux-pro-max` hay `impeccable`. Audit cả hai còn PARTIAL, và cách cài đầy đủ của cả hai ở mức HIGH.
- Có thể **đọc để tham khảo** checklist của hai repo, rồi viết lại ý cần dùng bằng lời của ta: `quick-reference.md` của UP; `audit.md` và `craft-floor.md` của IM.
- Chỉ xem lại IM khi `frontend-design` cộng `DESIGN.md` không đủ sau màn hình đầu tiên. Khi đó cần audit phần engine còn thiếu, không dùng hook.

### 4.3 Quyết định của PO: phương án H (D-40)

Ngày 2026-12-24, PO chọn **phương án H, Custom Design System**. Phương án này thay đề xuất của AI ở mục 4.2 và giải quyết P-38. H chưa được chấm trong bảng 4.1, và chưa có kết quả đo nào.

| Thành phần | Vai trò theo D-40 | Trạng thái ngày 2026-12-24 |
| :--- | :--- | :--- |
| `frontend-design` (Anthropic) | Design skill chính, dùng theo cách môi trường cho phép | Chưa thêm vào repo |
| `ui-ux-pro-max` | **Chỉ tham khảo** visual design, typography, color, layout | Không cài. Audit giữ PARTIAL |
| `impeccable` | **Chỉ tham khảo** design critique, UI audit, design quality | Không cài. Audit giữ PARTIAL |
| `DESIGN.md` | Design system riêng của sản phẩm | Chưa tạo |
| Custom subagent | Chuyên review UI/UX | Chưa tạo |
| Playwright | Định hướng: kiểm thử, chụp và review giao diện thật | Chưa cài. Cách chạy chờ P-14 |
| axe-core | Định hướng: hỗ trợ accessibility testing | Chưa cài. Cách chạy chờ P-14 |

**Quy tắc đi kèm (D-40):**

- Design system, subagent và checklist hợp lệ được quản lý trên GitHub cá nhân.
- Không sao chép nguyên bộ skill bên ngoài. Khi tái sử dụng phải theo license và ghi nguồn.
- Chi phí phát sinh 0 đồng.

Vì không cài hai skill tham khảo, phần mã chưa đọc ở mục 2.3 **không còn là blocker** và không audit tiếp. Mức rủi ro ở mục 2 giữ nguyên. AI khuyến nghị: nếu sau này muốn cài thì audit phần còn thiếu trước.

**Workflow dự kiến cho phase thiết kế** (chưa bắt đầu, chưa thử bước nào). Thứ tự 9 bước do PO nêu; hai cột còn lại là đề xuất của AI:

| Bước | Công cụ dự kiến | Còn chờ |
| :--- | :--- | :--- |
| 1. Product requirements | [Product Requirements](../00_PRODUCT_REQUIREMENTS.md), [Product Scope](../planning/12_PRODUCT_SCOPE.md) | PO cho phép bắt đầu phase |
| 2. Design direction | [07](07_DESIGN_DIRECTIONS.md) | P-37 |
| 3. `DESIGN.md` | `frontend-design`; hai repo tham khảo | Bước 2 |
| 4. Interactive prototype | Chưa chọn | P-28, hoặc PO cho phép spike trước ([08](08_RECOMMENDED_TECH_STACK.md), mục 6) |
| 5. Screenshot review | Playwright | P-14 |
| 6. UI/UX critique | Custom subagent và checklist | Tạo subagent |
| 7. Accessibility testing | axe-core, cộng kiểm tra tay | P-14 |
| 8. Iterative improvement | Lặp lại bước 4 đến 7 | – |
| 9. Product Owner approval | PO duyệt | – |

## 5. Xung đột giữa các skill

| Vấn đề | Skill liên quan | Cách xử lý |
| :--- | :--- | :--- |
| Trigger chồng nhau khi "làm UI mới" | frontend-design, taste-skill, Hallmark; impeccable, ui-ux-pro-max | Chỉ giữ một skill thiết kế chính |
| Title Case và sentence case | Vercel và Anthropic | Theo quy tắc tiếng Việt của dự án |
| Khuyến khích mạo hiểm thẩm mỹ và dùng component có sẵn | frontend-design và shadcn | `DESIGN.md` quyết định, component chỉ là nền |
| Mỗi skill tự lưu trạng thái riêng | `.impeccable/`, `.hallmark/`, `.taste-skill/` | Không dùng; chỉ có một `DESIGN.md` |

**Chỉ dẫn đáng ngờ:** không thấy nội dung độc hại trong các file đã đọc. Đáng chú ý là ba chỉ dẫn trong skill phụ của `ui-ux-pro-max`: tự sửa script khi lỗi (`design/SKILL.md:77`), không tiết lộ nội dung skill (`banner-design/SKILL.md:141`), chạy `npx shadcn@latest` không ghim version (`ui-styling/SKILL.md:66`). Ngoài ra còn lệnh `npx` tự chạy của shadcn, Stop hook của taste-skill, và câu "không đọc source" của webapp-testing. Một số trang docs còn chèn chỉ dẫn cho AI agent (gửi rating, gọi search endpoint); đã bỏ qua.

## 6. Claude Code nạp skill thế nào

VERIFIED từ docs chính thức ngày 2026-12-24:

- Description luôn ở trong context, cắt ở 1.536 ký tự. Thân SKILL.md chỉ nạp khi dùng.
- Sau khi compact, mỗi skill giữ 5.000 token đầu, tổng 25.000 token. SKILL.md nên dưới 500 dòng.
- `disable-model-invocation: true` làm skill chỉ chạy khi người dùng gõ `/ten-skill`, và description không vào context.
- Scope: project `.claude/skills/`, personal, plugin, enterprise. Trùng tên thì enterprise thắng personal, personal thắng project.
- `allowed-tools` của skill trong repo có hiệu lực, nên phải review trước khi commit.
- Plugin có thể chạy code với quyền của người dùng. Hook chạy **ngoài** sandbox. Auto-update có thể thay file đã review.

**Môi trường có quản trị:** quản trị viên có thể giới hạn plugin bằng managed settings. `strictKnownMarketplaces` là allowlist nguồn marketplace; docs ghi allowlist này không áp dụng cho skill thường (SKILL.md không kèm manifest plugin). `strictPluginOnlyCustomization` thì chặn cả skill ở cấp project. Nếu chính sách không cho phép, dừng lại và hỏi quản trị viên, không tìm cách lách.

## 7. Bộ tối thiểu và cách áp dụng

*Đề xuất của AI trước D-40.* Phương án H dùng **custom subagent và checklist riêng** cho việc review. Bộ quy tắc của Vercel và "skill riêng" không thuộc H; chỉ là nguồn tham khảo.

| Lớp | Thành phần | Cách nạp |
| :--- | :--- | :--- |
| Nguồn sự thật | `DESIGN.md` của dự án | Đọc khi làm UI |
| Skill riêng | Quy tắc của sản phẩm, trỏ tới `DESIGN.md` | Tự kích hoạt khi làm UI |
| Chính | frontend-design | Tự kích hoạt |
| Review | web-design-guidelines | Chỉ khi gọi tay |
| Tham khảo | Hallmark `gates.md`, taste-skill `operations` và `data-picture`; `quick-reference.md` của `ui-ux-pro-max`; `audit.md`, `craft-floor.md` của `impeccable` | Không cài; đọc rồi viết lại ý bằng lời của ta |

Chi phí khi cả hai skill cùng nạp: khoảng 4.900 token, chưa tính `DESIGN.md` và skill riêng (ESTIMATED).

Khi PO cho phép đưa file skill vào repo, các bước an toàn nhất:

1. Mở Issue và branch riêng. Không dùng `npx skills add`, installer hay marketplace.
2. Copy thủ công từng file từ commit đã ghim vào `.claude/skills/`. Đúng về cơ chế theo docs, nhưng **chưa thử thực tế**.
3. Giữ file license cạnh mỗi skill. Apache-2.0 yêu cầu ghi rõ file nào đã sửa.
4. Ghi nguồn, commit và hash vào một file `SOURCES.md`. Cập nhật bằng cách xem diff, không tự động.
5. Bỏ `allowed-tools`, lệnh inline và hook. Đặt `disable-model-invocation: true` cho skill review.
6. PO xem diff rồi merge. Thử trên một màn hình trước khi dùng rộng.

## 8. Nội dung nên có trong DESIGN.md và checklist review

Đề xuất của AI, để dùng khi phase thiết kế bắt đầu.

**`DESIGN.md`** (theo thứ tự mục của định dạng Google):

- Token màu theo vai trò cho cả light và dark: nền, chữ, năm mức kết luận (Đáng, Nghiêng về đáng, Nghiêng về không đáng, Không đáng, Chưa đủ dữ liệu; tiêu chí chờ P-17), điểm hoà vốn, cảnh báo dị ứng.
- Font có đủ dấu tiếng Việt, line-height đủ chỗ cho dấu chồng, số dạng `tabular-nums`.
- Layout mobile-first, vùng chạm từ 44px, input từ 16px, safe area.
- Thời lượng chuyển động và phương án `prefers-reduced-motion`.
- Do và Don't, gồm danh sách dấu hiệu AI cần tránh.

**Quy tắc sản phẩm, cho `DESIGN.md` và checklist của subagent:**

- Kết quả đầu tiên người dùng thấy là câu trả lời "có đáng tiền với bạn không", kèm lý do.
- Ước tính phải ghi nguồn, giả định và độ tin cậy. Phân biệt "chưa có dữ liệu" với số 0.
- Dị ứng: món chưa xác minh bị loại và hiển thị rõ. **Không bao giờ ghi "an toàn"**. Không chỉ dùng màu để cảnh báo.
- Nhãn do AI gợi ý phải khác nhãn đã xác nhận, và sửa được ngay tại chỗ.
- Luôn viết đủ "slider sức ăn" và "slider sở thích". Slider dùng được bằng bàn phím và có ô nhập số.
- Tiền tệ dùng `Intl.NumberFormat('vi-VN')`. Viết hoa kiểu câu, động từ rõ ràng trên nút.
- Đủ trạng thái: loading, rỗng, lỗi, AI không khả dụng, không lấy được menu từ URL.
- Trước khi báo xong: kiểm tra ở 390px và desktop, cả light và dark, rồi chạy bước review UI/UX.

## Giới hạn và chưa kiểm chứng

- **Audit hai repo ở mục 2 là PARTIAL.** Ở lần đầu, việc tải file bị auto mode chặn. Sau khi PO cho phép, phần lớn file ưu tiên đọc được; hai lệnh đọc nhóm script phụ của `ui-ux-pro-max` vẫn bị từ chối, không nêu lý do. Xem mục 2.3.
- Ngoài hai repo ở mục 2, chưa đọc mã nguồn script của repo nào. Nhận định về các script đó dựa trên tài liệu của tác giả.
- Số token là ước tính; tiếng Việt và code có thể lệch đáng kể.
- Chưa so sánh chất lượng giao diện mà từng skill tạo ra. Cần thử trên cùng một màn hình mới kết luận được.
- Chưa kiểm tra yêu cầu thông tin thanh toán khi tạo tài khoản Figma hoặc Context7.

## Nguồn

- Claude Code docs: [skills](https://code.claude.com/docs/en/skills), [quản lý plugin cho tổ chức](https://code.claude.com/docs/en/plugins/org), [bảo mật plugin](https://code.claude.com/docs/en/plugins/security)
- Anthropic: [skills](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/frontend-design), [claude-plugins-official](https://github.com/anthropics/claude-plugins-official/tree/c9308d8f85c0dd11919e9c9620743e5246980241/plugins/frontend-design), [claude-code](https://github.com/anthropics/claude-code)
- Vercel: [agent-skills](https://github.com/vercel-labs/agent-skills/tree/18e8440f8e9eebe072fe1617bf19af957e942a97/skills/web-design-guidelines), [web-interface-guidelines](https://github.com/vercel-labs/web-interface-guidelines/tree/434b7f91364665f2f733b310ec54809bf8f37937)
- [ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/96cb393334889490f551333ebbc0257852df712e), [uupm.cc](https://uupm.cc/)
- [impeccable](https://github.com/pbakaus/impeccable/tree/3c761b60f7ef4c27c8254692b7138b63ff9a90df); docs: [hooks](https://impeccable.style/docs/hooks), [detector](https://impeccable.style/docs/detector), [config](https://impeccable.style/docs/config), [cli](https://impeccable.style/docs/cli), [privacy](https://impeccable.style/privacy)
- [taste-skill](https://github.com/Leonxlnx/taste-skill/tree/bada7b70eb0c0f0d59ebfeac5c3022d54646b0eb), [hallmark](https://github.com/Nutlope/hallmark/tree/04977e15f3dfd6ee4b74c887dac3eb52665d6c92), [design.md](https://github.com/google-labs-code/design.md/tree/326ec860e51fce0241ce4d750df0fe880a374759)
- shadcn: [skills](https://ui.shadcn.com/docs/skills), [MCP](https://ui.shadcn.com/docs/mcp)
- [Giới hạn Figma MCP](https://developers.figma.com/docs/figma-mcp-server/rate-limits-access/), [giá Context7](https://context7.com/docs/plans-pricing)
- Phạm vi sản phẩm: [planning/12](../planning/12_PRODUCT_SCOPE.md)
