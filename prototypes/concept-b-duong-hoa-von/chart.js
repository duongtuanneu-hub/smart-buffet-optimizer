/* Biểu đồ xương sống của concept B, SVG tự viết.
   BChart.create(host, opts) -> { update(model, o), dragging(), destroy() }
     opts:  { onCapacity(gram, done), onPrice(dong, done) } – bỏ callback nào thì tay nắm đó không hiện.
     model: { curve, price, capacity, breakEven, known, emptyText, desc, ghost, stage, fresh }
   BChart.regions(host, model) vẽ bản đồ sức ăn × giá vé.
   Mọi giá trị lấy từ result của engine; file này chỉ quy đổi ra tọa độ. */
(function () {
  "use strict";
  var SBO = window.SBO, S = SBO.data.settings, F = SBO.fmt, uid = 0;
  var GMAX = S.curveMax, STEP = S.step, KEYS = ["low", "base", "high"];
  var NAME = { low: "Thận trọng", base: "Cơ sở", high: "Lạc quan" };

  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function n1(v) { return Math.round(v * 10) / 10; }
  function at(arr, g) { return arr[clamp(Math.floor(g / STEP), 0, arr.length - 1)]; }
  function kLabel(v) { return v === 0 ? "0" : F.moneyK(v); }

  /* Đường bậc thang: giá trị chỉ đổi khi đủ gram cho phần tiếp theo */
  function stepPath(arr, x, y, i0, i1) {
    var d = "M" + n1(x(i0 * STEP)) + " " + n1(y(arr[i0]));
    for (var i = i0 + 1; i <= i1; i++) if (arr[i] !== arr[i - 1] || i === i1) d += "H" + n1(x(i * STEP)) + "V" + n1(y(arr[i]));
    return d;
  }
  function backPath(arr, x, y, i0, i1) {
    var d = "L" + n1(x(i1 * STEP)) + " " + n1(y(arr[i1]));
    for (var i = i1 - 1; i >= i0; i--) if (arr[i] !== arr[i + 1] || i === i0) d += "H" + n1(x((i + 1) * STEP)) + "V" + n1(y(arr[i])) + (i === i0 ? "H" + n1(x(i * STEP)) : "");
    return d;
  }

  /* Gọi fn khi bề rộng của el đổi. Quan sát một phần tử dò cao 0px chứ không quan sát el: fn thường làm el cao lên hoặc thấp đi,
     và nếu đổi cỡ chính phần tử đang được quan sát thì trình duyệt báo "ResizeObserver loop completed with undelivered notifications". */
  function onWidth(el, fn, inside) {
    var probe = document.createElement("div"), w = inside ? el.clientWidth : 0; /* ngoài biểu đồ thì vẽ cả ở lần gọi đầu, như bản cũ */
    probe.className = "ch-probe"; probe.setAttribute("aria-hidden", "true"); probe.style.height = "0";
    if (inside) el.appendChild(probe); else el.parentNode.insertBefore(probe, el);
    var ro = new ResizeObserver(function () { var n = el.clientWidth; if (n && n !== w) { w = n; fn(); } });
    ro.observe(probe);
    return function () { ro.disconnect(); };
  }

  function create(host, opts) {
    opts = opts || {};
    var id = "bc" + ++uid, model = null, view = null, geo = null, hover = null, drag = null, raf = 0, touchTimer = 0;
    host.classList.add("ch");
    host.innerHTML =
      '<div class="ch-read" aria-hidden="true"></div>' +
      '<div class="ch-plot"><svg role="img" aria-label=""></svg><div class="ch-x" hidden></div>' +
      (opts.onPrice ? '<div class="ch-line" data-h="price"></div>' : "") +
      '<div class="ch-cap' + (opts.onCapacity ? " can" : "") + '" data-h="cap" aria-hidden="true"><span class="ch-pill"></span></div>' +
      '<div class="ch-price' + (opts.onPrice ? " can" : "") + '" data-h="price" aria-hidden="true"></div>' +
      '<div class="ch-empty" hidden></div></div>';
    var plot = host.querySelector(".ch-plot"), svg = host.querySelector("svg"), read = host.querySelector(".ch-read"), cross = host.querySelector(".ch-x");
    var cap = host.querySelector(".ch-cap"), pill = host.querySelector(".ch-pill"), tag = host.querySelector(".ch-price"), line = host.querySelector(".ch-line"), empty = host.querySelector(".ch-empty");

    /* Đỉnh trục theo đường cơ sở để vùng giao với giá vé nằm giữa khung. Không phụ thuộc giá vé, nên kéo giá vé trục đứng yên;
       1,3 triệu luôn chứa được giá vé tối đa. Đường lạc quan có thể vượt khung và khi đó được ghi rõ. */
    function topOf(m) {
      var top = S.maxPrice + 100000, last = function (c) { return c.base[c.base.length - 1] * 1.35; };
      if (m.known) top = Math.max(top, last(m.curve));
      if (m.ghost && m.ghost.known) top = Math.max(top, last(m.ghost.curve));
      return Math.ceil(top / 100000) * 100000;
    }
    function target(m) { return { low: m.curve.low, base: m.curve.base, high: m.curve.high, price: m.price, capacity: m.capacity, top: topOf(m), done: true }; }

    function update(m, o) {
      var to = target(m), from = view, can = o && o.animate && from && model && model.known && m.known && !SBO.reducedMotion();
      model = m; cancelAnimationFrame(raf);
      svg.setAttribute("aria-label", m.desc || "");
      if (can) can = !(from.price === to.price && from.capacity === to.capacity && from.top === to.top && KEYS.every(function (k) { return to[k].every(function (b, i) { return b === from[k][i]; }); }));
      if (!can) { view = to; draw(); return; }
      var t0 = null;
      (function tick(now) {
        if (now == null) { raf = requestAnimationFrame(tick); return; }
        if (t0 == null) t0 = now;
        var p = clamp((now - t0) / 260, 0, 1), e = 1 - Math.pow(1 - p, 3), mix = function (a, b) { return a + (b - a) * e; };
        if (p >= 1) { view = to; draw(); return; }
        var v = { price: mix(from.price, to.price), capacity: mix(from.capacity, to.capacity), top: mix(from.top, to.top), done: false };
        KEYS.forEach(function (k) { v[k] = to[k].map(function (b, i) { return mix(from[k][i], b); }); });
        view = v; draw(); raf = requestAnimationFrame(tick);
      })();
    }

    function draw() {
      var W = plot.clientWidth; if (!W || !view) return;
      var m = model, v = view, narrow = W < 600, H = narrow ? 346 : W < 860 ? 426 : 496;
      var L = narrow ? 48 : 56, R = narrow ? 10 : 92, T = 34 /* chừa một dòng cho "k = nghìn đồng" phía trên số cao nhất của trục */, B = 68, pw = W - L - R, ph = H - T - B, end = GMAX / STEP;
      var stage = m.stage == null ? 9 : m.stage, under = "", over = "", t, i;
      function x(g) { return L + (g / GMAX) * pw; }
      function y(d) { return T + ph - (d / v.top) * ph; }
      function text(cls, tx, ty, str, anchor) { return '<text class="' + cls + '" x="' + n1(tx) + '" y="' + n1(ty) + '"' + (anchor ? ' text-anchor="' + anchor + '"' : "") + ">" + SBO.esc(str) + "</text>"; }
      geo = { x: x, y: y, L: L, pw: pw, T: T, ph: ph, top: v.top };
      svg.setAttribute("viewBox", "0 0 " + W + " " + H); svg.setAttribute("width", W); svg.setAttribute("height", H);
      plot.style.height = H + "px";
      /* Ghi chữ và cho hiện trước khi đo: đo khi nhãn còn chữ cũ thì nhãn không đổi bên và che mất điểm hòa vốn */
      tag.hidden = stage < 4; tag.textContent = "Vé " + F.money(v.price);
      var cx = x(v.capacity), py = y(v.price), tagW = tag.offsetWidth || 110;

      /* Lưới và trục */
      for (t = 0; t <= v.top; t += 500000) under += '<path class="' + (t ? "g-grid" : "g-axis") + '" d="M' + L + " " + n1(y(t)) + "H" + n1(x(GMAX)) + '"/>' + text("g-tick", L - 7, y(t) + 4, kLabel(t), "end");
      for (t = 0; t <= GMAX; t += narrow ? 300 : 150) {
        under += '<path class="g-axis" d="M' + n1(x(t)) + " " + n1(y(0)) + 'v5"/>';
        if (Math.abs(x(t) - cx) >= 18) under += text("g-tick", x(t), y(0) + 19, F.num(t) + (t === GMAX ? " g" : ""), t === GMAX && narrow ? "end" : "middle");
      }
      under += text("g-tick", 0, 11, "k = nghìn đồng");

      /* Bản hiện tại, vẽ mờ phía sau bản thử. Nhãn chỉ hiện khi đủ chỗ */
      var gh = m.ghost, lines = "";
      if (gh) {
        if (gh.known) lines += '<path class="g-ghost" d="' + stepPath(gh.curve.base, x, y, 0, end) + '"/>';
        if (gh.price !== m.price) {
          var gy = y(gh.price); lines += '<path class="g-ghost-price" d="M' + L + " " + n1(gy) + "H" + n1(x(GMAX)) + '"/>';
          var clear = Math.abs(gy - py) > 22 && (!narrow || !m.known || KEYS.every(function (k) { return Math.abs(y(v[k][end]) - gy) > 26; }));
          if (clear) over += text("g-ghost-t", x(GMAX) - 4, gy - 5, "vé hiện tại", "end");
        }
        if (gh.capacity !== m.capacity) { lines += '<path class="g-ghost-cap" d="M' + n1(x(gh.capacity)) + " " + T + "V" + n1(y(0)) + '"/>'; over += text("g-ghost-t", clamp(x(gh.capacity), 142, W - 50), T - 6, "hiện tại " + F.grams(gh.capacity), "middle"); }
      }

      /* Dải ước tính và ba đường, cắt theo khung */
      if (m.known) {
        if (stage >= 3) {
          var band = stepPath(v.high, x, y, 0, end) + backPath(v.low, x, y, 0, end) + "Z";
          lines += '<path class="g-band" d="' + band + '"/><path class="g-band-h" fill="url(#' + id + 'h)" d="' + band + '"/>';
        }
        if (stage >= 2 && m.stage !== 2) lines += '<path class="g-glow" d="' + stepPath(v.base, x, y, 0, end) + '"/>';
        KEYS.forEach(function (k, n) { if (stage >= n + 1) lines += '<path class="g-' + k + (m.stage === n + 1 ? " g-draw" : "") + '" pathLength="1" d="' + stepPath(v[k], x, y, 0, end) + '"/>'; });
      }
      if (stage >= 4) lines += '<path class="g-price" d="M' + L + " " + n1(py) + "H" + n1(x(GMAX)) + '"/>';

      /* Tên đường ghi trực tiếp */
      if (m.known) {
        var hiOut = v.high[end] > v.top, nx = narrow ? x(GMAX) - 2 : x(GMAX) + 8, an = narrow ? "end" : "start";
        var yb = narrow ? y(v.base[end]) - 8 : y(v.base[end]) + 4, yl = narrow ? y(v.low[end]) + 16 : Math.max(y(v.low[end]) + 4, yb + 17);
        if (stage >= 1 && m.stage !== 1) over += text("g-name", nx, yl, NAME.low, an);
        if (stage >= 2 && m.stage !== 2) over += text("g-name b", nx, yb, NAME.base, an);
        if (stage >= 3 && !hiOut) over += text("g-name", nx, narrow ? Math.max(T + 12, y(v.high[end]) - 8) : Math.min(y(v.high[end]) + 4, yb - 17), NAME.high, an);
        if (stage >= 3 && hiOut) {
          for (i = 0; i < end && v.high[i] <= v.top; i++) { /* tìm gram đầu tiên vượt khung */ }
          var hx = x(i * STEP) + 8; if (cx > hx - 8 && cx < hx + 142) hx = cx + 8;
          if (hx + 136 > W) over += text("g-name", W - 2, T + 14, NAME.high + ", vượt khung", "end"); else over += text("g-name", hx, T + 14, NAME.high + ", vượt khung", "start");
        }
      }

      /* Vạch sức ăn và các giá trị nằm trong khung tại đó */
      lines += '<path class="g-cap" d="M' + n1(cx) + " " + T + "V" + n1(y(0) + 26) + '"/>';
      if (m.known && stage >= 5) {
        KEYS.forEach(function (k) { var d = at(v[k], v.capacity); if (d <= v.top) lines += '<circle class="g-dot ' + k + '" cx="' + n1(cx) + '" cy="' + n1(y(d)) + '" r="' + (k === "base" ? 5.5 : 3.5) + '"/>'; });
        /* Màn hẹp đã có số ở dòng đọc phía trên; màn rộng ghi cạnh chấm, tránh nhãn vé */
        if (!narrow && v.done) {
          var bv = at(v.base, v.capacity), left = cx - L > 96 && !(cx - 100 < L + tagW + 8 && Math.abs(y(bv) - 14 - py) < 30);
          over += text("g-val", cx + (left ? -11 : 11), y(bv) - 10, F.money(bv), left ? "end" : "start");
        }
      }

      /* Điểm hòa vốn: chỉ của đường cơ sở, là chú thích chứ không phải mục tiêu. Chữ nằm sát trục, phía không có vạch sức ăn */
      var be = m.known && v.done && stage >= 5 ? m.breakEven.base : null;
      if (be != null) {
        var bx = x(be), room = narrow ? 104 : 164, flip = (cx >= bx - 4 && cx < bx + room) || bx + room > x(GMAX);
        lines += '<path class="g-drop" d="M' + n1(bx) + " " + n1(py) + "V" + n1(y(0)) + '"/><circle class="g-be" cx="' + n1(bx) + '" cy="' + n1(py) + '" r="6"/>';
        if (!flip || bx - room > L) over += text("g-note", bx + (flip ? -9 : 9), y(0) - 9, (narrow ? "hòa vốn " : "Hòa vốn cơ sở: ") + F.grams(be), flip ? "end" : "start");
      }
      svg.innerHTML = '<defs><clipPath id="' + id + 'c"><rect x="' + L + '" y="' + T + '" width="' + (pw + 1) + '" height="' + (ph + 60) + '"/></clipPath><pattern id="' + id + 'h" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path class="g-hatch" d="M0 0V6"/></pattern></defs>' +
        under + '<g clip-path="url(#' + id + 'c)">' + lines + "</g>" + over;

      cap.style.left = n1(cx) + "px"; pill.textContent = F.grams(v.capacity); pill.style.top = n1(y(0) + 26) + "px";
      /* Nhãn vé đứng bên trái; nhường chỗ khi điểm hòa vốn nằm sát trái. Không đổi bên khi đang kéo. */
      if (v.done && (!drag || drag.kind !== "price")) tag.classList.toggle("right", be != null && x(be) < L + tagW + 12);
      var rightSide = tag.classList.contains("right");
      tag.style.top = n1(py) + "px";
      tag.style.left = rightSide ? "auto" : L + "px"; tag.style.right = rightSide ? R + "px" : "auto";
      if (line) { line.style.top = n1(py) + "px"; line.style.left = L + "px"; line.style.right = R + "px"; }
      empty.hidden = m.known; if (!m.known) empty.textContent = m.emptyText || "Chưa đủ dữ liệu để vẽ đường giá trị.";
      paintHover();
    }

    /* Dòng đọc số cố định phía trên biểu đồ: không che đường, dùng được khi chạm */
    function paintHover() {
      var m = model; if (!m || !geo) return;
      var g = hover == null ? m.capacity : hover, stage = m.stage == null ? 9 : m.stage;
      if (!m.known || stage < 5) { read.innerHTML = '<span class="rd-g">' + (m.known ? "Đang dựng biểu đồ" : "Chưa có số để đọc") + "</span>"; cross.hidden = true; return; }
      var row = function (k) { return '<span class="rd"><i class="sw ' + k + '"></i>' + NAME[k] + " <b>" + F.money(at(m.curve[k], g)) + "</b></span>"; };
      read.innerHTML = '<span class="rd-g">' + (hover == null ? "Sức ăn " : "Tại ") + F.grams(g) + "</span>" + row("low") + row("base") + row("high");
      cross.hidden = hover == null; if (hover != null) { cross.style.left = n1(geo.x(hover)) + "px"; cross.style.top = geo.T + "px"; cross.style.height = geo.ph + "px"; }
    }
    function local(e) { var r = plot.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; }
    function gramAt(px) { return clamp(Math.round(((px - geo.L) / geo.pw) * GMAX / STEP) * STEP, 0, GMAX); }
    function priceAt(py) { return ((geo.T + geo.ph - py) / geo.ph) * geo.top; }

    function down(e) {
      clearTimeout(touchTimer);
      if (!geo || (e.pointerType === "mouse" && e.button !== 0)) return;
      var h = e.target.closest("[data-h]"), kind = h && h.dataset.h, p = local(e);
      if (kind === "cap" && opts.onCapacity || kind === "price" && opts.onPrice) {
        drag = { kind: kind, el: h, pid: e.pointerId, off: kind === "cap" ? p.x - geo.x(model.capacity) : p.y - geo.y(model.price), v: null };
        h.setPointerCapture(e.pointerId); host.classList.add("dragging"); hover = null; paintHover(); e.preventDefault(); return;
      }
      if (e.pointerType !== "mouse") { hover = gramAt(p.x); paintHover(); }
    }
    function move(e) {
      if (!geo) return; var p = local(e);
      if (drag) {
        if (e.pointerId !== drag.pid) return;
        var val = drag.kind === "cap" ? clamp(gramAt(p.x - drag.off), S.minCapacity, S.maxCapacity) : clamp(Math.round(priceAt(p.y - drag.off) / 5000) * 5000, S.minPrice, S.maxPrice);
        if (val !== drag.v) { drag.v = val; (drag.kind === "cap" ? opts.onCapacity : opts.onPrice)(val, false); }
        return;
      }
      if (e.pointerType === "touch" && e.buttons === 0) return;
      var g = p.x < geo.L - 4 || p.x > geo.L + geo.pw + 4 || p.y > geo.T + geo.ph + 4 ? null : gramAt(p.x);
      if (g !== hover) { hover = g; paintHover(); }
    }
    function up(e) {
      /* Chạm xong thì số đọc tự trở về sức ăn đang chọn */
      if (!drag && e.pointerType !== "mouse" && hover != null) touchTimer = setTimeout(function () { hover = null; paintHover(); }, 3000);
      if (!drag || e.pointerId !== drag.pid) return;
      var d = drag; drag = null; host.classList.remove("dragging");
      if (d.v != null) (d.kind === "cap" ? opts.onCapacity : opts.onPrice)(d.v, true);
    }
    plot.addEventListener("pointerdown", down);
    plot.addEventListener("pointermove", move);
    plot.addEventListener("pointerup", up);
    plot.addEventListener("pointercancel", up);
    plot.addEventListener("pointerleave", function (e) { if (!drag && e.pointerType === "mouse" && hover != null) { hover = null; paintHover(); } });

    var stop = onWidth(plot, draw, true);
    return {
      update: update,
      dragging: function () { return !!drag; },
      destroy: function () { cancelAnimationFrame(raf); clearTimeout(touchTimer); stop(); }
    };
  }

  /* Bản đồ sức ăn × giá vé. Ba đường cong chính là ranh giới giữa bốn mức:
     dưới đường thận trọng = cả ba kịch bản đạt; trên đường lạc quan = không kịch bản nào đạt. */
  function regions(host, m) {
    var W = host.clientWidth; if (!W) return;
    var H = Math.round(clamp(W * 0.62, 220, 340)), L = 48, R = 12, T = 10, B = 30, pw = W - L - R, ph = H - T - B;
    var g0 = S.minCapacity, g1 = S.maxCapacity, p0 = S.minPrice, p1 = S.maxPrice, i0 = g0 / STEP, i1 = g1 / STEP, id = "rg" + ++uid;
    function x(g) { return L + ((g - g0) / (g1 - g0)) * pw; }
    function y(d) { return T + ph - ((clamp(d, p0, p1) - p0) / (p1 - p0)) * ph; }
    function area(k) { return stepPath(m.curve[k], x, y, i0, i1) + "V" + (T + ph) + "H" + L + "Z"; }
    var s = '<defs><pattern id="' + id + 'a" width="9" height="9" patternUnits="userSpaceOnUse"><rect width="9" height="9" class="r-1"/><circle cx="4.5" cy="4.5" r="1" class="r-ink"/></pattern>' +
      '<pattern id="' + id + 'b" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="7" height="7" class="r-2"/><path d="M0 0V7" class="r-hatch"/></pattern></defs>' +
      '<rect class="r-0" x="' + L + '" y="' + T + '" width="' + pw + '" height="' + ph + '"/><path fill="url(#' + id + 'a)" d="' + area("high") + '"/><path fill="url(#' + id + 'b)" d="' + area("base") + '"/><path class="r-3" d="' + area("low") + '"/>' +
      '<path class="r-edge" d="' + stepPath(m.curve.high, x, y, i0, i1) + stepPath(m.curve.base, x, y, i0, i1) + stepPath(m.curve.low, x, y, i0, i1) + '"/><rect class="r-frame" x="' + L + '" y="' + T + '" width="' + pw + '" height="' + ph + '"/>';
    [400000, 800000, 1200000].forEach(function (t) { s += '<text class="g-tick" x="' + (L - 7) + '" y="' + n1(y(t) + (t === p1 ? 9 : 4)) + '" text-anchor="end">' + F.moneyK(t) + "</text>"; });
    [150, 300, 450, 600, 800].forEach(function (t) { s += '<text class="g-tick" x="' + n1(x(t)) + '" y="' + (T + ph + 18) + '" text-anchor="' + (t === g1 ? "end" : t === g0 ? "start" : "middle") + '">' + t + (t === g1 ? " g" : "") + "</text>"; });
    /* Nhãn đặt ở chỗ vùng dày nhất; vùng quá mỏng thì chỉ có trong chú giải bên dưới */
    var px = x(m.capacity), py = y(m.price);
    [["Không đáng", null, "high", ""], ["Nghiêng về không đáng", "high", "base", ""], ["Nghiêng về đáng", "base", "low", ""], ["Đáng", "low", null, " on"]].forEach(function (r) {
      var half = r[0].length * 3.4 + 4, best = 0, bx = 0, by = 0;
      for (var i = i0; i <= i1; i++) {
        var gx = x(i * STEP); if (gx - half < L || gx + half > L + pw) continue;
        var a = r[1] ? y(m.curve[r[1]][i]) : T, b = r[2] ? y(m.curve[r[2]][i]) : T + ph, mid = (a + b) / 2, near = Math.abs(gx - px) < half + 12 && Math.abs(mid - py) < 22;
        if (b - a > best && !near) { best = b - a; bx = gx; by = mid; }
      }
      if (best > 26) s += '<text class="r-name' + r[3] + '" x="' + n1(bx) + '" y="' + n1(by + 4) + '" text-anchor="middle">' + r[0] + "</text>";
    });
    if (m.ghost) s += '<circle class="r-ghost" cx="' + n1(x(m.ghost.capacity)) + '" cy="' + n1(y(m.ghost.price)) + '" r="6"/>';
    s += '<path class="r-cross" d="M' + n1(px) + " " + T + "V" + (T + ph) + "M" + L + " " + n1(py) + "H" + (L + pw) + '"/><circle class="r-dot" cx="' + n1(px) + '" cy="' + n1(py) + '" r="7"/>';
    host.innerHTML = '<svg role="img" aria-label="' + SBO.esc(m.desc) + '" width="' + W + '" height="' + H + '" viewBox="0 0 ' + W + " " + H + '">' + s + "</svg>";
    host.onclick = !m.onPick ? null : function (e) {
      var b = host.getBoundingClientRect(), gx = e.clientX - b.left, gy = e.clientY - b.top;
      if (gx < L || gx > L + pw || gy < T || gy > T + ph) return;
      m.onPick(clamp(Math.round((g0 + ((gx - L) / pw) * (g1 - g0)) / STEP) * STEP, g0, g1), clamp(Math.round((p1 - ((gy - T) / ph) * (p1 - p0)) / 5000) * 5000, p0, p1));
    };
  }

  window.BChart = { create: create, onWidth: onWidth, regions: regions, clamp: clamp };
})();
