# Đo thực địa

Mục đích: trả lời phần 5 của [báo cáo](ACCURACY_REPORT.md), là phần chưa đo được. Không tốn thêm tiền ngoài những bữa bạn vốn đã định đi ăn. Chỉ cần một cân bếp 1 g và điện thoại.

## Chuẩn bị và chạy

Từ thư mục gốc của repo, chép hai file mẫu một lần:

```bash
mkdir -p docs/accuracy/field/private
cp -n docs/accuracy/field/*.csv docs/accuracy/field/private/
```

Điền vào bản trong `private/` bằng Excel, Numbers hoặc Google Sheets, rồi lưu hoặc xuất ra CSV UTF-8, giữ nguyên tên file. Không điền vào file mẫu: file mẫu là công khai, còn Git bỏ qua thư mục `private/`.

```bash
cd backend
PYTHONPATH=src .venv/bin/python -m accuracy.field check     # tìm lỗi nhập
PYTHONPATH=src .venv/bin/python -m accuracy.field metrics   # tính số liệu
```

Lỗi được báo kèm số dòng. Còn lỗi thì chưa tính số liệu.

**Không biết thì để trống.** Ô trống nghĩa là không biết, không phải 0. Chỉ các mã, `tap` và `mon` là bắt buộc.

## Trước bữa ăn

1. Tự đoán: "vé này đáng hay không đáng với mình?". **Ghi trước khi mở app.**
2. Nhập thực đơn và hồ sơ vào app. Ghi giá phải trả, kết luận, giá trị ước tính và khoảng của nó. **Làm trước khi ăn và không sửa sau đó.** Tốt nhất là nhờ người khác làm bước này và giữ kín kết luận tới sau khi bạn chấm điểm; nếu không, ghi `da_xem_ket_luan` là `co`, vì đã biết kết luận thì điểm chấm dễ nghiêng theo.
   Ghi cả những bữa app nói không đáng mà bạn vẫn đi. Không ghi thì dữ liệu chỉ còn các vé trông có vẻ đáng.

## Bảng 1: `bua_an.csv`, mỗi bữa của một người là một dòng

| Cột | Ghi gì |
| :--- | :--- |
| `ma_bua` | `B1`, `B2`... |
| `ma_quan` | `Q1`, `Q2`... Cùng quán thì cùng mã. Không ghi tên quán vào file |
| `nguoi_an` | `N1`, `N2`... Người ăn tự chọn mã. Không ghi tên |
| `tap` | `kiem`: bữa để kiểm. `chinh`: bữa để chỉnh tham số. Chọn trước khi ăn |
| `thang` | Năm và tháng viết liền, ví dụ `202612`. Không ghi ngày |
| `gia_ve_tra` | Số tiền thực trả cho một người, gồm phí và thuế: `499000`, không dấu chấm |
| `doan_truoc` | Bạn đoán: `dang` hoặc `khong` |
| `ket_luan_app` | `dang`, `nghieng_dang`, `nghieng_khong`, `khong`, `chua_du` |
| `app_thap`, `app_uoc_tinh`, `app_cao` | Khoảng giá trị app đưa ra, bằng đồng |
| `ghi_truoc_khi_an` | `co` nếu mọi cột từ `doan_truoc` tới `app_cao` được ghi trước khi ăn |
| `da_xem_ket_luan` | `co` nếu đã biết kết luận của app trước khi chấm `dang_tien` |
| `ghi_du_mon` | `co` nếu bảng 2 có mọi món đã ăn trong bữa |
| `do_no` | 1 còn đói, 3 vừa no, 5 quá no |
| `dang_tien` | 1 rất không đáng, 5 rất đáng |
| `ghi_chu` | Một câu lý do. Không có tên người, tên quán hay sức khỏe |

## Tại quán

Xin phép quán trước khi cân. Quán không đồng ý thì chỉ ghi số phần.

Mỗi bữa chỉ cân một hoặc hai món, mỗi món ba phần khác nhau. Cân món ảnh hưởng nhiều nhất trước: tôm sú, mực, ghẹ, ba chỉ bò, cá hồi.

## Bảng 2: `mon_an.csv`, mỗi món đã ăn là một dòng

Cân ba phần của một món thì ghi **ba dòng**, mỗi lần cân một dòng. Các phần còn lại không cân thì gộp vào một dòng nữa.

| Cột | Ghi gì |
| :--- | :--- |
| `ma_bua` | Mã bữa ở bảng 1 |
| `mon` | Mã món mẫu ở dưới để so được với app. Món khác thì ghi tên trên thực đơn |
| `dang_hang` | `song`, `uop_da`, `hap_san` (quán lấy hàng hấp sẵn), `khong_ro` |
| `so_phan` | Số phần đã lấy ở dòng này |
| `so_con` | Số con hoặc số miếng ở dòng này |
| `khoi_luong_g` | Khối lượng **cả dòng** khi bưng ra, đã trừ đĩa |
| `can_luc` | `truoc_nau` hoặc `sau_nau`. App dùng khối lượng **khi mua**, nên hàng sống hoặc món tự nướng thì cân trước khi nấu |
| `bo_di_g` | Vỏ, xương, đầu. **Không** gồm thức ăn bỏ lại. Cân được và không có gì bỏ đi thì ghi `0` |
| `bo_di_can_luc` | Vỏ và xương được bóc lúc món còn sống (`truoc_nau`) hay đã chín (`sau_nau`) |
| `an_het` | `co` nếu ăn hết phần ăn được của dòng này |
| `gia_moi_kg` | Giá bán lẻ của đúng dạng hàng đó, đồng mỗi kg |

Bốn số đo đều có một cột `_cach` nói **số đó từ đâu ra**, và phải điền cùng số đo:

| Cột | Đo thật | Ước lượng |
| :--- | :--- | :--- |
| `so_phan_cach`, `so_con_cach` | `dem` | `uoc_luong` |
| `khoi_luong_cach`, `bo_di_cach` | `can` | `uoc_luong` |

Số ước lượng được giữ lại để tham khảo nhưng không vào phép tính nào.

Mã món mẫu: `tom-su`, `ghe`, `cua`, `muc`, `hau`, `oc-huong`, `ngao`, `ngheu`, `ca-hoi`, `ca-ngu`, `ba-chi-bo`, `ba-chi-heo`, `suon-heo`, `uc-ga`, `canh-ga`, `nam-kim-cham`, `cai-thao`, `rau-muong`, `rau-cu`, `com-rang`, `mi-xao`, `ha-cao`, `banh-bao`, `banh-flan`, `dua-hau`, `kem`, `chao-tom`, `chao-tom-hum`.

## Sau bữa ăn

3. Trong vòng một giờ, trước khi mở lại app: chấm `do_no`, `dang_tien` và viết một câu lý do.
4. Tra giá đúng dạng hàng đó ở ba nơi bán, theo quy tắc trong [DATA_DICTIONARY.md](DATA_DICTIONARY.md). Ghi giá ở giữa vào `gia_moi_kg`.

## Ví dụ hư cấu

**Mọi số dưới đây là bịa để minh họa, không phải dữ liệu.** Người `N1` ăn ở quán `Q1`, cân một phần tôm và ước lượng rau.

```text
bua_an.csv
B1,Q1,N1,kiem,202612,499000,dang,nghieng_dang,350000,520000,780000,co,khong,co,4,4,Tôm tươi nhưng ra món chậm

mon_an.csv
B1,tom-su,song,1,dem,4,dem,160,can,truoc_nau,70,can,sau_nau,co,450000
B1,rau-muong,,1,dem,,,80,uoc_luong,,,,,co,
```

Tôm được cân lúc sống nhưng vỏ cân lúc chín, nên dòng này dùng được cho khối lượng một phần, không dùng được cho tỷ lệ ăn được. Rau chỉ ước lượng, nên bữa này không có giá trị thật.

## Tính gì từ dữ liệu này

| Chỉ số | Cách tính | Tính được khi có |
| :--- | :--- | :--- |
| Sai số khối lượng một phần | `khoi_luong_g / so_phan` so với `portion_g` của app. Chỉ dùng dòng cân `truoc_nau` và đếm số phần | 3 lần cân cho mỗi món ở một quán. Muốn nói về nhiều quán thì cần từ 5 quán như vậy |
| Sai số tỷ lệ ăn được | `1 - bo_di_g / khoi_luong_g`. Hai lần cân phải cùng lúc (cùng sống hoặc cùng chín) và món được ăn hết. Cân lúc chín thì chỉ báo số, không so với app | 3 lần cân trước và sau, cùng dạng hàng |
| Khoảng dự báo có chứa giá trị thật không | **Giá trị thật** của một bữa là tổng `khoi_luong_g / 1000 × gia_moi_kg` của mọi món. Chỉ tính bữa có `ghi_du_mon` là `co`, mọi món đều được cân theo khối lượng khi mua (`truoc_nau`, hoặc hàng `hap_san`), có giá và ăn hết | 10 bữa |
| Kết luận của app có khớp cảm nhận không | Điểm 4 và 5 là "đáng", 1 và 2 là "không đáng". Kèm số lần app nói đáng mà người ăn chấm 1 hoặc 2 | 20 bữa **dành riêng để kiểm**, ít nhất 3 người và 5 quán |

Dưới các mức đó thì ghi NOT MEASURABLE, kèm phần còn thiếu. **Các mức này là đề xuất của AI, chờ PO duyệt.**

- Hai chỉ số cuối chỉ dùng bữa có `ghi_truoc_khi_an` là `co`.
- Bữa chấm 3 và bữa app nói `chua_du` để riêng, không tính vào 20 bữa.
- Với 20 bữa, tỷ lệ khớp dao động khoảng ±20 đến ±22 điểm phần trăm, và rộng hơn khi cùng người hay cùng quán lặp lại, nên luôn báo kèm số bữa.
- So thêm với cách đoán "lúc nào cũng đáng": app không hơn cách đó thì chưa có ích.
- Bữa `chinh` nằm ngoài 20 bữa kiểm và được báo riêng. Đã dùng một bữa để chỉnh tham số thì không dùng lại nó để chấm điểm.
- App tính giá trị của thực đơn nó gợi ý. Bạn ăn món khác thì giá trị thật có thể nằm ngoài khoảng dù giá và khối lượng của app đều đúng.
- Mỗi bữa chỉ cân một hai món thì chỉ số thứ ba chưa tính được. Muốn có nó phải có 10 bữa cân đủ mọi món.

## Riêng tư

- Dữ liệu thật chỉ nằm trong `docs/accuracy/field/private/`. Không đưa lên repo, Issue hay PR.
- Không ghi tên, liên lạc, dị ứng hay thông tin sức khỏe của người ăn. Bảng nối mã với tên người hoặc tên quán, nếu có, cũng không để trong repo.
- `check` từ chối email, số điện thoại, địa chỉ web, cột lạ và từ ngữ về dị ứng hay sức khỏe. Nó **không nhận ra tên người**, nên bạn phải tự đọc lại `ghi_chu` và `mon`.
- Không đăng ảnh có mặt người.
