/* Men Ngọc – hình món nhìn từ trên xuống, tự vẽ bằng SVG. Hình minh họa, không phải ảnh món thật.
   Mọi hình nằm trong một <defs> duy nhất; mỗi đĩa chỉ là vài thẻ <use>, nên không trùng id và nhẹ.
   Khung vẽ 400 x 400, tâm (200, 200), món nằm trong bán kính khoảng 125. Ánh sáng từ trên bên trái. */
(function () {
  "use strict";
  var SBO = window.SBO;

  /* ---- Số ngẫu nhiên có hạt giống: hình luôn giống nhau ở mọi lần mở ---- */
  var seed = 7;
  function rs(n) { seed = n; }
  function rnd() { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; }
  function R(a, b) { return a + (b - a) * rnd(); }
  function f(n) { return Math.round(n * 10) / 10; }
  function times(n, fn) { var s = ""; for (var i = 0; i < n; i++) s += fn(i); return s; }

  /* ---- Nét cơ bản ---- */
  function P(d, fill, x) { return '<path d="' + d + '" fill="' + fill + '" ' + (x || "") + "/>"; }
  function L(d, col, w, x) { return '<path d="' + d + '" fill="none" stroke="' + col + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round" ' + (x || "") + "/>"; }
  function O(cx, cy, rx, ry, fill, rot, x) { return '<ellipse cx="' + f(cx) + '" cy="' + f(cy) + '" rx="' + f(rx) + '" ry="' + f(ry) + '" fill="' + fill + '" ' + (rot ? 'transform="rotate(' + f(rot) + " " + f(cx) + " " + f(cy) + ')" ' : "") + (x || "") + "/>"; }
  function at(x, y, rot, sc, body) { return '<g transform="translate(' + f(x) + " " + f(y) + ") rotate(" + f(rot || 0) + ") scale(" + (sc || 1) + ')">' + body + "</g>"; }
  function op(o, body) { return '<g opacity="' + o + '">' + body + "</g>"; }
  function u(id) { return "url(#mn-" + id + ")"; }
  var SH = "#0D2A22";
  /* Bóng đổ của một hình: vẽ lại chính nó, lệch xuống phải */
  function sh(d, dx, dy, o) { return P(d, SH, 'opacity="' + (o || 0.26) + '" transform="translate(' + (dx == null ? 4 : dx) + " " + (dy == null ? 7 : dy) + ')"'); }

  /* Đường cong kín đi qua các điểm */
  function smooth(p) {
    var n = p.length, d = "M" + f(p[0][0]) + " " + f(p[0][1]);
    for (var i = 0; i < n; i++) {
      var a = p[(i - 1 + n) % n], b = p[i], c = p[(i + 1) % n], e = p[(i + 2) % n];
      d += "C" + f(b[0] + (c[0] - a[0]) / 6) + " " + f(b[1] + (c[1] - a[1]) / 6) + " " + f(c[0] - (e[0] - b[0]) / 6) + " " + f(c[1] - (e[1] - b[1]) / 6) + " " + f(c[0]) + " " + f(c[1]);
    }
    return d + "Z";
  }
  function blob(rx, ry, n, jit) {
    var p = [];
    for (var i = 0; i < n; i++) { var a = (i / n) * Math.PI * 2, k = 1 + R(-jit, jit); p.push([Math.cos(a) * rx * k, Math.sin(a) * ry * k]); }
    return smooth(p);
  }
  /* Điểm ngẫu nhiên trong hình tròn */
  function spot(r) { var a = R(0, 6.283), q = Math.sqrt(rnd()) * r; return [Math.cos(a) * q, Math.sin(a) * q]; }

  /* ---- Gradient ---- */
  var defs = "";
  function stops(list) { return list.map(function (s) { return '<stop offset="' + s[0] + '" style="stop-color:' + s[1] + (s[2] == null ? "" : ";stop-opacity:" + s[2]) + '"/>'; }).join(""); }
  function rad(id, list, cx, cy, r) { defs += '<radialGradient id="mn-' + id + '" cx="' + (cx == null ? 0.38 : cx) + '" cy="' + (cy == null ? 0.32 : cy) + '" r="' + (r || 0.75) + '">' + stops(list) + "</radialGradient>"; }
  function lin(id, list, x2, y2) { defs += '<linearGradient id="mn-' + id + '" x1="0" y1="0" x2="' + (x2 == null ? 0 : x2) + '" y2="' + (y2 == null ? 1 : y2) + '">' + stops(list) + "</linearGradient>"; }

  rad("shadow", [[0, "#04140F", 0.5], [0.8, "#04140F", 0.42], [0.92, "#04140F", 0.16], [1, "#04140F", 0]], 0.5, 0.5, 0.5);
  /* Màu men lấy từ CSS để buổi tối có men trầm hơn, không phải lọc màu */
  lin("rim", [[0, "var(--glaze-hi)"], [0.45, "var(--glaze)"], [1, "var(--glaze-lo)"]], 0.8, 1);
  rad("well", [[0, "var(--well)"], [0.72, "var(--well)"], [0.9, "var(--pool)"], [0.97, "var(--glaze-lo)"], [1, "var(--glaze)"]], 0.5, 0.5, 0.5);
  rad("bowl", [[0, "var(--well)"], [0.55, "var(--glaze)"], [0.86, "var(--glaze-lo)"], [1, "var(--pool)"]], 0.56, 0.6, 0.62);
  lin("gloss", [[0, "#FFFFFF", 0.75], [1, "#FFFFFF", 0]], 1, 1);
  rad("prawn", [[0, "#FFB98A"], [0.45, "#F0743F"], [1, "#B93A18"]]);
  rad("ghe", [[0, "#F9A678"], [0.5, "#DF6640"], [1, "#8E3324"]], 0.4, 0.25, 0.85);
  rad("cua", [[0, "#F98B55"], [0.5, "#CE3F1C"], [1, "#7C1B0C"]], 0.4, 0.25, 0.85);
  rad("shell", [[0, "#B9AE9C"], [0.6, "#7F7565"], [1, "#4D463B"]]);
  rad("nacre", [[0, "#FFFFFF"], [0.6, "#E3E0DA"], [1, "#B7B2AE"]]);
  rad("oyster", [[0, "#FBF1DC"], [0.6, "#DCCAA6"], [1, "#A58E67"]]);
  rad("snail", [[0, "#FFF9EA"], [0.6, "#F0DDBB"], [1, "#BD9A6A"]]);
  rad("yolk", [[0, "#FFD982"], [0.6, "#EFAA35"], [1, "#C27A17"]]);
  rad("clam", [[0, "#F7EEDB"], [0.55, "#D9C4A0"], [1, "#94795A"]], 0.4, 0.2, 0.9);
  rad("flesh", [[0, "#FFD7A0"], [0.6, "#F1A052"], [1, "#C46A28"]]);
  rad("squid", [[0, "#FFE6D2"], [0.5, "#F0B08C"], [1, "#B9593A"]], 0.4, 0.3, 0.8);
  lin("salmon", [[0, "#FFA97C"], [0.5, "#FA7E4C"], [1, "#E55F30"]], 0.6, 1);
  lin("tuna", [[0, "#D54A55"], [0.6, "#B12539"], [1, "#8C1930"]], 0.6, 1);
  lin("ribs", [[0, "#C3602A"], [0.35, "#8E3513"], [1, "#481507"]], 0.15, 1);
  lin("bone", [[0, "#FFF6E2"], [1, "#CDB68D"]]);
  lin("beef", [[0, "#C6584C"], [0.5, "#A3372F"], [1, "#7A231F"]], 0.2, 1);
  lin("crackling", [[0, "#F7C46C"], [1, "#B96A1E"]]);
  rad("wing", [[0, "#F6BE6B"], [0.45, "#D07A24"], [1, "#7D3A0D"]], 0.35, 0.28, 0.85);
  rad("chick", [[0, "#F8D79C"], [0.55, "#DB9C4B"], [1, "#935218"]]);
  rad("onion", [[0, "#F4E6EE"], [0.7, "#C68CAF"], [1, "#8D4C79"]]);
  lin("leaf", [[0, "#8CC057"], [0.5, "#4E8F34"], [1, "#2B6123"]], 0.6, 1);
  lin("cabbage", [[0, "#F3F7D8"], [0.5, "#CFE09A"], [1, "#8DB257"]], 0.3, 1);
  rad("carrot", [[0, "#FFB65C"], [0.6, "#F28A25"], [1, "#C9600F"]]);
  rad("broc", [[0, "#8DBA54"], [0.6, "#4B8633"], [1, "#285A20"]]);
  rad("chayote", [[0, "#ECF4C6"], [1, "#A9C673"]]);
  lin("enoki", [[0, "#FFFDF2"], [1, "#E1CFA2"]]);
  rad("rice", [[0, "#FFF0C2"], [0.6, "#EFCB7A"], [1, "#BF8D38"]]);
  rad("noodle", [[0, "#F8D98B"], [0.7, "#D99F3E"], [1, "#9B641C"]], 0.42, 0.38, 0.65);
  rad("dumpling", [[0, "#FFFFFF"], [0.45, "#FBEDE2"], [1, "#D7BEAC"]], 0.4, 0.25, 0.85);
  rad("bao", [[0, "#FFFFFF"], [0.6, "#F8F0E0"], [1, "#CFBF9F"]]);
  rad("flan", [[0, "#FFE7A0"], [0.6, "#F7C95C"], [1, "#D79A2C"]]);
  rad("caramel", [[0, "#C9731D"], [0.6, "#8E420E"], [1, "#542206"]], 0.35, 0.3, 0.85);
  lin("melon", [[0, "#F9606A"], [0.75, "#E63A4C"], [1, "#F48B87"]]);
  rad("ice", [[0, "#FFFFFF"], [0.6, "#FBF6EA"], [1, "#D6C8AB"]], 0.36, 0.28, 0.8);
  rad("coco", [[0, "#8A5F3B"], [0.8, "#6B4326"], [1, "#3E2413"]], 0.4, 0.35, 0.7);
  rad("broth", [[0, "#F6DF9D"], [0.7, "#E2B95B"], [1, "#B98B33"]], 0.42, 0.38, 0.62);
  rad("congee", [[0, "#FFFBEF"], [0.7, "#F5E8CB"], [1, "#D5BD8D"]], 0.42, 0.38, 0.62);
  rad("cheese", [[0, "#FFE9A6"], [0.5, "#F6BE4B"], [1, "#C97F1D"]]);
  lin("cane", [[0, "#F0EBB4"], [0.5, "#CBCB73"], [1, "#8D9441"]]);
  rad("paste", [[0, "#FFD8B0"], [0.5, "#EE9F67"], [1, "#B25B2B"]]);

  /* ---- Đồ thơm rắc trên món ---- */
  function scallion(n, r, cx, cy) { return times(n, function () { var p = spot(r), k = R(3.2, 5.6); return O(p[0] + (cx || 0), p[1] + (cy || 0), k, k * 0.86, "#CFE59A", R(0, 90), 'stroke="' + (rnd() > 0.5 ? "#5C9A36" : "#3F7D2B") + '" stroke-width="' + f(k * 0.55) + '"'); }); }
  function chili(x, y, k) { k = k || 6; return O(x + 1.5, y + 2.5, k + 1.5, k + 1, SH, 0, 'opacity=".22"') + O(x, y, k, k * 0.88, "#F6C284", 20, 'stroke="#C3281A" stroke-width="' + f(k * 0.6) + '"') + O(x - 1, y, 1.3, 0.9, "#FFF3D0") + O(x + 1.5, y + 1, 1.2, 0.9, "#FFF3D0"); }
  function specks(n, r, cols, k) { return times(n, function (i) { var p = spot(r); return O(p[0], p[1], R(0.8, k || 1.8), R(0.7, 1.4), cols[i % cols.length], R(0, 180)); }); }
  function shallot(n, r) { return times(n, function () { var p = spot(r); return L("M" + f(p[0] - 5) + " " + f(p[1]) + "q" + f(R(3, 6)) + " " + f(R(-6, 6)) + " 10 " + f(R(-2, 2)), rnd() > 0.4 ? "#C98225" : "#8F4D12", 2.6); }); }
  function herb(x, y, rot, k) {
    var d = "M0 16C-3 8-14 9-15 1C-20-5-12-9-9-7C-10-16-2-18 0-13C4-19 11-15 9-7C15-9 19-3 14 2C13 9 4 8 0 16Z";
    return at(x, y, rot, k || 1, sh(d, 2, 3, 0.22) + P(d, u("leaf")) + L("M0 14L0-8M0 4L-8-1M0 4L8-1", "#BCDD8C", 1, 'opacity=".7"'));
  }
  function lime(x, y, k) {
    return at(x, y, 0, k || 1, O(3, 6, 27, 26, SH, 0, 'opacity=".26"') + O(0, 0, 26, 25, "#5E9335") + O(0, 0, 23.5, 22.5, "#EEF3C9") + O(0, 0, 20.5, 19.5, "#BFD767") + times(8, function (i) { var a = i * 0.785; return L("M0 0L" + f(Math.cos(a) * 20) + " " + f(Math.sin(a) * 19), "#F0F5CF", 2); }) + O(-7, -8, 7, 3, "#FFFFFF", -35, 'opacity=".5"'));
  }
  function char(n, w, h, len) { return times(n, function (i) { var x = -w + ((i + 0.5) * 2 * w) / n; return L("M" + f(x - len * 0.3) + " " + f(-h) + "L" + f(x + len * 0.3) + " " + f(h), "#3A1206", 5, 'opacity=".42"'); }); }

  /* ---- Từng món. Tâm (0, 0) ---- */
  var F = {};

  function onePrawn() {
    var s = "", d = "", a0 = -2.5, a1 = 1.05, n = 7, RAD = 50;
    s += L("M-62-52C-100-60-104-8-84 40M-60-56C-74-92-20-104 24-92", "#C6522A", 2) ;
    var ta = a1 + 0.36, tail = [-34, 34, 0].map(function (r) { return at(0, 0, r, 1, O(0, 14, 7, 17, u("prawn"), 0, 'stroke="#8E2A10" stroke-width="1"')); }).join("");
    s += at(Math.cos(ta) * RAD, Math.sin(ta) * RAD, (ta * 180) / Math.PI, 1, tail);
    for (var i = n - 1; i >= 0; i--) {
      var t = i / (n - 1), a = a0 + (a1 - a0) * t, w = 21 - 11 * t, l = 20 - 6 * t, deg = (a * 180) / Math.PI;
      d += O(Math.cos(a) * RAD + 5, Math.sin(a) * RAD + 8, w, l, SH, deg);
      s += at(Math.cos(a) * RAD, Math.sin(a) * RAD, deg, 1,
        L("M" + f(-w + 2) + " 2q-8 3-13 " + f(R(4, 9)), "#D9683B", 3) +
        O(0, 0, w, l, u("prawn"), 0, 'stroke="#99300F" stroke-width=".8"') +
        L("M" + f(-w * 0.8) + " " + f(-l * 0.45) + "Q0 " + f(-l * 0.95) + " " + f(w * 0.8) + " " + f(-l * 0.45), "#FFE3C6", 2.4, 'opacity=".85"') +
        O(w * 0.3, 1, w * 0.18, l * 0.42, "#FFFFFF", 0, 'opacity=".4"') + (i % 2 ? L("M" + f(-w * 0.5) + " " + f(l * 0.4) + "L" + f(w * 0.6) + " " + f(l * 0.3), "#5A1A08", 3, 'opacity=".5"') : ""));
    }
    var h = a0 - 0.5, head = "M-18 14C-22-8-12-30 1-47C8-30 21-12 18 14C8 21-8 21-18 14Z";
    s += at(Math.cos(h) * RAD, Math.sin(h) * RAD, (h * 180) / Math.PI, 1, sh(head, 4, 6) + P(head, u("prawn"), 'stroke="#99300F" stroke-width=".8"') + L("M-12 8C-10-8-4-22 1-36", "#FFD9B5", 2, 'opacity=".7"') + O(-9, -16, 3.6, 3.6, "#1A0F0C") + O(-10, -17, 1.1, 1.1, "#FFFFFF"));
    return op(0.24, d) + s;
  }
  F.prawn = function () {
    rs(11); var p = onePrawn();
    return at(-34, -46, -20, 0.92, p) + at(58, -8, 112, 0.92, p) + at(-22, 58, 232, 0.92, p) + lime(8, 2, 0.86) + specks(46, 108, ["#C3281A", "#F7EBD3", "#7A2410"], 2.2) + herb(88, 74, 30, 0.8);
  };

  function crab(o) {
    var legs = "", claws = "", s = "";
    [-1, 1].forEach(function (q) {
      for (var i = 3; i >= 0; i--) {
        var sx = q * 50, sy = -10 + i * 13, kx = q * (100 - i * 5), ky = -40 + i * 31, tx = q * (128 - i * 13), ty = -4 + i * 33;
        legs += L("M" + (sx + 4) + " " + (sy + 8) + "L" + (kx + 4) + " " + (ky + 8) + "L" + (tx + 4) + " " + (ty + 8), SH, 10, 'opacity=".22"') +
          L("M" + sx + " " + sy + "L" + kx + " " + ky, o.dark, 14) + L("M" + sx + " " + (sy - 2) + "L" + kx + " " + (ky - 2), o.mid, 8) +
          L("M" + kx + " " + ky + "L" + tx + " " + ty, o.dark, 8) + L("M" + kx + " " + (ky - 1) + "L" + tx + " " + (ty - 1), o.mid, 3.5);
      }
      var pin = "M-15 26C-28 2-23-30 3-50C6-34 3-22 1-10C8-24 16-34 27-37C32-10 25 14 12 27Z";
      claws += L("M" + q * 44 + " -30L" + q * 80 + " -58", o.dark, 22) + L("M" + q * 44 + " -33L" + q * 80 + " -61", o.mid, 13) +
        '<g transform="translate(' + q * 78 + " -92) scale(" + q * o.claw + " " + o.claw + ') rotate(-26)">' + sh(pin, 5, 8) + P(pin, u(o.fill), 'stroke="' + o.dark + '" stroke-width="1.2"') + L("M-12 14C-18-6-12-26-2-38", "#FFFFFF", 4, 'opacity=".35"') + P("M3-50C4-42 3-34 2-28L-8-36Z", o.tip) + P("M27-37C28-30 28-24 27-20L16-28Z", o.tip) + "</g>";
    });
    s = legs + claws + sh(o.body, 5, 10, 0.3) + P(o.body, u(o.fill), 'stroke="' + o.dark + '" stroke-width="1.4"');
    s += L("M-22-10C-13 2-13 12-20 26M22-10C13 2 13 12 20 26M-15 10C-5 15 5 15 15 10", o.dark, 2.4, 'opacity=".55"') + P("M-46-22C-26-36 6-38 26-33C4-30-26-24-44-8Z", "#FFFFFF", 'opacity=".32"') + o.marks +
      times(2, function (i) { var x = i ? 13 : -13; return O(x, -46, 4.2, 5, "#1B0E0A") + O(x - 1, -48, 1.3, 1.3, "#FFFFFF"); });
    return s;
  }
  F.crab_blue = function () {
    rs(21);
    var grass = times(4, function (i) { return at(-20 + i * 14, 40 + i * 9, -32 + i * 7, 1, O(4, 7, 104, 6, SH, 0, 'opacity=".2"') + '<rect x="-104" y="-6" width="208" height="12" rx="6" fill="' + (i % 2 ? "#DDE4A8" : "#C6D58A") + '"/>' + L("M-96-1L96-2", "#90A850", 1.4)); });
    var marks = times(20, function () { var p = spot(40); return O(p[0] * 1.35, p[1] * 0.8 + 4, R(1.6, 4), R(1.4, 3), "#FFF0DC", R(0, 90), 'opacity=".75"'); });
    return grass + at(0, 6, -8, 0.86, crab({ fill: "ghe", dark: "#5C4A78", mid: "#9C8FC0", tip: "#47406B", claw: 0.92, marks: marks,
      body: "M-34-39L-26-46L-17-40L-9-47L0-41L9-47L17-40L26-46L34-39C50-35 62-25 70-13L104-8C80 4 67 26 44 38C24 46-24 46-44 38C-67 26-80 4-104-8L-70-13C-62-25-50-35-34-39Z" })) + herb(-86, 82, -20, 0.9) + chili(84, 88) + chili(68, 98, 5);
  };
  F.crab_red = function () {
    rs(31);
    var marks = specks(26, 48, ["#FFC08E", "#7C1B0C"], 2.4);
    return at(0, 10, 7, 0.88, crab({ fill: "cua", dark: "#7A1D0D", mid: "#DF5A2C", tip: "#23110D", claw: 1.16, marks: marks,
      body: "M-30-44L-21-50L-11-44L0-51L11-44L21-50L30-44C58-40 78-16 73 8C69 30 46 47 24 50L-24 50C-46 47-69 30-73 8C-78-16-58-40-30-44Z" })) + lime(-88, 78, 0.92) + herb(86, 84, 25, 1) + specks(18, 116, ["#2B1A12", "#F7EBD3"], 1.8);
  };

  function halfShell(inner) {
    var o = blob(43, 33, 11, 0.09), i = blob(34, 25, 9, 0.05);
    return sh(o, 5, 9, 0.32) + P(o, u("shell")) + at(0, 0, 0, 0.93, P(o, "#968B79", 'stroke="#544C40" stroke-width="1.4"')) + at(0, 0, 0, 0.86, P(o, "none", 'stroke="#D3C8B4" stroke-width="1.6"')) + P(i, u("nacre")) + inner;
  }
  F.oyster = function () {
    rs(41);
    return times(5, function (i) {
      var a = -1.5 + i * 1.2566;
      return at(Math.cos(a) * 72, Math.sin(a) * 72, (a * 180) / Math.PI, 0.98, halfShell(
        sh(blob(23, 16, 8, 0.1), 2, 3, 0.2) + P(blob(24, 17, 9, 0.12), u("oyster")) + L("M-17 6C-8 14 9 13 18 3", "#7A694B", 2.4, 'opacity=".55"') + O(-7, -6, 8, 3, "#FFFFFF", -20, 'opacity=".8"') + op(0.75, O(4, 2, 18, 11, "#E3C75B", 0, 'opacity=".4"')) + scallion(9, 17) + shallot(4, 13)));
    }) + O(3, 5, 25, 25, SH, 0, 'opacity=".25"') + O(0, 0, 24, 24, "#F1EBDC") + O(0, 0, 20, 20, "#2F3B22") + specks(18, 16, ["#F7EBD3", "#141A10", "#A5B87A"], 1.8);
  };

  F.snail = function () {
    rs(51);
    var pool = blob(108, 100, 14, 0.06), s = sh(pool, 2, 4, 0.18) + P(pool, u("yolk")) + op(0.5, P(blob(84, 70, 12, 0.12), "#FFE39A"));
    var spots = [[0, -4], [-58, -44], [44, -62], [72, 10], [40, 66], [-32, 66], [-76, 22]];
    return s + spots.map(function (p, i) {
      var g = O(6, 9, 40, 24, SH, 0, 'opacity=".3"') + O(16, 0, 27, 24, u("snail"), 0, 'stroke="#92703F" stroke-width="1"');
      [[-4, 21, 19], [-19, 15, 14], [-31, 10, 9], [-40, 5.5, 5]].forEach(function (w) { g += O(w[0], 0, w[1] * 0.8, w[2], u("snail"), 0, 'stroke="#92703F" stroke-width="1"'); });
      g += [[22, -13, 6], [8, -14, 5], [31, -3, 5], [12, -2, 5], [-5, -9, 4], [-6, 5, 4], [-20, -4, 3.4], [-19, 6, 3], [-31, 0, 2.4], [24, 12, 5], [6, 13, 4.5]].map(function (q) { return '<rect x="' + f(q[0] - q[2]) + '" y="' + f(q[1] - q[2] * 0.6) + '" width="' + q[2] * 2 + '" height="' + f(q[2] * 1.2) + '" rx="2" fill="#A3622B" opacity=".72"/>'; }).join("");
      g += O(29, 8, 11, 15, "#5B3315", -20) + O(28, 9, 8, 11, "#D7A05E", -20) + O(-2, -12, 13, 3, "#FFFFFF", -6, 'opacity=".65"') + O(8, 14, 20, 5, "#F2AE38", 4, 'opacity=".75"');
      return at(p[0], p[1], i * 57 + 20, 0.98, g);
    }).join("") + specks(38, 100, ["#FFE9A6", "#C27A17", "#FFF6D9"], 3) + scallion(8, 90);
  };

  var FAN = "M0 30C-32 28-46-4-28-24C-12-38 12-38 28-24C46-4 32 28 0 30Z";
  function fan(inside) {
    var g = sh(FAN, 3, 6, 0.24) + P(FAN, inside ? u("nacre") : u("clam"), 'stroke="#80664A" stroke-width="1.2"');
    if (!inside) [0.82, 0.64, 0.46, 0.28].forEach(function (k, i) { g += '<path d="' + FAN + '" fill="none" stroke="' + (i % 2 ? "#8D7050" : "#B0906A") + '" stroke-width="' + f(1.6 / k) + '" transform="translate(0 ' + f(30 * (1 - k)) + ") scale(" + k + ')"/>'; });
    return g;
  }
  function openClam() { return at(0, -30, 0, 0.92, fan(false)) + at(0, 24, 180, 0.92, fan(true) + P("M-19 2C-23-14-6-25 6-21C22-16 21 6 6 11C-4 15-16 12-19 2Z", u("flesh")) + L("M-10 4C-4 8 8 5 12-4", "#B45E22", 2, 'opacity=".6"') + O(-2, -11, 9, 3.4, "#FFFFFF", -14, 'opacity=".6"')); }
  F.clam = function () {
    rs(61); var c = openClam();
    var s = O(0, 0, 124, 124, u("broth")) + op(0.4, O(-30, -52, 50, 16, "#FFFFFF", -28));
    [[-52, -46, -30], [36, -58, 24], [74, 12, 96], [26, 66, 160], [-44, 58, 215], [-78, 6, 280], [2, 0, 60]].forEach(function (p) { s += at(p[0], p[1], p[2], 0.74, c); });
    return s + at(-14, 34, 38, 1, O(0, 0, 34, 6, "#CBD78D") + L("M-30-1L30-1", "#8AA34B", 1.2)) + herb(52, -18, 10, 0.9) + herb(-24, -84, 70, 0.8) + chili(-20, 88) + chili(92, -44) + chili(8, 42, 5);
  };
  F.clam_cheese = function () {
    rs(71);
    return times(6, function (i) {
      var a = i * 1.0472 + 0.3, c = blob(27, 23, 11, 0.12);
      return at(Math.cos(a) * 74, Math.sin(a) * 74, (a * 180) / Math.PI + 90, 1, fan(true) + at(0, -3, 0, 1, sh(c, 1, 3, 0.2) + P(c, u("cheese")) + times(5, function () { var p = spot(17); return O(p[0], p[1], R(2.5, 6), R(2, 4), "#9C5312", R(0, 90), 'opacity=".55"'); }) + O(-8, -9, 9, 3.4, "#FFFFFF", -24, 'opacity=".7"')) + specks(7, 20, ["#4E8F34"], 2.4));
    }) + herb(0, 0, 0, 1.5) + chili(-14, 18, 5);
  };

  F.squid = function () {
    rs(81);
    function one() {
      var body = "M-78 0C-60-30-6-35 48-27C56-12 56 12 48 27C-6 35-60 30-78 0Z", fin = "M-84 0C-74-20-60-46-34-50C-40-28-40 28-34 50C-60 46-74 20-84 0Z", g = "";
      for (var i = 0; i < 8; i++) { var a = -0.95 + i * 0.27, r1 = R(44, 62), x = 56 + Math.cos(a) * r1, y = Math.sin(a) * r1; g += L("M52 " + f(a * 15) + "Q" + f(58 + r1 * 0.5) + " " + f(y * 0.5 - 9) + " " + f(x) + " " + f(y) + "q" + f(R(2, 9)) + " " + f(R(4, 11)) + " " + f(R(-9, -2)) + " " + f(R(3, 9)), i % 2 ? "#BF5E3B" : "#DE8A62", 7.5 - i * 0.2); }
      g += sh(fin, 4, 8) + P(fin, u("squid"), 'stroke="#A24B2C" stroke-width="1"') + sh(body, 4, 9, 0.3) + P(body, u("squid"), 'stroke="#A24B2C" stroke-width="1"');
      for (var k = 0; k < 9; k++) { var bx = -50 + k * 11.5, h = 25 - Math.max(0, (-bx - 20) * 0.3); g += L("M" + f(bx - 7) + " " + f(-h) + "Q" + f(bx + 3) + " 0 " + f(bx + 9) + " " + f(h), "#8F3A1C", 2, 'opacity=".75"') + L("M" + f(bx + 9) + " " + f(-h) + "Q" + f(bx + 3) + " 0 " + f(bx - 7) + " " + f(h), "#FFF1E2", 1.6, 'opacity=".85"'); }
      return g + char(4, 40, 21, 14) + O(52, 0, 11, 17, "#D9825A") + O(53, -11, 3.2, 3.2, "#20120E") + O(-14, -20, 38, 4, "#FFFFFF", -2, 'opacity=".45"');
    }
    var pool = blob(104, 82, 12, 0.08);
    return op(0.55, P(pool, "#C8562A")) + at(-6, -38, -14, 0.96, one()) + at(4, 42, 166, 0.96, one()) + specks(40, 104, ["#C3281A", "#F0A046", "#6E1D0C"], 2.4) + lime(94, -66, 0.8) + herb(-94, 58, -30, 0.9);
  };

  function slice(fill, streaks) {
    var d = "M-76-14C-70-32-40-38 4-36C46-34 74-30 80-14C82 4 70 26 40 32C2 38-50 36-68 22C-78 14-80-2-76-14Z";
    return sh(d, 4, 10, 0.3) + P(d, fill) + streaks + P("M-70-15C-60-31-30-34 4-33C40-31 64-28 74-17C40-24-30-26-70-15Z", "#FFFFFF", 'opacity=".38"') + P("M-68 22C-50 36 2 38 40 32C62 28 74 16 79 2C70 20 40 26 4 28C-30 29-56 27-68 22Z", "#9C2F12", 'opacity=".22"');
  }
  F.salmon = function () {
    rs(91);
    var radish = times(44, function () { var p = spot(70); return L("M" + f(p[0] - 28) + " " + f(p[1] - 34) + "q" + f(R(10, 40)) + " " + f(R(-24, 24)) + " " + f(R(40, 62)) + " " + f(R(-12, 14)), rnd() > 0.5 ? "#FFFFFF" : "#E4EADC", 2.2); });
    var st = times(7, function (i) { var x = -56 + i * 18; return L("M" + x + " -32C" + (x + 18) + " -16 " + (x + 18) + " 10 " + (x + 4) + " 31", "#FFE4D2", i % 2 ? 2.6 : 4, 'opacity=".85"'); });
    var shiso = "M0 44C-12 34-34 30-38 10C-46-6-30-26-20-32C-14-42-4-48 0-56C4-48 14-42 20-32C30-26 46-6 38 10C34 30 12 34 0 44Z";
    return radish + at(66, -48, 40, 1.1, sh(shiso, 4, 6) + P(shiso, u("leaf")) + L("M0 40L0-46M0 20L-24 4M0 20L24 4M0-2L-20-18M0-2L20-18", "#B8DA86", 1.6, 'opacity=".7"')) +
      at(-10, -46, -13, 1.04, slice(u("salmon"), st)) + at(0, 2, -9, 1.08, slice(u("salmon"), st)) + at(12, 52, -5, 1.06, slice(u("salmon"), st)) +
      at(-84, 66, 0, 1, sh(blob(17, 15, 8, 0.1), 3, 5) + P(blob(17, 15, 8, 0.1), "#A7C46A") + O(-5, -5, 6, 3, "#E2F0B8", -30)) + lime(96, 78, 0.68);
  };
  F.tuna = function () {
    rs(101);
    var d = "M-46-34C-20-42 24-42 46-32C54-14 54 16 45 33C20 42-22 42-46 33C-54 14-54-16-46-34Z";
    var s = times(5, function (i) {
      var st = times(4, function (k) { return L("M" + (-28 + k * 17) + " -27C" + (-22 + k * 17) + " -8 " + (-24 + k * 17) + " 10 " + (-30 + k * 17) + " 26", "#EE8A8B", 1.8, 'opacity=".6"'); });
      var ses = times(26, function (k) { var a = (k / 26) * 6.283; return O(Math.cos(a) * R(43, 48), Math.sin(a) * R(32, 37), 3, 1.7, k % 3 ? "#F6E7C2" : "#2E2118", R(0, 180)); });
      return at(-72 + i * 36, 34 - i * 17 + (i % 2) * 6, 58, 1.02, sh(d, 6, 8, 0.32) + P(d, "#8D6A55") + at(0, 0, 0, 0.88, P(d, "#C99480")) + at(0, 0, 0, 0.8, P(d, u("tuna"))) + st + O(-12, -20, 22, 4, "#FFFFFF", -6, 'opacity=".4"') + ses);
    });
    return op(0.6, P(blob(110, 78, 12, 0.08), "#4A2413", 'opacity=".5"')) + s + scallion(10, 60, 54, 62) + herb(-72, -66, -10, 1.1) + lime(-82, 86, 0.7);
  };

  F.ribs = function () {
    rs(111);
    var pool = blob(114, 84, 13, 0.07), s = op(0.7, P(pool, "#7B2D0C"));
    for (var i = 0; i < 4; i++) {
      var m = "M-74-19C-50-28 40-28 66-20C76-8 76 12 66 20C36 28-46 28-74 20C-82 8-82-8-74-19Z";
      s += at(-4 + (i % 2) * 8, -66 + i * 43, -9 + i * 3, 1, O(86, 8, 28, 9, SH, 0, 'opacity=".28"') + '<rect x="48" y="-10" width="62" height="19" rx="9" fill="' + u("bone") + '" stroke="#A58A5C" stroke-width="1"/>' + O(104, -4, 7, 7, "#FFF3DA") + O(103, 4, 6, 6, "#EAD8B3") + sh(m, 5, 10, 0.34) + P(m, u("ribs"), 'stroke="#3A1105" stroke-width="1"') +
        L("M-62 8C-30 14 20 15 60 9", "#2E0D04", 5, 'opacity=".4"') + char(5, 58, 18, 12) + L("M-62-12C-40-19 8-20 44-15", "#FFD49A", 4.5, 'opacity=".8"') + O(-28, -2, 24, 4, "#F0914B", -3, 'opacity=".55"') + specks(12, 1, ["#F8E8BF"]) + times(9, function () { return O(R(-60, 56), R(-15, 15), 3.1, 1.8, "#F8E8BF", R(0, 180)); }));
    }
    return s + scallion(9, 84) + chili(-92, 74);
  };
  F.beef = function () {
    rs(121); var s = "";
    for (var i = 0; i < 6; i++) {
      var pts = [], bot = [], w = 23, x;
      for (var k = 0; k <= 8; k++) { x = -96 + k * 24; var y = Math.sin(k * 1.35 + i) * 7; pts.push([x, y - w * R(0.86, 1.08)]); bot.unshift([x, y + w * R(0.86, 1.08)]); }
      var d = smooth(pts.concat(bot)), g = sh(d, 3, 9, 0.32) + P(d, u("beef"));
      [-12, 2, 13].forEach(function (o, j) { var q = "M-90 " + f(o + Math.sin(i) * 7); for (var m = 1; m <= 8; m++) q += "Q" + (-102 + m * 24) + " " + f(o + Math.sin(m * 1.35 - 0.7 + i) * 9 + R(-2, 2)) + " " + (-90 + m * 22.5) + " " + f(o + Math.sin(m * 1.3 + i) * 7); g += L(q, j === 1 ? "#F8E4D2" : "#EFC6B1", j === 1 ? 6 : 3.4, 'opacity=".9"'); });
      g += char(5, 76, 17, 16) + O(-20, -16, 36, 3, "#FFFFFF", -2, 'opacity=".35"');
      s += at((i % 2) * 10 - 5, -76 + i * 30, -20 + i * 5, 1 - Math.abs(i - 2.5) * 0.05, g);
    }
    return s + scallion(10, 76) + specks(30, 96, ["#F8E8BF", "#2B1A12"], 2.2) + herb(86, -68, 24, 1);
  };
  F.pork = function () {
    rs(131);
    var spots = [[-50, -58, -14], [20, -66, 8], [76, -26, 24], [-82, 0, -26], [-10, -2, 4], [54, 38, -10], [-46, 58, 14], [14, 76, -4]];
    return spots.map(function (p) {
      var g = '<rect x="-30" y="-24" width="68" height="60" rx="7" fill="' + SH + '" opacity=".3"/><rect x="-34" y="-31" width="68" height="60" rx="7" fill="#F7E6D2"/><rect x="-34" y="0" width="68" height="13" fill="#C98567"/><rect x="-34" y="-9" width="68" height="6" fill="#DDA184"/><path d="M-34 17H34V22A7 7 0 0 1 27 29H-27A7 7 0 0 1-34 22Z" fill="#B96F52"/>';
      g += L("M-32 3C-12 6 10 1 32 5M-32 23C-10 20 12 25 32 21", "#E8BBA0", 1.6) + '<rect x="-36" y="-34" width="72" height="22" rx="8" fill="' + u("crackling") + '"/>' + times(15, function () { return O(R(-30, 30), R(-30, -17), R(2, 4.6), R(1.6, 3.4), rnd() > 0.45 ? "#FFE2A3" : "#93480F", 0, 'opacity=".8"'); }) + L("M-28-30L20-31", "#FFF3CE", 2.4, 'opacity=".8"');
      return at(p[0], p[1], p[2], 0.93, g);
    }).join("") + scallion(8, 98) + herb(-88, -70, -14, 0.9) + chili(92, 70) + chili(80, 82, 5);
  };
  F.chicken = function () {
    rs(141);
    var w = "M-66 24C-80 6-70-20-46-26C-22-32-6-18 6-12C22-22 48-30 66-16C80-4 76 14 60 14C44 14 34 14 24 22C10 36-14 40-34 38C-48 37-58 34-66 24Z";
    function wing() { return O(66, 4, 24, 8, SH, 8, 'opacity=".25"') + sh(w, 5, 10, 0.34) + P(w, u("wing"), 'stroke="#632A08" stroke-width="1"') + L("M5-10C2 4 6 16 14 24", "#6F2F0A", 3, 'opacity=".55"') + times(14, function () { return O(R(-60, 0), R(-16, 28), R(2, 6), R(1.6, 4), rnd() > 0.5 ? "#F8CC7E" : "#7F390C", R(0, 90), 'opacity=".5"'); }) + O(-40, -13, 20, 5, "#FFFFFF", -14, 'opacity=".6"') + O(44, -13, 14, 3.6, "#FFFFFF", -10, 'opacity=".5"') + O(68, -3, 7, 6, "#FBEBCB"); }
    return op(0.5, P(blob(104, 96, 12, 0.08), "#A55A17")) + at(-26, -64, -16, 1, wing()) + at(48, -6, 74, 0.98, wing()) + at(-46, 14, 210, 0.98, wing()) + at(16, 68, 10, 1, wing()) + shallot(18, 92) + scallion(9, 88) + chili(-92, -30) + chili(84, 76);
  };
  F.skewer = function () {
    rs(151); var s = "";
    for (var i = 0; i < 3; i++) {
      var g = L("M-138 6L132 6", SH, 5, 'opacity=".25"') + L("M-142 0L130 0", "#C79A5B", 5) + L("M-142-1L130-1", "#EBCB91", 1.6);
      for (var k = 0; k < 7; k++) {
        var x = -78 + k * 27;
        if (k % 3 === 1) { g += O(x + 3, 8, 11, 23, SH, 0, 'opacity=".25"') + O(x, 0, 11, 23, u("onion"), R(-6, 6), 'stroke="#7B3E68" stroke-width="1"') + L("M" + f(x - 3) + " -16Q" + f(x + 4) + " 0 " + f(x - 3) + " 16", "#FFFFFF", 1.8, 'opacity=".6"'); }
        else { var c = blob(18, 22, 8, 0.09); g += at(x, 0, R(-9, 9), 1, sh(c, 4, 9, 0.3) + P(c, u("chick"), 'stroke="#7C4312" stroke-width="1"') + L("M-12-8L10-14M-13 4L13-3M-9 15L12 8", "#4B1F07", 3.6, 'opacity=".55"') + O(-5, -13, 8, 3, "#FFFFFF", -14, 'opacity=".55"')); }
      }
      s += at(0, -58 + i * 58, -24, 0.95, g);
    }
    return s + specks(30, 100, ["#F8E8BF", "#4E8F34"], 2.4) + lime(-78, 84, 0.72) + herb(84, -80, 20, 0.9);
  };
  F.cane = function () {
    rs(161); var s = P(smooth([[-118, 20], [-70, -64], [10, -100], [92, -72], [118, 0], [70, 70], [-10, 100], [-84, 76]]), u("leaf"), 'opacity=".85"') + L("M-108 40C-40 0 40-20 110-24M-60 40L-52-52M0 16L6-80M50-6L58-70M-30 34L-22 84M30 10L36 72", "#CFE59A", 1.6, 'opacity=".6"');
    for (var i = 0; i < 4; i++) {
      var c = blob(56, 22, 12, 0.06);
      s += at(0, -66 + i * 45, -16 + i * 2, 0.98, '<rect x="-108" y="-2" width="220" height="17" rx="5" fill="' + SH + '" opacity=".26"/><rect x="-112" y="-9" width="220" height="17" rx="5" fill="' + u("cane") + '"/>' + L("M-104-3L100-3M-104 3L100 3", "#9CA050", 1) + O(107, 0, 3.6, 8, "#F7F3CC") + O(-111, 0, 3.6, 8, "#F7F3CC") + sh(c, 4, 10, 0.3) + P(c, u("paste"), 'stroke="#99481D" stroke-width="1"') + times(12, function () { return O(R(-44, 44), R(-13, 15), R(3, 8), R(2, 4), rnd() > 0.4 ? "#A34D1C" : "#FFE2C0", R(-20, 20), 'opacity=".55"'); }) + O(-14, -12, 26, 4, "#FFFFFF", -3, 'opacity=".6"'));
    }
    return s + chili(-84, 74) + scallion(6, 60);
  };

  F.greens = function () {
    rs(171); var cols = ["#2F6B27", "#48882F", "#6CA83F", "#3B7A2B", "#8ABF52"], base = blob(106, 92, 13, 0.08);
    var s = sh(base, 4, 9, 0.28) + P(base, "#255420");
    s += times(64, function (i) {
      var a = R(0, 6.283), p = spot(60), len = R(54, 96), dx = Math.cos(a) * len, dy = Math.sin(a) * len * 0.8, c = cols[i % 5], w = R(4.5, 8);
      var d = "M" + f(p[0] - dx / 2) + " " + f(p[1] - dy / 2) + "Q" + f(p[0] + R(-34, 34)) + " " + f(p[1] + R(-34, 34)) + " " + f(p[0] + dx / 2) + " " + f(p[1] + dy / 2);
      var leaf = i % 3 === 0 ? at(p[0] + dx / 2, p[1] + dy / 2, (Math.atan2(dy, dx) * 180) / Math.PI, R(0.8, 1.15).toFixed(2), P("M-6 0C4-15 22-13 38 0C22 11 4 13-6 0Z", c, 'stroke="#214E1B" stroke-width=".8"') + L("M-4 0L30 0", "#C3E08F", 1.2, 'opacity=".75"')) : "";
      return L(d, "#1D451A", f(w + 2.4)) + L(d, c, f(w)) + L(d, "#D5EBA2", 1.2, 'opacity=".55"') + leaf;
    });
    return s + times(15, function () { var p = spot(84), c = blob(R(5, 8), R(3.5, 5.5), 6, 0.15); return at(p[0], p[1], R(0, 180), 1, sh(c, 2, 3) + P(c, rnd() > 0.35 ? "#FFF1C4" : "#E5B457", 'stroke="#BE8A33" stroke-width=".7"')); }) + chili(40, -34, 5) + chili(-52, 28, 5);
  };
  F.cabbage = function () {
    rs(181);
    var s = "", leaf = "M-10 92C-46 70-66 20-54-24C-60-46-40-62-24-70C-8-88 18-86 30-70C52-62 64-40 56-18C66 22 44 72 10 92Z";
    [[-50, 14, -58], [48, 18, 56], [-34, -34, -26], [36, -32, 26], [0, 8, 0], [-14, 44, -34], [18, 48, 30]].forEach(function (p, i) {
      s += at(p[0], p[1], p[2], i > 4 ? 0.62 : 0.86, sh(leaf, 4, 8, 0.28) + P(leaf, u("cabbage"), 'stroke="#6E9440" stroke-width="1.6"') + P("M-9 90C-12 40-8-10-2-58L4-58C10-10 12 40 10 90Z", "#FFFFF0") + L("M-6 40C-24 28-38 8-42-14M6 40C24 28 38 8 44-14M-4 6C-16-8-26-26-28-46M5 6C18-8 28-26 30-44", "#FBFDE6", 3, 'opacity=".9"') + L("M-48-18C-44-50-10-74 24-62", "#FFFFFF", 4, 'opacity=".45"'));
    });
    return s + chili(74, -76) + scallion(5, 40);
  };
  F.carrot = function () {
    rs(191);
    var s = "";
    [[-86, 30, 20], [-70, 62, -14], [-34, 84, 10], [84, 48, -40], [64, 76, -10], [88, 8, -70]].forEach(function (p) { s += at(p[0], p[1], p[2], 1, '<rect x="-27" y="-4" width="58" height="22" rx="8" fill="' + SH + '" opacity=".25"/><rect x="-30" y="-11" width="60" height="22" rx="8" fill="' + u("chayote") + '" stroke="#86A651" stroke-width="1"/>' + L("M-22-5L20-5", "#FFFFFF", 2.4, 'opacity=".7"')); });
    [[-46, -62], [18, -78], [70, -46]].forEach(function (p) {
      s += at(p[0], p[1], R(-20, 20), 1, O(5, 9, 40, 34, SH, 0, 'opacity=".28"') + P("M-9 10L-7 42C-2 47 6 47 10 42L10 10Z", "#A9C673") + times(20, function (i) { var q = spot(28); return O(q[0], q[1] - 4, R(8, 12), R(8, 11), i % 3 ? u("broc") : "#3E7629"); }) + specks(30, 30, ["#B9D97C", "#2A5A20"], 2));
    });
    [[-20, 10], [22, -6], [56, 24], [10, 46], [-54, -6], [-22, 52], [40, 62]].forEach(function (p, i) {
      s += at(p[0], p[1], i * 40, 1, O(4, 7, 26, 24, SH, 0, 'opacity=".28"') + O(0, 0, 25, 23, u("carrot"), 0, 'stroke="#B9560C" stroke-width="1.4"') + O(0, 0, 11, 10, "#FFC777", 0, 'stroke="#E98A2B" stroke-width="1.6"') + times(9, function (k) { var a = k * 0.7; return L("M" + f(Math.cos(a) * 13) + " " + f(Math.sin(a) * 12) + "L" + f(Math.cos(a) * 21) + " " + f(Math.sin(a) * 19), "#FFD396", 1.2, 'opacity=".75"'); }) + O(-8, -12, 9, 3.4, "#FFFFFF", -26, 'opacity=".5"'));
    });
    return s;
  };
  F.mushroom = function () {
    rs(201);
    var foil = smooth([[-120, -20], [-92, -74], [-20, -92], [60, -88], [116, -42], [112, 40], [60, 88], [-30, 92], [-98, 62]]), s = sh(foil, 4, 9, 0.28) + P(foil, "#BFC7C4") + L("M-110-14L-80 10L-96 40M-84-66L-40-60L-10-84M50-80L70-54L104-40M104 34L72 44L58 80M-24 84L-40 62L-88 56", "#F4F8F6", 3) + L("M-104-24L-76-2M-60-76L-34-70M84-60L96-20M80 60L40 74", "#8B9693", 2.4);
    function tuft(n) { return times(n, function (i) { var y = -34 + (i / n) * 68, x2 = R(58, 88), y2 = y * 1.45 + R(-7, 7), d = "M-86 " + f(y * 0.55) + "C-40 " + f(y * 0.7) + " 10 " + f(y + R(-8, 8)) + " " + f(x2) + " " + f(y2); return L(d, "#B99B63", 5.6) + L(d, i % 2 ? "#FFF8E3" : "#F2E3BC", 4.2) + O(x2 + 1, y2 + 2, 8, 8, "#9F7C42", 0, 'opacity=".4"') + O(x2, y2, 7.4, 7, "#FFF6DC", 0, 'stroke="#CDAA68" stroke-width="1"') + O(x2 - 2, y2 - 2, 2.6, 2, "#FFFFFF"); }); }
    return s + at(2, -20, -13, 1, tuft(19)) + at(0, 30, 172, 0.94, tuft(19)) + op(0.35, P(blob(84, 50, 11, 0.1), "#C88A3A")) + scallion(14, 74) + specks(20, 80, ["#2B1A12", "#C3281A"], 1.8);
  };
  F.rice = function () {
    rs(211); var m = blob(100, 96, 14, 0.05);
    return sh(m, 5, 10, 0.3) + P(m, u("rice")) + times(170, function (i) { var p = spot(94), dark = (p[0] + p[1]) / 190; return O(p[0], p[1], 6, 2.7, ["#FFF7DC", "#FBE3A4", "#F3CE7E"][i % 3], R(0, 180), 'stroke="#C2923F" stroke-width=".6" opacity="' + f(0.95 - Math.max(0, dark) * 0.3) + '"'); }) +
      times(13, function () { var p = spot(82), c = blob(R(8, 13), R(6, 9), 7, 0.18); return at(p[0], p[1], R(0, 180), 1, sh(c, 1, 3) + P(c, u("flan")) + O(-3, -3, 4, 1.8, "#FFFFFF", -20, 'opacity=".6"')); }) +
      times(16, function () { var p = spot(86); return at(p[0], p[1], R(0, 90), 1, '<rect x="-4" y="-4" width="8" height="8" rx="1.6" fill="#EE7F22" stroke="#B9560C" stroke-width=".7"/>'); }) + scallion(24, 86) + herb(4, -6, 10, 1.3);
  };
  F.noodles = function () {
    rs(221); var m = blob(108, 102, 14, 0.05), s = sh(m, 4, 9, 0.3) + P(m, u("noodle"));
    s += times(46, function (i) { var r = R(18, 98), a = R(0, 6.283), sw = R(1.2, 2.8), x1 = Math.cos(a) * r, y1 = Math.sin(a) * r, x2 = Math.cos(a + sw) * r, y2 = Math.sin(a + sw) * r, d = "M" + f(x1) + " " + f(y1) + "A" + f(r) + " " + f(r * R(0.86, 1)) + " " + f(R(0, 60)) + " 0 1 " + f(x2) + " " + f(y2); return L(d, "#9C671E", 7) + L(d, i % 3 ? "#F0C164" : "#FBE09A", 5) + L(d, "#FFF6D6", 1.2, 'opacity=".6"'); });
    return s + times(9, function () { var p = spot(78); return at(p[0], p[1], R(0, 360), R(0.8, 1.1).toFixed(2), sh("M-22 0C-10-16 14-15 28 0C14 12-10 14-22 0Z", 2, 4) + P("M-22 0C-10-16 14-15 28 0C14 12-10 14-22 0Z", u("leaf")) + L("M-18 0L22 0", "#EAF3C8", 2.2)); }) + times(11, function () { var p = spot(78), r = R(0, 180); return O(p[0], p[1], 15, 3.4, "#EE7F22", r, 'stroke="#B9560C" stroke-width=".8"'); }) + scallion(10, 84) + specks(22, 92, ["#FFF3CE", "#2B1A12"], 2);
  };
  F.dimsum = function () {
    rs(231);
    var d = "M-50 20C-58-6-34-34 0-35C34-34 58-6 50 20C40 34-40 34-50 20Z";
    function one() { return sh(d, 5, 10, 0.3) + P(d, u("dumpling"), 'stroke="#C4A68F" stroke-width="1"') + op(0.62, P("M-36 14C-34-6-10-16 8-12C28-8 36 4 34 16C16 24-20 24-36 14Z", "#F39A7E") + L("M-22 12C-12 2 2-2 14 0M-8 16C2 8 14 6 24 9", "#FBD7C8", 3)) + times(9, function (i) { var a = -2.75 + i * 0.29, x = Math.cos(a) * 46, y = 6 + Math.sin(a) * 40; return L("M" + f(x) + " " + f(y) + "L" + f(x * 0.62) + " " + f(y * 0.52), "#FFFFFF", 4.6, 'opacity=".9"') + L("M" + f(x + 3) + " " + f(y + 1) + "L" + f(x * 0.62 + 3) + " " + f(y * 0.52 + 1), "#C9A993", 1.5, 'opacity=".75"'); }) + O(-16, -14, 17, 4.4, "#FFFFFF", -16, 'opacity=".85"'); }
    var bed = P(blob(116, 100, 12, 0.06), "#4E8F34") + L("M-100-34L100-10M-104 0L106 24M-96 36L88 58M-80-62L84-46", "#8CC057", 2, 'opacity=".7"'); bed = op(0.9, bed);
    return bed + at(-52, -48, -8, 1, one()) + at(54, -42, 10, 1, one()) + at(0, 6, -2, 1.06, one()) + at(-54, 60, 8, 1, one()) + at(54, 62, -8, 1, one()) + herb(4, -76, 0, 0.7) + chili(2, 78, 5);
  };
  F.bun = function () {
    rs(241);
    function bao() { return O(6, 11, 52, 50, SH, 0, 'opacity=".3"') + O(0, 0, 51, 49, u("bao"), 0, 'stroke="#C9B58F" stroke-width="1"') + times(11, function (i) { var a = i * 0.571; return L("M" + f(Math.cos(a) * 7) + " " + f(Math.sin(a) * 7) + "Q" + f(Math.cos(a + 0.5) * 22) + " " + f(Math.sin(a + 0.5) * 22) + " " + f(Math.cos(a + 0.65) * 37) + " " + f(Math.sin(a + 0.65) * 35), "#D3C09A", 2.4, 'opacity=".85"'); }) + O(0, 0, 6, 5, "#C7AF82") + O(-20, -23, 14, 6, "#FFFFFF", -38); }
    var cut = O(6, 11, 52, 50, SH, 0, 'opacity=".3"') + O(0, 0, 51, 49, u("bao"), 0, 'stroke="#C9B58F" stroke-width="1"') + P(blob(38, 32, 13, 0.08), "#FFFDF5") + P(blob(28, 22, 11, 0.09), u("yolk")) + P("M10 12C24 18 34 34 42 58C46 72 28 76 25 62C20 46 6 34-2 20Z", u("yolk")) + O(-8, -8, 11, 4, "#FFFFFF", -22, 'opacity=".75"') + L("M27 46C31 54 33 60 34 66", "#FFE9A6", 3) + specks(12, 18, ["#FFE9A6", "#D9861E"], 2.6);
    return at(-50, -40, 0, 1.06, bao()) + at(58, -46, 40, 0.98, bao()) + at(4, 50, -10, 1.12, cut);
  };
  F.flan = function () {
    rs(251); var p = blob(112, 104, 13, 0.05);
    return P(p, u("caramel"), 'opacity=".88"') + op(0.5, L("M-86-46C-64-78-20-94 22-92", "#FFD59B", 5)) + O(7, 14, 82, 80, SH, 0, 'opacity=".4"') + O(0, 0, 82, 79, u("flan"), 0, 'stroke="#C98A20" stroke-width="1.2"') + O(0, -3, 68, 64, u("caramel")) + op(0.55, P("M-54-22C-46-50-14-62 20-56C-8-48-34-34-46-8Z", "#FFE0AE")) + O(26, 22, 26, 9, "#E08A33", -32, 'opacity=".4"') + P("M58 34C66 44 70 58 64 72C58 76 52 66 50 54Z", u("caramel")) + times(8, function () { var a = R(0, 6.28); return O(Math.cos(a) * 74, Math.sin(a) * 71, 2, 1.6, "#C98A20", 0, 'opacity=".7"'); }) + herb(-6, 2, -14, 1);
  };
  F.melon = function () {
    rs(261); var s = "";
    for (var i = 0; i < 6; i++) {
      var d = "M0-84L46 34C24 50-24 50-46 34Z";
      s += at(Math.cos(i * 1.047) * 52, Math.sin(i * 1.047) * 52, i * 60 - 90, 0.86, sh(d, 5, 9, 0.3) + P("M0-84L46 34C24 50-24 50-46 34Z", "#2E6B34") + P("M0-84L43 27C22 42-22 42-43 27Z", "#E8F2C9") + P("M0-84L40 19C20 33-20 33-40 19Z", u("melon")) + L("M-4-62L-30 10", "#FFC2BF", 3.4, 'opacity=".7"') + [[-14, 4], [2, -14], [15, 6], [-4, 18], [6, -38], [-11, -22]].map(function (q) { return O(q[0], q[1], 2.7, 4.6, "#24100F", q[0]) + O(q[0] - 0.8, q[1] - 1.6, 0.8, 1.2, "#FFFFFF", 0, 'opacity=".7"'); }).join("") + L("M-34 34C-14 45 14 45 34 34", "#78A957", 2.4));
    }
    return s + herb(0, 0, 0, 1.25);
  };
  F.icecream = function () {
    rs(271); var sc = blob(57, 54, 13, 0.05);
    return O(8, 15, 108, 104, SH, 0, 'opacity=".34"') + O(0, 0, 106, 102, u("coco")) + times(50, function () { var a = R(0, 6.28), r = R(95, 105); return L("M" + f(Math.cos(a) * r) + " " + f(Math.sin(a) * r * 0.96) + "l" + f(R(-9, 9)) + " " + f(R(-9, 9)), "#A77B4F", 1.4, 'opacity=".75"'); }) + O(0, 0, 91, 87, "#FFFDF5") + O(0, 2, 80, 76, "#EFE6D1") + O(4, 8, 74, 69, "#D9CBAE") + sh(sc, 6, 11, 0.24) + at(0, 0, 0, 1.08, P(sc, u("ice"))) +
      times(16, function () { var p = spot(46); return L("M" + f(p[0] - 9) + " " + f(p[1]) + "q" + f(R(5, 9)) + " " + f(R(-6, 3)) + " 18 " + f(R(-2, 3)), rnd() > 0.5 ? "#E2D5B8" : "#FFFFFF", R(1.6, 3.4).toFixed(1), 'opacity=".85"'); }) + times(14, function () { var p = spot(58); return at(p[0], p[1], R(0, 180), 1, sh("M-10 0Q0-6 11-1L9 3Q0-1-9 4Z", 1, 2) + P("M-10 0Q0-6 11-1L9 3Q0-1-9 4Z", "#FFFFFF", 'stroke="#D8B888" stroke-width=".8"')); }) + herb(30, -36, 28, 1.2) + herb(42, -20, 80, 0.9);
  };
  F.soup = function () {
    rs(281);
    var ch = "M-24 14C-32-6-16-26 6-25C26-24 32-4 22 13C10 22-14 24-24 14Z";
    return O(0, 0, 126, 126, u("congee")) + times(90, function () { var p = spot(112); return O(p[0], p[1], R(4, 7), R(2.4, 3.6), rnd() > 0.5 ? "#FFFFFF" : "#EBDAB4", R(0, 180), 'opacity=".75"'); }) + op(0.55, L("M-92-46C-70-86-26-104 18-102", "#FFFFFF", 6)) +
      [[-34, -26, -20], [30, -34, 40], [2, 18, 95], [-52, 34, 150], [54, 28, 220]].map(function (p) { return at(p[0], p[1], p[2], 1, sh(ch, 3, 6, 0.26) + P(ch, "#FFF3E6") + P("M-24 14C-32-6-16-26 6-25C26-24 32-4 22 13C24-2 14-14 2-14C-12-14-22-2-24 14Z", "#E2552D") + L("M-14 8C-6 2 6 2 14 8M-10 15C-4 11 6 11 11 14", "#F6B99E", 2) + O(-6, -19, 9, 3, "#FFFFFF", -16, 'opacity=".55"')); }).join("") + scallion(20, 88) + specks(40, 100, ["#2B1A12", "#4A3323"], 1.7) + shallot(9, 60) + herb(8, -68, 12, 1);
  };
  /* Món chưa có hình: đĩa trống với bông sen khắc chìm dưới men */
  F.plate = function () {
    var s = "";
    [[8, 78, 26], [8, 52, 20], [5, 28, 13]].forEach(function (q, k) { s += times(q[0], function (i) { return at(0, 0, (i * 360) / q[0] + k * 22, 1, P("M0-" + q[1] + "C" + q[2] + "-" + f(q[1] * 0.66) + " " + f(q[2] * 0.7) + "-" + f(q[1] * 0.24) + " 0-6C-" + f(q[2] * 0.7) + "-" + f(q[1] * 0.24) + "-" + q[2] + "-" + f(q[1] * 0.66) + " 0-" + q[1] + "Z", "var(--well)", 'stroke="var(--carve)" stroke-width="2.4"')); }); });
    return op(0.8, s + O(0, 0, 9, 9, "var(--glaze-lo)", 0, 'stroke="var(--carve)" stroke-width="2"'));
  };

  /* ---- Đĩa men ngọc ---- */
  function crackle(r0, r1, rings, n) {
    rs(5); var g = [], d = "";
    for (var i = 0; i < rings; i++) { g[i] = []; for (var k = 0; k < n; k++) { var a = ((k + R(-0.38, 0.38) + (i % 2) * 0.5) / n) * 6.283, r = r0 + ((r1 - r0) * i) / (rings - 1) + (i > 0 && i < rings - 1 ? R(-6, 6) : 0); g[i][k] = [f(200 + Math.cos(a) * r), f(200 + Math.sin(a) * r)]; } }
    for (i = 0; i < rings - 1; i++) for (k = 0; k < n; k++) {
      d += "M" + g[i][k].join(" ") + "L" + g[i + 1][k].join(" ");
      if (rnd() > 0.35) d += "L" + g[i][(k + 1) % n].join(" ");
      if (i > 0 && rnd() > 0.55) d += "M" + g[i][k].join(" ") + "L" + g[i][(k + 1) % n].join(" ");
    }
    return L(d, "var(--carve)", 0.9, 'opacity=".34"');
  }
  function lobed(r, n, amp) { var p = [], m = n * 4; for (var i = 0; i < m; i++) { var a = (i / m) * 6.283, k = r - amp * Math.pow(Math.abs(Math.sin((a * n) / 2)) < 0.02 ? 1 : 1 - Math.abs(Math.sin((a * n) / 2)), 2); p.push([200 + Math.cos(a) * k, 200 + Math.sin(a) * k]); } return smooth(p); }
  var FOOT = '<circle cx="207" cy="216" r="192" fill="' + u("shadow") + '"/>';
  var GLOSS = L("M52 156C66 104 104 64 154 48", "#FFFFFF", 9, 'opacity=".5"') + L("M170 43C177 41 184 40 191 39", "#FFFFFF", 8, 'opacity=".42"') + L("M352 236C344 276 318 314 284 336", "#FFFFFF", 4, 'opacity=".22"');
  var EDGE = 'stroke="var(--lip)" stroke-width="2.6"';
  function well(r) { return '<circle cx="200" cy="200" r="' + r + '" fill="' + u("well") + '"/>' + L("M" + (200 - r * 0.86) + " " + (200 - r * 0.5) + "A" + r + " " + r + " 0 0 1 " + (200 + r * 0.5) + " " + (200 - r * 0.86), SH, 3, 'opacity=".2"') + L("M" + (200 + r * 0.86) + " " + (200 + r * 0.5) + "A" + r + " " + r + " 0 0 1 " + (200 - r * 0.5) + " " + (200 + r * 0.86), "#FFFFFF", 3, 'opacity=".34"'); }
  var PLATES = [
    FOOT + '<circle cx="200" cy="200" r="180" fill="' + u("rim") + '" ' + EDGE + "/>" + crackle(137, 178, 4, 30) + well(138) + GLOSS,
    FOOT + '<path d="' + lobed(181, 16, 9) + '" fill="' + u("rim") + '" ' + EDGE + "/>" + times(16, function (i) { return '<g transform="rotate(' + i * 22.5 + ' 200 200)">' + L("M182 64C182 44 190 30 200 27C210 30 218 44 218 64", "var(--carve)", 2, 'opacity=".5"') + L("M200 34L200 60", "var(--carve)", 1.2, 'opacity=".4"') + "</g>"; }) + well(137) + GLOSS,
    FOOT + '<circle cx="200" cy="200" r="172" fill="' + u("rim") + '" ' + EDGE + '/><circle cx="200" cy="200" r="158" fill="' + u("bowl") + '"/>' + crackle(134, 157, 3, 28) + L("M62 122A158 158 0 0 1 278 63", SH, 5, 'opacity=".2"') + GLOSS
  ];
  var BOWLS = { soup: 1, clam: 1, icecream: 1 };
  var OVERRIDE = { ngheu: "clam_cheese", "cai-thao": "cabbage", "chao-tom": "cane" };

  var food = "";
  Object.keys(F).forEach(function (k) { food += '<g id="mn-f-' + k + '" transform="translate(200 200)">' + F[k]() + "</g>"; });
  var plates = PLATES.map(function (p, i) { return '<g id="mn-p' + i + '">' + p + "</g>"; }).join("");
  /* width/height = 0 thay cho display:none, vì display:none làm hỏng gradient */
  document.body.insertAdjacentHTML("afterbegin", '<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>' + defs + plates + food + "</defs></svg>");

  function hash(s) { var h = 0; for (var i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) % 9973; return h; }
  function open(cls) { return '<svg class="dish ' + (cls || "") + '" viewBox="0 0 400 400" aria-hidden="true" focusable="false">'; }
  /* Đĩa có món. Món không quay quá 24 độ để hướng sáng vẫn hợp lý */
  SBO.plate = function (dish, cls) {
    var key = OVERRIDE[dish.id] || dish.art; if (!F[key]) key = "plate";
    var h = hash(dish.id), p = BOWLS[key] ? 2 : h % 2;
    return open(cls) + '<use href="#mn-p' + p + '"/><g transform="rotate(' + ((h % 49) - 24) + ' 200 200)"><use href="#mn-f-' + key + '"/></g></svg>';
  };
  SBO.emptyPlate = function (cls, lotus) { return open(cls) + '<use href="#mn-p0"/>' + (lotus ? '<use href="#mn-f-plate"/>' : "") + "</svg>"; };
})();
