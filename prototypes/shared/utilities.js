/* Trạng thái phiên, điều hướng, dialog, tooltip, cầu nối portal và tự kiểm tra.
   Trạng thái chỉ nằm trong bộ nhớ của trang: không cookie, localStorage hay sessionStorage.
   Dị ứng người dùng tự khai không bao giờ được đưa vào URL hoặc postMessage. */
(function () {
  "use strict";
  var SBO = (window.SBO = window.SBO || {}), D = SBO.data;

  SBO.errors = [];
  /* Bỏ ?query và #hash khỏi tên file: lỗi của trình duyệt mang URL của trang, nếu giữ hash thì "@home" bị đọc nhầm thành tên file */
  function record(text) { SBO.errors.push({ text: text, screen: SBO.screen ? SBO.screen() : "", width: window.innerWidth }); report(); }
  window.addEventListener("error", function (e) { record(String(e.message) + " @" + String(e.filename || "").split(/[?#]/)[0].split("/").pop() + ":" + e.lineno); });
  window.addEventListener("unhandledrejection", function (e) { record("Promise: " + String(e.reason)); });

  /* ---- Định dạng ---- */
  var nf = new Intl.NumberFormat("vi-VN");
  SBO.fmt = {
    num: function (n) { return nf.format(Math.round(n)); },
    /* Tiền ước tính làm tròn tới nghìn đồng; so sánh luôn dùng số chưa làm tròn */
    money: function (n) { return nf.format(Math.round(n / 1000) * 1000) + "đ"; },
    moneyK: function (n) { return nf.format(Math.round(n / 1000)) + "k"; },
    /* Chênh lệch để hiển thị: trừ hai số đã làm tròn, để người đọc tự trừ cũng ra đúng số đó */
    gap: function (from, to) { return (Math.round(to / 1000) - Math.round(from / 1000)) * 1000; },
    signed: function (n) { return (n >= 0 ? "+" : "−") + SBO.fmt.money(Math.abs(n)); },
    grams: function (n) { return nf.format(Math.round(n)) + " g"; },
    pct: function (n) { return (n >= 0 ? "+" : "−") + nf.format(Math.round(Math.abs(n))) + "%"; }
  };
  SBO.esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
  SBO.reducedMotion = function () { return window.matchMedia("(prefers-reduced-motion: reduce)").matches; };
  SBO.by = function (list, id) { return list.filter(function (x) { return x.id === id; })[0] || null; };

  /* ---- Store ---- */
  function clone(x) { return JSON.parse(JSON.stringify(x)); }
  function freshMenus() {
    var out = {};
    D.restaurants.forEach(function (r) {
      var dishes = clone(D.dishes);
      if (!r.askedAllergens) dishes.forEach(function (x) { for (var a in x.allergens) if (x.allergens[a] === "khong_ghi_nhan") x.allergens[a] = "chua_ro"; });
      out[r.id] = { dishes: dishes, standard: D.tiers[0].dishIds.slice(), premium: D.tiers[1].dishIds.slice() };
    });
    return out;
  }
  function profileFields(id) {
    var p = SBO.by(D.profiles, id) || D.profiles[0];
    return { profileId: p.id, capacity: p.capacity, allergies: p.allergies.slice(), avoid: [], likes: [], diets: [] };
  }
  function initial() {
    var s = { restaurantId: "mau", tierId: "premium", theme: "light", maxPortions: D.settings.maxPortions, precooked: false, mode: D.settings.defaultMode, menus: freshMenus(), sim: null };
    return Object.assign(s, profileFields("p1"));
  }
  var state = initial(), subs = [], cache = {}, edited = false, own = []; /* own: dị ứng người dùng tự khai, phân biệt với dị ứng có sẵn của hồ sơ mẫu */
  function emit(keys) { if (keys.indexOf("menus") >= 0) edited = true; cache = {}; subs.slice().forEach(function (f) { f(state, keys); }); }
  function memo(key, fn) { return key in cache ? cache[key] : (cache[key] = fn()); }
  function menuRec() { return state.menus[state.restaurantId]; }

  var store = (SBO.store = {
    get: function () { return state; },
    set: function (patch) {
      Object.assign(state, patch);
      /* Đổi vé hoặc nhà hàng thì bỏ phương án thử cũ; mục nào sửa ở hồ sơ thật thì bản thử của mục đó hết hiệu lực */
      if (state.sim && !("sim" in patch)) {
        if ("tierId" in patch || "restaurantId" in patch) state.sim = null;
        else {
          var sim = (state.sim = Object.assign({}, state.sim));
          ["capacity", "likes", "avoid", "mode"].forEach(function (k) { if (k in patch) delete sim[k]; });
          if ("allergies" in patch || "diets" in patch) { delete sim.allergies; delete sim.diets; }
          if (!Object.keys(sim).length) state.sim = null;
        }
      }
      emit(Object.keys(patch));
    },
    subscribe: function (f) { subs.push(f); return function () { subs = subs.filter(function (x) { return x !== f; }); }; },
    tier: function (id) { return SBO.by(D.tiers, id || state.tierId); },
    restaurant: function () { return SBO.by(D.restaurants, state.restaurantId); },
    profile: function () { return SBO.by(D.profiles, state.profileId); },
    /* true khi người dùng đã chỉnh khác hồ sơ mẫu */
    customized: function () {
      var p = store.profile();
      return state.capacity !== p.capacity || String(state.allergies.slice().sort()) !== String(p.allergies.slice().sort()) || state.avoid.length + state.likes.length + state.diets.length > 0;
    },
    dishes: function (tierId) { var m = menuRec(), ids = m[tierId || state.tierId]; return m.dishes.filter(function (x) { return ids.indexOf(x.id) >= 0; }); },
    dish: function (id) { return SBO.by(menuRec().dishes, id); },
    /* Hồ sơ mẫu thay toàn bộ hồ sơ, trừ phong cách ăn: nó quyết định kết luận nên chỉ đổi khi người dùng tự chọn. Nếu vì thế mất dị ứng người dùng tự khai thì phải nói rõ và cho hoàn tác */
    setProfile: function (id, opt) {
      var next = SBO.by(D.profiles, id); if (!next) return;
      var old = {}, preset = store.profile().allergies;
      ["profileId", "capacity", "allergies", "avoid", "likes", "diets"].forEach(function (k) { old[k] = state[k]; });
      var lost = state.allergies.filter(function (a) { return (preset.indexOf(a) < 0 || own.indexOf(a) >= 0) && next.allergies.indexOf(a) < 0; });
      own = own.filter(function (a) { return next.allergies.indexOf(a) >= 0; });
      state.sim = null; store.set(profileFields(id));
      if (lost.length && !(opt && opt.confirmed)) SBO.toast("Hồ sơ mẫu đã thay phần bạn khai dị ứng " + lost.map(SBO.engine.allergenName).join(", ").toLowerCase() + ".", { action: "Khôi phục", sticky: true, onAction: function () {
        /* Khôi phục hồ sơ cũ nhưng giữ mọi dị ứng khai thêm từ lúc đó: chỉ có thể thừa, không được thiếu */
        own = own.concat(lost); old.allergies = old.allergies.concat(state.allergies.filter(function (a) { return old.allergies.indexOf(a) < 0 && (own.indexOf(a) >= 0 || store.profile().allergies.indexOf(a) < 0); }));
        store.set(old); render(SBO.screen());
      } });
    },
    toggle: function (key, id) { /* key: allergies | avoid | likes | diets */
      var has = state[key].indexOf(id) >= 0, p = {};
      p[key] = has ? state[key].filter(function (x) { return x !== id; }) : state[key].concat(id);
      if (!has && key === "avoid") p.likes = state.likes.filter(function (x) { return x !== id; });
      if (!has && key === "likes") p.avoid = state.avoid.filter(function (x) { return x !== id; });
      if (key === "allergies") own = has ? own.filter(function (x) { return x !== id; }) : own.concat(id);
      store.set(p); return !has;
    },
    addDish: function (dish, tierId) { var m = menuRec(); m.dishes.push(dish); m[tierId || state.tierId].push(dish.id); emit(["menus"]); return dish; },
    /* Đổi tên hoặc nhóm thì xác nhận dị ứng cũ mất hiệu lực (giả định, P-32). Trả về true nếu đã xóa xác nhận. */
    updateDish: function (id, patch) {
      var x = store.dish(id), cleared = false; if (!x) return false;
      if ((patch.name != null && patch.name !== x.name) || (patch.group != null && patch.group !== x.group)) {
        for (var a in x.allergens) if (x.allergens[a] === "khong_ghi_nhan") { x.allergens[a] = "chua_ro"; cleared = true; }
        x.label = { origin: "user", status: "confirmed" };
        if (patch.name != null && patch.name !== x.name) x.tagsKnown = false;
      }
      if ("pricePerKg" in patch && patch.pricePerKg !== x.pricePerKg) { x.priceKind = patch.pricePerKg ? "user" : "missing"; x.source = null; x.altPricePerKg = x.altNote = null; }
      Object.assign(x, patch); emit(["menus"]); return cleared;
    },
    confirmLabel: function (id) { var x = store.dish(id); if (x) { x.label = { origin: x.label.origin, status: "confirmed" }; emit(["menus"]); } },
    setAllergen: function (id, allergen, value) { var x = store.dish(id); if (x && D.allergenStates[value]) { x.allergens[allergen] = value; emit(["menus"]); } },
    /* Xóa khỏi hạng vé đang chọn; trả về hàm hoàn tác */
    removeDish: function (id) {
      var m = menuRec(), t = state.tierId, i = m[t].indexOf(id); if (i < 0) return function () {};
      m[t].splice(i, 1); emit(["menus"]);
      return function () { m[t].splice(i, 0, id); emit(["menus"]); };
    },
    input: function (tierId, over) {
      return Object.assign({ dishes: store.dishes(tierId), price: store.tier(tierId).price, capacity: state.capacity, allergies: state.allergies, avoid: state.avoid, likes: state.likes, diets: state.diets, mode: state.mode, maxPortions: state.maxPortions, precooked: state.precooked }, over || {});
    },
    result: function (tierId) { var t = tierId || state.tierId; return memo("r" + t, function () { return SBO.engine.evaluate(store.input(t)); }); },
    questions: function (tierId) { var t = tierId || state.tierId; return memo("q" + t, function () { return SBO.engine.questions(store.result(t)); }); },
    compare: function () { return memo("cmp", function () { return SBO.engine.compare(store.result("standard"), store.result("premium")); }); },
    /* Mô phỏng what-if: lớp phủ, không đụng hồ sơ cho tới khi applySim(). Trường: capacity, price, likes, avoid, mode, precooked, maxPortions */
    sim: function () { return state.sim || {}; },
    setSim: function (patch) { state.sim = Object.assign({}, state.sim, patch); emit(["sim"]); },
    resetSim: function () { state.sim = null; emit(["sim"]); },
    simResult: function () { return memo("sim", function () { return SBO.engine.evaluate(store.input(state.tierId, state.sim || {})); }); },
    /* Giá vé, loại hàng và số phần tối đa giả định không thuộc hồ sơ nên không được áp dụng */
    applySim: function () { var s = state.sim || {}, p = { sim: null }; ["capacity", "likes", "avoid", "mode"].forEach(function (k) { if (k in s) p[k] = s[k]; }); store.set(p); },
    reset: function () { var t = state.theme; state = initial(); state.theme = t; edited = false; own = []; emit(["reset"]); }
  });

  /* ---- Điều hướng: #/home … #/compare ---- */
  SBO.SCREENS = [
    { id: "home", name: "Trang chủ" }, { id: "restaurant", name: "Nhà hàng và vé" }, { id: "menu", name: "Thực đơn" }, { id: "profile", name: "Hồ sơ của bạn" },
    { id: "optimize", name: "Tính toán" }, { id: "results", name: "Kết quả" }, { id: "whatif", name: "Thử thay đổi" }, { id: "compare", name: "So sánh hạng vé" }
  ];
  SBO.CONCEPTS = [
    { id: "a", name: "Men Ngọc", dir: "concept-a-men-ngoc" }, { id: "b", name: "Đường Hòa Vốn", dir: "concept-b-duong-hoa-von" }, { id: "c", name: "Cân Đồng Hồ", dir: "concept-c-can-dong-ho" }
  ];
  /* Concept thử nghiệm, chỉ có một phần màn hình. Để riêng để ba concept đầu không tự hiện thêm link */
  SBO.TRIAL = { id: "d", name: "Concept D", dir: "concept-d-culinary", screens: ["results"] };
  SBO.ALL = SBO.CONCEPTS.concat(SBO.TRIAL);
  SBO.screensOf = function (id) { var c = SBO.by(SBO.ALL, id); return c && c.screens ? SBO.SCREENS.filter(function (s) { return c.screens.indexOf(s.id) >= 0; }) : SBO.SCREENS; };
  SBO.screen = function () { var id = location.hash.replace(/^#\/?/, ""), list = SBO.screensOf(current); return SBO.by(list, id) ? id : list[0].id; };
  SBO.go = function (id) { if (SBO.screen() === id && location.hash) render(id); else location.hash = "#/" + id; };
  SBO.next = function (step) { var i = SBO.SCREENS.map(function (s) { return s.id; }).indexOf(SBO.screen()) + step; return SBO.SCREENS[i] || null; };

  var current = null, quiet = false, render = function () {}; /* quiet: lệnh đến từ portal thì không cướp focus */
  /* opts: { concept: "a", render: function (screenId) {}, onTheme?: function (theme) {} } */
  SBO.start = function (opts) {
    var q = new URLSearchParams(location.search), s = {}, has = function (list, v) { return !!SBO.by(list, v); };
    if (has(D.profiles, q.get("profile"))) Object.assign(state, profileFields(q.get("profile")));
    if (has(D.restaurants, q.get("restaurant"))) s.restaurantId = q.get("restaurant");
    if (has(D.tiers, q.get("tier"))) s.tierId = q.get("tier");
    if (has(D.modes, q.get("mode"))) s.mode = q.get("mode");
    var cap = +q.get("cap"); if (cap >= D.settings.minCapacity && cap <= D.settings.maxCapacity) s.capacity = Math.round(cap / 5) * 5;
    s.theme = q.get("theme") === "dark" || q.get("theme") === "light" ? q.get("theme") : window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
    Object.assign(state, s);
    current = opts.concept;
    SBO.embedded = window.parent !== window;
    document.documentElement.toggleAttribute("data-embedded", SBO.embedded);
    function theme() { document.documentElement.dataset.theme = state.theme; document.documentElement.style.colorScheme = state.theme; if (opts.onTheme) opts.onTheme(state.theme); }
    var first = true;
    render = function (id) {
      closeDialogs(); hideTip();
      document.title = SBO.by(SBO.SCREENS, id).name + " – " + SBO.by(SBO.ALL, current).name + " – Smart Buffet Optimizer";
      opts.render(id);
      if (!first) { window.scrollTo(0, 0); var h = document.querySelector("main h1"); if (h && !quiet) { h.setAttribute("tabindex", "-1"); h.focus({ preventScroll: true }); } }
      first = quiet = false; report();
    };
    store.subscribe(function (st, keys) { if (keys.indexOf("theme") >= 0) theme(); report(); });
    window.addEventListener("hashchange", function () { render(SBO.screen()); });
    theme(); render(SBO.screen());
    if (q.get("lost") === "1") SBO.toast("Dị ứng, sở thích và thay đổi thực đơn bạn tự nhập không được chuyển giữa các concept. Hãy khai lại nếu cần.", { key: "concept-lost", sticky: true });
  };
  SBO.conceptUrl = function (id, screen) {
    var c = SBO.by(SBO.ALL, id), p = store.profile(), q = new URLSearchParams({ profile: state.profileId, restaurant: state.restaurantId, tier: state.tierId, mode: state.mode, cap: state.capacity, theme: state.theme });
    if (String(state.allergies.slice().sort()) !== String(p.allergies.slice().sort()) || state.avoid.length + state.diets.length + state.likes.length || edited) q.set("lost", "1");
    return "../" + c.dir + "/index.html?" + q + "#/" + (screen || SBO.screen());
  };

  /* ---- Dialog gốc của trình duyệt. SBO.dialog({ title, body (HTML đã escape), className, onOpen(el, close) }) ---- */
  SBO.dialog = function (o) {
    var el = document.createElement("dialog"), id = "dlg-" + Math.random().toString(36).slice(2, 8);
    el.className = "sbo-dialog " + (o.className || ""); el.setAttribute("aria-labelledby", id);
    el.innerHTML = '<div class="sbo-dialog-in"><header class="sbo-dialog-head"><h2 id="' + id + '">' + SBO.esc(o.title) + '</h2><button type="button" class="sbo-dialog-x" data-close aria-label="Đóng"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M5 5l14 14M19 5L5 19" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button></header><div class="sbo-dialog-body">' + o.body + "</div></div>";
    var back = document.activeElement;
    function close() { if (el.open) el.close(); }
    el.addEventListener("click", function (e) { if (e.target === el || e.target.closest("[data-close]")) close(); });
    el.addEventListener("close", function () { var t = el.querySelector(".sbo-toasts"); if (t && t.children.length) document.body.appendChild(t); el.remove(); if (back && back.isConnected) back.focus(); if (o.onClose) o.onClose(); });
    document.body.appendChild(el); el.showModal(); if (o.onOpen) o.onOpen(el, close);
    return { el: el, close: close };
  };
  function closeDialogs() { Array.prototype.forEach.call(document.querySelectorAll("dialog.sbo-dialog[open]"), function (d) { d.close(); }); }

  /* ---- Toast. SBO.toast("Đã xóa", { key, action: "Hoàn tác", onAction, sticky }) ---- */
  SBO.toast = function (text, o) {
    /* Dialog đang mở nằm ở top layer và làm phần còn lại inert, nên thông báo phải nằm trong dialog đó */
    o = o || {}; var open = document.querySelectorAll("dialog[open]"), host = open.length ? open[open.length - 1] : document.body, box = document.querySelector(".sbo-toasts");
    if (box && box.parentElement !== host) host.appendChild(box);
    if (!box) { box = document.createElement("div"); box.className = "sbo-toasts"; box.setAttribute("role", "status"); box.setAttribute("aria-live", "polite"); host.appendChild(box); }
    function drop(c) { if (c._sboKill) c._sboKill(); else c.remove(); }
    Array.prototype.slice.call(box.children).forEach(function (c) {
      var sp = c.querySelector("span"), sameKey = o.key && c.dataset.toastKey === o.key, sameText = !o.key && !o.action && !c.dataset.toastKey && !c.dataset.undo && sp && sp.textContent === text; /* thông báo còn nút hoàn tác thì không gộp, kể cả khi trùng chữ */
      if (sameKey || sameText) drop(c);
    });
    /* Giữ tối đa hai thông báo, nhưng không bao giờ tự gỡ thông báo sticky: đó là chỗ duy nhất khôi phục dị ứng vừa mất */
    var old = Array.prototype.filter.call(box.children, function (c) { return c.dataset.sticky !== "1"; });
    while (old.length && box.children.length > 1) drop(old.shift());
    var t = document.createElement("div"); t.className = "sbo-toast";
    if (o.key) t.dataset.toastKey = o.key;
    if (o.sticky) t.dataset.sticky = "1";
    if (o.action) t.dataset.undo = "1";
    var s = document.createElement("span"); s.textContent = text; t.appendChild(s);
    function kill() { clearTimeout(timer); t.remove(); }
    t._sboKill = kill;
    function btn(label, fn) { var b = document.createElement("button"); b.type = "button"; b.textContent = label; b.onclick = function () { kill(); if (fn) fn(); }; t.appendChild(b); }
    if (o.action) btn(o.action, o.onAction); btn("Đóng");
    box.appendChild(t); var timer = o.sticky ? 0 : setTimeout(kill, o.action ? 9000 : 5000);
  };

  /* ---- Tooltip: <button type="button" data-tip="…">. Hover, focus hoặc chạm; Esc để đóng ---- */
  var tip = null, tipFor = null, tipTimer = 0;
  function hideTip() { clearTimeout(tipTimer); if (tip) tip.remove(); if (tipFor) tipFor.removeAttribute("aria-describedby"); tip = tipFor = null; }
  function showTip(b) {
    if (tipFor === b) return; hideTip(); tipFor = b;
    tip = document.createElement("div"); tip.className = "sbo-tip"; tip.id = "sbo-tip"; tip.setAttribute("role", "tooltip"); tip.textContent = b.dataset.tip;
    (b.closest("dialog") || document.body).appendChild(tip); b.setAttribute("aria-describedby", "sbo-tip");
    var r = b.getBoundingClientRect(), w = tip.offsetWidth, h = tip.offsetHeight, vw = document.documentElement.clientWidth;
    tip.style.position = "fixed"; tip.style.left = Math.max(8, Math.min(vw - w - 8, r.left + r.width / 2 - w / 2)) + "px";
    tip.style.top = (r.top - h - 8 > 8 ? r.top - h - 8 : r.bottom + 8) + "px";
  }
  function tipTarget(e) { return e.target.closest ? e.target.closest("[data-tip]") : null; }
  document.addEventListener("mouseover", function (e) { var b = tipTarget(e); if (b) { clearTimeout(tipTimer); showTip(b); } else if (tip && !(e.target.closest && e.target.closest(".sbo-tip"))) { clearTimeout(tipTimer); tipTimer = setTimeout(hideTip, 200); } else clearTimeout(tipTimer); });
  document.addEventListener("focusin", function (e) { var b = tipTarget(e); if (b) showTip(b); else hideTip(); });
  document.addEventListener("click", function (e) { var b = tipTarget(e); if (b) showTip(b); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && tip) { hideTip(); e.preventDefault(); } });
  window.addEventListener("scroll", hideTip, { passive: true });

  /* ---- Cầu nối với portal qua postMessage. Chỉ nhận giá trị trong danh sách cho trước ---- */
  function report() {
    if (window.parent === window || !current) return;
    window.parent.postMessage({ type: "sbo:state", concept: current, screen: SBO.screen(), profile: state.profileId, theme: state.theme, errors: SBO.errors.length, lastError: SBO.errors.length ? SBO.errors[SBO.errors.length - 1].text : "" }, "*");
  }
  window.addEventListener("message", function (e) {
    if (window.parent === window || e.source !== window.parent || !e.data) return;
    var m = e.data;
    if (m.type === "sbo:audit") {
      var rep; try { rep = SBO.audit(); } catch (x) { rep = { failed: String(x && x.message || x) }; } /* selftest ghi "failed" thành FAIL */
      e.source.postMessage({ type: "sbo:audit-result", concept: current, screen: SBO.screen(), id: m.id, report: rep }, "*");
    }
    if (!current) return; /* portal cũng nạp file này nhưng không phải một concept */
    if (m.type === "sbo:set") {
      var p = {};
      if (m.theme === "dark" || m.theme === "light") p.theme = m.theme;
      if (SBO.by(D.restaurants, m.restaurant)) p.restaurantId = m.restaurant;
      if (SBO.by(D.tiers, m.tier)) p.tierId = m.tier;
      if (SBO.by(D.modes, m.mode)) p.mode = m.mode;
      var data = p.restaurantId || p.tierId || p.mode || m.profile;
      if (Object.keys(p).length) store.set(p);
      if (m.profile && m.profile !== state.profileId) store.setProfile(m.profile);
      var move = SBO.by(SBO.screensOf(current), m.screen) && m.screen !== SBO.screen();
      quiet = !!(move || data);
      if (move) SBO.go(m.screen); else if (data) render(SBO.screen());
    }
  });

  /* ---- Tự kiểm tra màn hình đang mở: chạy trong trình duyệt thật, dùng bởi qa/selftest.html ----
     Contrast đo theo thứ thật sự được vẽ dưới chữ (elementsFromPoint), không theo phần tử cha trong DOM: nhãn có thể nằm
     ngoài khung cha, và nền có thể là phần tử anh em. Màu nền giữ dạng khoảng [lo, hi] từng kênh vì gradient không có một màu.
     Kết quả có ba trạng thái: pass khi trường hợp xấu nhất vẫn đạt, fail khi trường hợp tốt nhất vẫn trượt, còn lại là unknown. */
  function rgb(s) { var m = /^rgba?\(([^)]+)\)/.exec(s); if (!m) return null; var p = m[1].split(/[ ,/]+/).map(Number); return p.slice(0, 3).some(isNaN) ? null : { v: p.slice(0, 3), a: p[3] == null || isNaN(p[3]) ? 1 : p[3] }; }
  function lum(v) { return v.map(function (x) { x /= 255; return x <= 0.04045 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); }).reduce(function (t, x, i) { return t + x * [0.2126, 0.7152, 0.0722][i]; }, 0); }
  function solid(v) { return { lo: v, hi: v }; }
  function mix(top, a, under) { var f = function (k) { return top[k].map(function (x, i) { return a * x + (1 - a) * under[k][i]; }); }; return { lo: f("lo"), hi: f("hi") }; }
  function join(p, q) { return { lo: p.lo.map(function (x, i) { return Math.min(x, q.lo[i]); }), hi: p.hi.map(function (x, i) { return Math.max(x, q.hi[i]); }) }; }
  function has(r, x, y) { return x >= r.left - 0.5 && x <= r.right + 0.5 && y >= r.top - 0.5 && y <= r.bottom + 0.5; }
  function covers(el, x, y) { return Array.prototype.some.call(el.getClientRects(), function (r) { return has(r, x, y); }); }
  var seenFades = new Map(), seenPseudo = new Map(); /* nhớ trong một lượt đo, xóa ở probing() */
  function fades(el) { var out = seenFades.get(el); if (out) return out; out = []; for (var a = el; a && a.nodeType === 1; a = a.parentElement) { var o = +getComputedStyle(a).opacity; if (o < 1) out.push({ el: a, o: o }); } seenFades.set(el, out); return out; }
  function layersOf(s) { var out = [], d = 0, from = 0; for (var i = 0; i < s.length; i++) { if (s[i] === "(") d++; else if (s[i] === ")") d--; else if (s[i] === "," && !d) { out.push(s.slice(from, i)); from = i + 1; } } out.push(s.slice(from)); return out.map(function (x) { return x.trim(); }); }

  /* Nền không đọc được (ảnh, pattern, không gian màu lạ) là khoảng rộng nhất: chỉ lớp đục nằm trên mới xóa được sự không chắc chắn đó,
     và nó không bao giờ tự sinh ra fail vì mọi màu đều đạt 4,5 với đen hoặc trắng */
  var WILD = { lo: [0, 0, 0], hi: [255, 255, 255] };
  /* Vẽ nền của một phần tử lên box */
  function paintBg(cs, box, a) {
    var c = rgb(cs.backgroundColor); if (!c) return WILD;
    if (c.a) box = mix(solid(c.v), c.a * a, box);
    if (cs.backgroundImage === "none") return box;
    var img = layersOf(cs.backgroundImage), size = layersOf(cs.backgroundSize), rep = layersOf(cs.backgroundRepeat);
    for (var i = img.length - 1; i >= 0; i--) {
      var sz = size[i % size.length], px = /^([\d.]+)px(?: ([\d.]+)px)?$/.exec(sz), stops = img[i].match(/rgba?\([^)]+\)|\btransparent\b/g);
      if (rep[i % rep.length] === "no-repeat" && px && +px[1] <= 24 && +(px[2] || 99) <= 24) continue; /* biểu tượng nhỏ, ví dụ mũi tên của select: chữ có padding riêng */
      if (!/gradient\(/.test(img[i]) || !stops || /\b(color|hsla?|oklch|oklab|lab|lch)\(/.test(img[i])) return WILD;
      var next = sz === "auto" || sz === "auto auto" ? null : box;
      stops.forEach(function (s) { var k = s === "transparent" ? { v: [0, 0, 0], a: 0 } : rgb(s), one = mix(solid(k.v), k.a * a, box); next = next ? join(next, one) : one; });
      box = next;
    }
    return box;
  }
  function paintShape(el, cs, box, a, x, y) {
    if (!el.isPointInFill || !el.getScreenCTM()) return /^(svg|g|text|tspan)$/i.test(el.tagName) ? box : WILD;
    var p = new DOMPoint(x, y).matrixTransform(el.getScreenCTM().inverse());
    var todo = [[cs.fill, +cs.fillOpacity, el.isPointInFill(p)], [cs.stroke, +cs.strokeOpacity, cs.stroke !== "none" && el.isPointInStroke(p)]];
    for (var i = 0; i < 2; i++) { if (!todo[i][2] || todo[i][0] === "none") continue; var c = rgb(todo[i][0]); if (!c) return WILD; box = mix(solid(c.v), c.a * todo[i][1] * a, box); }
    return box;
  }
  /* ::before, ::after có nền và nằm chồng lên điểm đo thì không biết chắc thứ tự vẽ */
  function pseudoAt(el, x, y) {
    var list = seenPseudo.get(el);
    if (!list) seenPseudo.set(el, (list = ["::before", "::after"].map(function (k) { return getComputedStyle(el, k); }).filter(function (p) {
      if (p.content === "none" || p.content === "normal" || p.display === "none" || p.position === "static" || +p.opacity === 0) return false;
      var c = rgb(p.backgroundColor); return !c || c.a > 0 || p.backgroundImage !== "none";
    })));
    return list.some(function (p) {
      if (p.position === "relative") return true;
      var r = el.getBoundingClientRect(), l = r.left + el.clientLeft + parseFloat(p.left), t = r.top + el.clientTop + parseFloat(p.top), w = parseFloat(p.width), h = parseFloat(p.height);
      return isNaN(l + t + w + h) || has({ left: l - 1, top: t - 1, right: l + w + 1, bottom: t + h + 1 }, x, y);
    });
  }
  /* layers: từ phần tử chứa chữ xuống tới dưới cùng, tại điểm (x, y). fg: màu chữ */
  function ratioAt(el, fg, layers, x, y) {
    var html = document.documentElement, body = document.body, g = fades(el), box = solid([255, 255, 255]), behind = null, inSvg = !!el.ownerSVGElement;
    if (g.length > 1) return null;
    var root = rgb(getComputedStyle(html).backgroundColor); box = paintBg(getComputedStyle(root && root.a ? html : body), box, 1);
    for (var i = layers.length - 1; i >= 0; i--) {
      var L = layers[i], cs = getComputedStyle(L), a = 1; if (L === html || L === body) continue;
      var own = g.length && g[0].el.contains(L);
      if (own) { if (!behind) behind = box; } else fades(L).forEach(function (f) { a *= f.o; });
      if (L.ownerSVGElement) { if (L !== el && !L.contains(el)) box = paintShape(L, cs, box, a, x, y); }
      else if (L.tagName === "IMG") box = WILD; /* chữ nằm trên ảnh: không biết màu nền */
      else { if (covers(L, x, y)) box = paintBg(cs, box, a); if (pseudoAt(L, x, y)) box = WILD; }
    }
    if (inSvg) { var ts = getComputedStyle(el), halo = rgb(ts.stroke); if (/^stroke/.test(ts.paintOrder) && halo && halo.a === 1 && parseFloat(ts.strokeWidth) >= 3) box = solid(halo.v); }
    var ink = mix(solid(fg.v), fg.a, box);
    if (g.length) { behind = behind || box; ink = mix(ink, g[0].o, behind); box = mix(box, g[0].o, behind); }
    var f = [lum(ink.lo), lum(ink.hi)], b = [lum(box.lo), lum(box.hi)], q = function (p, r) { return (Math.max(p, r) + 0.05) / (Math.min(p, r) + 0.05); };
    return { worst: f[1] < b[0] ? q(f[1], b[0]) : b[1] < f[0] ? q(f[0], b[1]) : 1, best: Math.max(q(f[1], b[0]), q(f[0], b[1])) };
  }
  function opaque(el) { if (el.tagName === "IMG") return !fades(el).length; var c = rgb(getComputedStyle(el).backgroundColor); return !!c && c.a === 1 && !fades(el).length; }
  function pinned(el) { for (; el && el.nodeType === 1; el = el.parentElement) if (/fixed|sticky/.test(getComputedStyle(el).position)) return true; return false; }
  var moved = []; /* vị trí cuộn trước khi đo, trả lại ở probing() */
  function reveal(el) { /* tự cuộn từng vùng chứa; scrollIntoView có thể cuộn cả trang selftest bên ngoài iframe */
    for (var a = el.parentElement; a && a !== document.body && a !== document.documentElement; a = a.parentElement) {
      if (a.scrollWidth <= a.clientWidth && a.scrollHeight <= a.clientHeight) continue;
      var r = el.getBoundingClientRect(), p = a.getBoundingClientRect(); moved.push([a, a.scrollLeft, a.scrollTop]);
      a.scrollLeft += (r.left + r.right - p.left - p.right) / 2; a.scrollTop += (r.top + r.bottom - p.top - p.bottom) / 2;
    }
    var t = el.getBoundingClientRect(); if (t.top < 0 || t.bottom > innerHeight) window.scrollTo({ top: Math.max(0, scrollY + t.top - innerHeight / 2), behavior: "instant" });
  }
  /* item: { el, rects(): các khung chữ theo viewport, color } */
  function measure(item) {
    var el = item.el, cs = getComputedStyle(el), fg = rgb(item.color), rs = item.rects(), px = parseFloat(cs.fontSize), pts = [], got = null, lost = false;
    if (!rs.length) return { state: "unknown", why: "không có khung chữ" };
    if (rs[0].top < 0 || rs[0].bottom > innerHeight) { window.scrollTo({ top: Math.max(0, scrollY + rs[0].top - innerHeight / 2), behavior: "instant" }); rs = item.rects(); }
    if (el.ownerSVGElement && el.getScreenCTM && el.getScreenCTM()) px *= Math.abs(el.getScreenCTM().a) || 1;
    var need = px >= 24 || (px >= 18.66 && +cs.fontWeight >= 700) ? 3 : 4.5;
    if (!fg) return { state: "unknown", why: "màu chữ " + String(item.color).slice(0, 24), need: need };
    function take(r) { if (!r) lost = true; else got = got ? { worst: Math.min(got.worst, r.worst), best: Math.min(got.best, r.best) } : r; }
    var hit = 0, over = 0, drawn = false;
    /* Chữ SVG có lúc không có trong elementsFromPoint dù đang hiện. Trong SVG, thứ tự vẽ là thứ tự tài liệu, nên lớp nằm dưới vẫn xác định được.
       Chỉ dùng cách này khi điểm đo nằm trong chính khung chữ tính từ getBBox và ma trận, và khi tấm SVG chứa nó có mặt tại điểm đó */
    function svgStack(s, x, y) {
      var top = el.ownerSVGElement, m = el.getScreenCTM && el.getScreenCTM(); if (!top || !m) return null; while (top.ownerSVGElement) top = top.ownerSVGElement;
      var b = el.getBBox(), q = new DOMPoint(x, y).matrixTransform(m.inverse()); if (!has({ left: b.x, top: b.y, right: b.x + b.width, bottom: b.y + b.height }, q.x, q.y)) return null;
      for (var a = el; a && a !== top.parentElement; a = a.parentElement) { var k = getComputedStyle(a); if (k.clipPath !== "none" || (k.maskImage && k.maskImage !== "none") || (k.mask && !/^none/.test(k.mask))) return null; } /* bị cắt thì khung chữ không cho biết phần còn thấy */
      var from = s.findIndex(function (t) { return top.contains(t); }); if (from < 0) return null;
      var above = s.slice(0, from), inside = s.slice(from), under = inside.filter(function (t) { return !top.contains(t) || t.compareDocumentPosition(el) & 4; });
      if (inside.some(function (t) { return under.indexOf(t) < 0 && /^(use|image|foreignObject)$/i.test(t.tagName); })) return null; /* hình ghép vẽ sau chữ: không biết có che hay không */
      var hides = above.some(function (t) { return opaque(t) && (!pinned(t) || pinned(el)); }) || inside.some(function (t) { if (under.indexOf(t) >= 0 || !t.isPointInFill) return false; var c = rgb(getComputedStyle(t).fill); return !!c && c.a === 1 && +getComputedStyle(t).fillOpacity === 1 && !fades(t).length && t.isPointInFill(new DOMPoint(x, y).matrixTransform(t.getScreenCTM().inverse())); });
      return { layers: [el].concat(under), hides: hides };
    }
    function sample() {
      pts = []; (rs.length > 1 ? [rs[0], rs[rs.length - 1]] : [rs[0]]).forEach(function (r) { var y = (r.top + r.bottom) / 2; [r.left + 2, (r.left + r.right) / 2, r.right - 2].forEach(function (x) { pts.push([x, y]); }); });
      pts.forEach(function (p) {
        var s = document.elementsFromPoint(p[0], p[1]), i = s.indexOf(el);
        if (i < 0) { var g = svgStack(s, p[0], p[1]); if (g) { hit++; drawn = true; if (g.hides) over++; take(ratioAt(el, fg, g.layers, p[0], p[1])); } return; }
        hit++; if (s.slice(0, i).some(function (t) { return !el.contains(t) && opaque(t) && !pinned(t); })) over++;
        take(ratioAt(el, fg, s.slice(i), p[0], p[1]));
      });
    }
    sample();
    if (!hit) { reveal(el); rs = item.rects(); if (rs.length) sample(); } /* bị một vùng cuộn bên trong che */
    if (!hit) { /* vẫn không thấy, ví dụ link bỏ qua nằm ngoài trang: chỉ kết luận khi chính phần tử có nền đục, không đoán theo phần tử cha */
      if (!opaque(el)) return { state: "unknown", why: "không nhìn thấy tại điểm đo", need: need, detail: where(rs) };
      take(ratioAt(el, fg, [el], pts[1][0], pts[1][1]));
    }
    if (got && got.best < need - 0.01) return { state: "fail", covered: over === hit && hit > 0, drawn: drawn, worst: got.worst, best: got.best, need: need };
    if (!got || lost) return { state: "unknown", why: "nhiều lớp opacity lồng nhau", need: need };
    return { covered: over === hit && hit > 0, drawn: drawn, state: got.worst >= need - 0.01 ? "pass" : "unknown", why: "nền nhiều màu, từ " + got.worst.toFixed(2) + " đến " + got.best.toFixed(2), worst: got.worst, best: got.best, need: need };
  }
  function where(rs) { return rs.map(function (r) { return [r.left, r.top, r.right, r.bottom].map(Math.round).join(","); }).join(" ") + " trong khung " + innerWidth + "×" + innerHeight; }
  /* Phần tử pointer-events: none không có trong elementsFromPoint, nên bật lại trong lúc đo. Không đổi layout */
  function probing(fn) {
    var st = document.createElement("style"), y = scrollY; st.textContent = "*,*::before,*::after{pointer-events:auto!important}"; document.head.appendChild(st); seenFades.clear(); seenPseudo.clear();
    try { return fn(); } finally { st.remove(); while (moved.length) { var m = moved.pop(); m[0].scrollLeft = m[1]; m[0].scrollTop = m[2]; } if (scrollY !== y) window.scrollTo({ top: y, behavior: "instant" }); }
  }
  function textItem(n) {
    var el = n.parentElement, cs = getComputedStyle(el), range = document.createRange(); range.selectNodeContents(n);
    return { el: el, color: el.ownerSVGElement ? cs.fill : cs.color, rects: function () { return Array.prototype.filter.call(range.getClientRects(), function (r) { return r.width > 1 && r.height > 1; }); } };
  }
  /* Chữ trong ô nhập không phải text node: đo giá trị, hoặc placeholder khi ô trống.
     data-ph-color do qa/run_qa.py điền, lấy từ màu đã tính mà DevTools đọc được trong shadow root của ô nhập; trang không tự đặt thuộc tính này */
  var phOk = null;
  SBO.readsPlaceholder = function () { if (phOk !== null) return phOk; /* có trình duyệt trả về màu của chính ô nhập thay vì của placeholder */
    var i = document.createElement("input"), st = document.createElement("style"); i.className = "sbo-probe"; st.textContent = ".sbo-probe{color:rgb(9,9,9)}.sbo-probe::placeholder{color:rgb(1,2,3)!important}";
    document.head.appendChild(st); document.body.appendChild(i); phOk = getComputedStyle(i, "::placeholder").color === "rgb(1, 2, 3)"; i.remove(); st.remove(); return phOk;
  };
  function fieldItem(el) {
    var cs = getComputedStyle(el), empty = el.tagName !== "SELECT" && !el.value, color = empty ? (SBO.readsPlaceholder() ? getComputedStyle(el, "::placeholder").color : el.getAttribute("data-ph-color") || "placeholder không đọc được") : cs.color;
    if (empty && !el.placeholder) return null;
    return { el: el, color: color, rects: function () { var r = el.getBoundingClientRect(), l = r.left + el.clientLeft + parseFloat(cs.paddingLeft), t = r.top + el.clientTop + parseFloat(cs.paddingTop); return [{ left: l, right: l + 12, top: t, bottom: Math.min(r.bottom, t + 16) }]; } };
  }
  SBO.contrast = function (el) { var n = el.firstChild; return probing(function () { return measure(n && n.nodeType === 3 ? textItem(n) : fieldItem(el)); }); };

  /* checkVisibility loại phần nằm trong details đang đóng: Chrome vẫn trả về khung cho phần đó */
  function visible(el) { if (el.checkVisibility && !el.checkVisibility()) return false; var r = el.getBoundingClientRect(), s = getComputedStyle(el); return r.width > 1 && r.height > 1 && s.visibility !== "hidden" && s.display !== "none"; }
  /* Chữ SVG trong một <g> bị display: none: Chrome vẫn trả về khung chữ cũ và checkVisibility() vẫn đúng, nên phải tự xét từng tầng cha */
  SBO.svgShown = function (el) {
    if (getComputedStyle(el).visibility === "hidden" || (el.checkVisibility && !el.checkVisibility())) return false;
    for (var a = el; a && a.nodeType === 1; a = a.parentElement) if (getComputedStyle(a).display === "none") return false;
    return true;
  };
  /* Vùng bấm thật có rộng tới n px quanh tâm không, kể cả phần mở rộng bằng ::after. Hỏi trình duyệt bốn điểm sát mép; chỉ dùng cho mục tiêu 44px, không thay phép đo 24px */
  SBO.reach = function (el, n) {
    var r = el.getBoundingClientRect(); if (r.top < n || r.bottom > innerHeight - n) { window.scrollTo({ top: Math.max(0, scrollY + r.top - innerHeight / 2), behavior: "instant" }); r = el.getBoundingClientRect(); }
    var x = (r.left + r.right) / 2, y = (r.top + r.bottom) / 2, d = n / 2 - 0.5;
    return [[-d, 0], [d, 0], [0, -d], [0, d]].every(function (p) { var t = document.elementFromPoint(x + p[0], y + p[1]); return !!t && (t === el || el.contains(t)); });
  };
  /* Khung 1×1px cắt phần tràn: cách ẩn chữ khỏi mắt nhìn mà vẫn để trình đọc màn hình đọc */
  function srOnly(el) { for (var a = el; a && a !== document.body; a = a.parentElement) if (a.offsetWidth <= 1 && a.offsetHeight <= 1 && /hidden|clip/.test(getComputedStyle(a).overflowX)) return true; return false; }
  function accName(el) { return (el.getAttribute("aria-label") || el.textContent || el.title || "").trim() || (el.getAttribute("aria-labelledby") ? "x" : "") || (el.labels && el.labels.length ? "x" : ""); }
  function brief(el) { var c = el.getAttribute("class"); return el.tagName.toLowerCase() + (el.id ? "#" + el.id : "") + (c ? "." + c.trim().split(/\s+/)[0] : "") + " “" + (el.textContent || "").trim().slice(0, 28) + "”"; }
  /* Vùng chạm: ô nhập có nhãn thì bấm vào nhãn cũng được, nên lấy khung lớn hơn. Link nằm trong câu là ngoại lệ của WCAG 2.5.8 */
  SBO.targetSize = function (el) {
    if (getComputedStyle(el).display === "inline") return null;
    var w = 0, h = 0; [el].concat(Array.prototype.slice.call(el.labels || [])).forEach(function (x) { var r = x.getBoundingClientRect(); if (Math.min(r.width, r.height) > Math.min(w, h)) { w = r.width; h = r.height; } });
    return { w: w, h: h };
  };
  /* Chrome lưu kích thước theo bội số 1/64 điểm ảnh thiết bị và làm tròn xuống: 24px ở tỉ lệ 1,8 thành 43,1875 / 1,8 = 23,993px.
     Dung sai đúng một bước như vậy, không hơn: ngưỡng vẫn là min, 23,5px hay 23,98px ở tỉ lệ 1,8 vẫn trượt */
  SBO.layoutStep = function (dpr) { return 1 / (64 * (dpr || window.devicePixelRatio || 1)); };
  SBO.atLeast = function (v, min, dpr) { return v >= min - SBO.layoutStep(dpr) - 1e-4; };
  function px2(n) { return String(Math.round(n * 100) / 100).replace(".", ","); }
  /* Hai vùng chạm có thật sự đè nhau không: lấy lưới điểm trong phần giao của hai khung và hỏi trình duyệt điểm đó trúng những phần tử nào.
     Khung chữ nhật của hai nút tròn có thể giao nhau trong khi hai hình tròn không chạm. Không chạy trong probing() vì cần pointer-events thật.
     Trả về số điểm trúng cả hai và số điểm hỏi được */
  SBO.overlap = function (a, b) {
    function box() { var p = a.getBoundingClientRect(), q = b.getBoundingClientRect(); return { l: Math.max(p.left, q.left), r: Math.min(p.right, q.right), t: Math.max(p.top, q.top), b: Math.min(p.bottom, q.bottom) }; }
    var o = box(), N = Math.max(12, Math.min(40, Math.ceil(Math.max(o.r - o.l, o.b - o.t) / 3))), both = 0, seen = 0; if (o.r - o.l <= 2 || o.b - o.t <= 2) return { both: 0, seen: N * N, total: N * N };
    if (o.t < 0 || o.b > innerHeight) { window.scrollTo({ top: Math.max(0, scrollY + (o.t + o.b) / 2 - innerHeight / 2), behavior: "instant" }); o = box(); }
    for (var i = 0; i < N; i++) for (var j = 0; j < N; j++) {
      var x = o.l + (o.r - o.l) * (i + 0.5) / N; if (x < 0 || x >= innerWidth) { seen++; continue; } /* ngoài mép trang thì không ai bấm được */
      var y = o.t + (o.b - o.t) * (j + 0.5) / N; if (y + scrollY < 0) { seen++; continue; } /* phía trên đầu trang, ví dụ link bỏ qua đang ẩn: không cuộn tới được */
      var s = document.elementsFromPoint(x, y); if (!s.length) continue; seen++;
      if (s.some(function (t) { return a.contains(t); }) && s.some(function (t) { return b.contains(t); })) both++;
    }
    return { both: both, seen: seen, total: N * N };
  };
  var reported = 0;
  SBO.audit = function () {
    /* Kết thúc animation đang chạy để đo trạng thái cuối, không đo khung mờ giữa chừng */
    if (document.getAnimations) document.getAnimations().forEach(function (a) { try { a.finish(); } catch (e) { /* animation vô hạn */ } });
    /* Mỗi lỗi JS chỉ được báo một lần, kèm màn hình và bề rộng lúc nó xảy ra */
    var out = { errors: SBO.errors.slice(reported), problems: [], notes: [], unknown: [], detail: {}, text: { pass: 0, fail: 0, unknown: 0 } }, doc = document.documentElement;
    var upto = SBO.errors.length; /* chỉ đánh dấu đã báo khi đo xong, để lỗi không mất nếu chính việc đo bị lỗi */
    function add(k, el) { out.problems.push(k + ": " + (typeof el === "string" ? el : brief(el))); }
    function hint(k, el) { out.notes.push(k + ": " + brief(el)); }
    if (doc.scrollWidth > doc.clientWidth + 1) add("Tràn ngang", doc.scrollWidth + "px trên " + doc.clientWidth + "px");
    if (document.querySelectorAll("main h1").length !== 1) add("Số h1 trong main", String(document.querySelectorAll("main h1").length));
    /* Phần tử vượt mép phải, kể cả khi main dùng overflow clip; bỏ qua vùng cuộn ngang có chủ đích */
    var off = 0;
    function offscreen(el) {
      if (el.closest("[data-bleed]")) return; /* hình cố ý tràn mép */
      var r = el.getBoundingClientRect(); if (off > 5 || r.right <= doc.clientWidth + 1 || r.left >= doc.clientWidth) return;
      for (var p = el.parentElement; p; p = p.parentElement) { var o = getComputedStyle(p).overflowX; if (o === "auto" || o === "scroll") return; }
      off++; add("Vượt mép phải " + Math.round(r.right - doc.clientWidth) + "px", el);
    }
    /* Hộp thoại đang mở làm phần còn lại của trang không bấm và không dò điểm được, nên chỉ đo trong hộp thoại */
    var open = document.querySelectorAll("dialog:modal"), root = open.length ? open[open.length - 1] : document.body;
    var ids = {}; document.querySelectorAll("[id]").forEach(function (el) { if (ids[el.id]) add("Trùng id", el.id); ids[el.id] = 1; });
    var targets = [], small = [];
    root.querySelectorAll("button, a[href], input, select, textarea, summary, [role=button]").forEach(function (el) {
      if (!visible(el)) return;
      offscreen(el);
      if (!accName(el)) add("Thiếu tên truy cập", el);
      var s = SBO.targetSize(el); if (!s) return;
      if (!SBO.atLeast(s.w, 24) || !SBO.atLeast(s.h, 24)) add("Vùng chạm dưới 24px (" + px2(s.w) + "×" + px2(s.h) + ")", el);
      else if (innerWidth < 1000 && (!SBO.atLeast(s.w, 44) || !SBO.atLeast(s.h, 44))) small.push([el, s]);
      for (var p = el; p && !/fixed|sticky/.test(getComputedStyle(p).position); p = p.parentElement) { /* phần dính nằm đè lên nội dung là bình thường */ }
      if (!p) targets.push({ el: el, r: el.getBoundingClientRect() });
    });
    var y0 = scrollY;
    small.forEach(function (x) { if (!SBO.reach(x[0], 44)) hint("Vùng chạm dưới 44px (" + px2(x[1].w) + "×" + px2(x[1].h) + ")", x[0]); });
    targets.forEach(function (a, i) { for (var j = i + 1; j < targets.length; j++) { var b = targets[j], w = Math.min(a.r.right, b.r.right) - Math.max(a.r.left, b.r.left), h = Math.min(a.r.bottom, b.r.bottom) - Math.max(a.r.top, b.r.top); if (w <= 2 || h <= 2 || a.el.contains(b.el) || b.el.contains(a.el)) continue; var o = SBO.overlap(a.el, b.el); if (o.both) hint("Vùng chạm chồng thật lên " + brief(b.el), a.el); else if (o.seen < o.total) hint("Khung chồng lên " + brief(b.el) + ", chưa kiểm hết điểm bấm", a.el); } });
    if (scrollY !== y0) window.scrollTo({ top: y0, behavior: "instant" });

    seenFades.clear();
    var items = [], w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), n;
    while ((n = w.nextNode())) {
      var el = n.parentElement; if (!n.nodeValue.trim() || !el || el.closest("script, style, noscript, title, desc, defs, option, textarea, [disabled], [aria-disabled=true]")) continue;
      if (el.ownerSVGElement ? !SBO.svgShown(el) : !visible(el)) continue;
      if (srOnly(el)) { hint("Chữ chỉ dành cho trình đọc màn hình, không đo", el); continue; }
      if (fades(el).some(function (f) { return f.o < 0.05; })) { hint("Chữ đang ẩn bằng opacity, chưa đo", el); continue; }
      var it = textItem(n); if (!it.rects().length) continue;
      items.push(it);
      if (!el.ownerSVGElement) { offscreen(el); var cs = getComputedStyle(el); if (/hidden|clip/.test(cs.overflowX) && el.scrollWidth > el.clientWidth + 1) hint("Chữ bị cắt ngang", el); }
    }
    root.querySelectorAll("input, select, textarea").forEach(function (el) { if (el.disabled || /^(range|checkbox|radio|file|hidden)$/.test(el.type) || !visible(el) || fades(el).some(function (f) { return f.o < 0.05; })) return; var f = fieldItem(el); if (f) items.push(f); });
    probing(function () {
      items.forEach(function (it) {
        var m = measure(it); out.text[m.state]++;
        if (m.covered) hint("Chữ có thể bị phần tử khác che", it.el);
        if (m.drawn) hint("Chữ SVG đo theo tọa độ hình học", it.el);
        if (m.state === "fail") add("Contrast " + m.best.toFixed(2) + ", cần " + m.need, it.el);
        if (m.state === "unknown") { var key = "Chưa đo được contrast (" + m.why + "): " + brief(it.el); out.unknown.push(key); if (m.detail) out.detail[key] = m.detail; }
      });
    });
    reported = upto; return out;
  };
})();
