/* Smart Buffet Optimizer – dữ liệu demo dùng chung cho cả ba concept.
   Nhà hàng, menu, người ăn và mọi xác nhận dị ứng đều HƯ CẤU.
   Giá/kg của 9 nguyên liệu gốc: docs/sprint/data/demo_scenarios.json; phần còn lại: food_reference.csv.
   Chưa được PO duyệt (P-27). Khối lượng mỗi phần luôn là giả định. */
(function () {
  "use strict";
  var SBO = (window.SBO = window.SBO || {});

  var GROUPS = [
    { id: "giap_xac", name: "Giáp xác" },
    { id: "nhuyen_the", name: "Nhuyễn thể" },
    { id: "ca", name: "Cá" },
    { id: "thit", name: "Thịt" },
    { id: "rau", name: "Rau và nấm" },
    { id: "tinh_bot", name: "Tinh bột" },
    { id: "dimsum", name: "Dimsum" },
    { id: "trang_mieng", name: "Tráng miệng" }
  ];
  var ALLERGENS = [
    { id: "giap_xac", name: "Giáp xác", hint: "tôm, cua, ghẹ" },
    { id: "nhuyen_the", name: "Nhuyễn thể", hint: "mực, ốc, ngao, hàu" },
    { id: "ca", name: "Cá", hint: "cá hồi, cá ngừ, nước mắm" },
    { id: "sua", name: "Sữa", hint: "bơ, phô mai, kem" },
    { id: "dau_phong", name: "Đậu phộng", hint: "lạc rang, sốt đậu phộng" }
  ];
  /* Trạng thái dị ứng của một món:
     co = có; khong_ghi_nhan = nhà hàng (hư cấu) nói không dùng, vẫn có thể nhiễm chéo;
     chua_ro = chưa hỏi; khong_biet = đã hỏi, nhà hàng không trả lời được. */
  var ALLERGEN_STATES = {
    co: "Có chứa",
    khong_ghi_nhan: "Nhà hàng nói không dùng",
    chua_ro: "Chưa xác minh",
    khong_biet: "Nhà hàng không trả lời được"
  };
  var DIETS = [
    { id: "khong_heo", name: "Không ăn thịt heo", tag: "heo" },
    { id: "khong_bo", name: "Không ăn thịt bò", tag: "bo" },
    { id: "khong_song", name: "Không ăn đồ sống", tag: "song" }
  ];
  /* Phong cách ăn (D-46). Mỗi phong cách có kết luận riêng. Thêm phong cách chỉ cần thêm một dòng ở đây.
     when: vế "nếu..." trong câu giải thích. rule: cách engine chọn món, bỏ trống là cộng thẳng giá trị.
       decay: phần lặp lại thứ k của một món nhân decay^(k-1); minVeg: gram rau tối thiểu; stars: hệ số cho món thích và món thường */
  var MODES = [
    { id: "max_value", name: "Giá trị cao nhất", en: "Max Value", when: "ưu tiên món giá trị nhất", desc: "Ưu tiên món có giá trị nguyên liệu tham chiếu cao, trong sức ăn của bạn.", rule: {} },
    { id: "balanced", name: "Cân bằng", en: "Balanced", when: "ăn cân bằng nhiều món", desc: "Nhiều món khác nhau và có rau. Lặp lại một món thì điểm giảm dần.", rule: { decay: 0.6, minVeg: 80 } },
    { id: "personalized", name: "Theo sở thích", en: "Personalized", when: "ưu tiên món bạn thích", desc: "Ưu tiên món bạn đánh dấu yêu thích, kể cả khi giá trị thấp hơn.", rule: { decay: 0.8, stars: { like: 5, normal: 3 } } }
  ];

  var HS = { label: "haisanbiendong.vn", url: "https://haisanbiendong.vn/", observed: "2026-12-23" };
  var CSV = { label: "Trung vị trong bảng giá tham chiếu", url: null, observed: "2026-12-23" };

  /* d(id, tên, nhóm, art, giá/kg, gram mua mỗi phần, tỷ lệ ăn được, nguồn, xác nhận [giáp xác, nhuyễn thể, cá, sữa, đậu phộng], tags, mô tả, thêm)
     Mã xác nhận: c = có, k = không ghi nhận, u = chưa rõ */
  var CODE = { c: "co", k: "khong_ghi_nhan", u: "chua_ro" };
  function d(id, name, group, art, price, portion, ratio, src, al, tags, desc, extra) {
    var allergens = {};
    ALLERGENS.forEach(function (a, i) { allergens[a.id] = CODE[al.charAt(i)]; });
    var o = {
      id: id, name: name, group: group, art: art,
      pricePerKg: price, portionG: portion, edibleRatio: ratio,
      priceKind: price == null ? "missing" : src ? "sourced" : "assumption",
      source: src, confidence: "Thấp", allergens: allergens, tags: tags || [], tagsKnown: true,
      desc: desc, label: { origin: "sample", status: "confirmed" }, altPricePerKg: null, altNote: null
    };
    for (var k in extra || {}) o[k] = extra[k];
    return o;
  }
  var AI = { label: { origin: "ai", status: "suggested" } };

  var DISHES = [
    d("tom-su", "Tôm sú nướng muối ớt", "giap_xac", "prawn", 598000, 38, 0.45, HS, "ckuuu", [], "Tôm sú nguyên con nướng than, xát muối ớt."),
    d("ghe", "Ghẹ hấp sả", "giap_xac", "crab_blue", 769000, 125, 0.35, HS, "ckuuu", [], "Ghẹ xanh hấp cùng sả đập dập.", { altPricePerKg: 349000, altNote: "Giá ghẹ hấp sẵn, từ một cửa hàng" }),
    d("cua", "Cua hấp bia", "giap_xac", "crab_red", 698000, 100, 0.3, HS, "ckuuu", [], "Cua thịt hấp bia, dùng với muối tiêu chanh.", { altPricePerKg: 269000, altNote: "Giá cua hấp sẵn, từ một cửa hàng" }),
    d("hau", "Hàu nướng mỡ hành", "nhuyen_the", "oyster", 89000, 100, 0.25, HS, "kcuuu", [], "Hàu sữa nướng nguyên vỏ với mỡ hành."),
    d("oc-huong", "Ốc hương sốt trứng muối", "nhuyen_the", "snail", 598000, 100, 0.45, HS, "kcuuu", [], "Ốc hương xào sốt trứng muối béo mặn."),
    d("ngao", "Ngao hấp Thái", "nhuyen_the", "clam", 269000, 150, 0.35, HS, "kcuuu", [], "Ngao hấp nước chua cay, lá chanh."),
    d("muc", "Mực nướng sa tế", "nhuyen_the", "squid", 498000, 60, 0.7, HS, "kcuuu", [], "Mực ống khía vảy rồng, nướng sa tế."),
    d("ca-hoi", "Sashimi cá hồi", "ca", "salmon", 1290000, 45, 1, HS, "kkcuu", ["song"], "Ba lát cá hồi tươi, khoảng 15 g mỗi lát."),
    d("suon-heo", "Sườn heo nướng mật ong", "thit", "ribs", 176190, 100, 0.7, { label: "vietnambiz.vn (giá 30/06/2026)", url: "https://vietnambiz.vn/", observed: "2026-12-23" }, "kkuuu", ["heo"], "Sườn non ướp mật ong, nướng chậm."),
    d("rau-muong", "Rau muống xào tỏi", "rau", "greens", 40000, 80, 1, null, "kkuuu", [], "Rau muống xào lửa lớn với tỏi."),
    d("rau-cu", "Rau củ luộc", "rau", "carrot", 40000, 80, 1, null, "kkuuu", [], "Cà rốt, su su, súp lơ luộc vừa chín."),
    d("ba-chi-bo", "Ba chỉ bò nướng", "thit", "beef", 365400, 60, 1, CSV, "uuuuu", ["bo"], "Ba chỉ bò cắt lát mỏng, nướng tại bàn."),
    d("ba-chi-heo", "Ba chỉ heo quay", "thit", "pork", 167016, 60, 1, CSV, "kkuuu", ["heo"], "Ba chỉ quay giòn bì."),
    d("canh-ga", "Cánh gà chiên mắm", "thit", "chicken", 109800, 80, 0.65, CSV, "uucuu", [], "Cánh gà chiên, rim nước mắm tỏi."),
    d("uc-ga", "Gà xiên nướng", "thit", "skewer", 99805, 60, 1, CSV, "kkuuu", [], "Ức gà xiên que với hành tây."),
    d("ngheu", "Nghêu nướng phô mai", "nhuyen_the", "clam", 83666, 120, 0.35, CSV, "kcucu", [], "Nghêu trắng phủ phô mai, nướng vàng mặt."),
    d("ca-ngu", "Cá ngừ áp chảo", "ca", "tuna", 463333, 45, 1, CSV, "uuckk", [], "Cá ngừ áp chảo tái, mè rang.", { ratioAssumed: true }),
    d("nam-kim-cham", "Nấm kim châm nướng", "rau", "mushroom", 73333, 50, 0.85, CSV, "kkuuu", [], "Nấm kim châm nướng giấy bạc."),
    d("cai-thao", "Cải thảo nhúng lẩu", "rau", "greens", 33625, 80, 0.94, CSV, "kkuuu", [], "Cải thảo tươi cho nồi lẩu."),
    d("com-rang", "Cơm rang trứng", "tinh_bot", "rice", 25000, 100, 1, null, "kkuuu", [], "Cơm rang trứng và hành lá."),
    d("mi-xao", "Mì xào rau", "tinh_bot", "noodles", 35000, 100, 1, null, "uuuuu", [], "Mì trứng xào rau cải."),
    d("ha-cao", "Há cảo tôm", "dimsum", "dimsum", 298000, 60, 1, CSV, "cuuuu", [], "Há cảo vỏ trong, nhân tôm."),
    d("banh-bao", "Bánh bao kim sa", "dimsum", "bun", null, 50, 1, null, "uuucu", [], "Bánh bao nhân trứng muối tan chảy."),
    d("banh-flan", "Bánh flan", "trang_mieng", "flan", 146574, 60, 1, CSV, "kkucu", [], "Flan trứng sữa, caramel."),
    d("dua-hau", "Dưa hấu", "trang_mieng", "melon", 22950, 120, 0.6, CSV, "kkkkk", [], "Dưa hấu cắt miếng."),
    d("kem", "Kem dừa", "trang_mieng", "icecream", 242881, 60, 1, CSV, "uuucu", [], "Kem dừa một viên."),
    /* Hai món dưới có nhãn mô phỏng do AI gợi ý, chưa ai xác nhận. "Chạo tôm" cố ý bị gợi ý sai nhóm. */
    d("chao-tom", "Chạo tôm bọc mía", "thit", "skewer", null, 60, 1, null, "cuuuu", [], "Tôm quết quanh thanh mía, nướng than.", AI),
    d("chao-tom-hum", "Cháo tôm hùm", "tinh_bot", "soup", null, 150, 1, null, "cuuuu", [], "Cháo nấu với tôm hùm; chưa rõ lượng tôm hùm trong mỗi bát.", AI)
  ];

  var STANDARD = ["tom-su", "hau", "muc", "ngheu", "suon-heo", "ba-chi-bo", "ba-chi-heo", "canh-ga", "uc-ga", "rau-muong", "rau-cu", "nam-kim-cham", "cai-thao", "com-rang", "mi-xao", "banh-flan", "dua-hau", "chao-tom"];
  var PREMIUM = DISHES.map(function (x) { return x.id; }).filter(function (id) { return id !== "ngheu"; });

  SBO.data = {
    kind: "Dữ liệu mô phỏng, nhà hàng hư cấu",
    groups: GROUPS, allergens: ALLERGENS, allergenStates: ALLERGEN_STATES, diets: DIETS, modes: MODES,
    dishes: DISHES,
    restaurants: [
      { id: "mau", name: "Nhà hàng Mẫu", desc: "Buffet hải sản và đồ nướng. Đã hỏi nhà hàng về giáp xác và nhuyễn thể ở phần lớn món (hư cấu).", askedAllergens: true },
      { id: "chua-hoi", name: "Nhà hàng Mẫu 2", desc: "Cùng thực đơn, nhưng chưa ai hỏi nhà hàng về thành phần gây dị ứng.", askedAllergens: false }
    ],
    tiers: [
      { id: "standard", name: "Standard", listed: 425000, tax: 0.08, price: 459000, dishIds: STANDARD, desc: "Đồ nướng, hải sản cơ bản, món nóng và tráng miệng." },
      { id: "premium", name: "Premium", listed: 625000, tax: 0.08, price: 675000, dishIds: PREMIUM, desc: "Thêm ghẹ, cua, ốc hương, sashimi cá hồi, dimsum và kem." }
    ],
    profiles: [
      { id: "p1", name: "Ăn vừa", desc: "450 g, ăn được mọi món", capacity: 450, allergies: [] },
      { id: "p2", name: "Dị ứng giáp xác", desc: "450 g, không ăn được tôm, cua, ghẹ", capacity: 450, allergies: ["giap_xac"] },
      { id: "p3", name: "Ăn ít", desc: "300 g, ăn được mọi món", capacity: 300, allergies: [] }
    ],
    settings: {
      step: 5, minCapacity: 150, maxCapacity: 800, curveMax: 900, groupCap: 250, maxPortions: 3,
      minPrice: 200000, maxPrice: 1200000,
      scenarios: {
        low: { name: "Thận trọng", price: 0.65, portion: 0.75, ratio: 1.25 },
        base: { name: "Cơ sở", price: 1, portion: 1, ratio: 1 },
        high: { name: "Lạc quan", price: 1.5, portion: 1.25, ratio: 0.8 }
      },
      defaultMode: "max_value"
    },
    assumptions: [
      { text: "Khối lượng mỗi phần và tối đa 3 phần mỗi món là giả định, chưa cân thực tế.", ref: "P-10" },
      { text: "Ghẹ và cua được tính theo giá hàng sống. Nếu là hàng hấp sẵn, giá trị thấp hơn nhiều.", ref: "P-27" },
      { text: "Mỗi nhóm món tối đa 250 g, để thực đơn không dồn vào một nhóm.", ref: "P-10" },
      { text: "Khoảng thận trọng đến lạc quan đổi cùng lúc giá, khối lượng phần và tỷ lệ ăn được. Đây không phải xác suất.", ref: "D-15" },
      { text: "Cách xếp mức kết luận theo số kịch bản đạt giá vé là bản nháp.", ref: "P-17" },
      { text: "Điểm hòa vốn là lượng ăn mà từ đó trở lên luôn đạt giá vé, tính riêng cho từng phong cách ăn.", ref: "P-40" },
      { text: "Sửa tên hoặc nhóm của món thì xác nhận dị ứng cũ mất hiệu lực.", ref: "P-32" },
      { text: "Món chưa có giá được nhập giá bằng tay trong prototype này.", ref: "P-34" }
    ],
    sampleMenuText: "QUẦY HẢI SẢN HẤP\nGhẹ hấp sả\nNgao hấp thái\n>> Đặt bàn hôm nay, giảm ngay 10% <<\nQUẦY NƯỚNG\nBạch tuộc nướng muối ớt\nBò cuộn nấm\nGiá vé chưa gồm thuế và đồ uống\nChè khúc bạch",
    sampleCsv: "ten_mon,nhom,gia_kg,gram_phan\nBạch tuộc nướng,nhuyen_the,320000,60\nBò cuộn nấm,thit,,70\n,rau,30000,80\nChè khúc bạch,trang_mieng,abc,120"
  };
})();
