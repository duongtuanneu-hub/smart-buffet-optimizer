# Frontend

React, TypeScript strict, Vite, Tailwind CSS, component theo cách của shadcn/ui trên Radix. FastAPI phục vụ bản build, nên giao diện và API chung một địa chỉ.

[Hợp đồng đang chạy](../docs/03_ARCHITECTURE_AND_API_PROPOSAL.md) có 14 thao tác. [Schema Menu](../backend/src/smart_buffet/modules/menu/schema.py), [xác minh thành phần](../backend/src/smart_buffet/modules/profile_qa/schema.py) và [schema Optimizer](../backend/src/smart_buffet/modules/optimizer/schema.py) giữ nguyên hợp đồng của giao diện. Khi kiểm tra refactor, xuất lại `openapi.json` từ FastAPI, chạy `npm run api:types` rồi so cả hai file với Git theo [hướng dẫn kiểm thử](../docs/TESTING.md). Luồng tác vụ trong [thiết kế đích](../docs/system-design-smart-buffet-optimizer.md) chưa có trong client.

```bash
npm ci
npm run build      # ghi vào ../backend/src/smart_buffet/web
npm run dev        # sửa giao diện, API vẫn phải chạy ở cổng 8000
```

| Thư mục trong `src` | Việc của nó |
| :--- | :--- |
| `api` | Client có kiểu, sinh từ `openapi.json`. Không sửa tay `schema.d.ts` |
| `lib` | Định dạng số, router, hồ sơ trong phiên, gọi API và bỏ câu trả lời cũ |
| `components`, `components/ui` | Cán cân, đĩa, câu hỏi, form; và nút, slider, hộp thoại |
| `screens` | Mỗi file một màn hình |

- **Không tính toán ở đây.** Giá trị, kết luận và thứ tự câu hỏi đều do API trả về.
- **Riêng tư:** hồ sơ người ăn chỉ nằm trong bộ nhớ của trang, tải lại là mất. `localStorage` chỉ giữ lựa chọn nền sáng hay tối.
- **An toàn dị ứng:** đổi dị ứng, món không ăn hoặc thực đơn thì kết quả cũ biến mất ngay, không chờ câu trả lời mới (`lib/use-request.ts`).

Thiết kế: [DESIGN.md](DESIGN.md). Test: [docs/TESTING.md](../docs/TESTING.md).
