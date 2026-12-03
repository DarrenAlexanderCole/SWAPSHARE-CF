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
})();
