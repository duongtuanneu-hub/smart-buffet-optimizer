/* Hai hình vẽ dữ liệu của Concept D: cán cân có điểm tựa là giá vé, và đường giá trị theo sức ăn.
   Vẽ theo đúng bề rộng điểm ảnh của khung chứa, nên cỡ chữ không đổi giữa mobile và desktop. */
(function () {
  "use strict";
  var SBO = window.SBO, F = SBO.fmt, NS = "http://www.w3.org/2000/svg";
  function el(tag, attrs, parent, text) { var n = document.createElementNS(NS, tag); for (var k in attrs) n.setAttribute(k, attrs[k]); if (text != null) n.textContent = text; if (parent) parent.appendChild(n); return n; }

  /* Độ nghiêng theo mức kết luận, không theo số tiền: âm là phía giá vé nặng hơn, dương là phía giá trị nặng hơn */
  var TILT = { worth: 1, lean_worth: 0.65, lean_not: -0.65, not_worth: -1 };
  var CASES = [["low", "Mức thấp"], ["high", "Mức cao"], ["base", "Tạm tính"]];

  /* Vị trí trên thanh đúng tỷ lệ tiền ở cả hai phía của giá vé. Khung rộng thì số nằm ngay cạnh điểm; khung hẹp thì trang hiện chú giải bên dưới */
  SBO.Beam = function (box) {
    var svg = el("svg", { "aria-hidden": "true", class: "beam" }, box), left = el("text", { class: "bm-side" }, svg, "Giá vé nặng hơn"), right = el("text", { class: "bm-side", "text-anchor": "end" }, svg, "Giá trị món nặng hơn");
    var ground = el("path", { class: "bm-ground" }, svg), foot = el("path", { class: "bm-foot" }, svg), price = el("text", { class: "bm-price", "text-anchor": "middle" }, svg);
    var arm = el("g", { class: "bm-arm" }, svg), bar = el("path", { class: "bm-bar" }, arm), range = el("path", { class: "bm-range" }, arm), dot = {}, tag = {}, W = 0;
    CASES.forEach(function (c) { dot[c[0]] = c[0] === "base" ? el("circle", { class: "bm-base", r: 12 }, arm) : el("path", { class: "bm-end", d: c[0] === "low" ? "M0-8L8 0L0 8L-8 0Z" : "M0-8L8 7H-8Z" }, arm); });
    CASES.forEach(function (c) { var g = el("g", { class: "bm-tag bm-tag-" + c[0] }, svg); tag[c[0]] = [el("text", { "text-anchor": "middle" }, g), el("text", { class: "bm-num", "text-anchor": "middle" }, g), el("path", {}, g)]; });
    return {
      measure: function () { W = 0; },
      paint: function (r, usable) {
        if (!usable) return; if (!W) W = Math.floor(box.clientWidth); if (!W) return; /* không có số thì trang ẩn cả cán cân */
        var wide = W >= 640, L = Math.min(W, 960), x0 = (W - L) / 2, cx = W / 2, H = wide ? 186 : 122, y = wide ? 82 : 54, half = L / 2 - 16, a = (TILT[r.verdict.code] || 0) * (wide ? 6.5 : Math.min(9, Math.atan(32 / half) * 180 / Math.PI)), rad = a * Math.PI / 180;
        box.parentNode.classList.toggle("is-wide", wide);
        svg.setAttribute("viewBox", "0 0 " + W + " " + H); svg.setAttribute("width", W); svg.setAttribute("height", H);
        left.setAttribute("x", x0); right.setAttribute("x", W - x0); left.setAttribute("y", 14); right.setAttribute("y", 14);
        foot.setAttribute("d", "M" + cx + " " + (y + 3) + "L" + (cx + 17) + " " + (H - 26) + "H" + (cx - 17) + "Z"); ground.setAttribute("d", "M" + (cx - 46) + " " + (H - 26) + "H" + (cx + 46));
        price.setAttribute("x", cx); price.setAttribute("y", H - 6); price.textContent = "Giá vé " + F.money(r.price);
        bar.setAttribute("d", "M" + (x0 + 16) + " " + y + "H" + (W - x0 - 16));
        arm.style.transformOrigin = cx + "px " + y + "px"; if (!arm.style.transform) { arm.style.transform = "rotate(0deg)"; svg.getBoundingClientRect(); } /* lần đầu cân đi từ thăng bằng */
        arm.style.transform = "rotate(" + a.toFixed(2) + "deg)";
        var c = r.ceiling, k = half / Math.max(Math.abs(c.low - r.price), Math.abs(c.high - r.price), r.price * 0.3), off = function (v) { return (v - r.price) * k; };
        range.setAttribute("d", "M" + (cx + off(c.low)) + " " + y + "H" + (cx + off(c.high)));
        var at = {}; CASES.forEach(function (s) {
          var id = s[0], d = off(c[id]), px = cx + d * Math.cos(rad), py = y + d * Math.sin(rad), t = tag[id]; dot[id].setAttribute("transform", "translate(" + (cx + d).toFixed(1) + " " + y + ")");
          if (id !== "base" && Math.abs(px - cx) < 84) px = cx + (d < 0 ? -84 : 84); /* chừa chỗ cho chân cân */
          var pad = id === "base" ? 112 : 76; px = Math.max(pad, Math.min(W - pad, px));
          /* Hai số dưới thanh không được đè nhau: dời số gần chân cân vào trong, kẻ nét nối về điểm của nó */
          if (id !== "base" && at.low != null && Math.abs(px - at.low) < 156) { if (px > cx) { px = Math.max(px, at.low); at.low = px - 156; place("low", at.low); } else px = at.low + 156; }
          at[id] = px; at[id + "x"] = cx + d * Math.cos(rad); at[id + "y"] = py; at[id + "t"] = id === "base" ? py - 40 : 0;
          t[0].textContent = s[1] + " " + F.money(c[id]); t[1].textContent = F.signed(F.gap(r.price, c[id]));
          place(id, px);
        });
        function place(id, x) {
          var t = tag[id], y0 = at[id + "t"] || Math.max(at[id + "y"], y + (x - cx) * Math.tan(rad)) + 36; /* hai số dưới luôn nằm dưới thanh, kể cả khi bị dời theo thanh nghiêng */ t[0].setAttribute("x", x.toFixed(1)); t[1].setAttribute("x", x.toFixed(1)); t[0].setAttribute("y", y0.toFixed(1)); t[1].setAttribute("y", (y0 + (id === "base" ? 20 : 18)).toFixed(1));
          t[2].setAttribute("d", id !== "base" && Math.abs(x - at[id + "x"]) > 64 ? "M" + at[id + "x"].toFixed(1) + " " + (at[id + "y"] + 9).toFixed(1) + "L" + x.toFixed(1) + " " + (y0 - 13).toFixed(1) : "");
        }
      }
    };
  };

  /* Đường giá trị theo sức ăn: dải từ mức thấp đến mức cao, đường tạm tính, giá vé và mức ăn đang chọn */
  SBO.drawCurve = function (box, r) {
    var W = Math.floor(box.clientWidth), H = W < 560 ? 250 : 320, L = 58, R = 12, T = 16, B = 34, g = r.curve.grams, n = g.length - 1, S = SBO.data.settings; if (W < 200) return;
    var top = Math.max(Math.max.apply(null, r.curve.high), r.price * 1.15), step = top > 1600000 ? 500000 : top > 800000 ? 400000 : 200000, X = function (v) { return L + v / S.curveMax * (W - L - R); }, Y = function (v) { return H - B - v / top * (H - T - B); };
    function line(a) { return a.map(function (v, i) { return (i ? "L" : "M") + X(g[i]).toFixed(1) + " " + Y(v).toFixed(1); }).join(""); }
    box.textContent = "";
    var svg = el("svg", { viewBox: "0 0 " + W + " " + H, width: W, height: H, "aria-hidden": "true", class: "curve" }, box), back = r.curve.low.map(function (v, i) { return "L" + X(g[i]).toFixed(1) + " " + Y(v).toFixed(1); }).reverse().join("");
    for (var v = 0; v <= top; v += step) { el("path", { class: "cv-grid", d: "M" + L + " " + Y(v) + "H" + (W - R) }, svg); el("text", { class: "cv-t", x: L - 8, y: Y(v) + 4, "text-anchor": "end" }, svg, v ? F.moneyK(v) : "0"); }
    for (var q = 0; q <= S.curveMax; q += W < 560 ? 300 : 150) if (Math.abs(q - r.capacity) > (W < 560 ? 150 : 70)) el("text", { class: "cv-t", x: X(q), y: H - 12, "text-anchor": q === S.curveMax ? "end" : "middle" }, svg, F.grams(q));
    el("path", { class: "cv-band", d: line(r.curve.high) + back + "Z" }, svg); el("path", { class: "cv-price", d: "M" + L + " " + Y(r.price) + "H" + (W - R) }, svg); el("path", { class: "cv-base", d: line(r.curve.base) }, svg);
    el("path", { class: "cv-cap", d: "M" + X(r.capacity) + " " + T + "V" + (H - B) }, svg); el("circle", { class: "cv-dot", cx: X(r.capacity), cy: Y(r.ceiling.base), r: 7 }, svg);
    el("text", { class: "cv-l", x: L + 6, y: Y(r.price) - 8 }, svg, "Giá vé"); el("text", { class: "cv-l", x: X(r.capacity), y: H - 12, "text-anchor": "middle" }, svg, F.grams(r.capacity));
  };
})();
