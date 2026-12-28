/* Phép thử riêng cho Concept D. Runner QA nạp file này vào trang concept-d-culinary (mở với ?mo=1) và chạy trong Chrome thật.
   Selftest chỉ đi qua ba hồ sơ mẫu; ở đây đi thêm đủ năm mức kết luận, ca không còn món nào, hộp thoại và thanh kéo.
   Mỗi hàm trả về { checks: [[đạt?, mô tả]], audit } */
(function () {
  "use strict";
  var S = SBO.store, D = SBO.data, $ = function (id) { return document.getElementById(id); };
  var price = D.tiers.map(function (t) { return t.price; });
  /* want là mức kết luận phải có; null là ca không còn món nào tính được */
  var STATES = {
    "nghiêng về đáng": { want: "lean_worth", profile: "p1", tier: "premium" },
    "nghiêng về không đáng": { want: "lean_not", profile: "p3", tier: "premium" },
    "không đáng": { want: "not_worth", profile: "p3", tier: "standard" },
    "đáng, giá vé giả định 420.000đ": { want: "worth", profile: "p1", tier: "premium", price: 420000 },
    "dị ứng giáp xác, đã hỏi": { want: "lean_not", profile: "p2", tier: "premium" },
    "chưa đủ dữ liệu": { want: "insufficient", profile: "p2", tier: "premium", restaurant: "chua-hoi" },
    "không còn món nào": { want: null, profile: "p1", tier: "premium", avoidAll: true },
    /* Cùng vé và hồ sơ với trạng thái đầu, chỉ khác phong cách ăn: kết luận phải ngược lại (D-46) */
    "cân bằng, trái chiều với giá trị cao nhất": { want: "lean_not", profile: "p1", tier: "premium", mode: "balanced" },
    "cân bằng, dị ứng giáp xác": { want: "lean_not", profile: "p2", tier: "premium", mode: "balanced" }
  };
  function wait(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }
  async function to(name) {
    var x = STATES[name]; D.tiers.forEach(function (t, i) { t.price = price[i]; }); if (x.price) SBO.by(D.tiers, x.tier).price = x.price;
    S.setProfile(x.profile, { confirmed: true }); S.set({ restaurantId: x.restaurant || "mau", tierId: x.tier, precooked: false, maxPortions: D.settings.maxPortions, mode: x.mode || "max_value" });
    S.set({ avoid: x.avoidAll ? S.dishes(x.tier).map(function (d) { return d.id; }) : [] });
    window.scrollTo({ top: 0, behavior: "instant" }); await wait(80);
  }
  function shownDishes() { return [].map.call(document.querySelectorAll('#scene [data-k]:not([data-k="-"]), #dishes [data-id]'), function (n) { return n.dataset.k || n.dataset.id; }); } /* theo mã món, để món chỉ có đĩa trống cũng bị kiểm */
  function dong(text) { return Number(text.replace(/[^\d−-]/g, "").replace("−", "-")); }
  function middle(el) { var b = el.getBoundingClientRect(); return { x: b.left + b.width / 2, y: b.top + b.height / 2 }; }
  async function state(name) {
    await to(name);
    var x = STATES[name], r = S.result(), c = [], ok = r.known && r.counts.eligible > 0;
    function is(good, what) { c.push([!!good, name + ": " + what]); }
    is(x.want === null ? !r.counts.eligible : r.verdict.code === x.want, "đúng mức kết luận, nhận được " + r.verdict.code);
    is($("verdict").textContent === (ok || !r.known ? r.verdict.label : "Không còn món nào để tính"), "tiêu đề khớp engine: " + $("verdict").textContent);
    var pick = document.querySelector('#modes input:checked');
    is(ok ? !$("modes").hidden && pick && pick.value === r.mode && $("modes").getBoundingClientRect().bottom < innerHeight : r.counts.eligible > 0 || $("modes").hidden, "thấy ngay phong cách ăn đang chọn ở màn hình đầu");
    is(!ok || D.modes.filter(function (m) { return !$("m-" + m.id).hidden; }).every(function (m) { return $("mv-" + m.id).textContent === r.modes[m.id].verdict.label; }), "mỗi phong cách ghi đúng kết luận của nó");
    is(!ok || $("verdict").getBoundingClientRect().bottom < innerHeight, "kết luận nằm trong màn hình đầu");
    is(ok === !!$("gap").textContent && ok === !!document.querySelector("#cases small"), ok ? "có số chênh lệch" : "không đưa ra con số khi chưa tính được");
    if (ok) {
      var gap = $("gap").querySelector("b"), base = document.querySelector("#cases .c-base dd"), ticket = document.querySelector(".bm-price"), n = gap && base && ticket ? [dong(gap.textContent), dong(base.firstChild.textContent), dong(ticket.textContent)] : [NaN, 0, 0];
      is(n[0] === n[1] - n[2], "số chênh lệch bằng hiệu hai số đang hiện: " + n.join(", "));
      await wait(1100); /* đợi cân dừng */
      var dot = middle(document.querySelector(".bm-base")), foot = middle(document.querySelector(".bm-foot")), side = dot.x - foot.x;
      is(Math.abs(n[0]) < 5000 || side > 0 === n[0] > 0, "điểm cơ sở nằm đúng phía của giá vé");
      is(r.verdict.level >= 3 ? side > 0 && getComputedStyle(document.querySelector(".bm-arm")).transform.split(",")[1] > 0 : getComputedStyle(document.querySelector(".bm-arm")).transform.split(",")[1] < 0, "cân nghiêng đúng phía kết luận");
      var tags = [].filter.call(document.querySelectorAll(".beam text"), function (t) { return t.getBoundingClientRect().width > 0; }).map(function (t) { return t.getBoundingClientRect(); });
      var ends = [].map.call(document.querySelectorAll(".bm-base, .bm-end"), function (n) { return n.getBoundingClientRect(); });
      is(!tags.some(function (a) { return ends.some(function (b) { return a.left < b.right - 2 && b.left < a.right - 2 && a.top < b.bottom - 3 && b.top < a.bottom - 3; }); }), "điểm trên cân không đè lên chữ");
      var sum = [].reduce.call(document.querySelectorAll("#dishes .d-v"), function (n, e) { return n + dong(e.textContent); }, 0);
      is(Math.abs(sum - dong(base.firstChild.textContent)) <= 1000 * Math.max(1, document.querySelectorAll("#dishes li").length), "tổng tiền từng món khớp giá trị món, lệch không quá phần làm tròn");
      /* Thanh cân: lấy hai đầu sau khi nghiêng, so với hai nhãn phía trên */
      var bar = document.querySelector(".bm-bar"), m = bar.getScreenCTM(), long = bar.getTotalLength(), ys = [0, long].map(function (at) { var p = bar.getPointAtLength(at); return m.b * p.x + m.d * p.y + m.f; });
      is([].every.call(document.querySelectorAll(".bm-side"), function (t, i) { return t.getBoundingClientRect().bottom <= ys[i] + 1; }), "thanh cân không cắt qua nhãn hai phía");
      is(!r.near || /giá vé/.test($("lead").querySelector("b").textContent), "kết quả dễ đổi thì nói rõ mức nào sát giá vé");
      is(!tags.some(function (a, i) { return tags.some(function (b, j) { return j > i && a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 4 && b.top < a.bottom - 4; }); }), "chữ trên cân không đè nhau");
    }
    is(document.querySelectorAll("#acts button").length > 0 && $("next").textContent, "có việc nên làm tiếp");
    is(shownDishes().every(function (id) { return r.eligible.some(function (d) { return d.id === id; }); }), "chỉ hiện ảnh món được tính");
    is(!r.input.allergies.length || (!$("h-al").hidden && $("h-al").getBoundingClientRect().bottom < innerHeight), "lời nhắc dị ứng nằm trong màn hình đầu");
    is(document.querySelector("#acts button").getBoundingClientRect().top < innerHeight * 1.5, "nút việc nên làm tiếp cách màn hình đầu không quá nửa màn hình");
    is(!/an toàn cho bạn|chắc chắn đáng/i.test($("main").innerText), "không hứa món an toàn hay vé chắc chắn đáng");
    await Promise.all([].map.call(document.images, function (i) { i.loading = "eager"; return i.decode().catch(function () {}); }));
    is((document.images.length > 0 || !ok) && [].every.call(document.images, function (i) { return i.naturalWidth > 0 && SBO.PHOTOS[(i.getAttribute("src").match(/^art\/([a-z0-9-]+)-v\d+-\d+\.webp$/) || [])[1]]; }), "mọi ảnh món tải được và có ghi nguồn");
    is(document.querySelectorAll("#scene img, #dishes img").length === shownDishes().filter(function (id) { return SBO.PHOTOS[id]; }).length, "món có ảnh thì ảnh hiện ra, không rơi về đĩa trống");
    /* Đủ nét tới 1,5 lần điểm ảnh, trừ khi đã là cỡ lớn nhất đang có */
    is([].filter.call(document.images, function (i) { return i.clientWidth > 0; }).every(function (i) { var all = i.srcset.match(/\d+(?=w)/g).map(Number), got = +(i.currentSrc.match(/-(\d+)\.webp$/) || [])[1]; return got >= i.clientWidth * Math.min(devicePixelRatio, 1.5) * 0.95 || got === Math.max.apply(null, all); }), "ảnh món đủ nét ở cỡ đang hiện");
    await document.fonts.ready; var faces = Array.from(document.fonts); /* FontFaceSet không có length, phải đổi sang mảng */
    is(faces.filter(function (f) { return f.status === "loaded"; }).length >= 4 && !faces.some(function (f) { return f.status === "error"; }), "font đi kèm tải được");
    is(!ok || $("gap").getBoundingClientRect().bottom <= $("h-beam").getBoundingClientRect().top + 1, "số chênh lệch đứng trước cán cân");
    return { checks: c, audit: SBO.audit() };
  }
  async function dialog(act) {
    await to("dị ứng giáp xác, đã hỏi");
    var c = [], b = document.querySelector('[data-act="' + act + '"]'); b.focus(); b.click(); await wait(500);
    var el = document.querySelector("dialog[open]"); c.push([!!el, "Hộp thoại " + act + " mở được"]);
    if (el) c.push([el.getBoundingClientRect().right <= innerWidth && el.scrollWidth <= el.clientWidth + 1, "Hộp thoại " + act + " vừa bề ngang"]);
    return { checks: c, audit: SBO.audit() };
  }
  function closed(act) {
    var f = document.activeElement;
    return { checks: [[!document.querySelector("dialog[open]"), "Esc đóng hộp thoại " + act], [!!f && f.dataset.act === act, "Đóng xong, focus về đúng nút " + act]], audit: SBO.audit() };
  }
  async function ready() { await to("nghiêng về đáng"); await wait(300); $("live").textContent = ""; $("cap").focus(); return S.get().capacity; }
  /* Ghi câu trả lời dị ứng: "có, hoặc chế biến chung" phải loại món; đổi phong cách ăn phải đổi cả kết luận mà giữ nguyên hồ sơ; đổi vé phải đổi giá */
  async function answers() {
    var c = [], a; await to("dị ứng giáp xác, đã hỏi");
    a = S.get().allergies[0]; var b = document.querySelector('#qs [data-act="dish"]') || document.querySelector('#dishes [data-act="dish"]'), id = b.dataset.id;
    function counted() { return S.result().eligible.some(function (d) { return d.id === id; }); }
    async function say(v) {
      var x = [].filter.call(document.querySelectorAll('[data-act="dish"]'), function (n) { return n.dataset.id === id && n.checkVisibility(); })[0];
      if (!x) { c.push([false, "Không tìm thấy nút mở lại món đã ghi " + id]); return; }
      x.focus(); x.click(); await wait(400); var s = document.querySelector('dialog[open] [name="al-' + a + '"][value="' + v + '"]'); c.push([!!s, "Ghi lại được câu trả lời đang có " + S.dish(id).allergens[a]]);
      if (s) s.click(); await wait(100); c.push([S.dish(id).allergens[a] === v, "Câu trả lời được lưu là " + v]);
      document.querySelector("dialog[open]").close(); await wait(300); c.push([document.activeElement !== document.body, "Đóng hộp thoại sau khi ghi " + v + ", focus không bị mất"]);
    }
    await say("khong_ghi_nhan"); c.push([counted(), "Nhà hàng nói không dùng: món được tính"]);
    await say("co"); c.push([!counted() && shownDishes().indexOf(id) < 0, "Có dùng hoặc chế biến chung: món bị loại và không còn hình"]);
    await say("khong_biet"); c.push([!counted(), "Không trả lời được: món vẫn bị loại"]);
    await to("nghiêng về đáng"); var v = $("verdict").textContent, g = $("gap").textContent;
    function kept() { var s = S.get(); return JSON.stringify([s.profileId, s.capacity, s.allergies, s.avoid, s.likes, s.diets, s.tierId, s.restaurantId]); }
    async function style(id) { var x = document.querySelector('[name="mode"][value="' + id + '"]'); x.click(); await wait(1200); return S.result(); }
    var before = kept(), top = S.compare().code, mark = $("be").textContent, bal = await style("balanced");
    c.push([S.get().mode === "balanced" && bal.verdict.code === "lean_not" && $("verdict").textContent === bal.verdict.label && $("verdict").textContent !== v && dong($("gap").querySelector("b").textContent) === SBO.fmt.gap(bal.price, bal.modes.balanced.value), "Đổi sang Cân bằng: kết luận và số chênh lệch là của Cân bằng"]);
    c.push([$("hero").dataset.side === "below" && getComputedStyle(document.querySelector(".bm-arm")).transform.split(",")[1] < 0, "Đổi sang Cân bằng: cán cân nghiêng về giá vé"]);
    c.push([$("be").textContent !== mark && $("be").textContent.indexOf(SBO.fmt.grams(bal.breakEven.base)) > 0 && $("eat-now").textContent.indexOf("Cân bằng: ") === 0, "Đổi sang Cân bằng: mốc trên thanh sức ăn là của Cân bằng"]);
    c.push([S.compare().mode === "balanced" && S.compare().code !== top && /Cân bằng/.test($("cmp-b").textContent), "Đổi sang Cân bằng: so hai hạng vé tính theo Cân bằng"]);
    c.push([/Giá trị cao nhất.*(bớt|thêm).*giá trị món tăng/.test($("modes-why").textContent), "Hai phong cách trái chiều thì có lý do ngay dưới chỗ chọn: " + $("modes-why").textContent]);
    var cap = S.get().capacity; S.set({ capacity: 475 }); await wait(80); c.push([S.result().passed === 2 && /^Đạt đều từ/.test($("be").textContent) && /vài mức ăn cao hơn/.test($("chg").textContent), "Đạt giá vé trước mốc đạt đều thì nói rõ, không để hai chỗ trái nhau"]); S.set({ capacity: cap }); await wait(80);
    c.push([kept() === before, "Đổi phong cách ăn không làm mất hồ sơ, sức ăn hay dị ứng"]);
    S.setProfile("p2", { confirmed: true }); await wait(80); c.push([S.get().mode === "balanced" && S.result().menu.items.every(function (x) { return x.dish.allergens.giap_xac === "khong_ghi_nhan"; }), "Đổi hồ sơ giữ phong cách ăn, và món chưa xác minh vẫn bị loại"]);
    S.set({ restaurantId: "chua-hoi", capacity: 350, avoid: ["banh-bao"] }); await wait(80); c.push([!S.result().counts.eligible && S.result().known && !S.result().modes.max_value.known && !$("modes").hidden, "Không còn món nào nhưng phong cách còn làm đổi câu trả lời thì vẫn chọn được"]);
    S.set({ restaurantId: "mau" }); S.setProfile("p1", { confirmed: true }); await style("max_value"); c.push([$("verdict").textContent === v && $("gap").textContent === g, "Quay lại Giá trị cao nhất thì kết luận trở về như cũ"]);
    var one = document.querySelector('[name="k-limit"][value="1"]'); one.scrollIntoView({ block: "center", behavior: "instant" }); await wait(80); var y = one.getBoundingClientRect().top; one.click(); await wait(80);
    c.push([S.get().maxPortions === 1 && Math.abs(one.getBoundingClientRect().top - y) < 2, "Chọn một phần mỗi món, trang không nhảy khỏi nút vừa bấm"]);
    var live = document.querySelector('[name="k-live"][value="0"]'); live.click(); await wait(80); c.push([live.checked && !/hàng sống hay hàng hấp sẵn/.test($("qs").textContent) && !S.get().precooked, "Đã biết là hàng sống: câu hỏi đó rời danh sách"]);
    /* Ảnh hỏng thành đĩa trống; ảnh AI phải được ghi rõ là AI; món thiếu ảnh có lời giải thích. Sự kiện lỗi được giả lập để không sinh lỗi console */
    var pic = document.querySelector("#dishes .plate img"); c.push([!!pic, "Có ảnh món để thử"]); if (!pic) return { checks: c, audit: SBO.audit() };
    var box = pic.closest(".plate"), dish = pic.closest("[data-id]"), key = dish.dataset.id, was = SBO.PHOTOS[key];
    pic.dispatchEvent(new Event("error")); c.push([box.classList.contains("is-empty") && !box.querySelector("img"), "Ảnh tải lỗi thì hiện đĩa trống"]);
    async function caption() { dish.click(); await wait(400); var t = document.querySelector("dialog[open] .cap").textContent; document.querySelector("dialog[open]").close(); await wait(300); return t; }
    c.push([/Chưa tải được/.test(await caption()), "Ảnh tải lỗi thì hộp thoại không ghi công ảnh"]); delete was.broken;
    SBO.PHOTOS[key] = Object.assign({}, was, { ai: true, by: "thử" }); c.push([/tạo bằng AI/.test(await caption()), "Hộp thoại ghi rõ ảnh tạo bằng AI"]);
    delete SBO.PHOTOS[key]; c.push([/Chưa có ảnh/.test(await caption()), "Hộp thoại nói rõ khi món chưa có ảnh"]); SBO.PHOTOS[key] = was;
    $("d-cmp").open = true; document.querySelector('#cmp-b [data-act="tier"]').click(); await wait(80); c.push([S.get().tierId === "standard" && dong(document.querySelector(".bm-price").textContent) === S.tier().price, "Đổi hạng vé, giá trên cân đổi theo"]);
    return { checks: c, audit: SBO.audit() };
  }
  /* Gọi sau khi runner bấm phím thật trên thanh kéo */
  async function slid(from, want) {
    await wait(400);
    var now = S.get().capacity, r = S.result();
    return { checks: [
      [now === want, "Phím mũi tên đổi sức ăn từ " + from + " sang " + want + ", nhận được " + now],
      [$("cap-out").textContent === SBO.fmt.grams(now), "Số gram đổi theo"],
      [$("verdict").textContent === r.verdict.label && $("eat-now").textContent.indexOf(r.menu.name + ": " + r.verdict.label) === 0, "Kết luận đổi theo ở cả hai chỗ"],
      [$("live").textContent === r.menu.name + ": " + r.verdict.label + ", " + SBO.fmt.signed(SBO.fmt.gap(r.price, r.ceiling.base)) + " so với giá vé", "Trình đọc màn hình được báo đúng kết luận mới: " + $("live").textContent],
      [!$("cap-back").hidden, "Có nút quay về mức của hồ sơ"]
    ], audit: SBO.audit() };
  }
  /* Hai cảnh chỉ để chụp ảnh: bữa cân bằng với mọi phần giải thích đang mở, và danh sách câu trả lời dị ứng đã ghi */
  async function wide() { await to("nghiêng về đáng"); S.set({ mode: "balanced" }); await wait(200); }
  async function recorded() { S.setProfile("p2", { confirmed: true }); await wait(200); $("noted").scrollIntoView({ block: "center", behavior: "instant" }); }
  window.SBO_D = { wide: wide, recorded: recorded, names: Object.keys(STATES), state: state, dialog: dialog, closed: closed, ready: ready, slid: slid, answers: answers };
})();
