/* Concept D, thử nghiệm một màn hình Kết quả. Mọi con số lấy từ engine và store dùng chung, trang này chỉ trình bày. */
(function () {
  "use strict";
  var SBO = window.SBO, S = SBO.store, D = SBO.data, F = SBO.fmt, E = SBO.esc, ACT = {}, CH = {}, beam = null, live = false, timer = 0, frame = 0, said = "", pend = "", held = null, noted = {};
  function $(id) { return document.getElementById(id); }
  function html(id, s) { var n = $(id); if (n._html !== s) { n._html = s; n.innerHTML = s; } }
  function lower(s) { return s.charAt(0).toLowerCase() + s.slice(1); }
  function list(a) { return a.length < 2 ? a.join("") : a.slice(0, -1).join(", ") + " và " + a[a.length - 1]; }
  function usable(r) { return r.known && r.counts.eligible > 0; }
  function allergies() { return S.get().allergies.map(function (a) { return lower(SBO.engine.allergenName(a)); }); }
  /* Mọi món còn lại đang chờ nhà hàng, và engine đã thử: xác nhận hết thì vé vẫn chưa tới giá */
  function hopeless(r) { return r.known && !r.counts.eligible && r.counts.unverified > 0; }
  /* Câu làm đổi kết luận lên đầu. Bỏ câu hỏi gram: món thiếu dữ liệu ở đây thiếu giá hoặc nhãn, trả lời gram không giúp gì */
  function questions() {
    var flips = function (q) { return /kết luận đổi/.test(q.why) ? 0 : 1; };
    return S.questions().filter(function (q) { return q.id !== "missing"; }).map(function (q, i) { return { q: q, i: i }; }).sort(function (a, b) { return flips(a.q) - flips(b.q) || a.i - b.i; }).map(function (x) { return x.q; });
  }
  function whyOf(q) { return q.id === "live" ? q.why.replace("Nếu là hàng hấp sẵn", "Nếu ghẹ và cua là hàng hấp sẵn") : q.why; }
  function title(r) { return r.known && !r.counts.eligible ? "Chưa có món nào tính được" : r.verdict.label; }
  function diff(r) { return F.gap(r.price, r.ceiling.base); }
  function pct(n) { n = Math.abs(n); return n < 1 ? "dưới 1%" : F.num(Math.ceil(n)) + "%"; } /* làm tròn lên: đúng bằng số này thì kết luận đã đổi */
  function plate(dish, cls, eager) { var own = dish && SBO.by(D.dishes, dish.id); return '<span class="plate ' + (cls || "") + '"><img src="art/' + (own ? dish.id : "trong") + '.jpg" width="600" height="600" alt=""' + (eager ? "" : ' loading="lazy"') + ' decoding="async"></span>'; }
  var SHAPE = { low: '<path d="M10 2l8 8-8 8-8-8z"/>', base: '<circle cx="10" cy="10" r="8"/>', high: '<path d="M10 2l8 15H2z"/>' };

  /* ---- Lời giải thích ---- */
  function lead(r) {
    if (hopeless(r)) return r.counts.unverified + " món đang chờ xác minh dị ứng. Dù nhà hàng xác nhận hết, giá trị vẫn chưa đạt giá vé.";
    if (!usable(r)) return r.known ? "Cả " + r.counts.total + " món đang nằm ngoài phép tính, nên trang này không đưa ra con số nào." : "Phần còn thiếu có thể làm đổi câu trả lời, nên trang này không đưa ra con số nào.";
    return { worth: "Ưu tiên món giá trị nhất thì tính thận trọng cũng đạt giá vé.", lean_worth: "Ưu tiên món giá trị nhất thì hơn giá vé, nhưng tính thận trọng vẫn chưa đạt.", lean_not: "Ưu tiên món giá trị nhất cũng chỉ đạt giá vé khi tính lạc quan.", not_worth: "Dù ưu tiên món giá trị nhất và tính lạc quan, giá trị vẫn chưa đạt giá vé." }[r.verdict.code];
  }
  function why(r) {
    if (!usable(r)) return r.known ? outGroups(r).map(function (g) { return g.list.length + " món " + g.why + "."; }) : r.reasons;
    var m = r.modes.max_value; if (!m.items.length) return ["Chưa xếp được món nào trong " + F.grams(r.capacity) + "."];
    var top = m.items.slice(0, 3), sum = top.reduce(function (n, x) { return n + x.value; }, 0);
    var bal = F.gap(r.price, r.modes.balanced.value);
    return [(m.grams < 0.8 * r.capacity ? "Chỉ còn " + r.counts.eligible + " món tính được, đủ cho " + F.grams(m.grams) + ". " : "") + (top.length === m.items.length && top.length < 2 ? "Giá trị đến từ " + lower(top[0].dish.name) + ", " + F.money(sum) + "." : top.map(function (x, i) { return i ? lower(x.dish.name) : x.dish.name; }).join(", ").replace(/, ([^,]*)$/, " và $1") + " góp " + F.money(sum) + " trong " + F.money(m.value) + "."), "Nếu xếp bữa cân bằng" + (r.modes.balanced.warning ? "" : ", có rau") + ", giá trị " + (bal ? (bal < 0 ? "thấp hơn" : "cao hơn") + " giá vé " + F.money(Math.abs(bal)) : "bằng giá vé") + "."];
  }
  /* Thay đổi có thật trong phép tính, câu có thể hỏi nhà hàng đứng trước */
  function changes(r) {
    if (!usable(r)) return [];
    var s = r.sensitivity, b = r.breakEven.base, out = questions().filter(function (q) { return /kết luận đổi/.test(q.why); }).map(whyOf);
    if (b != null && b <= r.capacity && b > D.settings.minCapacity) out.push("Ước tính cơ sở chỉ đạt giá vé nếu bạn vốn ăn thoải mái từ " + F.grams(b) + " trở lên. Đừng xem đây là mức cần ăn cho đủ.");
    if (s.downTo && s.downPct != null) out.push("Nếu mọi giá nguyên liệu thấp hơn " + pct(s.downPct) + ", kết luận đổi thành “" + s.downTo.label + "”.");
    if (s.upTo && s.upPct != null) out.push("Nếu mọi giá nguyên liệu cao hơn " + pct(s.upPct) + ", kết luận đổi thành “" + s.upTo.label + "”.");
    return out;
  }
  function other() { return S.tier(S.get().tierId === "premium" ? "standard" : "premium"); }
  function next(r) {
    var q = questions()[0], ask = { act: "to-ask", label: "Xem câu cần hỏi nhà hàng" }, cmp = { act: "to-cmp", label: "So với vé " + other().name }, cfg = { act: "setup", label: "Đổi vé hoặc hồ sơ" };
    if (hopeless(r)) return { text: "Xem hạng vé còn lại hoặc chọn nơi khác.", a: [cmp, cfg] };
    if (!usable(r) && !r.counts.unverified && r.counts.missing) return { text: "Các món còn lại thiếu giá hoặc khối lượng nên vé này chưa đánh giá được. Thử xem hạng vé hoặc hồ sơ khác.", a: [cfg, cmp] };
    if (!usable(r)) return r.counts.unverified ? { text: "Hỏi nhà hàng trước khi mua. Ghi lại từng câu trả lời, kết quả sẽ được tính lại.", a: [ask, cfg] } : { text: "Xem lại hồ sơ hoặc chọn vé khác.", a: [cfg] };
    if (r.verdict.level <= 2) return S.compare().code === "none" ? { text: "Ở cả hai hạng, giá trị món đều chưa đạt giá vé. Bạn có thể so với giá gọi món lẻ hoặc chọn nơi khác, đừng cố ăn thêm.", a: [cmp, ask] } : { text: "Xem hạng vé còn lại trước khi quyết định. Đừng ăn quá sức để bù giá vé.", a: [cmp, ask] };
    return { text: "Hỏi trước khi mua: “" + q.text + "”", a: [ask, cmp] };
  }
  function outGroups(r) {
    var W = { allergen: "có, hoặc chế biến chung với, chất bạn khai dị ứng", unverified: "chưa xác minh dị ứng với nhà hàng", avoid: "bạn chọn không ăn", diet: "trái với chế độ ăn bạn chọn", diet_unknown: "chưa rõ thành phần để đối chiếu chế độ ăn", label: "có nhãn chưa ai xác nhận", price: "chưa có giá hoặc khối lượng" };
    return Object.keys(W).map(function (k) { return { why: W[k], list: r.excluded.filter(function (x) { return x.code === k; }) }; }).filter(function (g) { return g.list.length; });
  }

  /* ---- Khung trang, dựng một lần để thanh kéo không bị thay giữa lúc đang kéo ---- */
  function skeleton() {
    var s = D.settings;
    return '<section class="hero" id="hero"><div class="h-head"><p class="ctx"><span id="ctx"></span> <button type="button" class="link" data-act="setup" aria-haspopup="dialog" aria-label="Đổi vé hoặc hồ sơ">Đổi</button></p><h1 id="verdict"></h1><p class="lead" id="lead"></p><p class="gap" id="gap"></p></div>' +
      '<div class="scene" id="scene" data-bleed aria-hidden="true"></div>' +
      '<div class="h-why"><div><h2>Vì sao</h2><div id="why"></div></div><div id="chg-box"><h2>Khi nào kết luận đổi</h2><div id="chg"></div></div><div class="next"><h2>Nên làm gì tiếp</h2><p id="next"></p><p class="acts" id="acts"></p></div></div>' +
      '<div class="h-beam" id="h-beam"><div id="beam"></div><dl class="cases" id="cases"></dl><p class="fine" id="caveat">Giá trị món tính theo giá nguyên liệu tham chiếu, cân nghiêng theo mức kết luận. Đạt giá vé chưa có nghĩa là đáng: phục vụ, không gian và sở thích của bạn không nằm trên cân.</p></div></section>' +
      '<section class="eat"><div class="eat-in"><div class="eat-head"><label for="cap">Sức ăn của bạn trong một bữa</label><output id="cap-out" for="cap" aria-live="off"></output></div>' +
      '<div class="slide" id="slide"><input type="range" id="cap" min="' + s.minCapacity + '" max="' + s.maxCapacity + '" step="' + s.step + '"><span class="be" id="be"></span></div><p class="eat-now" id="eat-now"></p>' +
      '<p class="fine">Chọn mức bạn ăn thấy dễ chịu. Nếu phải ăn nhiều hơn mới tới giá vé thì vé này không hợp với bạn. <button type="button" class="link" id="cap-back" data-act="cap-back" hidden></button></p></div></section>' +
      '<section class="menu" aria-labelledby="menu-h"><div class="sec-head"><h2 id="menu-h">Bữa gợi ý</h2><fieldset class="modes"><legend class="vh">Cách xếp bữa</legend>' + D.modes.filter(function (m) { return m.id !== "personalized"; }).map(function (m) { return '<label><input type="radio" name="mode" value="' + m.id + '" data-ch="mode"><span>' + E(m.name) + "</span></label>"; }).join("") + '</fieldset></div><p class="sum" id="menu-sum"></p><p class="warn" id="menu-al" hidden></p><ul class="dishes" id="dishes"></ul></section>' +
      '<section class="ask" id="ask" aria-labelledby="ask-h"><div><h2 id="ask-h" tabindex="-1">Hỏi nhà hàng trước khi mua</h2><p>Câu ảnh hưởng tới kết luận đứng trước.</p><p class="acts"><button type="button" class="btn line" data-act="copy">Sao chép các câu hỏi</button></p></div><div><ol id="qs"></ol><div class="known"><h3>Bạn đã biết câu trả lời?</h3><p class="fine">Chọn lại cho đúng, kết quả đổi ngay.</p>' +
      known("live", "Ghẹ và cua là", [["0", "Hàng sống"], ["1", "Hàng hấp sẵn"]]) + known("limit", "Mỗi món được lấy", [[String(s.maxPortions), "Tối đa " + s.maxPortions + " phần"], ["1", "Một phần"]]) + '<div id="noted"></div></div></div></section>' +
      '<section class="deep" aria-labelledby="deep-h"><h2 id="deep-h">Xem kỹ phép tính</h2>' +
      fold("curve", "Giá trị tăng thế nào theo sức ăn", '<div id="curve-box"></div><p id="curve-t"></p>') + fold("cmp", "So hai hạng vé", '<div id="cmp-b"></div>') + fold("all", "Mọi thay đổi làm đổi kết luận", '<div id="all-b"></div>') + fold("out", '<span id="out-n"></span>', '<div id="out-b"></div>') + fold("src", "Nguồn giá và giả định", '<div id="src-b"></div>') + "</section>";
  }
  function known(name, legend, items) { return '<fieldset class="known-f" id="k-' + name + '"><legend>' + legend + "</legend>" + items.map(function (i) { return '<label><input type="radio" name="k-' + name + '" data-ch="k-' + name + '" value="' + i[0] + '"><span>' + i[1] + "</span></label>"; }).join("") + "</fieldset>"; }
  function fold(id, name, body) { return '<details id="d-' + id + '"><summary>' + name + '</summary><div class="fold">' + body + "</div></details>"; }

  /* ---- Vẽ lại ---- */
  function paintTop(r) {
    var ok = usable(r), t = S.tier(), g = diff(r);
    $("ctx").textContent = "Vé " + t.name + " tại " + S.restaurant().name + ", sức ăn " + F.grams(r.capacity) + (r.input.allergies.length ? ", đã loại món có hoặc chưa xác minh " + list(allergies()) : "");
    $("verdict").textContent = title(r); html("lead", (ok && r.near ? "<b>Sát ngưỡng, dễ đổi.</b> " : "") + E(lead(r)));
    html("gap", ok ? "<b>" + (g ? F.signed(g) : "0đ") + "</b> <span>so với giá vé, ước tính cơ sở. Chỉ xét giá trị món, chưa xét phục vụ hay sở thích của bạn.</span>" : "");
    beam.paint(r, ok);
    html("cases", ok ? [["low", "Thận trọng"], ["base", "Cơ sở"], ["high", "Lạc quan"]].map(function (x) { var d = F.gap(r.price, r.ceiling[x[0]]); return '<div class="c-' + x[0] + '"><dt><svg viewBox="0 0 20 20" width="14" height="14" aria-hidden="true">' + SHAPE[x[0]] + "</svg>" + x[1] + "</dt><dd>" + F.money(r.ceiling[x[0]]) + "<small>" + F.signed(d) + "</small></dd></div>"; }).join("") : '<div class="c-wait"><dt>Cân đang khóa</dt><dd>' + (r.known ? "Không còn món nào được tính, nên không có giá trị để đặt lên cân." : "Chưa đặt được giá trị lên cân vì còn thiếu dữ liệu.") + '</dd></div>');
    var cap = $("cap"), s = D.settings, b = r.breakEven.base, pos = function (v) { return (v - s.minCapacity) / (s.maxCapacity - s.minCapacity); };
    if (+cap.value !== r.capacity) cap.value = r.capacity;
    cap.setAttribute("aria-valuetext", r.capacity + " gram"); $("slide").style.setProperty("--p", pos(r.capacity)); $("cap-out").textContent = F.grams(r.capacity);
    var show = ok && b != null && b >= s.minCapacity && b <= s.maxCapacity; $("be").hidden = !show;
    if (show) { $("be").style.setProperty("--b", pos(b)); $("be").classList.toggle("end", pos(b) > 0.5); $("be").textContent = "Bằng giá vé ở " + F.grams(b); }
    html("eat-now", "<b>" + E(title(r)) + "</b>" + (ok ? ", " + (g ? F.signed(g) : "0đ") + " so với giá vé" : ""));
    var home = S.profile().capacity, back = $("cap-back"); back.hidden = home === r.capacity; back.textContent = "Về " + F.grams(home) + " của hồ sơ";
  }
  function paintScene(r) {
    var items = usable(r) ? r.menu.items.slice(0, 4).map(function (x) { return x.dish; }) : [null], box = $("scene"), key = function (d) { return d ? d.id : "-"; };
    /* Chỉ thay đĩa có món đổi. Hiệu ứng dọn đĩa chỉ chạy lần đầu, không lặp lại khi kéo sức ăn */
    if (box.children.length) box.classList.add("is-set");
    items.forEach(function (d, i) {
      var old = box.children[i]; if (old && old.dataset.k === key(d)) return;
      var t = document.createElement("div"); t.innerHTML = plate(d, "p" + (i + 1), true); var n = t.firstChild; n.dataset.k = key(d); if (old) box.replaceChild(n, old); else box.appendChild(n);
    });
    while (box.children.length > items.length) box.lastChild.remove();
  }
  function paintRest(r) {
    var ok = usable(r), ch = changes(r), nx = next(r), m = r.menu, qs = questions();
    paintScene(r);
    html("why", why(r).map(function (x) { return "<p>" + E(x) + "</p>"; }).join("")); $("caveat").hidden = !ok;
    $("chg-box").hidden = !ch.length; html("chg", ch.slice(0, 2).map(function (x) { return "<p>" + E(x) + "</p>"; }).join(""));
    $("next").textContent = nx.text; html("acts", nx.a.map(function (a, i) { return '<button type="button" class="btn' + (i ? " line" : "") + '" data-act="' + a.act + '">' + E(a.label) + "</button>"; }).join(""));

    document.querySelectorAll('input[name="mode"]').forEach(function (x) { x.checked = x.value === r.mode; });
    $("menu-sum").textContent = !ok || !m.items.length ? "Chưa có bữa nào để gợi ý. Món chưa xác minh hoặc thiếu dữ liệu không được đưa vào đây." : m.portions + " phần, " + F.grams(m.grams) + " ăn được, trị giá khoảng " + F.money(m.value) + ". " + (m.warning ? m.warning + " " : "") + (r.mode === "max_value" ? "Đây là mức cao nhất trong sức ăn của bạn, dùng để kết luận." : "Cách xếp này không làm đổi kết luận.");
    var al = r.input.allergies.length > 0; $("menu-al").hidden = !al || !ok; $("menu-al").textContent = "Bạn khai dị ứng " + list(allergies()) + ". Các món dưới đây chỉ là món nhà hàng nói không dùng chất đó, vẫn có thể nhiễm chéo khi chế biến. Hãy xác nhận lại tại quầy trước khi ăn.";
    html("dishes", !ok ? "" : m.items.map(function (x) { return '<li><button type="button" class="dish" data-act="dish" data-id="' + E(x.dish.id) + '" aria-haspopup="dialog">' + plate(x.dish) + "<b>" + E(x.dish.name) + "</b><span>" + x.portions + " phần, " + F.grams(x.grams) + "</span><span>" + F.money(x.value) + (x.dish.priceKind === "assumption" ? ", giá giả định" : "") + "</span></button></li>"; }).join(""));
    html("qs", qs.map(function (q) { return "<li><b>" + E(q.text) + "</b><p>" + E(whyOf(q)) + "</p>" + (q.dishId ? '<button type="button" class="link" data-act="dish" data-id="' + E(q.dishId) + '" aria-haspopup="dialog">Ghi lại câu trả lời</button>' : "") + "</li>"; }).join(""));

    var st = S.get(); $("k-live").hidden = !S.dishes().some(function (d) { return d.altPricePerKg; });
    document.querySelectorAll('[name="k-live"]').forEach(function (x) { x.checked = x.value === (st.precooked ? "1" : "0"); }); document.querySelectorAll('[name="k-limit"]').forEach(function (x) { x.checked = +x.value === st.maxPortions; });
    var done = Object.keys(noted).filter(function (k) { return noted[k].restaurant === st.restaurantId && st.allergies.indexOf(noted[k].a) >= 0; }); html("noted", done.length ? "<h4>Câu trả lời dị ứng bạn đã ghi</h4><ul>" + done.map(function (k) { var n = noted[k], d = S.dish(n.id); return '<li><button type="button" class="link" data-act="dish" data-id="' + E(n.id) + '" aria-haspopup="dialog">' + E(d.name) + "</button> <span>" + E(SBO.engine.allergenName(n.a)) + ": " + E(lower(SAID[d.allergens[n.a]])) + "</span></li>"; }).join("") + "</ul>" : "");
    $("d-curve").hidden = !ok; $("d-all").hidden = !ok;
    if (ok) {
      var be = r.breakEven, at = function (v) { return v == null ? "không tới trong " + F.grams(D.settings.curveMax) : F.grams(v); };
      $("curve-t").textContent = "Đường đậm là ước tính cơ sở, dải màu là khoảng từ thận trọng đến lạc quan. Giá trị bằng giá vé ở: thận trọng " + at(be.low) + ", cơ sở " + at(be.base) + ", lạc quan " + at(be.high) + ". Các mốc này để tham khảo, không phải lượng nên ăn.";
      html("all-b", "<ul>" + ch.map(function (x) { return "<li>" + E(x) + "</li>"; }).join("") + "</ul>"); if ($("d-curve").open) SBO.drawCurve($("curve-box"), r);
    }
    paintCompare(); $("out-n").textContent = r.excluded.length + " món không được tính";
    html("out-b", r.excluded.length ? (r.input.allergies.length ? "<p>Món chưa xác minh luôn bị loại. Trang này không khẳng định món nào an toàn cho người dị ứng, hãy xác nhận trực tiếp với nhà hàng.</p>" : "") + outGroups(r).map(function (g) { return "<h3>" + g.list.length + " món " + g.why + '</h3><ul class="names">' + g.list.map(function (x) { return '<li><button type="button" class="link" data-act="dish" data-id="' + E(x.dish.id) + '" aria-haspopup="dialog">' + E(x.dish.name) + "</button></li>"; }).join("") + "</ul>"; }).join("") : "<p>Không có món nào bị loại.</p>");
    var by = {}; r.eligible.forEach(function (d) { var k = d.source ? d.source.label : d.priceKind === "user" ? "Bạn nhập" : "Giả định, chưa có nguồn"; by[k] = (by[k] || 0) + 1; });
    html("src-b", "<h3>Giá nguyên liệu</h3><ul>" + (Object.keys(by).map(function (k) { return "<li>" + E(k) + ": " + by[k] + " món</li>"; }).join("") || "<li>Chưa có món nào được tính.</li>") + "</ul><h3>Giả định</h3><ul>" + D.assumptions.filter(function (a) { return a.ref !== "P-34"; }).map(function (a) { return "<li>" + E(a.text) + "</li>"; }).join("") + "</ul><p>Trang này không dùng AI để tính. Nhãn món do AI gợi ý trong dữ liệu mẫu là mô phỏng, và món đó bị loại cho tới khi có người xác nhận.</p>");

    var now = title(r) + (ok ? ", " + F.signed(diff(r)) + " so với giá vé" : ""); if (said && said !== now) { if (document.querySelector("dialog[open]")) pend = now; else $("live").textContent = now; } said = now; /* sau hộp thoại, vùng #live không được đọc: để dành tới lúc đóng */
  }
  function paintCompare() {
    var c = S.compare();
    html("cmp-b", "<h3>" + E(c.code === "none" ? "Ở cả hai hạng, ước tính cơ sở đều chưa đạt giá vé" : c.title) + "</h3><p>" + E(c.code === "none" ? "Bạn có thể so với giá gọi món lẻ hoặc chọn nơi khác. Ăn nhiều hơn bình thường không phải là lời giải." : c.text) + '</p><div class="two">' + [["standard", c.standard], ["premium", c.premium]].map(function (x) {
      var r = x[1], t = S.tier(x[0]), on = S.get().tierId === x[0];
      return "<div><h4>Vé " + t.name + ", " + F.money(t.price) + '</h4><p class="two-v">' + E(title(r)) + "</p>" + (usable(r) ? "<p>Giá trị cơ sở " + F.money(r.ceiling.base) + ", " + F.signed(diff(r)) + " so với giá vé.</p>" : "<p>Chưa có con số để so.</p>") + (on ? '<p class="fine">Bạn đang xem vé này.</p>' : '<button type="button" class="btn line" data-act="tier" data-id="' + x[0] + '">Xem vé ' + t.name + "</button>") + "</div>";
    }).join("") + "</div>");
  }
  /* Phần trên thanh kéo cao thấp theo câu chữ. Đang dùng thanh kéo thì giữ nó đứng yên trên màn hình. Nút chọn vừa bấm trong trang (held) cũng vậy */
  function steady(work) { var n = held || (document.activeElement === $("cap") ? $("slide") : null), y = n ? n.getBoundingClientRect().top : 0; work(); if (n && n.isConnected) { var d = n.getBoundingClientRect().top - y; if (Math.abs(d) > 0.5) window.scrollBy({ top: d, behavior: "instant" }); } }
  function paint() { var r = S.result(); clearTimeout(timer); steady(function () { paintTop(r); if (!live) paintRest(r); }); if (live) timer = setTimeout(function () { steady(function () { paintRest(S.result()); }); }, 140); }

  /* ---- Thao tác ---- */
  function smooth() { return SBO.reducedMotion() ? "auto" : "smooth"; }
  function to(n) { n.scrollIntoView({ behavior: smooth(), block: "start" }); n.focus({ preventScroll: true }); }
  ACT.skip = function (b, e) { e.preventDefault(); $("main").focus(); };
  ACT.theme = function () { S.set({ theme: S.get().theme === "dark" ? "light" : "dark" }); };
  ACT["to-ask"] = function () { to($("ask-h")); };
  ACT["to-cmp"] = function () { $("d-cmp").open = true; to($("d-cmp").querySelector("summary")); };
  ACT["cap-back"] = function () { S.set({ capacity: S.profile().capacity }); $("cap").focus({ preventScroll: true }); };
  ACT.tier = function (b) { S.set({ tierId: b.dataset.id }); window.scrollTo({ top: 0, behavior: smooth() }); $("verdict").setAttribute("tabindex", "-1"); $("verdict").focus({ preventScroll: true }); };
  ACT.copy = function () {
    var text = "Câu hỏi cho " + S.restaurant().name + ", vé " + S.tier().name + "\n" + questions().map(function (q) { return "- " + q.text + (q.id === "al-rest" ? " Gồm: " + S.result().unverified.filter(function (d) { return !questions().some(function (o) { return o.dishId === d.id; }); }).map(function (d) { return d.name; }).join(", ") + "." : ""); }).join("\n");
    function manual() { SBO.dialog({ title: "Sao chép câu hỏi", body: '<label for="copy-t">Trình duyệt chặn sao chép tự động. Nội dung đã được chọn, nhấn Cmd+C hoặc Ctrl+C.</label><textarea id="copy-t" rows="9" readonly>' + E(text) + "</textarea>", onOpen: function () { $("copy-t").focus(); $("copy-t").select(); } }); }
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(function () { SBO.toast("Đã sao chép các câu hỏi."); }, manual); else manual();
  };
  /* Vẽ lại có thể thay mất nút đã mở hộp thoại: đưa focus về nút tương đương, hoặc về tiêu đề phần đó */
  function back(act, id, from) { var box = from && from.closest("section"); return function () {
    if (pend) { $("live").textContent = pend; pend = ""; }
    if (document.activeElement && document.activeElement !== document.body) return;
    var all = [].filter.call(document.querySelectorAll('[data-act="' + act + '"]'), function (x) { return (!id || x.dataset.id === id) && x.checkVisibility(); }), n = all.filter(function (x) { return box && box.contains(x); })[0] || all[0]; (n || $(id ? "ask-h" : "verdict")).focus({ preventScroll: !n }); }; }
  /* Lời của từng lựa chọn khớp câu hỏi gửi nhà hàng: "có dùng hoặc chế biến chung". Chế biến chung được xếp cùng "có", nên món bị loại */
  var SAID = { chua_ro: "Chưa hỏi", co: "Có dùng, hoặc có chế biến chung", khong_ghi_nhan: "Nhà hàng nói không dùng, vẫn có thể nhiễm chéo", khong_biet: "Không trả lời được" };
  ACT.dish = function (b) {
    var id = b.dataset.id, d = S.dish(id), s = S.get(), p = SBO.engine.portionOf(d, "base", s.precooked);
    var facts = p ? [["Giá tham chiếu", F.num(s.precooked && d.altPricePerKg || d.pricePerKg) + "đ/kg"], ["Mua cho một phần", F.grams(d.portionG)], ["Phần ăn được", F.grams(p.grams)], ["Giá trị một phần", F.money(p.value)]] : [["Giá tham chiếu", "Chưa có"]];
    var ask = s.allergies.map(function (a) { return d.allergens[a] === "co" && !noted[s.restaurantId + id + a] ? "<p>Món này có " + E(lower(SBO.engine.allergenName(a))) + ", nên bị loại khỏi phép tính.</p>" : '<p class="field"><label for="al-' + a + '">Nhà hàng trả lời gì về ' + E(lower(SBO.engine.allergenName(a))) + '?</label><select id="al-' + a + '" data-ch="allergen" data-id="' + E(id) + '" data-a="' + a + '">' + Object.keys(SAID).map(function (k) { return '<option value="' + k + '"' + (d.allergens[a] === k ? " selected" : "") + ">" + SAID[k] + "</option>"; }).join("") + "</select></p>"; }).join("");
    SBO.dialog({ title: d.name, className: "dlg-dish", onClose: back("dish", id, b), body: "<div>" + plate(d) + '<p class="fine">Hình minh họa, không theo số lượng một phần.</p></div><div><p>' + E(d.desc) + '</p><dl class="facts">' + facts.map(function (f) { return "<div><dt>" + f[0] + "</dt><dd>" + f[1] + "</dd></div>"; }).join("") + '</dl><p class="fine">' + (!p ? "Món này chưa có giá hoặc khối lượng nên chưa được tính." : d.source ? "Nguồn giá: " + E(d.source.label) + "." : "Giá này là giả định, chưa có nguồn.") + (d.altNote && d.altPricePerKg ? " " + E(d.altNote) + ": " + F.num(d.altPricePerKg) + "đ/kg." : "") + " Độ tin cậy: " + E(lower(d.confidence)) + "." + "</p>" + (ask ? ask + '<p class="fine">Chỉ ghi điều nhà hàng đã xác nhận với bạn. Câu trả lời ở đây không bảo đảm món an toàn. Ghi nhầm thì chọn lại ở mục “Câu trả lời dị ứng bạn đã ghi”.</p>' : "") + "</div>" });
  };
  CH.allergen = function (x) { var r = S.get().restaurantId; noted[r + x.dataset.id + x.dataset.a] = { restaurant: r, id: x.dataset.id, a: x.dataset.a }; S.setAllergen(x.dataset.id, x.dataset.a, x.value); SBO.toast("Đã ghi. " + (S.result().eligible.some(function (d) { return d.id === x.dataset.id; }) ? "Món này được đưa vào phép tính." : "Món này chưa được đưa vào phép tính.")); };
  CH["k-live"] = function (x) { S.set({ precooked: x.value === "1" }); };
  CH["k-limit"] = function (x) { S.set({ maxPortions: +x.value }); };
  CH.mode = function (x) { S.set({ mode: x.value }); };
  ACT.setup = function () {
    function radios(name, legend, items, on) { return '<fieldset class="pick"><legend>' + legend + "</legend>" + items.map(function (i) { return '<label><input type="radio" name="' + name + '" data-ch="' + name + '" value="' + i.id + '"' + (i.id === on ? " checked" : "") + "><span><b>" + E(i.name) + "</b><small>" + E(i.note) + "</small></span></label>"; }).join("") + "</fieldset>"; }
    var s = S.get();
    SBO.dialog({ title: "Đổi vé và hồ sơ", onClose: back("setup"), body: radios("s-tier", "Hạng vé", D.tiers.map(function (t) { return { id: t.id, name: t.name + ", " + F.money(t.price), note: t.desc }; }), s.tierId) + radios("s-res", "Nhà hàng", D.restaurants.map(function (r) { return { id: r.id, name: r.name, note: r.desc }; }), s.restaurantId) + radios("s-pro", "Hồ sơ mẫu", D.profiles.map(function (p) { return { id: p.id, name: p.name, note: p.desc }; }), s.profileId) +
      '<fieldset class="pick"><legend>Bạn dị ứng với</legend><div class="als">' + D.allergens.map(function (a) { return '<label><input type="checkbox" data-ch="s-al" value="' + a.id + '"' + (s.allergies.indexOf(a.id) >= 0 ? " checked" : "") + "><span>" + E(a.name) + "</span></label>"; }).join("") + '</div><p class="fine">Món chưa được nhà hàng xác minh sẽ bị loại. Lựa chọn này chỉ nằm trong tab đang mở và mất khi bạn đóng tab.</p></fieldset><p class="acts"><button type="button" class="btn" data-close>Xem kết quả</button></p>' });
  };
  CH["s-tier"] = function (x) { S.set({ tierId: x.value }); };
  CH["s-res"] = function (x) { S.set({ restaurantId: x.value, precooked: false, maxPortions: D.settings.maxPortions }); }; /* câu trả lời của nhà hàng này không dùng cho nhà hàng khác */
  CH["s-pro"] = function (x) { S.setProfile(x.value); document.querySelectorAll('[data-ch="s-al"]').forEach(function (c) { c.checked = S.get().allergies.indexOf(c.value) >= 0; }); };
  CH["s-al"] = function (x) { if ((S.get().allergies.indexOf(x.value) >= 0) !== x.checked) S.toggle("allergies", x.value); };

  document.addEventListener("click", function (e) { var b = e.target.closest("[data-act]"); if (b && ACT[b.dataset.act]) ACT[b.dataset.act](b, e); });
  document.addEventListener("change", function (e) { var k = e.target.dataset.ch; if (k && CH[k]) { held = e.target; CH[k](e.target); held = null; } });
  document.addEventListener("input", function (e) {
    if (e.target.id !== "cap" || frame) return;
    frame = requestAnimationFrame(function () { frame = 0; live = true; S.set({ capacity: +$("cap").value }); live = false; });
  });
  document.addEventListener("toggle", function (e) { if (e.target.id === "d-curve" && e.target.open) SBO.drawCurve($("curve-box"), S.result()); }, true);
  var width = 0;
  window.addEventListener("resize", function () { if (!beam || innerWidth === width) return; width = innerWidth; var r = S.result(); beam.measure(); beam.paint(r, usable(r)); if ($("d-curve").open && usable(r)) SBO.drawCurve($("curve-box"), r); });

  S.subscribe(function (s, keys) { if (beam && String(keys) !== "theme") paint(); });
  SBO.start({
    concept: "d",
    onTheme: function (t) { $("theme-btn").textContent = t === "dark" ? "Nền sáng" : "Nền tối"; },
    render: function () { clearTimeout(timer); said = ""; $("main").innerHTML = skeleton(); if (new URLSearchParams(location.search).get("mo") === "1") document.querySelectorAll(".deep details").forEach(function (d) { d.open = true; }); /* ?mo=1: mở sẵn mọi phần giải thích */ beam = SBO.Beam($("beam")); width = innerWidth; paint(); }
  });
})();
