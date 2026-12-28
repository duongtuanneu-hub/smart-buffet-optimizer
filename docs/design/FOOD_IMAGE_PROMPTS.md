# Prompt tạo ảnh món

File này do `prototypes/tools/food_assets.py` sinh ra, không sửa tay. Chuẩn hình ảnh: [FOOD_ART_DIRECTION](FOOD_ART_DIRECTION.md).

## Cách làm

Làm thử bốn món trước: `tom-su`, `cua`, `kem`, `ha-cao`. Báo agent xem bốn ảnh đó rồi mới làm tiếp, vì có thể phải chỉnh prompt chung.

1. Mở **một** cuộc trò chuyện ChatGPT cho cả bộ. Dán prompt của ảnh mẫu bên dưới trước, tạo tới khi ưng ý.
2. Với mỗi món sau, đính kèm ảnh mẫu đó, rồi dán prompt của món. Mỗi prompt đã có sẵn dòng yêu cầu khớp với ảnh mẫu.
3. Tải bản gốc, không chụp màn hình. Ảnh vuông, cạnh từ 1000 px.
4. Đặt tên đúng mã món, ví dụ `ghe.png`, bỏ vào `prototypes/concept-d-culinary/art/inbox/`. Thư mục này không lên GitHub.
5. Báo AI agent. Agent nhận ảnh, đối chiếu với checklist, và chỉ đưa vào giao diện ảnh đạt.

Tạo lại nếu: đĩa bị cắt hoặc không tròn, nhiều món hơn mô tả, có nguyên liệu ngoài mô tả, sai số càng hoặc chân, có chữ, hoặc trông như nhựa.

**Ảnh mẫu của cả bộ:** `tom-su`. Còn 28 món cần ảnh.

Ảnh cuối có thể mất nhãn nguồn gốc C2PA khi đổi định dạng, nên giao diện luôn ghi rõ ảnh nào tạo bằng AI.

## `tom-su.png`: Tôm sú nướng muối ớt

REPLACE, hay xuất hiện đầu trang. Tôm đã bóc vỏ trên lá chuối; món là tôm nguyên con.

```text
Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: two whole tiger prawns grilled in the shell, heads and tails on, bright orange-red shells with light char marks, dusted with coarse chilli salt, curled side by side.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round plate, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: matte warm ivory stoneware with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation.
```

## `ghe.png`: Ghẹ hấp sả

REPLACE, hay xuất hiện đầu trang. Cả thùng ghẹ ở chợ, có vẻ là loài khác; không phải món dọn trên đĩa.

```text
Match the attached reference exactly for camera, light, background, tableware material and colour grade. Change only the food.

Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: one whole steamed blue swimming crab, wide flat shell turned orange with faint pale mottling, one long sharp spine on each side of the shell, long slender claws, paddle-shaped back legs, resting on two bruised lemongrass stalks.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round plate, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: matte warm ivory stoneware with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation.
```

## `cua.png`: Cua hấp bia

REPLACE, hay xuất hiện đầu trang. Cua trong nước sốt có rau, không phải cua hấp; ám vàng.

```text
Match the attached reference exactly for camera, light, background, tableware material and colour grade. Change only the food.

Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: half of one steamed mud crab, cut cleanly through the middle, thick smooth deep orange-red shell and one heavy rounded claw, white meat visible at the cut, plain steamed, no sauce, no side dish.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round plate, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: matte warm ivory stoneware with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation.
```

## `oc-huong.png`: Ốc hương sốt trứng muối

REPLACE, hay xuất hiện đầu trang. Ốc nước sốt nâu, vỏ tròn, không giống ốc hương.

```text
Match the attached reference exactly for camera, light, background, tableware material and colour grade. Change only the food.

Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: seven babylon sea snails, elongated pointed ivory spiral shells with regular brown spots, coated in a grainy golden salted egg yolk sauce.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round plate, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: matte warm ivory stoneware with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation.
```

## `muc.png`: Mực nướng sa tế

REPLACE, hay xuất hiện đầu trang. Không thấy sa tế; đĩa hoa và cà chua kéo mắt đi chỗ khác.

```text
Match the attached reference exactly for camera, light, background, tableware material and colour grade. Change only the food.

Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: three pieces of grilled squid scored in a fine crosshatch that has opened like dragon scales, brushed with glossy red Vietnamese sa te, a lemongrass and chilli oil, light char marks, no peanut sauce.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round plate, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: matte warm ivory stoneware with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation.
```

## `ca-hoi.png`: Sashimi cá hồi

IMPROVE, hay xuất hiện đầu trang. Đúng món, màu đẹp; nhiều hơn ba lát và có rau mùi tây ngoài mô tả.

```text
Match the attached reference exactly for camera, light, background, tableware material and colour grade. Change only the food.

Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: exactly three thick slices of raw salmon sashimi, bright orange with clean white fat lines, slightly overlapped, nothing else on the plate.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round plate, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: matte warm ivory stoneware with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation.
```

## `ngheu.png`: Nghêu nướng phô mai

MISSING. Chưa có ảnh đủ quyền và đúng nguyên liệu.

```text
Match the attached reference exactly for camera, light, background, tableware material and colour grade. Change only the food.

Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: six small white clams on the half shell covered with melted golden-brown cheese, shell rims visible, no bacon, no herbs.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round plate, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: matte warm ivory stoneware with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation.
```

## `com-rang.png`: Cơm rang trứng

MISSING. Ảnh tìm được có thịt muối hoặc hải sản ngoài mô tả.

```text
Match the attached reference exactly for camera, light, background, tableware material and colour grade. Change only the food.

Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: a low round mound of Vietnamese egg fried rice, separate golden grains with small pieces of scrambled egg and chopped spring onion, no meat, no shrimp, no peas.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round plate, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: matte warm ivory stoneware with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation.
```

## `chao-tom.png`: Chạo tôm bọc mía

MISSING. Ảnh tìm được có đậu phộng ngoài mô tả.

```text
Match the attached reference exactly for camera, light, background, tableware material and colour grade. Change only the food.

Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: two Vietnamese sugarcane shrimp sticks, pink-golden grilled shrimp paste moulded around the middle of pale peeled sugarcane batons, both cane ends exposed, no peanuts.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round plate, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: matte warm ivory stoneware with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation.
```

## `chao-tom-hum.png`: Cháo tôm hùm

MISSING. Chưa rõ lượng tôm hùm mỗi bát; ảnh không được gợi ý nhiều tôm.

```text
Match the attached reference exactly for camera, light, background, tableware material and colour grade. Use a shallow bowl instead of the plate and deep jade green glaze instead of ivory. Change only the food.

Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: smooth white rice porridge with only a few small shreds of cooked lobster meat on top, no lobster shell, no whole lobster, no garnish.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round shallow bowl, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: deep jade green glazed stoneware with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation.
```

## `hau.png`: Hàu nướng mỡ hành

REPLACE. Hàu tỏi và miến, không phải mỡ hành.

```text
Match the attached reference exactly for camera, light, background, tableware material and colour grade. Change only the food.

Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: two grilled oysters on the half shell topped with glossy chopped spring onion in oil, plump oyster flesh visible, lightly charred shell edges, no noodles, no garlic crust, no peanuts.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round plate, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: matte warm ivory stoneware with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation.
```

## `ngao.png`: Ngao hấp Thái

REPLACE. Ánh sáng gắt, nồi kim loại, lẫn nhiều vỏ rỗng.

```text
Match the attached reference exactly for camera, light, background, tableware material and colour grade. Use a shallow bowl instead of the plate. Change only the food.

Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: about ten steamed small white hard clams, all opened with flesh visible, in a little clear light broth with lime leaves and a few red chilli rings.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round shallow bowl, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: matte warm ivory stoneware with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation.
```

## `suon-heo.png`: Sườn heo nướng mật ong

REPLACE. Mờ, bám hơi nước, một khối nâu khó nhận ra.

```text
Match the attached reference exactly for camera, light, background, tableware material and colour grade. Change only the food.

Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: two honey-glazed grilled pork ribs, mahogany lacquered glaze, clean bone ends visible, light char.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round plate, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: matte warm ivory stoneware with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation.
```

## `rau-cu.png`: Rau củ luộc

REPLACE. Sai món: súp lơ và bông cải, không có cà rốt, su su.

```text
Match the attached reference exactly for camera, light, background, tableware material and colour grade. Change only the food.

Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: a small portion of boiled vegetables in tidy groups: thick carrot batons, pale green chayote wedges and white cauliflower florets, plain and just tender, no broccoli, no sauce.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round plate, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: matte warm ivory stoneware with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation.
```

## `canh-ga.png`: Cánh gà chiên mắm

REPLACE. Sốt BBQ và mè, không phải chiên mắm.

```text
Match the attached reference exactly for camera, light, background, tableware material and colour grade. Change only the food.

Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: two fried chicken wing pieces glazed in a thin amber caramelised fish sauce with bits of fried garlic, crisp skin visible, no sesame, no thick barbecue sauce.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round plate, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: matte warm ivory stoneware with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation.
```

## `nam-kim-cham.png`: Nấm kim châm nướng

REPLACE. Nấm sống, không phải nướng.

```text
Match the attached reference exactly for camera, light, background, tableware material and colour grade. Change only the food.

Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: two small loose bundles of grilled enoki mushrooms on a small open sheet of foil, softened, glistening, lightly browned tips.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round plate, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: matte warm ivory stoneware with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation.
```

## `mi-xao.png`: Mì xào rau

REPLACE. Giống mì Ý, có dĩa.

```text
Match the attached reference exactly for camera, light, background, tableware material and colour grade. Change only the food.

Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: a small loose nest of stir-fried yellow egg noodles with bright green choy sum leaves and stems, lightly glossy, no meat, no seafood.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round plate, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: matte warm ivory stoneware with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation.
```

## `kem.png`: Kem dừa

REPLACE. Có anh đào, nền quán rối.

```text
Match the attached reference exactly for camera, light, background, tableware material and colour grade. Use a shallow bowl instead of the plate and deep jade green glaze instead of ivory. Change only the food.

Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: one single scoop of white coconut ice cream in the centre, slight melt at the base, no topping, no fruit.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round shallow bowl, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: deep jade green glazed stoneware with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation.
```

## `rau-muong.png`: Rau muống xào tỏi

IMPROVE. Đúng món, cả đĩa trong khung; có cà chua ngoài mô tả.

```text
Match the attached reference exactly for camera, light, background, tableware material and colour grade. Change only the food.

Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: a small loose mound of stir-fried Vietnamese water spinach, glossy deep green hollow stems and narrow leaves, with golden sliced garlic, no tomato, no chilli.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round plate, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: matte warm ivory stoneware with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation.
```

## `ba-chi-heo.png`: Ba chỉ heo quay

IMPROVE. Đúng món; góc nghiêng, bì không rõ.

```text
Match the attached reference exactly for camera, light, background, tableware material and colour grade. Change only the food.

Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: five bite-size pieces of Vietnamese crispy roast pork belly, some lying cut side up to show the layers of white fat and pale meat, others showing the blistered golden crackling, no sauce.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round plate, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: matte warm ivory stoneware with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation.
```

## `uc-ga.png`: Gà xiên nướng

IMPROVE. Giống thịt đùi với hành lá hơn ức gà với hành tây; nền rối.

```text
Match the attached reference exactly for camera, light, background, tableware material and colour grade. Change only the food.

Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: one bamboo skewer of grilled chicken breast cubes alternating with onion petals, golden with light char, laid diagonally, the whole skewer inside the plate.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round plate, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: matte warm ivory stoneware with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation.
```

## `ca-ngu.png`: Cá ngừ áp chảo

IMPROVE. Không thấy mè rang; đĩa đá tối, cắt sát.

```text
Match the attached reference exactly for camera, light, background, tableware material and colour grade. Change only the food.

Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: three slices of seared tuna, thin pale cooked edge and deep ruby raw centre, toasted white sesame on the crust, overlapped in a gentle arc.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round plate, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: matte warm ivory stoneware with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation.
```

## `cai-thao.png`: Cải thảo nhúng lẩu

IMPROVE. Đúng nguyên liệu; ám vàng, không có đĩa.

```text
Match the attached reference exactly for camera, light, background, tableware material and colour grade. Change only the food.

Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: a small stack of fresh raw napa cabbage leaves cut into wide pieces for hotpot, crisp white ribs and pale green frilled edges.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round plate, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: matte warm ivory stoneware with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation.
```

## `ha-cao.png`: Há cảo tôm

IMPROVE. Đúng món; cận quá, bóng nhựa.

```text
Match the attached reference exactly for camera, light, background, tableware material and colour grade. Use deep jade green glaze instead of ivory. Change only the food.

Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: two har gow shrimp dumplings, thin translucent pleated wrappers with pink shrimp showing through.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round plate, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: deep jade green glazed stoneware with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation.
```

## `banh-bao.png`: Bánh bao kim sa

IMPROVE. Đúng món; đặt trên gỗ, vỏ rách.

```text
Match the attached reference exactly for camera, light, background, tableware material and colour grade. Use deep jade green glaze instead of ivory. Change only the food.

Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: one round smooth white steamed bun torn into two halves lying cut side up, molten golden salted egg custard flowing out.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round plate, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: deep jade green glazed stoneware with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation.
```

## `banh-flan.png`: Bánh flan

IMPROVE. Đẹp, nhưng có bạc hà và anh đào ngoài mô tả.

```text
Match the attached reference exactly for camera, light, background, tableware material and colour grade. Change only the food.

Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: one round creme caramel with one narrow wedge cut and pulled away to show the pale custard side, dark amber caramel top and a thin pool of caramel, no garnish.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round plate, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: matte warm ivory stoneware with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation.
```

## `ba-chi-bo.png`: Ba chỉ bò nướng

KEEP. Đúng món nướng tại bàn; đĩa xanh khác tông.

```text
Match the attached reference exactly for camera, light, background, tableware material and colour grade. Change only the food.

Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: five thin slices of raw marbled beef short plate, loosely rolled and arranged in a ring, clear bands of red meat and white fat, ready for table grilling.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round plate, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: matte warm ivory stoneware with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation.
```

## `dua-hau.png`: Dưa hấu

KEEP. Đúng món, màu đẹp; góc nghiêng, thiếu đĩa.

```text
Match the attached reference exactly for camera, light, background, tableware material and colour grade. Change only the food.

Create one square 1:1 photorealistic food photograph for a premium restaurant guide.

Dish: two triangular watermelon slices with green rind, crisp red flesh and a few black seeds, lying flat.

Camera: exactly overhead, 90 degrees, 50 mm look, everything in focus. One small round plate, perfectly circular, centred, its rim filling about 94% of the image width, fully inside the frame.
Tableware: matte warm ivory stoneware with a very thin champagne-gold edge, no pattern. The food sits in the middle, covering about half of the surface, with a calm empty border.
Surface: plain deep jade green linen, hex #123F35, visible only in the four corners.
Light: one large soft window from the upper left at 10 o'clock, about 5000 K, gentle shadow to the lower right, soft natural highlights.
Look: true-to-life colour and texture, appetising but honest, like a real cooked dish with small natural irregularities. This is one small buffet portion: keep exactly the amount described, do not add more pieces.
Do not add: any ingredient, garnish or sauce not listed above, text, logo, watermark, hands, cutlery, chopsticks, extra dishes, steam, smoke, plastic shine, heavy saturation.
```
