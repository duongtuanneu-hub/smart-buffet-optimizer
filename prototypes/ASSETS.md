# Assets

Concept A, B, C, portal và bộ QA không dùng asset bên ngoài. Concept D dùng ảnh và font có giấy phép cho phép dùng thương mại (D-43, D-45). Không dùng thư viện hay icon tải về.

| Asset | Nguồn |
| :--- | :--- |
| Hình món, đĩa, mặt cân, biểu đồ, icon | SVG tự vẽ trong `art.js`, `chart.js`, `app.js` và `index.html` của từng concept |
| Ảnh món của Concept D (`concept-d-culinary/art/`) | Ảnh chụp CC0, phạm vi công cộng hoặc CC BY; ảnh tạo bằng AI theo [chuẩn riêng](../docs/design/FOOD_ART_DIRECTION.md) khi đã duyệt. Đã cắt vuông, thu nhỏ; ảnh chụp được chỉnh sáng và màu |
| Font của Concept D (`concept-d-culinary/fonts/`) | Newsreader và Be Vietnam Pro, SIL Open Font License 1.1, không có Reserved Font Name. Lấy từ gói Fontsource 5.3.1, không sửa file. Giấy phép: `OFL-Newsreader.txt`, `OFL-BeVietnamPro.txt` |
| Font của A, B, C | Font có sẵn trên máy người xem, khai báo bằng tên và có fallback. Không phân phối file font |
| Giá và tỷ lệ ăn được | `docs/sprint/data/`, nguồn ghi ở từng món; chưa được PO duyệt (P-27) |

Font hệ thống khác nhau theo hệ điều hành, nên A, B, C trên Windows, Android hoặc Linux sẽ khác trên Mac.

## Ghi công ảnh món

Nguồn dữ liệu duy nhất là `concept-d-culinary/art/assets.json`. Công cụ `tools/food_assets.py` kiểm metadata, dựng ảnh, `catalog.js` và bảng dưới đây; không sửa tay trong bảng. Giấy phép ảnh chụp đọc tại trang gốc ngày 2026-12-24. Danh sách này cũng hiện trong giao diện.

Ảnh chỉ minh họa loại món, không phải món của nhà hàng nào, và không dùng để suy ra thành phần, chất gây dị ứng hay khẩu phần.

<!-- food_assets:begin -->
| Món | Cách tạo | Tên tác phẩm, tác giả | Giấy phép | Nguồn |
| :--- | :--- | :--- | :--- | :--- |
| Tôm sú nướng muối ớt | Ảnh chụp | Vishnu Chandra | [CC0](https://creativecommons.org/publicdomain/zero/1.0/) | [trang gốc](https://wordpress.org/photos/photo/9669f70ef5/) |
| Ghẹ hấp sả | Ảnh chụp | Jeffrey Paul | [CC0](https://creativecommons.org/publicdomain/zero/1.0/) | [trang gốc](https://wordpress.org/photos/photo/2656622dea/) |
| Cua hấp bia | Ảnh chụp | “Steamed Crab”, Gary Stevens (Gary Soup) | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) | [trang gốc](https://www.flickr.com/photos/87117631@N00/20835458410) |
| Hàu nướng mỡ hành | Ảnh chụp | Fumikas Sagisavas | [CC0](https://creativecommons.org/publicdomain/zero/1.0/) | [trang gốc](https://commons.wikimedia.org/wiki/File:Freshippo_garlic_oysters.jpg) |
| Ốc hương sốt trứng muối | Ảnh chụp | “Beijing Wangfujing.- Market of seafood and snails cooked in the Chinese style”, Pierre André Leclercq | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | [trang gốc](https://commons.wikimedia.org/wiki/File:Beijing_Wangfujing.-_Market_of_seafood_and_snails_cooked_in_the_Chinese_style.jpg) |
| Ngao hấp Thái | Ảnh chụp | “Steamed clam with lemongrass and ginger”, morning_rumtea (Nha Le Hoan) | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) | [trang gốc](https://www.flickr.com/photos/19709871@N00/3032559724) |
| Mực nướng sa tế | Ảnh chụp | “GRILLED SQUID”, whologwhy | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) | [trang gốc](https://www.flickr.com/photos/60417477@N00/4997841338) |
| Sashimi cá hồi | Ảnh chụp | Wilfredo Rodríguez (Wilfredor) | [CC0](https://creativecommons.org/publicdomain/zero/1.0/) | [trang gốc](https://commons.wikimedia.org/wiki/File:Salmon_and_tuna_sashimi_garnished_with_parsley_at_a_Japanese_restaurant,_S%C3%A3o_Paulo.jpg) |
| Sườn heo nướng mật ong | Ảnh chụp | Fumikas Sagisavas | [CC0](https://creativecommons.org/publicdomain/zero/1.0/) | [trang gốc](https://commons.wikimedia.org/wiki/File:Freshippo_honey-grilled_pork_ribs.jpg) |
| Rau muống xào tỏi | Ảnh chụp | Heru Irawan | [CC0](https://creativecommons.org/publicdomain/zero/1.0/) | [trang gốc](https://wordpress.org/photos/photo/93165ac8d1/) |
| Rau củ luộc | Ảnh chụp | “Having some boiled vegetables sith salt.”, Jadi | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) | [trang gốc](https://commons.wikimedia.org/wiki/File:Having_some_boiled_vegetables_sith_salt._%285374992293%29.jpg) |
| Ba chỉ bò nướng | Ảnh chụp | “Raw beef slices”, J. Samuel Burner | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) | [trang gốc](https://commons.wikimedia.org/wiki/File:Raw_beef_slices.jpg) |
| Ba chỉ heo quay | Ảnh chụp | Andy Li | [CC0](https://creativecommons.org/publicdomain/zero/1.0/) | [trang gốc](https://commons.wikimedia.org/wiki/File:Crispy_Pork_-_Good_Friends_2023-09-06.jpg) |
| Cánh gà chiên mắm | Ảnh chụp | Manoj Gyawali | [CC0](https://creativecommons.org/publicdomain/zero/1.0/) | [trang gốc](https://wordpress.org/photos/photo/2646a1d27f/) |
| Gà xiên nướng | Ảnh chụp | Surendra Shrestha | [CC0](https://creativecommons.org/publicdomain/zero/1.0/) | [trang gốc](https://wordpress.org/photos/photo/872679b30b/) |
| Cá ngừ áp chảo | Ảnh chụp | Benoît Prieur | [CC0](https://creativecommons.org/publicdomain/zero/1.0/) | [trang gốc](https://commons.wikimedia.org/wiki/File:Tataki_de_thon_chez_Mika_Sushi_%28Lyon%29.jpg) |
| Nấm kim châm nướng | Ảnh chụp | “Albino enokitake mushrooms”, Wendell Smith | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) | [trang gốc](https://commons.wikimedia.org/wiki/File:Albino_enokitake_mushrooms_%2810843680863%29.jpg) |
| Cải thảo nhúng lẩu | Ảnh chụp | “Starr-070730-7855-Brassica rapa-Napa cabbage-Foodland Pukalani-Maui”, Forest and Kim Starr | [CC BY 3.0 US](https://creativecommons.org/licenses/by/3.0/us/) | [trang gốc](https://commons.wikimedia.org/wiki/File:Starr-070730-7855-Brassica_rapa-Napa_cabbage-Foodland_Pukalani-Maui_%2824890474225%29.jpg) |
| Mì xào rau | Ảnh chụp | Dilip Modhavadiya | [CC0](https://creativecommons.org/publicdomain/zero/1.0/) | [trang gốc](https://wordpress.org/photos/photo/9146ac0f5e/) |
| Há cảo tôm | Ảnh chụp | LAUSP Leuwm GFEZA | [CC0](https://creativecommons.org/publicdomain/zero/1.0/) | [trang gốc](https://commons.wikimedia.org/wiki/File:HK_TKO_寶琳_Po_Lam_MCP_新都城中心_Metro_City_Plaza_mall_One_shop_海港酒家_Victoria_Harbour_Seafood_Restaurant_點心_dim_sum_white_Shrimp_dumpling_蝦餃_Har_gow_January_2024_R12S_01.jpg) |
| Bánh bao kim sa | Ảnh chụp | Eat me, I'm an azuki | Phạm vi công cộng | [trang gốc](https://commons.wikimedia.org/wiki/File:Creamy_custard_bun.jpg) |
| Bánh flan | Ảnh chụp | Swetha B Chandran | [CC0](https://creativecommons.org/publicdomain/zero/1.0/) | [trang gốc](https://wordpress.org/photos/photo/4616ac6295/) |
| Dưa hấu | Ảnh chụp | auksainis | [CC0](https://creativecommons.org/publicdomain/zero/1.0/) | [trang gốc](https://wordpress.org/photos/photo/76a2145798/) |
| Kem dừa | Ảnh chụp | Tremi Dkhar | [CC0](https://creativecommons.org/publicdomain/zero/1.0/) | [trang gốc](https://wordpress.org/photos/photo/97963297b5/) |

Chưa có ảnh, giao diện hiện đĩa trống: Nghêu nướng phô mai, Cơm rang trứng, Chạo tôm bọc mía, Cháo tôm hùm.
<!-- food_assets:end -->
