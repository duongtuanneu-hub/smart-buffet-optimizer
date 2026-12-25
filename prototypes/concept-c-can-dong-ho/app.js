/* Concept C – Cân Đồng Hồ. Giao diện thôi: mọi con số lấy từ SBO.store và SBO.engine. */
(function () {
  "use strict";
  var S = SBO.store, D = SBO.data, E = SBO.engine, F = SBO.fmt, h = SBO.esc, SET = D.settings;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var main = $("#main"), stage = $("#stage"), stageIn = $("#stage-in"), live = $("#live");
  var scale1 = new CDH.Scale($("#scale1")), scale2 = new CDH.Scale($("#scale2"));
  var dragId = null, knob = null, isMini = false;
  var screen = "home", timers = [], paintRaf = 0, openDlg = null;
  var VIEWS = {}, OUT = {}, ACTS = {}, CHANGES = {}, INPUTS = {}, SUBMITS = {};

  /* Trạng thái giao diện, không phải dữ liệu nghiệp vụ */
  var ui = {
    imp: "manual", impText: { csv: "", text: "", url: "" }, preview: null, manual: {}, manualErr: {},
    q: "", group: "", flag: "", panDish: null, step: 0, urlErr: "", heap: null, peeled: false
  };

  /* ---------- Tiện ích ---------- */
  function setHtml(sel, html) { var el = $(sel); if (el) el.innerHTML = html; }
  function setText(sel, t) { var el = $(sel); if (el && el.textContent !== t) el.textContent = t; }
  /* Khi dialog mở, phần còn lại của trang bị inert nên vùng live phải nằm trong dialog */
  function announce(t) {
    var dlg = $("dialog[open]"), box = live;
    if (dlg) { box = $(".dlg-live", dlg); if (!box) { box = document.createElement("div"); box.className = "sr dlg-live"; box.setAttribute("role", "status"); box.setAttribute("aria-live", "polite"); dlg.appendChild(box); } }
    box.textContent = ""; setTimeout(function () { box.textContent = t; }, 60);
  }
  function group(id) { var g = SBO.by(D.groups, id); return g ? g.name : id; }
  function mode(id) { return SBO.by(D.modes, id); }
  function clampCap(v) { return Math.max(SET.minCapacity, Math.min(SET.maxCapacity, Math.round(v / 5) * 5)); }
  function clampPrice(v) { return Math.max(SET.minPrice, Math.min(SET.maxPrice, Math.round(v / 1000) * 1000)); }
  function btn(act, label, cls, attrs) { return '<button type="button" class="btn ' + (cls || "") + '" data-act="' + act + '" data-k="' + act + (attrs && attrs.k ? "-" + h(attrs.k) : "") + '"' + (attrs && attrs.html ? " " + attrs.html : "") + ">" + label + "</button>"; }
  function tip(text, label) { return '<button type="button" class="tip" data-tip="' + h(text) + '" aria-label="Giải thích: ' + h(label) + '">?</button>'; }
  function food(dish, cls) { return '<span class="cut cut-' + h(dish.group) + " " + (cls || "") + '">' + CDH.food(CDH.artOf(dish)) + "</span>"; }

  /* Bốn loại dữ kiện có hình khối riêng, không chỉ khác màu */
  var KINDS = { sourced: ["src", "Có nguồn"], assumption: ["asm", "Giả định"], user: ["usr", "Bạn nhập"], missing: ["mis", "Chưa có giá"], unverified: ["unv", "Chưa xác minh"] };
  function kind(k) { var x = KINDS[k] || KINDS.assumption; return '<span class="kind kind-' + x[0] + '">' + x[1] + "</span>"; }

  /* Gram ăn được của một phần, lấy từ engine. Món thiếu giá vẫn cân được nếu có khối lượng. */
  function portionGrams(dish) {
    var p = E.portionOf(dish.pricePerKg == null ? Object.assign({}, dish, { pricePerKg: 1 }) : dish, "base");
    return p ? Math.min(p.grams, dish.portionG) : null; /* engine làm tròn 5 g, không để vượt cả phần */
  }
  function beText(v) { return v == null ? "Không hòa vốn trong khoảng đang xét" : v + " g"; }
  /* Có kết luận và có ít nhất một món tính được. known có thể là true khi mọi món đều đang chờ xác minh. */
  function solid(r) { return r.known && (r.counts.eligible > 0 || r.counts.unverified + r.counts.missing === 0); }
  function verdictLabel(r) { return r.known && !solid(r) ? "Chưa có món nào tính được" : r.verdict.label; }
  function reasonsOf(r) {
    if (!r.known) return r.reasons;
    return [r.counts.unverified ? r.counts.unverified + " món chưa xác minh dị ứng với nhà hàng nên chưa được tính." : "", r.counts.missing ? r.counts.missing + " món thiếu giá, khối lượng hoặc nhãn chưa được xác nhận." : ""].filter(Boolean);
  }
  function verdictText(r) { return r.known && !solid(r) ? reasonsOf(r).join(" ") : r.verdict.text; }
  /* Bộ lọc thực đơn đúng với nguyên nhân đang chặn kết luận */
  function blockFlag(r) {
    if (r.counts.total === 0) return "";
    if (solid(r)) return r.counts.unverified ? "unverified" : r.counts.missing ? "missing" : "";
    return (r.known ? r.counts.unverified > 0 : r.reasons.some(function (x) { return /dị ứng|thành phần/.test(x); })) ? "unverified" : "missing";
  }
  function verifyLabel(r) { var f = blockFlag(r); return f === "missing" ? "Mở thực đơn để bổ sung dữ liệu" : f ? "Mở thực đơn để xác minh" : "Mở thực đơn"; }
  function allergyNames(ids) { return ids.length ? ids.map(E.allergenName).join(", ") : "Không khai"; }
  function simVal(k) { var s = S.sim(); return k in s ? s[k] : k === "price" ? S.tier().price : k === "precooked" ? false : S.get()[k]; }

  /* ---------- Điều khiển sức ăn dùng chung (hồ sơ thật hoặc lớp mô phỏng) ---------- */
  function capCtl(scope, label, help) {
    var v = scope === "sim" ? simVal("capacity") : S.get().capacity;
    return '<div class="ctl" data-cap="' + scope + '"><label class="ctl-label" for="cap-range">' + label + "</label>" + (help ? '<p class="help" id="cap-help">' + help + "</p>" : "") +
      '<div class="ctl-row"><button type="button" class="nudge" data-act="nudge" data-scope="' + scope + '" data-field="cap" data-by="-10" data-k="cap-minus" aria-label="Bớt 10 gam">−</button>' +
      '<input type="range" id="cap-range" class="range" min="' + SET.minCapacity + '" max="' + SET.maxCapacity + '" step="5" value="' + v + '" data-input="cap" data-change="settle" data-scope="' + scope + '" data-k="cap-range" aria-valuetext="' + v + ' gam"' + (help ? ' aria-describedby="cap-help"' : "") + ">" +
      '<button type="button" class="nudge" data-act="nudge" data-scope="' + scope + '" data-field="cap" data-by="10" data-k="cap-plus" aria-label="Thêm 10 gam">+</button>' +
      '<span class="num"><input type="number" id="cap-num" inputmode="numeric" min="' + SET.minCapacity + '" max="' + SET.maxCapacity + '" step="5" value="' + v + '" data-change="cap-num" data-scope="' + scope + '" data-k="cap-num" aria-label="Sức ăn, gam"><span aria-hidden="true">g</span></span></div>' +
      '<div class="range-ends" aria-hidden="true"><span>' + SET.minCapacity + " g</span><span>" + SET.maxCapacity + " g</span></div></div>";
  }
  function priceCtl() {
    var v = simVal("price");
    return '<div class="ctl"><label class="ctl-label" for="price-range">Giá vé thực trả</label><div class="ctl-row"><button type="button" class="nudge" data-act="nudge" data-scope="sim" data-field="price" data-by="-10000" data-k="price-minus" aria-label="Bớt 10 nghìn đồng">−</button>' +
      '<input type="range" id="price-range" class="range" min="' + SET.minPrice + '" max="' + SET.maxPrice + '" step="1000" value="' + v + '" data-input="price" data-change="settle" data-k="price-range" aria-valuetext="' + F.money(v) + '">' +
      '<button type="button" class="nudge" data-act="nudge" data-scope="sim" data-field="price" data-by="10000" data-k="price-plus" aria-label="Thêm 10 nghìn đồng">+</button>' +
      '<span class="num num-wide"><input type="number" id="price-num" inputmode="numeric" min="' + SET.minPrice + '" max="' + SET.maxPrice + '" step="1000" value="' + v + '" data-change="price-num" data-k="price-num" aria-label="Giá vé, đồng"><span aria-hidden="true">đ</span></span></div>' +
      '<div class="range-ends" aria-hidden="true"><span>' + F.moneyK(SET.minPrice) + "</span><span>" + F.moneyK(SET.maxPrice) + "</span></div></div>";
  }
  function writeCap(scope, v) { ui.heap = null; v = clampCap(v); if (scope === "sim") S.setSim({ capacity: v }); else S.set({ capacity: v }); syncInputs(); }
  function writePrice(v) { S.setSim({ price: clampPrice(v) }); syncInputs(); }
  /* Chỉ chỉnh value, không dựng lại input đang kéo */
  function syncInputs() {
    var box = $("[data-cap]"), v;
    if (box) {
      v = box.dataset.cap === "sim" ? simVal("capacity") : S.get().capacity;
      $("#cap-range").value = v; $("#cap-range").setAttribute("aria-valuetext", v + " gam"); $("#cap-num").value = v;
    }
    if ($("#price-range")) { v = simVal("price"); $("#price-range").value = v; $("#price-range").setAttribute("aria-valuetext", F.money(v)); $("#price-num").value = v; turnKnob(v); }
  }
  function turnKnob(v) { var k = $("#knob-hand"); if (k) k.setAttribute("transform", "rotate(" + ((v - SET.minPrice) / (SET.maxPrice - SET.minPrice) * 270 - 135).toFixed(1) + " 60 60)"); }
  function markProfiles(act, id) { $$("[data-act=" + act + "]", main).forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.id === id)); }); }
  function verdictLine() {
    var r = screen === "whatif" ? S.simResult() : S.result();
    return "Sức ăn " + r.capacity + " gam, giá vé " + F.money(r.price) + ". Kết luận: " + verdictLabel(r) + (r.near && solid(r) ? ", sát ngưỡng" : "") + ".";
  }
  ACTS.nudge = function (b) {
    if (b.dataset.field === "price") writePrice(simVal("price") + +b.dataset.by);
    else writeCap(b.dataset.scope, (b.dataset.scope === "sim" ? simVal("capacity") : S.get().capacity) + +b.dataset.by);
    clearTimeout(ACTS.nudge.t); ACTS.nudge.t = setTimeout(function () { announce(verdictLine()); }, 500);
  };
  INPUTS.cap = function (el) { writeCap(el.dataset.scope, +el.value); };
  INPUTS.price = function (el) { writePrice(+el.value); };
  CHANGES.settle = function () { announce(verdictLine()); };
  CHANGES["cap-num"] = function (el) { if (el.value !== "" && isFinite(+el.value)) writeCap(el.dataset.scope, +el.value); else syncInputs(); announce(verdictLine()); };
  CHANGES["price-num"] = function (el) { if (el.value !== "" && isFinite(+el.value)) writePrice(+el.value); else syncInputs(); announce(verdictLine()); };

  /* ---------- Thước đòn: giữ nguyên phần tử, chỉ dời quả cân ---------- */
  function buildBeams() {
    $("#beams").innerHTML = [0, 1].map(function () {
      return '<div class="beam" hidden><p class="beam-name"></p><div class="beam-bar" role="img"><i class="beam-span"></i><i class="wt wt-low"></i><i class="wt wt-base"></i><i class="wt wt-high"></i><span class="beam-tag"><span></span></span><span class="beam-cover">Chưa đủ dữ liệu</span></div><p class="beam-key"></p></div>';
    }).join("");
  }
  buildBeams();
  var beamEls = $$("#beams .beam");
  function setBeams(rows) {
    var top = 1000000;
    rows.forEach(function (x) { top = Math.max(top, x.r.price * 1.08, solid(x.r) ? x.r.ceiling.high * 1.05 : 0); });
    top = Math.ceil(top / 200000) * 200000;
    beamEls.forEach(function (el, i) {
      var x = rows[i]; el.hidden = !x; if (!x) return;
      var r = x.r, c = r.ceiling, bar = $(".beam-bar", el), pos = function (v) { return Math.max(0, Math.min(100, v / top * 100)) + "%"; };
      $(".beam-name", el).textContent = x.name;
      el.classList.toggle("is-unknown", !solid(r));
      bar.style.setProperty("--step", 100000 / top * 100 + "%");
      if (solid(r)) {
        $(".beam-span", el).style.left = pos(c.low); $(".beam-span", el).style.width = Math.max(0, (c.high - c.low) / top * 100) + "%";
        $(".wt-low", el).style.left = pos(c.low); $(".wt-base", el).style.left = pos(c.base); $(".wt-high", el).style.left = pos(c.high);
      }
      $(".beam-tag", el).style.left = pos(r.price); $(".beam-tag span", el).textContent = "Vé " + F.moneyK(r.price);
      bar.setAttribute("aria-label", x.name + ": giá vé " + F.money(r.price) + ". " + (solid(r) ? "Giá trị nguyên liệu tham chiếu: thận trọng " + F.money(c.low) + ", cơ sở " + F.money(c.base) + ", lạc quan " + F.money(c.high) + "." : "Chưa đủ dữ liệu để đặt khoảng giá trị."));
      $(".beam-key", el).innerHTML = solid(r) ? '<span><i class="wk wk-low"></i>Thận trọng <b>' + F.moneyK(c.low) + '</b></span><span><i class="wk wk-base"></i>Cơ sở <b>' + F.moneyK(c.base) + '</b></span><span><i class="wk wk-high"></i>Lạc quan <b>' + F.moneyK(c.high) + "</b></span>" : "<span>Khoảng giá trị chỉ hiện khi đủ thông tin.</span>";
    });
  }

  /* ---------- Cân: mỗi màn hình một vai ---------- */
  var arts = function (r) { return solid(r) ? r.menu.items.slice(0, 5).map(function (x) { return CDH.artOf(x.dish); }) : []; };
  function passNote(r) {
    var be = r.breakEven.base;
    if (r.ceiling.base >= r.price && (be == null || r.capacity < be)) return "Đạt giá vé ở mức ăn này, nhưng ở vài mức cao hơn thì lại chưa đạt.";
    if (be == null) return "Không hòa vốn trong khoảng đang xét.";
    return r.capacity >= r.breakEven.base ? (r.passed === 3 ? "Cả ba kịch bản đạt giá vé, chỉ tính nguyên liệu." : "Qua điểm hòa vốn cơ sở, nhưng kịch bản thận trọng chưa đạt.") : "Điểm hòa vốn cơ sở: " + r.breakEven.base + " g.";
  }
  function read(big, small, note) { setHtml("#readout", '<p class="read-big">' + big + '</p><p class="read-small">' + small + "</p>" + (note ? '<p class="read-note">' + note + "</p>" : "")); }
  function scaleLabel(r) { return solid(r) ? "Mặt cân: sức ăn " + r.capacity + " gam. Hòa vốn cơ sở: " + beText(r.breakEven.base) + "." : "Mặt cân được che vì chưa đủ dữ liệu."; }
  /* Một phần ăn chỉ vài chục gram: cân từng món dùng thang nhỏ để kim đọc được */
  var DISH_SPAN = 200;
  function syncHeap(x) {
    var g = portionGrams(x), peeled = ui.peeled;
    scale1.set({ span: DISH_SPAN, needle: peeled ? g : x.portionG, ghost: peeled && g !== x.portionG ? x.portionG : null, foods: [CDH.artOf(x)], label: "Cân thử " + x.name + ": một phần " + x.portionG + " gam, ăn được " + g + " gam. Thang " + DISH_SPAN + " gam." });
    read((peeled ? g : x.portionG) + " g", peeled ? "ăn được trong một phần " + h(x.name) : "cả phần " + h(x.name) + " vừa đặt lên", "Thang " + DISH_SPAN + " g. " + (peeled && g !== x.portionG ? "Kim mờ là cả phần, kim đỏ là phần ăn được." : "Khối lượng phần là giả định.")); setBeams([]);
  }
  function syncStage(instant) {
    var st = S.get(), r, cur, two = screen === "compare";
    $("#fig2").hidden = !two; if (!two) { setText("#cap1", ""); setText("#cap2", ""); }
    stage.dataset.screen = screen;
    if (screen === "home" && ui.heap && S.dish(ui.heap)) { syncHeap(S.dish(ui.heap)); return; }
    if (screen === "home" || screen === "profile") {
      r = S.result();
      scale1.set({ needle: r.capacity, be: solid(r) ? r.breakEven.base : null, foods: arts(r), drag: true, instant: instant, label: "Mặt cân: sức ăn " + r.capacity + " gam. " + (solid(r) ? "Hòa vốn cơ sở: " + beText(r.breakEven.base) : "Chưa đủ dữ liệu để ghim điểm hòa vốn") + "." });
      read(r.capacity + " g", "<b>" + h(verdictLabel(r)) + "</b> với vé " + h(S.tier().name) + " " + F.money(r.price), solid(r) ? passNote(r) : "Chưa đủ dữ liệu để ghim điểm hòa vốn.");
      setBeams(screen === "profile" ? [{ name: "Giá trị nguyên liệu tham chiếu", r: r }] : []);
    } else if (screen === "restaurant") {
      cur = S.tier();
      scale1.set({ needle: 0, price: [cur.name, F.money(cur.price)], foods: [], instant: instant, label: "Cân trống, treo thẻ giá hạng " + cur.name + ": " + F.money(cur.price) });
      read(F.money(cur.price), "giá thực trả, hạng " + h(cur.name), "Cân đang trống. Chọn vé trước, đặt món sau."); setBeams([]);
    } else if (screen === "menu") {
      var list = S.dishes(), dish = SBO.by(list, ui.panDish) || list[0], g = dish ? portionGrams(dish) : null;
      var over = g >= DISH_SPAN; scale1.set({ span: DISH_SPAN, needle: g || 0, foods: dish ? [CDH.artOf(dish)] : [], instant: instant, label: dish ? "Trên đĩa cân: " + dish.name + ", " + (g ? g + " gam ăn được mỗi phần" + (over ? ", vượt thang cân" : "") : "chưa có khối lượng") : "Đĩa cân trống" });
      read(g ? g + " g" : dish ? "Chưa cân được" : "Đĩa trống", dish ? "ăn được trong một phần " + h(dish.name) : "thực đơn chưa có món", dish ? (over ? "Vượt thang cân " + DISH_SPAN + " g, kim dừng ở cuối vòng." : g ? "Khối lượng phần " + F.grams(dish.portionG) + " là giả định. Kim chỉ phần còn lại sau khi bỏ vỏ và xương, trên thang " + DISH_SPAN + " g." : "Món này chưa có khối lượng.") : ""); setBeams([]);
    } else if (screen === "optimize") {
      r = S.result(); var n = optSteps(r).length, done = ui.step >= n;
      scale1.set({ needle: done && !solid(r) ? 0 : r.capacity * Math.min(1, ui.step / n), be: done && solid(r) ? r.breakEven.base : null, cover: done && !solid(r) ? "x" : null, foods: done ? arts(r) : [], instant: instant, label: done ? scaleLabel(r) : "Kim đang quét qua các bước tính" });
      read(done ? "Cân xong" : "Đang cân", done ? "đủ " + n + " bước" : "bước " + Math.min(n, ui.step + 1) + " trên " + n, ""); setBeams([]);
    } else if (screen === "results") {
      r = S.result();
      scale1.set({ needle: r.capacity, be: r.breakEven.base, cover: solid(r) ? null : "x", foods: arts(r), instant: instant, label: scaleLabel(r) });
      read(solid(r) ? r.capacity + " g" : "Kim được che", solid(r) ? "<b>" + h(verdictLabel(r)) + "</b> với vé " + h(S.tier().name) + " " + F.money(r.price) : r.known ? "chưa có món nào tính được" : "thông tin còn thiếu có thể làm đổi kết luận", solid(r) ? passNote(r) : "");
      setBeams([{ name: "Giá trị nguyên liệu tham chiếu", r: r }]);
    } else if (screen === "whatif") {
      r = S.simResult(); cur = S.result(); var tried = Object.keys(S.sim() || {}).length > 0;
      scale1.set({ needle: r.capacity, ghost: cur.capacity !== r.capacity ? cur.capacity : null, be: r.breakEven.base, ghostBe: solid(cur) && cur.breakEven.base != null ? cur.breakEven.base : null, cover: solid(r) ? null : "x", foods: arts(r), drag: true, instant: instant, label: scaleLabel(r) + " Trước đó: " + scaleLabel(cur) });
      read(solid(r) ? r.capacity + " g" : "Kim được che", "<b>" + h(verdictLabel(r)) + "</b>" + (verdictLabel(r) === verdictLabel(cur) ? (tried ? ", kết luận chưa đổi" : ", chưa thử gì") : (solid(r) ? ", trước đó " : ". Trước đó ") + h(verdictLabel(cur).toLowerCase())), solid(r) ? passNote(r) : "");
      /* Luôn giữ đủ hai thước để mặt cân không đổi cỡ giữa lúc đang kéo; điện thoại chỉ hiện thước "Đang thử", số trước đó nằm ở bảng Trước và sau */
      setBeams([{ name: "Hiện tại", r: cur }, { name: "Đang thử", r: r }]);
    } else {
      r = S.compare();
      [[scale1, r.standard], [scale2, r.premium]].forEach(function (x) { x[0].set({ needle: x[1].capacity, be: x[1].breakEven.base, cover: solid(x[1]) ? null : "x", foods: arts(x[1]).slice(0, 3), instant: instant, label: scaleLabel(x[1]) }); });
      [["#cap1", "Standard", r.standard], ["#cap2", "Premium", r.premium]].forEach(function (x) { setHtml(x[0], x[1] + "<small>" + (solid(x[2]) ? (x[2].breakEven.base == null ? "Mức cơ sở: không hòa vốn" : "Hòa vốn " + x[2].breakEven.base + " g") : "Chưa đủ dữ liệu") + "</small>"); });
      read(st.capacity + " g", "cùng một sức ăn trên hai mặt cân", "Hai cân cùng thang 1.000 g.");
      setBeams([{ name: "Standard", r: r.standard }, { name: "Premium", r: r.premium }]);
    }
  }

  /* ---------- Vẽ lại ---------- */
  function paint() { paintRaf = 0; syncStage(); paintShell(); if (OUT[screen]) OUT[screen](); }
  function schedule() { if (!paintRaf) paintRaf = requestAnimationFrame(paint); }
  function draw() { main.innerHTML = '<div class="page page-' + screen + '">' + VIEWS[screen]() + pager() + "</div>"; turnKnobIfAny(); }
  function turnKnobIfAny() { if ($("#knob-hand")) turnKnob(simVal("price")); }
  /* Dựng lại nội dung sau một thao tác rời rạc; giữ focus, vị trí cuộn và các mục đang mở */
  function refresh() {
    var a = document.activeElement, k = a && main.contains(a) ? a.dataset.k : null, open = $$("details[open][data-d]", main).map(function (d) { return d.dataset.d; }), y = window.scrollY;
    draw(); $$("details[data-d]", main).forEach(function (d) { d.open = open.indexOf(d.dataset.d) >= 0; });
    if (OUT[screen]) OUT[screen]();
    if (k) focusKey(main, k); window.scrollTo(0, y); syncStage(); paintShell();
  }
  function focusKey(root, k) { var el = $$("[data-k]", root).filter(function (x) { return x.dataset.k === k; })[0]; if (el) el.focus({ preventScroll: true }); return !!el; }
  function later(fn, ms) { timers.push(setTimeout(fn, ms)); }
  function cleanup() { dragId = null; knob = null; scale1.svg.classList.remove("is-drag"); timers.forEach(clearTimeout); timers = []; if (paintRaf) cancelAnimationFrame(paintRaf); paintRaf = 0; }

  /* ---------- Khung chung ---------- */
  function idx() { return SBO.SCREENS.map(function (s) { return s.id; }).indexOf(screen); }
  function tagList(cls) { return SBO.SCREENS.map(function (s) { return '<li><a class="' + cls + '" href="#/' + s.id + '"' + (s.id === screen ? ' aria-current="page"' : "") + ">" + h(s.name) + "</a></li>"; }).join(""); }
  function paintShell() {
    var p = S.profile();
    setText("#notice", D.kind + ". " + S.restaurant().name + ", vé " + S.tier().name + ", hồ sơ " + p.name.toLowerCase() + (S.customized() ? " (đã chỉnh)" : "") + ".");
  }
  function paintNav() {
    $("#tags").innerHTML = tagList("tag");
    var p = SBO.next(-1), n = SBO.next(1);
    $("#stepbar").innerHTML = '<button type="button" class="step-side" data-act="step" data-by="-1"' + (p ? "" : " disabled") + '>Trước</button><button type="button" class="step-main" data-act="board" aria-haspopup="dialog"><span>' + h(SBO.SCREENS[idx()].name) + "</span><small>Bước " + (idx() + 1) + " trên " + SBO.SCREENS.length + ', chạm để chọn</small></button><button type="button" class="step-side" data-act="step" data-by="1"' + (n ? "" : " disabled") + ">Sau</button>";
    var a = $("#tags [aria-current]"), rod = $(".rod"); if (a && rod) rod.scrollLeft = Math.max(0, a.offsetLeft - 80);
  }
  function pager() {
    var p = SBO.next(-1), n = SBO.next(1);
    return '<nav class="pager" aria-label="Bước trước và sau">' + (p ? '<a class="btn btn-quiet" href="#/' + p.id + '">Trước: ' + h(p.name) + "</a>" : "<span></span>") + (n ? '<a class="btn" href="#/' + n.id + '">Tiếp: ' + h(n.name) + "</a>" : '<a class="btn" href="#/home">Về trang chủ</a>') + "</nav>";
  }
  ACTS.step = function (b) { var n = SBO.next(+b.dataset.by); if (n) SBO.go(n.id); };
  ACTS.go = function (b) { SBO.go(b.dataset.to); };
  ACTS.skip = function (b, ev) { ev.preventDefault(); main.focus(); main.scrollIntoView(); };
  ACTS.board = function () { var d = SBO.dialog({ title: "Chọn bước", className: "board", body: '<ol class="board-tags">' + tagList("tag") + "</ol>", onOpen: function (el, close) { el.addEventListener("click", function (e) { if (e.target.closest("a")) close(); }); } }); return d; };
  ACTS.concepts = function () {
    SBO.dialog({ title: "Concept khác", body: '<ul class="links">' + SBO.CONCEPTS.map(function (c) { return "<li>" + (c.id === "c" ? "<b>" + h(c.name) + "</b> (đang xem)" : '<a href="' + h(SBO.conceptUrl(c.id)) + '">' + h(c.name) + "</a>") + "</li>"; }).join("") + '<li><a href="../index.html">Trang so sánh ba concept</a></li></ul><p class="help">Hồ sơ mẫu, vé và sức ăn được mang theo. Dị ứng và sở thích tự khai thì không.</p>' });
  };
  ACTS.theme = function () { S.set({ theme: S.get().theme === "dark" ? "light" : "dark" }); };
  function onTheme(t) { var b = $("#theme-btn"); b.textContent = t === "dark" ? "Chợ sáng" : "Chợ đêm"; b.setAttribute("aria-label", t === "dark" ? "Chợ sáng, đổi sang giao diện sáng" : "Chợ đêm, đổi sang giao diện tối"); }
  function profileButtons(act, activeId) {
    return '<div class="trio">' + D.profiles.map(function (p) { return '<button type="button" class="pick" data-act="' + act + '" data-id="' + p.id + '" data-k="' + act + "-" + p.id + '" aria-pressed="' + (p.id === activeId) + '"><b>' + h(p.name) + "</b><span>" + h(p.desc) + "</span></button>"; }).join("") + "</div>";
  }
  ACTS.profile = function (b) { S.setProfile(b.dataset.id); refresh(); announce("Đã đổi hồ sơ. " + (screen === "compare" ? S.compare().title + "." : verdictLine())); };

  /* ================= 1. Trang chủ ================= */
  VIEWS.home = function () {
    return '<section class="hero"><h1>Cân sức ăn trước, mua vé buffet sau</h1><p class="lead">Cùng một tấm vé, người này đáng tiền, người kia thì không. Kéo kim tới mức bạn thường ăn. Thẻ vàng trên vành cân là điểm hòa vốn ước tính của vé. Cân chỉ so giá trị nguyên liệu, không chấm phục vụ hay không khí.</p>' +
      capCtl("store", "Bạn thường ăn được bao nhiêu?", "Mức mẫu là giả định. Hãy chọn theo bữa ăn bình thường, không phải bữa cố ăn.") +
      '<div id="home-out" class="home-out"></div><div class="row">' + btn("go", "Chọn vé để bắt đầu", "btn-main", { k: "start", html: 'data-to="restaurant"' }) + btn("go", "Xem kết quả mẫu", "btn-quiet", { k: "sample", html: 'data-to="results"' }) + "</div></section>" +
      '<section class="band"><h2>Một phần ghẹ còn bao nhiêu khi bỏ vỏ?</h2><p>Bấm vào một món. Cân nhận cả phần, rồi kim lùi về đúng phần ăn được. Khối lượng mỗi phần là giả định.</p><ul class="heap">' + heapDishes().map(function (x) {
        return '<li><button type="button" class="heap-item" data-act="heap" data-id="' + h(x.id) + '" data-k="heap-' + h(x.id) + '" aria-pressed="false">' + CDH.food(CDH.artOf(x)) + "<span>" + h(x.name) + "</span></button></li>";
      }).join("") + '</ul><div id="heap-out" class="heap-out"></div></section>' +
      '<section class="band"><h2>Đổi người, giữ nguyên tấm vé</h2><p>Bấm một hồ sơ mẫu để đặt lên cân, với vé ' + h(S.tier().name) + " " + F.money(S.tier().price) + ", tính theo cách ăn “" + h(mode(S.get().mode).name) + '”.</p><ul class="people">' + homePeople() + "</ul></section>";
  };
  function heapDishes() { return ["ghe", "tom-su", "hau", "ngao", "suon-heo", "cua"].map(function (id) { return S.dish(id); }).filter(function (x) { return x && x.portionG && x.portionG < DISH_SPAN; }); }
  function homePeople() {
    return D.profiles.map(function (p) {
      var r = E.evaluate(S.input(null, { capacity: p.capacity, allergies: p.allergies, avoid: [], likes: [], diets: [] }));
      return '<li><button type="button" class="person" data-act="home-profile" data-id="' + p.id + '" data-k="hp-' + p.id + '"><b>' + h(p.name) + "</b><span>" + h(p.desc) + "</span><strong>" + h(verdictLabel(r)) + "</strong></button></li>";
    }).join("");
  }
  function paintHeap() {
    var x = ui.heap && S.dish(ui.heap);
    $$(".heap-item", main).forEach(function (b) { b.setAttribute("aria-pressed", String(!!x && b.dataset.id === x.id)); });
    setHtml("#heap-out", x ? "<p><b>" + h(x.name) + "</b>: một phần " + x.portionG + " g" + (ui.peeled ? ", ăn được " + portionGrams(x) + " g" : "") + ".</p>" + btn("heap-off", "Trả kim về sức ăn", "btn-quiet") : "");
  }
  ACTS.heap = function (b) {
    clearTimeout(ACTS.heap.t); ui.heap = b.dataset.id; ui.peeled = SBO.reducedMotion();
    var x = S.dish(ui.heap), done = function () { ui.peeled = true; syncStage(); paintHeap(); announce(x.name + ": một phần " + x.portionG + " gam, ăn được " + portionGrams(x) + " gam."); };
    if (ui.peeled) { done(); return; }
    syncStage(); paintHeap(); ACTS.heap.t = setTimeout(done, 1100); timers.push(ACTS.heap.t);
  };
  ACTS["heap-off"] = function () { var id = ui.heap; clearTimeout(ACTS.heap.t); ui.heap = null; syncStage(); paintHeap(); focusKey(main, "heap-" + id); announce(verdictLine()); };
  OUT.home = function () {
    if (!ui.heap) clearTimeout(ACTS.heap.t); paintHeap();
    var r = S.result(), t = S.tier();
    setHtml("#home-out", "<p><b>" + h(verdictLabel(r)) + "</b> với vé " + h(t.name) + " " + F.money(r.price) + ". " + h(verdictText(r)) + (solid(r) ? " Giá trị nguyên liệu tham chiếu từ " + F.money(r.ceiling.low) + " đến " + F.money(r.ceiling.high) + "." : "") + "</p>" + (solid(r) ? "" : btn("verify", verifyLabel(r), "btn-quiet")));
  };
  ACTS["home-profile"] = function (b) { ui.heap = null; S.setProfile(b.dataset.id); syncInputs(); announce("Đã đặt hồ sơ lên cân. " + verdictLine()); };

  /* ================= 2. Nhà hàng và vé ================= */
  VIEWS.restaurant = function () {
    var st = S.get(), std = S.dishes("standard"), pre = S.dishes("premium");
    var only = function (a, b) { return a.filter(function (x) { return !SBO.by(b, x.id); }); };
    var op = only(pre, std), os = only(std, pre), t0 = D.tiers[0], t1 = D.tiers[1];
    return "<h1>Chọn nhà hàng và tấm vé</h1>" +
      '<fieldset class="field"><legend>Nhà hàng</legend><div class="duo">' + D.restaurants.map(function (r) {
        return '<label class="pick"><input type="radio" name="rest" value="' + r.id + '" data-change="rest" data-k="rest-' + r.id + '"' + (r.id === st.restaurantId ? " checked" : "") + "><b>" + h(r.name) + "</b><span>" + h(r.desc) + "</span></label>";
      }).join("") + "</div></fieldset>" +
      '<fieldset class="field"><legend>Hạng vé</legend><div class="duo tickets">' + D.tiers.map(function (t) {
        return '<label class="ticket"><input type="radio" name="tier" value="' + t.id + '" data-change="tier" data-k="tier-' + t.id + '"' + (t.id === st.tierId ? " checked" : "") + '><span class="ticket-name">' + h(t.name) + '</span><span class="ticket-price">' + F.money(t.price) + "</span><span>Giá thực trả. Niêm yết " + F.money(t.listed) + ", thuế " + Math.round(t.tax * 100) + '%.</span><span class="ticket-desc">' + h(t.desc) + " " + S.dishes(t.id).length + ' món.</span><span class="ticket-state" aria-hidden="true">' + (t.id === st.tierId ? "Đang treo trên cân" : "Chọn vé này") + "</span></label>";
      }).join("") + "</div></fieldset>" +
      '<section class="plain"><h2>Khác nhau ở món nào</h2><p>Premium đắt hơn ' + F.money(t1.price - t0.price) + ". Hai hạng có chung " + (std.length - os.length) + " món.</p>" +
      '<h3>Chỉ có ở Premium (' + op.length + ')</h3><ul class="foodline">' + op.map(foodChip).join("") + "</ul><h3>Chỉ có ở Standard (" + os.length + ')</h3>' + (os.length ? '<ul class="foodline">' + os.map(foodChip).join("") + "</ul>" : "<p>Không có món nào.</p>") + "</section>" +
      '<section class="tray" id="import"><h2>Đưa thực đơn khác lên cân</h2><p>Món được thêm vào hạng ' + h(S.tier().name) + " của " + h(S.restaurant().name) + ", chỉ trong phiên này.</p>" + importHtml() + "</section>";
  };
  function foodChip(x) { return "<li>" + food(x) + "<span>" + h(x.name) + "</span></li>"; }
  CHANGES.rest = function (el) { S.set({ restaurantId: el.value, sim: null }); ui.panDish = null; ui.preview = null; refresh(); announce("Đã chọn " + S.restaurant().name); };
  CHANGES.tier = function (el) { S.set({ tierId: el.value, sim: null }); ui.panDish = null; refresh(); announce("Đã treo thẻ giá " + S.tier().name + ", " + F.money(S.tier().price)); };

  var IMPORTS = [["manual", "Nhập tay"], ["csv", "Tệp CSV"], ["text", "Dán văn bản"], ["url", "Từ địa chỉ web"]];
  function importHtml() {
    var k = ui.imp, body;
    if (k === "manual") body = '<form data-submit="manual" novalidate>' + dishFields(ui.manual, ui.manualErr, "m") + '<button class="btn" type="submit" data-k="m-preview">Xem trước</button></form>';
    else if (k === "csv") body = '<label class="lab" for="imp-csv">Nội dung CSV</label><p class="help" id="csv-h">Dòng đầu: ten_mon,nhom,gia_kg,gram_phan. Tệp được đọc ngay trên máy bạn.</p><textarea id="imp-csv" rows="6" data-input="imp" data-k="imp" aria-describedby="csv-h" spellcheck="false">' + h(ui.impText.csv) + '</textarea><div class="row"><label class="btn btn-quiet filebtn">Chọn tệp CSV<input type="file" accept=".csv,text/csv" data-change="csv-file" data-k="csv-file"></label>' + btn("imp-sample", "Dùng CSV mẫu (có dòng lỗi)", "btn-quiet") + btn("imp-parse", "Xem trước") + "</div>";
    else if (k === "text") body = '<label class="lab" for="imp-text">Văn bản thực đơn</label><p class="help" id="text-h">Mỗi dòng một món. Bộ luật từ khóa sẽ gợi ý nhóm, ghi nhãn “AI gợi ý (mô phỏng)”, không có AI nào chạy.</p><textarea id="imp-text" rows="7" data-input="imp" data-k="imp" aria-describedby="text-h">' + h(ui.impText.text) + '</textarea><div class="row">' + btn("imp-sample", "Dùng văn bản mẫu", "btn-quiet") + btn("imp-parse", "Xem trước") + "</div>";
    else body = '<label class="lab" for="imp-url">Địa chỉ trang thực đơn</label><p class="help" id="url-h"><b>Mô phỏng:</b> trang này không gửi yêu cầu mạng nào. Bấm xem trước sẽ dùng một thực đơn mẫu có sẵn, dù bạn nhập địa chỉ gì.</p><input type="url" id="imp-url" placeholder="https://nha-hang.example/thuc-don" value="' + h(ui.impText.url) + '" data-input="imp" data-k="imp" aria-describedby="url-h url-e"><p class="err" id="url-e">' + h(ui.urlErr || "") + '</p><div class="row">' + btn("imp-parse", "Mô phỏng lấy thực đơn") + "</div>";
    return '<fieldset class="seg"><legend class="sr">Cách nhập</legend>' + IMPORTS.map(function (x) { return '<label><input type="radio" name="imp" value="' + x[0] + '" data-change="imp-kind" data-k="imp-' + x[0] + '"' + (x[0] === k ? " checked" : "") + "><span>" + x[1] + "</span></label>"; }).join("") + '</fieldset><div class="imp-body">' + body + "</div>" + previewHtml();
  }
  function previewHtml() {
    var v = ui.preview; if (!v) return "";
    return '<div class="preview" id="preview" tabindex="-1"><h3>Xem trước: ' + v.rows.length + " món đọc được" + (v.errors.length ? ", " + v.errors.length + " dòng lỗi" : "") + "</h3>" +
      (v.errors.length ? '<ul class="errs">' + v.errors.map(function (x) { return "<li><b>Dòng " + x.line + ":</b> " + h(x.text) + "</li>"; }).join("") + "</ul>" : "") +
      (v.rows.length ? '<ul class="prows">' + v.rows.map(function (x, i) {
        var d = x.dish;
        return "<li>" + food(d) + '<span class="grow"><b>' + h(d.name) + "</b><small>" + h(group(d.group)) + ", " + (d.pricePerKg ? F.money(d.pricePerKg) + "/kg" : "chưa có giá") + ", phần " + F.grams(d.portionG) + (d.label.status === "suggested" ? ". AI gợi ý (mô phỏng), cần bạn xác nhận" : "") + '</small></span><button type="button" class="mini-btn" data-act="imp-drop" data-i="' + i + '" data-k="drop-' + i + '" aria-label="Bỏ ' + h(d.name) + '">Bỏ</button></li>';
      }).join("") + "</ul>" : "<p>Không đọc được món nào. Kiểm tra lại nội dung ở trên rồi bấm xem trước.</p>") +
      (v.skipped.length ? '<details data-d="skipped"><summary>Bỏ qua ' + v.skipped.length + " dòng không phải món</summary><ul>" + v.skipped.map(function (x) { return "<li>Dòng " + x.line + ": " + h(x.text) + " (" + h(x.reason.toLowerCase()) + ")</li>"; }).join("") + "</ul></details>" : "") +
      '<div class="row">' + (v.rows.length ? btn("imp-add", "Thêm " + v.rows.length + " món", "btn-main") : "") + btn("imp-cancel", "Hủy", "btn-quiet") + "</div></div>";
  }
  function showPreview(v) { ui.preview = v; refresh(); var el = $("#preview"); if (el) { el.focus({ preventScroll: true }); el.scrollIntoView({ block: "nearest", behavior: SBO.reducedMotion() ? "auto" : "smooth" }); } announce(v.rows.length + " món đọc được, " + v.errors.length + " dòng lỗi."); }
  CHANGES["imp-kind"] = function (el) { ui.imp = el.value; ui.preview = null; ui.urlErr = ""; refresh(); };
  INPUTS.imp = function (el) { ui.impText[ui.imp] = el.value; };
  CHANGES["csv-file"] = function (el) {
    var f = el.files && el.files[0]; if (!f) return;
    if (f.size > 200000) { SBO.toast("Tệp lớn hơn 200 KB. Hãy chia nhỏ tệp rồi thử lại."); return; }
    var rd = new FileReader();
    rd.onload = function () { ui.impText.csv = String(rd.result); if (screen === "restaurant") showPreview(E.parseCsv(ui.impText.csv)); };
    rd.onerror = function () { SBO.toast("Không đọc được tệp. Bạn có thể dán nội dung vào ô bên trên."); };
    rd.readAsText(f);
  };
  ACTS["imp-sample"] = function () { ui.impText[ui.imp] = ui.imp === "csv" ? D.sampleCsv : D.sampleMenuText; ui.preview = null; refresh(); };
  ACTS["imp-parse"] = function () {
    if (ui.imp === "csv") return showPreview(E.parseCsv(ui.impText.csv));
    if (ui.imp === "text") return showPreview(E.parseText(ui.impText.text));
    ui.urlErr = /^https?:\/\/[^\s/]+\.[^\s]+/i.test(ui.impText.url.trim()) ? "" : "Địa chỉ cần bắt đầu bằng http:// hoặc https:// và có tên miền.";
    if (ui.urlErr) { ui.preview = null; refresh(); focusKey(main, "imp"); announce(ui.urlErr); } else showPreview(E.parseText(D.sampleMenuText));
  };
  ACTS["imp-drop"] = function (b) { ui.preview.rows.splice(+b.dataset.i, 1); showPreview(ui.preview); };
  ACTS["imp-cancel"] = function () { ui.preview = null; refresh(); focusKey(main, ui.imp === "manual" ? "m-preview" : "imp"); };
  ACTS["imp-add"] = function () {
    var n = ui.preview.rows.length, need = ui.preview.rows.filter(function (x) { return x.dish.label.status === "suggested"; }).length;
    ui.preview.rows.forEach(function (x) { S.addDish(x.dish); });
    ui.preview = null; ui.manual = {}; ui.manualErr = {}; refresh(); focusKey(main, "imp-" + ui.imp);
    SBO.toast("Đã thêm " + n + " món vào " + S.tier().name + "." + (need ? " " + need + " món cần bạn xác nhận nhãn." : ""), { action: "Mở thực đơn", onAction: function () { SBO.go("menu"); } });
  };
  SUBMITS.manual = function (form) {
    var r = readDish(form, true); ui.manual = r.raw; ui.manualErr = r.errors;
    if (r.bad) { ui.preview = null; refresh(); focusFirstError(main); return; }
    var nd = E.newDish(r.value); nd.portionKind = r.raw.portion ? "user" : "assumption";
    showPreview({ rows: [{ line: 1, dish: nd }], errors: [], skipped: [] });
  };

  /* ---- Biểu mẫu món, dùng ở nhập tay, thêm và sửa ---- */
  function dishFields(v, err, pre, noAuto) {
    function inp(name, label, attrs, help) { var id = pre + "-" + name, bad = err[name]; return '<div class="f"><label class="lab" for="' + id + '">' + label + '</label><input id="' + id + '" name="' + name + '" value="' + h(v[name]) + '" ' + attrs + ' data-k="' + id + '" aria-describedby="' + id + '-d"' + (bad ? ' aria-invalid="true"' : "") + '><p class="' + (bad ? "err" : "help") + '" id="' + id + '-d">' + h(bad || help) + "</p></div>"; }
    return '<div class="form">' + inp("name", "Tên món", 'type="text" maxlength="80" autocomplete="off"', "Ví dụ: Bạch tuộc nướng") +
      '<div class="f"><label class="lab" for="' + pre + '-group">Nhóm món</label><select id="' + pre + '-group" name="group" data-k="' + pre + '-group">' + (noAuto ? "" : '<option value="">Để bộ luật gợi ý (mô phỏng)</option>') + D.groups.map(function (g) { return '<option value="' + g.id + '"' + (v.group === g.id ? " selected" : "") + ">" + h(g.name) + "</option>"; }).join("") + '</select><p class="help">Món gợi ý phải được bạn xác nhận mới đưa vào phép tính.</p></div>' +
      inp("price", "Giá nguyên liệu, đồng/kg", 'type="text" inputmode="numeric" autocomplete="off"', "Để trống nếu chưa biết") + inp("portion", "Khối lượng một phần, gram", 'type="text" inputmode="numeric" autocomplete="off"', "Từ 1 đến 2.000. Món mới để trống thì dùng 60 g, là giả định") + inp("ratio", "Tỷ lệ ăn được, %", 'type="text" inputmode="numeric" autocomplete="off"', "Phần còn lại sau khi bỏ vỏ, xương") + "</div>";
  }
  function readDish(form, isNew) {
    var raw = {}, er = {}, val = {};
    ["name", "group", "price", "portion", "ratio"].forEach(function (k) { raw[k] = String(form.elements[k].value).trim(); });
    function int(k, max, msg) { var s = /^\d{1,3}([.,\s]\d{3})+$/.test(raw[k]) ? raw[k].replace(/[.,\s]/g, "") : raw[k]; if (s === "") return null; if (!/^\d+$/.test(s) || +s < 1 || +s > max) { er[k] = msg; return null; } return +s; }
    if (raw.name.length < 2) er.name = "Nhập tên món, ít nhất 2 ký tự.";
    val.name = raw.name; val.group = raw.group;
    val.pricePerKg = int("price", 1e7, "Giá phải là số nguyên dương, tối đa 10.000.000 đồng/kg.");
    val.portionG = int("portion", 2000, "Nhập số gram từ 1 đến 2.000.");
    if (!er.portion && val.portionG == null && isNew) val.portionG = 60;
    var ratio = int("ratio", 100, "Nhập tỷ lệ từ 1 đến 100."); val.edibleRatio = ratio == null ? 1 : ratio / 100;
    return { raw: raw, errors: er, value: val, bad: Object.keys(er).length > 0 };
  }
  function focusFirstError(root) { var x = $("[aria-invalid=true]", root); if (x) x.focus(); announce("Biểu mẫu có lỗi. " + ($(".err", root) ? $$(".err", root).map(function (e) { return e.textContent; }).filter(Boolean)[0] : "")); }

  /* ================= 3. Thực đơn ================= */
  function isUnverified(x) {
    var al = S.get().allergies, ids = al.length ? al : D.allergens.map(function (a) { return a.id; });
    return x.label.status === "suggested" || ids.some(function (a) { return x.allergens[a] === "chua_ro" || x.allergens[a] === "khong_biet"; });
  }
  /* Bỏ qua "món không ăn" để nhãn dị ứng không bị lý do khác che mất */
  var HIT = '<span class="kind kind-hit">Có chất bạn khai dị ứng</span>';
  function hasAllergen(x) { return E.classify(x, S.input(null, { avoid: [] })).code === "allergen"; }
  function lacksData(x) { return x.pricePerKg == null || !x.portionG || x.label.status === "suggested"; }
  function filtered() {
    var q = E.plain(ui.q.trim());
    return S.dishes().filter(function (x) { return (!q || E.plain(x.name).indexOf(q) >= 0) && (!ui.group || x.group === ui.group) && (ui.flag !== "unverified" || isUnverified(x)) && (ui.flag !== "missing" || lacksData(x)); });
  }
  VIEWS.menu = function () {
    var all = S.dishes(), nU = all.filter(isUnverified).length, nM = all.filter(lacksData).length;
    return "<h1>Đặt từng món lên cân</h1><p>Thực đơn " + h(S.tier().name) + ", " + h(S.restaurant().name) + ". Bấm “Đặt lên cân” để xem một phần cho bao nhiêu gram ăn được. Hình là minh họa.</p>" +
      '<div class="menu-tools"><div class="f grow"><label class="lab" for="q">Tìm món, gõ không dấu cũng được</label><input type="search" id="q" value="' + h(ui.q) + '" data-input="q" data-k="q" autocomplete="off"></div>' + btn("dish-new", "Thêm món") + "</div>" +
      '<div class="chips" role="group" aria-label="Lọc theo nhóm">' + [{ id: "", name: "Tất cả" }].concat(D.groups).map(function (g) { return '<button type="button" class="chip" data-act="f-group" data-id="' + g.id + '" data-k="fg-' + g.id + '" aria-pressed="' + (ui.group === g.id) + '">' + h(g.name) + "</button>"; }).join("") + "</div>" +
      '<div class="chips" role="group" aria-label="Lọc theo tình trạng dữ liệu"><button type="button" class="chip" data-act="f-flag" data-id="unverified" data-k="ff-u" aria-pressed="' + (ui.flag === "unverified") + '">Chưa xác minh (' + nU + ')</button><button type="button" class="chip" data-act="f-flag" data-id="missing" data-k="ff-m" aria-pressed="' + (ui.flag === "missing") + '">Thiếu dữ liệu (' + nM + ")</button>" + tip(S.get().allergies.length ? "Chưa xác minh: chất bạn khai dị ứng chưa được nhà hàng trả lời, hoặc nhãn món chưa được xác nhận." : "Bạn chưa khai dị ứng, nên bộ lọc này đếm món còn ít nhất một chất chưa hỏi nhà hàng.", "Chưa xác minh") + "</div>" +
      '<p id="menu-count" class="help" role="status"></p><ul class="stallgrid" id="menu-list"></ul>';
  };
  OUT.menu = function () {
    var all = S.dishes(), list = filtered(), box = $("#menu-list"), a = document.activeElement, k = box && a && box.contains(a) ? a.dataset.k : null;
    setText("#menu-count", all.length ? "Hiện " + list.length + " trên " + all.length + " món." : "");
    if (!all.length) setHtml("#menu-list", '<li class="empty"><h2>Sạp chưa có món nào</h2><p>Thêm món bằng tay, hoặc nhập cả thực đơn ở bước chọn vé.</p><div class="row">' + btn("dish-new", "Thêm món", "", { k: "empty" }) + btn("go", "Nhập thực đơn", "btn-quiet", { k: "imp", html: 'data-to="restaurant"' }) + "</div></li>");
    else if (!list.length) setHtml("#menu-list", '<li class="empty"><h2>Không thấy món nào khớp</h2><p>Thử từ khóa ngắn hơn hoặc bỏ bớt bộ lọc.</p>' + btn("f-clear", "Bỏ tìm kiếm và bộ lọc") + "</li>");
    else {
      var on = (SBO.by(all, ui.panDish) || all[0]).id;
      setHtml("#menu-list", list.map(function (x) {
        return '<li class="good' + (x.id === on ? " is-on" : "") + '">' + food(x) + '<div class="good-t"><h2>' + h(x.name) + '</h2><p class="good-p">' + (x.pricePerKg ? F.money(x.pricePerKg) + "<small>/kg" + (x.priceKind === "user" ? "" : ", giá tham chiếu") + "</small>" : "Chưa có giá") + '</p><p class="good-k">' + (x.pricePerKg ? kind(x.priceKind) : "") + (hasAllergen(x) ? HIT : "") + (x.label.status === "suggested" ? '<span class="kind kind-unv">AI gợi ý (mô phỏng)</span>' : !hasAllergen(x) && isUnverified(x) && S.get().allergies.length ? kind("unverified") : "") + '</p><div class="row"><button type="button" class="mini-btn mini-solid" data-act="weigh" data-id="' + x.id + '" data-k="w-' + x.id + '" aria-pressed="' + (x.id === on) + '" aria-label="' + (x.id === on ? "Trên cân: " : "Đặt lên cân: ") + h(x.name) + '">' + (x.id === on ? "Trên cân" : "Đặt lên cân") + '</button><button type="button" class="mini-btn" data-act="dish" data-id="' + x.id + '" data-k="d-' + x.id + '" aria-label="Chi tiết ' + h(x.name) + '">Chi tiết</button></div></div></li>';
      }).join(""));
    }
    if (k) focusKey(main, k);
  };
  INPUTS.q = function (el) { ui.q = el.value; OUT.menu(); };
  ACTS["f-group"] = function (b) { ui.group = b.dataset.id; refresh(); };
  ACTS["f-flag"] = function (b) { ui.flag = ui.flag === b.dataset.id ? "" : b.dataset.id; refresh(); };
  ACTS["f-clear"] = function () { ui.q = ui.group = ui.flag = ""; refresh(); focusKey(main, "q"); };
  ACTS.weigh = function (b) { ui.panDish = b.dataset.id; OUT.menu(); syncStage(); var x = S.dish(b.dataset.id), g = portionGrams(x); announce(x.name + ": " + (g ? g + " gam ăn được mỗi phần" : "chưa có khối lượng")); };

  /* ---- Chi tiết món ---- */
  function openDish(id, key) {
    var x = S.dish(id); if (!x) return;
    ui.panDish = id; OUT.menu && screen === "menu" && OUT.menu(); syncStage();
    openDlg = SBO.dialog({ title: x.name, className: "dish-dlg", body: dishBody(x), onOpen: null, onClose: function () { openDlg = null; if (key && screen === "menu") focusKey(main, key) || focusKey(main, "q"); } });
    openDlg.id = id;
  }
  function dishBody(x) {
    var g = portionGrams(x), p = E.portionOf(x, "base");
    var src = x.source ? "Nguồn: " + (x.source.url ? '<a href="' + h(x.source.url) + '" target="_blank" rel="noopener noreferrer">' + h(x.source.label) + "</a>" : h(x.source.label)) + ", ghi nhận " + h(x.source.observed.split("-").reverse().join("/")) + "." : x.priceKind === "user" ? "Giá do bạn nhập." : x.priceKind === "missing" ? "Chưa có giá tham chiếu nên món chưa được tính." : "Giá là giả định của bản mẫu, không có nguồn.";
    return '<div class="dish-top">' + food(x, "cut-big") + "<div><p>" + h(x.desc) + "</p><p><b>" + h(group(x.group)) + "</b></p>" + (hasAllergen(x) ? "<p>" + HIT + "</p>" : "") + "</div></div>" +
      (x.label.status === "suggested" ? '<div class="notebox"><p><b>AI gợi ý (mô phỏng):</b> nhóm “' + h(group(x.group)) + "” chưa ai xác nhận. " + (x.label.matched === false ? "Bộ luật không nhận ra tên món này. " : "") + 'Gợi ý có thể sai, hãy đối chiếu với tên món.</p><div class="row">' + btn("label-ok", "Xác nhận nhãn đúng", "", { k: "x" }) + btn("dish-edit", "Sửa nhãn", "btn-quiet", { k: "label" }) + "</div></div>" : "") +
      '<dl class="spec"><div><dt>Giá nguyên liệu</dt><dd>' + (x.pricePerKg ? "<b>" + F.money(x.pricePerKg) + "/kg</b> " + kind(x.priceKind) : kind("missing")) + "<small>" + src + "</small></dd></div><div><dt>Độ tin cậy</dt><dd>" + h(x.confidence) + "<small>Giá bán lẻ không phải giá nhà hàng mua vào.</small></dd></div>" +
      "<div><dt>Khối lượng một phần</dt><dd>" + (x.portionG ? "<b>" + F.grams(x.portionG) + "</b> " + kind(x.portionKind || "assumption") + "<small>Ăn được " + Math.round(x.edibleRatio * 100) + "%" + (x.ratioAssumed ? " (giả định)" : "") + ", còn " + (g ? g + " g" : "chưa rõ") + " sau khi làm tròn 5 g.</small>" : "Chưa có") + "</dd></div><div><dt>Giá trị tham chiếu một phần</dt><dd>" + (p ? "<b>" + F.money(p.value) + "</b><small>Ở kịch bản cơ sở.</small>" : "Chưa tính được") + "</dd></div>" +
      (x.altPricePerKg ? "<div><dt>Giá khác cần biết</dt><dd><b>" + F.money(x.altPricePerKg) + "/kg</b><small>" + h(x.altNote) + ".</small></dd></div>" : "") + "</dl>" +
      '<h3>Dị ứng: nhà hàng trả lời thế nào?</h3><p class="help">Giả lập câu trả lời của nhà hàng. “Nói không dùng” vẫn có thể nhiễm chéo trong bếp. Luôn hỏi lại trực tiếp.</p><div class="allergy">' + D.allergens.map(function (a) {
        return '<div><label for="al-' + a.id + '">' + h(a.name) + "<small>" + h(a.hint) + '</small></label><select id="al-' + a.id + '" data-change="allergen" data-id="' + h(x.id) + '" data-al="' + a.id + '" data-k="al-' + a.id + '">' + Object.keys(D.allergenStates).map(function (k) { return '<option value="' + k + '"' + (x.allergens[a.id] === k ? " selected" : "") + ">" + h(D.allergenStates[k]) + "</option>"; }).join("") + "</select></div>";
      }).join("") + '</div><div class="row dlg-foot">' + btn("dish-edit", "Sửa món", "btn-quiet", { k: "foot" }) + btn("dish-del", "Xóa khỏi " + h(S.tier().name), "btn-danger") + "</div>";
  }
  function dlgBody(html, key) { var b = openDlg && $(".sbo-dialog-body", openDlg.el); if (!b) return; b.innerHTML = html; if (key) focusKey(b, key); }
  function dlgTitle(t) { if (openDlg) $(".sbo-dialog-head h2", openDlg.el).textContent = t; }
  ACTS.dish = function (b) { openDish(b.dataset.id, b.dataset.k); };
  CHANGES.allergen = function (el) { S.setAllergen(el.dataset.id, el.dataset.al, el.value); if (screen === "menu") refresh(); announce("Đã ghi: " + E.allergenName(el.dataset.al) + ", " + D.allergenStates[el.value].toLowerCase()); };
  function countedText(id) {
    var r = S.result(); if (r.eligible.some(function (x) { return x.id === id; })) return "Món được đưa vào phép tính.";
    var out = r.excluded.filter(function (x) { return x.dish.id === id; })[0];
    return "Món chưa được tính: " + (out ? out.reason.charAt(0).toLowerCase() + out.reason.slice(1) : "không thuộc hạng vé đang chọn") + ".";
  }
  ACTS["label-ok"] = function () { var id = openDlg.id; S.confirmLabel(id); refresh(); dlgBody(dishBody(S.dish(id)), "dish-edit-foot"); SBO.toast("Đã xác nhận nhãn. " + countedText(id), { key: "label:" + id }); };
  function editHtml(v, er) { return '<form data-submit="dish-save" novalidate>' + dishFields(v, er, "e", !!openDlg.id) + (openDlg.id ? '<p class="help">Đổi tên hoặc nhóm thì xác nhận dị ứng cũ mất hiệu lực. Đổi giá thì giá được ghi là “Bạn nhập”.</p>' : "") + '<div class="row"><button type="submit" class="btn" data-k="e-save">' + (openDlg.id ? "Lưu món" : "Thêm món") + "</button>" + btn(openDlg.id ? "edit-back" : "dlg-close", "Hủy", "btn-quiet") + "</div></form>"; }
  ACTS["dish-edit"] = function () {
    var x = S.dish(openDlg.id);
    dlgTitle("Sửa món"); dlgBody(editHtml({ name: x.name, group: x.group, price: x.pricePerKg || "", portion: x.portionG || "", ratio: Math.round(x.edibleRatio * 100) }, {}), "e-name");
  };
  ACTS["edit-back"] = function () { var x = S.dish(openDlg.id); dlgTitle(x.name); dlgBody(dishBody(x), "dish-edit-foot"); };
  ACTS["dlg-close"] = function () { if (openDlg) openDlg.close(); };
  ACTS["dish-new"] = function (b) {
    var key = b.dataset.k;
    openDlg = SBO.dialog({ title: "Thêm món vào " + S.tier().name, className: "dish-dlg", body: "", onClose: function () { openDlg = null; if (screen === "menu") focusKey(main, key) || focusKey(main, "q"); } });
    openDlg.id = null; dlgBody(editHtml({ ratio: 100 }, {}), "e-name");
  };
  SUBMITS["dish-save"] = function (form) {
    var r = readDish(form, !openDlg.id), id = openDlg.id;
    if (r.bad) { dlgBody(editHtml(r.raw, r.errors)); focusFirstError(openDlg.el); return; }
    if (!id) {
      var nd = E.newDish(r.value); nd.portionKind = r.raw.portion ? "user" : "assumption"; S.addDish(nd); ui.panDish = nd.id; ui.q = ui.group = ui.flag = ""; refresh(); openDlg.close();
      SBO.toast("Đã thêm " + nd.name + "." + (nd.label.status === "suggested" ? " Nhãn nhóm cần bạn xác nhận." : "")); return;
    }
    if (r.value.portionG !== S.dish(id).portionG) r.value.portionKind = "user";
    var cleared = S.updateDish(id, r.value), x = S.dish(id); refresh(); dlgTitle(x.name); dlgBody(dishBody(x), "dish-edit-foot");
    SBO.toast(cleared ? "Đã lưu. Xác nhận dị ứng cũ đã bị xóa, cần hỏi lại nhà hàng." : "Đã lưu " + x.name + ".");
  };
  ACTS["dish-del"] = function () {
    var id = openDlg.id, x = S.dish(id), undo = S.removeDish(id); openDlg.close(); refresh();
    SBO.toast("Đã xóa " + x.name + ".", { action: "Hoàn tác", onAction: function () { undo(); refresh(); } });
  };

  /* ================= 4. Hồ sơ ================= */
  function checks(key, list, cur, scope) { return '<div class="checks">' + list.map(function (x) { return '<label class="check"><input type="checkbox" value="' + x.id + '" data-change="toggle" data-key="' + key + '" data-scope="' + scope + '" data-k="' + key + "-" + x.id + '"' + (cur.indexOf(x.id) >= 0 ? " checked" : "") + "><span><b>" + h(x.name) + "</b>" + (x.hint ? "<small>" + h(x.hint) + "</small>" : "") + "</span></label>"; }).join("") + "</div>"; }
  function modeRadios(scope, cur, extra) {
    return '<div class="modes">' + D.modes.map(function (m) { return '<label class="pick"><input type="radio" name="mode-' + scope + '" value="' + m.id + '" data-change="mode" data-scope="' + scope + '" data-k="mode-' + m.id + '"' + (m.id === cur ? " checked" : "") + "><b>" + h(m.name) + "</b>" + (extra ? extra(m) : "<span>" + h(m.desc) + "</span>") + "</label>"; }).join("") + "</div>";
  }
  function prefs(scope) {
    var likes = scope === "sim" ? simVal("likes") : S.get().likes, avoid = scope === "sim" ? simVal("avoid") : S.get().avoid, list = S.dishes(), here = function (ids) { return list.filter(function (x) { return ids.indexOf(x.id) >= 0; }).length; };
    return '<details class="fold" data-d="prefs"><summary>Món yêu thích (' + here(likes) + ") và món không ăn (" + here(avoid) + ")</summary>" + (list.length ? '<ul class="prefs">' + list.map(function (x) {
      function b(key, on, t) { return '<button type="button" class="chip" data-act="pref" data-key="' + key + '" data-id="' + h(x.id) + '" data-scope="' + scope + '" data-k="' + key + "-" + h(x.id) + '" aria-pressed="' + on + '" aria-label="' + t + ": " + h(x.name) + '">' + t + "</button>"; }
      return "<li>" + food(x) + '<span class="grow">' + h(x.name) + "</span>" + b("likes", likes.indexOf(x.id) >= 0, "Thích") + b("avoid", avoid.indexOf(x.id) >= 0, "Không ăn") + "</li>";
    }).join("") + "</ul>" : "<p>Thực đơn chưa có món nào.</p>") + "</details>";
  }
  function without(list, id) { return list.filter(function (x) { return x !== id; }); }
  ACTS.pref = function (b) {
    var key = b.dataset.key, id = b.dataset.id, other = key === "likes" ? "avoid" : "likes", p = {};
    if (b.dataset.scope === "sim") {
      var cur = simVal(key), has = cur.indexOf(id) >= 0;
      p[key] = has ? without(cur, id) : cur.concat(id); if (!has) p[other] = without(simVal(other), id); S.setSim(p);
    } else S.toggle(key, id);
    refresh(); announce(verdictLine());
  };
  CHANGES.toggle = function (el) { S.toggle(el.dataset.key, el.value); refresh(); var r = S.result(); announce(r.counts.eligible + " món dùng được, " + r.excluded.length + " món bị loại."); };
  CHANGES.mode = function (el) { if (el.dataset.scope === "sim") S.setSim({ mode: el.value }); else S.set({ mode: el.value }); refresh(); announce("Cách ăn " + mode(el.value).name + ". " + verdictLine()); };

  VIEWS.profile = function () {
    var st = S.get();
    return "<h1>Chỉnh cân theo người ăn</h1><p>Bắt đầu từ một hồ sơ mẫu rồi sửa cho giống bạn. Kim, vạch hòa vốn và thước đòn đổi ngay.</p>" +
      profileButtons("profile", S.customized() ? "" : st.profileId) + '<div class="tray">' + capCtl("store", "Bạn thường ăn được bao nhiêu?", "Mức mẫu là giả định. Tính theo gram ăn được, không gồm vỏ và xương. Bạn cũng có thể kéo kim đỏ.") + '</div><div id="prof-out" class="tally"></div>' +
      '<fieldset class="field"><legend>Bạn dị ứng với gì?</legend><p class="help">Món chưa xác minh bị loại mặc định. Thông tin này không được lưu và mất khi tải lại trang. Luôn hỏi lại nhà hàng, vì món có thể nhiễm chéo trong bếp.</p>' + checks("allergies", D.allergens, st.allergies, "store") + "</fieldset>" +
      '<fieldset class="field"><legend>Chế độ ăn</legend>' + checks("diets", D.diets, st.diets, "store") + "</fieldset>" + prefs("store") +
      '<fieldset class="field"><legend>Bạn định ăn theo cách nào?</legend>' + modeRadios("store", st.mode) + "</fieldset>";
  };
  OUT.profile = function () {
    markProfiles("profile", S.customized() ? "" : S.get().profileId);
    var r = S.result(), by = {}; r.excluded.forEach(function (x) { by[x.reason] = (by[x.reason] || 0) + 1; });
    setHtml("#prof-out", "<p><b>" + r.counts.eligible + "</b> món dùng được, <b>" + r.excluded.length + "</b> món bị loại trên " + r.counts.total + " món.</p>" + (r.excluded.length ? "<ul>" + Object.keys(by).map(function (k) { return "<li>" + h(k) + ": " + by[k] + " món</li>"; }).join("") + "</ul>" : "") + (solid(r) ? "" : "<p><b class=\"txt\">" + h(verdictLabel(r)) + ".</b> " + h(verdictText(r)) + "</p>" + btn("verify", verifyLabel(r), "btn-quiet")));
  };

  /* ================= 5. Tính toán ================= */
  function optSteps(r) {
    var n = function (codes) { return r.excluded.filter(function (x) { return codes.indexOf(x.code) >= 0; }).length; };
    var al = n(["allergen"]), av = n(["avoid"]), di = n(["diet", "diet_unknown"]), open = r.unverified.length + r.unanswered.length;
    return [
      ["Bày thực đơn ra", r.counts.total + " món của hạng " + S.tier().name],
      ["Nhấc ra món không hợp hồ sơ", al + av + di === 0 ? "Không có món nào phải loại" : [al ? al + " món có chất dị ứng" : "", av ? av + " món bạn không ăn" : "", di ? di + " món trái chế độ ăn" : ""].filter(Boolean).join(", ")],
      ["Để riêng món chưa rõ", (S.get().allergies.length ? open + " món chưa xác minh dị ứng, " : "Bạn chưa khai dị ứng, ") + r.missing.length + " món thiếu dữ liệu hoặc nhãn"],
      ["Cân qua ba kịch bản", r.counts.eligible + " món, mức thận trọng, cơ sở và lạc quan"],
      ["Tìm điểm hòa vốn", "Dò từ 0 đến " + SET.curveMax + " g, mỗi nấc " + SET.step + " g"],
      ["Ghép thực đơn", solid(r) ? "Cách ăn " + mode(r.mode).name.toLowerCase() + ": " + r.menu.portions + " phần, " + r.menu.grams + " g" : r.known ? "Dừng lại: chưa có món nào tính được" : "Dừng lại: thông tin còn thiếu có thể làm đổi kết luận"]
    ];
  }
  VIEWS.optimize = function () {
    return '<h1>Đang cân tấm vé</h1><p>Mô phỏng trên trình duyệt, không có AI chạy. Các con số dưới đây lấy từ phép tính thật của bản mẫu.</p><ol class="steps" id="steps">' + optSteps(S.result()).map(function (x) { return "<li><b>" + h(x[0]) + "</b><span>" + h(x[1]) + "</span></li>"; }).join("") + '</ol><div class="row" id="opt-act"></div>';
  };
  OUT.optimize = function () {
    var li = $$("#steps li"), done = ui.step >= li.length;
    li.forEach(function (x, i) { x.className = i < ui.step ? "is-done" : i === ui.step ? "is-now" : ""; });
    setText("main h1", done ? "Đã cân xong" : "Đang cân tấm vé");
    var box = $("#opt-act"); if (!box || box.dataset.done === String(done)) return;
    var had = box.contains(document.activeElement); box.dataset.done = String(done);
    box.innerHTML = (done ? btn("go", "Xem kết quả", "btn-main", { k: "res", html: 'data-to="results"' }) + btn("reweigh", "Cân lại", "btn-quiet") : btn("opt-skip", "Xem kết quả ngay", "btn-main")) + btn("go", "Quay lại chỉnh hồ sơ", "btn-quiet", { k: "prof", html: 'data-to="profile"' });
    if (had) focusKey(box, done ? "go-res" : "opt-skip");
    if (done) announce("Đã cân xong. Có thể xem kết quả.");
  };
  function runSteps() {
    var n = optSteps(S.result()).length; ui.step = 0;
    if (SBO.reducedMotion()) { ui.step = n; OUT.optimize(); syncStage(true); return; }
    OUT.optimize(); syncStage();
    for (var i = 1; i <= n; i++) later(function () { ui.step++; OUT.optimize(); syncStage(); }, i * 430);
  }
  ACTS["opt-skip"] = function () { cleanup(); ui.step = optSteps(S.result()).length; SBO.go("results"); };
  ACTS.reweigh = function () { cleanup(); runSteps(); };

  /* ================= 6. Kết quả ================= */
  function qList(tier) {
    var qs = S.questions(tier);
    return '<ol class="asks">' + qs.map(function (q, i) { return '<li><p class="ask" id="ask-' + i + '">' + h(q.text) + "</p><p class=\"help\">Ưu tiên " + h(q.priority.toLowerCase()) + ". " + h(q.why) + '</p><button type="button" class="mini-btn" data-act="copy" data-for="ask-' + i + '" data-k="copy-' + i + '" aria-label="Sao chép câu hỏi ' + (i + 1) + '">Sao chép</button></li>'; }).join("") + '</ol><div class="row">' + btn("copy-all", "Sao chép tất cả câu hỏi", "btn-quiet") + "</div>";
  }
  function excludedHtml(r) {
    return r.excluded.length ? '<details class="fold" data-d="excluded"><summary>Món không được tính (' + r.excluded.length + ')</summary><ul class="prows">' + r.excluded.map(function (x) { return "<li>" + food(x.dish) + '<span class="grow"><b>' + h(x.dish.name) + "</b><small>" + h(x.reason) + "</small></span>" + (x.cls === "B" || x.cls === "K" ? kind("unverified") : "") + "</li>"; }).join("") + "</ul></details>" : "<p>Không món nào bị loại.</p>";
  }
  function sourcesHtml(r) {
    var used = solid(r) ? r.menu.items.map(function (x) { return x.dish; }) : [];
    return '<details class="fold" data-d="src"><summary>Nguồn và giả định</summary><p class="kinds">' + kind("sourced") + " giá có trang tham chiếu. " + kind("assumption") + " con số bản mẫu tự đặt. " + kind("user") + " số bạn gõ vào. " + kind("unverified") + " chưa có câu trả lời.</p>" +
      (used.length ? "<ul>" + used.map(function (x) { return "<li>" + h(x.name) + ": " + (x.pricePerKg ? F.money(x.pricePerKg) + "/kg" : "chưa có giá") + ", " + (x.source ? h(x.source.label) + " (" + h(x.source.observed.split("-").reverse().join("/")) + ")" : KINDS[x.priceKind][1].toLowerCase()) + ".</li>"; }).join("") + "</ul>" : "") + "<h3>Giả định đang dùng</h3><ul>" + D.assumptions.map(function (a) { return "<li>" + h(a.text) + ' <small>(' + h(a.ref) + ")</small></li>"; }).join("") + "</ul></details>";
  }
  /* Chọn phong cách ăn. Có cả ở trang chưa đủ dữ liệu, vì phong cách kia có thể đã kết luận được */
  function styleField(r) {
    var first = D.modes[0], best = r.modes[first.id].value;
    return '<fieldset class="field"><legend>Bạn định ăn theo cách nào?</legend>' + modeRadios("store", r.mode, function (md) { var v = r.modes[md.id]; return "<span>Kết luận: " + h(v.verdict.label) + "</span>" + (v.known ? "<span>" + F.money(v.value) + ", " + v.grams + " g, " + v.portions + " phần</span><span>So với giá vé: " + F.signed(F.gap(r.price, v.value)) + "</span>" + (md === first ? "" : "<span>So với " + h(first.name.toLowerCase()) + ": " + F.signed(F.gap(best, v.value)) + "</span>") : ""); }) + '<p class="help">Mỗi cách ăn có kết luận riêng. Đổi cách ăn thì kim, vạch hòa vốn và mọi con số trong trang đổi theo.</p></fieldset>';
  }
  VIEWS.results = function () {
    var r = S.result(), t = S.tier(), c = r.ceiling, m = r.menu, b = r.breakEven, s = r.sensitivity;
    var head = '<div class="signboard"><h1><span>Vé ' + h(t.name) + " " + F.money(r.price) + ", ăn theo cách “" + h(mode(r.mode).name) + "”</span> <strong>" + h(verdictLabel(r)) + "</strong></h1><p>" + h(verdictText(r)) + "</p>" + (r.near && solid(r) ? '<p class="near"><b>Sát ngưỡng.</b> Có kịch bản chỉ lệch giá vé trong khoảng 5%, nên một thay đổi nhỏ cũng có thể đổi kết luận.</p>' : "") + "</div>";
    if (!solid(r)) return head + '<section class="plain"><h2>Vì sao cân chưa trả lời</h2><ul class="reasons">' + reasonsOf(r).map(function (x) { return "<li>" + h(x) + "</li>"; }).join("") + "</ul><p>Vì vậy trang này không đưa ra giá trị, khoảng hay điểm hòa vốn.</p>" + '<div class="row">' + btn("verify", verifyLabel(r), "btn-main") + "</div></section>" + (r.choosable ? styleField(r) : "") + '<section class="tray"><h2>Hỏi nhà hàng trước khi mua</h2>' + qList() + "</section>" + excludedHtml(r) + sourcesHtml(r);
    return head + '<dl class="figures"><div><dt>Giá vé thực trả</dt><dd>' + F.money(r.price) + '</dd></div><div class="fig-main"><dt>Giá trị nguyên liệu tham chiếu, mức cơ sở</dt><dd>' + F.money(c.base) + "</dd></div><div><dt>Khoảng thận trọng đến lạc quan</dt><dd>" + F.money(c.low) + " – " + F.money(c.high) + '</dd></div></dl><p class="help">Khoảng này không phải xác suất. Giá trị ước tính làm tròn tới nghìn đồng.</p>' +
      '<section class="plain"><h2>Thực đơn đề xuất trong ' + r.capacity + " g</h2>" + (m.warning ? '<p class="notebox">' + h(m.warning) + "</p>" : "") +
      (m.items.length ? '<table class="bill"><thead><tr><th scope="col">Món</th><th scope="col">Phần</th><th scope="col">Ăn được</th><th scope="col">Giá trị</th></tr></thead><tbody>' + m.items.map(function (x) { return '<tr><th scope="row"><div class="bill-dish">' + food(x.dish) + "<span>" + h(x.dish.name) + " " + kind(x.dish.priceKind) + "</span></div></th><td>" + x.portions + "</td><td>" + F.grams(x.grams) + "</td><td>" + F.money(x.value) + "</td></tr>"; }).join("") + '</tbody><tfoot><tr><th scope="row">Cộng</th><td>' + m.portions + "</td><td>" + F.grams(m.grams) + "</td><td>" + F.money(m.value) + "</td></tr></tfoot></table>" : "<p>Không ghép được món nào với hồ sơ này.</p>") + "</section>" +
      styleField(r) +
      '<section class="plain"><h2>Vì sao ra kết luận này</h2><ul class="reasons"><li>' + r.passed + " trên 3 kịch bản đạt giá vé " + F.money(r.price) + ". " + h(verdictText(r)) + "</li>" + (m.items[0] ? "<li>Món góp nhiều giá trị nhất là " + h(m.items[0].dish.name) + ": " + F.money(m.items[0].value) + " trong " + F.grams(m.items[0].grams) + ".</li>" : "") + "<li>" + r.counts.eligible + " trên " + r.counts.total + " món được đưa lên cân.</li></ul>" +
      '<h3>Điểm hòa vốn theo từng kịch bản</h3><dl class="spec"><div><dt>Thận trọng</dt><dd>' + beText(b.low) + "</dd></div><div><dt>Cơ sở</dt><dd>" + beText(b.base) + "</dd></div><div><dt>Lạc quan</dt><dd>" + beText(b.high) + '</dd></div></dl><p class="help">Khoảng đang xét là 0 đến ' + SET.curveMax + " g. Đây là mốc để đọc vé, không phải mục tiêu để ăn thêm.</p>" +
      "<h3>Nếu giá nguyên liệu khác đi</h3><ul class=\"reasons\">" + (s.downTo ? "<li>Mọi giá cùng thay đổi " + F.pct(s.downPct) + " thì kết luận thành “" + h(s.downTo.label) + "”.</li>" : "") + (s.upTo && s.upPct != null ? "<li>Mọi giá cùng thay đổi " + F.pct(s.upPct) + " thì kết luận thành “" + h(s.upTo.label) + "”.</li>" : "") + (!s.downTo && s.upPct == null ? "<li>Chưa có món nào để thử thay đổi giá.</li>" : "") + "</ul></section>" +
      '<section class="tray"><h2>Hỏi nhà hàng trước khi mua</h2>' + qList() + "</section>" + excludedHtml(r) +
      (r.missing.length ? '<section class="plain"><h2>Còn thiếu dữ liệu</h2><p>' + r.missing.map(function (x) { return h(x.name); }).join(", ") + ". Các món này không góp vào con số nào ở trên.</p>" + btn("verify-missing", "Bổ sung trong thực đơn", "btn-quiet") + "</section>" : "") + sourcesHtml(r);
  };
  ACTS.verify = function (b) { if (b.dataset.tier && b.dataset.tier !== S.get().tierId) S.set({ tierId: b.dataset.tier }); ui.flag = "flag" in b.dataset ? b.dataset.flag : blockFlag(S.result()); ui.panDish = null; ui.q = ui.group = ""; SBO.go("menu"); };
  ACTS["verify-missing"] = function () { ui.flag = "missing"; ui.q = ui.group = ""; SBO.go("menu"); };
  function copyText(text, el) {
    function fallback() {
      var ok = false;
      try { var sel = window.getSelection(), rg = document.createRange(); rg.selectNodeContents(el); sel.removeAllRanges(); sel.addRange(rg); ok = document.execCommand("copy"); } catch (e) { ok = false; }
      SBO.toast(ok ? "Đã sao chép." : "Trình duyệt chặn sao chép. Văn bản đã được bôi chọn, hãy bấm Cmd+C hoặc Ctrl+C.");
    }
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(function () { SBO.toast("Đã sao chép.", { key: "copy" }); }, fallback); else fallback();
  }
  ACTS.copy = function (b) { var el = document.getElementById(b.dataset.for); copyText(el.textContent, el); };
  ACTS["copy-all"] = function () { copyText(S.questions().map(function (q, i) { return i + 1 + ". " + q.text; }).join("\n"), $(".asks")); };

  /* ================= 7. Thử thay đổi ================= */
  function knobSvg() {
    var t = ""; for (var i = 0; i <= 10; i++) t += '<path d="M60 7 V15" transform="rotate(' + (i * 27 - 135) + ' 60 60)"/>';
    return '<div class="knob" id="knob" aria-hidden="true"><svg viewBox="0 0 120 120"><g class="knob-ticks">' + t + '</g><circle class="knob-base" cx="60" cy="63" r="41"/><circle class="knob-top" cx="60" cy="60" r="39"/><g id="knob-hand"><path class="knob-grip" d="M51 24 H69 V96 H51Z"/><path class="knob-mark" d="M57 24 H63 V48 H57Z"/></g></svg></div>';
  }
  function triedId() { var s = S.sim(), p = s.tried && SBO.by(D.profiles, s.tried); var al = simVal("allergies"); return p && simVal("capacity") === p.capacity && p.allergies.every(function (x) { return al.indexOf(x) >= 0; }) ? p.id : ""; }
  VIEWS.whatif = function () {
    return "<h1>Thử thay đổi, xem kim lệch đi đâu</h1><p>Kim mờ và vạch nét đứt là hồ sơ hiện tại. Kim đỏ và thẻ vàng là phương án đang thử.</p>" +
      '<div class="field"><h2 class="legendish">Thử như một người khác</h2>' + profileButtons("sim-profile", triedId()) + '<p class="help">Lấy sức ăn và dị ứng của hồ sơ đó. Dị ứng bạn đã khai luôn được giữ; chế độ ăn và sở thích của bạn không đổi.</p></div>' +
      '<div class="tray panel">' + capCtl("sim", "Sức ăn thử") + '<div class="with-knob">' + knobSvg() + priceCtl() + "</div>" +
      '<fieldset class="lever"><legend>Cách ăn, mỗi cách có kết luận riêng</legend><div class="lever-slot" data-pos="' + D.modes.map(function (m) { return m.id; }).indexOf(simVal("mode")) + '"><i class="lever-grip" aria-hidden="true"></i>' + D.modes.map(function (m) { return '<label><input type="radio" name="mode-sim" value="' + m.id + '" data-change="mode" data-scope="sim" data-k="mode-' + m.id + '"' + (m.id === simVal("mode") ? " checked" : "") + "><span>" + h(m.name) + "</span></label>"; }).join("") + "</div></fieldset>" +
      '<label class="flip"><input type="checkbox" role="switch" data-change="precooked" data-k="precooked"' + (simVal("precooked") ? " checked" : "") + '><i aria-hidden="true"></i><span><b>Ghẹ, cua là hàng hấp sẵn</b><small>Dùng giá hàng hấp sẵn thay cho giá hàng sống.</small></span></label></div>' +
      '<section id="sim-out" class="plain"></section><div class="row">' + btn("sim-apply", "Áp dụng vào hồ sơ", "btn-main") + btn("sim-reset", "Đặt lại", "btn-quiet") + '</div><p class="help">Áp dụng sẽ ghi sức ăn, sở thích và cách ăn vào hồ sơ của phiên này. Dị ứng của người đang thử được thêm vào, dị ứng bạn đã khai không bị gỡ. Chế độ ăn giữ nguyên. Giá vé và loại hàng ghẹ, cua không được áp dụng.</p>' + prefs("sim");
  };
  function pair(name, a, b) { return '<tr' + (a === b ? "" : ' class="is-diff"') + '><th scope="row">' + name + "</th><td>" + a + "</td><td>" + b + (a === b ? "" : '<span class="sr"> (đã đổi)</span>') + "</td></tr>"; }
  OUT.whatif = function () {
    markProfiles("sim-profile", triedId());
    var a = S.result(), b = S.simResult(), no = "Chưa đưa ra", v = function (r, fn) { return solid(r) ? fn(r) : no; };
    var ids = function (r) { return solid(r) ? r.menu.items : []; }, ia = ids(a), ib = ids(b);
    var has = function (l, x) { return l.some(function (y) { return y.dish.id === x.dish.id; }); };
    var added = ib.filter(function (x) { return !has(ia, x); }), gone = ia.filter(function (x) { return !has(ib, x); });
    setHtml("#sim-out", '<h2>Trước và sau</h2><table class="duel"><thead><tr><td></td><th scope="col">Trước</th><th scope="col">Sau</th></tr></thead><tbody>' +
      pair("Kết luận", h(verdictLabel(a)) + (a.near && solid(a) ? " (sát ngưỡng)" : ""), h(verdictLabel(b)) + (b.near && solid(b) ? " (sát ngưỡng)" : "")) + pair("Dị ứng đang tính", h(allergyNames(a.input.allergies)), h(allergyNames(b.input.allergies))) + pair("Sức ăn", F.grams(a.capacity), F.grams(b.capacity)) + pair("Giá vé", F.money(a.price), F.money(b.price)) +
      pair("Giá trị tham chiếu cơ sở", v(a, function (r) { return F.money(r.ceiling.base); }), v(b, function (r) { return F.money(r.ceiling.base); })) +
      pair("Khoảng", v(a, function (r) { return F.moneyK(r.ceiling.low) + " – " + F.moneyK(r.ceiling.high); }), v(b, function (r) { return F.moneyK(r.ceiling.low) + " – " + F.moneyK(r.ceiling.high); })) +
      pair("Hòa vốn cơ sở", v(a, function (r) { return beText(r.breakEven.base); }), v(b, function (r) { return beText(r.breakEven.base); })) +
      pair("Thực đơn", v(a, function (r) { return h(mode(r.mode).name) + ", " + F.money(r.menu.value); }), v(b, function (r) { return h(mode(r.mode).name) + ", " + F.money(r.menu.value); })) + pair("Món dùng được", a.counts.eligible, b.counts.eligible) + "</tbody></table>" + (solid(b) ? "" : "<p>" + h(verdictLabel(b)) + ". Sức ăn và giá vé vẫn chỉnh được.</p>" + btn("verify", verifyLabel(b), "btn-quiet", { html: 'data-flag="' + blockFlag(b) + '"' })) +
      (solid(b) ? (added.length ? '<h3>Món mới lên đĩa</h3><ul class="foodline">' + added.map(function (x) { return foodChip(x.dish); }).join("") + "</ul>" : "") + (gone.length ? '<h3>Món rời đĩa</h3><ul class="foodline is-gone">' + gone.map(function (x) { return foodChip(x.dish); }).join("") + "</ul>" : "") + (!added.length && !gone.length ? '<p class="help">Danh sách món không đổi, chỉ có thể khác số phần.</p>' : "") : '<ul class="reasons">' + reasonsOf(b).map(function (x) { return "<li>" + h(x) + "</li>"; }).join("") + "</ul>"));
  };
  ACTS["sim-profile"] = function (b) {
    var p = SBO.by(D.profiles, b.dataset.id);
    var mine = S.get().allergies;
    /* Dị ứng đã khai luôn được giữ trong mọi phương án thử (D-16) */
    S.setSim({ capacity: p.capacity, allergies: mine.concat(p.allergies.filter(function (x) { return mine.indexOf(x) < 0; })), tried: p.id }); refresh(); announce("Thử như hồ sơ " + p.name + ". " + verdictLine());
  };
  CHANGES.precooked = function (el) { S.setSim({ precooked: el.checked }); announce(verdictLine()); };
  ACTS["sim-reset"] = function () { S.resetSim(); refresh(); SBO.toast("Đã đặt lại về hồ sơ hiện tại.", { key: "sim" }); announce(verdictLine()); };
  ACTS["sim-apply"] = function () {
    var s = S.sim(), mine = S.get().allergies.slice(), adds = (s.allergies || []).filter(function (x) { return mine.indexOf(x) < 0; });
    var same = function (x, y) { return Array.isArray(x) ? String(x.slice().sort()) === String(y.slice().sort()) : x === y; };
    var keys = ["capacity", "likes", "avoid", "mode"].filter(function (k) { return k in s && !same(s[k], S.get()[k]); }).concat(adds);
    if (!keys.length) { SBO.toast("Chưa có gì để áp dụng vào hồ sơ. Giá vé và loại hàng chỉ dùng để thử."); return; }
    /* Dị ứng chỉ được thêm vào hồ sơ, không bao giờ bị gỡ khi áp dụng một phương án thử */
    var p = SBO.by(D.profiles, triedId()), all = mine.concat(adds);
    S.applySim(); if (adds.length) S.set({ allergies: all }); if (p && same(all, p.allergies)) S.set({ profileId: p.id });
    refresh(); SBO.toast("Đã áp dụng vào hồ sơ. Dị ứng đang tính: " + allergyNames(all).toLowerCase() + ". Chế độ ăn giữ nguyên, giá vé và loại hàng trở về như cũ.", { key: "sim" }); announce(verdictLine());
  };

  /* ================= 8. So sánh ================= */
  VIEWS.compare = function () {
    var c = S.compare(), a = c.standard, b = c.premium, st = S.get(), no = "Chưa đưa ra", v = function (r, fn) { return solid(r) ? fn(r) : no; };
    var std = S.dishes("standard"), pre = S.dishes("premium"), only = function (x, y) { return x.filter(function (d) { return !SBO.by(y, d.id); }); };
    function tr(n, fn) { return '<tr><th scope="row">' + n + "</th><td>" + fn(a, "standard") + "</td><td>" + fn(b, "premium") + "</td></tr>"; }
    var both = solid(a) && solid(b), short = solid(a) ? "Premium" : "Standard";
    var dishLine = function (l) { return l.length ? '<ul class="foodline">' + l.map(foodChip).join("") + "</ul>" : "<p>Không có món nào.</p>"; };
    return "<h1>Hai hạng vé, hai mặt cân</h1><p>Cùng một người ăn, " + st.capacity + ' g. Kim giống nhau, chỉ vạch hòa vốn đổi chỗ.</p><div class="signboard sign-sm"><h2>' + h(c.title) + "</h2><p>" + h(c.text) + "</p></div>" +
      '<table class="duel"><thead><tr><td></td><th scope="col">Standard</th><th scope="col">Premium</th></tr></thead><tbody>' +
      tr("Giá thực trả", function (r) { return "<b>" + F.money(r.price) + "</b>"; }) + tr("Kết luận", function (r) { return "<b>" + h(verdictLabel(r)) + "</b>" + (r.near && solid(r) ? " (sát ngưỡng)" : ""); }) + tr("Giá trị tham chiếu cơ sở", function (r) { return v(r, function (x) { return F.money(x.ceiling.base); }); }) +
      tr("Khoảng", function (r) { return v(r, function (x) { return F.moneyK(x.ceiling.low) + " – " + F.moneyK(x.ceiling.high); }); }) + tr("Hòa vốn cơ sở", function (r) { return v(r, function (x) { return beText(x.breakEven.base); }); }) + tr("Cơ sở so với giá vé", function (r, k) { return solid(r) ? F.signed(c.margins[k]) : no; }) + tr("Món dùng được", function (r) { return r.counts.eligible + " trên " + r.counts.total; }) + "</tbody></table>" +
      (both ? '<p class="swap">Từ Standard lên Premium: giá vé <b>' + F.signed(c.priceDiff) + "</b>, giá trị tham chiếu cơ sở <b>" + F.signed(c.valueGap) + "</b>.</p>" : "<p>Khi một hạng chưa đủ dữ liệu, trang không tính chênh lệch giá trị. Giá vé chênh " + F.signed(c.priceDiff) + '.</p><div class="row">' + btn("ask-tier", "Xem câu hỏi cho hạng " + short, "", { html: 'data-tier="' + short.toLowerCase() + '"' }) + btn("verify", verifyLabel(solid(a) ? b : a) + " hạng " + short, "btn-quiet", { html: 'data-tier="' + short.toLowerCase() + '"' }) + "</div>") +
      '<section class="tray"><h2>Thử các trường hợp khác</h2>' + profileButtons("profile", S.customized() ? "" : st.profileId) + '<div class="chips" role="group" aria-label="Nhà hàng">' + D.restaurants.map(function (r) { return '<button type="button" class="chip" data-act="rest" data-id="' + r.id + '" data-k="r-' + r.id + '" aria-pressed="' + (r.id === st.restaurantId) + '">' + h(r.name) + "</button>"; }).join("") + '</div><p class="help">Chọn “Nhà hàng Mẫu 2” cùng hồ sơ dị ứng để xem trường hợp chưa đủ dữ liệu.</p></section>' +
      '<section class="plain"><h2>Khác nhau ở món nào</h2><h3>Chỉ có ở Premium</h3>' + dishLine(only(pre, std)) + "<h3>Chỉ có ở Standard</h3>" + dishLine(only(std, pre)) + "</section>";
  };
  ACTS["ask-tier"] = function (b) { if (b.dataset.tier !== S.get().tierId) S.set({ tierId: b.dataset.tier }); SBO.go("results"); };
  ACTS.rest = function (b) { S.set({ restaurantId: b.dataset.id, sim: null }); ui.panDish = null; refresh(); announce(S.compare().title + "."); };

  /* ================= Sự kiện: gắn một lần ================= */
  document.addEventListener("click", function (ev) { var b = ev.target.closest ? ev.target.closest("[data-act]") : null; if (b && !b.disabled && ACTS[b.dataset.act]) ACTS[b.dataset.act](b, ev); });
  document.addEventListener("input", function (ev) { var fm = ev.target.closest && ev.target.closest("[data-submit=manual]"); if (fm && ev.target.name) ui.manual[ev.target.name] = ev.target.value; });
  document.addEventListener("input", function (ev) { var k = ev.target.dataset && ev.target.dataset.input; if (k && INPUTS[k]) INPUTS[k](ev.target); });
  document.addEventListener("change", function (ev) { var k = ev.target.dataset && ev.target.dataset.change; if (k && CHANGES[k]) CHANGES[k](ev.target); });
  document.addEventListener("submit", function (ev) { ev.preventDefault(); var k = ev.target.dataset.submit; if (k && SUBMITS[k]) SUBMITS[k](ev.target); });

  /* Kéo kim. Chuột: cả mặt cân. Chạm: chỉ chính cây kim, để phần còn lại vẫn cuộn trang. */
  function scope() { return screen === "whatif" ? "sim" : "store"; }
  function dragTo(ev, first) {
    var g = scale1.gramsAt(ev, true); if (g == null) return;
    var cur = scope() === "sim" ? simVal("capacity") : S.get().capacity;
    /* Mặt cân là vòng kín. Ngoài vùng 150–800 g: lần bấm đầu chọn đầu gần điểm bấm, khi đang kéo thì giữ đầu gần giá trị hiện tại */
    if (g > SET.maxCapacity || g < SET.minCapacity) g = (first ? g > SET.maxCapacity && g <= 975 : cur > 475) ? SET.maxCapacity : SET.minCapacity;
    if (clampCap(g) !== cur) writeCap(scope(), g);
  }
  function canDrag() { return scale1.svg.classList.contains("can-drag") && !isMini; }
  scale1.svg.addEventListener("pointerdown", function (ev) {
    if (!canDrag() || ev.button > 0) return;
    if (ev.pointerType === "touch" && !ev.target.classList.contains("d-needle-hit")) return;
    if (scale1.gramsAt(ev) == null) return;
    dragId = ev.pointerId; scale1.svg.setPointerCapture(dragId); scale1.svg.classList.add("is-drag"); ev.preventDefault(); dragTo(ev, true);
  });
  scale1.svg.addEventListener("pointermove", function (ev) { if (ev.pointerId === dragId) dragTo(ev); });
  function endDrag(ev) { if (ev.pointerId !== dragId) return; dragId = null; scale1.svg.classList.remove("is-drag"); announce(verdictLine()); }
  scale1.svg.addEventListener("pointerup", endDrag); scale1.svg.addEventListener("pointercancel", endDrag);
  $(".d-needle-hit", scale1.svg).addEventListener("touchstart", function (ev) { if (canDrag()) ev.preventDefault(); }, { passive: false });

  /* Núm giá: xoay tương đối, không nhảy giá trị khi vừa chạm */
  function knobAngle(ev, el) { var r = el.getBoundingClientRect(); return Math.atan2(ev.clientY - r.top - r.height / 2, ev.clientX - r.left - r.width / 2) * 180 / Math.PI; }
  document.addEventListener("pointerdown", function (ev) { var k = ev.target.closest ? ev.target.closest("#knob") : null; if (!k || ev.button > 0) return; knob = { el: k, id: ev.pointerId, a: knobAngle(ev, k), v: simVal("price") }; k.setPointerCapture(ev.pointerId); ev.preventDefault(); });
  document.addEventListener("pointermove", function (ev) {
    if (!knob || ev.pointerId !== knob.id) return;
    var a = knobAngle(ev, knob.el), d = a - knob.a; if (d > 180) d -= 360; if (d < -180) d += 360; knob.a = a;
    knob.v = Math.max(SET.minPrice, Math.min(SET.maxPrice, knob.v + d / 270 * (SET.maxPrice - SET.minPrice))); writePrice(knob.v);
  });
  function endKnob(ev) { if (knob && ev.pointerId === knob.id) { knob = null; announce(verdictLine()); } }
  document.addEventListener("pointerup", endKnob); document.addEventListener("pointercancel", endKnob);

  /* Dưới 1000px: khi cân đã cuộn qua, chính chiếc cân đó thu nhỏ và ghim ở mép trên */
  function checkMini() {
    var on = window.innerWidth < 1000 && stage.getBoundingClientRect().bottom < 100;
    if (on === isMini) return; isMini = on;
    stage.style.height = on ? stage.offsetHeight + "px" : ""; stage.classList.toggle("is-mini", on);
  }
  window.addEventListener("scroll", checkMini, { passive: true });
  window.addEventListener("resize", function () { if (isMini) { isMini = false; stage.style.height = ""; stage.classList.remove("is-mini"); } checkMini(); });

  S.subscribe(function (st, keys) { if (keys.length === 1 && keys[0] === "theme") return; schedule(); });
  var booted = false;
  SBO.start({
    concept: "c", onTheme: onTheme,
    render: function (id) {
      cleanup(); openDlg = null; screen = id; ui.heap = null; document.documentElement.dataset.screen = id; if (id === "optimize") ui.step = 0;
      draw(); if (OUT[id]) OUT[id](); paintNav(); paintShell(); syncStage(!booted && id !== "home"); booted = true;
      if (id === "optimize") runSteps();
      checkMini();
    }
  });
})();
