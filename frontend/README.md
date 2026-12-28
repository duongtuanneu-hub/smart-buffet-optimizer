# Frontend

React, TypeScript strict, Vite, Tailwind CSS, component theo cách của shadcn/ui trên Radix. FastAPI phục vụ bản build, nên giao diện và API chung một địa chỉ.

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
