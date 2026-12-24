# Assets

Prototype không dùng asset bên ngoài: không ảnh, font, icon hay thư viện tải về.

| Asset | Nguồn |
| :--- | :--- |
| Hình món, đĩa, mặt cân, biểu đồ, icon | SVG tự vẽ trong `art.js`, `chart.js`, `app.js` và `index.html` của từng concept |
| Ảnh món của Concept D (`concept-d-culinary/art/`, 29 file JPEG) | Dự án tự dựng bằng chương trình C++ trong `concept-d-culinary/art-src/`: hình khối, màu và ánh sáng đều tính từ công thức. Không dùng ảnh chụp, model 3D, texture hay AI tạo ảnh. Là hình minh họa, không phải ảnh món thật của nhà hàng nào |
| Font | Font có sẵn trên máy người xem (Baskerville, Cochin, Avenir Next, Helvetica Neue, DIN…), khai báo bằng tên và có fallback. Không nhúng, không phân phối file font |
| Giá và tỷ lệ ăn được | `docs/sprint/data/`, nguồn ghi ở từng món; chưa được PO duyệt (P-27) |

Font hệ thống khác nhau theo hệ điều hành, nên giao diện trên Windows, Android hoặc Linux sẽ khác trên Mac. Khi làm sản phẩm thật cần chọn font có license nhúng web.
