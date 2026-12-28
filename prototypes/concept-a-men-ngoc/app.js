/* Men Ngọc – giao diện. Mọi con số lấy từ SBO.store và SBO.engine, concept không tự tính kết luận.
   Cách tổ chức: mỗi màn hình là một hàm trả về HTML (SCREEN) và có thể có phần chạy sau khi vẽ (AFTER).
   Sự kiện gắn một lần ở document: data-act (bấm), data-in (đang kéo/gõ), data-ch (đã chọn xong), data-form (gửi form). */
(function () {
  "use strict";
  var SBO = window.SBO, S = SBO.store, F = SBO.fmt, E = SBO.esc, D = SBO.data, EN = SBO.engine;
  var root = document.getElementById("main"), toc = document.getElementById("toc");
  var cur = "home", timers = [], raf = 0, dlg = null;
  var SCREEN = {}, AFTER = {}, ACT = {}, IN = {}, CH = {}, FORM = {}, RANGE = {};

  /* Trạng thái riêng của giao diện, mất khi tải lại trang */
  var ui = {
    heroDish: "ca-hoi",
    imp: { tab: "manual", csv: "", text: "", url: "", res: null },
    q: "", group: "all", flag: "all", pick: null,
    autoRun: false
  };

  /* ---- Tiện ích ---- */
  function $(id) { return document.getElementById(id); }
  function all(sel, el) { return Array.prototype.slice.call((el || document).querySelectorAll(sel)); }
  function later(fn, ms) { var t = setTimeout(fn, ms); timers.push(t); return t; }
  function cleanup() { timers.forEach(clearTimeout); timers = []; if (raf) cancelAnimationFrame(raf); raf = 0; }
  function say(text) { $("live").textContent = ""; setTimeout(function () { $("live").textContent = text; }, 60); }
  function phone() { return window.matchMedia("(max-width: 959px)").matches; }
  function has(list, x) { return list.indexOf(x) >= 0; }
  function groupName(id) { var g = SBO.by(D.groups, id); return g ? g.name : id; }
  function thumb(dish, cls) { return '<span class="th ' + (cls || "") + '">' + SBO.plate(dish) + "</span>"; }
  function portion(dish) { return EN.portionOf(dish, "base"); }
  function pct(v, max) { return Math.max(0, Math.min(100, (v / max) * 100)).toFixed(2) + "%"; }
  function low1(s) { return s.charAt(0).toLowerCase() + s.slice(1); }
  var KIND = { sourced: "Có nguồn", assumption: "Giả định", user: "Bạn nhập", missing: "Chưa có giá" };
  function kindTag(dish) { return '<span class="tag tag-' + dish.priceKind + '">' + KIND[dish.priceKind] + "</span>"; }
  function suggested(dish) { return dish.label.status === "suggested"; }
  /* Xếp loại món theo hồ sơ hiện tại, dùng đúng hàm của engine */
  function status(dish) { var s = S.get(); return EN.classify(dish, { avoid: s.avoid, allergies: s.allergies, diets: s.diets }); }

  /* Engine vẫn trả về kết luận khi không còn món nào tính được; lúc đó mọi giá trị là 0 nên không hiện như một con số thật */
  function usable(r) { return r.known && r.counts.eligible > 0; }
  function vLabel(r) { return r.known && !r.counts.eligible ? "Chưa có món nào tính được" : r.verdict.label; }
  function vText(r) { return r.known && !r.counts.eligible ? "Cả " + r.counts.total + " món đang nằm ngoài phép tính." : r.verdict.text; }
  function whyNone(r) { return r.known ? outGroups(r).map(function (g) { return g.list.length + " món " + g.why + "."; }) : r.reasons; }

  /* Hình nhỏ cạnh kết luận: vạch giữa là giá vé, chấm trên vạch là kịch bản đạt giá vé */
  function glyph(r) {
    var s = '<svg class="glyph" viewBox="0 0 48 48" aria-hidden="true">';
    if (!usable(r)) return s + '<circle cx="24" cy="24" r="20" fill="none" stroke="currentColor" stroke-width="2" stroke-dasharray="4 5"/><path d="M18 19c0-8 13-8 13 0 0 5-7 5-7 10" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/><circle cx="24" cy="35" r="1.9" fill="currentColor"/></svg>';
    s += '<path d="M3 24H45" stroke="currentColor" stroke-width="2"/>';
    for (var i = 0; i < 3; i++) { var up = i >= 3 - r.passed; s += '<circle cx="' + (11 + i * 13) + '" cy="' + (up ? 13 : 35) + '" r="4.6" fill="' + (up ? "currentColor" : "none") + '" stroke="currentColor" stroke-width="2"/>'; }
    return s + "</svg>";
  }

  /* ---- Thanh khoảng: vạch mảnh từ thận trọng tới lạc quan, dấu cơ sở và vạch giá vé ---- */
  function stripText(c, price) { return "Khoảng từ " + F.money(c.low) + " đến " + F.money(c.high) + ", cơ sở " + F.money(c.base) + ". Giá vé " + F.money(price) + "."; }
  function side(v, max) { var k = v / max; return k > 0.68 ? "at-right" : k < 0.3 ? "at-left" : ""; }
  function strip(c, price, max, id) {
    return '<div class="strip"' + (id ? ' id="' + id + '"' : "") + ' role="img" aria-label="' + stripText(c, price) + '">' +
      '<span class="st-line"></span><span class="st-bar" style="left:' + pct(c.low, max) + ";width:" + pct(c.high - c.low, max) + '"></span>' +
      '<span class="st-base" style="left:' + pct(c.base, max) + '"></span>' +
      '<span class="st-price ' + side(price, max) + '" style="left:' + pct(price, max) + '"><b>Giá vé ' + F.money(price) + "</b></span></div>";
  }
  function stripSet(el, c, price, max) {
    var bar = el.querySelector(".st-bar"), p = el.querySelector(".st-price");
    bar.style.left = pct(c.low, max); bar.style.width = pct(c.high - c.low, max);
    el.querySelector(".st-base").style.left = pct(c.base, max);
    p.style.left = pct(price, max); p.className = "st-price " + side(price, max);
    p.firstChild.textContent = "Giá vé " + F.money(price);
    el.setAttribute("aria-label", stripText(c, price));
  }
  function scale(list) { return Math.max.apply(null, list) * 1.06; }
  function legend(c) {
    return '<dl class="legend"><div><dt>Thận trọng</dt><dd>' + F.money(c.low) + "</dd></div><div><dt>Cơ sở</dt><dd>" + F.money(c.base) + "</dd></div><div><dt>Lạc quan</dt><dd>" + F.money(c.high) + "</dd></div></dl>";
  }

  /* ---- Thanh trượt dùng chung: nút trừ, range gốc, nút cộng, ô số ---- */
  function rangeBlock(id, label, value) {
    var c = RANGE[id];
    return '<div class="rng" id="' + id + '-wrap"><label class="rng-label" for="' + id + '">' + label + "</label>" +
      '<div class="rng-row"><button type="button" class="round" data-act="step" data-id="' + id + '" data-v="-1" aria-label="Giảm ' + c.stepText + '"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12H19"/></svg></button>' +
      '<input type="range" id="' + id + '" data-in="range" min="' + c.min + '" max="' + c.max + '" step="' + c.step + '" value="' + value + '" aria-valuetext="' + c.text(value) + '" style="--p:' + pct(value - c.min, c.max - c.min) + '">' +
      '<button type="button" class="round" data-act="step" data-id="' + id + '" data-v="1" aria-label="Tăng ' + c.stepText + '"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12H19M12 5V19"/></svg></button></div>' +
      '<p class="rng-num"><label for="' + id + '-n">Nhập số</label><input type="number" inputmode="numeric" id="' + id + '-n" data-ch="number" data-id="' + id + '" min="' + c.min + '" max="' + c.max + '" step="' + c.step + '" value="' + value + '"><span>' + c.unit + "</span></p></div>";
  }
  function setRange(id, raw, from, done) {
    var c = RANGE[id], v = Math.max(c.min, Math.min(c.max, Math.round((+raw || +$(id).value) / c.step) * c.step)), r = $(id), n = $(id + "-n");
    if (from !== "range") r.value = v;
    if (from !== "number" || done) n.value = v;
    r.setAttribute("aria-valuetext", c.text(v)); r.style.setProperty("--p", pct(v - c.min, c.max - c.min));
    c.apply(v, done);
    return v;
  }
  IN.range = function (el) { setRange(el.id, el.value, "range", false); };
  CH.number = function (el) { setRange(el.dataset.id, el.value, "number", true); };
  ACT.step = function (el) { var c = RANGE[el.dataset.id]; setRange(el.dataset.id, +$(el.dataset.id).value + c.jump * +el.dataset.v, "button", true); };

  /* ---- Vẽ màn hình ---- */
  function pager(id) {
    var p = SBO.next(-1), n = SBO.next(1);
    return '<nav class="pager" aria-label="Lật trang">' + (p ? '<a class="pg pg-prev" href="#/' + p.id + '"><span>Trang trước</span><b>' + p.name + "</b></a>" : "<span></span>") +
      (n ? '<a class="pg pg-next" href="#/' + n.id + '"><span>Trang kế</span><b>' + n.name + "</b></a>" : '<a class="pg pg-next" href="#/home"><span>Hết thực đơn</span><b>Về trang đầu</b></a>') + "</nav>";
  }
  function mast() {
    var s = S.get();
    $("mast-ctx").textContent = S.restaurant().name + ", " + S.tier().name + ", " + F.grams(s.capacity);
    var dark = s.theme === "dark", b = $("theme-btn");
    b.textContent = dark ? "Ban ngày" : "Buổi tối"; b.setAttribute("aria-label", dark ? "Chuyển sang giao diện ban ngày" : "Chuyển sang giao diện buổi tối");
  }
  function draw(id, still) {
    cleanup(); cur = id; if (toc.open) toc.close();
    root.innerHTML = '<div class="page page-' + id + (still ? "" : " turn") + '">' + SCREEN[id]() + pager(id) + "</div>";
    if (AFTER[id]) AFTER[id](still);
    mast();
  }
  /* Vẽ lại tại chỗ sau một lựa chọn: giữ chỗ cuộn, tiêu điểm bàn phím và các mục đang mở */
  function refresh() {
    var a = document.activeElement, key = null, y = window.scrollY, open = all("details[id][open]", root).map(function (d) { return d.id; });
    if (a && a !== document.body && root.contains(a)) {
      if (a.id) key = "#" + a.id;
      else if (a.dataset.act) key = '[data-act="' + a.dataset.act + '"]' + (a.dataset.id ? '[data-id="' + a.dataset.id + '"]' : "") + (a.dataset.v ? '[data-v="' + a.dataset.v + '"]' : "");
    }
    draw(cur, true);
    open.forEach(function (id) { var d = $(id); if (d) d.open = true; });
    var t = key && root.querySelector(key); if (t) t.focus({ preventScroll: true });
    window.scrollTo(0, y);
  }

  /* ---- Mục lục: lớp phủ toàn màn hình, mỗi dòng cho biết trạng thái hiện tại ---- */
  function tocValue(id) {
    var s = S.get();
    return {
      home: "Lời mở đầu", restaurant: S.restaurant().name + ", " + S.tier().name, menu: S.dishes().length + " món", profile: F.grams(s.capacity) + (S.customized() ? ", đã chỉnh" : ""),
      optimize: SBO.by(D.modes, s.mode).name, results: vLabel(S.result()), whatif: s.sim ? "Đang thử" : "Chưa thử gì", compare: "Standard và Premium"
    }[id];
  }
  ACT.toc = function () {
    var plate = S.dish("dua-hau") || S.dishes()[0];
    toc.innerHTML = '<div class="toc-in"><div class="toc-plate" aria-hidden="true">' + (plate ? SBO.plate(plate) : SBO.emptyPlate("", true)) + '</div><header class="toc-head"><h2 id="toc-title">Mục lục</h2><button type="button" class="btn btn-line" data-act="toc-close">Đóng</button></header>' +
      '<ul class="toc-list">' + SBO.SCREENS.map(function (x) { return '<li><a href="#/' + x.id + '" data-act="toc-go"' + (x.id === cur ? ' aria-current="page"' : "") + '><b>' + x.name + '</b><i aria-hidden="true"></i><span>' + E(tocValue(x.id)) + "</span></a></li>"; }).join("") + "</ul>" +
      '<footer class="toc-foot"><button type="button" class="link" data-act="reset">Xóa mọi thay đổi, bắt đầu lại</button><p class="outside">Xem màn hình này ở ' + SBO.CONCEPTS.filter(function (c) { return c.id !== "a"; }).map(function (c) { return '<a href="' + E(SBO.conceptUrl(c.id)) + '">' + c.name + "</a>"; }).join(" hoặc ") + ', hay <a href="../index.html">trang so sánh ba concept</a>.</p></footer></div>';
    toc.showModal();
  };
  ACT["toc-close"] = function () { toc.close(); };
  ACT["toc-go"] = function () { toc.close(); };
  ACT.reset = function () { S.reset(); ui.imp = { tab: "manual", csv: "", text: "", url: "", res: null }; ui.q = ""; ui.group = ui.flag = "all"; ui.pick = null; toc.close(); SBO.go("home"); SBO.toast("Đã xóa mọi thay đổi trong phiên này."); };
  ACT.theme = function () { S.set({ theme: S.get().theme === "dark" ? "light" : "dark" }); };
  ACT.skip = function (el, e) { e.preventDefault(); root.focus(); };

  /* ================= 1. Trang chủ ================= */
  /* id, desktop x y rộng (x, y theo % khung; rộng theo vw), mobile x y rộng (0 = ẩn) */
  var HERO = [
    ["cua", 80, 30, 32, 72, 40, 54], ["ca-hoi", 57, 63, 25, 27, 70, 44], ["tom-su", 50, 7, 22, 12, 10, 36], ["hau", 75, 92, 20, 95, 90, 30],
    ["dua-hau", 98, 88, 24, 0, 0, 0], ["rau-muong", 25, -3, 17, 0, 0, 0], ["oc-huong", 3, 13, 19, 0, 0, 0], ["banh-bao", 101, 51, 13, 0, 0, 0]
  ];
  function heroCard(id) {
    var d = SBO.by(D.dishes, id), p = portion(d);
    return "<b>" + E(d.name) + "</b>" + (p ? "<strong>Tham chiếu " + F.money(p.value) + "/phần, khối lượng giả định</strong>" : "<strong>Chưa có giá</strong>") + "<span>" + (p ? "Một phần khoảng " + F.grams(p.grams) + " ăn được, giá trị nguyên liệu tham chiếu " + F.money(p.value) + "." : "Chưa có giá tham chiếu.") + "</span><small>" + (d.priceKind === "missing" ? "Món thiếu giá nên không được tính." : (d.source ? "Giá nguyên liệu tham khảo từ " + E(d.source.label) : "Giá giả định") + ", khối lượng là giả định.") + "</small>";
  }
  var sampleCache = {}; /* theo phong cách ăn đang chọn */
  function samples() {
    var md = S.get().mode; if (sampleCache[md]) return sampleCache[md];
    var t = SBO.by(D.tiers, "premium"), dishes = D.dishes.filter(function (x) { return has(t.dishIds, x.id); });
    return (sampleCache[md] = D.profiles.map(function (p) { return { p: p, r: EN.evaluate({ dishes: dishes, price: t.price, capacity: p.capacity, allergies: p.allergies, mode: md }) }; }));
  }
  SCREEN.home = function () {
    var ss = samples();
    return '<section class="hero"><div class="hero-stage" data-bleed role="group" aria-label="Bàn tiệc nhìn từ trên. Chọn một đĩa để xem giá trị tham chiếu">' + HERO.map(function (h, i) {
      var d = SBO.by(D.dishes, h[0]);
      return '<button type="button" class="hp' + (h[6] ? "" : " wide-only") + '" data-act="hero" data-id="' + h[0] + '" aria-pressed="' + (h[0] === ui.heroDish) + '" aria-label="' + E(d.name) + '" style="--x:' + h[1] + "%;--y:" + h[2] + "%;--w:" + h[3] + "vw;--mx:" + h[4] + "%;--my:" + h[5] + "%;--mw:" + h[6] + "vw;--i:" + i + '">' + SBO.plate(d) + "</button>";
    }).join("") + '</div><p class="hero-card" id="hero-card" aria-live="polite">' + heroCard(ui.heroDish) + "</p>" +
      '<div class="hero-copy"><h1>Biết vé buffet có đáng với bạn, trước khi mua</h1><p>Cho biết sức ăn và món bạn không ăn. Men Ngọc xếp một bữa vừa sức từ thực đơn nhà hàng, rồi đặt giá trị nguyên liệu cạnh giá vé.</p>' +
      '<div class="acts"><a class="btn btn-ivory" href="#/restaurant">Chọn nhà hàng và vé</a><a class="link on-table" href="#/results">Xem kết quả mẫu</a></div></div></section>' +

      '<section class="meals"><div class="meals-head"><h2>Ba bữa ăn, một thực đơn</h2><p>Đây là những đĩa được xếp cho ba người cùng cầm vé Premium ' + F.money(ss[0].r.price) + " ở Nhà hàng Mẫu, theo cách ăn “" + EN.modeOf(ss[0].r.mode).name + "”. Đĩa chồng lên nhau là món lấy nhiều phần.</p></div>" + ss.map(function (x) {
        var r = x.r, m = r.menu, ok = usable(r);
        return '<article class="meal"><ul class="meal-plates" aria-label="Món trong bữa ' + E(x.p.name) + '">' + m.items.map(function (y) { return '<li style="--s:' + Math.sqrt(y.grams / 135).toFixed(2) + '">' + stack(y.dish, y.portions) + '<span class="vh">' + E(y.dish.name) + ", " + y.portions + " phần</span></li>"; }).join("") + '</ul><div class="meal-copy"><h3>' + E(x.p.name) + "</h3><p>" + E(x.p.desc) + '.</p><p class="meal-v">' + vLabel(r) + "</p><p>" +
          (ok ? m.items.length + " món, " + m.portions + " phần. Giá trị nguyên liệu tham chiếu khoảng " + F.money(r.ceiling.low) + " đến " + F.money(r.ceiling.high) + ", cơ sở " + F.money(r.ceiling.base) + "." : E(whyNone(r)[0])) + '</p><button type="button" class="link" data-act="try-profile" data-id="' + x.p.id + '" aria-label="Mở bữa ' + E(x.p.name) + '">Mở bữa này</button></div></article>';
      }).join("") + "</section>" + readPlate();
  };
  /* Đọc thử một đĩa: ví dụ thật cho thấy vì sao câu trả lời là một khoảng */
  function readPlate() {
    var d = SBO.by(D.dishes, "ghe"), b = portion(d), lo = EN.portionOf(d, "low"), hi = EN.portionOf(d, "high"), alt = EN.portionOf(d, "base", true);
    return '<section class="read"><div class="read-plate" aria-hidden="true">' + SBO.plate(d) + '</div><div class="read-copy"><h2>Đọc thử một đĩa ' + low1(E(d.name)) + "</h2><p class=\"lead\">Mua " + F.grams(d.portionG) + " ghẹ sống, ăn được khoảng " + F.grams(b.grams) + ". Phần nguyên liệu ấy đáng chừng " + F.money(b.value) + '.</p><dl class="facts"><div><dt>Phần nhỏ, giá chợ thấp</dt><dd>' + F.money(lo.value) + "</dd></div><div><dt>Phần lớn, giá chợ cao</dt><dd>" + F.money(hi.value) + "</dd></div><div><dt>Nếu là ghẹ hấp sẵn</dt><dd>" + F.money(alt.value) + '</dd></div></dl><p>Một đĩa đã dao động như thế, nên cả bữa cũng được trả lời bằng một khoảng. Đĩa nào nhà hàng chưa nói rõ về dị ứng sẽ được để riêng, kèm câu để bạn hỏi. Bữa ăn dừng ở sức ăn thường ngày của bạn.</p><p class="small">Giá nguyên liệu tham khảo từ ' + E(d.source.label) + ', khối lượng là giả định.</p><p class="acts"><a class="link" href="#/menu">Đọc cả thực đơn</a></p></div></section>';
  }
  ACT.hero = function (el) {
    ui.heroDish = el.dataset.id;
    all(".hp", root).forEach(function (b) { b.setAttribute("aria-pressed", String(b === el)); });
    $("hero-card").innerHTML = heroCard(ui.heroDish);
  };
  ACT["try-profile"] = function (el) { S.set({ restaurantId: "mau", tierId: "premium" }); S.setProfile(el.dataset.id); SBO.go("results"); };

  /* ================= 2. Nhà hàng và vé ================= */
  function diffMenus() {
    var a = S.dishes("standard"), b = S.dishes("premium"), ia = a.map(function (x) { return x.id; }), ib = b.map(function (x) { return x.id; });
    return { onlyStd: a.filter(function (x) { return !has(ib, x.id); }), onlyPre: b.filter(function (x) { return !has(ia, x.id); }), both: a.filter(function (x) { return has(ib, x.id); }) };
  }
  function tierChoice(t, plates) {
    var s = S.get(), on = s.tierId === t.id, n = S.dishes(t.id).length;
    return '<label class="tier tier-' + t.id + (on ? " on" : "") + '"><input type="radio" name="tier" id="tier-' + t.id + '" data-ch="tier" value="' + t.id + '"' + (on ? " checked" : "") + '><span class="tier-plates" aria-hidden="true">' + plates.map(function (d) { return thumb(d); }).join("") + "</span>" +
      '<span class="tier-name">' + t.name + '</span><span class="tier-price">' + F.money(t.price) + '</span><span class="tier-note">Giá thực trả. Niêm yết ' + F.money(t.listed) + ", cộng " + Math.round(t.tax * 100) + "% thuế.</span><span class=\"tier-desc\">" + E(t.desc) + " " + n + ' món.</span><span class="tier-pick">' + (on ? "Đang chọn" : "Chọn " + t.name) + "</span></label>";
  }
  SCREEN.restaurant = function () {
    var s = S.get(), df = diffMenus(), std = S.dishes("standard");
    function firsts(list, ids) { var r = ids.map(function (id) { return SBO.by(list, id); }).filter(Boolean); return r.length ? r : list.slice(0, 3); }
    return '<header class="spread-head"><h1>Bạn định ăn ở đâu, vé nào?</h1><p>Chọn một nhà hàng mẫu, hoặc đưa thực đơn của bạn vào ở cuối trang.</p></header>' +
      '<section class="rest"><fieldset class="rest-list"><legend>Nhà hàng</legend>' + D.restaurants.map(function (r) {
        var on = r.id === s.restaurantId;
        return '<label class="rest-item' + (on ? " on" : "") + '"><input type="radio" name="rest" id="rest-' + r.id + '" data-ch="rest" value="' + r.id + '"' + (on ? " checked" : "") + '><span class="dot" aria-hidden="true"></span><span><b>' + E(r.name) + "</b><small>" + E(r.desc) + "</small></span></label>";
      }).join("") + "</fieldset>" +
      '<fieldset class="tiers"><legend>Hạng vé</legend>' + tierChoice(D.tiers[0], firsts(std, ["tom-su", "suon-heo", "rau-muong"])) + tierChoice(D.tiers[1], firsts(df.onlyPre, ["cua", "ca-hoi", "ha-cao", "oc-huong"])) + "</fieldset></section>" +

      '<section class="only"><div class="only-head"><h2>Premium thêm ' + df.onlyPre.length + " món, vé đắt hơn " + F.money(D.tiers[1].price - D.tiers[0].price) + "</h2><p>Hai hạng dùng chung " + df.both.length + " món.</p></div>" +
      '<ul class="only-pre">' + df.onlyPre.map(function (d) { return "<li>" + thumb(d) + "<span>" + E(d.name) + "</span></li>"; }).join("") + "</ul>" +
      (df.onlyStd.length ? '<div class="only-std"><h3>Chỉ có ở Standard</h3><ul>' + df.onlyStd.map(function (d) { return "<li>" + thumb(d) + "<span>" + E(d.name) + "</span></li>"; }).join("") + "</ul></div>" : "") +
      '<p class="acts"><a class="btn" href="#/menu">Đọc thực đơn ' + S.tier().name + '</a><a class="link" href="#/compare">So kỹ hai hạng vé</a></p></section>' +

      '<section class="imp" id="imp"><div class="imp-head"><h2>Đưa thực đơn của bạn vào</h2><p>Món mới sẽ nằm trong hạng ' + S.tier().name + " của " + E(S.restaurant().name) + ". Bạn luôn xem trước rồi mới thêm.</p></div>" +
      '<div class="imp-main"><fieldset class="tabs"><legend class="vh">Cách nhập</legend>' + [["manual", "Nhập tay"], ["csv", "Tệp CSV"], ["text", "Dán văn bản"], ["url", "Địa chỉ web"]].map(function (t) {
        return '<label><input type="radio" name="imp" id="imp-t-' + t[0] + '" data-ch="imp-tab" value="' + t[0] + '"' + (ui.imp.tab === t[0] ? " checked" : "") + "><span>" + t[1] + "</span></label>";
      }).join("") + '</fieldset><div id="imp-body">' + impBody() + '</div><div id="imp-prev" aria-live="polite">' + impPreview() + "</div></div></section>";
  };
  CH.rest = function (el) { S.set({ restaurantId: el.value, sim: null }); ui.pick = null; refresh(); };
  CH.tier = function (el) { S.set({ tierId: el.value, sim: null }); ui.pick = null; refresh(); };

  function field(id, label, attrs, hint) {
    return '<div class="fld"><label for="' + id + '">' + label + '</label><input id="' + id + '" ' + attrs + ' aria-describedby="' + id + '-h ' + id + '-e">' + '<p class="hint" id="' + id + '-h">' + (hint || "") + '</p><p class="err" id="' + id + '-e" hidden></p></div>';
  }
  function groupSelect(id, value, auto) {
    return '<div class="fld"><label for="' + id + '">Nhóm món</label><select id="' + id + '">' + (auto ? '<option value="">Gợi ý giúp tôi (mô phỏng, theo từ khóa)</option>' : "") + D.groups.map(function (g) { return '<option value="' + g.id + '"' + (g.id === value ? " selected" : "") + ">" + g.name + "</option>"; }).join("") + '</select><p class="hint">' + (auto ? "Nhãn gợi ý cần bạn xác nhận thì món mới được tính." : "Đổi nhóm thì xác nhận dị ứng cũ mất hiệu lực.") + "</p></div>";
  }
  function impBody() {
    var m = ui.imp;
    if (m.tab === "manual") return '<form data-form="manual" class="form" novalidate>' + field("m-name", "Tên món", 'type="text" maxlength="80" autocomplete="off"') + groupSelect("m-group", "", true) + field("m-price", "Giá nguyên liệu, đồng/kg", 'type="text" inputmode="numeric" autocomplete="off"', "Để trống nếu chưa biết") + field("m-gram", "Khối lượng một phần, gram", 'type="text" inputmode="numeric" autocomplete="off"', "Để trống thì dùng 60 g, là giả định") + '<button type="submit" class="btn">Xem trước món này</button></form>';
    if (m.tab === "csv") return '<form data-form="csv" class="form form-wide" novalidate><div class="fld"><label for="i-csv">Nội dung CSV</label><textarea id="i-csv" data-in="imp-text" data-id="csv" rows="7" spellcheck="false" aria-describedby="i-csv-h">' + E(m.csv) + '</textarea><p class="hint" id="i-csv-h">Dòng đầu: ten_mon,nhom,gia_kg,gram_phan. Nhóm dùng mã: ' + D.groups.map(function (g) { return g.id; }).join(", ") + '.</p></div><div class="acts"><button type="submit" class="btn">Kiểm tra từng dòng</button><button type="button" class="link" data-act="imp-sample" data-id="csv">Điền CSV mẫu (có dòng lỗi)</button></div></form>';
    if (m.tab === "text") return '<form data-form="text" class="form form-wide" novalidate><div class="fld"><label for="i-text">Văn bản thực đơn, mỗi món một dòng</label><textarea id="i-text" data-in="imp-text" data-id="text" rows="8" aria-describedby="i-text-h">' + E(m.text) + '</textarea><p class="hint" id="i-text-h">Tiêu đề quầy và dòng quảng cáo sẽ được bỏ qua.</p></div><div class="acts"><button type="submit" class="btn">Tách thành món</button><button type="button" class="link" data-act="imp-sample" data-id="text">Điền văn bản mẫu</button></div></form>';
    return '<form data-form="url" class="form form-wide" novalidate>' + field("i-url", "Địa chỉ trang thực đơn", 'type="text" inputmode="url" data-in="imp-text" data-id="url" autocomplete="off" value="' + E(m.url) + '"', "Mô phỏng: không có yêu cầu mạng nào được gửi. Dù bạn nhập địa chỉ nào, prototype cũng đọc cùng một văn bản mẫu.") + '<div class="acts"><button type="submit" class="btn">Đọc trang (mô phỏng)</button><button type="button" class="link" data-act="imp-sample" data-id="url">Điền địa chỉ mẫu</button></div></form>';
  }
  function impChosen() { return ui.imp.res ? ui.imp.res.rows.filter(function (r) { return r.on; }) : []; }
  function impPreview() {
    var r = ui.imp.res; if (!r) return "";
    var n = impChosen().length, h = '<div class="prev"><h3>Xem trước</h3>';
    if (r.rows.length) h += '<ul class="prev-list">' + r.rows.map(function (x, i) {
      var d = x.dish;
      return '<li><label><input type="checkbox" data-ch="imp-row" id="imp-r-' + i + '" value="' + i + '"' + (x.on ? " checked" : "") + ">" + thumb(d) + "<span><b>" + E(d.name) + "</b><small>" + groupName(d.group) + (suggested(d) ? ", nhãn gợi ý mô phỏng, chưa xác nhận" + (d.label.matched ? "" : " (không khớp từ khóa nào)") : "") + ". " + (d.pricePerKg ? F.money(d.pricePerKg) + "/kg" : "Chưa có giá") + ", " + F.grams(d.portionG) + " mỗi phần" + (x.guess ? " (giả định)" : "") + ".</small></span></label></li>";
    }).join("") + "</ul>"; else h += "<p>Không có dòng nào thành món.</p>";
    if (r.errors.length) h += '<div class="prev-err"><h4>' + r.errors.length + " dòng có lỗi, chưa được nhận</h4><ul>" + r.errors.map(function (x) { return "<li>Dòng " + x.line + ": " + E(x.text) + "</li>"; }).join("") + "</ul></div>";
    if (r.skipped.length) h += '<details id="imp-skip"><summary>Bỏ qua ' + r.skipped.length + " dòng không phải món</summary><ul>" + r.skipped.map(function (x) { return "<li>Dòng " + x.line + ", “" + E(x.text) + "”: " + E(low1(x.reason)) + "</li>"; }).join("") + "</ul></details>";
    return h + '<div class="acts"><button type="button" class="btn" data-act="imp-add" id="imp-add"' + (n ? "" : " disabled") + ">Thêm " + n + " món vào " + S.tier().name + '</button><button type="button" class="link" data-act="imp-clear">Bỏ bản xem trước</button></div></div>';
  }
  /* guess(r): dòng này không ghi khối lượng, nên 60 g là số giả định của prototype */
  function impShow(res, guess) { ui.imp.res = { rows: res.rows.map(function (r) { return { line: r.line, dish: r.dish, on: true, guess: guess(r) }; }), errors: res.errors, skipped: res.skipped }; $("imp-prev").innerHTML = impPreview(); }
  CH["imp-tab"] = function (el) { ui.imp.tab = el.value; ui.imp.res = null; $("imp-body").innerHTML = impBody(); $("imp-prev").innerHTML = ""; };
  IN["imp-text"] = function (el) { ui.imp[el.dataset.id] = el.value; };
  ACT["imp-sample"] = function (el) { var k = el.dataset.id; ui.imp[k] = k === "csv" ? D.sampleCsv : k === "text" ? D.sampleMenuText : "https://nha-hang-mau.example/thuc-don"; $("imp-body").innerHTML = impBody(); $("i-" + k).focus(); };
  CH["imp-row"] = function (el) { ui.imp.res.rows[+el.value].on = el.checked; var n = impChosen().length, b = $("imp-add"); b.disabled = !n; b.textContent = "Thêm " + n + " món vào " + S.tier().name; };
  ACT["imp-clear"] = function () { ui.imp.res = null; $("imp-prev").innerHTML = ""; var t = $("imp-t-" + ui.imp.tab); if (t) t.focus(); };
  ACT["imp-add"] = function () {
    var rows = impChosen(), sug = rows.filter(function (r) { return suggested(r.dish); }).length; if (!rows.length) return;
    rows.forEach(function (r) { S.addDish(r.dish); });
    ui.imp.res = null; ui.imp.csv = ui.imp.text = ui.imp.url = ""; refresh();
    var t = $("imp-t-" + ui.imp.tab); if (t) t.focus({ preventScroll: true });
    SBO.toast("Đã thêm " + rows.length + " món vào " + S.tier().name + "." + (sug ? " " + sug + " nhãn gợi ý đang chờ bạn xác nhận." : ""), { action: "Xem thực đơn", onAction: function () { ui.q = ""; ui.group = "all"; ui.flag = sug ? "label" : "all"; ui.pick = rows[0].dish.id; SBO.go("menu"); } });
  };

  /* Đọc và kiểm tra ô số: rỗng = null, sai = NaN. Dấu chấm, phẩy, cách chỉ được nhận khi ngăn nhóm nghìn; "37,5" là sai */
  function readNum(id, max) { var raw = $(id).value.trim(), v = /^\d{1,3}([.,\s]\d{3})+$/.test(raw) ? raw.replace(/[.,\s]/g, "") : raw; return v === "" ? null : /^\d+$/.test(v) && +v > 0 && +v <= max ? +v : NaN; }
  function fieldError(id, text) { var e = $(id + "-e"), i = $(id); e.hidden = !text; e.textContent = text || ""; if (text) i.setAttribute("aria-invalid", "true"); else i.removeAttribute("aria-invalid"); return !!text; }
  function readDishForm(p) {
    var name = $(p + "-name").value.trim(), price = readNum(p + "-price", 1e7), gram = readNum(p + "-gram", 2000), bad = [];
    if (fieldError(p + "-name", name.length < 2 ? "Nhập tên món, ít nhất 2 ký tự." : "")) bad.push(p + "-name");
    if (fieldError(p + "-price", price !== price ? "Giá là số nguyên dương, tối đa 10.000.000 đồng/kg." : "")) bad.push(p + "-price");
    if (fieldError(p + "-gram", gram !== gram ? "Khối lượng là số nguyên từ 1 đến 2.000 gram." : "")) bad.push(p + "-gram");
    if (bad.length) { $(bad[0]).focus(); return null; }
    return { name: name, group: $(p + "-group").value, pricePerKg: price, portionG: gram };
  }
  FORM.manual = function () { var v = readDishForm("m"); if (v) impShow({ rows: [{ line: 1, dish: EN.newDish(v) }], errors: [], skipped: [] }, function () { return !v.portionG; }); };
  FORM.csv = function () { var lines = $("i-csv").value.split(/\r?\n/); impShow(EN.parseCsv($("i-csv").value), function (r) { return !String((lines[r.line - 1] || "").split(",")[3] || "").trim(); }); };
  FORM.text = function () { impShow(EN.parseText($("i-text").value), function () { return true; }); };
  FORM.url = function () {
    var ok = /^https?:\/\/[^\s/]+\.[^\s]+$/i.test($("i-url").value.trim());
    if (fieldError("i-url", ok ? "" : "Địa chỉ cần bắt đầu bằng http:// hoặc https://")) { $("i-url").focus(); return; }
    impShow(EN.parseText(D.sampleMenuText), function () { return true; });
  };

  /* ================= 3. Thực đơn ================= */
  function unverified(d) {
    var a = S.get().allergies, ids = a.length ? a : D.allergens.map(function (x) { return x.id; });
    return ids.some(function (id) { return d.allergens[id] === "chua_ro" || d.allergens[id] === "khong_biet"; });
  }
  var FLAGS = {
    all: { name: "Tất cả", test: function () { return true; } },
    unverified: { name: "Dị ứng chưa xác minh", test: unverified },
    missing: { name: "Thiếu dữ liệu", test: function (d) { return d.pricePerKg == null || !d.portionG; } },
    label: { name: "Nhãn chờ xác nhận", test: suggested }
  };
  function menuList() {
    var q = EN.plain(ui.q.trim());
    return S.dishes().filter(function (d) { return (ui.group === "all" || d.group === ui.group) && FLAGS[ui.flag].test(d) && (!q || EN.plain(d.name + " " + groupName(d.group)).indexOf(q) >= 0); });
  }
  function rowNote(d) {
    var c = status(d);
    if (c.code === "allergen" || c.code === "unverified" || c.code === "avoid" || c.code === "diet" || c.code === "diet_unknown") return c.reason;
    if (suggested(d)) return "Nhãn gợi ý (mô phỏng), chưa xác nhận";
    return KIND[d.priceKind] + (d.priceKind === "missing" ? "" : ", " + low1(d.desc));
  }
  function menuRows() {
    var list = menuList();
    if (!S.dishes().length) return '<div class="empty"><div class="empty-plate">' + SBO.emptyPlate("", true) + '</div><h2>Thực đơn đang trống</h2><p>Thêm món đầu tiên, hoặc dán cả thực đơn ở trang Nhà hàng và vé.</p><p class="acts"><button type="button" class="btn" data-act="dish-new">Thêm món</button><a class="link" href="#/restaurant">Dán thực đơn</a></p></div>';
    if (!list.length) return '<div class="empty"><div class="empty-plate">' + SBO.emptyPlate("", true) + "</div><h2>Không có món nào khớp</h2><p>" + (ui.q ? "Không tìm thấy “" + E(ui.q) + "” với bộ lọc đang chọn." : "Bộ lọc đang chọn không có món nào.") + '</p><p class="acts"><button type="button" class="btn" data-act="menu-clear">Bỏ tìm kiếm và bộ lọc</button></p></div>';
    return D.groups.map(function (g) {
      var items = list.filter(function (d) { return d.group === g.id; }); if (!items.length) return "";
      return '<section class="chap"><h2>' + g.name + "</h2><ul>" + items.map(function (d) {
        var p = portion(d);
        return '<li><button type="button" class="row" data-act="dish" data-id="' + E(d.id) + '" aria-pressed="' + (d.id === ui.pick) + '">' + thumb(d) + '<span class="row-main"><span class="row-line"><b>' + E(d.name) + '</b><i aria-hidden="true"></i><span class="row-price">' + (p ? F.money(p.value) : "Chưa có giá") + '</span></span><small class="' + (status(d).cls === "A" ? "" : "flagged") + '">' + E(rowNote(d)) + "</small></span></button></li>";
      }).join("") + "</ul></section>";
    }).join("");
  }
  function feature() {
    var d = S.dish(ui.pick); if (!d) return '<div class="feat-plate">' + SBO.emptyPlate("", true) + "</div>";
    var p = portion(d), c = status(d);
    return '<div class="feat-plate" aria-hidden="true">' + SBO.plate(d) + '</div><div class="feat-copy"><h2>' + E(d.name) + "</h2><p>" + E(d.desc) + "</p>" +
      '<p class="feat-val">' + (p ? "<b>" + F.money(p.value) + "</b> giá trị nguyên liệu tham chiếu cho một phần, khoảng " + F.grams(p.grams) + " ăn được" : "<b>Chưa có giá</b> nên món này chưa được tính") + " " + kindTag(d) + "</p>" +
      (c.cls !== "A" ? '<p class="feat-flag">' + E(c.reason) + "</p>" : "") +
      '<p class="acts"><button type="button" class="btn" data-act="dish-open" data-id="' + E(d.id) + '">Nguồn giá và dị ứng</button><button type="button" class="link" data-act="dish-edit" data-id="' + E(d.id) + '">Sửa</button><button type="button" class="link" data-act="dish-del" data-id="' + E(d.id) + '">Xóa khỏi thực đơn</button></p></div>';
  }
  function menuCount() { var n = menuList().length, t = S.dishes().length; return (n === t ? t + " món" : n + " trên " + t + " món") + (ui.flag === "unverified" && !S.get().allergies.length ? ". Bạn chưa khai dị ứng nên bộ lọc xét mọi nhóm dị ứng." : ""); }
  SCREEN.menu = function () {
    var ds = S.dishes(); if (!ds.some(function (d) { return d.id === ui.pick; })) ui.pick = (SBO.by(ds, "ca-hoi") || ds[0] || {}).id || null;
    return '<header class="spread-head"><h1>Thực đơn ' + S.tier().name + "</h1><p>" + E(S.restaurant().name) + ". Số bên phải là giá trị nguyên liệu tham chiếu của một phần, không phải giá bán.</p></header>" +
      '<div class="menu"><aside class="feat" id="feat" aria-label="Món đang xem">' + feature() + "</aside>" +
      '<div class="card"><div class="find"><div class="find-q"><label for="q">Tìm món</label><input type="search" id="q" data-in="q" value="' + E(ui.q) + '" placeholder="Gõ không dấu cũng được" autocomplete="off"></div>' +
      '<div class="find-g"><label for="grp">Chương</label><select id="grp" data-ch="grp"><option value="all">Mọi nhóm</option>' + D.groups.map(function (g) { return '<option value="' + g.id + '"' + (g.id === ui.group ? " selected" : "") + ">" + g.name + "</option>"; }).join("") + "</select></div>" +
      '<fieldset class="tabs find-f"><legend class="vh">Lọc theo tình trạng dữ liệu</legend>' + Object.keys(FLAGS).map(function (k) { return '<label><input type="radio" name="flag" id="fl-' + k + '" data-ch="flag" value="' + k + '"' + (k === ui.flag ? " checked" : "") + "><span>" + FLAGS[k].name + "</span></label>"; }).join("") + "</fieldset>" +
      '<p class="find-n"><span id="menu-n" role="status">' + menuCount() + '</span><button type="button" class="link" data-act="dish-new">Thêm món</button></p></div>' +
      '<div id="menu-rows">' + menuRows() + "</div>" + (ds.length ? '<p class="menu-end"><button type="button" class="link" data-act="menu-wipe">Bỏ hết món, tự viết thực đơn</button></p>' : "") + "</div></div>";
  };
  function menuPaint() { $("menu-rows").innerHTML = menuRows(); $("menu-n").textContent = menuCount(); }
  IN.q = function (el) { ui.q = el.value; menuPaint(); };
  CH.grp = function (el) { ui.group = el.value; menuPaint(); };
  CH.flag = function (el) { ui.flag = el.value; menuPaint(); };
  ACT["menu-clear"] = function () { ui.q = ""; ui.group = ui.flag = "all"; refresh(); $("q").focus(); };
  ACT["menu-wipe"] = function () {
    var undo = S.dishes().map(function (d) { return S.removeDish(d.id); }); refresh(); $("main").focus({ preventScroll: true }); window.scrollTo(0, 0);
    SBO.toast("Đã bỏ " + undo.length + " món khỏi " + S.tier().name + ".", { action: "Hoàn tác", onAction: function () { undo.reverse().forEach(function (f) { f(); }); if (cur !== "optimize") refresh(); } });
  };
  ACT.dish = function (el) {
    var id = el.dataset.id, ph = phone();
    if (id !== ui.pick) {
      ui.pick = id; all(".row", root).forEach(function (b) { b.setAttribute("aria-pressed", String(b === el)); });
      var f = $("feat"); f.innerHTML = feature(); f.classList.remove("swap"); void f.offsetWidth; f.classList.add("swap");
    }
    if (ph) openDish(id); else say("Đang xem " + S.dish(id).name);
  };
  function focusRow(id) { var b = root.querySelector('.row[data-id="' + id + '"], .tbl-b[data-id="' + id + '"]') || (!phone() && $("q")); if (b && !document.querySelector("dialog[open]")) b.focus({ preventScroll: true }); }

  /* Chi tiết món: nguồn giá, giả định và dị ứng từng chất */
  function dishState(d) { var c = status(d); return c.cls === "A" ? (S.get().allergies.length ? "Nhà hàng nói không dùng chất bạn khai. Vẫn có thể nhiễm chéo, hãy hỏi lại khi đặt bàn." : "Đang được đưa vào phép tính.") : "Đang bị loại khỏi phép tính. " + c.reason + "."; }
  function openDish(id) {
    var d = S.dish(id); if (!d) return; var p = portion(d);
    var src = d.source ? (d.source.url ? '<a href="' + E(d.source.url) + '" target="_blank" rel="noopener noreferrer">' + E(d.source.label) + "</a>" : E(d.source.label)) + ", xem ngày " + E(d.source.observed.split("-").reverse().join("/")) : d.priceKind === "user" ? "Bạn nhập trong phiên này" : d.priceKind === "missing" ? "Chưa có" : "Giả định, chưa có nguồn";
    dlg = SBO.dialog({
      title: d.name, className: "dish-dlg", onClose: function () { focusRow(id); },
      body: '<div class="dd-plate" aria-hidden="true">' + SBO.plate(d) + '</div><div class="dd-main"><p class="lead">' + E(d.desc) + "</p>" +
        (suggested(d) ? '<div class="note"><p><b>Nhãn gợi ý (mô phỏng):</b> nhóm ' + groupName(d.group) + ". Gợi ý có thể sai. Món chỉ được tính sau khi bạn xác nhận hoặc sửa.</p><p class=\"acts\"><button type=\"button\" class=\"btn\" data-act=\"label-ok\" data-id=\"" + E(d.id) + '">Nhãn này đúng</button><button type="button" class="link" data-act="dish-edit" data-id="' + E(d.id) + '">Sửa nhóm</button></p></div>' : "") +
        '<dl class="facts"><div><dt>Giá nguyên liệu</dt><dd>' + (d.pricePerKg ? F.money(d.pricePerKg) + "/kg " : "") + kindTag(d) + "</dd></div><div><dt>Nguồn giá</dt><dd>" + src + "</dd></div><div><dt>Độ tin cậy</dt><dd>" + E(d.confidence) + "</dd></div>" +
        "<div><dt>Khối lượng một phần</dt><dd>" + (d.portionG ? F.grams(d.portionG) + " khi mua, ăn được khoảng " + Math.round(d.edibleRatio * 100) + "%" : "Chưa có") + ' <span class="tag">Giả định</span></dd></div>' +
        "<div><dt>Giá trị tham chiếu</dt><dd>" + (p ? F.money(p.value) + " mỗi phần" : "Chưa tính được") + "</dd></div>" + (d.altPricePerKg ? "<div><dt>Nếu là hàng sẵn</dt><dd>" + E(d.altNote) + ": " + F.money(d.altPricePerKg) + "/kg</dd></div>" : "") + "</dl>" +
        '<h3>Nhà hàng trả lời gì về dị ứng</h3><p class="small">Đổi câu trả lời để thử. Mọi trạng thái ở đây là giả lập, và không trạng thái nào có nghĩa là bạn chắc chắn ăn được.</p><div class="als">' +
        D.allergens.map(function (a) { return '<div class="al al-' + d.allergens[a.id] + '"><label for="al-' + a.id + '">' + a.name + "<small>" + a.hint + '</small></label><select id="al-' + a.id + '" data-ch="allergen" data-id="' + E(d.id) + '" data-v="' + a.id + '">' + Object.keys(D.allergenStates).map(function (k) { return '<option value="' + k + '"' + (k === d.allergens[a.id] ? " selected" : "") + ">" + D.allergenStates[k] + "</option>"; }).join("") + "</select></div>"; }).join("") +
        '</div><p class="dd-state" id="dd-state" role="status">' + E(dishState(d)) + "</p>" +
        '<p class="acts"><button type="button" class="btn btn-line" data-act="dish-edit" data-id="' + E(d.id) + '">Sửa món</button>' + (has(S.dishes(), d) ? '<button type="button" class="link" data-act="dish-del" data-id="' + E(d.id) + '">Xóa khỏi thực đơn</button>' : "") + "</p></div>"
    });
  }
  function shut() { if (dlg) { dlg.close(); dlg = null; } }
  ACT["dish-open"] = function (el) { openDish(el.dataset.id); };
  CH.allergen = function (el) {
    S.setAllergen(el.dataset.id, el.dataset.v, el.value); el.closest(".al").className = "al al-" + el.value;
    $("dd-state").textContent = dishState(S.dish(el.dataset.id)); refresh();
  };
  ACT["label-ok"] = function (el) { var id = el.dataset.id; S.confirmLabel(id); shut(); refresh(); var d = S.dish(id); SBO.toast("Đã xác nhận nhãn của " + d.name + "." + (d.pricePerKg ? "" : " Món vẫn thiếu giá nên chưa được tính."), { key: "label:" + id }); };
  ACT["dish-del"] = function (el) {
    var id = el.dataset.id, d = S.dish(id), undo = S.removeDish(id); shut(); ui.pick = null; refresh(); focusRow(id);
    SBO.toast("Đã xóa " + d.name + " khỏi " + S.tier().name + ".", { action: "Hoàn tác", onAction: function () { undo(); ui.pick = id; if (cur !== "optimize") refresh(); if (cur === "menu") focusRow(id); } });
  };
  function dishForm(d) {
    shut();
    dlg = SBO.dialog({
      title: d ? "Sửa " + d.name : "Thêm món vào " + S.tier().name, className: "form-dlg", onClose: function () { if (d) focusRow(d.id); },
      body: '<form data-form="dish" class="form" novalidate' + (d ? ' data-id="' + E(d.id) + '"' : "") + ">" + field("f-name", "Tên món", 'type="text" maxlength="80" autocomplete="off" value="' + E(d ? d.name : "") + '"', d ? "Đổi tên thì xác nhận dị ứng cũ mất hiệu lực." : "") + groupSelect("f-group", d ? d.group : "", !d) +
        field("f-price", "Giá nguyên liệu, đồng/kg", 'type="text" inputmode="numeric" autocomplete="off" value="' + (d && d.pricePerKg ? d.pricePerKg : "") + '"', "Để trống nếu chưa biết") + field("f-gram", "Khối lượng một phần, gram", 'type="text" inputmode="numeric" autocomplete="off" value="' + (d ? d.portionG : "") + '"', d ? "Từ 1 đến 2.000 g" : "Để trống thì dùng 60 g, là giả định") +
        field("f-ratio", "Phần ăn được, %", 'type="text" inputmode="numeric" autocomplete="off" value="' + (d ? Math.round(d.edibleRatio * 100) : "") + '"', "Trừ vỏ, xương. Để trống thì tính 100%") + '<p class="acts"><button type="submit" class="btn">' + (d ? "Lưu thay đổi" : "Thêm món") + '</button><button type="button" class="link" data-close>Hủy</button></p></form>',
      onOpen: function () { $("f-name").focus(); }
    });
  }
  ACT["dish-new"] = function () { dishForm(null); };
  ACT["dish-edit"] = function (el) { dishForm(S.dish(el.dataset.id)); };
  FORM.dish = function (form) {
    var v = readDishForm("f"), ratio = readNum("f-ratio", 100), badRatio = fieldError("f-ratio", ratio !== ratio ? "Phần ăn được là số nguyên từ 1 đến 100%." : "");
    if (!v) return; if (badRatio) { $("f-ratio").focus(); return; }
    v.edibleRatio = ratio ? ratio / 100 : 1;
    var id = form.dataset.id;
    if (id) {
      if (!v.portionG) { fieldError("f-gram", "Nhập khối lượng một phần, từ 1 đến 2.000 gram."); $("f-gram").focus(); return; }
      var cleared = S.updateDish(id, v); shut(); ui.pick = id; refresh();
      SBO.toast("Đã lưu " + v.name + "." + (cleared ? " Xác nhận dị ứng cũ đã bị xóa, cần hỏi lại nhà hàng." : ""));
    } else {
      var d = S.addDish(EN.newDish(v)); shut(); ui.pick = d.id; ui.q = ""; ui.group = ui.flag = "all"; refresh();
      var row = root.querySelector('.row[data-id="' + d.id + '"]'); if (row) row.scrollIntoView({ block: "center" });
      SBO.toast("Đã thêm " + d.name + "." + (suggested(d) ? " Nhãn gợi ý cần bạn xác nhận." : ""));
    }
  };

  /* ================= 4. Hồ sơ ================= */
  RANGE.cap = { min: D.settings.minCapacity, max: D.settings.maxCapacity, step: 5, jump: 10, unit: "gram", stepText: "10 gram", text: function (v) { return v + " gram"; }, apply: function (v, done) { S.set({ capacity: v }); $("cap-big").textContent = F.num(v); mast(); if (done) profPaint(); } };
  var WHY = { avoid: "bạn chọn không ăn", allergen: "có chất bạn khai dị ứng", diet: "trái chế độ ăn", diet_unknown: "chưa rõ thành phần", label: "nhãn gợi ý chưa xác nhận", price: "chưa có giá hoặc khối lượng", unverified: "chưa xác minh dị ứng" };
  function outGroups(r) {
    return Object.keys(WHY).map(function (k) { return { code: k, why: WHY[k], list: r.excluded.filter(function (x) { return x.code === k; }) }; }).filter(function (g) { return g.list.length; });
  }
  function checks(name, list, key) {
    return '<div class="checks">' + list.map(function (x) { return '<label><input type="checkbox" id="' + name + "-" + x.id + '" data-ch="toggle" data-id="' + key + '" value="' + x.id + '"' + (has(S.get()[key], x.id) ? " checked" : "") + "><span>" + x.name + (x.hint ? "<small>" + x.hint + "</small>" : "") + "</span></label>"; }).join("") + "</div>";
  }
  function modeChoices(name, val, ch) {
    return '<div class="modes">' + D.modes.map(function (m) { return '<label><input type="radio" name="' + name + '" id="' + name + "-" + m.id + '" data-ch="' + ch + '" value="' + m.id + '"' + (m.id === val ? " checked" : "") + '><span class="dot" aria-hidden="true"></span><span><b>' + m.name + "</b><small>" + m.desc + "</small></span></label>"; }).join("") + "</div>";
  }
  /* Danh sách món với hai lựa chọn Thích và Không ăn; dùng ở Hồ sơ và Thử thay đổi */
  function tasteList(act, likes, avoid) {
    return '<ul class="taste">' + S.dishes().map(function (d) {
      var l = has(likes, d.id), a = has(avoid, d.id), id = E(d.id);
      return "<li>" + thumb(d) + "<span>" + E(d.name) + '</span><button type="button" class="tog" data-act="' + act + '" data-id="' + id + '" data-v="likes" aria-pressed="' + l + '" aria-label="Thích ' + E(d.name) + '">Thích</button><button type="button" class="tog tog-no" data-act="' + act + '" data-id="' + id + '" data-v="avoid" aria-pressed="' + a + '" aria-label="Không ăn ' + E(d.name) + '">Không ăn</button></li>';
    }).join("") + "</ul>";
  }
  function profSum() {
    var r = S.result(), g = outGroups(r);
    return "<p><b>" + r.counts.eligible + "</b> món dùng được, <b>" + r.excluded.length + "</b> món bị loại</p>" + (r.counts.eligible ? "" : '<p class="none">Chưa có món nào tính được với lựa chọn này.</p>') + (g.length ? '<ul class="out">' + g.map(function (x) { return "<li>" + x.list.length + " món " + x.why + "</li>"; }).join("") + "</ul>" : "");
  }
  SCREEN.profile = function () {
    var s = S.get();
    return '<div class="prof"><section class="prof-cap"><h1>Bạn thường ăn được bao nhiêu?</h1><p class="cap-num"><b id="cap-big">' + F.num(s.capacity) + '</b> gram phần ăn được</p>' + rangeBlock("cap", "Sức ăn của bạn trong một bữa", s.capacity) +
      '<p class="small">Nghĩ tới một bữa no thoải mái như ngày thường. Các mức mẫu là giả định, chưa đo thực tế.</p>' +
      '<div class="seats" role="group" aria-label="Hồ sơ mẫu">' + D.profiles.map(function (p) { return '<button type="button" class="seat" data-act="seat" data-id="' + p.id + '" aria-pressed="' + (p.id === s.profileId && !S.customized()) + '"><b>' + E(p.name) + "</b><small>" + E(p.desc) + "</small></button>"; }).join("") + "</div></section>" +
      '<aside class="prof-side"><div class="prof-sum"><div id="prof-sum" role="status">' + profSum() + '</div><button type="button" class="btn" data-act="run">Xếp bữa cho tôi</button></div></aside>' +
      '<section class="prof-al"><h2>Dị ứng</h2>' + checks("alg", D.allergens, "allergies") + '<div class="note"><p>Món chưa xác minh với nhà hàng sẽ bị loại. Prototype không lưu thông tin này. Món nhà hàng nói không dùng vẫn có thể nhiễm chéo, nên hãy luôn hỏi lại trước khi ăn.</p></div><h2>Chế độ ăn</h2>' + checks("diet", D.diets, "diets") + "</section>" +
      '<section class="prof-mode"><h2>Bạn định ăn theo cách nào</h2>' + modeChoices("mode", s.mode, "mode") + "</section>" +
      '<section class="prof-taste"><h2>Món thích, món không ăn</h2><p>Theo thực đơn ' + S.tier().name + ". Món thích chỉ ảnh hưởng khi chọn cách ăn Theo sở thích.</p>" + (S.dishes().length ? tasteList("taste", s.likes, s.avoid) : '<p>Thực đơn đang trống. <a href="#/menu">Thêm món trước</a>.</p>') + "</section></div>";
  };
  function profPaint() { $("prof-sum").innerHTML = profSum(); all(".seat", root).forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.id === S.get().profileId && !S.customized())); }); }
  CH.toggle = function (el) { S.toggle(el.dataset.id, el.value); profPaint(); };
  CH.mode = function (el) { S.set({ mode: el.value }); profPaint(); };
  ACT.seat = function (el) { S.setProfile(el.dataset.id); refresh(); };
  ACT.taste = function (el) { S.toggle(el.dataset.v, el.dataset.id); tastePaint(S.get().likes, S.get().avoid); profPaint(); };
  function tastePaint(likes, avoid) { all(".taste .tog", root).forEach(function (b) { b.setAttribute("aria-pressed", String(has(b.dataset.v === "likes" ? likes : avoid, b.dataset.id))); }); }
  ACT.run = function () { ui.autoRun = true; SBO.go("optimize"); };

  /* ================= 5. Tính toán ================= */
  function optSteps() {
    var r = S.result(), g = outGroups(r), m = r.menu;
    return [
      "Đọc " + r.counts.total + " món trong thực đơn " + S.tier().name + ".",
      r.excluded.length ? "Để riêng " + r.excluded.length + " món: " + g.map(function (x) { return x.list.length + " món " + x.why; }).join(", ") + "." : "Không có món nào phải để riêng.",
      r.counts.eligible === 0 ? "Không còn món nào để xét ba kịch bản." : "Xét ba kịch bản thận trọng, cơ sở và lạc quan với " + r.counts.eligible + " món còn lại.",
      m.items.length ? "Xếp " + m.portions + " phần của " + m.items.length + " món vào " + F.grams(r.capacity) + ", theo cách " + low1(SBO.by(D.modes, r.mode).name) + "." : "Không có món nào xếp được vào bữa này."
    ];
  }
  SCREEN.optimize = function () {
    var ds = S.dishes().slice(0, 28);
    return '<section class="opt"><div class="opt-table" id="opt-table" aria-hidden="true">' + ds.map(function (d, i) {
      var inner = i >= 17, n = inner ? Math.min(11, ds.length - 17) : Math.min(17, ds.length), k = inner ? i - 17 : i, a = (k / n) * Math.PI * 2 - 1.57, rad = inner ? 28.5 : 43;
      return '<span class="op" data-id="' + E(d.id) + '" data-x="' + (50 + Math.cos(a) * rad).toFixed(1) + '" data-y="' + (50 + Math.sin(a) * rad).toFixed(1) + '" style="left:' + (50 + Math.cos(a) * rad).toFixed(1) + "%;top:" + (50 + Math.sin(a) * rad).toFixed(1) + '%">' + SBO.plate(d) + "</span>";
    }).join("") + '</div><div class="opt-copy"><h1>Đang xếp bữa của bạn</h1><ol class="steps" id="steps">' + optSteps().map(function (t) { return "<li>" + E(t) + "</li>"; }).join("") + '</ol><p class="acts" id="opt-acts"><button type="button" class="btn btn-ivory" data-act="opt-skip">Xem kết quả ngay</button><a class="link on-table" href="#/profile">Quay lại chỉnh hồ sơ</a></p><p class="small">Mô phỏng trên trình duyệt, không có AI chạy. Phép tính xong ngay khi mở trang, các bước chỉ kể lại.</p></div></section>';
  };
  function optSet() {
    var r = S.result(), out = r.excluded.map(function (x) { return x.dish.id; }), pick = r.menu.items.map(function (x) { return x.dish.id; });
    return { out: out, pick: pick };
  }
  function optStage(step) {
    var o = optSet(), li = all("#steps li");
    li.forEach(function (x, i) { x.classList.toggle("on", i < step); });
    all("#opt-table .op").forEach(function (el) {
      var id = el.dataset.id, k = o.pick.indexOf(id);
      if (step >= 2 && has(o.out, id)) el.classList.add("away");
      if (step >= 4) {
        if (k < 0) el.classList.add("away");
        else { var a = (k - 1) / Math.max(1, Math.min(8, o.pick.length - 1)) * Math.PI * 2, far = k === 0 ? 0 : k > 8 ? 33 : 19; el.classList.add("pick"); el.style.setProperty("--dx", (50 + Math.cos(a) * far - el.dataset.x).toFixed(1) + "cqw"); el.style.setProperty("--dy", (50 + Math.sin(a) * far - el.dataset.y).toFixed(1) + "cqw"); }
      }
    });
  }
  function optDone() {
    optStage(4); root.querySelector(".opt h1").textContent = "Bữa của bạn đã xếp xong";
    var skip = root.querySelector('[data-act="opt-skip"]');
    if (skip) { var held = document.activeElement === skip; skip.outerHTML = '<a class="btn btn-ivory" href="#/results" id="opt-go">Xem kết quả</a>'; if (held) $("opt-go").focus({ preventScroll: true }); }
    say("Đã xếp xong. Có thể xem kết quả.");
  }
  AFTER.optimize = function () {
    var auto = ui.autoRun; ui.autoRun = false;
    if (SBO.reducedMotion()) { optDone(); return; }
    [1, 2, 3, 4].forEach(function (n) { later(function () { optStage(n); }, 150 + (n - 1) * 620); });
    later(optDone, 2700);
    /* Chỉ tự lật trang khi đến từ nút "Xếp bữa cho tôi", để nút Quay lại của trình duyệt không bị kẹt */
    if (auto) later(function () { if (cur === "optimize") SBO.go("results"); }, 3900);
  };
  ACT["opt-skip"] = function () { cleanup(); SBO.go("results"); };

  /* ================= 6. Kết quả ================= */
  /* Một món trên bàn: số đĩa chồng đúng bằng số phần */
  function stack(dish, n) {
    var s = ""; for (var i = n - 1; i > 0; i--) s += '<span class="under" style="--k:' + i + '">' + SBO.emptyPlate() + "</span>";
    return '<span class="stack">' + s + '<span class="top">' + SBO.plate(dish) + "</span></span>";
  }
  function tableItems(items) {
    var max = Math.max.apply(null, items.map(function (x) { return x.grams; }).concat(1));
    return '<ul class="tbl">' + items.map(function (x) { return '<li style="--s:' + Math.sqrt(x.grams / max).toFixed(2) + '"><button type="button" class="tbl-b" data-act="res-dish" data-id="' + E(x.dish.id) + '">' + stack(x.dish, x.portions) + "<b>" + E(x.dish.name) + "</b><small>" + x.portions + " phần, " + F.grams(x.grams) + "</small></button></li>"; }).join("") + "</ul>";
  }
  ACT["res-dish"] = function (el) { openDish(el.dataset.id); };
  function qList(qs, tierId) {
    return '<ol class="qs">' + qs.map(function (q) { return "<li><b>" + E(q.text) + "</b><p>" + E(q.why) + '</p><small>Mức ảnh hưởng: ' + low1(q.priority) + "</small></li>"; }).join("") + '</ol><p class="acts"><button type="button" class="btn btn-line" data-act="copy-q" data-id="' + (tierId || S.get().tierId) + '">Sao chép các câu hỏi</button></p>';
  }
  ACT["copy-q"] = function (el) {
    var t = el.dataset.id, text = "Câu hỏi cho " + S.restaurant().name + ", hạng " + S.tier(t).name + "\n" + S.questions(t).map(function (q) { return "- " + q.text; }).join("\n");
    function manual() {
      SBO.dialog({ title: "Chép câu hỏi", body: '<div class="fld"><label for="copy-t">Trình duyệt chặn sao chép tự động. Nội dung đã được chọn, nhấn Cmd+C hoặc Ctrl+C.</label><textarea id="copy-t" rows="9" readonly>' + E(text) + "</textarea></div>", onOpen: function () { var t = $("copy-t"); t.focus(); t.select(); } });
    }
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(function () { SBO.toast("Đã sao chép các câu hỏi.", { key: "copy" }); }, manual); else manual();
  };
  ACT.verify = function (el) { if (el.dataset.id) S.set({ tierId: el.dataset.id, sim: null }); ui.q = ""; ui.group = "all"; ui.flag = S.result().unverified.length || S.result().unanswered.length ? "unverified" : S.result().missing.length ? "missing" : "all"; SBO.go("menu"); };
  function outList(r) {
    if (!r.excluded.length) return "<p>Không có món nào bị loại.</p>";
    return outGroups(r).map(function (g) { return "<h3>" + g.list.length + " món " + g.why + "</h3><ul>" + g.list.map(function (x) { return "<li><b>" + E(x.dish.name) + "</b>. " + E(x.reason) + ".</li>"; }).join("") + "</ul>"; }).join("");
  }
  function sources(r) {
    var by = {}; r.eligible.forEach(function (d) { var k = d.source ? d.source.label : d.priceKind === "user" ? "Bạn nhập" : "Giả định, chưa có nguồn"; by[k] = (by[k] || 0) + 1; });
    return "<ul>" + Object.keys(by).map(function (k) { return "<li>" + E(k) + ": " + by[k] + " món</li>"; }).join("") + "</ul>";
  }
  function assume() { return "<ul>" + D.assumptions.map(function (a) { return "<li>" + E(a.text) + " <small>(" + a.ref + ")</small></li>"; }).join("") + "</ul>"; }
  function advice(r) { return r.verdict.level <= 2 ? '<p class="advice">Bạn có thể cân nhắc hạng vé khác hoặc không mua. Đừng ăn quá sức chỉ để bù giá vé. <a href="#/compare">So hai hạng vé</a></p>' : ""; }

  /* Chọn phong cách ăn. Có cả ở trang chưa đủ dữ liệu, vì phong cách kia có thể đã kết luận được */
  function styleField(r) {
    return '<fieldset class="bill-modes"><legend>Bạn định ăn theo cách nào?</legend>' + D.modes.map(function (x) {
        var y = r.modes[x.id], on = x.id === r.mode;
        return '<label class="' + (on ? "on" : "") + '"><input type="radio" name="rmode" id="rmode-' + x.id + '" data-ch="rmode" value="' + x.id + '"' + (on ? " checked" : "") + '><span class="dot" aria-hidden="true"></span><span><b>' + x.name + "</b><small>" + y.verdict.label + (y.known ? ". " + F.money(y.value) + ", " + (y.diff >= 0 ? "cao hơn" : "thấp hơn") + " giá vé " + F.money(Math.abs(F.gap(r.price, y.value))) : "") + "</small></span></label>";
      }).join("") + '<p class="small">Mỗi cách ăn có kết luận riêng. Đổi cách ăn thì mọi con số trong trang đổi theo.</p></fieldset>';
  }
  function resultsUnknown(r) {
    var wait = r.unverified.concat(r.unanswered, r.missing);
    return '<section class="verdict"><div class="verdict-main">' + glyph(r) + "<h1>" + (r.known ? "Chưa có món nào tính được" : "Chưa đủ dữ liệu để kết luận") + "</h1><p class=\"lead\">" + E(vText(r)) + " Vì vậy trang này không đưa ra con số nào.</p></div>" +
      '<div class="verdict-side"><h2>Còn thiếu gì</h2><ul class="plain">' + whyNone(r).map(function (x) { return "<li>" + E(x) + "</li>"; }).join("") + '</ul><p class="acts">' + (wait.length ? '<button type="button" class="btn" data-act="verify">Mở thực đơn để xác minh</button><a class="link" href="#/profile">Chỉnh hồ sơ</a>' : '<a class="btn" href="#/profile">Chỉnh hồ sơ</a><a class="link" href="#/menu">Mở thực đơn</a>') + "</p></div></section>" + (r.choosable ? '<section class="bill">' + styleField(r) + "</section>" : "") +
      '<section class="table table-wait"><h2>' + (wait.length ? wait.length + " đĩa đang chờ câu trả lời" : "Bàn chưa có món nào") + "</h2>" +
      (wait.length ? '<ul class="wait">' + wait.slice(0, 12).map(function (d) { return '<li><button type="button" class="tbl-b" data-act="res-dish" data-id="' + E(d.id) + '">' + SBO.plate(d) + "<b>" + E(d.name) + "</b></button></li>"; }).join("") + "</ul>" + (wait.length > 12 ? "<p>và " + (wait.length - 12) + " món khác.</p>" : "") : '<div class="empty-plate">' + SBO.emptyPlate("", true) + "</div>") + "</section>" +
      '<section class="after after-q"><div><h2>Hỏi nhà hàng những câu này trước</h2></div><div>' + qList(S.questions()) + "</div></section>" + fine(r);
  }
  function fine(r) {
    return '<section class="fine"><h2>Nguồn và giả định</h2><div><details id="d-out"><summary>' + r.excluded.length + " món không được tính và lý do</summary>" + outList(r) + '</details><details id="d-src"><summary>Giá của ' + r.eligible.length + " món dùng được đến từ đâu</summary>" + sources(r) + '</details><details id="d-as"><summary>' + D.assumptions.length + " giả định đang dùng</summary>" + assume() + '</details><p class="small">Nhãn dùng trong trang: <span class="tag tag-sourced">Có nguồn</span> <span class="tag tag-assumption">Giả định</span> <span class="tag tag-user">Bạn nhập</span> <span class="tag tag-missing">Chưa có giá</span></p></div></section>';
  }
  function whyText(r) {
    var top = r.menu.items.slice(0, 3), sum = top.reduce(function (n, x) { return n + x.value; }, 0);
    return top.length ? "<p>" + top.map(function (x) { return E(x.dish.name); }).join(", ") + " chiếm " + F.money(sum) + " trong tổng " + F.money(r.menu.value) + " của bữa này. Mỗi nhóm món tối đa " + D.settings.groupCap + " g và mỗi món tối đa " + r.input.maxPortions + " phần, nên bữa không dồn vào một món đắt.</p>" : "<p>Không còn món nào dùng được với hồ sơ này.</p>";
  }
  function breakText(r) {
    var b = r.breakEven, max = D.settings.curveMax;
    function one(k, name) { return "<div><dt>" + name + "</dt><dd>" + (b[k] == null ? "Chưa đạt giá vé trong " + max + " g" : "Từ " + F.grams(b[k])) + "</dd></div>"; }
    return '<dl class="facts">' + one("low", "Thận trọng") + one("base", "Cơ sở") + one("high", "Lạc quan") + '</dl><p class="small">Từ lượng ăn này trở lên, giá trị nguyên liệu luôn đạt giá vé. Con số chỉ để tham khảo: qua mốc này chưa có nghĩa là đáng, và bạn không cần ăn tới đó.</p>';
  }
  function sensText(r) {
    var s = r.sensitivity, h = "";
    if (s.downTo) h += "<li>Nếu mọi giá nguyên liệu thấp hơn " + pctAbs(s.downPct) + ", kết luận đổi thành “" + s.downTo.label + "”.</li>";
    if (s.upTo && s.upPct != null) h += "<li>Nếu mọi giá nguyên liệu cao hơn " + pctAbs(s.upPct) + ", kết luận đổi thành “" + s.upTo.label + "”.</li>";
    return h ? '<ul class="plain">' + h + "</ul>" : "<p>Không tính được độ nhạy vì chưa có món nào dùng được.</p>";
  }
  SCREEN.results = function () {
    var r = S.result(); if (!usable(r)) return resultsUnknown(r);
    var m = r.menu, max = scale([r.ceiling.high, r.price]);
    return '<section class="verdict"><div class="verdict-main">' + glyph(r) + "<h1>" + r.verdict.label + " với bạn</h1><p class=\"lead\">" + r.verdict.text + '</p><p class="small">Kết luận chỉ so giá trị nguyên liệu với giá vé, chưa tính phục vụ, không gian hay trải nghiệm.</p>' + (r.near ? '<p class="near"><b>Sát ngưỡng.</b> Có kịch bản chỉ lệch giá vé trong khoảng 5%.</p>' : "") + advice(r) + "</div>" +
      '<div class="verdict-side"><p class="pair"><span>Vé ' + S.tier().name + "<b>" + F.money(r.price) + "</b></span><span>Giá trị nguyên liệu tham chiếu, cơ sở<b>" + F.money(r.ceiling.base) + "</b></span></p>" + strip(r.ceiling, r.price, max) + legend(r.ceiling) + '<p class="small">Tính theo cách ăn “' + E(m.name) + "”, trong " + F.grams(r.capacity) + ". Khoảng này đổi cùng lúc giá, khối lượng phần và tỷ lệ ăn được; đây không phải xác suất.</p></div></section>" +

      '<section class="table"><h2>Thực đơn viết riêng cho bạn</h2>' + (m.items.length ? tableItems(m.items) : '<div class="empty-plate">' + SBO.emptyPlate("", true) + "</div><p>Không còn món nào dùng được. Thử bỏ bớt lựa chọn không ăn ở hồ sơ.</p>") + "</section>" +

      '<section class="bill">' + styleField(r) +
      '<div class="bill-list"><ul>' + m.items.map(function (x) { return '<li><span class="bl"><b>' + E(x.dish.name) + '</b><i aria-hidden="true"></i><span>' + F.money(x.value) + "</span></span><small>" + x.portions + " phần, " + F.grams(x.grams) + " " + kindTag(x.dish) + "</small></li>"; }).join("") + '</ul><p class="bl bill-total"><b>Cả bữa, ' + F.grams(m.grams) + '</b><i aria-hidden="true"></i><span>' + F.money(m.value) + "</span></p>" + (m.warning ? '<p class="small">' + E(m.warning) + "</p>" : "") + "</div></section>" +

      '<section class="after"><div class="why"><h2>Vì sao ra kết luận này</h2>' + whyText(r) + '</div><div><h3>Giá trị gặp giá vé ở đâu</h3>' + breakText(r) + "</div><div><h3>Giá chợ đổi thì sao</h3>" + sensText(r) + '<p class="acts"><a class="link" href="#/whatif">Tự thử thay đổi</a></p></div></section>' +
      '<section class="after after-q"><div><h2>Hỏi nhà hàng trước khi mua</h2><p>Xếp theo mức ảnh hưởng tới kết luận.</p></div><div>' + qList(S.questions()) + "</div></section>" + fine(r);
  };
  CH.rmode = function (el) { S.set({ mode: el.value }); refresh(); var r = S.result(); say(EN.modeOf(el.value).name + ": " + vLabel(r) + "." + (usable(r) ? " Bữa mới: " + F.money(r.menu.value) + ", " + r.menu.items.length + " món." : "")); };

  /* ================= 7. Thử thay đổi ================= */
  /* Chỗ trên bàn, đi từ giữa ra ngoài: x %, y %, rộng % của bàn 3:2 */
  var SLOTS = [[50, 50, 23], [30, 47, 20], [70, 53, 20], [40, 15, 19], [61, 17, 18], [39, 84, 18], [60, 85, 19], [11, 50, 18], [89, 50, 18], [20, 14, 17], [81, 16, 17], [19, 85, 17], [81, 86, 17], [2, 15, 13], [99, 18, 13], [2, 86, 13], [99, 87, 13]];
  var wi = null;
  RANGE.wcap = { min: D.settings.minCapacity, max: D.settings.maxCapacity, step: 5, jump: 10, unit: "gram", stepText: "10 gram", text: function (v) { return v + " gram"; }, apply: function (v, done) { S.setSim({ capacity: v }); wiSoon(done); } };
  RANGE.wprice = { min: D.settings.minPrice, max: D.settings.maxPrice, step: 1000, jump: 10000, unit: "đồng", stepText: "10.000 đồng", text: function (v) { return F.num(v) + " đồng"; }, apply: function (v, done) { S.setSim({ price: v }); wiSoon(done); } };
  function simVal(k, base) { var s = S.sim(); return k in s ? s[k] : base; }
  function pctAbs(n) { n = Math.abs(n); return n < 1 ? "dưới 1%" : F.pct(n).slice(1); }
  function wiMax() { var b = S.result(), n = S.simResult(); return scale([n.curve.high[n.curve.high.length - 1], b.curve.high[b.curve.high.length - 1], D.settings.maxPrice]); }
  function wiSide(id, title, r, max) {
    return '<div class="wi-side" id="' + id + '"><p class="wi-v">' + title + ': <b class="wi-label">' + vLabel(r) + '</b></p><div class="wi-nums"' + (usable(r) ? "" : " hidden") + ">" + strip(r.ceiling, r.price, max) + '<p class="small wi-t">' + wiNums(r) + '</p></div><div class="small wi-none"' + (usable(r) ? " hidden" : "") + ">" + wiNone(r) + "</div></div>";
  }
  function wiNone(r) { return usable(r) ? "" : "<p>Không hiện con số. " + E(whyNone(r).join(" ")) + '</p><button type="button" class="link" data-act="verify">Mở thực đơn để xác minh</button>'; }
  function wiNums(r) { return EN.modeOf(r.mode).name + ", " + F.grams(r.capacity) + ". Cơ sở " + F.money(r.ceiling.base) + ", khoảng " + F.money(r.ceiling.low) + " đến " + F.money(r.ceiling.high) + "."; }
  SCREEN.whatif = function () {
    var s = S.get(), b = S.result(), r = S.simResult(), max = wiMax();
    return '<header class="spread-head"><h1>Đổi một chút, bàn tiệc khác đi thế nào?</h1><p>Mọi thay đổi ở đây là thử. Hồ sơ của bạn giữ nguyên cho tới khi bạn bấm áp dụng.</p></header>' +
      '<div class="wi"><div class="wi-stage"><div class="wi-table" id="wi-table" aria-hidden="true"></div><div class="wi-compare">' + wiSide("wi-before", "Trước", b, max) + wiSide("wi-after", "Sau", r, max) + '</div></div>' +
      '<div class="wi-ctrl"><p class="wi-list" id="wi-list"></p>' + rangeBlock("wcap", "Sức ăn trong một bữa", simVal("capacity", s.capacity)) + rangeBlock("wprice", "Giá vé thực trả", simVal("price", S.tier().price)) +
      '<div class="sw"><label><input type="checkbox" id="wi-pre" data-ch="wi-pre"' + (simVal("precooked", false) ? " checked" : "") + '><span class="sw-t" aria-hidden="true"></span><span><b>Ghẹ, cua là hàng hấp sẵn</b><small>Dùng giá hàng hấp sẵn thay cho giá hàng sống.</small></span></label>' +
      '<label><input type="checkbox" id="wi-one" data-ch="wi-one"' + (simVal("maxPortions", 3) === 1 ? " checked" : "") + '><span class="sw-t" aria-hidden="true"></span><span><b>Mỗi món chỉ được một phần</b><small>Thử khi nhà hàng giới hạn số phần.</small></span></label></div>' +
      '<fieldset class="wi-mode"><legend>Cách ăn, mỗi cách có kết luận riêng</legend>' + modeChoices("wmode", simVal("mode", s.mode), "wmode") + "</fieldset>" +
      '<details id="wi-taste"><summary>Đổi món thích, món không ăn</summary>' + tasteList("wtaste", simVal("likes", s.likes), simVal("avoid", s.avoid)) + "</details>" +
      '<div class="wi-end"><p class="acts"><button type="button" class="btn" data-act="wi-apply" id="wi-apply">Áp dụng vào hồ sơ</button><button type="button" class="link" data-act="wi-reset" id="wi-reset">Đặt lại</button></p><p class="small">Chỉ sức ăn, sở thích và cách ăn được áp dụng. Giá vé, loại hàng và giới hạn số phần không thuộc hồ sơ nên không được áp dụng.</p></div></div></div>';
  };
  AFTER.whatif = function () { wi = { on: {}, slots: SLOTS.map(function () { return null; }), first: true }; wiPaint(true); };
  function wiSoon(done) { if (done) { if (raf) cancelAnimationFrame(raf); raf = 0; wiPaint(false, true); return; } if (!raf) raf = requestAnimationFrame(function () { raf = 0; if (cur === "whatif") wiPaint(false); }); }
  function wiPlates(items) {
    var box = $("wi-table"), want = {}, left = 0;
    items.forEach(function (x) { want[x.dish.id] = x; });
    Object.keys(wi.on).forEach(function (id) {
      if (want[id]) return; var o = wi.on[id]; o.el.classList.add("off"); wi.slots[o.slot] = null; delete wi.on[id];
      later(function () { o.el.remove(); }, 520);
    });
    items.forEach(function (x) {
      var id = x.dish.id, o = wi.on[id];
      if (o) { if (o.n !== x.portions) { o.n = x.portions; o.el.innerHTML = wiPlate(x); } return; }
      var slot = wi.slots.indexOf(null); if (slot < 0) { left++; return; } /* bàn có 17 chỗ; phần còn lại được nói rõ bằng chữ */
      var p = SLOTS[slot], el = document.createElement("div");
      el.className = "wp" + (wi.first ? "" : " off"); el.style.cssText = "left:" + p[0] + "%;top:" + p[1] + "%;width:" + p[2] + "%"; el.innerHTML = wiPlate(x);
      box.appendChild(el); wi.slots[slot] = id; wi.on[id] = { el: el, slot: slot, n: x.portions };
      if (!wi.first) { void el.offsetWidth; el.classList.remove("off"); }
    });
    wi.first = false; return left;
  }
  function wiPlate(x) { return stack(x.dish, x.portions) + (x.portions > 1 ? '<b class="wp-n">' + x.portions + "</b>" : ""); }
  function wiPaint(first, done) {
    var r = S.simResult(), b = S.result(), max = wiMax(), el = $("wi-after"), dirty = !!S.get().sim, names = function (q) { return q.menu.items.map(function (x) { return x.dish.name; }); };
    var left = wiPlates(r.menu.items);
    el.querySelector(".wi-label").textContent = vLabel(r);
    el.querySelector(".wi-nums").hidden = !usable(r); el.querySelector(".wi-none").hidden = usable(r); el.querySelector(".wi-none").innerHTML = wiNone(r);
    if (usable(r)) { stripSet(el.querySelector(".strip"), r.ceiling, r.price, max); el.querySelector(".wi-t").textContent = wiNums(r); }
    var nb = names(b), nr = names(r), add = nr.filter(function (x) { return !has(nb, x); }), out = nb.filter(function (x) { return !has(nr, x); });
    var change = !dirty ? "Chưa có thay đổi nào." : add.length || out.length ? (add.length ? "Thêm vào bàn: " + add.join(", ") + ". " : "") + (out.length ? "Rút khỏi bàn: " + out.join(", ") + "." : "") : "Các món trên bàn không đổi.";
    $("wi-list").innerHTML = "<b>Trên bàn:</b> " + (r.menu.items.length ? r.menu.items.map(function (x) { return E(x.dish.name) + " " + x.portions + " phần"; }).join(", ") : "không có món nào") + "." + (left ? " Hình bàn chỉ đủ chỗ cho " + SLOTS.length + " món, " + left + " món còn lại chỉ có trong danh sách này." : "") + "<br>" + E(change);
    $("wi-apply").disabled = $("wi-reset").disabled = !dirty;
    if (done) say("Sau thay đổi: " + vLabel(r) + ". " + (usable(r) ? "Giá trị cơ sở " + F.money(r.ceiling.base) + ". " : "") + change);
  }
  CH.wmode = function (el) { S.setSim({ mode: el.value }); wiSoon(true); };
  CH["wi-pre"] = function (el) { S.setSim({ precooked: el.checked }); wiSoon(true); };
  CH["wi-one"] = function (el) { S.setSim({ maxPortions: el.checked ? 1 : D.settings.maxPortions }); wiSoon(true); };
  ACT.wtaste = function (el) {
    var s = S.get(), id = el.dataset.id, k = el.dataset.v, o = k === "likes" ? "avoid" : "likes", mine = simVal(k, s[k]), other = simVal(o, s[o]), p = {};
    p[k] = has(mine, id) ? mine.filter(function (x) { return x !== id; }) : mine.concat(id);
    p[o] = has(mine, id) ? other : other.filter(function (x) { return x !== id; });
    S.setSim(p); tastePaint(p.likes, p.avoid); wiSoon(true);
  };
  ACT["wi-reset"] = function () { S.resetSim(); refresh(); $("wcap").focus({ preventScroll: true }); SBO.toast("Đã đặt lại như hồ sơ.", { key: "sim" }); };
  ACT["wi-apply"] = function () { S.applySim(); refresh(); $("wcap").focus({ preventScroll: true }); SBO.toast("Đã áp dụng sức ăn, sở thích và cách ăn vào hồ sơ. Giá vé và loại hàng giữ nguyên.", { key: "sim", action: "Xem kết quả", onAction: function () { SBO.go("results"); } }); };

  /* ================= 8. So sánh ================= */
  function cmpPage(t, r, only, both, max) {
    return '<article class="leaf leaf-' + t.id + '"><header><h2>' + t.name + '</h2><p class="leaf-price">' + F.money(t.price) + '</p></header><p class="leaf-v">' + glyph(r) + "<span><b>" + vLabel(r) + "</b><small>" + vText(r) + "</small></span></p>" +
      (usable(r) ? strip(r.ceiling, r.price, max) : '<p class="small">' + E(whyNone(r).join(" ")) + "</p>") +
      (only.length ? "<h3>Chỉ có ở trang này</h3><ul class=\"leaf-only\">" + only.map(function (d) { var c = status(d); return '<li><button type="button" class="tbl-b" data-act="cmp-dish" data-id="' + E(d.id) + '" data-v="' + t.id + '">' + SBO.plate(d) + "<b>" + E(d.name) + "</b>" + (c.cls === "A" ? "" : "<small>Không được tính: " + (WHY[c.code] || "") + "</small>") + "</button></li>"; }).join("") + "</ul>" : "<h3>Trang này không có món riêng</h3>") +
      '<details id="leaf-both-' + t.id + '"><summary>' + both.length + " món có ở cả hai trang</summary><p>" + both.map(function (d) { return E(d.name); }).join(", ") + '.</p></details><p class="acts"><button type="button" class="btn btn-line" data-act="cmp-pick" data-id="' + t.id + '">Xem bữa với vé ' + t.name + "</button></p></article>";
  }
  SCREEN.compare = function () {
    var s = S.get(), c = S.compare(), a = c.standard, b = c.premium, df = diffMenus(), max = scale([a.ceiling.high, b.ceiling.high, b.price, a.price]), na = "Chưa tính được", both = usable(a) && usable(b), code = both ? c.code : "insufficient";
    var gap = c.code !== "insufficient" && !both, title = gap ? "Chưa so được hai hạng với hồ sơ này" : c.title, text = gap ? "Hạng " + [usable(a) ? null : "Standard", usable(b) ? null : "Premium"].filter(Boolean).join(" và ") + " chưa có món nào tính được, nên chưa có con số để đặt cạnh nhau." : c.text;
    function cell(r, v) { return "<td>" + (usable(r) ? v : na) + "</td>"; }
    function diff(v) { return "<td>" + v + "</td>"; }
    return '<header class="cmp-head"><div><h1>' + title + "</h1><p class=\"lead\">" + E(text) + "</p></div>" +
      '<div class="try"><p>Đang xem: ' + F.grams(s.capacity) + (s.allergies.length ? ", khai " + s.allergies.length + " nhóm dị ứng" : ", không khai dị ứng") + '. Thử người khác:</p><div class="try-b" role="group" aria-label="Hồ sơ mẫu">' + D.profiles.map(function (p) { return '<button type="button" class="tog" data-act="cmp-prof" data-id="' + p.id + '" aria-pressed="' + (p.id === s.profileId && !S.customized()) + '">' + E(p.name) + "</button>"; }).join("") + '</div><div class="try-b" role="group" aria-label="Nhà hàng mẫu">' + D.restaurants.map(function (r) { return '<button type="button" class="tog" data-act="cmp-rest" data-id="' + r.id + '" aria-pressed="' + (r.id === s.restaurantId) + '">' + E(r.name) + "</button>"; }).join("") + "</div></div></header>" +
      '<div class="cmp-table"><table><caption class="vh">Đối chiếu Standard và Premium</caption><thead><tr><td></td><th scope="col">Standard</th><th scope="col">Premium</th><th scope="col">Chênh</th></tr></thead><tbody>' +
      '<tr><th scope="row">Giá thực trả</th><td>' + F.money(a.price) + "</td><td>" + F.money(b.price) + "</td>" + diff(F.signed(c.priceDiff)) + "</tr>" +
      '<tr><th scope="row">Giá trị nguyên liệu tham chiếu, cơ sở</th>' + cell(a, F.money(a.ceiling.base)) + cell(b, F.money(b.ceiling.base)) + diff(both ? F.signed(c.valueGap) : na) + "</tr>" +
      '<tr><th scope="row">Khoảng</th>' + cell(a, F.money(a.ceiling.low) + " đến " + F.money(a.ceiling.high)) + cell(b, F.money(b.ceiling.low) + " đến " + F.money(b.ceiling.high)) + "<td></td></tr>" +
      '<tr><th scope="row">So với giá vé, cơ sở</th>' + cell(a, F.signed(c.margins.standard)) + cell(b, F.signed(c.margins.premium)) + "<td></td></tr>" +
      '<tr><th scope="row">Món dùng được</th><td>' + a.counts.eligible + " trên " + a.counts.total + "</td><td>" + b.counts.eligible + " trên " + b.counts.total + "</td><td></td></tr></tbody></table></div>" +
      '<section class="book" aria-label="Hai trang thực đơn">' + cmpPage(D.tiers[0], a, df.onlyStd, df.both, max) + cmpPage(D.tiers[1], b, df.onlyPre, df.both, max) + "</section>" +
      '<section class="after cmp-end"><div><h2>' + (code === "none" ? "Không mua cũng là một lựa chọn" : code === "insufficient" ? "Hỏi trước, so sau" : "Phần chênh trả cho điều gì") + "</h2></div><div>" + cmpNote(c, df, code) + "</div></section>";
  };
  function cmpNote(c, df, code) {
    if (code === "insufficient") { var t = usable(c.premium) ? "standard" : "premium"; return qList(S.questions(t), t) + '<p class="acts"><button type="button" class="btn" data-act="verify" data-id="' + t + '">Mở thực đơn để xác minh</button></p>'; }
    if (code === "none") return "<p>Với hồ sơ này, giá trị nguyên liệu ở kịch bản cơ sở thấp hơn giá vé ở cả hai hạng. Phép tính chưa kể phục vụ, không gian hay niềm vui đi cùng nhau; nếu những điều đó quan trọng với bạn, hãy tự cân nhắc thêm.</p><p class=\"acts\"><a class=\"link\" href=\"#/whatif\">Thử với giá vé khác</a></p>";
    var use = df.onlyPre.filter(function (d) { return status(d).cls === "A"; });
    return "<p>Bạn trả thêm " + F.money(Math.abs(c.priceDiff)) + " để có thêm " + df.onlyPre.length + " món, trong đó " + use.length + " món đủ dữ liệu và hợp hồ sơ. Giá trị tham chiếu cơ sở đổi " + F.signed(c.valueGap) + ".</p><p>Nếu bạn không thích các món riêng của Premium, hãy đánh dấu không ăn rồi so lại.</p><p class=\"acts\"><a class=\"link\" href=\"#/profile\">Chỉnh món thích và không ăn</a></p>";
  }
  ACT["cmp-prof"] = function (el) { S.setProfile(el.dataset.id); refresh(); say(root.querySelector("h1").textContent); };
  ACT["cmp-rest"] = function (el) { S.set({ restaurantId: el.dataset.id }); refresh(); say(root.querySelector("h1").textContent); };
  ACT["cmp-pick"] = function (el) { S.set({ tierId: el.dataset.id, sim: null }); SBO.go("results"); };
  ACT["cmp-dish"] = function (el) { openDish(el.dataset.id); };

  /* ================= Sự kiện, gắn một lần ================= */
  document.addEventListener("click", function (e) {
    var el = e.target.closest && e.target.closest("[data-act]");
    if (el && !el.disabled && ACT[el.dataset.act]) ACT[el.dataset.act](el, e);
  });
  document.addEventListener("input", function (e) { var k = e.target.dataset && e.target.dataset.in; if (k && IN[k]) IN[k](e.target, e); });
  document.addEventListener("change", function (e) {
    var t = e.target; if (!t.dataset) return;
    if (t.dataset.in === "range") setRange(t.id, t.value, "range", true);
    else if (t.dataset.ch && CH[t.dataset.ch]) CH[t.dataset.ch](t, e);
  });
  document.addEventListener("submit", function (e) { var k = e.target.dataset && e.target.dataset.form; if (k && FORM[k]) { e.preventDefault(); FORM[k](e.target); } });

  SBO.start({ concept: "a", render: function (id) { draw(id, false); }, onTheme: mast });
})();
