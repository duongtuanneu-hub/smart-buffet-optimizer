/* Cân Đồng Hồ – hình vẽ: món ăn kiểu cắt giấy (sprite) và chiếc cân SVG có kim quán tính.
   Tất cả tự vẽ cho prototype này, là hình minh họa, không phải ảnh món thật. */
(function () {
  "use strict";
  var CDH = (window.CDH = {});

  /* ---- Món ăn: mỗi hình trong khung 96 x 96, mảng phẳng, hai đến bốn lớp giấy ---- */
  function ln(d, color, w) { return '<path d="' + d + '" fill="none" stroke="' + color + '" stroke-width="' + (w || 3) + '" stroke-linecap="round" stroke-linejoin="round"/>'; }
  function p(d, fill) { return '<path d="' + d + '" fill="' + fill + '"/>'; }
  function c(x, y, r, fill) { return '<circle cx="' + x + '" cy="' + y + '" r="' + r + '" fill="' + fill + '"/>'; }
  function e(x, y, rx, ry, fill, rot) { return '<ellipse cx="' + x + '" cy="' + y + '" rx="' + rx + '" ry="' + ry + '" fill="' + fill + '"' + (rot ? ' transform="rotate(' + rot + " " + x + " " + y + ')"' : "") + "/>"; }
  function rr(x, y, w, h, r, fill, rot) { return '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="' + r + '" fill="' + fill + '"' + (rot ? ' transform="rotate(' + rot + " " + (x + w / 2) + " " + (y + h / 2) + ')"' : "") + "/>"; }

  function crab(shell, dark, light) {
    return ln("M26 56 L10 52 L6 64 M26 64 L12 66 L10 78 M30 70 L20 80 M70 56 L86 52 L90 64 M70 64 L84 66 L86 78 M66 70 L76 80", dark, 5) +
      ln("M30 48 L18 38 M66 48 L78 38", dark, 7) +
      p("M20 42 C4 38 4 18 18 12 L18 24 L28 18 C32 30 28 40 20 42Z", shell) + p("M76 42 C92 38 92 18 78 12 L78 24 L68 18 C64 30 68 40 76 42Z", shell) +
      p("M18 56 C20 40 34 36 48 36 C62 36 76 40 78 56 C76 72 62 80 48 80 C34 80 20 72 18 56Z", shell) +
      p("M26 54 C30 44 40 42 48 42 C56 42 66 44 70 54 C62 50 34 50 26 54Z", light) +
      ln("M40 62 C44 66 52 66 56 62", dark, 3) + ln("M41 38 L39 30 M55 38 L57 30", dark, 3) + c(39, 28, 4, "#14243B") + c(57, 28, 4, "#14243B");
  }
  function leaf(x, y, rot, fill, vein) { return '<g transform="translate(' + x + " " + y + ") rotate(" + rot + ')">' + p("M0 0 C-14 -12 -12 -34 0 -46 C12 -34 14 -12 0 0Z", fill) + ln("M0 0 L0 -36", vein, 2.5) + "</g>"; }
  function bowl(fill, dark) { return p("M10 48 H86 C86 70 70 84 48 84 C26 84 10 70 10 48Z", fill) + p("M34 82 H62 L60 90 H36Z", dark) + p("M10 48 H86 C86 52 85 56 84 59 H12 C11 56 10 52 10 48Z", dark); }

  var ART = {
    prawn: ln("M74 66 C86 70 90 80 88 90 M70 72 C76 80 76 88 72 92", "#B5321A", 2.5) + ln("M50 56 L54 64 M58 50 L64 58 M40 62 L42 70", "#B5321A", 3) +
      p("M26 60 L8 72 L22 74 L20 88 L42 66Z", "#B5321A") +
      p("M24 62 C10 36 30 12 56 14 C78 16 90 36 82 58 C80 68 74 74 64 78 C66 68 68 62 66 54 C64 42 56 36 48 40 C40 44 40 54 44 62 C38 68 30 68 24 62Z", "#EC5A35") +
      ln("M28 34 L42 44 M40 20 L49 38 M60 15 L57 38 M78 28 L64 45", "#FFC2A4", 4) + c(74, 58, 3.5, "#14243B"),
    crab_blue: crab("#2E7DA6", "#17506F", "#8FC9DE"),
    crab_red: crab("#D8432B", "#97251A", "#FFA184"),
    oyster: p("M10 62 C6 44 18 36 22 24 C30 8 56 4 72 14 C90 24 92 46 82 62 C74 78 58 90 38 88 C22 88 12 78 10 62Z", "#55626E") + ln("M13 52 L20 54 M22 28 L30 32 M44 8 L46 15 M74 17 L69 24 M87 42 L79 43 M70 76 L64 70 M34 87 L36 79", "#8E9BA6", 3) +
      p("M20 60 C18 46 28 40 32 28 C40 16 60 14 70 22 C82 32 82 48 74 58 C66 70 54 80 40 79 C28 78 21 70 20 60Z", "#EEF1F2") + p("M32 58 C30 46 40 36 52 34 C64 32 72 42 66 54 C60 66 48 72 40 70 C34 68 32 64 32 58Z", "#D8C7A4") +
      ln("M33 60 C37 68 41 63 45 69 C49 62 54 66 57 60 C62 60 63 54 67 51", "#5E5546", 3.5) + e(50, 49, 11, 7, "#F9F0D8", -30) + ln("M38 36 L45 32 M60 28 L66 32 M44 46 L49 42 M56 53 L62 49", "#3C8C4A", 4),
    snail: e(50, 80, 40, 10, "#EDB23C") + '<g transform="rotate(-34 48 50)">' + p("M48 4 C52 14 56 20 58 28 C66 32 68 40 67 46 C78 52 80 66 72 78 C66 88 54 92 46 90 C30 90 20 78 22 64 C22 54 26 50 30 46 C29 38 32 32 38 28 C40 20 44 14 48 4Z", "#F3E2C2") +
      p("M53 60 C63 56 73 63 69 74 C65 85 55 87 51 80 C47 74 48 63 53 60Z", "#6E3714") + ln("M39 28 C45 33 52 33 57 28 M31 46 C41 53 57 53 66 46", "#A9703C", 3) +
      e(42, 39, 4, 2.8, "#B4642B", 20) + e(55, 40, 4, 2.8, "#B4642B", -20) + e(47, 21, 3, 2, "#B4642B") + e(33, 57, 4.5, 3, "#B4642B", 20) + e(44, 60, 4, 3, "#B4642B") + e(30, 70, 4.5, 3, "#B4642B", 40) + e(41, 74, 4.5, 3, "#B4642B", 20) + e(43, 85, 4, 2.6, "#B4642B") + e(64, 54, 4, 2.6, "#B4642B", 30) + "</g>",
    clam: p("M8 52 C10 26 30 12 48 12 C66 12 86 26 88 52 L56 70 H40Z", "#D9C39A") + ln("M48 66 L48 18 M42 66 L28 22 M54 66 L68 22 M38 64 L14 38 M58 64 L82 38", "#A98650", 3) +
      p("M12 62 C24 58 36 66 48 66 C60 66 72 58 84 62 C78 80 64 88 48 88 C32 88 18 80 12 62Z", "#8A6A3C") + e(48, 71, 20, 8, "#F6A98A") + e(48, 70, 11, 4, "#FFD9C4"),
    clam_cheese: p("M8 44 C8 70 28 88 48 88 C68 88 88 70 88 44Z", "#8A6A3C") + ln("M20 58 L34 80 M36 62 L42 86 M60 62 L54 86 M76 58 L62 80", "#B99A62", 3) + e(48, 44, 40, 14, "#E6D3AC") +
      p("M12 42 C18 28 34 32 43 25 C56 20 66 31 77 31 C89 35 86 48 78 50 C76 61 68 61 66 52 C57 53 55 68 48 68 C41 68 44 54 36 53 C31 62 22 59 21 50 C13 50 10 47 12 42Z", "#F7C23C") + e(34, 40, 7, 4, "#C9782A", -12) + e(56, 34, 8, 4, "#C9782A", 8) + e(68, 43, 5, 3, "#C9782A") + e(48, 47, 5, 3, "#FFE394"),
    cabbage: p("M48 5 C58 9 64 6 70 16 C80 20 80 30 84 38 C88 50 80 58 78 68 C72 84 60 91 48 91 C36 91 24 84 18 68 C16 58 8 50 12 38 C16 30 16 20 26 16 C32 6 38 9 48 5Z", "#6FB24E") + p("M48 14 C64 18 74 34 70 54 C67 74 58 88 48 88 C38 88 29 74 26 54 C22 34 32 18 48 14Z", "#CFE8A6") +
      p("M39 90 C35 66 42 42 48 26 C54 42 61 66 57 90Z", "#FBFBEF") + p("M34 88 C24 72 22 54 24 38 C32 52 36 70 40 90Z M62 88 C72 72 74 54 72 38 C64 52 60 70 56 90Z", "#EEF6D6") + ln("M48 44 L40 34 M48 52 L58 38 M27 48 L18 42 M69 48 L78 42", "#8DBB62", 2.5),
    cane_prawn: '<g transform="rotate(38 48 48)">' + rr(42, 0, 12, 96, 3, "#A9BC52") + ln("M42 12 H54 M42 84 H54", "#6E7F2A", 3) + ln("M46 16 V24 M46 72 V80", "#DCE79A", 3) + p("M34 32 C34 20 62 20 62 32 C68 42 68 56 62 66 C62 76 34 76 34 66 C28 56 28 42 34 32Z", "#F0875A") + p("M37 34 C40 27 48 27 50 31 C42 38 38 48 38 58 C33 50 33 41 37 34Z", "#FFC2A4") + ln("M42 42 L58 38 M40 53 L60 48 M42 64 L58 59", "#A8431F", 4) + "</g>",
    squid: p("M48 6 C62 14 70 30 70 50 L62 60 H34 L26 50 C26 30 34 14 48 6Z", "#F3E3DC") + p("M48 6 L74 30 L64 34Z M48 6 L22 30 L32 34Z", "#E58E78") + ln("M34 34 L50 50 M42 26 L60 44 M62 32 L46 50 M52 24 L36 42", "#D9654A", 3) +
      c(40, 58, 4, "#14243B") + c(56, 58, 4, "#14243B") + ln("M34 64 C30 76 22 76 20 88 M42 66 C42 78 36 80 36 90 M54 66 C54 78 60 80 60 90 M62 64 C66 76 74 76 76 88 M48 66 L48 88", "#E58E78", 5),
    salmon: rr(8, 62, 80, 14, 7, "#2F6B4F") + p("M12 58 C10 40 22 28 38 30 C44 40 42 54 36 64 C26 68 16 66 12 58Z", "#F47C4C") + p("M34 62 C32 42 42 26 58 28 C66 38 64 54 58 66 C48 70 38 68 34 62Z", "#FF9161") + p("M56 64 C54 44 62 30 78 32 C88 42 86 56 80 66 C70 70 60 70 56 64Z", "#F47C4C") +
      ln("M18 44 C24 46 30 44 36 38 M16 54 C24 56 32 54 38 48 M40 40 C46 42 54 40 60 34 M38 52 C46 54 56 52 62 46 M62 44 C68 46 76 44 84 40 M60 56 C68 58 78 56 85 52", "#FFE1D0", 3),
    tuna: p("M6 64 H90 L80 80 H16Z", "#2C62B0") + rr(12, 24, 72, 44, 14, "#7A3A2B") + rr(18, 30, 60, 32, 9, "#C22F45") + ln("M28 34 C32 42 30 50 26 58 M42 32 C46 42 44 52 40 60 M56 32 C60 42 58 52 54 60 M70 34 C72 42 72 50 68 58", "#E88A93", 3) +
      [[16, 30], [30, 26], [46, 27], [62, 26], [78, 32], [80, 48], [16, 48], [28, 65], [48, 66], [66, 65]].map(function (q) { return e(q[0], q[1], 2.6, 1.7, "#F7E7B5"); }).join(""),
    ribs: [24, 42, 60, 78].map(function (x) { return rr(x - 4, 54, 8, 32, 4, "#F6EAD2") + c(x - 4, 87, 5, "#F6EAD2") + c(x + 4, 87, 5, "#F6EAD2"); }).join("") + p("M10 22 C26 10 76 10 92 22 L87 60 C84 70 72 70 69 60 C66 70 54 70 51 60 C48 70 36 70 33 60 C30 70 18 70 15 60Z", "#8E3420") +
      p("M16 24 C30 15 72 15 86 24 L84 36 C64 28 38 28 18 36Z", "#D2602F") + ln("M33 36 L33 58 M51 33 L51 58 M69 36 L69 58", "#5E1D10", 3) + ln("M24 42 L24 52 M42 40 L42 52 M60 40 L60 52 M78 42 L78 52", "#C4532C", 4),
    beef: p("M10 60 C8 38 26 18 50 18 C74 18 90 34 86 54 C82 72 64 80 46 80 C28 80 12 76 10 60Z", "#B8283A") + ln("M16 52 C26 34 44 28 72 32 M18 64 C32 48 54 42 82 48 M34 74 C46 62 62 58 78 62", "#FBE3DC", 6) + ln("M30 42 L40 48 M56 36 L60 46 M48 66 L54 72", "#F2B8B2", 3),
    pork: rr(10, 28, 76, 54, 8, "#C5584A") + p("M10 28 H86 V44 C74 49 62 40 48 45 C34 50 22 41 10 46Z", "#FBE6D2") + p("M10 58 C22 53 34 62 48 57 C62 52 74 61 86 56 V66 C74 71 62 62 48 67 C34 72 22 63 10 68Z", "#FBE6D2") +
      p("M8 32 C6 20 16 22 20 15 C26 20 32 11 39 16 C46 10 54 18 61 13 C68 19 76 13 80 20 C90 21 90 28 88 32 C70 36 26 36 8 32Z", "#C9782A") + [[18, 25], [30, 21], [42, 26], [54, 20], [66, 26], [78, 25]].map(function (q) { return c(q[0], q[1], 3, "#F3BE62"); }).join("") + ln("M26 52 H38 M56 49 H68 M22 75 H34 M54 75 H70", "#9B3B30", 2.5),
    chicken: p("M70 80 C78 84 86 78 82 70 C90 66 86 56 78 60 L66 68Z", "#F6EAD2") + p("M74 68 C62 80 44 76 40 62 C24 66 10 54 14 38 C18 20 38 14 50 24 C60 32 58 42 54 50 C64 50 74 56 74 68Z", "#C8701F") + p("M22 38 C24 28 38 22 46 30 C40 32 30 36 26 46 C22 46 21 42 22 38Z", "#F0A549") + ln("M46 60 C50 54 56 54 62 58", "#8C4510", 3) + [[34, 46], [44, 40], [58, 66]].map(function (q) { return c(q[0], q[1], 2.4, "#8C4510"); }).join(""),
    skewer: ln("M8 88 L88 8", "#B98B4E", 4) + rr(18, 54, 22, 20, 6, "#C8762B", 45) + rr(35, 40, 14, 18, 5, "#8C3F87", 45) + rr(42, 28, 22, 20, 6, "#C8762B", 45) + rr(61, 15, 14, 18, 5, "#4B8F3F", 45) + ln("M24 60 L34 70 M48 34 L58 44", "#7E4212", 3) + ln("M39 46 L46 53", "#D9A6D4", 2.5),
    greens: leaf(48, 84, -52, "#2F7D3B", "#8DC66B") + leaf(48, 84, 52, "#2F7D3B", "#8DC66B") + leaf(48, 84, -28, "#469B47", "#B7DD8A") + leaf(48, 84, 28, "#469B47", "#B7DD8A") + '<g transform="translate(48 84) scale(1.35)">' + p("M0 0 C-14 -12 -12 -34 0 -46 C12 -34 14 -12 0 0Z", "#63B34E") + ln("M0 0 L0 -36", "#D6EDAE", 2.5) + "</g>" + e(36, 78, 5, 3.6, "#FBF3DC", -20) + e(60, 80, 5, 3.6, "#FBF3DC", 20),
    carrot: p("M50 30 C44 14 34 12 28 8 C30 20 36 28 46 34Z M54 30 C54 16 60 8 66 4 C70 16 64 26 58 34Z", "#3F8F3F") + p("M38 34 C48 26 62 28 66 38 C66 54 48 76 26 90 C22 70 26 46 38 34Z", "#F07A24") + ln("M36 48 L46 50 M32 62 L40 64 M56 44 L48 40", "#B9520E", 3) + c(74, 66, 14, "#F2F0DC") + c(67, 60, 8, "#FFFFFF") + c(79, 58, 8, "#FFFFFF") + p("M68 74 H80 L78 88 H70Z", "#A9CF7F"),
    mushroom: [[26, 24], [40, 14], [54, 12], [68, 20], [34, 34], [48, 30], [62, 34]].map(function (q) { return ln("M" + q[0] + " " + q[1] + " C" + q[0] + " 50 48 60 48 80", "#F2E4C4", 6) + c(q[0], q[1], 8, "#D9A55E") + e(q[0] - 2, q[1] - 3, 4, 2.4, "#F6D9A0"); }).join("") + rr(34, 66, 28, 20, 4, "#4A7B8C") + ln("M34 74 H62", "#A9CFDA", 3),
    rice: p("M16 50 C16 28 32 16 48 16 C64 16 80 28 80 50Z", "#F6D98B") + [[30, 38], [44, 26], [60, 34], [50, 42], [70, 44], [36, 46]].map(function (q, i) { return e(q[0], q[1], 5, 2.4, i % 2 ? "#FFF6DC" : "#E2A93A", i * 30); }).join("") + [[38, 32], [56, 28], [66, 40], [46, 36]].map(function (q) { return c(q[0], q[1], 2.6, "#3F8F3F"); }).join("") + bowl("#2C62B0", "#17407C"),
    noodles: ln("M60 50 L82 6 M66 50 L90 12", "#8E3420", 4) + p("M14 50 C16 30 32 24 48 24 C64 24 80 30 82 50Z", "#EDB83F") + ln("M18 48 C24 32 40 32 40 48 M30 48 C34 26 56 26 58 48 M48 48 C52 32 72 32 76 48", "#FFE394", 4) + e(34, 34, 7, 3.6, "#469B47", -24) + e(64, 38, 7, 3.6, "#469B47", 24) + bowl("#C4231B", "#8C1510"),
    dimsum: p("M10 66 C10 42 26 26 48 26 C70 26 86 42 86 66 C70 74 26 74 10 66Z", "#F6EDE4") + p("M24 62 C28 50 38 46 48 46 C58 46 68 50 72 62 C60 67 36 67 24 62Z", "#F5A58A") + ln("M48 26 L48 44 M36 28 L40 46 M60 28 L56 46 M25 35 L32 49 M71 35 L64 49", "#D9C4B4", 3) + rr(6, 70, 84, 14, 5, "#C99650") + ln("M12 77 H84", "#8C6128", 2.5),
    bun: p("M8 62 C8 36 26 18 48 18 C70 18 88 36 88 62 C88 78 70 82 48 82 C26 82 8 78 8 62Z", "#FFF9EC") + ln("M48 20 C42 30 32 34 22 35 M48 20 C54 30 64 34 74 35 M48 20 C46 28 42 34 37 38 M48 20 C50 28 54 34 59 38", "#D9C6A4", 3) + e(48, 59, 27, 16, "#EBD5AC") +
      p("M27 58 C34 47 62 47 69 58 C70 68 64 72 64 80 C76 82 76 92 62 92 H34 C20 92 20 82 32 80 C32 72 26 68 27 58Z", "#F29A16") + p("M36 57 C42 52 52 52 57 56 C50 58 42 59 38 63Z", "#FFD57A") + ln("M44 74 V84", "#FFD57A", 4),
    flan: e(48, 78, 40, 9, "#8FB9CE") + p("M26 32 H70 L80 74 C70 82 26 82 16 74Z", "#F8CE62") + p("M26 32 C26 24 70 24 70 32 L73 46 C68 50 66 42 61 42 C56 42 56 56 50 56 C44 56 45 44 40 44 C34 44 32 52 23 46Z", "#8C3F10") + e(46, 31, 14, 3, "#C97A3A"),
    melon: p("M6 34 H90 C90 62 72 82 48 82 C24 82 6 62 6 34Z", "#2F7D3B") + p("M12 34 H84 C84 58 68 75 48 75 C28 75 12 58 12 34Z", "#D8EBB0") + p("M17 34 H79 C79 55 66 69 48 69 C30 69 17 55 17 34Z", "#E63E3A") + [[32, 44], [46, 42], [62, 44], [40, 56], [54, 57]].map(function (q) { return e(q[0], q[1], 2.4, 4, "#14243B"); }).join(""),
    icecream: p("M30 50 H66 L48 92Z", "#D99A48") + ln("M36 54 L52 80 M60 54 L44 80 M46 52 L57 70 M50 52 L39 70", "#9B6221", 2.5) + c(48, 32, 24, "#FFF7E8") + p("M24 34 C30 44 34 52 40 44 C44 40 48 54 54 46 C60 40 64 52 72 34 C72 48 66 54 48 54 C30 54 24 48 24 34Z", "#EBD9BD") + p("M40 18 C48 10 60 14 64 22 L54 26Z", "#7A4A22") + p("M43 19 C50 14 58 17 61 21 L54 24Z", "#FFFFFF"),
    soup: ln("M34 26 C30 20 38 16 34 8 M48 24 C44 18 52 14 48 6 M62 26 C58 20 66 16 62 8", "#9FB6C4", 3.5) + e(48, 48, 38, 13, "#17407C") + e(48, 48, 33, 10, "#F6E6BE") + p("M36 50 C34 42 44 38 52 42 C58 45 56 51 50 51 C48 47 42 47 42 52Z", "#EC5A35") + c(64, 47, 2.6, "#3F8F3F") + c(30, 49, 2.6, "#3F8F3F") + c(58, 53, 2.6, "#3F8F3F") + p("M10 48 C12 60 30 62 48 62 C66 62 84 60 86 48 C86 72 70 86 48 86 C26 86 10 72 10 48Z", "#2C62B0") + p("M36 84 H60 L58 91 H38Z", "#17407C"),
    plate: c(48, 50, 36, "#FFFFFF") + '<circle cx="48" cy="50" r="33" fill="none" stroke="#2C62B0" stroke-width="3"/>' + c(48, 50, 20, "#DCE7EE") + ln("M8 14 V40 M4 14 V26 H12 V14 M8 40 V86", "#5C6B78", 3.5) + ln("M88 14 V86", "#5C6B78", 4) + p("M86 12 C94 20 94 40 88 50 H86Z", "#5C6B78")
  };
  /* Món trùng hình trong dữ liệu chung được vẽ riêng ở concept này */
  var BY_ID = { ngheu: "clam_cheese", "cai-thao": "cabbage", "chao-tom": "cane_prawn" };
  CDH.artOf = function (dish) { return BY_ID[dish.id] || dish.art; };
  CDH.has = function (art) { return ART[art] ? art : "plate"; };
  CDH.food = function (art, cls) { return '<svg class="food ' + (cls || "") + '" viewBox="0 0 96 96" aria-hidden="true" focusable="false"><use href="#f-' + CDH.has(art) + '"></use></svg>'; };

  /* Sprite đặt một lần ở đầu body; không display:none */
  var sprite = "";
  Object.keys(ART).forEach(function (k) { sprite += '<symbol id="f-' + k + '" viewBox="0 0 96 96">' + ART[k] + "</symbol>"; });
  var holder = document.createElement("div");
  holder.innerHTML = '<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">' + sprite + "</svg>";
  document.body.insertBefore(holder.firstChild, document.body.firstChild);

  /* ---- Mặt cân: một vòng là đúng một thang (1.000 g, hoặc 200 g khi cân từng món), số 0 ở đỉnh. Tâm (200, 320) ---- */
  var CX = 200, CY = 320, FULL = 1000;
  function deg(g, span) { return g * 360 / (span || FULL); }
  function pt(r, g, span) { var a = (deg(g, span) - 90) * Math.PI / 180; return [(CX + r * Math.cos(a)).toFixed(1), (CY + r * Math.sin(a)).toFixed(1)]; }
  function arc(r, g1, g2) { var a = pt(r, g1), b = pt(r, g2); return "M" + a.join(" ") + " A" + r + " " + r + " 0 " + (deg(g2 - g1) > 180 ? 1 : 0) + " 1 " + b.join(" "); }
  /* Luôn 100 vạch: 10 vạch lớn có số, 10 vạch vừa, 80 vạch nhỏ */
  function ticks(span) {
    var minor = "", mid = "", major = "", num = "";
    for (var i = 0; i < 100; i++) {
      var g = i * span / 100, kind = i % 10 === 0 ? 2 : i % 5 === 0 ? 1 : 0, a = pt(141, g, span), b = pt(kind === 2 ? 124 : kind === 1 ? 129 : 134, g, span), s = "M" + a.join(" ") + "L" + b.join(" ");
      if (kind === 2) { major += s; var t = pt(107, g, span); num += '<text class="d-num" x="' + t[0] + '" y="' + (+t[1] + 9) + '" text-anchor="middle">' + g + "</text>"; }
      else if (kind === 1) mid += s; else minor += s;
    }
    return '<path class="d-tick" stroke-width="1.4" d="' + minor + '"/><path class="d-tick" stroke-width="2.6" d="' + mid + '"/><path class="d-tick" stroke-width="4.6" d="' + major + '"/>' + num;
  }
  function scaleSvg() {
    return '<svg class="scale-svg" viewBox="-30 0 460 540" role="img" aria-label="Mặt cân">' +
      '<ellipse class="d-shadow" cx="200" cy="524" rx="172" ry="11"/>' +
      '<path class="d-body-deep" d="M96 424 L54 508 Q50 522 66 522 H334 Q350 522 346 508 L304 424Z"/>' +
      '<path class="d-body" d="M108 420 L72 496 Q70 504 80 504 H320 Q330 504 328 496 L292 420Z"/>' +
      '<rect class="d-foot" x="76" y="518" width="44" height="12" rx="4"/><rect class="d-foot" x="280" y="518" width="44" height="12" rx="4"/>' +
      '<rect class="d-steel" x="186" y="136" width="28" height="34"/><rect class="d-body-deep" x="158" y="152" width="84" height="20" rx="8"/>' +
      '<circle class="d-body-deep" cx="200" cy="324" r="166"/><circle class="d-body" cx="200" cy="320" r="164"/>' +
      '<path class="d-shine" d="' + arc(156, 800, 950) + '"/><path class="d-shine" d="' + arc(156, 965, 978) + '"/>' +
      '<path class="d-chip" d="M322 424 l7 -5 l4 6 l-6 6z M78 214 l5 -7 l5 5 l-5 6z"/>' +
      '<circle class="d-rim" cx="200" cy="320" r="149"/><circle class="d-face" cx="200" cy="320" r="145"/>' +
      '<path class="d-range" d="' + arc(84, 150, 800) + '"/><g class="d-marks"></g><g class="d-units"><text class="d-unit" x="200" y="370" text-anchor="middle">gram ăn được</text><text class="d-unit d-span" x="200" y="390" text-anchor="middle"></text></g>' +
      '<g class="d-pan"><path class="d-steel-deep" d="M62 102 C82 150 130 152 200 152 C270 152 318 150 338 102Z"/><path class="d-steel" d="M74 108 C94 142 140 144 200 144 C260 144 306 142 326 108Z"/><ellipse class="d-steel-deep" cx="200" cy="102" rx="140" ry="17"/><ellipse class="d-pan-in" cx="200" cy="103" rx="128" ry="12"/><g class="d-foods"></g><path class="d-pan-lip" d="M60 102 C62 124 338 124 340 102 C338 134 62 134 60 102Z"/></g>' +
      '<g class="d-gbe" visibility="hidden"><path class="d-gbe-line" d="M200 206 V174"/><path class="d-gbe-tag" d="M190 174 L200 162 L210 174 V146 H190Z"/></g>' +
      '<g class="d-be" visibility="hidden"><path class="d-be-line" d="M200 204 V164"/><circle class="d-be-pin" cx="200" cy="168" r="4"/><g class="d-be-tag"><rect x="-35" y="-18" width="70" height="36" rx="4"/><text class="d-be-num" x="0" y="8" text-anchor="middle"></text></g></g>' +
      '<g class="d-ghost" visibility="hidden"><path d="M196 330 L199 194 H201 L204 330Z"/></g>' +
      '<g class="d-needle"><path class="d-needle-in" d="M193 350 L198.4 186 H201.6 L207 350 Q200 356 193 350Z"/><path class="d-needle-hit" d="M200 320 V186"/></g>' +
      '<circle class="d-hub" cx="200" cy="320" r="17"/><circle class="d-hub-in" cx="200" cy="320" r="7"/>' +
      '<g class="d-cover" visibility="hidden"><circle class="d-cover-paper" cx="200" cy="320" r="139"/><path class="d-cover-hatch" d="M92 270 L150 212 M80 330 L210 200 M88 380 L262 206 M112 418 L298 232 M146 444 L324 266 M196 456 L336 316 M258 446 L326 378"/><rect class="d-cover-plate" x="92" y="276" width="216" height="88" rx="6"/><text class="d-cover-t" x="200" y="313" text-anchor="middle">Chưa đủ dữ liệu</text><text class="d-cover-s" x="200" y="344" text-anchor="middle">Kim được che lại</text></g>' +
      '<g class="d-price" visibility="hidden"><path class="d-string" d="M312 150 C330 176 326 200 326 222"/><path class="d-price-tag" d="M326 214 L346 234 H412 V304 H240 V234 H306Z"/><circle class="d-price-hole" cx="326" cy="230" r="5"/><text class="d-price-n" x="326" y="264" text-anchor="middle"></text><text class="d-price-v" x="326" y="293" text-anchor="middle"></text></g></svg>';
  }

  /* Chiếc cân sống suốt phiên. set() chỉ nhận trạng thái đích, kim tự chạy tới bằng lò xo. */
  CDH.Scale = function (mount) {
    mount.innerHTML = scaleSvg();
    var svg = mount.querySelector("svg"), q = function (s) { return svg.querySelector(s); };
    var needle = q(".d-needle"), pan = q(".d-pan"), ghost = q(".d-ghost"), be = q(".d-be"), beTag = q(".d-be-tag"), gbe = q(".d-gbe"), cover = q(".d-cover"), price = q(".d-price"), foods = q(".d-foods"), marks = q(".d-marks"), units = q(".d-units"), span = 0;
    var ang = 0, vel = 0, target = 0, raf = 0, last = 0, foodKey = null;
    function show(el, on) { el.setAttribute("visibility", on ? "visible" : "hidden"); }
    function draw() {
      needle.setAttribute("transform", "rotate(" + ang.toFixed(2) + " " + CX + " " + CY + ")");
      pan.setAttribute("transform", "translate(0 " + Math.max(0, Math.min(9, ang * 0.028)).toFixed(2) + ")");
    }
    function tick(now) {
      var dt = Math.min(0.032, (now - last) / 1000 || 0.016); last = now;
      /* Lò xo hơi non cản: nặng lúc khởi động, vượt nhẹ rồi đứng */
      for (var i = 0; i < 2; i++) { vel += ((target - ang) * 95 - vel * 14.5) * dt / 2; ang += vel * dt / 2; }
      if (Math.abs(target - ang) < 0.05 && Math.abs(vel) < 0.4) { ang = target; vel = 0; raf = 0; draw(); return; }
      draw(); raf = requestAnimationFrame(tick);
    }
    function turn(g, instant) {
      /* Vượt thang thì dừng ngay trước vạch 0, để không đọc nhầm thành 0 */
      target = deg(Math.min(g, span * 0.99), span);
      if (instant || SBO.reducedMotion()) { cancelAnimationFrame(raf); raf = 0; ang = target; vel = 0; draw(); }
      else if (!raf && ang !== target) { last = performance.now(); raf = requestAnimationFrame(tick); }
    }
    function rot(el, g) { el.setAttribute("transform", "rotate(" + deg(Math.min(g, span), span).toFixed(2) + " " + CX + " " + CY + ")"); }
    function setSpan(v) {
      if (v === span) return; span = v; marks.innerHTML = ticks(v); units.querySelector(".d-span").textContent = "thang " + SBO.fmt.num(v) + " g";
    }
    /* o: { needle, ghost, be, ghostBe, cover, price:[tên, giá], foods:[art], drag, instant, label, span } */
    this.set = function (o) {
      setSpan(o.span || FULL);
      var na = deg(o.needle || 0, span); /* kim ở nửa dưới thì chữ đơn vị dời lên nửa trên */
      units.setAttribute("transform", na > 100 && na < 262 ? "translate(0 -106)" : "translate(0 0)");
      turn(o.needle || 0, o.instant);
      show(needle, !o.cover); show(cover, !!o.cover); show(units, !o.cover); /* mặt giấy che kín chữ đơn vị */
      show(ghost, !o.cover && o.ghost != null); if (o.ghost != null) rot(ghost, o.ghost);
      show(be, !o.cover && o.be != null);
      if (o.be != null) {
        rot(be, o.be); var a = deg(o.be, span), side = Math.abs(Math.sin(a * Math.PI / 180));
        beTag.setAttribute("transform", "translate(" + CX + " " + (CY - 168 - 10 - side * 8) + ") rotate(" + (-a).toFixed(2) + ")");
        beTag.querySelector("text").textContent = o.be + " g";
      }
      show(gbe, !o.cover && o.ghostBe != null && o.ghostBe !== o.be); if (o.ghostBe != null) rot(gbe, o.ghostBe);
      show(price, !!o.price); if (o.price) { price.querySelector(".d-price-n").textContent = o.price[0]; price.querySelector(".d-price-v").textContent = o.price[1]; }
      var list = (o.foods || []).slice(0, 5), key = list.join();
      if (key !== foodKey) {
        foodKey = key; var n = list.length, size = n > 3 ? 72 : n > 1 ? 84 : 104, gap = n > 1 ? Math.min(62, 190 / (n - 1)) : 0;
        foods.innerHTML = list.map(function (art, i) { return '<use href="#f-' + CDH.has(art) + '" x="' + (200 - size / 2 + (i - (n - 1) / 2) * gap).toFixed(1) + '" y="' + (112 - size + (i % 2 ? 0 : 3)) + '" width="' + size + '" height="' + size + '"></use>'; }).join("");
      }
      svg.classList.toggle("can-drag", !!o.drag && !o.cover);
      svg.setAttribute("aria-label", o.label || "Mặt cân");
    };
    /* Quy vị trí con trỏ về gram trên mặt cân; null nếu ngoài mặt cân */
    this.gramsAt = function (ev, anywhere) {
      var m = svg.getScreenCTM(); if (!m) return null;
      var pnt = svg.createSVGPoint(); pnt.x = ev.clientX; pnt.y = ev.clientY; pnt = pnt.matrixTransform(m.inverse());
      var dx = pnt.x - CX, dy = pnt.y - CY, d = Math.sqrt(dx * dx + dy * dy);
      if (!anywhere && d > 150) return null; if (d < 6) return null;
      var a = Math.atan2(dy, dx) * 180 / Math.PI + 90; if (a < 0) a += 360; return a * span / 360;
    };
    this.svg = svg; setSpan(FULL); draw();
  };

})();
