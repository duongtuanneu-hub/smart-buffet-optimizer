/* Concept B – Đường Hòa Vốn. Giao diện; mọi kết luận lấy từ SBO.store và SBO.engine. */
(function () {
  "use strict";
  const SBO = window.SBO, D = SBO.data, S = D.settings, store = SBO.store, engine = SBO.engine, F = SBO.fmt, esc = SBO.esc, Art = window.BArt, Chart = window.BChart;
  const $ = (s, r) => (r || document).querySelector(s), $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
  const st = () => store.get();
  const main = $("#main");

  const freshInput = () => ({
    menu: { q: "", group: "", flag: "all", sort: "v100", dir: -1, sel: "ghe", dlg: null },
    imp: { tab: "hand", text: { csv: "", text: "", url: "" }, res: null, vals: null, own: false, errs: {} }
  });
  const ui = Object.assign({
    screen: null, live: false, say: false, computing: false, people: null, qs: [], own: {}
  }, freshInput());
  let charts = {}, timers = [], observers = [], baseRes = null, pend = null, frame = 0;

  /* ================= Dữ liệu hiện hành ================= */
  const base = () => baseRes || (baseRes = store.result());
  /* Phần của bản thử thuộc hồ sơ, tức là áp dụng được */
  function profileChanges() {
    const s = st().sim || {}, list = (a) => a.slice().sort().join(), out = [];
    if ("capacity" in s && s.capacity !== st().capacity) out.push("sức ăn");
    if ("mode" in s && s.mode !== st().mode) out.push("phong cách ăn");
    if ("likes" in s && list(s.likes) !== list(st().likes)) out.push("món thích");
    if ("avoid" in s && list(s.avoid) !== list(st().avoid)) out.push("món không ăn");
    return out;
  }
  function simChanged() {
    const s = st().sim; if (!s) return false;
    return profileChanges().length > 0 || ("price" in s && s.price !== store.tier().price) || !!s.precooked || ("maxPortions" in s && s.maxPortions !== st().maxPortions);
  }
  /* Có số để hiện: engine kết luận được và có ít nhất một món được tính */
  const ok = (r) => r.known && r.counts.eligible > 0;
  const lab = (r) => (r.known && !r.counts.eligible ? "Chưa có món nào tính được" : r.verdict.label);
  function why(r) {
    if (!r.known) return r.reasons.join(" ");
    const n = r.counts, other = n.total - n.unverified - n.missing;
    return "Mọi món đều đang bị loại: " + [n.unverified ? n.unverified + " món chưa xác minh dị ứng" : "", n.missing ? n.missing + " món thiếu giá hoặc nhãn" : "", other ? other + " món theo lựa chọn của bạn" : ""].filter(Boolean).join(", ") + ".";
  }
  const isProfile = (id) => st().profileId === id && !store.customized();
  /* Việc nên làm tiếp khi chưa có số */
  const advice = (r) => (!r.counts.total ? "Thêm món vào thực đơn để bắt đầu." : r.counts.unverified + r.counts.missing ? "Hỏi nhà hàng rồi cập nhật thực đơn để có kết luận." : "Xem lại dị ứng, chế độ ăn và món không ăn trong hồ sơ.");
  const allergyNames = (list) => list.map((a) => engine.allergenName(a).toLowerCase()).join(", ");
  const onSim = () => ui.screen === "home" || ui.screen === "whatif";
  const trial = () => (simChanged() ? store.simResult() : base());
  const shown = () => (onSim() ? trial() : base());
  const simVal = (k) => { const s = st().sim || {}; return k in s ? s[k] : k === "price" ? store.tier().price : k === "precooked" ? false : st()[k]; };

  /* ================= Mảnh HTML dùng chung ================= */
  /* Dấu kết luận: ba cột là ba kịch bản, vạch là giá vé. Cột tô đặc là kịch bản đạt giá vé. */
  function mark(passed, known, size) {
    size = size || 34; const bars = [[4, 7], [12.5, 14], [21, 21]];
    let s = "";
    if (!known) s = bars.map((b) => `<rect class="mq" x="${b[0]}" y="${26 - b[1]}" width="6" height="${b[1]}" rx="1"/>`).join("");
    else {
      s = bars.map((b, i) => { const ok = i >= 3 - passed; return `<rect class="mb${ok ? "" : " no"}" x="${b[0] + (ok ? 0 : 0.75)}" y="${26 - b[1] + (ok ? 0 : 0.75)}" width="${ok ? 6 : 4.5}" height="${b[1] - (ok ? 0 : 1.5)}" rx="1"/>`; }).join("");
      s += `<path class="ml" d="M1 ${26 - [24, 17.5, 10.5, 3.5][passed]}H30"/>`;
    }
    return `<svg class="mark" viewBox="0 0 31 28" width="${size}" height="${Math.round(size * 28 / 31)}" aria-hidden="true">${s}</svg>`;
  }
  const rmark = (r, size) => mark(r.passed, ok(r), size);
  const near = (r) => (r.near && ok(r) ? ' <span class="tag">Sát ngưỡng</span>' : "");
  const price = (n) => `<span class="t nw">${F.money(n)}</span>`;
  const value = (n) => `<span class="v nw">${F.money(n)}</span>`;
  const headHtml = (title, text) => `<header class="head"><h1>${title}</h1>${text ? `<p>${text}</p>` : ""}</header>`;
  function sentence(r) {
    if (!ok(r)) return esc(why(r) + " " + advice(r));
    return `Với ${F.grams(r.capacity)} và vé ${price(r.price)}, nếu ${engine.modeOf(r.mode).when}, nguyên liệu bạn ăn có giá trị tham chiếu khoảng ${value(r.ceiling.base)}. Ước tính thận trọng là ${F.money(r.ceiling.low)}, lạc quan là ${F.money(r.ceiling.high)}.`;
  }
  const strip = (html) => { const d = document.createElement("div"); d.innerHTML = html; return d.textContent; };
  const groupName = (id) => { const g = SBO.by(D.groups, id); return g ? g.name : id; };
  function stepnav(nextLabel) {
    const p = SBO.next(-1), n = SBO.next(1);
    return `<div class="stepnav">${p ? `<button type="button" class="btn" data-go="${p.id}">Trước: ${p.name}</button>` : ""}${n ? `<button type="button" class="btn p" data-go="${n.id}">${nextLabel || "Tiếp: " + n.name}</button>` : ""}</div>`;
  }
  const CTL = {
    cap: { label: "Bạn thường ăn được bao nhiêu?", unit: "g", min: S.minCapacity, max: S.maxCapacity, step: S.step, big: 10, cls: "", text: (v) => F.num(v) + " gam", less: "Giảm 10 gam", more: "Tăng 10 gam", num: "Sức ăn, tính bằng gam" },
    price: { label: "Giá vé thực trả", unit: "đ", min: S.minPrice, max: S.maxPrice, step: 1000, big: 10000, cls: " pr", text: (v) => F.num(v) + " đồng", less: "Giảm 10.000 đồng", more: "Tăng 10.000 đồng", num: "Giá vé, tính bằng đồng" }
  };
  function ctl(name, v, help) {
    const c = CTL[name];
    return `<div class="ctl${c.cls}" data-ctl="${name}"><div class="ctl-top"><label for="${name}-r">${c.label}</label><span class="ctl-num"><input type="number" id="${name}-n" inputmode="numeric" min="${c.min}" max="${c.max}" step="${c.step}" value="${v}" aria-label="${c.num}"><span>${c.unit}</span></span></div>
      <div class="ctl-row"><button type="button" data-act="step" data-d="-1" aria-label="${c.less}">−</button><input type="range" id="${name}-r" min="${c.min}" max="${c.max}" step="${c.step}" value="${v}" aria-valuetext="${c.text(v)}"><button type="button" data-act="step" data-d="1" aria-label="${c.more}">+</button></div>${help ? `<p class="small sub">${help}</p>` : ""}</div>`;
  }
  /* Không dựng lại slider khi kéo; chỉ ghi giá trị vào các ô còn lại */
  function syncCtl(name, v, force) {
    const c = $(`[data-ctl="${name}"]`); if (!c) return;
    const r = $("input[type=range]", c), n = $("input[type=number]", c);
    if (+r.value !== v) r.value = v;
    r.setAttribute("aria-valuetext", CTL[name].text(v));
    if (force || document.activeElement !== n) n.value = v;
  }
  function setCtl(name, v, done) {
    const c = CTL[name];
    if (!isFinite(v)) v = name === "cap" ? shown().capacity : shown().price;
    v = Chart.clamp(Math.round(v / c.step) * c.step, c.min, c.max);
    ui.live = !done; if (done) ui.say = true;
    syncCtl(name, v, done);
    if (name === "price") store.setSim({ price: v });
    else if (onSim()) store.setSim({ capacity: v });
    else store.set({ capacity: v });
  }

  /* Ghi HTML nhưng giữ focus (data-k) và trạng thái mở của details */
  function put(el, html) {
    if (!el) return;
    const a = document.activeElement, inside = a && a !== el && el.contains(a), k = inside ? a.dataset.k : null, open = {};
    $$("details[data-k]", el).forEach((d) => { open[d.dataset.k] = d.open; });
    el.innerHTML = html;
    $$("details[data-k]", el).forEach((d) => { if (d.dataset.k in open) d.open = open[d.dataset.k]; });
    if (inside) { let n = (k && $(`[data-k="${CSS.escape(k)}"]`, el)) || $("[data-fb]", el); if (!n) { n = el; el.tabIndex = -1; } n.focus({ preventScroll: true }); }
  }
  /* Dialog đang mở làm phần còn lại của trang không đọc được, nên vùng thông báo phải nằm trong dialog đó */
  function say(text) {
    const open = $$("dialog[open]"), host = open[open.length - 1]; let l = $("#live");
    if (host) { l = $(".say", host); if (!l) { l = document.createElement("div"); l.className = "say vh"; l.setAttribute("aria-live", "polite"); host.appendChild(l); } }
    l.textContent = ""; setTimeout(() => { l.textContent = text; }, 60);
  }
  function later(fn, ms) { timers.push(setTimeout(fn, ms)); }
  function watch(el, fn) { observers.push(Chart.onWidth(el, fn)); }

  /* ================= Biểu đồ dùng chung ================= */
  const chartBlock = (id) => `<div id="${id}"></div><p class="chnote" id="${id}-n"></p><div id="${id}-t"></div>`;
  const beText = (g) => (g == null ? "chưa đạt đều trong 0–900 g" : F.grams(g));
  function chartDesc(r) {
    if (!ok(r)) return "Chưa đủ dữ liệu nên không vẽ đường giá trị. Đường giá vé ở mức " + F.money(r.price) + ".";
    return `Giá trị nguyên liệu tham chiếu theo sức ăn từ 0 đến 900 g, so với giá vé ${F.money(r.price)}. Tại ${F.grams(r.capacity)}: thận trọng ${F.money(r.ceiling.low)}, cơ sở ${F.money(r.ceiling.base)}, lạc quan ${F.money(r.ceiling.high)}. Điểm hòa vốn cơ sở: ${beText(r.breakEven.base)}. Có bảng số bên dưới.`;
  }
  function chartNote(r) {
    if (!ok(r)) return "Không vẽ đường giá trị khi câu trả lời còn thiếu có thể làm đổi kết luận.";
    const b = r.breakEven, first = b.base == null ? "Đường cơ sở chưa đạt giá vé ổn định trong khoảng 0 đến 900 g." : `Đường cơ sở đạt giá vé từ ${F.grams(b.base)}; đường lạc quan: ${beText(b.high)}; đường thận trọng: ${beText(b.low)}.`;
    return first + " Qua điểm hòa vốn chưa có nghĩa là đáng, vì kết luận xét cả ba đường. Vùng tô là khoảng ước tính, không phải xác suất.";
  }
  function chartTable(r) {
    if (!ok(r)) return "";
    const rows = {}; for (let g = 0; g <= S.curveMax; g += 50) rows[g] = "";
    if (r.breakEven.base != null) rows[r.breakEven.base] = "hòa vốn cơ sở";
    rows[r.capacity] = (rows[r.capacity] ? rows[r.capacity] + ", " : "") + "sức ăn đang chọn";
    const body = Object.keys(rows).map(Number).sort((a, b) => a - b).map((g) => { const i = g / S.step, c = r.curve; return `<tr${rows[g] ? ' class="hl"' : ""}><th scope="row">${F.grams(g)}${rows[g] ? `<br><span class="small">${rows[g]}</span>` : ""}</th><td class="n">${F.money(c.low[i])}</td><td class="n">${F.money(c.base[i])}</td><td class="n">${F.money(c.high[i])}</td></tr>`; }).join("");
    return `<details class="tbl" data-k="tbl"><summary>Xem bảng số của biểu đồ</summary><div class="in"><table><caption class="vh">Giá trị nguyên liệu tham chiếu theo sức ăn, vé ${F.money(r.price)}</caption><thead><tr><th scope="col">Sức ăn</th><th scope="col" class="n">Thận trọng</th><th scope="col" class="n">Cơ sở</th><th scope="col" class="n">Lạc quan</th></tr></thead><tbody>${body}</tbody></table></div></details>`;
  }
  const model = (r, ghost, extra) => Object.assign({ curve: r.curve, price: r.price, capacity: r.capacity, breakEven: r.breakEven, known: ok(r), desc: chartDesc(r), ghost: ghost || null, emptyText: "Chưa đủ dữ liệu để vẽ đường giá trị." }, extra || {});
  function mountChart(id, drag) {
    charts[id] = Chart.create($("#" + id), drag ? { onCapacity: (g, done) => setCtl("cap", g, done), onPrice: (d, done) => setCtl("price", d, done) } : {});
  }
  function paintChart(id, r, ghost) {
    charts[id].update(model(r, ghost), { animate: !ui.live });
    put($("#" + id + "-n"), chartNote(r));
    if (!ui.live) put($("#" + id + "-t"), chartTable(r));
  }

  /* ================= Khung: rail, tab, thanh câu trả lời ================= */
  const ICON = {
    restaurant: '<path d="M3 8a2 2 0 002-2h14a2 2 0 002 2v3a2 2 0 000 4v3H3v-3a2 2 0 000-4zM14 6v12"/>', menu: '<path d="M5 6h14M5 12h14M5 18h9"/>',
    profile: '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-5 4-7 8-7s7 2 8 7"/>', results: '<path d="M3 20C9 19 12 14 13 10s4-6 8-6M3 11h18"/>', whatif: '<path d="M4 8h9M19 8h1M4 16h2M12 16h8"/><circle cx="16" cy="8" r="2.5"/><circle cx="9" cy="16" r="2.5"/>', more: '<path d="M5 12h.01M12 12h.01M19 12h.01" stroke-width="3.500"/>'
  };
  const nameOf = (id) => SBO.by(SBO.SCREENS, id).name;
  const cur = (on) => (on ? ' aria-current="page"' : "");
  const conceptLinks = () => SBO.CONCEPTS.filter((c) => c.id !== "b").map((c) => `<a class="xlink" data-concept="${c.id}" href="#">Concept ${c.name}</a>`).join("") + '<a class="xlink" href="../index.html">Trang so sánh các concept</a>';
  const themeBtn = () => `<button type="button" data-act="theme" data-k="theme">${st().theme === "dark" ? "Dùng nền sáng" : "Dùng nền tối"}</button>`;
  function paintNav() {
    const li = (id) => `<li><button type="button" data-go="${id}" data-k="nav-${id}"${cur(ui.screen === id)}>${nameOf(id)}</button></li>`;
    put($("#rail"), `<div class="brand">${mark(2, true, 36)}<span>Đường Hòa Vốn</span></div><ul>${li("home")}</ul><p class="gt">Khai báo</p><ul>${["restaurant", "menu", "profile"].map(li).join("")}</ul><p class="gt">Câu trả lời</p><ul>${["optimize", "results", "whatif", "compare"].map(li).join("")}</ul><div class="foot">${themeBtn()}${conceptLinks()}</div>`);
    const tab = (id, label, on) => `<button type="button" data-go="${id}" data-k="tab-${id}"${cur(on)}><svg viewBox="0 0 24 24" aria-hidden="true">${ICON[id]}</svg>${label}</button>`;
    put($("#tabs"), tab("restaurant", "Vé", ui.screen === "restaurant") + tab("menu", "Thực đơn", ui.screen === "menu") + tab("profile", "Hồ sơ", ui.screen === "profile") + tab("results", "Kết quả", ui.screen === "results" || ui.screen === "optimize") + tab("whatif", "Thử", ui.screen === "whatif"));
    links();
  }
  function links() { $$("[data-concept]").forEach((a) => { a.href = SBO.conceptUrl(a.dataset.concept); }); }
  function paintBar() {
    const r = shown(), t = simChanged(), busy = ui.computing;
    const act = !t ? "" : onSim() ? '<button type="button" class="btn s" data-act="simreset" data-k="bar-t">Bỏ thử</button>' : '<button type="button" class="btn s" data-go="whatif" data-k="bar-t">Có bản thử</button>';
    put($("#bar"), `${mark(r.passed, ok(r) && !busy)}<div class="bv"><span class="lbl">Kết luận${t && onSim() ? " của bản thử" : ""}</span>${busy ? "Đang tính" : lab(r) + near(r)}</div>
      <div class="bf">${t && onSim() ? '<b class="trial">Bản thử: </b>' : ""}<div class="fld"><span class="lbl">Giá vé</span><b class="t">${F.money(r.price)}</b></div><div class="fld"><span class="lbl">Sức ăn</span><b>${F.grams(r.capacity)}</b></div><div class="fld bplace"><span class="lbl">Nơi ăn</span>${esc(store.restaurant().name)}, ${store.tier().name}</div></div><div class="bt">${act}<button type="button" class="bm" data-act="more" data-k="bar-m" aria-haspopup="dialog"><svg viewBox="0 0 24 24" aria-hidden="true">${ICON.more}</svg><span class="vh">Thêm màn hình và tùy chọn</span></button></div>`);
  }

  /* ================= 1. Trang chủ ================= */
  const VIEWS = {};
  VIEWS.home = {
    html: () => `<div class="hero"><header class="head flush"><h1>Vé buffet này có đáng với bạn không?</h1><p>Kéo vạch sức ăn hoặc đường giá vé ngay trên biểu đồ. Câu trả lời đổi theo.</p></header>
      <div class="ans" id="h-ans"></div>
      <div class="row"><button type="button" class="btn p" data-act="begin">Bắt đầu với vé của bạn</button><button type="button" class="btn" data-go="results">Xem kết quả mẫu</button></div>
      <div>${chartBlock("h-chart")}</div>
      <div class="two">${ctl("cap", shown().capacity)}${ctl("price", shown().price)}</div>
      <div class="row" id="h-pre"></div></div>
      <section class="sec"><h2>Cùng một nhà hàng, mỗi người một câu trả lời</h2><p>Ba hồ sơ mẫu, tính trên thực đơn của ${esc(store.restaurant().name)}. Vé đắt hơn không mặc định tốt hơn, và thiếu dữ liệu thì không kết luận.</p><div id="h-people"><p class="sub">Đang tính sáu trường hợp…</p></div></section>
      <section class="sec"><h2>Cách đọc biểu đồ</h2><div class="two gapt"><p><b class="v">Ba đường xanh</b> là giá trị nguyên liệu tham chiếu của những gì bạn ăn được, theo ước tính thận trọng, cơ sở và lạc quan. Đường đi ngang dần vì mỗi món và mỗi nhóm món đều có giới hạn, và có thể tụt nhẹ ở chỗ bữa ăn đổi món.</p><p><b class="t">Đường đỏ mận</b> là giá vé thực trả. Cả ba đường xanh đạt giá vé tại sức ăn của bạn thì kết luận là “Đáng”. Không đường nào đạt thì “Không đáng”.</p></div></section>`,
    mount() {
      mountChart("h-chart", true); this.refresh([]);
      later(() => { if (!ui.people) ui.people = peopleTable(); put($("#h-people"), ui.people); }, 60);
    },
    refresh(keys) {
      const r = trial();
      put($("#h-ans"), `<p class="big">${lab(r)}${near(r)}</p><p class="small sub">${simChanged() ? "Theo con số bạn đang thử." : store.customized() ? "Theo hồ sơ của bạn." : `Ví dụ với hồ sơ mẫu “${esc(SBO.by(D.profiles, st().profileId).name)}”.`}</p><p>${sentence(r)}</p>`);
      paintChart("h-chart", r); syncCtl("cap", r.capacity); syncCtl("price", r.price);
      if (ui.live) return;
      const s = st();
      put($("#h-pre"), `<div class="pick" role="group" aria-label="Hồ sơ mẫu">${D.profiles.map((p) => `<button type="button" data-act="profile" data-id="${p.id}" data-k="hp-${p.id}" aria-pressed="${isProfile(p.id)}">${esc(p.name)}</button>`).join("")}</div>
        <div class="pick" role="group" aria-label="Hạng vé">${D.tiers.map((t) => `<button type="button" data-act="tier" data-id="${t.id}" data-k="ht-${t.id}" aria-pressed="${s.tierId === t.id}">Vé ${t.name}</button>`).join("")}</div>`);
      if (!ui.people && keys.length) { ui.people = peopleTable(); put($("#h-people"), ui.people); }
    }
  };
  function peopleTable() {
    const cell = (p, t) => {
      const r = engine.evaluate(store.input(t.id, { capacity: p.capacity, allergies: p.allergies, avoid: [], likes: [], diets: [] }));
      return `<td data-l="${t.name}">${rmark(r, 30)}<b>${lab(r)}</b></td>`;
    };
    return `<p class="small sub">Tính theo cách ăn “${engine.modeOf(st().mode).name}”.</p><table class="ledger people"><thead><tr><th scope="col">Người ăn</th>${D.tiers.map((t) => `<th scope="col">${t.name}, ${price(t.price)}</th>`).join("")}</tr></thead><tbody>${D.profiles.map((p) => `<tr><th scope="row"><b>${esc(p.name)}</b><br><span class="small sub">${esc(p.desc)}</span></th>${D.tiers.map((t) => cell(p, t)).join("")}</tr>`).join("")}</tbody></table>`;
  }

  /* ================= 2. Nhà hàng và vé ================= */
  VIEWS.restaurant = {
    html: () => headHtml("Bạn định mua vé nào?", "Chọn nhà hàng và hạng vé. Mọi so sánh dùng giá thực trả, đã gồm thuế.") + `<div id="r-top"></div><section class="sec"><h2>Thêm món vào thực đơn</h2><p>Bốn cách nhập. Cách nào cũng có bước xem trước, chưa thêm gì cho tới khi bạn đồng ý.</p><div class="imp" id="imp"></div></section>${stepnav()}`,
    mount() { this.refresh([]); paintImport(); },
    refresh(keys) {
      const s = st(), ids = {}, menu = {};
      D.tiers.forEach((t) => { menu[t.id] = store.dishes(t.id); ids[t.id] = menu[t.id].map((x) => x.id); });
      const only = (a, b) => menu[a].filter((x) => ids[b].indexOf(x.id) < 0), other = { standard: "premium", premium: "standard" };
      const on = (t) => (t.id === s.tierId ? "on" : "");
      const row = (label, fn) => `<tr><th scope="row">${label}</th>${D.tiers.map((t) => `<td class="${on(t)}">${fn(t)}</td>`).join("")}</tr>`;
      put($("#r-top"), `<fieldset class="rests"><legend class="vh">Nhà hàng</legend>${D.restaurants.map((r) => `<label class="opt"><input type="radio" name="rest" value="${r.id}" data-k="rest-${r.id}"${r.id === s.restaurantId ? " checked" : ""}><b>${esc(r.name)}</b><small>${esc(r.desc)}</small></label>`).join("")}</fieldset>
        <table class="ledger tiers"><caption class="vh">So nhanh hai hạng vé</caption><thead><tr><th scope="col">Hạng vé</th>${D.tiers.map((t) => `<th scope="col" class="${on(t)}"><button type="button" class="tierbtn" data-act="tier" data-id="${t.id}" data-k="tier-${t.id}" aria-pressed="${t.id === s.tierId}"><b>${t.name}</b><span class="small">${t.id === s.tierId ? "Đang chọn" : "Chọn hạng này"}</span></button></th>`).join("")}</tr></thead><tbody>
        ${row("Bạn trả", (t) => `<span class="pay">${F.money(t.price)}</span>`)}${row("Giá niêm yết", (t) => F.money(t.listed))}${row("Thuế 8%", (t) => F.money(t.price - t.listed))}${row("Gồm có", (t) => esc(t.desc))}${row("Số món", (t) => menu[t.id].length + " món")}
        ${row("Chỉ có ở hạng này", (t) => { const l = only(t.id, other[t.id]); return l.length ? `<ul class="only">${l.map((x) => `<li>${Art.glyph(x.art, 26)}<span>${esc(x.name)}</span></li>`).join("")}</ul>` : "Không có món riêng"; })}</tbody></table>`);
      if (keys.some((k) => k === "tierId" || k === "restaurantId")) paintPreview();
    }
  };
  const IMP = [["hand", "Nhập tay"], ["csv", "Tệp CSV"], ["text", "Dán văn bản"], ["url", "Đường dẫn"]];
  function dishFields(v, errs, p, autoGroup, ratio) {
    const e = (k) => (errs[k] ? `<span class="err" id="${p}-${k}-e">${errs[k]}</span>` : ""), a = (k) => (errs[k] ? ` aria-invalid="true" aria-describedby="${p}-${k}-e"` : "");
    return `<div class="fields"><div class="fld-f"><label for="${p}-name">Tên món</label><input class="in-t" id="${p}-name" name="name" maxlength="80" autocomplete="off" value="${esc(v.name)}"${a("name")}>${e("name")}</div>
      <div class="fld-f"><label for="${p}-group">Nhóm món</label><select id="${p}-group" name="group">${autoGroup ? '<option value="">Để bộ luật gợi ý (mô phỏng AI)</option>' : ""}${D.groups.map((g) => `<option value="${g.id}"${g.id === v.group ? " selected" : ""}>${g.name}</option>`).join("")}</select></div>
      <div class="fld-f"><label for="${p}-price">Giá nguyên liệu, đ/kg</label><input class="in-t" id="${p}-price" name="price" inputmode="numeric" autocomplete="off" placeholder="Bỏ trống nếu chưa biết" value="${esc(v.price)}"${a("price")}>${e("price")}</div>
      <div class="fld-f"><label for="${p}-portion">Một phần, gram (60 g là giả định)</label><input class="in-t" id="${p}-portion" name="portion" inputmode="numeric" autocomplete="off" value="${esc(v.portion)}"${a("portion")}>${e("portion")}</div>
      ${ratio ? `<div class="fld-f"><label for="${p}-ratio">Phần ăn được, %</label><input class="in-t" id="${p}-ratio" name="ratio" inputmode="numeric" autocomplete="off" value="${esc(v.ratio)}"${a("ratio")}>${e("ratio")}</div>` : ""}</div>`;
  }
  function readDish(form) {
    const get = (k) => { const x = $(`[name="${k}"]`, form); return x ? x.value.trim() : ""; }, int = (s) => (/^(\d+|\d{1,3}([.\s]\d{3})+)$/.test(s) ? +s.replace(/[.\s]/g, "") : NaN);
    const raw = { name: get("name"), group: get("group"), price: get("price"), portion: get("portion"), ratio: get("ratio") }, errs = {}, out = { name: raw.name, group: raw.group || null, ratio: null };
    if (!raw.name) errs.name = "Hãy nhập tên món.";
    out.price = raw.price === "" ? null : int(raw.price);
    if (out.price !== null && !(out.price > 0 && out.price <= 1e7)) errs.price = "Nhập số từ 1 đến 10.000.000, hoặc bỏ trống.";
    out.portion = int(raw.portion); if (!(out.portion > 0 && out.portion <= 2000)) errs.portion = "Nhập số gram từ 1 đến 2.000.";
    if ($('[name="ratio"]', form)) { out.ratio = int(raw.ratio); if (!(out.ratio > 0 && out.ratio <= 100)) errs.ratio = "Nhập phần trăm từ 1 đến 100."; }
    return { raw: raw, val: out, errs: errs, ok: !Object.keys(errs).length };
  }
  function paintImport() {
    const m = ui.imp, t = m.tab, area = (k, label, ph) => `<div class="fld-f"><label for="imp-${k}">${label}</label><textarea id="imp-${k}" data-imp="${k}" spellcheck="false" placeholder="${esc(ph)}">${esc(m.text[k])}</textarea></div>`;
    const body = {
      hand: () => dishFields(m.vals || { name: "", group: "", price: "", portion: "60" }, m.errs, "imp", true) + '<div class="row"><button type="submit" class="btn p">Xem trước</button></div>',
      csv: () => area("csv", "Nội dung CSV", "ten_mon,nhom,gia_kg,gram_phan") + `<p class="small sub">Dòng đầu phải là ten_mon,nhom,gia_kg,gram_phan. Mã nhóm: ${D.groups.map((g) => g.id).join(", ")}.</p><div class="row"><button type="submit" class="btn p">Xem trước</button><button type="button" class="btn" data-act="sample" data-k="sample">Dùng CSV mẫu</button><button type="button" class="btn" data-act="file">Chọn tệp trên máy</button><input hidden type="file" id="imp-file" aria-label="Tệp CSV" accept=".csv,text/csv,text/plain"></div>`,
      text: () => area("text", "Văn bản thực đơn, mỗi dòng một món", "Ghẹ hấp sả\nNgao hấp Thái") + '<p class="small sub">Bộ luật từ khóa sẽ bỏ dòng quảng cáo và gợi ý nhóm món. Đây là mô phỏng, không có AI chạy.</p><div class="row"><button type="submit" class="btn p">Xem trước</button><button type="button" class="btn" data-act="sample" data-k="sample">Dùng văn bản mẫu</button></div>',
      url: () => `<div class="fld-f"><label for="imp-url">Địa chỉ trang thực đơn</label><input class="in-t" id="imp-url" data-imp="url" inputmode="url" autocomplete="off" placeholder="https://vi-du.vn/thuc-don" value="${esc(m.text.url)}"${m.errs.url ? ' aria-invalid="true" aria-describedby="imp-url-e"' : ""}>${m.errs.url ? `<span class="err" id="imp-url-e">${m.errs.url}</span>` : ""}</div><p class="small sub">Đây là mô phỏng. Prototype không gửi yêu cầu mạng nào; bước xem trước luôn dùng một văn bản mẫu có sẵn.</p><div class="row"><button type="submit" class="btn p">Lấy thử (mô phỏng)</button></div>`
    }[t]();
    put($("#imp"), `<div><div class="pick" role="group" aria-label="Cách nhập">${IMP.map((x) => `<button type="button" data-act="imptab" data-id="${x[0]}" data-k="it-${x[0]}" aria-pressed="${x[0] === t}">${x[1]}</button>`).join("")}</div></div><form data-form="import" class="imp" novalidate>${body}</form><div id="imp-prev"></div>`);
    paintPreview();
  }
  function paintPreview() {
    const r = ui.imp.res, box = $("#imp-prev"); if (!box) return; if (!r) { put(box, ""); return; }
    const have = store.dishes().map((x) => engine.plain(x.name)), n = r.rows.length;
    const guess = (l) => (l.status !== "suggested" ? "" : l.matched ? ", gợi ý mô phỏng, cần xác nhận" : ", không nhận ra nhóm, cần sửa");
    const rows = r.rows.map((x, i) => `<tr><th scope="row">${esc(x.dish.name)}${have.indexOf(engine.plain(x.dish.name)) >= 0 ? ' <span class="tag w">Trùng tên món đã có</span>' : ""}<br><span class="small sub">${groupName(x.dish.group)}${guess(x.dish.label)}</span></th><td class="n">${x.dish.pricePerKg ? F.money(x.dish.pricePerKg) + "/kg" : "Chưa có giá"}</td><td class="n">${F.grams(x.dish.portionG)}${!x.own ? "<br><span class=\"small sub\">giả định</span>" : ""}</td><td class="n"><button type="button" class="link" data-act="impdrop" data-i="${i}" aria-label="Bỏ ${esc(x.dish.name)} khỏi bản xem trước">Bỏ</button></td></tr>`).join("");
    put(box, `<div class="prev"><h3 tabindex="-1" id="imp-h">Xem trước: ${n} món đọc được${r.errors.length ? `, ${r.errors.length} dòng lỗi` : ""}${r.skipped.length ? `, ${r.skipped.length} dòng bỏ qua` : ""}</h3>
      ${n ? `<div class="scroll"><table class="ledger"><thead><tr><th scope="col">Món</th><th scope="col" class="n">Giá nguyên liệu</th><th scope="col" class="n">Một phần</th><th scope="col"><span class="vh">Thao tác</span></th></tr></thead><tbody>${rows}</tbody></table></div>` : "<p>Không có món nào để thêm. Sửa nội dung rồi xem trước lại.</p>"}
      ${r.errors.length ? `<ul class="errs small">${r.errors.map((e) => `<li><b class="err">Dòng ${e.line}</b> ${esc(e.text)}</li>`).join("")}</ul>` : ""}
      ${r.skipped.length ? `<details data-k="skip"><summary>Dòng bị bỏ qua</summary><ul class="errs small in">${r.skipped.map((e) => `<li>Dòng ${e.line}, ${esc(e.reason.toLowerCase())}: ${esc(e.text)}</li>`).join("")}</ul></details>` : ""}
      <div class="row gapt"><button type="button" class="btn p" data-act="impadd"${n ? "" : " disabled"}>Thêm ${n} món vào ${store.tier().name}</button><button type="button" class="btn" data-act="impclear">Bỏ bản xem trước</button></div></div>`);
  }

  /* ================= 3. Thực đơn ================= */
  /* Giá trị trên mỗi 100 g ăn được, theo đúng khẩu phần cơ sở mà engine dùng */
  const v100 = (x) => { const p = engine.portionOf(x, "base"); return p ? (p.value / p.grams) * 100 : null; };
  const KIND = { sourced: "Có nguồn", assumption: "Giả định", user: "Bạn nhập", missing: "Chưa có giá" };
  const kindTag = (x) => `<span class="tag${x.priceKind === "missing" ? " w" : x.priceKind === "assumption" ? " dash" : ""}">${KIND[x.priceKind]}</span>`;
  const isOpen = (x) => { const l = st().allergies.length ? st().allergies : D.allergens.map((a) => a.id); return l.some((a) => x.allergens[a] === "chua_ro" || x.allergens[a] === "khong_biet"); };
  const isGap = (x) => x.pricePerKg == null || !x.portionG || x.label.status === "suggested";
  const wide = () => window.matchMedia("(min-width: 1320px)").matches;
  const FLAGS = [["all", "Mọi món", () => true], ["open", "Chưa xác minh dị ứng", isOpen], ["gap", "Thiếu dữ liệu", isGap]];
  const COLS = [["name", "Món", "c-n"], ["group", "Nhóm", "c-g"], ["price", "Giá mỗi kg", "c-p n"], ["portion", "Một phần", "c-w n"], ["v100", "Giá trị mỗi 100 g ăn được", "c-v"]];
  const SORTV = { name: (x) => engine.plain(x.name), group: (x) => D.groups.map((g) => g.id).indexOf(x.group), price: (x) => x.pricePerKg, portion: (x) => x.portionG, v100: v100 };
  const allergic = (x) => st().allergies.some((a) => x.allergens[a] === "co");
  function statusText(x) { const c = engine.classify(x, base().input); return c.cls === "A" ? "Được tính" : "Không tính: " + c.reason.charAt(0).toLowerCase() + c.reason.slice(1); }

  VIEWS.menu = {
    html: () => headHtml("Thực đơn vé " + store.tier().name, '<span id="m-sum" role="status"></span>') + `<div class="tools"><div><label class="vh" for="m-q">Tìm món</label><input class="in-t" type="search" id="m-q" placeholder="Tìm món, gõ không dấu cũng được" autocomplete="off" value="${esc(ui.menu.q)}"></div>
      <div><label class="vh" for="m-g">Lọc theo nhóm</label><select id="m-g"><option value="">Mọi nhóm món</option>${D.groups.map((g) => `<option value="${g.id}"${g.id === ui.menu.group ? " selected" : ""}>${g.name}</option>`).join("")}</select></div>
      <div id="m-flags"></div><button type="button" class="btn p" data-act="add">Thêm món</button>
      <div class="only-m"><label class="vh" for="m-s">Sắp xếp</label><select id="m-s">${[["v100:-1", "Giá trị mỗi 100 g, cao trước"], ["v100:1", "Giá trị mỗi 100 g, thấp trước"], ["name:1", "Tên món, A đến Z"], ["group:1", "Theo nhóm món"], ["price:-1", "Giá mỗi kg, cao trước"]].map((o) => `<option value="${o[0]}"${o[0] === ui.menu.sort + ":" + ui.menu.dir ? " selected" : ""}>${o[1]}</option>`).join("")}</select></div></div>
      <div class="menu"><div id="m-list"></div><aside class="mpanel" id="m-panel" aria-label="Chi tiết món"></aside></div>${stepnav()}`,
    mount() { this.refresh([]); },
    refresh() {
      const m = ui.menu, all = store.dishes(), r = base(), q = engine.plain(m.q.trim());
      put($("#m-sum"), `${all.length} món, trong đó ${r.counts.eligible} món đang được tính. Thứ tự và thanh xanh không nói lên độ ngon. Hình chỉ để minh họa.${st().allergies.length ? "" : " Bạn chưa khai dị ứng nên món chưa xác minh vẫn được tính; bộ lọc “Chưa xác minh dị ứng” đang xét mọi nhóm."}`);
      put($("#m-flags"), `<div class="pick" role="group" aria-label="Lọc theo tình trạng">${FLAGS.map((f) => `<button type="button" data-act="flag" data-id="${f[0]}" data-k="fl-${f[0]}" aria-pressed="${m.flag === f[0]}">${f[1]} (${all.filter(f[2]).length})</button>`).join("")}</div>`);
      const flag = FLAGS.filter((f) => f[0] === m.flag)[0][2], val = SORTV[m.sort];
      const list = all.filter((x) => (!q || engine.plain(x.name).indexOf(q) >= 0) && (!m.group || x.group === m.group) && flag(x)).sort((a, b) => {
        const x = val(a), y = val(b); if (x == null || y == null) return x == null && y == null ? 0 : x == null ? 1 : -1;
        return (x < y ? -1 : x > y ? 1 : 0) * m.dir;
      });
      if (m.sel && !all.some((x) => x.id === m.sel)) m.sel = null;
      const max = Math.max(1, ...all.map((x) => v100(x) || 0));
      let html;
      if (!all.length) html = '<div class="empty"><h2>Thực đơn chưa có món nào</h2><p>Thêm từng món, hoặc nhập cả danh sách ở màn hình Nhà hàng và vé.</p><div class="row"><button type="button" class="btn p" data-act="add">Thêm món</button><button type="button" class="btn" data-go="restaurant">Nhập danh sách</button></div></div>';
      else if (!list.length) html = `<div class="empty"><h2>Không có món nào khớp</h2><p>${m.q.trim() ? `Không tìm thấy “${esc(m.q.trim())}” với bộ lọc đang chọn.` : "Không món nào thuộc bộ lọc đang chọn."}</p><button type="button" class="btn" data-act="clearq">Bỏ tìm kiếm và bộ lọc</button></div>`;
      else html = `<table class="mt" role="table"><caption class="vh">Các món của vé ${store.tier().name}, đang xếp theo ${COLS.filter((c) => c[0] === m.sort)[0][1].toLowerCase()}, ${m.dir > 0 ? "tăng dần" : "giảm dần"}. Bấm tiêu đề cột để đổi.</caption><thead role="rowgroup"><tr role="row">${COLS.map((c) => `<th scope="col" role="columnheader" class="${c[2]}"${m.sort === c[0] ? ` aria-sort="${m.dir > 0 ? "ascending" : "descending"}"` : ""}><button type="button" data-act="sort" data-id="${c[0]}" data-k="so-${c[0]}">${c[1]}</button></th>`).join("")}<th scope="col" role="columnheader" class="c-s">Tình trạng</th></tr></thead><tbody role="rowgroup">${list.map((x) => {
        const v = v100(x);
        return `<tr role="row" data-act="pickdish" data-id="${esc(x.id)}" class="${m.sel === x.id ? "on" : ""}"><td role="cell" class="c-n"><button type="button" class="dish" data-act="pickdish" data-id="${esc(x.id)}" data-k="d-${esc(x.id)}">${Art.glyph(x.art, 30)}<span>${esc(x.name)}</span></button></td><td role="cell" class="c-g">${groupName(x.group)}</td><td role="cell" class="c-p n">${x.pricePerKg ? F.money(x.pricePerKg) : "Chưa có"}</td><td role="cell" class="c-w n">${F.grams(x.portionG)}</td><td role="cell" class="c-v">${v == null ? '<span class="st">Chưa có giá</span>' : `<span class="vbar"><i style="width:${Math.max(1, (v / max) * 100).toFixed(1)}%"></i><b class="n">${F.money(v)}<small class="only-m">mỗi 100 g</small></b></span>`}</td><td role="cell" class="c-s st">${allergic(x) ? '<span class="tag strong">Có chất bạn khai dị ứng</span> ' : ""}${esc(statusText(x))}${x.label.status === "suggested" ? ' <span class="tag w">AI gợi ý (mô phỏng)</span>' : ""}</td></tr>`;
      }).join("")}</tbody></table>`;
      m.found = list.length;
      put($("#m-list"), html);
      put($("#m-panel"), m.sel && store.dish(m.sel) ? dishBody(store.dish(m.sel), "p") : '<p class="sub">Chọn một món trong bảng để xem nguồn giá, khối lượng và thông tin dị ứng.</p>');
      if (m.dlg) { const x = store.dish(m.sel); if (x) { put(m.dlg, dishBody(x, "s", true)); $(".sbo-dialog-head h2", m.dlg.closest("dialog")).textContent = x.name; } }
    }
  };
  function dishBody(x, p, noTitle) {
    const s = {}; ["low", "base", "high"].forEach((k) => { s[k] = engine.portionOf(x, k); });
    const src = x.source ? (x.source.url ? `<a href="${esc(x.source.url)}" target="_blank" rel="noopener noreferrer">${esc(x.source.label)}</a>` : esc(x.source.label)) + ", ghi nhận " + esc(x.source.observed.split("-").reverse().join("/")) : x.priceKind === "assumption" ? "Mức giá giả định, chưa có nguồn." : x.priceKind === "user" ? "Bạn nhập trong phiên này." : "Chưa có giá nên món này không được tính.";
    const row = (a, b, more) => `<div><dt>${a}</dt><dd>${b}</dd>${more ? `<dd class="w">${more}</dd>` : ""}</div>`;
    return `<div class="dd"><div class="dd-h">${Art.glyph(x.art, 76)}<div>${noTitle ? "" : `<h2>${esc(x.name)}</h2>`}${allergic(x) ? '<p><span class="tag strong">Có chất bạn khai dị ứng</span></p>' : ""}<p class="small sub">${groupName(x.group)}. ${esc(x.desc)} Hình minh họa.</p></div></div>
      ${x.label.status === "suggested" ? `<div class="note"><b>Nhãn do AI gợi ý (mô phỏng)</b><p class="small">Đang xếp vào nhóm ${groupName(x.group)}. Món chưa được tính cho tới khi bạn xác nhận hoặc sửa.</p><div class="row gapt"><button type="button" class="btn s" data-act="confirm" data-k="confirm" data-id="${esc(x.id)}">Nhãn này đúng</button><button type="button" class="btn s" data-act="edit" data-id="${esc(x.id)}">Sửa nhãn</button></div></div>` : ""}
      <dl class="dl">${row("Giá nguyên liệu", (x.pricePerKg ? F.money(x.pricePerKg) + "/kg " : "") + kindTag(x), src + (x.altPricePerKg ? ` ${esc(x.altNote || "Giá hàng hấp sẵn")}: ${F.money(x.altPricePerKg)}/kg.` : ""))}
        ${row("Độ tin cậy của giá", esc(x.confidence))}${row("Khối lượng mua, một phần", F.grams(x.portionG) + ' <span class="tag dash">' + (ui.own[x.id] ? "Bạn nhập" : "Giả định") + "</span>")}${row("Phần ăn được", Math.round(x.edibleRatio * 100) + "%", x.ratioAssumed ? "Tỷ lệ ăn được là giả định." : "")}
        ${s.base ? row("Giá trị tham chiếu một phần", value(s.base.value), `${F.grams(s.base.grams)} ăn được. Khoảng ước tính: ${F.money(s.low.value)} đến ${F.money(s.high.value)}.`) : ""}${row("Trong hồ sơ của bạn", "", esc(statusText(x)) + ".")}</dl>
      <fieldset class="alg"><legend><h3>Thông tin dị ứng</h3></legend>${D.allergens.map((a) => `<label for="${p}-al-${a.id}"><span>${a.name}</span><select id="${p}-al-${a.id}" data-al="${a.id}" data-id="${esc(x.id)}" data-k="al-${a.id}">${Object.keys(D.allergenStates).map((k) => `<option value="${k}"${x.allergens[a.id] === k ? " selected" : ""}>${D.allergenStates[k]}</option>`).join("")}</select></label>`).join("")}<p class="small sub">Đổi trạng thái để giả lập câu trả lời của nhà hàng. Món vẫn có thể nhiễm chéo, nên luôn hỏi lại tại chỗ.</p></fieldset>
      <div class="row"><button type="button" class="btn s" data-act="edit" data-fb data-k="edit" data-id="${esc(x.id)}">Sửa món</button><button type="button" class="btn s" data-act="del" data-id="${esc(x.id)}">Xóa khỏi vé ${store.tier().name}</button></div></div>`;
  }
  function openDish(id) {
    const x = store.dish(id); if (!x) return;
    SBO.dialog({ title: x.name, className: "sheet", body: dishBody(x, "s", true), onOpen: (el) => { ui.menu.dlg = $(".sbo-dialog-body", el); }, onClose: () => { ui.menu.dlg = null; const b = $(`[data-k="d-${CSS.escape(id)}"]`); if (b && document.activeElement === document.body) b.focus({ preventScroll: true }); } });
  }
  function openForm(id) {
    const x = id ? store.dish(id) : null, v = x ? { name: x.name, group: x.group, price: x.pricePerKg || "", portion: x.portionG, ratio: Math.round(x.edibleRatio * 100) } : { name: "", group: "", price: "", portion: "60", ratio: "100" };
    SBO.dialog({ title: x ? "Sửa món" : "Thêm món vào vé " + store.tier().name, className: "sheet", body: `<form data-form="dish" data-id="${x ? esc(x.id) : ""}" novalidate class="imp">${formBody(v, {}, !x)}</form>` });
  }
  const formBody = (v, errs, isNew) => dishFields(v, errs, "df", isNew, true) + `<p class="small sub">${isNew ? "Nhóm do bộ luật gợi ý phải được bạn xác nhận thì món mới được tính." : "Đổi tên hoặc nhóm món thì các xác nhận dị ứng cũ của nhà hàng mất hiệu lực."}</p><div class="row"><button type="submit" class="btn p">${isNew ? "Thêm món" : "Lưu thay đổi"}</button><button type="button" class="btn" data-close>Hủy</button></div>`;
  function submitDish(form) {
    const id = form.dataset.id, d = readDish(form), dlg = form.closest("dialog");
    if (!d.ok) { form.innerHTML = formBody(d.raw, d.errs, !id); $('[aria-invalid="true"]', form).focus(); return; }
    const v = d.val;
    if (id) {
      const x = store.dish(id), patch = {}; if (!x) return;
      if (v.name !== x.name) patch.name = v.name; if (v.group !== x.group) patch.group = v.group;
      if ((v.price || null) !== (x.pricePerKg || null)) patch.pricePerKg = v.price; if (v.portion !== x.portionG) { patch.portionG = v.portion; ui.own[id] = true; }
      if (v.ratio !== Math.round(x.edibleRatio * 100)) { patch.edibleRatio = v.ratio / 100; patch.ratioAssumed = false; }
      const cleared = store.updateDish(id, patch); dlg.close();
      SBO.toast(cleared ? "Đã lưu. Xác nhận dị ứng cũ đã bị xóa vì tên hoặc nhóm món thay đổi, hãy hỏi lại nhà hàng." : "Đã lưu thay đổi.");
    } else {
      const x = engine.newDish({ name: v.name, group: v.group, pricePerKg: v.price, portionG: v.portion, edibleRatio: v.ratio / 100 });
      if (form.dataset.own) ui.own[x.id] = true;
      store.addDish(x); ui.menu.sel = x.id; dlg.close();
      SBO.toast(`Đã thêm ${x.name} vào vé ${store.tier().name}.` + (isGap(x) ? " Món còn thiếu dữ liệu nên chưa được tính." : ""));
    }
  }

  /* ================= 4. Hồ sơ ================= */
  const tasteList = (likes, avoid, p) => store.dishes().map((x) => {
    const b = (key, label, on) => `<button type="button" data-act="taste" data-key="${key}" data-id="${esc(x.id)}" data-k="${p}-${key}-${esc(x.id)}" aria-pressed="${on}" aria-label="${label} ${esc(x.name)}">${label}</button>`;
    return `<li>${Art.glyph(x.art, 26)}<span>${esc(x.name)}</span><span class="pick">${b("likes", "Thích", likes.indexOf(x.id) >= 0)}${b("avoid", "Không ăn", avoid.indexOf(x.id) >= 0)}</span></li>`;
  }).join("");
  VIEWS.profile = {
    html: () => headHtml("Hồ sơ của bạn", "Khai càng đúng thì câu trả lời càng sát với bạn. Mọi thứ chỉ nằm trong trang này và mất khi tải lại.") + `<div class="split"><div class="stack"><section><h2>Bắt đầu từ một hồ sơ mẫu</h2><div class="row" id="p-pre"></div></section><section><h2>Sức ăn</h2><div>${ctl("cap", st().capacity, "Tính theo phần ăn được, không tính vỏ và xương. Mức của hồ sơ mẫu là giả định, hãy chỉnh theo bữa ăn bình thường của bạn.")}</div></section><div class="stack" id="p-rest"></div></div>
      <aside class="side" id="p-side" aria-label="Ảnh hưởng tới thực đơn"></aside></div>${stepnav("Tính kết quả")}`,
    mount() { this.refresh([]); },
    refresh(keys) {
      const s = st(), r = base();
      syncCtl("cap", s.capacity);
      put($("#p-pre"), `<div class="pick" role="group" aria-label="Hồ sơ mẫu">${D.profiles.map((p) => `<button type="button" data-act="profile" data-id="${p.id}" data-k="pp-${p.id}" aria-pressed="${isProfile(p.id)}">${esc(p.name)}</button>`).join("")}</div>`);
      if (!(keys.length && keys.every((k) => k === "capacity"))) {
        const check = (key, id, label, small) => `<label class="opt"><input type="checkbox" data-tog="${key}" value="${id}" data-k="${key}-${id}"${s[key].indexOf(id) >= 0 ? " checked" : ""}><b>${label}</b>${small ? `<small>${small}</small>` : ""}</label>`;
        put($("#p-rest"), `<section><h2>Dị ứng</h2><div class="note"><b>Món chưa xác minh sẽ bị loại.</b> <span>Khai báo ở đây không được lưu. Luôn hỏi lại nhà hàng trước khi ăn, vì món vẫn có thể nhiễm chéo.</span></div><fieldset class="gapt"><legend class="vh">Bạn dị ứng với</legend>${D.allergens.map((a) => check("allergies", a.id, a.name, a.hint)).join("")}</fieldset><p class="gapt" id="p-cnt"><b>${r.counts.eligible} trên ${r.counts.total} món được tính</b> với khai báo này.</p></section>
          <section><h2>Chế độ ăn</h2><fieldset><legend class="vh">Chế độ ăn</legend>${D.diets.map((d) => check("diets", d.id, d.name)).join("")}</fieldset></section>
          <section><h2>Bạn định ăn theo cách nào?</h2><fieldset><legend class="vh">Phong cách ăn</legend>${D.modes.map((m) => `<label class="opt"><input type="radio" name="mode" value="${m.id}" data-k="mode-${m.id}"${s.mode === m.id ? " checked" : ""}><b>${m.name}</b><small>${m.desc}</small></label>`).join("")}</fieldset></section>
          <section><h2>Khẩu vị</h2><details data-k="taste"><summary>Món thích và món không ăn <span class="sub">(${s.likes.length} thích, ${s.avoid.length} không ăn)</span></summary><div class="in"><p class="small sub">Món thích chỉ ảnh hưởng tới cách “Theo sở thích”. Món không ăn bị loại ở mọi cách.</p><ul class="taste c2 gapt">${tasteList(s.likes, s.avoid, "pt")}</ul></div></details></section>`);
      }
      const n = { a: r.counts.eligible, b: r.counts.unverified, u: r.counts.missing }; n.x = r.counts.total - n.a - n.b - n.u;
      const KEY = [["a", "Đang được tính"], ["b", "Loại vì chưa xác minh dị ứng"], ["u", "Chưa tính vì thiếu giá hoặc nhãn"], ["x", "Loại theo lựa chọn của bạn"]];
      put($("#p-side"), `<h2>${n.a} trên ${r.counts.total} món được tính</h2><div class="seg" aria-hidden="true">${KEY.filter((k) => n[k[0]]).map((k) => `<i class="${k[0]}" style="flex:${n[k[0]]} 1 0"></i>`).join("")}</div><ul class="key">${KEY.map((k) => `<li><i class="${k[0]}"></i><span>${k[1]}</span><b>${n[k[0]]} món</b></li>`).join("")}</ul>${r.excluded.length ? `<details data-k="px" class="gapt"><summary>Xem món bị loại và lý do</summary><div class="in">${excludedList(r)}</div></details>` : ""}`);
    }
  };
  const excludedList = (r) => `<ul class="ex">${r.excluded.map((e) => `<li>${Art.glyph(e.dish.art, 26)}<span>${esc(e.dish.name)}</span><small>${esc(e.reason)}</small></li>`).join("")}</ul>`;

  /* ================= 5. Tính toán ================= */
  VIEWS.optimize = {
    html() {
      const r = base(), out = {}, L = { avoid: "bạn không ăn", allergen: "có chất gây dị ứng", diet: "trái chế độ ăn", diet_unknown: "chưa rõ thành phần", unverified: "chưa xác minh dị ứng", label: "nhãn chưa xác nhận", price: "chưa có giá" };
      r.excluded.forEach((e) => { out[e.code] = (out[e.code] || 0) + 1; });
      const why = Object.keys(out).map((k) => out[k] + " món " + L[k]).join(", ");
      const list = [
        `Đọc ${r.counts.total} món của vé ${store.tier().name}, giữ ${r.counts.eligible} món${why ? `, tạm loại ${why}` : ""}`,
        `Ước tính thận trọng: giá bằng ${Math.round(S.scenarios.low.price * 100)}%, phần nhỏ hơn`, "Ước tính cơ sở: giá và khẩu phần tham chiếu", `Ước tính lạc quan: giá bằng ${Math.round(S.scenarios.high.price * 100)}%, phần lớn hơn`,
        `Đặt giá vé ${F.money(r.price)} lên biểu đồ`, `So ba ước tính với giá vé tại ${F.grams(r.capacity)} và xếp ${D.modes.length} phong cách ăn`
      ];
      return `<header class="head"><h1 id="o-h">Đang dựng đường hòa vốn</h1><p>Mô phỏng trên trình duyệt, không có AI chạy.</p></header><div class="opti"><div><ol class="steps">${list.map((t) => `<li>${t}</li>`).join("")}</ol><div class="row" id="o-act"><button type="button" class="btn p" data-go="results" data-k="o-go">Bỏ qua, xem kết quả</button><button type="button" class="btn" data-go="profile">Quay lại chỉnh hồ sơ</button></div></div><div id="o-chart" class="gapt"></div></div>`;
    },
    mount() {
      const r = base(), li = $$(".steps li"), still = SBO.reducedMotion(); mountChart("o-chart");
      const paint = (n) => charts["o-chart"].update(model(r, null, { stage: n, emptyText: n >= 5 ? "Chưa đủ dữ liệu để vẽ đường giá trị." : " " }));
      const done = () => {
        li.forEach((x) => x.classList.add("done")); paint(5); ui.computing = false; paintBar();
        $("#o-h").textContent = ok(r) ? "Đã có câu trả lời" : lab(r); const b = $('[data-k="o-go"]'); if (b) b.textContent = "Xem kết quả";
        say("Đã tính xong. " + lab(r) + ".");
      };
      if (still) { done(); return; }
      ui.computing = true; paintBar(); paint(0);
      [250, 650, 1080, 1510, 1940].forEach((ms, i) => later(() => { li[i].classList.add("done"); if (i) paint(i); }, ms));
      later(done, 2350); later(() => {
        /* Chỉ tự chuyển khi người dùng chưa làm gì khác; replace để nút Back không quay lại màn này */
        const a = document.activeElement, idle = !a || a === document.body || a === main || a.id === "o-h";
        if (ui.screen === "optimize" && idle && !$("dialog[open]")) location.replace("#/results");
      }, 3300);
    }
  };

  /* ================= 6. Kết quả ================= */
  const shortPct = (p) => (Math.abs(p) < 1 ? "chưa tới 1%" : F.num(Math.abs(p)) + "%");
  function questionsHtml() {
    ui.qs = store.questions();
    const note = ok(base()) ? "Câu đứng đầu ảnh hưởng tới kết luận nhiều nhất." : "Có câu trả lời cho các câu ưu tiên cao rồi hãy kết luận.";
    return `<p class="small sub">${note}</p><ol class="qs gapt">${ui.qs.map((q, i) => `<li><div><p>${esc(q.text)}</p><small>Ưu tiên ${esc(q.priority.toLowerCase())}. ${esc(q.why)}</small></div><button type="button" class="btn s" data-act="copyq" data-i="${i}" aria-label="Sao chép câu hỏi: ${esc(q.text)}">Sao chép</button></li>`).join("")}</ol><div class="row gapt"><button type="button" class="btn" data-act="copyall">Sao chép tất cả câu hỏi</button></div>`;
  }
  const assumptionsHtml = () => `<ul class="ex">${D.assumptions.map((a) => `<li class="plain">${esc(a.text)} <span class="small sub">(${esc(a.ref)})</span></li>`).join("")}</ul>`;
  function sourcesHtml(r) {
    const n = { sourced: 0, assumption: 0, user: 0, missing: 0 }; r.input.dishes.forEach((x) => { n[x.priceKind]++; });
    return `<p>Giá nguyên liệu trong thực đơn này: ${n.sourced} món có nguồn, ${n.assumption} món theo giá giả định, ${n.user} món do bạn nhập, ${n.missing} món chưa có giá. Độ tin cậy của các mức giá mẫu đều thấp. Nguồn và ngày ghi nhận của từng món nằm trong trang Thực đơn.</p><div class="gapt">${assumptionsHtml()}</div>`;
  }
  const allergyNote = () => (st().allergies.length ? `<p class="note gapt"><b>Bạn khai dị ứng ${allergyNames(st().allergies)}.</b> Trang này chỉ xét giá trị, không xác nhận món nào phù hợp với người dị ứng. Món được tính vẫn có thể nhiễm chéo, nên hãy hỏi lại nhà hàng trước khi ăn.</p>` : "");
  const excludedSum = (r) => `Món bị loại <span class="sub">(${r.excluded.length} món)</span>`;

  VIEWS.results = {
    html() {
      const r = base(), nav = stepnav();
      if (!ok(r)) return `<div class="verd">${rmark(r, 64)}<h1>${lab(r)}</h1><div class="txt"><p>${r.known ? "Không món nào đủ điều kiện để tính với hồ sơ này" : "Thông tin còn thiếu có thể làm đổi kết luận"}, nên trang này không đưa ra con số giá trị hay điểm hòa vốn.</p>${allergyNote()}</div></div>
        <section class="note"><h2>Vì sao</h2><p class="gapt">${esc(why(r))}</p><div class="row gapt"><button type="button" class="btn p" data-act="toverify">Mở thực đơn để cập nhật</button><button type="button" class="btn" data-go="profile">Xem lại hồ sơ</button></div></section>
        ${r.choosable ? `<section class="sec"><h2>Phong cách ăn</h2><p>Mỗi phong cách có kết luận riêng.</p><div class="modes" id="r-modes" role="group" aria-label="Phong cách ăn">${modesHtml(r)}</div></section>` : ""}
        <section class="sec"><h2>Hỏi nhà hàng trước khi mua</h2>${questionsHtml()}</section>
        <section class="sec"><details><summary>${excludedSum(r)}</summary><div class="in">${excludedList(r)}</div></details><details><summary>Nguồn và giả định</summary><div class="in">${sourcesHtml(r)}</div></details></section>${nav}`;
      return `<div class="verd" id="r-verd">${verdHtml(r)}</div>
        ${chartBlock("r-chart")}<div class="row gapt"><button type="button" class="btn" data-go="whatif">Thử sức ăn hoặc giá vé khác</button><button type="button" class="btn" data-go="compare">So với hạng vé kia</button></div>
        <section class="sec"><h2>Vì sao: từng món góp bao nhiêu</h2><p>Mỗi phong cách ăn có thực đơn và kết luận riêng. Chọn một cách, cả trang tính lại theo cách đó. Thực đơn ở ước tính cơ sở, trong ${F.grams(r.capacity)}. Đây là một cách ăn để so với giá vé, không phải mức cần đạt.</p><div class="modes" id="r-modes" role="group" aria-label="Phong cách ăn"></div><div id="r-sum"></div></section>
        <section class="sec"><details open><summary>Giá nguyên liệu lệch bao nhiêu thì kết luận đổi</summary><div class="in" id="r-sens"></div></details>
        <details open><summary>Câu hỏi cho nhà hàng</summary><div class="in" id="r-qs">${questionsHtml()}</div></details>
        <details><summary>${excludedSum(r)}</summary><div class="in">${r.excluded.length ? excludedList(r) : "<p>Không có món nào bị loại.</p>"}</div></details>
        <details><summary>Nguồn và giả định</summary><div class="in">${sourcesHtml(r)}</div></details></section>${nav}`;
    },
    mount() {
      if (!ok(base())) return;
      mountChart("r-chart"); this.refresh();
      watch($("#r-sum"), paintSum); watch($("#r-sens"), paintRuler);
    },
    refresh() {
      const r = base(), box = $("#r-modes"); if (!ok(r) || !box) return;
      put($("#r-verd"), verdHtml(r)); paintChart("r-chart", r); put($("#r-qs"), questionsHtml()); put(box, modesHtml(r));
      paintSum(); paintRuler();
    }
  };
  /* Chọn phong cách ăn. Có cả ở trang chưa đủ dữ liệu, vì phong cách kia có thể đã kết luận được */
  const modesHtml = (r) => {
    const first = D.modes[0].id, top = r.modes[first].value;
    return D.modes.map((m) => { const x = r.modes[m.id]; return `<button type="button" data-act="mode" data-id="${m.id}" data-k="mo-${m.id}" aria-pressed="${r.mode === m.id}"><b>${m.name}</b><span class="n">${x.known ? F.money(x.value) : ""}</span><small><b>${x.verdict.label}.</b> ${m.desc}${x.known ? ` So với vé: ${F.signed(F.gap(r.price, x.value))}${m.id === first ? "" : `; so với cách đầu: ${F.signed(F.gap(top, x.value))}`}.` : ""}${x.warning ? " " + esc(x.warning) : ""}</small></button>`; }).join("");
  };
  const verdHtml = (r) => `${rmark(r, 64)}<h1>${lab(r)}</h1><div class="txt"><p>${near(r)} ${esc(r.verdict.text)}</p><p>${sentence(r)}</p>${allergyNote()}</div>`;
  /* Một thanh xếp chồng: mỗi đoạn là một món, vạch đứt là giá vé */
  function paintSum() {
    const r = base(), m = r.menu, box = $("#r-sum"); if (!box || !ok(r)) return;
    if (!m.items.length) { put(box, "<p>Không có món nào đủ dữ liệu để xếp thực đơn.</p>"); return; }
    const scale = Math.max(m.value, r.price) * 1.05, w = box.clientWidth || 600, pos = (r.price / scale) * 100;
    const seg = m.items.map((x) => { const sh = x.value / scale, id = esc(x.dish.id); if (sh * w < 25) return `<i aria-hidden="true" data-hot="${id}" style="flex:0 0 ${(sh * 100).toFixed(2)}%"></i>`; return `<button type="button" data-act="hot" data-hot="${id}" data-k="hot-${id}" style="flex:0 0 ${(sh * 100).toFixed(2)}%" aria-label="${esc(x.dish.name)}: ${F.money(x.value)}">${sh * w > 82 ? `<span>${esc(x.dish.name.split(" ").slice(0, 2).join(" "))}<br>${F.moneyK(x.value)}</span>` : ""}</button>`; }).join("");
    put(box, `<div class="sum"><div class="sum-row">${seg}</div><div class="sum-t${pos > 70 ? " r" : ""}" style="left:${pos.toFixed(2)}%"><b>Vé ${F.money(r.price)}</b></div></div><p class="sum-c" id="sum-c">${sumText(r)}</p>
      <table class="ledger mm gapt"><caption class="vh">Thực đơn đề xuất</caption><thead><tr><th scope="col">Món</th><th scope="col" class="n">Số phần</th><th scope="col" class="n">Ăn được</th><th scope="col" class="n">Giá trị</th><th scope="col" class="hide-m">Căn cứ giá</th></tr></thead><tbody>${m.items.map((x) => `<tr data-hot="${esc(x.dish.id)}"><td><span class="nm">${Art.glyph(x.dish.art, 28)}<span>${esc(x.dish.name)}</span></span></td><td class="n">${x.portions}</td><td class="n">${F.grams(x.grams)}</td><td class="n">${F.money(x.value)}</td><td class="hide-m">${kindTag(x.dish)}</td></tr>`).join("")}</tbody><tfoot><tr><td>Tổng</td><td class="n">${m.portions}</td><td class="n">${F.grams(m.grams)}</td><td class="n">${F.money(m.value)}</td><td class="hide-m"></td></tr></tfoot></table>`);
  }
  const sumText = (r) => `Tổng ${value(r.menu.value)} so với vé ${price(r.price)}, chênh <b>${F.signed(r.menu.diff)}</b> ở ước tính cơ sở.`;
  function setHot(id, announce) {
    $$("[data-hot]").forEach((e) => e.classList.toggle("hot", !!id && e.dataset.hot === id));
    const c = $("#sum-c"); if (!c) return;
    const r = base(), x = id ? r.menu.items.filter((i) => i.dish.id === id)[0] : null;
    c.innerHTML = x ? `<b>${esc(x.dish.name)}</b>: ${x.portions} phần, ${F.grams(x.grams)}, ${value(x.value)}, bằng ${F.num((x.value / r.menu.value) * 100)}% tổng thực đơn.` : sumText(r);
    if (announce && x) say(c.textContent);
  }
  /* Thước độ nhạy: phần tô xanh là khoảng giá mà kết luận giữ nguyên */
  function paintRuler() {
    const r = base(), box = $("#r-sens"), z = r.sensitivity; if (!box) return;
    const inR = (p) => p != null && Math.abs(p) <= 120, vals = [z.downPct, z.upPct].filter(inR).map(Math.abs);
    const lim = Math.max(40, Math.ceil((Math.max(0, ...vals) * 1.3) / 10) * 10), pos = (p) => ((p + lim) / (2 * lim)) * 100, w = box.clientWidth || 600;
    const a = inR(z.downPct) ? pos(z.downPct) : 0, b = inR(z.upPct) ? pos(z.upPct) : 100;
    const tick = (p, to, down) => {
      if (!inR(p)) return "";
      const x = pos(p), roomy = ((down ? x : 100 - x) / 100) * w > 165, cls = down === roomy ? "r" : "l";
      return `<div class="tk ${cls}" style="left:${x.toFixed(2)}%"><span class="up">${F.pct(p)}</span><span class="dn">${to.label}</span></div>`;
    };
    const crowded = [z.downPct, z.upPct].some((p) => inR(p) && Math.abs(p) < lim * 0.25), line = [];
    line.push(z.downPct != null ? `Nếu mọi giá nguyên liệu cùng thấp hơn ${shortPct(z.downPct)}, kết luận chuyển thành “${z.downTo.label}”.` : "Giá nguyên liệu thấp hơn nữa thì kết luận vẫn là mức thấp nhất.");
    line.push(z.upPct != null ? `Nếu cùng cao hơn ${shortPct(z.upPct)}, kết luận chuyển thành “${z.upTo.label}”.` : "Giá cao hơn nữa thì kết luận vẫn là mức cao nhất.");
    put(box, `<p>${line.join(" ")}</p><div class="ruler" aria-hidden="true"><div class="ax"></div><div class="mid" style="left:${a.toFixed(2)}%;width:${(b - a).toFixed(2)}%"></div>${tick(z.downPct, z.downTo, true)}${tick(z.upPct, z.upTo, false)}<div class="tk z" style="left:50%">${crowded ? "" : '<span class="up">0%</span>'}</div></div><p class="small sub">Phần tô xanh là khoảng mà kết luận giữ nguyên “${lab(r)}”. 0% là mức giá đang dùng; thước dài từ −${lim}% đến +${lim}%.</p>`);
  }

  /* ================= 7. Thử thay đổi ================= */
  VIEWS.whatif = {
    html: () => headHtml("Nếu khác đi thì sao?", "Đổi một điều rồi xem đường mới so với đường hiện tại, vẽ mờ phía sau. Hồ sơ của bạn giữ nguyên cho tới khi bấm áp dụng.") + `<div class="wi"><div>${chartBlock("w-chart")}</div>
      <div class="wi-c">${ctl("cap", shown().capacity)}${ctl("price", shown().price)}<div id="w-opt" class="wi-c"></div></div></div>
      <div class="wi-b"><section class="sec"><h2>Trước và sau</h2><div id="w-tab" class="gapt"></div></section><section class="sec"><h2>Bản đồ sức ăn và giá vé</h2><p>Chạm vào một điểm để thử cặp đó. Ba đường ranh giới chính là ba đường xanh ở trên.</p><div id="w-map"></div></section></div>
      <section class="sec"><details><summary>Đổi món thích và món không ăn trong bản thử</summary><div class="in"><ul class="taste c2" id="w-taste"></ul></div></details></section>${stepnav()}`,
    mount() { mountChart("w-chart", true); this.refresh(); watch($("#w-map"), paintMap); },
    refresh() {
      const r = trial(), b = base(), on = simChanged();
      paintChart("w-chart", r, on ? { curve: b.curve, price: b.price, capacity: b.capacity, known: ok(b) } : null);
      syncCtl("cap", r.capacity); syncCtl("price", r.price); paintBA(b, r); paintMap();
      if (ui.live) return;
      const mode = simVal("mode"), max = simVal("maxPortions"), pre = store.dishes().some((x) => x.altPricePerKg), al = st().allergies;
      put($("#w-opt"), `<div><h3>Phong cách ăn</h3><div class="pick gapt" role="group" aria-label="Phong cách ăn">${D.modes.map((m) => `<button type="button" data-act="simmode" data-id="${m.id}" data-k="sm-${m.id}" aria-pressed="${mode === m.id}">${m.name}</button>`).join("")}</div></div>
        <div><h3>Số phần tối đa mỗi món</h3><div class="pick gapt" role="group" aria-label="Số phần tối đa mỗi món">${[1, 2, 3].map((n) => `<button type="button" data-act="simmax" data-id="${n}" data-k="sx-${n}" aria-pressed="${max === n}">${n} phần</button>`).join("")}</div></div>
        <label class="sw-row"><b>Ghẹ, cua là hàng hấp sẵn</b><input type="checkbox" role="switch" data-sim="precooked" data-k="pre"${simVal("precooked") ? " checked" : ""}><small>${pre ? "Giá tham chiếu của hàng hấp sẵn thấp hơn nhiều so với hàng sống." : "Thực đơn này không có ghẹ hoặc cua, nên công tắc không làm đổi kết quả."}</small></label>
        ${al.length ? `<p class="small sub">Dị ứng đã khai (${allergyNames(al)}) vẫn áp dụng trong bản thử.</p>` : ""}
        <div class="wi-act"><button type="button" class="btn p" data-act="simapply"${profileChanges().length ? "" : " disabled"}>Áp dụng vào hồ sơ</button><button type="button" class="btn" data-act="simreset"${on ? "" : " disabled"}>Đặt lại</button><p class="small sub">Áp dụng sức ăn, sở thích và phong cách ăn. Giá vé, số phần tối đa và loại hàng chỉ để thử, không được áp dụng.</p></div>`);
      put($("#w-taste"), tasteList(simVal("likes"), simVal("avoid"), "wt"));
    }
  };
  function paintBA(a, b) {
    const both = ok(a) && ok(b), m = (r, fn) => (ok(r) ? fn(r) : "Chưa có số"), dm = (x, y) => (F.gap(x, y) === 0 ? "Không đổi" : F.signed(F.gap(x, y)));
    const row = (n, x, y, d) => `<tr><th scope="row">${n}</th><td class="n">${x}</td><td class="n">${y}</td><td class="n chg">${d}</td></tr>`;
    const be = (r) => (r.breakEven.base == null ? "Chưa đạt" : F.grams(r.breakEven.base)), dg = (x, y) => (x === y ? "Không đổi" : x == null || y == null ? "Đổi" : (y > x ? "+" : "−") + F.grams(Math.abs(y - x)));
    const KEY = [["low", "Thận trọng"], ["base", "Cơ sở"], ["high", "Lạc quan"]];
    put($("#w-tab"), `<p><b>${lab(a) === lab(b) ? `Kết luận vẫn là “${lab(b)}”` : `Kết luận đổi từ “${lab(a)}” thành “${lab(b)}”`}</b>${b.near && ok(b) ? ", sát ngưỡng" : ""}.${ok(b) ? "" : " " + esc(why(b))}</p><div class="scroll"><table class="ledger ba gapt"><thead><tr><th scope="col">So sánh</th><th scope="col" class="n">Hiện tại</th><th scope="col" class="n">Bản thử</th><th scope="col" class="n">Chênh</th></tr></thead><tbody>
      ${row("Phong cách ăn", `<span class="wr">${engine.modeOf(a.mode).name}</span>`, `<span class="wr">${engine.modeOf(b.mode).name}</span>`, a.mode === b.mode ? "Không đổi" : "Đổi")}${row("Giá vé", F.money(a.price), F.money(b.price), dm(a.price, b.price))}${row("Sức ăn", F.grams(a.capacity), F.grams(b.capacity), dg(a.capacity, b.capacity))}
      ${KEY.map((k) => row(k[1], m(a, (r) => F.money(r.ceiling[k[0]])), m(b, (r) => F.money(r.ceiling[k[0]])), both ? dm(a.ceiling[k[0]], b.ceiling[k[0]]) : "Không so")).join("")}
      ${row("Hòa vốn cơ sở", m(a, be), m(b, be), both ? dg(a.breakEven.base, b.breakEven.base) : "Không so")}${row("Thực đơn đề xuất", m(a, (r) => F.money(r.menu.value)), m(b, (r) => F.money(r.menu.value)), both ? dm(a.menu.value, b.menu.value) : "Không so")}</tbody></table></div>`);
  }
  function paintMap() {
    const box = $("#w-map"), r = trial(), b = base(); if (!box) return;
    if (!ok(r)) { if (!$(".empty", box)) box.innerHTML = '<div class="empty"><p>Chưa đủ dữ liệu nên không vẽ bản đồ. Cập nhật thực đơn trước.</p><button type="button" class="btn" data-act="toverify">Mở thực đơn để cập nhật</button></div>'; return; }
    if (!$("#w-rg")) box.innerHTML = '<div class="rg"><div id="w-rg"></div></div><ul class="rk"><li><i class="k3"></i><span>Đáng: cả ba ước tính đạt giá vé</span></li><li><i class="k2"></i><span>Nghiêng về đáng: hai ước tính đạt</span></li><li><i class="k1"></i><span>Nghiêng về không đáng: một ước tính đạt</span></li><li><i></i><span>Không đáng: không ước tính nào đạt</span></li></ul><p class="small sub gapt">Bản đồ chỉ đếm số ước tính đạt giá vé, chưa xét trường hợp thiếu dữ liệu. Chấm đặc là cặp đang thử, vòng tròn rỗng là hiện tại.</p>';
    Chart.regions($("#w-rg"), { curve: r.curve, capacity: r.capacity, price: r.price, ghost: simChanged() ? { capacity: b.capacity, price: b.price } : null, desc: `Bản đồ mức kết luận theo sức ăn 150 đến 800 g và giá vé 200.000đ đến 1.200.000đ. Cặp đang thử: ${F.grams(r.capacity)}, vé ${F.money(r.price)}, ${r.passed} trên 3 ước tính đạt giá vé. Dùng hai slider để thử cặp khác.`, onPick: (g, p) => { ui.say = true; store.setSim({ capacity: g, price: p }); } });
  }

  /* ================= 8. So sánh hạng vé ================= */
  VIEWS.compare = {
    html: () => headHtml("Có nên nâng hạng vé?", "Hai hạng vé, cùng một hồ sơ, trên cùng một trục tiền.") + `<div class="row" id="c-pre"></div><div id="c-body" class="gapt"></div>${stepnav()}<p class="gapt"><button type="button" class="link" data-act="restart">Làm lại từ đầu với dữ liệu mẫu</button></p>`,
    mount() { this.refresh(); },
    refresh() {
      const s = st(), c = store.compare(), T = { standard: c.standard, premium: c.premium }, ids = ["standard", "premium"], menu = { standard: store.dishes("standard"), premium: store.dishes("premium") };
      put($("#c-pre"), `<div class="pick" role="group" aria-label="Hồ sơ mẫu">${D.profiles.map((p) => `<button type="button" data-act="profile" data-id="${p.id}" data-k="cp-${p.id}" aria-pressed="${isProfile(p.id)}">${esc(p.name)}</button>`).join("")}</div><div class="pick" role="group" aria-label="Nhà hàng">${D.restaurants.map((r) => `<button type="button" data-act="rest" data-id="${r.id}" data-k="cr-${r.id}" aria-pressed="${s.restaurantId === r.id}">${esc(r.name)}</button>`).join("")}</div>`);
      const known = c.code !== "insufficient" && ids.every((k) => ok(T[k])), own = c.code !== "insufficient" && !known;
      const top = Math.max(...ids.map((k) => Math.max(T[k].price, ok(T[k]) ? T[k].ceiling.high : 0))) * 1.03, at = (v) => ((v / top) * 100).toFixed(2) + "%";
      const lane = (k) => {
        const r = T[k], n = store.tier(k).name, x = r.ceiling, on = ok(r);
        /* Nhãn rộng khoảng 45px trên thanh hẹp nhất khoảng 480px: gần nhau dưới 10% thì ghi thành một dòng bên dưới */
        const tight = on && Math.min(x.base - x.low, x.high - x.base) / top < 0.1;
        return `<div class="lane${tight ? " tight" : ""}"><h3>${rmark(r, 30)}<span>${n}: ${lab(r)}</span>${near(r)}</h3><div class="trk" role="img" aria-label="${n}, vé ${F.money(r.price)}. ${on ? `Giá trị tham chiếu từ ${F.money(x.low)} đến ${F.money(x.high)}, cơ sở ${F.money(x.base)}.` : "Chưa đủ dữ liệu để vẽ khoảng giá trị."}">${on ? `<div class="rng" style="left:${at(x.low)};width:${(((x.high - x.low) / top) * 100).toFixed(2)}%"></div>` : ""}<div class="p" style="left:${at(r.price)}"><b>Vé ${F.moneyK(r.price)}</b></div>${on ? `<div class="dot" style="left:${at(x.base)}"></div>${["low", "base", "high"].map((q) => `<span class="lb" style="left:${at(x[q])}"><b>${F.moneyK(x[q])}</b></span>`).join("")}` : ""}</div>${on ? `<p class="lbrow small"><span>Thận trọng <b>${F.moneyK(x.low)}</b></span><span>Cơ sở <b>${F.moneyK(x.base)}</b></span><span>Lạc quan <b>${F.moneyK(x.high)}</b></span></p>` : `<div class="lack"><p class="small">Chưa vẽ khoảng giá trị. ${esc(why(r))}</p>${r.counts.unverified + r.counts.missing || !r.counts.total ? `<button type="button" class="btn s" data-act="toverify" data-tier="${k}">Xác minh món của vé ${n}</button>` : '<button type="button" class="btn s" data-go="profile">Xem lại hồ sơ</button>'}</div>`}</div>`;
      };
      const step = top > 1300000 ? 500000 : 250000, ticks = []; for (let t = 0; t <= top; t += step) ticks.push(`<span style="left:${at(t)}">${t ? F.moneyK(t) : "0"}</span>`);
      const dmax = Math.max(Math.abs(c.priceDiff), Math.abs(c.valueGap), 1), bar = (v) => ((Math.abs(v) / dmax) * 100).toFixed(2) + "%", dir = (v) => (v >= 0 ? "cao hơn" : "thấp hơn");
      const only = (a, b) => {
        const l = menu[a].filter((x) => !menu[b].some((y) => y.id === x.id));
        return `<div><h3>Chỉ có ở ${store.tier(a).name} (${l.length} món)</h3>${l.length ? `<ul class="only gapt">${l.map((x) => { const k = engine.classify(x, T[a].input); return `<li>${Art.glyph(x.art, 28)}<span>${esc(x.name)}<br><span class="small sub">${k.cls === "A" ? `${F.money(v100(x))} mỗi 100 g ăn được` : esc(k.reason)}</span></span></li>`; }).join("")}</ul>` : '<p class="sub">Không có món riêng.</p>'}</div>`;
      };
      put($("#c-body"), `<div class="cmpv"><h2>${own ? "Chưa có món nào để so sánh" : esc(c.title)}</h2><p>${own ? "Ít nhất một hạng không còn món nào sau khi xét lựa chọn của bạn, nên trang này không so giá trị. Xem lại dị ứng, chế độ ăn và món không ăn trong hồ sơ." : esc(c.text)}</p></div><div class="lanes">${ids.map(lane).join("")}<div class="axis" aria-hidden="true">${ticks.join("")}</div><p class="small sub">Thanh xanh: ước tính thận trọng đến lạc quan. Chấm: cơ sở. Vạch đứt đỏ mận: giá vé. Chữ k là nghìn đồng.</p></div>
        <section class="sec"><h2>${known ? "Trả thêm bao nhiêu, nhận thêm bao nhiêu" : "Chênh lệch giá vé"}</h2><div class="delta gapt"><div><span>Vé Premium ${dir(c.priceDiff)}</span><b class="t">${F.money(Math.abs(c.priceDiff))}</b><i class="dt" style="width:${known ? bar(c.priceDiff) : "100%"}"></i></div>${known ? `<div><span>Giá trị tham chiếu cơ sở của Premium ${dir(c.valueGap)}</span><b class="v">${F.money(Math.abs(c.valueGap))}</b><i class="dv" style="width:${bar(c.valueGap)}"></i></div>` : ""}</div>
        <p class="gapt">${known ? `Ở ước tính cơ sở, giá trị nguyên liệu so với giá vé: Standard <b>${F.signed(c.margins.standard)}</b>, Premium <b>${F.signed(c.margins.premium)}</b>.` : own ? "Chưa so được giá trị, vì ít nhất một hạng không có món nào được tính." : "Chưa so được giá trị, vì ít nhất một hạng còn thiếu dữ liệu."}</p></section>
        <section class="sec"><h2>Thực đơn khác nhau ở đâu</h2><div class="two gapt">${only("premium", "standard")}${only("standard", "premium")}</div></section>`);
    }
  };

  /* ================= Hành động ================= */
  function copy(text) {
    const fallback = () => SBO.dialog({ title: "Sao chép câu hỏi", body: `<p>Trình duyệt không cho chép tự động. Nội dung đã được chọn sẵn, hãy nhấn Command C hoặc Ctrl C.</p><textarea class="gapt" readonly aria-label="Câu hỏi cho nhà hàng">${esc(text)}</textarea>`, onOpen: (el) => { const t = $("textarea", el); t.focus(); t.select(); } });
    if (!navigator.clipboard || !navigator.clipboard.writeText) { fallback(); return; }
    navigator.clipboard.writeText(text).then(() => SBO.toast("Đã sao chép.", { key: "copy" }), fallback);
  }
  let countTimer = 0;
  function listMenu(count) { VIEWS.menu.refresh(); if (count) { clearTimeout(countTimer); countTimer = setTimeout(() => { if (ui.screen === "menu") say(ui.menu.found ? ui.menu.found + " món khớp." : "Không có món nào khớp."); }, 500); } }
  const ACT = {
    skip(el, e) { e.preventDefault(); main.focus(); },
    theme() { store.set({ theme: st().theme === "dark" ? "light" : "dark" }); },
    more() { SBO.dialog({ title: "Thêm", className: "sheet", body: `<div class="more">${["home", "optimize", "compare"].map((id) => `<button type="button" data-go="${id}"${cur(ui.screen === id)}>${nameOf(id)}</button>`).join("")}${themeBtn()}<h3 class="xlink">Chuyển concept</h3>${conceptLinks()}</div>` }); links(); },
    step(el) { const c = el.closest("[data-ctl]").dataset.ctl, now = c === "cap" ? shown().capacity : shown().price; setCtl(c, now + +el.dataset.d * CTL[c].big, true); },
    begin() {
      const s = st().sim, keep = s && ["capacity", "likes", "avoid", "mode"].some((k) => k in s && String(s[k]) !== String(st()[k]));
      if (keep) { store.applySim(); SBO.toast("Đã đưa sức ăn, sở thích và phong cách ăn của bản thử vào hồ sơ. Giá vé lấy theo hạng bạn chọn.", { key: "sim" }); } else store.resetSim();
      SBO.go("restaurant");
    },
    /* Hồ sơ mẫu thay cả phần dị ứng, nên hỏi lại nếu người dùng đã tự khai */
    profile(el) {
      const p = SBO.by(D.profiles, el.dataset.id), lost = store.customized() ? st().allergies.filter((a) => p.allergies.indexOf(a) < 0) : [];
      if (!lost.length) { ACT.profileok(el); return; }
      SBO.dialog({ title: "Bỏ khai báo dị ứng?", body: `<p>Hồ sơ mẫu “${esc(p.name)}” sẽ thay khai báo của bạn. Dị ứng ${allergyNames(lost)} sẽ không còn được xét.</p><div class="row gapt"><button type="button" class="btn p" data-close>Giữ khai báo của tôi</button><button type="button" class="btn" data-close data-act="profileok" data-id="${p.id}">Dùng hồ sơ mẫu</button></div>` });
    },
    profileok(el) { ui.say = true; store.setProfile(el.dataset.id, { confirmed: true }); },
    tier(el) { ui.say = true; store.set({ tierId: el.dataset.id }); },
    rest(el) { ui.say = true; store.set({ restaurantId: el.dataset.id }); },
    imptab(el) { ui.imp.tab = el.dataset.id; ui.imp.res = null; ui.imp.errs = {}; paintImport(); },
    sample() { const t = ui.imp.tab; ui.imp.text[t] = t === "csv" ? D.sampleCsv : D.sampleMenuText; ui.imp.res = null; paintImport(); },
    file() { $("#imp-file").click(); },
    impdrop(el) { ui.imp.res.rows.splice(+el.dataset.i, 1); paintPreview(); $("#imp-h").focus(); },
    impclear() { ui.imp.res = null; paintPreview(); const b = $("#imp button[type=submit]"); if (b) b.focus(); },
    impadd() {
      const rows = ui.imp.res.rows, wait = rows.filter((x) => isGap(x.dish)).length;
      rows.forEach((x) => { if (x.own) ui.own[x.dish.id] = true; store.addDish(x.dish); });
      if (ui.imp.tab === "hand") { ui.imp.vals = null; ui.imp.own = false; } else ui.imp.text[ui.imp.tab] = "";
      ui.imp.res = null; paintImport();
      const b = $('[data-act="imptab"][aria-pressed="true"]'); if (b) b.focus();
      SBO.toast(`Đã thêm ${rows.length} món vào vé ${store.tier().name}.` + (wait ? ` ${wait} món còn thiếu giá hoặc chưa xác nhận nhãn nên chưa được tính.` : ""), { action: "Mở thực đơn", onAction: () => SBO.go("menu") });
    },
    flag(el) { ui.menu.flag = el.dataset.id; listMenu(true); },
    clearq() { ui.menu.q = ""; ui.menu.group = ""; ui.menu.flag = "all"; $("#m-q").value = ""; $("#m-g").value = ""; listMenu(); $("#m-q").focus(); },
    sort(el) { const m = ui.menu, id = el.dataset.id; if (m.sort === id) m.dir = -m.dir; else { m.sort = id; m.dir = id === "name" || id === "group" ? 1 : -1; } listMenu(); },
    pickdish(el) { ui.menu.sel = el.dataset.id; listMenu(); if (!wide()) openDish(el.dataset.id); },
    add() { openForm(null); },
    edit(el) { openForm(el.dataset.id); },
    confirm(el) {
      const id = el.dataset.id; store.confirmLabel(id);
      if (store.dish(id).pricePerKg) say("Đã xác nhận nhãn.");
      else SBO.toast("Đã xác nhận nhãn. Món vẫn chưa được tính vì chưa có giá.", { key: "label:" + id, action: "Nhập giá", onAction: () => openForm(id) });
    },
    del(el) {
      const id = el.dataset.id, x = store.dish(id), dlg = el.closest("dialog"), tier = store.tier(); if (dlg) dlg.close();
      if (!x || !store.dishes().some((y) => y.id === id)) return;
      const undo = store.removeDish(id); ui.menu.sel = null;
      SBO.toast(`Đã xóa ${x.name} khỏi vé ${tier.name}.`, { action: "Hoàn tác", onAction: () => { ui.menu.sel = id; undo(); } });
      if (ui.screen === "menu") $("#m-q").focus({ preventScroll: true });
    },
    taste(el) {
      const key = el.dataset.key, id = el.dataset.id; if (ui.screen !== "whatif") { store.toggle(key, id); return; }
      const other = key === "likes" ? "avoid" : "likes", list = simVal(key), has = list.indexOf(id) >= 0, p = {};
      p[key] = has ? list.filter((x) => x !== id) : list.concat(id); if (!has) p[other] = simVal(other).filter((x) => x !== id);
      ui.say = true; store.setSim(p);
    },
    mode(el) { ui.say = true; store.set({ mode: el.dataset.id }); },
    hot(el) { setHot(el.dataset.hot, true); },
    copyq(el) { copy(ui.qs[+el.dataset.i].text); },
    copyall() { copy(ui.qs.map((q) => "- " + q.text).join("\n")); },
    /* Mở thực đơn của đúng hạng đang thiếu dữ liệu, lọc sẵn món cần xử lý */
    toverify(el) {
      const t = el.dataset.tier; if (t && t !== st().tierId) store.set({ tierId: t });
      const n = base().counts; ui.menu.q = ""; ui.menu.group = ""; ui.menu.flag = n.unverified ? "open" : n.missing ? "gap" : "all";
      SBO.go("menu");
    },
    simmode(el) { ui.say = true; store.setSim({ mode: el.dataset.id }); },
    simmax(el) { ui.say = true; store.setSim({ maxPortions: +el.dataset.id }); },
    simreset() { ui.say = true; store.resetSim(); const r = $("#cap-r"); if (r) r.focus({ preventScroll: true }); },
    simapply() {
      const what = profileChanges(); if (!what.length) return;
      store.applySim(); $("#cap-r").focus({ preventScroll: true });
      SBO.toast(`Đã áp dụng vào hồ sơ: ${what.join(", ")}. Giá vé và các giả định khác trở về như cũ.`, { key: "sim" });
    },
    restart() { Object.assign(ui, freshInput(), { people: null, own: {} }); store.reset(); SBO.go("home"); }
  };

  /* ================= Sự kiện: gắn một lần ================= */
  document.addEventListener("click", (e) => {
    if (!e.target.closest) return;
    const go = e.target.closest("[data-go]"); if (go) { SBO.go(go.dataset.go); return; }
    const a = e.target.closest("[data-act]"); if (a && ACT[a.dataset.act]) ACT[a.dataset.act](a, e);
  });
  document.addEventListener("input", (e) => {
    const t = e.target, c = t.closest("[data-ctl]"), f = t.closest('[data-form="import"]');
    if (c && t.type === "range") { setCtl(c.dataset.ctl, +t.value, false); return; }
    if (t.id === "m-q") { ui.menu.q = t.value; listMenu(true); return; }
    if (t.name === "portion") { if (f) ui.imp.own = true; else if (t.form) t.form.dataset.own = "1"; }
    if (!f || t.type === "file") return;
    /* Giữ chữ đang nhập dở để đổi cách nhập không bị mất */
    if (t.dataset.imp) ui.imp.text[t.dataset.imp] = t.value; else ui.imp.vals = readDish(f).raw;
    if (ui.imp.res) { ui.imp.res = null; paintPreview(); }
  });
  document.addEventListener("change", (e) => {
    const t = e.target, c = t.closest("[data-ctl]");
    if (c) { setCtl(c.dataset.ctl, t.value === "" ? NaN : +t.value, true); return; }
    if (t.id === "m-g") { ui.menu.group = t.value; listMenu(true); }
    else if (t.id === "m-s") { const p = t.value.split(":"); ui.menu.sort = p[0]; ui.menu.dir = +p[1]; listMenu(); }
    else if (t.id === "imp-file") { const f = t.files[0]; if (f) f.text().then((x) => { ui.imp.text.csv = x.slice(0, 20000); ui.imp.res = null; if (ui.screen === "restaurant") paintImport(); }, () => SBO.toast("Không đọc được tệp này. Hãy mở tệp rồi dán nội dung vào ô.")); }
    else if (t.name === "rest") { ui.say = true; store.set({ restaurantId: t.value }); }
    else if (t.name === "mode") store.set({ mode: t.value });
    else if (t.dataset.tog) { ui.say = true; store.toggle(t.dataset.tog, t.value); }
    else if (t.dataset.al) { ui.say = true; store.setAllergen(t.dataset.id, t.dataset.al, t.value); }
    else if (t.dataset.sim) { ui.say = true; store.setSim({ precooked: t.checked }); }
  });
  document.addEventListener("submit", (e) => {
    const f = e.target; e.preventDefault();
    if (f.dataset.form === "dish") { submitDish(f); return; }
    if (f.dataset.form !== "import") return;
    const m = ui.imp; m.errs = {};
    if (m.tab === "hand") {
      const d = readDish(f); m.vals = d.raw; m.errs = d.errs;
      m.res = d.ok ? { rows: [{ line: 1, own: m.own, dish: engine.newDish({ name: d.val.name, group: d.val.group, pricePerKg: d.val.price, portionG: d.val.portion }) }], skipped: [], errors: [] } : null;
    } else if (m.tab === "csv") {
      m.res = engine.parseCsv(m.text.csv);
      const lines = m.text.csv.split(/\r?\n/);
      m.res.rows.forEach((x) => { x.own = !!((lines[x.line - 1] || "").split(",")[3] || "").trim(); });
    }
    else if (m.tab === "text") m.res = engine.parseText(m.text.text);
    else if (/^https?:\/\/[^\s/]+\.[^\s]+$/i.test(m.text.url.trim())) m.res = engine.parseText(D.sampleMenuText);
    else { m.errs = { url: "Nhập địa chỉ đầy đủ, bắt đầu bằng https://" }; m.res = null; }
    paintImport();
    const to = m.res ? $("#imp-h") : $('#imp [aria-invalid="true"]'); if (to) to.focus();
  });
  document.addEventListener("mouseover", (e) => {
    if (ui.screen !== "results" || !e.target.closest) return;
    const h = e.target.closest("[data-hot]"); if (h) { if (!h.classList.contains("hot")) setHot(h.dataset.hot); } else if ($("[data-hot].hot")) setHot(null);
  });
  document.addEventListener("focusin", (e) => { if (ui.screen === "results" && e.target.dataset && e.target.dataset.hot) setHot(e.target.dataset.hot); });

  /* ================= Vòng cập nhật ================= */
  store.subscribe((state, keys) => {
    if (keys.some((k) => k !== "sim" && k !== "theme")) baseRes = null;
    if (keys.some((k) => k === "menus" || k === "restaurantId" || k === "mode" || k === "reset")) ui.people = null;
    pend = (pend || []).concat(keys);
    if (!frame) frame = requestAnimationFrame(flush);
  });
  function flush() {
    frame = 0; const keys = pend || []; pend = null; if (!ui.screen) return;
    links();
    if (keys.every((k) => k === "theme")) { $$('[data-act="theme"]').forEach((b) => { b.textContent = st().theme === "dark" ? "Dùng nền sáng" : "Dùng nền tối"; }); return; }
    /* Hoàn tác xóa món từ toast có thể xảy ra ở màn hình khác: dựng lại màn đang mở */
    if ((ui.screen === "results" || ui.screen === "optimize") && keys.some((k) => k !== "sim" && k !== "theme" && k !== "mode")) { render(ui.screen); return; }
    /* Đổi phong cách ăn có thể đi từ có kết luận sang chưa đủ dữ liệu hoặc ngược lại: hai trang khác hẳn nhau nên phải dựng lại */
    if (ui.screen === "results" && !(ok(base()) && $("#r-verd"))) {
      render("results"); const b = $(`[data-k="mo-${st().mode}"]`); if (b) b.focus({ preventScroll: true });
      say(engine.modeOf(st().mode).name + ": " + lab(base()) + "."); return;
    }
    paintBar();
    const v = VIEWS[ui.screen]; if (v.refresh) v.refresh(keys);
    if (ui.say) { ui.say = false; const r = shown(); say(lab(r) + ". " + strip(sentence(r))); }
    ui.live = false;
  }
  function render(id) {
    timers.forEach(clearTimeout); timers = []; observers.forEach((stop) => stop()); observers = [];
    Object.keys(charts).forEach((k) => charts[k].destroy()); charts = {};
    cancelAnimationFrame(frame); frame = 0; pend = null; baseRes = null;
    ui.screen = id; ui.live = false; ui.say = false; ui.computing = false;
    paintNav(); paintBar();
    main.innerHTML = VIEWS[id].html(); VIEWS[id].mount();
  }
  SBO.start({ concept: "b", render: render });
})();
