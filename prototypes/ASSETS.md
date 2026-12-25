# Assets

Concept A, B, C, portal và bộ QA không dùng asset bên ngoài. Concept D dùng ảnh và font bên ngoài có giấy phép cho phép dùng thương mại (D-43). Không dùng thư viện hay icon tải về.

| Asset | Nguồn |
| :--- | :--- |
| Hình món, đĩa, mặt cân, biểu đồ, icon | SVG tự vẽ trong `art.js`, `chart.js`, `app.js` và `index.html` của từng concept |
| Ảnh món của Concept D (`concept-d-culinary/art/`, 24 file JPEG) | Ảnh chụp thật từ Wikimedia Commons, Flickr và WordPress Photo Directory. Chỉ nhận CC0, phạm vi công cộng và CC BY. Đã cắt vuông, thu nhỏ, chỉnh sáng và màu. Chi tiết bên dưới |
| Font của Concept D (`concept-d-culinary/fonts/`) | Newsreader và Be Vietnam Pro, SIL Open Font License 1.1, không có Reserved Font Name. Lấy từ gói Fontsource 5.3.1, không sửa file. Giấy phép: `OFL-Newsreader.txt`, `OFL-BeVietnamPro.txt` |
| Font của A, B, C | Font có sẵn trên máy người xem, khai báo bằng tên và có fallback. Không phân phối file font |
| Giá và tỷ lệ ăn được | `docs/sprint/data/`, nguồn ghi ở từng món; chưa được PO duyệt (P-27) |

Font hệ thống khác nhau theo hệ điều hành, nên A, B, C trên Windows, Android hoặc Linux sẽ khác trên Mac.

## Ghi công ảnh món

Giấy phép đọc tại trang gốc ngày 2026-12-24. Danh sách này cũng hiện trong giao diện, mục "Nguồn ảnh món" và hộp thoại từng món. Ảnh chỉ minh họa loại món, không phải món của nhà hàng nào. **Không có ảnh, giao diện hiện đĩa trống:** Nghêu nướng phô mai, Cơm rang trứng, Chạo tôm bọc mía, Cháo tôm hùm. Ảnh tìm được hoặc không đủ quyền, hoặc có nguyên liệu không đúng món (thịt muối, đậu phộng), dễ gây hiểu nhầm cho người dị ứng hoặc ăn kiêng.

| Món | Tác giả | Giấy phép | Nguồn |
| :--- | :--- | :--- | :--- |
| Tôm sú nướng muối ớt | Vishnu Chandra | CC0 | [trang gốc](https://wordpress.org/photos/photo/9669f70ef5/) |
| Ghẹ hấp sả | Jeffrey Paul | CC0 | [trang gốc](https://wordpress.org/photos/photo/2656622dea/) |
| Cua hấp bia | Gary Stevens (Gary Soup) | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) | [trang gốc](https://www.flickr.com/photos/87117631@N00/20835458410) |
| Hàu nướng mỡ hành | Fumikas Sagisavas | CC0 | [trang gốc](https://commons.wikimedia.org/wiki/File:Freshippo_garlic_oysters.jpg) |
| Ốc hương sốt trứng muối | Pierre André Leclercq | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | [trang gốc](https://commons.wikimedia.org/wiki/File:Beijing_Wangfujing.-_Market_of_seafood_and_snails_cooked_in_the_Chinese_style.jpg) |
| Ngao hấp Thái | morning_rumtea (Nha Le Hoan) | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) | [trang gốc](https://www.flickr.com/photos/19709871@N00/3032559724) |
| Mực nướng sa tế | whologwhy | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) | [trang gốc](https://www.flickr.com/photos/60417477@N00/4997841338) |
| Sashimi cá hồi | Wilfredo Rodríguez (Wilfredor) | CC0 | [trang gốc](https://commons.wikimedia.org/wiki/File:Salmon_and_tuna_sashimi_garnished_with_parsley_at_a_Japanese_restaurant,_S%C3%A3o_Paulo.jpg) |
| Cá ngừ áp chảo | Benoît Prieur | CC0 | [trang gốc](https://commons.wikimedia.org/wiki/File:Tataki_de_thon_chez_Mika_Sushi_%28Lyon%29.jpg) |
| Sườn heo nướng mật ong | Fumikas Sagisavas | CC0 | [trang gốc](https://commons.wikimedia.org/wiki/File:Freshippo_honey-grilled_pork_ribs.jpg) |
| Ba chỉ bò nướng | J. Samuel Burner | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) | [trang gốc](https://commons.wikimedia.org/wiki/File:Raw_beef_slices.jpg) |
| Ba chỉ heo quay | Andy Li | CC0 | [trang gốc](https://commons.wikimedia.org/wiki/File:Crispy_Pork_-_Good_Friends_2023-09-06.jpg) |
| Cánh gà chiên mắm | Manoj Gyawali | CC0 | [trang gốc](https://wordpress.org/photos/photo/2646a1d27f/) |
| Gà xiên nướng | Surendra Shrestha | CC0 | [trang gốc](https://wordpress.org/photos/photo/872679b30b/) |
| Rau muống xào tỏi | Heru Irawan | CC0 | [trang gốc](https://wordpress.org/photos/photo/93165ac8d1/) |
| Rau củ luộc | Jadi | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) | [trang gốc](https://commons.wikimedia.org/wiki/File:Having_some_boiled_vegetables_sith_salt._%285374992293%29.jpg) |
| Nấm kim châm nướng | Wendell Smith | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) | [trang gốc](https://commons.wikimedia.org/wiki/File:Albino_enokitake_mushrooms_%2810843680863%29.jpg) |
| Cải thảo nhúng lẩu | Forest and Kim Starr | [CC BY 3.0 US](https://creativecommons.org/licenses/by/3.0/us/) | [trang gốc](https://commons.wikimedia.org/wiki/File:Starr-070730-7855-Brassica_rapa-Napa_cabbage-Foodland_Pukalani-Maui_%2824890474225%29.jpg) |
| Mì xào rau | Dilip Modhavadiya | CC0 | [trang gốc](https://wordpress.org/photos/photo/9146ac0f5e/) |
| Há cảo tôm | LAUSP Leuwm GFEZA | CC0 | [trang gốc](https://commons.wikimedia.org/wiki/File:HK_TKO_寶琳_Po_Lam_MCP_新都城中心_Metro_City_Plaza_mall_One_shop_海港酒家_Victoria_Harbour_Seafood_Restaurant_點心_dim_sum_white_Shrimp_dumpling_蝦餃_Har_gow_January_2024_R12S_01.jpg) |
| Bánh bao kim sa | Eat me, I'm an azuki | Phạm vi công cộng | [trang gốc](https://commons.wikimedia.org/wiki/File:Creamy_custard_bun.jpg) |
| Bánh flan | Swetha B Chandran | CC0 | [trang gốc](https://wordpress.org/photos/photo/4616ac6295/) |
| Dưa hấu | auksainis | CC0 | [trang gốc](https://wordpress.org/photos/photo/76a2145798/) |
| Kem dừa | Tremi Dkhar | CC0 | [trang gốc](https://wordpress.org/photos/photo/97963297b5/) |
