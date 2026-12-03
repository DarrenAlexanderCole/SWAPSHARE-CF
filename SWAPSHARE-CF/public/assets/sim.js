/* SWAP Simulator — animated episode explainer + mock Offer/Bid round (D3 v7).
   Sample cohort and bids are fictional. Award rules follow the SWAP Hub User Guide:
   higher bids are more likely to win, the winner pays its bid, and no one is awarded
   more than its credit balance plus credits it earns in the same episode. */
(function () {
  "use strict";
  if (!window.d3) return;
  var d3 = window.d3;
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var GREEN = "#8dc24b";

  /* ------------------------------------------------------------ sample data */
  var ORGS = [
    { id: "you", name: "Your Nonprofit", short: "You", bal: 80 },
    { id: "harbor", name: "Harbor Food Pantry", short: "Harbor", bal: 110 },
    { id: "northside", name: "Northside Youth Arts", short: "Northside", bal: 70 },
    { id: "riverbend", name: "Riverbend Housing Network", short: "Riverbend", bal: 95 },
    { id: "elm", name: "Elm Street Literacy", short: "Elm St", bal: 45 },
    { id: "tools", name: "Community Tool Library", short: "Tool Library", bal: 60 },
    { id: "westgate", name: "Westgate Senior Center", short: "Westgate", bal: 85 }
  ];
  var OFFERS = [
    { id: "van", org: "harbor", name: "Cargo van + driver", detail: "One day, local runs", ask: 28 },
    { id: "room", org: "riverbend", name: "Conference room", detail: "Saturdays, seats 20", ask: 12 },
    { id: "grant", org: "northside", name: "Grant-writing review", detail: "3 hours with a senior writer", ask: 22 },
    { id: "copier", org: "elm", name: "Color copier", detail: "Up to 500 pages, paper included", ask: 8 },
    { id: "front", org: "westgate", name: "Front-desk coverage", detail: "Tuesday afternoons, 4 hours", ask: 18 },
    { id: "kitchen", org: "westgate", name: "Commercial kitchen", detail: "One evening", ask: 20 },
    { id: "crew", org: "harbor", name: "Volunteer crew", detail: "6 people, 4 hours", ask: 16 },
    { id: "toolset", org: "tools", name: "Event tool kit", detail: "Ladders, drills, extension cords · 1 week", ask: 10 },
    { id: "design", org: "northside", name: "Flyer & social design", detail: "One campaign, 2 revisions", ask: 14 },
    { id: "tables", org: "you", name: "Event tables & chairs", detail: "10 tables, 60 chairs · one weekend", ask: 10, mine: true }
  ];
  // other nonprofits' sealed bids (offer id -> {org: bid})
  var BIDS = {
    van: { elm: 36, riverbend: 31, westgate: 30 },
    room: { harbor: 17, elm: 15, northside: 14 },
    grant: { elm: 30, tools: 26, westgate: 24 },
    copier: { northside: 11, riverbend: 10 },
    front: { tools: 21 },
    kitchen: { harbor: 26, northside: 23 },
    crew: { riverbend: 22, tools: 20, westgate: 19 },
    toolset: { westgate: 14, harbor: 13 },
    design: { riverbend: 19, tools: 17, harbor: 15 },
    tables: { northside: 16, riverbend: 14, westgate: 13, elm: 12 }
  };
  var org = {}; ORGS.forEach(function (o) { org[o.id] = o; });

  /* ------------------------------------------------------------ 1. explainer */
  (function explainer() {
    var svg = d3.select(".ex-svg"); if (svg.empty()) return;
    var steps = d3.selectAll(".ex-steps li"), fill = d3.select(".ex-track i"), cap = d3.select(".ex-cap");
    var CAPS = [
      "Nonprofits confirm they’re taking part in this cycle.",
      "Offer round: each posts what it has — staff time, space, equipment — with an ask value.",
      "Bid round: each bids credits on what it needs. Bids are sealed.",
      "Exchange results: resources go one way, credits the other, so the whole network gains."
    ];
    var cx = 450, cy = 192, R = 140, N = 6, STEP = 3800;
    var nodes = d3.range(N).map(function (i) {
      var a = -Math.PI / 2 + i * 2 * Math.PI / N;
      return { i: i, x: cx + Math.cos(a) * R * 2.15, y: cy + Math.sin(a) * R };
    });
    var label = ["Harbor", "Northside", "Riverbend", "Elm St", "Tool Library", "Westgate"];
    // chip i is offered by node i and won by node win[i]
    var win = [3, 4, 0, 5, 1, 2];
    var chips = nodes.map(function (n, i) {
      var a = -Math.PI / 2 + i * 2 * Math.PI / N + 0.4;
      return { from: i, to: win[i], mx: cx + Math.cos(a) * 58, my: cy + Math.sin(a) * 30 };
    });
    // on narrow screens, crop the empty sides so labels stay readable
    function fitEx() { svg.attr("viewBox", svg.node().getBoundingClientRect().width < 640 ? "120 20 660 360" : "0 0 900 390"); }
    fitEx(); window.addEventListener("resize", fitEx);
    var g = svg.append("g");
    g.append("ellipse").attr("cx", cx).attr("cy", cy).attr("rx", 105).attr("ry", 58).attr("class", "ex-market");
    g.append("text").attr("x", cx).attr("y", cy + 5).attr("class", "ex-mlabel").text("SWAP market");
    var lines = g.append("g"), dots = g.append("g"), chipG = g.append("g");
    var nodeG = g.append("g").selectAll("g").data(nodes).join("g").attr("transform", function (d) { return "translate(" + d.x + "," + d.y + ")"; });
    nodeG.append("circle").attr("class", "ex-halo").attr("r", 30);
    nodeG.append("circle").attr("class", "ex-node").attr("r", 22);
    nodeG.append("text").attr("class", "ex-nlabel").attr("y", 46).text(function (d) { return label[d.i]; });
    var ease = d3.easeCubicInOut, lastStep = -1;

    function frame(t) {
      var k = (t % (STEP * 4)) / STEP, step = Math.floor(k), p = k - step;
      if (step !== lastStep) {
        steps.classed("on", function () { return +this.getAttribute("data-step") === step; });
        cap.text(CAPS[step]); lastStep = step;
      }
      fill.style("width", (k / 4 * 100) + "%");
      // node glow: participation confirms one by one
      nodeG.select(".ex-halo").attr("opacity", function (d) {
        if (step === 0) return Math.max(0, Math.min(1, p * 1.6 - d.i * 0.14)) * 0.9;
        return 0.35;
      });
      nodeG.select(".ex-node").classed("got", function (d) { return step === 3 && p > 0.62 && p < 0.96; });
      // offer chips
      var chipPos = chips.map(function (c) {
        var a = nodes[c.from], b = nodes[c.to], x, y, o = 1, col = GREEN;
        if (step === 0) { x = a.x; y = a.y; o = 0; }
        else if (step === 1) { var q = ease(Math.max(0, Math.min(1, p * 1.5 - c.from * 0.08))); x = a.x + (c.mx - a.x) * q; y = a.y + (c.my - a.y) * q; o = q > 0 ? 1 : 0; }
        else if (step === 2) { x = c.mx; y = c.my; }
        else { var r = ease(Math.min(1, p * 1.6)), tx = b.x + 20, ty = b.y - 20; x = c.mx + (tx - c.mx) * r; y = c.my + (ty - c.my) * r; o = 1 - Math.max(0, p - 0.93) * 14; }
        return { x: x, y: y, o: o, c: c, col: col };
      });
      chipG.selectAll("rect").data(chipPos).join("rect").attr("class", "ex-chip")
        .attr("width", 16).attr("height", 16).attr("rx", 4)
        .attr("x", function (d) { return d.x - 8; }).attr("y", function (d) { return d.y - 8; })
        .attr("opacity", function (d) { return d.o; });
      // bids: dashed lines from bidders to chips, gently flickering
      var bidLines = [];
      if (step === 2) chips.forEach(function (c, i) {
        [c.to, (c.to + 2) % N].forEach(function (b, j) {
          if (b === c.from) return;
          bidLines.push({ a: nodes[b], c: c, o: Math.max(0, Math.min(1, p * 2 - j * 0.3 - i * 0.05)) * (0.55 + 0.25 * Math.sin(t / 300 + i)), win: j === 0 });
        });
      });
      lines.selectAll("line").data(bidLines).join("line").attr("class", function (d) { return "ex-bid" + (d.win ? " win" : ""); })
        .attr("x1", function (d) { return d.a.x; }).attr("y1", function (d) { return d.a.y; })
        .attr("x2", function (d) { return d.c.mx; }).attr("y2", function (d) { return d.c.my; })
        .attr("opacity", function (d) { return d.o; });
      // credits travel back from winner to offerer
      var credits = [];
      if (step === 3) chips.forEach(function (c) {
        var r = ease(Math.max(0, Math.min(1, (p - 0.15) * 1.4))), a = nodes[c.to], b = nodes[c.from];
        credits.push({ x: a.x + (b.x - a.x) * r, y: a.y + (b.y - a.y) * r, o: r > 0 && r < 1 ? 1 : 0 });
      });
      dots.selectAll("circle").data(credits).join("circle").attr("class", "ex-credit").attr("r", 6)
        .attr("cx", function (d) { return d.x; }).attr("cy", function (d) { return d.y; }).attr("opacity", function (d) { return d.o; });
    }
    if (reduce) { frame(STEP * 3 + STEP * 0.6); return; }
    var timer = null;
    new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (e.isIntersecting && !timer) timer = d3.timer(frame);
        else if (!e.isIntersecting && timer) { timer.stop(); timer = null; }
      });
    }).observe(svg.node());
  })();

  /* ------------------------------------------------------------ 2. offer + bid round */
  var rowsEl = document.getElementById("sim-rows"); if (!rowsEl) return;
  var myBids = {};
  var askInput = document.getElementById("sim-ask"), askOut = document.getElementById("sim-ask-out");
  var mine = OFFERS.filter(function (o) { return o.mine; })[0];

  var rows = d3.select(rowsEl).selectAll(".sim-row").data(OFFERS.filter(function (o) { return !o.mine; })).join("div").attr("class", "sim-row");
  var info = rows.append("div").attr("class", "sim-ri");
  info.append("b").text(function (d) { return d.name; });
  info.append("span").text(function (d) { return d.detail + " · " + org[d.org].name; });
  var askCol = rows.append("div").attr("class", "sim-rask");
  askCol.append("small").text("Ask");
  askCol.append("b").text(function (d) { return d.ask; });
  var bidCol = rows.append("label").attr("class", "sim-rbid");
  bidCol.append("small").text("Your bid");
  bidCol.append("input").attr("type", "number").attr("inputmode", "numeric").attr("placeholder", "—")
    .attr("min", function (d) { return d.ask + 1; }).attr("max", 99).attr("step", 1)
    .attr("aria-label", function (d) { return "Your bid for " + d.name + ", ask " + d.ask; })
    .on("input", function (e, d) {
      var v = parseInt(this.value, 10);
      if (isNaN(v) || v <= 0) delete myBids[d.id]; else myBids[d.id] = v;
      var bad = !isNaN(v) && v > 0 && v <= d.ask;
      d3.select(this.parentNode.parentNode).classed("bad", bad).classed("bid", !bad && !!myBids[d.id]);
      meter();
    });
  rows.append("p").attr("class", "sim-rerr").text(function (d) { return "Bids must be higher than the ask (" + d.ask + ")."; });

  function validBids() {
    var out = {};
    OFFERS.forEach(function (o) { var v = myBids[o.id]; if (v && v > o.ask) out[o.id] = v; });
    return out;
  }
  function meter() {
    var b = validBids(), total = d3.sum(Object.keys(b), function (k) { return b[k]; });
    var cap = org.you.bal;
    d3.select("#sim-total").text(total);
    d3.select("#sim-meter-fill").style("width", Math.min(100, total / cap * 100) + "%").classed("over", total > cap);
    d3.select("#sim-meter-note").text(total > cap
      ? "You’ve bid more than your balance. That’s allowed, but you may not win everything: awards are limited to your balance plus credits you earn."
      : "You can only be awarded what you can afford: your balance plus credits you earn this episode.");
  }
  askInput.addEventListener("input", function () { mine.ask = +askInput.value; askOut.textContent = askInput.value; });
  d3.select("#sim-balance").text(org.you.bal); d3.select("#sim-cap").text(org.you.bal);

  document.getElementById("sim-reset").addEventListener("click", function () {
    myBids = {}; rows.classed("bad", false).classed("bid", false).select("input").property("value", ""); meter();
  });

  /* ------------------------------------------------------------ 3. the exchange */
  function runExchange() {
    var bids = {};
    OFFERS.forEach(function (o) {
      var list = [];
      var others = BIDS[o.id] || {};
      Object.keys(others).forEach(function (k) { if (others[k] > o.ask) list.push({ org: k, bid: others[k] }); });
      var mb = validBids()[o.id]; if (mb) list.push({ org: "you", bid: mb });
      list.sort(function (a, b) { return b.bid - a.bid || (a.org === "you" ? -1 : 1); });
      bids[o.id] = list;
    });
    // start: every offer goes to its highest bid
    var pick = {}; OFFERS.forEach(function (o) { pick[o.id] = bids[o.id].length ? 0 : -1; });
    var bumps = [];
    function award(o) { var i = pick[o.id]; return i >= 0 && i < bids[o.id].length ? bids[o.id][i] : null; }
    // enforce: spend <= balance + earned; anyone over budget gives up its most expensive award to the next bid
    for (var guard = 0; guard < 200; guard++) {
      var spend = {}, earn = {};
      ORGS.forEach(function (x) { spend[x.id] = 0; earn[x.id] = 0; });
      OFFERS.forEach(function (o) { var a = award(o); if (a) { spend[a.org] += a.bid; earn[o.org] += a.bid; } });
      var over = ORGS.filter(function (x) { return spend[x.id] > x.bal + earn[x.id]; })[0];
      if (!over) break;
      var mineWins = OFFERS.filter(function (o) { var a = award(o); return a && a.org === over.id; })
        .sort(function (a, b) { return award(a).bid - award(b).bid; });
      var drop = mineWins[mineWins.length - 1]; // give up the most expensive award first
      bumps.push({ org: over.id, offer: drop, bid: award(drop).bid, short: spend[over.id] - (over.bal + earn[over.id]) });
      pick[drop.id] += 1;
    }
    var result = OFFERS.map(function (o) {
      var a = award(o), top = bids[o.id][0];
      return { offer: o, winner: a ? a.org : null, price: a ? a.bid : 0, top: top || null };
    });
    var after = {}; ORGS.forEach(function (x) { after[x.id] = x.bal; });
    result.forEach(function (r) { if (r.winner) { after[r.winner] -= r.price; after[r.offer.org] += r.price; } });
    return { result: result, after: after, bumps: bumps, bids: bids };
  }

  /* ------------------------------------------------------------ 4. results */
  var netSvg = d3.select(".sim-net"), barSvg = d3.select(".sim-bars"), last = null;
  var NW = 760, NH = 520, ncx = NW / 2, ncy = NH / 2 + 6, NR = 190;
  var npos = {};
  ORGS.forEach(function (o, i) {
    var a = -Math.PI / 2 + i * 2 * Math.PI / ORGS.length;
    npos[o.id] = { x: ncx + Math.cos(a) * NR * 1.45, y: ncy + Math.sin(a) * NR };
  });
  function arc(a, b, bend) {
    var mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2, dx = b.x - a.x, dy = b.y - a.y;
    var qx = mx - dy * bend, qy = my + dx * bend;
    return "M" + a.x + "," + a.y + "Q" + qx + "," + qy + " " + b.x + "," + b.y;
  }

  function drawNetwork(res) {
    netSvg.selectAll("*").remove();
    netSvg.attr("viewBox", netSvg.node().getBoundingClientRect().width < 640 ? "20 25 720 490" : "0 0 760 520");
    var linkG = netSvg.append("g"), flowG = netSvg.append("g"), nodeG = netSvg.append("g");
    var ex = res.result.filter(function (r) { return r.winner; });
    var links = linkG.selectAll("path").data(ex).join("path").attr("class", function (d) { return "sn-link" + (d.winner === "you" || d.offer.org === "you" ? " mine" : ""); })
      .attr("d", function (d) { return arc(npos[d.offer.org], npos[d.winner], 0.18); });
    links.each(function () { var L = this.getTotalLength(); d3.select(this).attr("stroke-dasharray", L).attr("stroke-dashoffset", L); });
    var n = nodeG.selectAll("g").data(ORGS).join("g").attr("class", function (d) { return "sn-node" + (d.id === "you" ? " you" : ""); })
      .attr("transform", function (d) { return "translate(" + npos[d.id].x + "," + npos[d.id].y + ")"; });
    n.append("circle").attr("r", 34);
    n.append("text").attr("class", "sn-name").attr("y", 54).text(function (d) { return d.short; });
    var val = n.append("text").attr("class", "sn-val").attr("y", 6).text(function (d) { return d.bal; });
    n.append("text").attr("class", "sn-unit").attr("y", 20).text("credits");

    var dur = reduce ? 0 : 1100, gap = reduce ? 0 : 520;
    ex.forEach(function (d, i) {
      var path = links.filter(function (x) { return x === d; }), el = path.node(), L = el.getTotalLength();
      path.transition().delay(i * gap).duration(dur).attr("stroke-dashoffset", 0);
      var back = arc(npos[d.winner], npos[d.offer.org], 0.18);
      var bpath = flowG.append("path").attr("d", back).attr("fill", "none").attr("stroke", "none").node(), BL = bpath.getTotalLength();
      var res1 = flowG.append("rect").attr("class", "sn-res").attr("width", 14).attr("height", 14).attr("rx", 3).attr("x", -7).attr("y", -7).attr("opacity", 0);
      var cred = flowG.append("circle").attr("class", "sn-cred").attr("r", 7).attr("opacity", 0);
      var tag = flowG.append("text").attr("class", "sn-tag").attr("opacity", 0).text(d.price);
      function along(node, len) { return function (t) { var p = node.getPointAtLength(t * len); return "translate(" + p.x + "," + p.y + ")"; }; }
      res1.transition().delay(i * gap).duration(0).attr("opacity", 1)
        .transition().duration(dur).ease(d3.easeCubicInOut).attrTween("transform", function () { return along(el, L); })
        .transition().duration(250).attr("opacity", 0);
      cred.transition().delay(i * gap + dur * 0.35).duration(0).attr("opacity", 1)
        .transition().duration(dur).ease(d3.easeCubicInOut).attrTween("transform", function () { return along(bpath, BL); })
        .transition().duration(250).attr("opacity", 0);
      var mid = el.getPointAtLength(L / 2);
      tag.attr("x", mid.x).attr("y", mid.y - 8).transition().delay(i * gap + dur).duration(400).attr("opacity", 1);
    });
    // count balances to their new values once the flows finish
    val.transition().delay(ex.length * gap + dur).duration(reduce ? 0 : 900)
      .tween("text", function (d) { var i = d3.interpolateRound(d.bal, res.after[d.id]), s = d3.select(this); return function (t) { s.text(i(t)); }; });
    n.filter(function (d) { return res.after[d.id] !== d.bal; }).select("circle")
      .transition().delay(ex.length * gap + dur).duration(600).attr("r", 38).transition().duration(400).attr("r", 34);
  }

  function drawBars(res) {
    barSvg.selectAll("*").remove();
    var M = { t: 18, r: 16, b: 46, l: 40 }, W = 760 - M.l - M.r, H = 300 - M.t - M.b;
    var g = barSvg.append("g").attr("transform", "translate(" + M.l + "," + M.t + ")");
    var x0 = d3.scaleBand().domain(ORGS.map(function (o) { return o.id; })).range([0, W]).padding(0.28);
    var x1 = d3.scaleBand().domain(["before", "after"]).range([0, x0.bandwidth()]).padding(0.12);
    var max = d3.max(ORGS, function (o) { return Math.max(o.bal, res.after[o.id]); });
    var y = d3.scaleLinear().domain([0, max * 1.1]).nice().range([H, 0]);
    g.append("g").attr("class", "sb-grid").call(d3.axisLeft(y).ticks(5).tickSize(-W).tickFormat(d3.format("d"))).call(function (s) { s.select(".domain").remove(); });
    g.append("g").attr("class", "sb-x").attr("transform", "translate(0," + H + ")")
      .call(d3.axisBottom(x0).tickFormat(function (id) { return org[id].short; }).tickSize(0)).call(function (s) { s.select(".domain").remove(); s.selectAll("text").attr("dy", "1.2em"); });
    var grp = g.selectAll(".sb-g").data(ORGS).join("g").attr("transform", function (o) { return "translate(" + x0(o.id) + ",0)"; });
    ["before", "after"].forEach(function (k) {
      grp.append("rect").attr("class", "sb-" + k)
        .classed("you", function (o) { return o.id === "you"; })
        .attr("x", x1(k)).attr("width", x1.bandwidth()).attr("y", H).attr("height", 0).attr("rx", 3)
        .transition().delay(k === "after" ? 350 : 0).duration(reduce ? 0 : 800)
        .attr("y", function (o) { return y(k === "before" ? o.bal : res.after[o.id]); })
        .attr("height", function (o) { return H - y(k === "before" ? o.bal : res.after[o.id]); });
      grp.append("text").attr("class", "sb-num").attr("x", x1(k) + x1.bandwidth() / 2)
        .attr("y", function (o) { return y(k === "before" ? o.bal : res.after[o.id]) - 5; })
        .text(function (o) { return k === "before" ? o.bal : res.after[o.id]; }).attr("opacity", 0)
        .transition().delay(k === "after" ? 1100 : 800).attr("opacity", 1);
    });
    var lg = barSvg.append("g").attr("transform", "translate(" + (M.l + W - 170) + ",4)");
    [["before", "Before"], ["after", "After"]].forEach(function (e, i) {
      lg.append("rect").attr("class", "sb-" + e[0]).attr("x", i * 90).attr("y", 0).attr("width", 12).attr("height", 12).attr("rx", 2);
      lg.append("text").attr("class", "sb-lg").attr("x", i * 90 + 18).attr("y", 10).text(e[1]);
    });
  }

  function list(el, items, empty) {
    var box = d3.select(el); box.selectAll("*").remove();
    if (!items.length) { box.append("p").attr("class", "muted").text(empty); return; }
    var r = box.selectAll(".sim-li").data(items).join("div").attr("class", "sim-li");
    r.append("div").html(function (d) { return "<b>" + d.a + "</b><span>" + d.b + "</span>"; });
    r.append("strong").attr("class", function (d) { return d.cls; }).text(function (d) { return d.c; });
  }

  function showResults(res) {
    var sec = document.getElementById("sim-results"); sec.hidden = false;
    var ex = res.result.filter(function (r) { return r.winner; });
    var benefit = d3.sum(ex, function (r) { return r.price - r.offer.ask; });
    var recv = ex.filter(function (r) { return r.winner === "you"; }), give = ex.filter(function (r) { return r.offer.org === "you"; });
    d3.select("#sim-summary").text(ex.length + " of " + OFFERS.length + " offers changed hands this episode, " + d3.sum(ex, function (r) { return r.price; }) +
      " credits moved, and bids beat asks by " + benefit + " credits in total: value the network created by sharing.");
    list("#sim-recv", recv.map(function (r) { return { a: r.offer.name, b: "From " + org[r.offer.org].name, c: "−" + r.price, cls: "spent" }; }),
      Object.keys(validBids()).length ? "None this time: another nonprofit bid higher, or the bids didn’t fit the budgets." : "You didn’t place any bids. Try bidding on something you need.");
    list("#sim-give", give.map(function (r) { return { a: r.offer.name, b: "To " + org[r.winner].name, c: "+" + r.price, cls: "earned" }; }),
      "No one bid above your ask of " + mine.ask + ". Try a lower ask.");
    // explain anything surprising
    var why = [];
    res.bumps.forEach(function (b) {
      var nowWin = res.result.filter(function (r) { return r.offer === b.offer; })[0];
      why.push("<li><b>" + org[b.org].name + "</b> bid highest for the " + b.offer.name.toLowerCase() + " (" + b.bid + "), but couldn’t afford all its wins with its balance plus incoming credits, so it " +
        (nowWin.winner ? "went to <b>" + org[nowWin.winner].name + "</b> at " + nowWin.price + "." : "went unclaimed this round.") + "</li>");
    });
    res.result.forEach(function (r) { if (!r.winner) why.push("<li>The " + r.offer.name.toLowerCase() + " got no bid above its ask of " + r.offer.ask + ", so it stays with " + org[r.offer.org].name + ".</li>"); });
    var lost = res.result.filter(function (r) { return validBids()[r.offer.id] && r.winner !== "you"; });
    lost.forEach(function (r) { if (r.winner) why.push("<li>Your bid of " + validBids()[r.offer.id] + " for the " + r.offer.name.toLowerCase() + " lost to " + org[r.winner].name + " at " + r.price + ".</li>"); });
    d3.select("#sim-why").html("<h3>Why it came out this way</h3>" + (why.length ? "<ul>" + why.join("") + "</ul>" : "<p class='muted'>Every offer went to its highest bid, and everyone could afford what they won.</p>"));
    drawNetwork(res); drawBars(res);
    sec.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "start" });
  }

  document.getElementById("sim-run").addEventListener("click", function () { last = runExchange(); showResults(last); });
  document.getElementById("sim-replay").addEventListener("click", function () { if (last) { drawNetwork(last); drawBars(last); } });
  meter();
  window.SwapSim = { run: runExchange, orgs: ORGS, offers: OFFERS }; // handy for testing
})();
