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
| Commit sau đó | Chỉ có tài liệu, nên PASS còn giá trị. Kiểm lại bằng lệnh bên dưới |
| Chưa commit | Không có. `SBO_VISUAL_REVIEW.zip` là file riêng của PO: không commit, không xóa |

## Đã xong

- Prototype A, B, C, D, portal và QA runner.
- Bộ quy tắc chung cho nhiều AI (D-44).

## Đang dở

Không có.

## Blocker

- Chờ PO: chọn hướng thiết kế (P-37), nguồn ảnh (P-39) và ba điểm dùng chung ở [REVIEW](prototypes/qa/REVIEW.md), vòng 7.

## Bước tiếp theo

1. Khi PO yêu cầu: chấm lại màn Kết quả của Concept D bằng ảnh của lần chạy `20261225-074346`. Điểm 81 và 79 là của bản trước lượt sửa cuối.
2. Không bắt đầu Phase 2 khi PO chưa cho phép.

## Đối chiếu khi tiếp quản

```bash
git status --short && git branch --show-current && git log --oneline -5
git fetch origin
git rev-list --left-right --count origin/feature/13-interactive-prototypes...HEAD
git diff --stat 04c3a6e6 -- prototypes ':(exclude)*.md'
git status --short prototypes
```

`0 0` nghĩa là local khớp remote. Hai lệnh cuối không in gì thì mã prototype vẫn đúng bản đã PASS. Kết quả lệch với bảng trên thì tin Git và sửa lại file này.
