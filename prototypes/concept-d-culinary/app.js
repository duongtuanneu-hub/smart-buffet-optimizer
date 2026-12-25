/* Concept D, thử nghiệm một màn hình Kết quả. Mọi con số lấy từ engine và store dùng chung, trang này chỉ trình bày. */
(function () {
  "use strict";
  var SBO = window.SBO, S = SBO.store, D = SBO.data, F = SBO.fmt, E = SBO.esc, ACT = {}, CH = {}, beam = null, live = false, timer = 0, frame = 0, said = "", pend = "", held = null, noted = {}, told = { live: "", limit: "" }; /* told: điều người dùng nói đã hỏi rõ, "" là chưa biết */
  function $(id) { return document.getElementById(id); }
  function html(id, s) { var n = $(id); if (n._html !== s) { n._html = s; n.innerHTML = s; } }
  function lower(s) { return s.charAt(0).toLowerCase() + s.slice(1); }
  function list(a) { return a.length < 2 ? a.join("") : a.slice(0, -1).join(", ") + " và " + a[a.length - 1]; }
  function usable(r) { return r.known && r.counts.eligible > 0; }
  function allergies() { return S.get().allergies.map(function (a) { return lower(SBO.engine.allergenName(a)); }); }
  /* Mọi món còn lại đang chờ nhà hàng, và engine đã thử: xác nhận hết thì vé vẫn chưa tới giá */
  function hopeless(r) { return r.known && !r.counts.eligible && r.counts.unverified > 0; }
  /* Câu làm đổi kết luận lên đầu. Điều người dùng đã hỏi rõ thì không hỏi lại */
  function questions() {
    var flips = function (q) { return /kết luận đổi/.test(q.why) ? 0 : 1; };
    return S.questions().filter(function (q) { return !told[q.id]; }).map(function (q, i) { return { q: q, i: i }; }).sort(function (a, b) { return flips(a.q) - flips(b.q) || a.i - b.i; }).map(function (x) { return x.q; });
  }
  function whyOf(q) { return q.id === "live" ? q.why.replace("Nếu là hàng hấp sẵn", "Nếu ghẹ và cua là hàng hấp sẵn") : q.why; }
  function title(r) { return r.known && !r.counts.eligible ? "Không còn món nào để tính" : r.verdict.label; }
  function diff(r) { return F.gap(r.price, r.ceiling.base); }
  function pct(n) { n = Math.abs(n); return n < 1 ? "dưới 1%" : F.num(Math.ceil(n)) + "%"; } /* làm tròn lên: đúng bằng số này thì kết luận đã đổi */
  /* Món chưa có ảnh đủ quyền sử dụng, hoặc ảnh tải lỗi, thì hiện đĩa trống. Không mượn ảnh món khác.
     SIZES là bề rộng thật của đĩa ở từng cỡ màn hình, để trình duyệt chọn file nhỏ nhất còn đủ nét */
  var SIZES = { p1: "(min-width: 1000px) 370px, (min-width: 640px) 380px, 184px", side: "200px", first: "(min-width: 1000px) 520px, (min-width: 640px) 25vw, 136px", lead: "(min-width: 1000px) 340px, (min-width: 640px) 25vw, 136px", item: "(min-width: 1000px) 340px, (min-width: 640px) 25vw, 92px", dialog: "260px" };
  function photo(id) { var p = SBO.PHOTOS[id]; return p && !p.broken ? p : null; }
  function plate(dish, cls, sizes, eager) {
    var p = dish && photo(dish.id), file = function (w) { return "art/" + dish.id + "-v" + p.v + "-" + w + ".webp"; };
    return '<span class="plate ' + (cls || "") + (p ? '" style="--tone:' + p.tone + '"><img src="' + file(p.w[1] || p.w[0]) + '" srcset="' + p.w.map(function (w) { return file(w) + " " + w + "w"; }).join(", ") + '" sizes="' + SIZES[sizes] + '" width="480" height="480" alt=""' + (eager ? ' fetchpriority="high"' : ' loading="lazy"') + ' decoding="async">' : ' is-empty">') + "</span>";
  }
  document.addEventListener("error", function (e) { var n = e.target, box = n.tagName === "IMG" && n.closest(".plate"); if (box) { var id = (n.getAttribute("src").match(/^art\/(.+)-v\d+-\d+\.webp$/) || [])[1]; if (SBO.PHOTOS[id]) SBO.PHOTOS[id].broken = true; box.classList.add("is-empty"); n.remove(); } }, true);
  function credit(p) { return p.ai ? "tạo bằng AI, " + E(p.by) : (p.title ? "“" + E(p.title) + "”, " : "") + '<a href="' + E(p.url) + '" target="_blank" rel="noopener">' + E(p.by) + "</a>, " + (p.licenceUrl ? '<a href="' + p.licenceUrl + '" target="_blank" rel="noopener">' + p.licence + "</a>" : lower(p.licence)); }
  var SHAPE = { low: '<path d="M10 2l8 8-8 8-8-8z"/>', base: '<circle cx="10" cy="10" r="8"/>', high: '<path d="M10 2l8 15H2z"/>' };

  /* ---- Lời giải thích ---- */
  function lead(r) {
    if (hopeless(r)) return r.counts.unverified + " món đang chờ xác minh dị ứng. Dù nhà hàng xác nhận hết, ăn theo cách “" + r.menu.name + "” vẫn chưa đạt giá vé.";
    if (!usable(r)) return r.known ? "Cả " + r.counts.total + " món đang nằm ngoài phép tính, nên trang này không đưa ra con số nào." : "Phần còn thiếu có thể làm đổi câu trả lời, nên trang này không đưa ra con số nào.";
    return "Nếu " + SBO.engine.modeOf(r.mode).when + ", giá trị món " + { worth: "đạt giá vé kể cả khi giá và khẩu phần thấp hơn dự tính.", lean_worth: "đạt giá vé. Giá và khẩu phần thấp hơn dự tính thì chưa đạt.", lean_not: "chỉ đạt giá vé khi giá và khẩu phần cao hơn dự tính.", not_worth: "vẫn chưa đạt giá vé, dù giá và khẩu phần cao hơn dự tính." }[r.verdict.code];
  }
  /* Phong cách dựa trên món thích chỉ có nghĩa khi đã có món thích, mà trang này không có chỗ đánh dấu */
  function offered(m) { return !m.rule.stars || S.get().likes.length > 0; }
  function others(r) { return D.modes.filter(function (m) { return m.id !== r.mode && offered(m); }).map(function (m) { return r.modes[m.id]; }); }
  /* Hai phong cách trái chiều thì nói ngay dưới chỗ chọn vì sao, bằng món khác nhau nhiều nhất giữa hai bữa */
  function versus(r) {
    var o = usable(r) && others(r).filter(function (m) { return m.known && m.verdict.code !== r.verdict.code; })[0]; if (!o) return "";
    var c = SBO.engine.contrast(r.menu, o), g = c.valueGap, names = function (a, n) { return list(a.slice(0, n).map(function (x) { return lower(x.dish.name); })); };
    return "“" + o.name + "” chủ yếu " + [c.less.length ? "bớt " + names(c.less, 2) : "", c.more.length ? "thêm " + names(c.more, 1) : ""].filter(Boolean).join(", ") + (g ? ", nên giá trị món " + (g < 0 ? "giảm " : "tăng ") + F.money(Math.abs(g)) : "") + ".";
  }
  /* Nói rõ mức nào sát giá vé. Chỉ ghi "sát nút" bên cạnh một số chênh lớn thì đọc như mâu thuẫn */
  function close(r) {
    var x = [["mức thấp", r.ceiling.low], ["mức tạm tính", r.ceiling.base], ["mức cao", r.ceiling.high]].map(function (c) { return { name: c[0], g: F.gap(r.price, c[1]) }; }).sort(function (a, b) { return Math.abs(a.g) - Math.abs(b.g); })[0];
    return "Dễ thay đổi: " + x.name + (x.g ? (x.g < 0 ? " chỉ kém" : " chỉ hơn") + " giá vé " + F.money(Math.abs(x.g)) : " vừa bằng giá vé") + ".";
  }
  function why(r) {
    if (!usable(r)) return r.known ? outGroups(r).map(function (g) { return g.code === "avoid" && g.list.length === r.counts.total ? "Bạn đã đánh dấu không ăn cả " + r.counts.total + " món." : g.list.length + " món " + g.why + "."; }) : r.reasons;
    var m = r.menu; if (!m.items.length) return ["Chưa xếp được món nào trong " + F.grams(r.capacity) + "."];
    var top = m.items.slice(0, 3), sum = top.reduce(function (n, x) { return n + F.gap(0, x.value); }, 0); /* cộng số đã làm tròn để khớp danh sách món bên dưới */
    return [(m.grams < 0.8 * r.capacity ? "Chỉ còn " + r.counts.eligible + " món tính được, đủ cho " + F.grams(m.grams) + ". " : "") + (top.length === m.items.length && top.length < 2 ? "Giá trị đến từ " + lower(top[0].dish.name) + ", " + F.money(sum) + "." : top.map(function (x, i) { return i ? lower(x.dish.name) : x.dish.name; }).join(", ").replace(/, ([^,]*)$/, " và $1") + " chiếm " + F.money(sum) + " trong tổng " + F.money(m.value) + " giá trị món.")].concat(others(r).filter(function (m) { return m.verdict.code === r.verdict.code; }).slice(0, 1).map(function (m) { return "Ăn theo cách “" + m.name + "” cũng cho kết luận này, giá trị món khoảng " + F.money(m.value) + "."; }));
  }
  /* Thay đổi có thật trong phép tính, câu có thể hỏi nhà hàng đứng trước */
  function changes(r) {
    if (!usable(r)) return [];
    var s = r.sensitivity, b = r.breakEven.base, out = questions().filter(function (q) { return /kết luận đổi/.test(q.why); }).map(whyOf);
    /* Phong cách ăn đổi món theo sức ăn, nên có mức chạm giá vé rồi lại tụt. Khi đó không được nói là đã chắc đạt */
    if (r.ceiling.base >= r.price && (b == null || b > r.capacity)) out.unshift("Giá trị món đạt giá vé ở mức ăn này, nhưng ở vài mức ăn cao hơn món được chọn đổi và giá trị lại dưới giá vé." + (b == null ? "" : " Từ " + F.grams(b) + " trở lên mới đạt đều, và đó không phải mức cần ăn."));
    else if (b != null && b <= r.capacity && b > D.settings.minCapacity) out.push("Mức tạm tính chỉ đạt giá vé nếu bạn vốn ăn thoải mái từ " + F.grams(b) + " trở lên. Đừng xem đây là mức cần ăn cho đủ.");
    if (s.downTo && s.downPct != null) out.push("Nếu giá nguyên liệu thực tế thấp hơn " + pct(s.downPct) + " so với mức đang dùng, kết luận đổi thành “" + s.downTo.label + "”.");
    if (s.upTo && s.upPct != null) out.push("Nếu giá nguyên liệu thực tế cao hơn " + pct(s.upPct) + " so với mức đang dùng, kết luận đổi thành “" + s.upTo.label + "”.");
    return out;
  }
  function other() { return S.tier(S.get().tierId === "premium" ? "standard" : "premium"); }
  function next(r) {
    var q = questions()[0], ask = { act: "to-ask", label: "Xem câu cần hỏi nhà hàng" }, cmp = { act: "to-cmp", label: "So với vé " + other().name }, cfg = { act: "setup", label: "Đổi vé hoặc hồ sơ" };
    if (hopeless(r)) return { text: "Xem hạng vé còn lại hoặc chọn nơi khác.", a: [cmp, cfg] };
    if (!usable(r) && !r.counts.unverified && r.counts.missing) return { text: "Các món còn lại thiếu giá hoặc khối lượng nên vé này chưa đánh giá được. Thử xem hạng vé hoặc hồ sơ khác.", a: [cfg, cmp] };
    if (!usable(r)) return r.counts.unverified ? { text: "Hỏi nhà hàng trước khi mua. Ghi lại từng câu trả lời, kết quả sẽ được tính lại.", a: [ask, cfg] } : { text: "Xem lại hồ sơ hoặc chọn vé khác.", a: [cfg] };
    if (r.verdict.level <= 2) return S.compare().code === "none" ? { text: "Ăn theo cách “" + r.menu.name + "” thì cả hai hạng đều chưa đạt giá vé ở mức tạm tính. Bạn có thể so với giá gọi món lẻ hoặc thử nơi khác, đừng cố ăn thêm.", a: [{ act: "setup", label: "Đổi nhà hàng hoặc hồ sơ" }, cmp] } : { text: "Xem hạng vé còn lại trước khi quyết định. Đừng ăn quá sức để bù giá vé.", a: [cmp, ask] };
    return { text: "Hỏi trước khi mua: “" + q.text + "”" + (/kết luận đổi/.test(q.why) ? " Câu trả lời có thể làm đổi kết luận." : ""), a: [ask, cmp] };
  }
  function outGroups(r) {
    var W = { allergen: "có chứa hoặc chế biến chung với chất bạn khai dị ứng", unverified: "chưa hỏi rõ nhà hàng về chất gây dị ứng", avoid: "bạn chọn không ăn", diet: "trái với chế độ ăn bạn chọn", diet_unknown: "chưa rõ thành phần để đối chiếu chế độ ăn", label: "có nhãn chưa ai xác nhận", price: "chưa có giá hoặc khối lượng" };
    return Object.keys(W).map(function (k) { return { code: k, why: W[k], list: r.excluded.filter(function (x) { return x.code === k; }) }; }).filter(function (g) { return g.list.length; });
  }

  /* ---- Khung trang, dựng một lần để thanh kéo không bị thay giữa lúc đang kéo ---- */
  function skeleton() {
    var s = D.settings;
    return '<section class="hero" id="hero"><div class="h-head"><p class="ctx"><span id="ctx"></span> <button type="button" class="link" data-act="setup" aria-haspopup="dialog" aria-label="Đổi vé hoặc hồ sơ">Đổi</button></p>' +
      '<fieldset class="modes" id="modes"><legend>Bạn định ăn theo cách nào?</legend><div>' + D.modes.map(function (m) { return '<label id="m-' + m.id + '"><input type="radio" name="mode" value="' + m.id + '" data-ch="mode"><span><b>' + E(m.name) + '</b><small id="mv-' + m.id + '"></small></span></label>'; }).join("") + '</div><p id="modes-why"></p></fieldset><h1 id="verdict"></h1><p class="lead" id="lead"></p><p class="h-al" id="h-al" hidden></p><p class="gap" id="gap"></p></div>' +
      '<div class="scene" id="scene" data-bleed aria-hidden="true"></div>' +
      /* Trên điện thoại: việc nên làm, cán cân, rồi giải thích. Từ tablet: cán cân trước, ba cột sau. Cán cân không có gì để focus nên thứ tự phím không đổi */
      '<div class="h-why"><div class="next"><h2>Nên làm gì tiếp</h2><p id="next"></p><p class="acts" id="acts"></p></div><div class="why-box"><h2>Vì sao</h2><div id="why"></div></div><div id="chg-box"><h2>Khi nào kết luận đổi</h2><div id="chg"></div></div></div>' +
      '<div class="h-beam" id="h-beam"><div id="beam"></div><dl class="cases" id="cases"></dl></div><p class="fine" id="caveat">Giá trị món tính theo giá nguyên liệu tham chiếu. Đạt giá vé chưa có nghĩa là đáng: phục vụ, không gian và sở thích của bạn chưa được tính ở đây.<span id="ai-note" hidden> Ảnh món ở đầu trang có ảnh tạo bằng AI, chỉ để minh họa.</span></p></section>' +
      '<section class="eat" aria-label="Sức ăn"><div class="eat-in"><div class="eat-head"><label for="cap">Sức ăn của bạn trong một bữa</label><output id="cap-out" for="cap" aria-live="off"></output></div>' +
      '<div class="slide" id="slide"><input type="range" id="cap" aria-describedby="be" min="' + s.minCapacity + '" max="' + s.maxCapacity + '" step="' + s.step + '"><span class="be" id="be"></span></div><p class="eat-now" id="eat-now"></p>' +
      '<p class="fine">Chỉ tính phần ăn được, không gồm vỏ và xương. Chọn mức bạn ăn thấy dễ chịu. <span id="be-note">Mốc đạt giá vé không phải lượng cần ăn: nếu phải cố mới tới, vé này không hợp với bạn.</span> <button type="button" class="link" id="cap-back" data-act="cap-back" hidden></button></p></div></section>' +
      '<section class="menu" aria-labelledby="menu-h"><div class="sec-head"><h2 id="menu-h">Bữa gợi ý</h2></div><p class="sum" id="menu-sum"></p><p class="warn" id="menu-al" hidden></p><ul class="dishes" id="dishes" role="list"></ul></section>' +
      '<section class="ask" id="ask" aria-labelledby="ask-h"><div><h2 id="ask-h" tabindex="-1">Hỏi nhà hàng trước khi mua</h2><p>Câu quan trọng nhất ở trên cùng.</p><p class="acts"><button type="button" class="btn" data-act="copy">Sao chép các câu hỏi</button></p></div><div><ol id="qs" role="list"></ol><div class="known"><h3>Bạn đã biết câu trả lời?</h3><p class="fine">Ghi lại, kết quả đổi ngay.</p>' +
      known("live", "Ghẹ và cua là", [["", "Chưa biết, đang tạm tính là hàng sống"], ["0", "Hàng sống"], ["1", "Hàng hấp sẵn"]]) + known("limit", "Mỗi món được lấy", [["", "Chưa biết, đang tạm tính tối đa " + s.maxPortions + " phần"], [String(s.maxPortions), "Ít nhất " + s.maxPortions + " phần"], ["1", "Một phần"]]) + '<div id="noted"></div></div></div></section>' +
      '<section class="deep" aria-labelledby="deep-h"><h2 id="deep-h">Xem kỹ phép tính</h2>' +
      fold("curve", "Giá trị tăng thế nào theo sức ăn", '<div id="curve-box"></div><p id="curve-t"></p>') + fold("cmp", "So hai hạng vé", '<div id="cmp-b"></div>') + fold("all", "Mọi thay đổi làm đổi kết luận", '<div id="all-b"></div>') + fold("out", '<span id="out-n"></span>', '<div id="out-b"></div>') + fold("src", "Nguồn giá và giả định", '<div id="src-b"></div>') + fold("pic", "Nguồn ảnh món", "<p>Ảnh chỉ minh họa loại món, không phải món của nhà hàng, và không cho biết thành phần, chất gây dị ứng hay khẩu phần. Ảnh tạo bằng AI được ghi rõ. Ảnh chụp đã được cắt và chỉnh màu.</p><ul>" + D.dishes.filter(function (d) { return SBO.PHOTOS[d.id]; }).map(function (d) { return "<li>" + E(d.name) + ": " + credit(SBO.PHOTOS[d.id]) + "</li>"; }).join("") + "</ul>") + "</section>";
  }
  function known(name, legend, items) { return '<fieldset class="known-f" id="k-' + name + '"><legend>' + legend + "</legend>" + items.map(function (i) { return '<label><input type="radio" name="k-' + name + '" data-ch="k-' + name + '" value="' + i[0] + '"><span>' + i[1] + "</span></label>"; }).join("") + "</fieldset>"; }
  function fold(id, name, body) { return '<details id="d-' + id + '"><summary>' + name + '</summary><div class="fold">' + body + "</div></details>"; }

  /* ---- Vẽ lại ---- */
  function paintTop(r) {
    var ok = usable(r), t = S.tier(), g = diff(r);
    html("ctx", E("Vé " + t.name + ", " + S.restaurant().name + ", ") + '<span class="nw">' + E("sức ăn " + F.grams(r.capacity)) + "</span>");
    $("h-al").hidden = !r.input.allergies.length; $("h-al").textContent = "Đã bỏ món có " + list(allergies()) + " và món chưa hỏi rõ." + (ok ? " Món còn lại chưa chắc an toàn với bạn, hãy hỏi lại nhà hàng." : "");
    /* Mỗi phong cách ghi sẵn kết luận của nó, để thấy ngay lựa chọn này có làm đổi câu trả lời không */
    var styles = D.modes.filter(offered); $("modes").hidden = !r.choosable || styles.length < 2 || !styles.some(function (m) { return r.modes[m.id].known; });
    D.modes.forEach(function (m) { var on = styles.indexOf(m) >= 0; $("m-" + m.id).hidden = !on; $("m-" + m.id).querySelector("input").checked = m.id === r.mode; if (on) $("mv-" + m.id).textContent = r.modes[m.id].verdict.label; });
    $("modes-why").textContent = versus(r);
    $("hero").dataset.side = !ok ? "none" : g < 0 ? "below" : "above";
    $("verdict").textContent = title(r); html("lead", (ok && r.near ? "<b>" + E(close(r)) + "</b> " : "") + E(lead(r)));
    html("gap", ok ? "<b>" + (g ? F.signed(g) : "0đ") + "</b> <span><strong>so với giá vé, ước tính</strong> Giá trị món khoảng " + F.money(r.ceiling.base) + ", vé " + F.money(r.price) + ". Chưa tính phục vụ và sở thích của bạn.</span>" : "");
    $("h-beam").hidden = $("caveat").hidden = !ok; beam.paint(r, ok);
    html("cases", ok ? [["low", "Mức thấp"], ["base", "Tạm tính"], ["high", "Mức cao"]].map(function (x) { var d = F.gap(r.price, r.ceiling[x[0]]); return '<div class="c-' + x[0] + '"><dt><svg viewBox="0 0 20 20" width="14" height="14" aria-hidden="true">' + SHAPE[x[0]] + "</svg>" + x[1] + "</dt><dd>" + F.money(r.ceiling[x[0]]) + "<small>" + F.signed(d) + "</small></dd></div>"; }).join("") : "");
    var cap = $("cap"), s = D.settings, b = r.breakEven.base, pos = function (v) { return (v - s.minCapacity) / (s.maxCapacity - s.minCapacity); };
    if (+cap.value !== r.capacity) cap.value = r.capacity;
    cap.setAttribute("aria-valuetext", r.capacity + " gram"); $("slide").style.setProperty("--p", pos(r.capacity)); $("cap-out").textContent = F.grams(r.capacity);
    var show = ok && b != null && b >= s.minCapacity && b <= s.maxCapacity; $("be").hidden = $("be-note").hidden = !show; if (!show) $("be").textContent = "";
    if (show) { $("be").style.setProperty("--b", pos(b)); $("be").classList.toggle("end", pos(b) > 0.5); $("be").textContent = (r.ceiling.base >= r.price && b > r.capacity ? "Đạt đều từ " : "Đạt giá vé từ ") + F.grams(b); }
    html("eat-now", (ok ? E(r.menu.name) + ": " : "") + "<b>" + E(title(r)) + "</b>" + (ok ? ", " + (g ? F.signed(g) : "0đ") + " so với giá vé" : ""));
    var home = S.profile().capacity, back = $("cap-back"); back.hidden = home === r.capacity; back.textContent = "Về " + F.grams(home) + " của hồ sơ";
  }
  function paintScene(r) {
    var items = usable(r) ? r.menu.items.slice(0, r.verdict.level <= 2 ? 2 : 3).map(function (x) { return x.dish; }) : [null], box = $("scene"), key = function (d) { return d ? d.id : "-"; };
    /* Chỉ thay đĩa có món đổi. Hiệu ứng dọn đĩa chỉ chạy lần đầu, không lặp lại khi kéo sức ăn */
    if (box.children.length) box.classList.add("is-set");
    items.forEach(function (d, i) {
      var old = box.children[i]; if (old && old.dataset.k === key(d)) return;
      var t = document.createElement("div"); t.innerHTML = plate(d, "p" + (i + 1), i ? "side" : "p1", !i); var n = t.firstChild; n.dataset.k = key(d); if (old) box.replaceChild(n, old); else box.appendChild(n);
    });
    while (box.children.length > items.length) box.lastChild.remove();
    $("ai-note").hidden = !items.some(function (d) { var p = d && photo(d.id); return p && p.ai; });
  }
  function paintRest(r) {
    var ok = usable(r), ch = changes(r), nx = next(r), m = r.menu, qs = questions();
    paintScene(r);
    html("why", why(r).map(function (x) { return "<p>" + E(x) + "</p>"; }).join("")); 
    $("chg-box").hidden = !ch.length; html("chg", ch.slice(0, 2).map(function (x) { return "<p>" + E(x) + "</p>"; }).join(""));
    $("next").textContent = nx.text; html("acts", nx.a.map(function (a, i) { return '<button type="button" class="btn' + (i ? " line" : "") + '" data-act="' + a.act + '">' + E(a.label) + "</button>"; }).join(""));

    $("menu-sum").textContent = !ok || !m.items.length ? "Chưa có bữa nào để gợi ý. Món chưa xác minh hoặc thiếu dữ liệu không được đưa vào đây." : m.portions + " phần, " + F.grams(m.grams) + " ăn được, trị giá khoảng " + F.money(m.value) + ". " + (m.warning ? m.warning + " " : "") + (r.mode === "max_value" ? "Đây là cách tính mức cao nhất, không phải thực đơn nên ăn." : SBO.engine.modeOf(r.mode).desc + " Kết luận ở đầu trang tính trên bữa này.") + " Tiền từng món đã làm tròn. Ảnh chỉ minh họa, món thật có thể khác.";
    $("menu-h").textContent = ok && r.mode === "max_value" ? "Món tạo nên giá trị" : "Bữa gợi ý"; /* cách tính mức cao nhất không phải bữa nên ăn, nên không gọi là gợi ý */
    var al = r.input.allergies.length > 0; $("menu-al").hidden = !al || !ok; $("menu-al").textContent = "Bạn khai dị ứng " + list(allergies()) + ". Các món dưới đây chỉ là món nhà hàng nói không dùng chất đó, vẫn có thể nhiễm chéo khi chế biến. Hãy xác nhận lại tại quầy trước khi ăn.";
    $("dishes").dataset.n = m.items.length; html("dishes", !ok ? "" : m.items.map(function (x, i) { return '<li><button type="button" class="dish" data-act="dish" data-id="' + E(x.dish.id) + '" aria-haspopup="dialog">' + plate(x.dish, "", i ? "item" : m.items.length === 3 || m.items.length === 4 ? "first" : "lead") + '<span class="d-t"><b>' + E(x.dish.name) + "</b><small>" + x.portions + " phần, " + F.grams(x.grams) + (x.dish.priceKind === "assumption" ? ", giá giả định" : "") + (!photo(x.dish.id) ? ", chưa có ảnh" : photo(x.dish.id).ai ? ", ảnh tạo bằng AI" : "") + '</small></span><span class="d-v">' + F.money(x.value) + "</span></button></li>"; }).join(""));
    html("qs", qs.map(function (q) { return "<li><b>" + E(q.text) + "</b><p>" + E(whyOf(q)) + "</p>" + (q.dishId ? '<button type="button" class="link" data-act="dish" data-id="' + E(q.dishId) + '" aria-haspopup="dialog">Ghi lại câu trả lời</button>' : "") + "</li>"; }).join(""));

    var st = S.get(); $("k-live").hidden = !r.eligible.some(function (d) { return d.altPricePerKg; });
    document.querySelectorAll('[name="k-live"]').forEach(function (x) { x.checked = x.value === (st.precooked ? "1" : told.live); }); document.querySelectorAll('[name="k-limit"]').forEach(function (x) { x.checked = x.value === (st.maxPortions === 1 ? "1" : told.limit); });
    var done = Object.keys(noted).filter(function (k) { return noted[k].restaurant === st.restaurantId && st.allergies.indexOf(noted[k].a) >= 0; }); html("noted", done.length ? "<h4>Câu trả lời dị ứng bạn đã ghi</h4><ul>" + done.map(function (k) { var n = noted[k], d = S.dish(n.id); return '<li><button type="button" class="link" data-act="dish" data-id="' + E(n.id) + '" aria-haspopup="dialog">' + E(d.name) + "</button> <span>" + E(SBO.engine.allergenName(n.a)) + ": " + E(lower(SAID[d.allergens[n.a]])) + "</span></li>"; }).join("") + "</ul>" : "");
    $("d-curve").hidden = !ok; $("d-all").hidden = !ok;
    if (ok) {
      var be = r.breakEven, at = function (v) { return v == null ? "chưa có trong " + F.grams(D.settings.curveMax) : F.grams(v); };
      $("curve-t").textContent = "Đường đậm là mức tạm tính, dải màu là khoảng từ mức thấp đến mức cao. Ăn từ mức nào trở lên thì đạt giá vé: mức thấp " + at(be.low) + ", tạm tính " + at(be.base) + ", mức cao " + at(be.high) + ". Các mốc này để tham khảo, không phải lượng nên ăn.";
      html("all-b", "<ul>" + ch.map(function (x) { return "<li>" + E(x) + "</li>"; }).join("") + "</ul>"); if ($("d-curve").open) SBO.drawCurve($("curve-box"), r);
    }
    paintCompare(); $("out-n").textContent = r.excluded.length + " món không được tính";
    html("out-b", r.excluded.length ? (r.input.allergies.length ? "<p>Món chưa xác minh luôn bị loại. Trang này không khẳng định món nào an toàn cho người dị ứng, hãy xác nhận trực tiếp với nhà hàng.</p>" : "") + outGroups(r).map(function (g) { return "<h3>" + g.list.length + " món " + g.why + '</h3><ul class="names">' + g.list.map(function (x) { return '<li><button type="button" class="link" data-act="dish" data-id="' + E(x.dish.id) + '" aria-haspopup="dialog">' + E(x.dish.name) + "</button></li>"; }).join("") + "</ul>"; }).join("") : "<p>Không có món nào bị loại.</p>");
    var by = {}; r.eligible.forEach(function (d) { var k = d.source ? d.source.label : d.priceKind === "user" ? "Bạn nhập" : "Giả định, chưa có nguồn"; by[k] = (by[k] || 0) + 1; });
    html("src-b", "<h3>Giá nguyên liệu</h3><ul>" + (Object.keys(by).map(function (k) { return "<li>" + E(k) + ": " + by[k] + " món</li>"; }).join("") || "<li>Chưa có món nào được tính.</li>") + "</ul><h3>Giả định</h3><ul>" + D.assumptions.filter(function (a) { return a.ref !== "P-34"; }).map(function (a) { return "<li>" + E(st.precooked && /hàng sống/.test(a.text) ? "Ghẹ và cua đang được tính theo giá hàng hấp sẵn, theo câu trả lời của bạn." : st.maxPortions === 1 && /phần mỗi món/.test(a.text) ? "Mỗi món tính một phần, theo câu trả lời của bạn. Khối lượng mỗi phần là giả định, chưa cân thực tế." : a.text.replace("Khoảng thận trọng đến lạc quan", "Khoảng từ mức thấp đến mức cao")) + "</li>"; }).join("") + "</ul><p>Trang này không dùng AI để tính. Nhãn món do AI gợi ý trong dữ liệu mẫu là mô phỏng, và món đó bị loại cho tới khi có người xác nhận.</p>");

    var now = (ok ? r.menu.name + ": " : "") + title(r) + (ok ? ", " + F.signed(diff(r)) + " so với giá vé" : ""); if (said && said !== now) { if (document.querySelector("dialog[open]")) pend = now; else $("live").textContent = now; } said = now; /* sau hộp thoại, vùng #live không được đọc: để dành tới lúc đóng */
  }
  function paintCompare() {
    var c = S.compare();
    html("cmp-b", "<h3>" + E(c.code === "none" ? "Ở cả hai hạng, mức tạm tính đều chưa đạt giá vé" : c.title) + "</h3><p>" + E(c.code === "none" ? "Tính theo cách ăn “" + SBO.engine.modeOf(c.mode).name + "”. Bạn có thể so với giá gọi món lẻ hoặc chọn nơi khác. Ăn nhiều hơn bình thường không phải là lời giải." : c.text.replace("giá trị tham chiếu cơ sở", "giá trị món tạm tính")) + '</p><div class="two">' + [["standard", c.standard], ["premium", c.premium]].map(function (x) {
      var r = x[1], t = S.tier(x[0]), on = S.get().tierId === x[0];
      return "<div><h4>Vé " + t.name + ", " + F.money(t.price) + '</h4><p class="two-v">' + E(title(r)) + "</p>" + (usable(r) ? "<p>Giá trị món tạm tính " + F.money(r.ceiling.base) + ", " + F.signed(diff(r)) + " so với giá vé.</p>" : "<p>Chưa có con số để so.</p>") + (on ? '<p class="fine">Bạn đang xem vé này.</p>' : '<button type="button" class="btn line" data-act="tier" data-id="' + x[0] + '">Xem vé ' + t.name + "</button>") + "</div>";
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
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(function () { SBO.toast("Đã sao chép các câu hỏi.", { key: "copy" }); }, manual); else manual();
  };
  /* Vẽ lại có thể thay mất nút đã mở hộp thoại: đưa focus về nút tương đương, hoặc về tiêu đề phần đó */
  function back(act, id, from) { var box = from && from.closest("section"); return function () {
    if (pend) { $("live").textContent = pend; pend = ""; }
    if (document.activeElement && document.activeElement !== document.body) return;
    var all = [].filter.call(document.querySelectorAll('[data-act="' + act + '"]'), function (x) { return (!id || x.dataset.id === id) && x.checkVisibility(); }), n = all.filter(function (x) { return box && box.contains(x); })[0] || all[0]; (n || $(id ? "ask-h" : "verdict")).focus({ preventScroll: !n }); }; }
  /* Lời của từng lựa chọn khớp câu hỏi gửi nhà hàng: "có dùng hoặc chế biến chung". Chế biến chung được xếp cùng "có", nên món bị loại */
  var SAID = { chua_ro: "Chưa hỏi", co: "Có dùng hoặc chế biến chung", khong_ghi_nhan: "Không dùng, vẫn có thể nhiễm chéo", khong_biet: "Nhà hàng không trả lời được" };
  ACT.dish = function (b) {
    var id = b.dataset.id, d = S.dish(id), s = S.get(), p = SBO.engine.portionOf(d, "base", s.precooked);
    var facts = p ? [["Giá tham chiếu", F.num(s.precooked && d.altPricePerKg || d.pricePerKg) + "đ/kg"], ["Nguyên liệu mỗi phần", F.grams(d.portionG)], ["Phần ăn được", F.grams(p.grams)], ["Giá trị một phần", F.money(p.value)]] : [["Giá tham chiếu", "Chưa có"]];
    var ask = s.allergies.map(function (a) { return d.allergens[a] === "co" && !noted[s.restaurantId + id + a] ? "<p>Món này có " + E(lower(SBO.engine.allergenName(a))) + ", nên bị loại khỏi phép tính.</p>" : '<fieldset class="pick"><legend>Nhà hàng trả lời gì về ' + E(lower(SBO.engine.allergenName(a))) + "?</legend>" + Object.keys(SAID).map(function (k) { return '<label><input type="radio" name="al-' + a + '" data-ch="allergen" data-id="' + E(id) + '" data-a="' + a + '" value="' + k + '"' + (d.allergens[a] === k ? " checked" : "") + "><span>" + SAID[k] + "</span></label>"; }).join("") + "</fieldset>"; }).join("");
    SBO.dialog({ title: d.name, className: "dlg-dish", onClose: back("dish", id, b), body: "<div>" + plate(d, "", "dialog") + '<p class="fine cap">' + (photo(id) ? "Ảnh minh họa, không phải món của nhà hàng, không cho biết thành phần hay khẩu phần. Ảnh: " + credit(SBO.PHOTOS[id]) + (SBO.PHOTOS[id].ai ? "." : ", đã cắt và chỉnh màu.") : SBO.PHOTOS[id] ? "Chưa tải được ảnh món này." : "Chưa có ảnh đủ quyền sử dụng cho món này.") + '</p></div><div><p>' + E(d.desc) + '</p><dl class="facts">' + facts.map(function (f) { return "<div><dt>" + f[0] + "</dt><dd>" + f[1] + "</dd></div>"; }).join("") + '</dl><p class="fine">' + (!p ? "Món này chưa có giá hoặc khối lượng nên chưa được tính." : d.source ? "Nguồn giá: " + E(d.source.label) + "." : "Giá này là giả định, chưa có nguồn.") + (d.altNote && d.altPricePerKg ? " " + E(d.altNote) + ": " + F.num(d.altPricePerKg) + "đ/kg." : "") + " Độ tin cậy: " + E(lower(d.confidence)) + "." + "</p>" + (ask ? ask + '<p class="fine">Chỉ ghi điều nhà hàng đã xác nhận với bạn. Câu trả lời ở đây không bảo đảm món an toàn. Ghi nhầm thì chọn lại ở mục “Câu trả lời dị ứng bạn đã ghi”.</p>' : "") + "</div>" });
  };
  CH.allergen = function (x) { var r = S.get().restaurantId; noted[r + x.dataset.id + x.dataset.a] = { restaurant: r, id: x.dataset.id, a: x.dataset.a }; S.setAllergen(x.dataset.id, x.dataset.a, x.value); SBO.toast("Đã ghi. " + (S.result().eligible.some(function (d) { return d.id === x.dataset.id; }) ? "Món này được đưa vào phép tính." : "Món này chưa được đưa vào phép tính."), { key: "allergen:" + r + ":" + x.dataset.id + ":" + x.dataset.a }); };
  CH["k-live"] = function (x) { told.live = x.value; S.set({ precooked: x.value === "1" }); paint(); }; /* vẽ lại cả khi phép tính không đổi: câu đã trả lời phải rời danh sách */
  CH["k-limit"] = function (x) { told.limit = x.value; S.set({ maxPortions: +x.value || D.settings.maxPortions }); paint(); };
  CH.mode = function (x) { S.set({ mode: x.value }); };
  ACT.setup = function () {
    function radios(name, legend, items, on) { return '<fieldset class="pick"><legend>' + legend + "</legend>" + items.map(function (i) { return '<label><input type="radio" name="' + name + '" data-ch="' + name + '" value="' + i.id + '"' + (i.id === on ? " checked" : "") + "><span><b>" + E(i.name) + "</b><small>" + E(i.note) + "</small></span></label>"; }).join("") + "</fieldset>"; }
    var s = S.get();
    SBO.dialog({ title: "Đổi vé và hồ sơ", onClose: back("setup"), body: radios("s-tier", "Hạng vé", D.tiers.map(function (t) { return { id: t.id, name: t.name + ", " + F.money(t.price), note: t.desc }; }), s.tierId) + radios("s-res", "Nhà hàng", D.restaurants.map(function (r) { return { id: r.id, name: r.name, note: r.desc }; }), s.restaurantId) + radios("s-pro", "Hồ sơ mẫu", D.profiles.map(function (p) { return { id: p.id, name: p.name, note: p.desc }; }), s.profileId) +
      '<fieldset class="pick"><legend>Bạn dị ứng với</legend><div class="als">' + D.allergens.map(function (a) { return '<label><input type="checkbox" data-ch="s-al" value="' + a.id + '"' + (s.allergies.indexOf(a.id) >= 0 ? " checked" : "") + "><span>" + E(a.name) + "</span></label>"; }).join("") + '</div><p class="fine">Món chưa được nhà hàng xác minh sẽ bị loại. Lựa chọn này chỉ nằm trong tab đang mở và mất khi bạn đóng tab.</p></fieldset><p class="acts"><button type="button" class="btn" data-close>Xem kết quả</button></p>' });
  };
  CH["s-tier"] = function (x) { S.set({ tierId: x.value }); };
  CH["s-res"] = function (x) { told = { live: "", limit: "" }; S.set({ restaurantId: x.value, precooked: false, maxPortions: D.settings.maxPortions }); }; /* câu trả lời của nhà hàng này không dùng cho nhà hàng khác */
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
    render: function () {
      var m = SBO.engine.modeOf(S.get().mode); if (!offered(m)) { S.set({ mode: D.settings.defaultMode }); SBO.toast("Cách ăn “" + m.name + "” cần món bạn đánh dấu thích, nên trang này đang tính theo “" + SBO.engine.modeOf(D.settings.defaultMode).name + "”.", { key: "mode" }); }
      clearTimeout(timer); said = ""; $("main").innerHTML = skeleton(); if (new URLSearchParams(location.search).get("mo") === "1") document.querySelectorAll(".deep details").forEach(function (d) { d.open = true; }); /* ?mo=1: mở sẵn mọi phần giải thích */ beam = SBO.Beam($("beam")); width = innerWidth; paint(); }
  });
})();
