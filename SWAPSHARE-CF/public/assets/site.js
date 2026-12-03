/* SWAP — site interactions. No dependencies. */
(function () {
  "use strict";
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* Mobile menu */
  var toggle = document.querySelector(".menu-toggle");
  var nav = document.getElementById("nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  /* Reveal on scroll */
  var reveals = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
      });
    }, { threshold: 0.12, rootMargin: "0px 0px -40px 0px" });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add("in"); });
  }

  /* Count-up stats: <span data-count="1.8" data-prefix="$" data-suffix="M" data-decimals="1"> */
  var counters = document.querySelectorAll("[data-count]");
  function runCount(el) {
    var target = parseFloat(el.getAttribute("data-count"));
    var dec = parseInt(el.getAttribute("data-decimals") || "0", 10);
    var pre = el.getAttribute("data-prefix") || "", suf = el.getAttribute("data-suffix") || "";
    if (reduce) { el.textContent = pre + target.toFixed(dec) + suf; return; }
    var start = null, dur = 1400;
    function step(t) {
      if (!start) start = t;
      var p = Math.min((t - start) / dur, 1), eased = 1 - Math.pow(1 - p, 3);
      el.textContent = pre + (target * eased).toFixed(dec) + suf;
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }
  if (counters.length && "IntersectionObserver" in window) {
    var co = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { runCount(e.target); co.unobserve(e.target); } });
    }, { threshold: 0.5 });
    counters.forEach(function (c) { co.observe(c); });
  }

  /* Node-network canvases: <canvas class="net" data-tone="light|dark"> */
  function Network(canvas) {
    var ctx = canvas.getContext("2d");
    var dark = canvas.getAttribute("data-tone") === "dark";
    var density = parseFloat(canvas.getAttribute("data-density") || "1");
    var nodes = [], w = 0, h = 0, dpr = Math.min(window.devicePixelRatio || 1, 2), running = false, mouse = null;
    var lineCol = dark ? "141,194,75" : "42,93,150";
    var dotCol = dark ? "141,194,75" : "15,42,71";
    function size() {
      var r = canvas.getBoundingClientRect();
      w = r.width; h = r.height;
      canvas.width = w * dpr; canvas.height = h * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      var count = Math.round(Math.min(90, (w * h) / 16000) * density);
      nodes = [];
      for (var i = 0; i < count; i++) {
        nodes.push({ x: Math.random() * w, y: Math.random() * h, vx: (Math.random() - .5) * .35, vy: (Math.random() - .5) * .35, r: 1.2 + Math.random() * 2.2, hub: Math.random() < .08 });
      }
    }
    function draw() {
      ctx.clearRect(0, 0, w, h);
      var max = 140;
      for (var i = 0; i < nodes.length; i++) {
        var a = nodes[i];
        if (!reduce) {
          a.x += a.vx; a.y += a.vy;
          if (a.x < 0 || a.x > w) a.vx *= -1;
          if (a.y < 0 || a.y > h) a.vy *= -1;
        }
        for (var j = i + 1; j < nodes.length; j++) {
          var b = nodes[j], dx = a.x - b.x, dy = a.y - b.y, d = Math.sqrt(dx * dx + dy * dy);
          if (d < max) {
            ctx.strokeStyle = "rgba(" + lineCol + "," + (0.28 * (1 - d / max)) + ")";
            ctx.lineWidth = 1;
            ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
          }
        }
        if (mouse) {
          var mx = a.x - mouse.x, my = a.y - mouse.y, md = Math.sqrt(mx * mx + my * my);
          if (md < 180) {
            ctx.strokeStyle = "rgba(141,194,75," + (0.5 * (1 - md / 180)) + ")";
            ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(mouse.x, mouse.y); ctx.stroke();
          }
        }
        ctx.fillStyle = a.hub ? "rgba(141,194,75,.9)" : "rgba(" + dotCol + ",.55)";
        ctx.beginPath(); ctx.arc(a.x, a.y, a.hub ? a.r + 2 : a.r, 0, Math.PI * 2); ctx.fill();
      }
      if (running && !reduce) requestAnimationFrame(draw);
    }
    size();
    window.addEventListener("resize", function () { size(); if (!running) draw(); });
    var host = canvas.parentElement;
    host.addEventListener("pointermove", function (e) { var r = canvas.getBoundingClientRect(); mouse = { x: e.clientX - r.left, y: e.clientY - r.top }; });
    host.addEventListener("pointerleave", function () { mouse = null; });
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          var was = running; running = e.isIntersecting;
          if (running && !was) draw();
        });
      }).observe(canvas);
    } else { running = true; draw(); }
    if (reduce) draw();
  }
  document.querySelectorAll("canvas.net").forEach(function (c) { Network(c); });

  /* Modal bios: buttons with data-modal="id of <template>" */
  var modal = document.getElementById("modal");
  if (modal) {
    var slot = modal.querySelector(".slot");
    document.addEventListener("click", function (e) {
      var btn = e.target.closest("[data-modal]");
      if (!btn) return;
      var tpl = document.getElementById(btn.getAttribute("data-modal"));
      if (!tpl) return;
      slot.innerHTML = "";
      slot.appendChild(tpl.content.cloneNode(true));
      modal.showModal();
      modal.scrollTop = 0;
    });
    modal.querySelector(".close").addEventListener("click", function () { modal.close(); });
    modal.addEventListener("click", function (e) { if (e.target === modal) modal.close(); });
  }

  /* Lightbox for gallery images */
  var lb = document.getElementById("lightbox");
  if (lb) {
    var lbImg = lb.querySelector("img"), lbCap = lb.querySelector("p");
    document.querySelectorAll("[data-zoom] img").forEach(function (img) {
      img.parentElement.setAttribute("tabindex", "0");
      function open() { lbImg.src = img.currentSrc || img.src; lbImg.alt = img.alt; lbCap.textContent = img.alt; lb.showModal(); }
      img.parentElement.addEventListener("click", open);
      img.parentElement.addEventListener("keydown", function (e) { if (e.key === "Enter") open(); });
    });
    lb.addEventListener("click", function () { lb.close(); });
  }

  /* Filter chips: <div class="filters" data-target="#people"> <button data-filter="wpi"> ; items have data-group="wpi rpi" */
  document.querySelectorAll(".filters").forEach(function (bar) {
    var items = document.querySelectorAll(bar.getAttribute("data-target") + " [data-group]");
    bar.addEventListener("click", function (e) {
      var b = e.target.closest("[data-filter]");
      if (!b) return;
      bar.querySelectorAll("[data-filter]").forEach(function (x) { x.setAttribute("aria-selected", x === b ? "true" : "false"); });
      var f = b.getAttribute("data-filter");
      items.forEach(function (it) { it.hidden = !(f === "all" || it.getAttribute("data-group").split(" ").indexOf(f) > -1); });
    });
  });

  /* Tabs (Glossary / FAQ) */
  document.querySelectorAll("[role=tablist]").forEach(function (list) {
    list.addEventListener("click", function (e) {
      var t = e.target.closest("[role=tab]");
      if (!t) return;
      list.querySelectorAll("[role=tab]").forEach(function (x) {
        var on = x === t;
        x.setAttribute("aria-selected", on ? "true" : "false");
        document.getElementById(x.getAttribute("aria-controls")).hidden = !on;
      });
    });
  });

  /* Live search across glossary terms and FAQ questions */
  var search = document.getElementById("ref-search");
  if (search) {
    search.addEventListener("input", function () {
      var q = search.value.trim().toLowerCase();
      document.querySelectorAll("[data-searchable]").forEach(function (panel) {
        var shown = 0;
        panel.querySelectorAll("[data-item]").forEach(function (it) {
          var hit = !q || it.textContent.toLowerCase().indexOf(q) > -1;
          it.hidden = !hit; if (hit) shown++;
          if (q && hit && it.tagName === "DETAILS") it.open = true;
        });
        var empty = panel.querySelector(".empty");
        if (empty) empty.hidden = shown > 0;
      });
    });
  }

  /* In-page PDF preview toggles */
  document.querySelectorAll("[data-preview]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var v = document.getElementById(btn.getAttribute("data-preview"));
      var open = v.hidden;
      if (open && !v.querySelector("object")) {
        var o = document.createElement("object");
        o.type = "application/pdf"; o.data = v.getAttribute("data-src");
        o.setAttribute("aria-label", btn.getAttribute("data-title") || "Document preview");
        o.innerHTML = '<p style="padding:1.5rem">Your browser can’t show the preview here. <a href="' + v.getAttribute("data-src") + '" target="_blank" rel="noopener">Open the document</a>.</p>';
        v.appendChild(o);
      }
      v.hidden = !open;
      btn.textContent = open ? "Hide preview" : "Preview";
      btn.setAttribute("aria-expanded", open ? "true" : "false");
    });
  });

  /* Media Center video player: any [data-play="<vimeo id>"] opens #player */
  var player = document.getElementById("player");
  if (player) {
    var frame = player.querySelector(".pl-frame");
    function play(id, title, sub) {
      frame.innerHTML = '<iframe src="https://player.vimeo.com/video/' + encodeURIComponent(id) +
        '?autoplay=1&dnt=1&title=0&byline=0&portrait=0&color=8dc24b" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen title="' +
        title.replace(/"/g, "&quot;") + '"></iframe>';
      player.querySelector(".pl-title").textContent = title;
      player.querySelector(".pl-sub").textContent = sub || "";
      player.querySelectorAll(".un").forEach(function (u) { u.setAttribute("aria-current", u.getAttribute("data-play") === id ? "true" : "false"); });
      if (!player.open) player.showModal();
    }
    document.addEventListener("click", function (e) {
      var b = e.target.closest("[data-play]");
      if (!b) return;
      play(b.getAttribute("data-play"), b.getAttribute("data-title"), b.getAttribute("data-sub"));
    });
    player.querySelector(".close").addEventListener("click", function () { player.close(); });
    player.addEventListener("click", function (e) { if (e.target === player) player.close(); });
    player.addEventListener("close", function () { frame.innerHTML = ""; });
  }

  /* Live motion graphic: resources travelling between nonprofits around a ring */
  function SwapFlow(canvas) {
    var ctx = canvas.getContext("2d"), dpr = Math.min(window.devicePixelRatio || 1, 2), w, h, t = 0, running = false;
    var kinds = [{ c: "#8dc24b", n: "Staff time" }, { c: "#5aa9e6", n: "Space" }, { c: "#f2b544", n: "Items" }];
    var orgs = 9, packets = [], swaps = 0;
    function size() {
      var r = canvas.getBoundingClientRect(); w = r.width; h = r.height;
      canvas.width = w * dpr; canvas.height = h * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    function pos(i, rad) {
      var a = (i / orgs) * Math.PI * 2 - Math.PI / 2 + t * 0.0006;
      return { x: w / 2 + Math.cos(a) * rad, y: h / 2 + Math.sin(a) * rad * 0.78 };
    }
    function spawn() {
      var a = Math.floor(Math.random() * orgs), b = (a + 1 + Math.floor(Math.random() * (orgs - 1))) % orgs;
      packets.push({ a: a, b: b, p: 0, k: kinds[Math.floor(Math.random() * kinds.length)], s: 0.006 + Math.random() * 0.006 });
    }
    function draw() {
      if (!w || !h || canvas.width !== Math.round(w * dpr)) size();
      t += 16; ctx.clearRect(0, 0, w, h);
      var g = ctx.createRadialGradient(w / 2, h / 2, 10, w / 2, h / 2, Math.max(w, h) / 1.3);
      g.addColorStop(0, "#173c63"); g.addColorStop(1, "#0f2a47"); ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
      var rad = Math.min(w, h) * 0.36;
      // links
      for (var i = 0; i < orgs; i++) for (var j = i + 1; j < orgs; j++) {
        var p1 = pos(i, rad), p2 = pos(j, rad);
        ctx.strokeStyle = "rgba(141,194,75,.07)"; ctx.beginPath(); ctx.moveTo(p1.x, p1.y); ctx.lineTo(p2.x, p2.y); ctx.stroke();
      }
      // hub
      ctx.fillStyle = "rgba(141,194,75,.12)"; ctx.beginPath(); ctx.arc(w / 2, h / 2, 26 + Math.sin(t / 500) * 3, 0, 7); ctx.fill();
      ctx.fillStyle = "#fff"; ctx.font = "800 13px Inter, system-ui, sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle";
      ctx.fillText("SWAP", w / 2, h / 2);
      // packets travel via the hub (matched through SWAP)
      if (Math.random() < 0.06 && packets.length < 26) spawn();
      packets = packets.filter(function (k) {
        k.p += k.s;
        var A = pos(k.a, rad), B = pos(k.b, rad), x, y, q;
        if (k.p < 0.5) { q = k.p * 2; x = A.x + (w / 2 - A.x) * q; y = A.y + (h / 2 - A.y) * q; }
        else { q = (k.p - 0.5) * 2; x = w / 2 + (B.x - w / 2) * q; y = h / 2 + (B.y - h / 2) * q; }
        ctx.fillStyle = k.k.c; ctx.shadowColor = k.k.c; ctx.shadowBlur = 10;
        ctx.beginPath(); ctx.arc(x, y, 4, 0, 7); ctx.fill(); ctx.shadowBlur = 0;
        if (k.p >= 1) { swaps++; return false; }
        return true;
      });
      // nonprofits
      for (var n = 0; n < orgs; n++) {
        var p = pos(n, rad);
        ctx.fillStyle = "#fff"; ctx.beginPath(); ctx.arc(p.x, p.y, 9, 0, 7); ctx.fill();
        ctx.strokeStyle = "rgba(141,194,75,.6)"; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(p.x, p.y, 13, 0, 7); ctx.stroke(); ctx.lineWidth = 1;
      }
      // legend + counter
      ctx.textAlign = "left"; ctx.font = "600 11px Inter, system-ui, sans-serif";
      kinds.forEach(function (k, i) {
        ctx.fillStyle = k.c; ctx.beginPath(); ctx.arc(16, h - 18 - i * 18, 4, 0, 7); ctx.fill();
        ctx.fillStyle = "#d7e2ee"; ctx.fillText(k.n, 26, h - 18 - i * 18);
      });
      ctx.textAlign = "right"; ctx.fillStyle = "#8dc24b"; ctx.font = "800 20px Inter, system-ui, sans-serif";
      ctx.fillText(swaps, w - 16, h - 30); ctx.fillStyle = "#d7e2ee"; ctx.font = "600 11px Inter, system-ui, sans-serif";
      ctx.fillText("resources shared", w - 16, h - 14);
      if (running && !reduce) requestAnimationFrame(draw);
    }
    size(); window.addEventListener("resize", size);
    if ("ResizeObserver" in window) new ResizeObserver(function () { size(); if (!running) draw(); }).observe(canvas);
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (es) { es.forEach(function (e) { var was = running; running = e.isIntersecting; if (running && !was) draw(); }); }).observe(canvas);
    } else { running = true; draw(); }
    if (reduce) { for (var i = 0; i < 12; i++) spawn(); packets.forEach(function (k) { k.p = Math.random(); }); draw(); }
  }
  window.SwapFlow = SwapFlow;
  document.querySelectorAll("canvas.swapflow").forEach(SwapFlow);
})();
