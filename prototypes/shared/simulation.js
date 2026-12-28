/* Engine MÔ PHỎNG cho prototype. Không phải engine production.
   Quy tắc theo bản nháp docs/sprint/05 và 07 (P-10, P-17 chưa chốt). Không có AI chạy ở đây. */
(function () {
  "use strict";
  var SBO = (window.SBO = window.SBO || {});
  var D = SBO.data, S = D.settings, STEP = S.step;

  var VERDICTS = {
    worth: { code: "worth", label: "Đáng", level: 4, text: "Cả ba kịch bản đều đạt giá vé." },
    lean_worth: { code: "lean_worth", label: "Nghiêng về đáng", level: 3, text: "Đạt giá vé ở kịch bản cơ sở và lạc quan, chưa đạt ở kịch bản thận trọng." },
    lean_not: { code: "lean_not", label: "Nghiêng về không đáng", level: 2, text: "Chỉ đạt giá vé ở kịch bản lạc quan." },
    not_worth: { code: "not_worth", label: "Không đáng", level: 1, text: "Không kịch bản nào đạt giá vé." },
    insufficient: { code: "insufficient", label: "Chưa đủ dữ liệu", level: 0, text: "Thông tin còn thiếu có thể làm đổi kết luận." }
  };
  var BY_PASSED = [VERDICTS.not_worth, VERDICTS.lean_not, VERDICTS.lean_worth, VERDICTS.worth];

  function round5(x) { return Math.max(STEP, Math.floor(x / STEP + 0.5 + 1e-9) * STEP); }

  function portionOf(dish, scenario, precooked) {
    var s = S.scenarios[scenario], price = dish.pricePerKg;
    if (precooked && dish.altPricePerKg) price = dish.altPricePerKg;
    if (price == null || !dish.portionG) return null;
    var buy = dish.portionG * s.portion;
    return { grams: round5(buy * Math.min(1, dish.edibleRatio * s.ratio)), value: (price * s.price * buy) / 1000 };
  }

  function better(score, value, cur) {
    return !cur || score > cur.score + 1e-6 || (Math.abs(score - cur.score) <= 1e-6 && value > cur.value + 1e-6);
  }
  /* Quy hoạch động theo nhóm. best[w] = phương án tốt nhất dùng ĐÚNG w bước 5 g.
     opt: capacity, scenario, precooked, decay, minVeg, starsOf, maxPortions */
  function solve(dishes, opt) {
    var W = Math.floor(opt.capacity / STEP), CAP = Math.floor(S.groupCap / STEP);
    var decay = opt.decay || 1, maxP = opt.maxPortions || S.maxPortions;
    var total = new Array(W + 1); total[0] = { score: 0, value: 0, picks: null };
    D.groups.forEach(function (g) {
      var items = dishes.filter(function (x) { return x.group === g.id; });
      if (!items.length) return;
      var cap = Math.min(W, CAP), part = new Array(cap + 1);
      part[0] = { score: 0, value: 0, picks: null };
      items.forEach(function (dish) {
        var p = portionOf(dish, opt.scenario, opt.precooked);
        if (!p) return;
        var w1 = p.grams / STEP, factor = opt.starsOf ? opt.starsOf(dish) / 3 : 1, next = part.slice(), sc = 0;
        for (var n = 1; n <= maxP; n++) {
          sc += p.value * factor * Math.pow(decay, n - 1);
          for (var w = n * w1; w <= cap; w++) {
            var from = part[w - n * w1];
            if (from && better(from.score + sc, from.value + n * p.value, next[w]))
              next[w] = { score: from.score + sc, value: from.value + n * p.value, picks: { dish: dish, n: n, p: p, prev: from.picks } };
          }
        }
        part = next;
      });
      var merged = new Array(W + 1), min = g.id === "rau" && opt.minVeg ? Math.ceil(opt.minVeg / STEP) : 0;
      for (var a = 0; a <= W; a++) {
        if (!total[a]) continue;
        for (var b = min; b <= cap && a + b <= W; b++) {
          if (!part[b]) continue;
          var s2 = total[a].score + part[b].score, v2 = total[a].value + part[b].value;
          if (better(s2, v2, merged[a + b])) merged[a + b] = { score: s2, value: v2, picks: { join: part[b].picks, prev: total[a].picks } };
        }
      }
      total = merged;
    });
    var best = null, bestW = 0;
    for (var i = 0; i <= W; i++) if (total[i] && better(total[i].score, total[i].value, best)) { best = total[i]; bestW = i; }
    return { best: best, grams: bestW * STEP, table: total };
  }
  function unpack(node) {
    var out = [];
    (function walk(p) {
      if (!p) return;
      if (p.dish) { out.push({ dish: p.dish, portions: p.n, grams: p.n * p.p.grams, value: p.n * p.p.value }); walk(p.prev); }
      else { walk(p.join); walk(p.prev); }
    })(node && node.picks);
    return out.sort(function (a, b) { return b.value - a.value; });
  }

  function modeOf(id) { return D.modes.filter(function (m) { return m.id === id; })[0]; }
  /* Bữa mà một phong cách chọn ở mỗi mức sức ăn: at[w] là bữa có điểm cao nhất trong w bước 5 g.
     Không đủ rau để đạt mức tối thiểu thì bỏ mức đó và đánh dấu short */
  function plans(dishes, rule, o, scenario, capacity) {
    function run(cap, minVeg, short) {
      var at = [], best = null, table = solve(dishes, { capacity: cap, scenario: scenario, precooked: o.precooked, maxPortions: o.maxPortions, decay: rule.decay, minVeg: minVeg,
        starsOf: rule.stars && function (x) { return o.likes.indexOf(x.id) >= 0 ? rule.stars.like : rule.stars.normal; } }).table;
      for (var w = 0; w < table.length; w++) {
        if (table[w] && better(table[w].score, table[w].value, best)) best = { score: table[w].score, value: table[w].value, picks: table[w].picks, grams: w * STEP, short: short };
        at.push(best);
      }
      return at;
    }
    var veg = rule.minVeg && dishes.some(function (x) { return x.group === "rau"; }) ? rule.minVeg : 0, at = run(capacity, veg, !!rule.minVeg && !veg), none = 0;
    while (none < at.length && !at[none]) none++;
    return none ? run((none - 1) * STEP, 0, true).concat(at.slice(none)) : at;
  }
  /* Ba kịch bản của một phong cách, từ 0 g tới capacity. Phong cách có quy tắc riêng chọn món theo điểm, không theo tiền,
     nên có menu mà mức thận trọng lại nhỉnh hơn mức cơ sở. Khi đó nới khoảng ra cho chứa mức cơ sở. Max Value (rule trống) giữ nguyên số tính được */
  function curves(dishes, rule, o, capacity) {
    var ranked = Object.keys(rule).length > 0, low = plans(dishes, rule, o, "low", capacity), base = plans(dishes, rule, o, "base", capacity), high = plans(dishes, rule, o, "high", capacity);
    return { plans: base, value: {
      grams: base.map(function (x, i) { return i * STEP; }), base: base.map(function (x) { return x.value; }),
      low: low.map(function (x, i) { return ranked ? Math.min(x.value, base[i].value) : x.value; }), high: high.map(function (x, i) { return ranked ? Math.max(x.value, base[i].value) : x.value; })
    } };
  }
  function pointAt(value, i) { return { low: value.low[i], base: value.base[i], high: value.high[i] }; }
  function rangeOf(dishes, rule, o) { var v = curves(dishes, rule, o, o.capacity).value; return pointAt(v, v.base.length - 1); }
  /* Lượng ăn nhỏ nhất mà từ đó trở lên luôn đạt giá vé. Với Max Value đây cũng là lần đầu chạm giá vé (BR-23). Phong cách khác đổi món khi sức ăn đổi,
     nên giá trị có thể chạm giá vé rồi tụt xuống; lấy lần chạm đầu sẽ hứa quá sớm. Chờ P-40 */
  function breakEvenOf(values, price) {
    var i = values.length;
    while (i > 0 && values[i - 1] > 0 && values[i - 1] >= price) i--;
    return i < values.length ? i * STEP : null;
  }
  function passedCount(c, price) { return (c.low >= price) + (c.base >= price) + (c.high >= price); }

  /* Xếp món vào A (dùng được), B (chưa xác minh dị ứng), K (nhà hàng không biết), U (thiếu dữ liệu) hoặc loại hẳn */
  function classify(dish, o) {
    if (o.avoid.indexOf(dish.id) >= 0) return { cls: "X", code: "avoid", reason: "Bạn chọn không ăn món này" };
    var hit = o.allergies.filter(function (a) { return dish.allergens[a] === "co"; });
    if (hit.length) return { cls: "X", code: "allergen", reason: "Có chứa chất bạn khai dị ứng: " + hit.map(allergenName).join(", ").toLowerCase() };
    for (var i = 0; i < o.diets.length; i++) {
      var diet = D.diets.filter(function (x) { return x.id === o.diets[i]; })[0];
      if (dish.tags.indexOf(diet.tag) >= 0) return { cls: "X", code: "diet", reason: "Trái với lựa chọn: " + diet.name.toLowerCase() };
      if (!dish.tagsKnown) return { cls: "X", code: "diet_unknown", reason: "Chưa rõ thành phần để đối chiếu chế độ ăn" };
    }
    if (dish.label.status === "suggested") return { cls: "U", code: "label", reason: "Nhãn mô phỏng AI chưa được xác nhận" };
    if (dish.pricePerKg == null || !dish.portionG) return { cls: "U", code: "price", reason: "Chưa có giá hoặc khối lượng tham chiếu" };
    var open = o.allergies.filter(function (a) { return dish.allergens[a] !== "khong_ghi_nhan"; });
    if (open.length) {
      var unknown = open.some(function (a) { return dish.allergens[a] === "khong_biet"; });
      return { cls: unknown ? "K" : "B", code: "unverified", reason: (unknown ? "Nhà hàng không trả lời được về " : "Chưa xác minh với nhà hàng về ") + open.map(allergenName).join(", ").toLowerCase() };
    }
    return { cls: "A", code: "ok", reason: "" };
  }
  function allergenName(id) { var a = D.allergens.filter(function (x) { return x.id === id; })[0]; return a ? a.name : id; }

  /* input: { dishes, price, capacity, allergies, avoid, likes, diets, mode, precooked, maxPortions }
     Kết luận, khoảng giá trị (ceiling), điểm hòa vốn, độ nhạy và đường cong ở kết quả đều thuộc phong cách mode.
     modes[id] có cùng bộ số đó cho từng phong cách, chỉ tính khi được đọc tới. */
  function evaluate(input) {
    var o = {
      dishes: input.dishes, price: input.price, capacity: input.capacity, allergies: input.allergies || [], avoid: input.avoid || [],
      likes: input.likes || [], diets: input.diets || [], mode: input.mode || S.defaultMode, precooked: !!input.precooked, maxPortions: input.maxPortions || S.maxPortions
    };
    var A = [], B = [], K = [], U = [], excluded = [];
    o.dishes.forEach(function (dish) {
      var c = classify(dish, o);
      if (c.cls === "A") A.push(dish); else excluded.push({ dish: dish, cls: c.cls, code: c.code, reason: c.reason });
      if (c.cls === "B") B.push(dish); if (c.cls === "K") K.push(dish); if (c.cls === "U") U.push(dish);
    });

    /* Món đủ dữ liệu có đủ để xét không. Đây là chuyện của thực đơn, không phụ thuộc phong cách ăn */
    var thin = null;
    function tooThin() {
      if (thin == null) {
        thin = "";
        if (U.length) {
          var priced = A.length + B.length, all = priced + U.length, maxFill = 0;
          solve(A, { capacity: o.capacity, scenario: "base", precooked: o.precooked, maxPortions: o.maxPortions }).table.forEach(function (x, w) { if (x) maxFill = w * STEP; });
          if (priced / all < 0.7) thin = "Chỉ " + priced + " trên " + all + " món có đủ giá và khối lượng tham chiếu.";
          else if (maxFill < 0.8 * o.capacity) thin = "Các món đủ dữ liệu chưa lấp được 80% sức ăn bạn chọn.";
        }
      }
      return thin;
    }
    function assess(m) {
      var c = curves(A, m.rule, o, S.curveMax), ix = Math.floor(o.capacity / STEP), range = pointAt(c.value, ix), plan = c.plans[ix], items = unpack(plan);
      var passed = passedCount(range, o.price), reasons = [];
      if (!o.dishes.length) reasons.push("Thực đơn chưa có món nào.");
      else {
        /* Xét cả khi đã đạt cả ba kịch bản: với Max Value thêm món không bao giờ làm giảm giá trị, phong cách khác thì có thể */
        if ((B.length || K.length) && passedCount(rangeOf(A.concat(B, K), m.rule, o), o.price) !== passed) {
          if (B.length) reasons.push(B.length + " món chưa xác minh dị ứng với nhà hàng, và câu trả lời có thể làm đổi kết luận.");
          if (K.length) reasons.push(K.length + " món nhà hàng không trả lời được về thành phần.");
        }
        if (passed < 3 && tooThin()) reasons.push(tooThin());
      }
      var known = !reasons.length;
      return {
        id: m.id, name: m.name, verdict: known ? BY_PASSED[passed] : VERDICTS.insufficient, known: known, reasons: reasons, passed: passed, ceiling: range, curve: c.value,
        near: known && ["low", "base", "high"].some(function (s) { return Math.abs(range[s] / o.price - 1) <= 0.05; }),
        breakEven: { low: breakEvenOf(c.value.low, o.price), base: breakEvenOf(c.value.base, o.price), high: breakEvenOf(c.value.high, o.price) },
        sensitivity: sensitivity(range, o.price, passed),
        items: items, value: plan.value, grams: plan.grams, portions: items.reduce(function (n, x) { return n + x.portions; }, 0), diff: plan.value - o.price,
        warning: plan.short && items.length ? "Không đủ rau để đạt tối thiểu " + m.rule.minVeg + " g." : null
      };
    }
    var modes = {}, done = {};
    D.modes.forEach(function (m) { Object.defineProperty(modes, m.id, { enumerable: true, get: function () { return done[m.id] || (done[m.id] = assess(m)); } }); });
    var on = modes[o.mode];

    return {
      verdict: on.verdict, known: on.known, reasons: on.reasons, near: on.near, passed: on.passed, price: o.price, capacity: o.capacity, mode: o.mode,
      ceiling: on.ceiling, breakEven: on.breakEven, curve: on.curve, sensitivity: on.sensitivity, modes: modes, menu: on,
      /* Có nên mời chọn phong cách không. Khi mọi món còn chờ nhà hàng, lựa chọn vẫn có thể đổi giữa "chưa đủ dữ liệu" và "không đáng" */
      get choosable() { return A.length > 0 || D.modes.some(function (m) { return modes[m.id].verdict !== on.verdict; }); },
      excluded: excluded, unverified: B, unanswered: K, missing: U, eligible: A,
      counts: { total: o.dishes.length, eligible: A.length, unverified: B.length + K.length, missing: U.length }, input: o
    };
  }

  /* Bữa b khác bữa a ở món nào, để giải thích vì sao hai phong cách ra hai kết luận */
  function contrast(a, b) {
    var by = {};
    function add(items, sign) {
      items.forEach(function (x) {
        var y = by[x.dish.id] || (by[x.dish.id] = { dish: x.dish, portions: 0, grams: 0, value: 0 });
        y.portions += sign * x.portions; y.grams += sign * x.grams; y.value += sign * x.value;
      });
    }
    add(a.items, -1); add(b.items, 1);
    var list = Object.keys(by).map(function (k) { return by[k]; });
    return {
      valueGap: SBO.fmt.gap(a.value, b.value),
      less: list.filter(function (x) { return x.portions < 0; }).sort(function (x, y) { return x.value - y.value; }),
      more: list.filter(function (x) { return x.portions > 0; }).sort(function (x, y) { return y.grams - x.grams; })
    };
  }

  /* Mọi giá nguyên liệu cùng đổi bao nhiêu % thì mức kết luận đổi */
  function sensitivity(c, price, passed) {
    var order = [c.high, c.base, c.low];
    var down = passed > 0 ? price / order[passed - 1] - 1 : null, up = passed < 3 && order[passed] > 0 ? price / order[passed] - 1 : null;
    return { downPct: down == null ? null : down * 100, downTo: passed > 0 ? BY_PASSED[passed - 1] : null, upPct: up == null ? null : up * 100, upTo: passed < 3 ? BY_PASSED[passed + 1] : null };
  }

  /* Câu hỏi cho nhà hàng, xếp theo ảnh hưởng. Không đưa ra con số tính trên món chưa xác minh. */
  function questions(result) {
    var o = result.input, rule = modeOf(result.mode).rule, out = [];
    function ifSo(change, dishes) { return rangeOf(dishes || result.eligible, rule, Object.assign({}, o, change)); }
    var gains = result.unverified.map(function (dish) {
      var c = ifSo({}, result.eligible.concat([dish]));
      return { dish: dish, gain: c.base - result.ceiling.base };
    }).sort(function (a, b) { return Math.abs(b.gain) - Math.abs(a.gain); }); /* phong cách khác Max Value có thể giảm khi thêm món */
    var names = o.allergies.map(allergenName).join(", ").toLowerCase();
    gains.slice(0, 3).forEach(function (g) {
      out.push({ id: "al-" + g.dish.id, type: "allergen", dishId: g.dish.id, priority: Math.abs(g.gain) > 1 ? "Cao" : "Thấp", text: "Món " + g.dish.name + " có dùng hoặc chế biến chung với " + names + " không?",
        why: Math.abs(g.gain) > 1 ? "Món này đang bị loại vì chưa xác minh. Câu trả lời có thể làm đổi giá trị tham chiếu." : "Món này đang bị loại vì chưa xác minh." });
    });
    if (gains.length > 3) out.push({ id: "al-rest", type: "allergen", priority: "Thấp", text: "Còn " + (gains.length - 3) + " món khác chưa xác minh " + names + ". Nhà hàng có danh sách thành phần không?", why: "Một danh sách chung nhanh hơn hỏi từng món." });
    if (!o.precooked && result.eligible.some(function (x) { return x.altPricePerKg; })) {
      var c2 = ifSo({ precooked: true }), v2 = BY_PASSED[passedCount(c2, o.price)];
      out.push({ id: "live", type: "quality", priority: result.known && v2.code !== result.verdict.code ? "Cao" : "Trung bình", text: "Ghẹ và cua là hàng sống hay hàng hấp sẵn?",
        why: result.known && v2.code !== result.verdict.code ? "Nếu là hàng hấp sẵn, kết luận đổi thành “" + v2.label + "”." : "Giá hai loại chênh nhau nhiều." });
    }
    if (o.maxPortions > 1 && result.eligible.length) {
      var c3 = ifSo({ maxPortions: 1 }), v3 = BY_PASSED[passedCount(c3, o.price)], ch = result.known && v3.code !== result.verdict.code;
      out.push({ id: "limit", type: "portion", priority: ch ? "Cao" : "Trung bình", text: "Có món nào giới hạn số phần mỗi khách không?", why: ch ? "Nếu mỗi món chỉ được một phần, kết luận đổi thành “" + v3.label + "”." : "Prototype đang giả định tối đa " + o.maxPortions + " phần mỗi món." });
    }
    var noGram = result.missing.filter(function (x) { return !x.portionG; }); /* chỉ hỏi gram ở món thật sự thiếu gram; món thiếu giá hoặc nhãn thì trả lời gram không giúp gì */
    if (noGram.length) out.push({ id: "missing", type: "data", priority: "Trung bình", text: "Một phần " + noGram.slice(0, 2).map(function (x) { return x.name; }).join(", ") + " khoảng bao nhiêu gram?", why: noGram.length + " món chưa được tính vì thiếu khối lượng." });
    out.push({ id: "tax", type: "price", priority: "Thấp", text: "Giá vé đã gồm thuế, phí phục vụ và nước uống chưa?", why: "Mọi so sánh ở đây dùng giá thực trả đã gồm 8% thuế." });
    var rank = { "Cao": 0, "Trung bình": 1, "Thấp": 2 };
    return out.map(function (q, i) { q._i = i; return q; }).sort(function (a, b) { return rank[a.priority] - rank[b.priority] || a._i - b._i; });
  }

  /* So sánh hai hạng vé cùng một hồ sơ và cùng một phong cách ăn. a = Standard, b = Premium */
  function compare(a, b) {
    var dPrice = b.price - a.price, dValue = b.ceiling.base - a.ceiling.base, by = "Tính theo cách ăn “" + modeOf(a.mode).name + "”. ", r = { mode: a.mode, standard: a, premium: b, priceDiff: dPrice, valueDiff: dValue };
    r.valueGap = SBO.fmt.gap(a.ceiling.base, b.ceiling.base); /* chỉ để hiển thị; kết luận dùng số chưa làm tròn */
    var ma = a.ceiling.base - a.price, mb = b.ceiling.base - b.price;
    r.margins = { standard: ma, premium: mb };
    /* Hạng còn món chờ xác minh mà chưa món nào tính được thì cũng chưa so được, dù kết luận về riêng giá vé đã rõ */
    function ready(x) { return x.known && (x.counts.eligible > 0 || x.counts.unverified + x.counts.missing === 0); }
    if (!ready(a) || !ready(b)) {
      r.code = "insufficient"; r.title = "Chưa đủ dữ liệu để so sánh";
      r.text = "Hạng " + [ready(a) ? null : "Standard", ready(b) ? null : "Premium"].filter(Boolean).join(" và ") + " còn thiếu thông tin có thể làm đổi kết luận. Hỏi nhà hàng trước khi so hai hạng.";
    } else if (a.verdict.level <= 2 && b.verdict.level <= 2) {
      r.code = "none"; r.title = "Cả hai hạng đều không đáng với hồ sơ này";
      r.text = by + "Xét riêng giá trị nguyên liệu, không hạng nào đạt giá vé ở kịch bản cơ sở. Bạn có thể cân nhắc gọi món lẻ hoặc chọn nơi khác. Ăn nhiều hơn bình thường không phải là lời giải.";
    } else {
      r.code = mb >= ma ? "premium" : "standard";
      r.title = mb >= ma ? "Nâng lên Premium hợp lý hơn với hồ sơ này" : "Standard hợp lý hơn với hồ sơ này";
      r.text = by + "Premium " + (dPrice >= 0 ? "đắt hơn " : "rẻ hơn ") + SBO.fmt.money(Math.abs(dPrice)) + " và giá trị tham chiếu cơ sở " + (dValue >= 0 ? "cao hơn " : "thấp hơn ") + SBO.fmt.money(Math.abs(r.valueGap)) + ". Đây chỉ là giá trị nguyên liệu, chưa tính phục vụ hay trải nghiệm.";
    }
    return r;
  }

  /* ---- Nhập menu: bộ luật từ khóa, KHÔNG phải AI ---- */
  function plain(s) { return String(s).toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/đ/g, "d"); }
  var RULES = [
    [/\bdua hau\b/, "trang_mieng", "melon", {}], /* xét trước "hau" (hàu) vì bỏ dấu thì trùng */
    [/\b(tom|cua|ghe|tep|be be)\b/, "giap_xac", "prawn", { giap_xac: "co" }],
    [/\b(muc|oc|ngao|ngheu|hau|bach tuoc|so diep)\b/, "nhuyen_the", "squid", { nhuyen_the: "co" }],
    [/\bca (hoi|ngu|trich|basa|qua|thu)\b/, "ca", "salmon", { ca: "co" }],
    [/\b(bo|heo|lon|ga|vit|suon|ba chi|cuu)\b/, "thit", "beef", {}],
    [/\b(ha cao|xiu mai|banh bao|dimsum)\b/, "dimsum", "dimsum", {}],
    [/\b(kem|che|flan|banh ngot|dua hau|trai cay)\b/, "trang_mieng", "icecream", {}],
    [/\b(rau|cai|nam|salad|dau)\b/, "rau", "greens", {}],
    [/\b(com|mi|bun|pho|chao|mien)\b/, "tinh_bot", "rice", {}]
  ];
  function suggestLabel(name) {
    var p = plain(name);
    /* Bộ luật xét chuỗi có dấu trước cho các từ dễ nhầm khi bỏ dấu: "bơ"/"bò", "mì"/"mỉ" */
    if (/bơ/.test(String(name).toLowerCase()) && !/bò/.test(String(name).toLowerCase())) p = p.replace(/\bbo\b/g, "");
    for (var i = 0; i < RULES.length; i++) if (RULES[i][0].test(p)) return { group: RULES[i][1], art: RULES[i][2], allergens: RULES[i][3], matched: true };
    return { group: "rau", art: "plate", allergens: {}, matched: false };
  }
  var uid = 0;
  function newDish(o) {
    var s = suggestLabel(o.name), al = {}, auto = !o.group;
    D.allergens.forEach(function (a) { al[a.id] = s.allergens[a.id] || "chua_ro"; });
    return { id: "user-" + ++uid, name: String(o.name).trim().slice(0, 80), group: o.group || s.group, art: s.art, pricePerKg: o.pricePerKg || null, portionG: o.portionG || 60, portionKind: o.portionG ? "user" : "assumption", edibleRatio: o.edibleRatio || 1,
      priceKind: o.pricePerKg ? "user" : "missing", source: null, confidence: "Thấp", allergens: al, tags: [], tagsKnown: false, desc: "Món bạn thêm trong phiên này.",
      label: { origin: auto ? "ai" : "user", status: auto ? "suggested" : "confirmed", matched: s.matched }, altPricePerKg: null, altNote: null };
  }
  function parseText(text) {
    var rows = [], skipped = [];
    String(text).slice(0, 20000).split(/\r?\n/).forEach(function (line, i) {
      var t = line.trim();
      if (!t) return;
      var isHead = t.length > 3 && t === t.toUpperCase() && /[A-ZÀ-Ỹ]/.test(t), noise = /giảm|giá vé|đăng ký|khuyến mãi|bản quyền|liên hệ|đặt bàn|trang chủ|xem thêm|[<>|@]|https?:/i.test(t);
      if (isHead || noise || t.length < 3 || t.length > 80) skipped.push({ line: i + 1, text: t, reason: isHead ? "Tiêu đề quầy" : "Không giống tên món" });
      else rows.push({ line: i + 1, dish: newDish({ name: t }) });
    });
    return { rows: rows, skipped: skipped, errors: [] };
  }
  function parseCsv(text) {
    var rows = [], errors = [], ids = D.groups.map(function (g) { return g.id; });
    var lines = String(text).slice(0, 20000).replace(/^\ufeff/, "").split(/\r?\n/).map(function (l, i) { return { t: l, n: i + 1 }; }).filter(function (l) { return l.t.trim(); });
    if (!/^ten_mon\s*,\s*nhom\s*,\s*gia_kg\s*,\s*gram_phan\s*$/i.test(lines.length ? lines[0].t : "")) return { rows: rows, skipped: [], errors: [{ line: 1, text: "Dòng đầu phải là: ten_mon,nhom,gia_kg,gram_phan" }] };
    lines.slice(1).forEach(function (l) {
      var c = l.t.split(",").map(function (x) { return x.trim(); }), n = l.n, err = null;
      function num(v, max) { return v === "" || v == null ? null : /^\d+$/.test(v) && +v > 0 && +v <= max ? +v : NaN; }
      var price = num(c[2], 1e7), grams = num(c[3], 2000);
      if (c.length !== 4) err = "Cần đúng 4 cột, dòng này có " + c.length;
      else if (!c[0]) err = "Thiếu tên món (cột ten_mon)";
      else if (ids.indexOf(c[1]) < 0) err = "Nhóm “" + c[1] + "” không có trong danh sách (cột nhom)";
      else if (price !== price) err = "Giá phải là số nguyên dương, đơn vị đồng/kg (cột gia_kg)";
      else if (grams !== grams) err = "Khối lượng phải là số gram từ 1 đến 2000 (cột gram_phan)";
      if (err) errors.push({ line: n, text: err }); else rows.push({ line: n, dish: newDish({ name: c[0], group: c[1], pricePerKg: price, portionG: grams }) });
    });
    return { rows: rows, skipped: [], errors: errors };
  }

  SBO.engine = { VERDICTS: VERDICTS, evaluate: evaluate, contrast: contrast, modeOf: modeOf, compare: compare, questions: questions, solve: solve, portionOf: portionOf, classify: classify, allergenName: allergenName, suggestLabel: suggestLabel, newDish: newDish, parseText: parseText, parseCsv: parseCsv, plain: plain };
})();
