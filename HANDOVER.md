# HANDOVER

Trạng thái tức thời khi chuyển phiên hoặc chuyển AI. Quy tắc giữ và trả việc: [AGENTS.md](AGENTS.md), mục 12. Tiến độ: [PROGRESS.md](PROGRESS.md). Quyết định: [DECISIONS.md](DECISIONS.md).

Cập nhật: 2026-12-25, Claude Code

## Đang giữ việc

Không có.

<!-- Khi nhận việc, thay dòng trên bằng: công cụ | phạm vi file | giờ bắt đầu | có đang chạy QA không -->

## Trạng thái

| Mục | Giá trị |
| :--- | :--- |
| Branch | `feature/13-interactive-prototypes` |
| PR | [#14](https://github.com/duongtuanneu-hub/smart-buffet-optimizer/pull/14), Issue #13, chờ PO |
| Commit đã kiểm thử | `04c3a6e6107a9f0d063e9df2d368ebc0f6c87c34`, PASS, lần chạy `20261225-074346` |
| Commit sau đó | Đổi hệ thống ảnh của Concept D và phép thử, nên bản hiện tại **NOT VERIFIED** |
| Chưa commit | Không có. `SBO_VISUAL_REVIEW.zip` là file riêng của PO: không commit, không xóa |

## Đã xong

- Prototype A, B, C, D, portal và QA runner.
- Bộ quy tắc chung cho nhiều AI (D-44).
- Hệ thống ảnh món (D-45): chuẩn hình ảnh, metadata, công cụ dựng, 28 prompt. Tạo ảnh bằng ComfyUI: BLOCKED với Claude Code (không có GPU, lệnh chạy model bị từ chối).

## Đang dở

Không có.

## Blocker

- Chờ PO: chọn hướng thiết kế (P-37), mức dùng ảnh (P-39) và ba điểm dùng chung ở [REVIEW](prototypes/qa/REVIEW.md), vòng 7.

## Bước tiếp theo

1. PO tạo ảnh theo `docs/design/FOOD_IMAGE_PROMPTS.md`, thử bốn món trước. Agent chạy công cụ ảnh bằng Python có Pillow, duyệt theo checklist.
2. PO chạy lại QA. Đọc báo cáo, xem ảnh, rồi chấm lại Concept D.
3. Không bắt đầu Phase 2 khi PO chưa cho phép.

## Đối chiếu khi tiếp quản

```bash
git status --short && git branch --show-current && git log --oneline -5
git fetch origin
git rev-list --left-right --count origin/feature/13-interactive-prototypes...HEAD
git diff --stat 04c3a6e6 -- prototypes ':(exclude)*.md'
git status --short prototypes
```

`0 0` nghĩa là local khớp remote. Hai lệnh cuối không in gì thì mã prototype vẫn đúng bản đã PASS. Hiện chúng có in, vì hệ thống ảnh đã đổi. Kết quả lệch với bảng trên thì tin Git và sửa lại file này.
