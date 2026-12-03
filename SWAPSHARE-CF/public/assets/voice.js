/* SWAP — "Hear from the team" voice player.
   Each .voice block: play/pause, mute (remembered across visits), scrub bar,
   the current sentence shown large with words lighting up as they're spoken,
   a full transcript (select a sentence to hear it), and a calm network that breathes with the voice. */
(function () {
  "use strict";
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var MUTE_KEY = "swapVoiceMuted";
  function getMuted() { try { return localStorage.getItem(MUTE_KEY) === "1"; } catch (e) { return false; } }
  function setMuted(v) { try { localStorage.setItem(MUTE_KEY, v ? "1" : "0"); } catch (e) {} }
  function fmt(s) { s = Math.max(0, Math.floor(s || 0)); return Math.floor(s / 60) + ":" + ("0" + (s % 60)).slice(-2); }

  document.querySelectorAll(".voice").forEach(function (root) {
    var audio = root.querySelector("audio");
    var playBtn = root.querySelector(".v-play"), muteBtn = root.querySelector(".v-mute");
    var seek = root.querySelector(".v-seek"), timeEl = root.querySelector(".v-time");
    var tx = root.querySelector(".v-tx"), txToggle = root.querySelector(".v-tx-toggle"), note = root.querySelector(".v-note");
    var lines = Array.prototype.slice.call(root.querySelectorAll(".v-tx [data-t]"));
    var starts = lines.map(function (l) { return parseFloat(l.getAttribute("data-t")); });
    var wordTimes = lines.map(function (l) { var w = l.getAttribute("data-w"); return w ? w.split(",").map(parseFloat) : null; });
    var nowLabel = root.querySelector(".v-now-label"), nowText = root.querySelector(".v-now-text");
    var canvas = root.querySelector(".vz-canvas"), ctx = canvas.getContext("2d");
    var actx = null, analyser = null, freq = null, wave = null, active = -1, words = [];
    var name = (nowLabel.textContent.match(/hear (.+)$/i) || [0, ""])[1];

    /* --- audio graph (created on first play: browsers require a click first) --- */
    function ensureGraph() {
      if (actx || !(window.AudioContext || window.webkitAudioContext)) return;
      try {
        actx = new (window.AudioContext || window.webkitAudioContext)();
        var src = actx.createMediaElementSource(audio);
        analyser = actx.createAnalyser(); analyser.fftSize = 256; analyser.smoothingTimeConstant = 0.92;
        src.connect(analyser); analyser.connect(actx.destination);
        freq = new Uint8Array(analyser.frequencyBinCount); wave = new Uint8Array(analyser.fftSize);
      } catch (e) { actx = null; analyser = null; }
    }
    function start(at) {
      ensureGraph(); if (actx && actx.state === "suspended") actx.resume();
      if (typeof at === "number") audio.currentTime = at;
      audio.play();
    }

    /* --- controls --- */
    function setPlayUI(on) {
      root.classList.toggle("playing", on);
      playBtn.setAttribute("aria-label", on ? "Pause" : "Play");
      playBtn.setAttribute("aria-pressed", on ? "true" : "false");
      nowLabel.textContent = on ? "Now speaking" : (audio.currentTime > 0.5 && !audio.ended ? "Paused" : "Press play to hear " + name);
    }
    function setMuteUI() {
      muteBtn.setAttribute("aria-pressed", audio.muted ? "true" : "false");
      muteBtn.setAttribute("aria-label", audio.muted ? "Turn sound on" : "Turn sound off");
      root.classList.toggle("muted", audio.muted);
    }
    audio.muted = getMuted(); setMuteUI();

    playBtn.addEventListener("click", function () { if (audio.paused) start(); else audio.pause(); });
    muteBtn.addEventListener("click", function () { audio.muted = !audio.muted; setMuted(audio.muted); setMuteUI(); });
    audio.addEventListener("play", function () { setPlayUI(true); });
    audio.addEventListener("pause", function () { setPlayUI(false); });
    audio.addEventListener("ended", function () { setPlayUI(false); });
    audio.addEventListener("loadedmetadata", function () { seek.max = audio.duration; });
    seek.addEventListener("input", function () { audio.currentTime = parseFloat(seek.value); });
    lines.forEach(function (l, i) { l.addEventListener("click", function () { start(starts[i]); }); });
    if (txToggle) txToggle.addEventListener("click", function () {
      tx.hidden = !tx.hidden; if (note) note.hidden = tx.hidden;
      txToggle.setAttribute("aria-expanded", tx.hidden ? "false" : "true");
      txToggle.textContent = tx.hidden ? "Show transcript" : "Hide transcript";
    });

    /* --- the sentence being spoken, large, word by word --- */
    function showLine(idx) {
      var text = idx > -1 ? lines[idx].textContent : lines[0].textContent;
      var render = function () {
        nowText.innerHTML = "";
        words = text.split(/\s+/).map(function (w, k, all) {
          var s = document.createElement("span"); s.className = "w"; s.textContent = w + (k < all.length - 1 ? " " : "");
          nowText.appendChild(s); return s;
        });
        fit();
        nowText.classList.remove("swap");
      };
      if (reduce) { render(); return; }
      nowText.classList.add("swap");
      setTimeout(render, 280);
    }
    /* the sentence sits in a fixed-height box; long sentences shrink to fit so nothing around it moves */
    function fit() {
      nowText.style.fontSize = "";
      var size = parseFloat(getComputedStyle(nowText).fontSize), min = size * 0.55;
      while (nowText.scrollHeight > nowText.clientHeight + 1 && size > min) {
        size *= 0.94; nowText.style.fontSize = size + "px";
      }
    }
    window.addEventListener("resize", fit);
    function lightWords() {
      if (active < 0 || !words.length) return;
      var t = audio.currentTime, wt = wordTimes[active], n, p;
      if (wt && wt.length === words.length) {
        /* exact: each word lights when it is spoken */
        n = 0; while (n < wt.length && wt[n] <= t + 0.08) n++;
        p = n < wt.length ? 0 : 1;
      } else {
        /* fallback: spread the words evenly across the sentence */
        var a = starts[active], b = active + 1 < starts.length ? starts[active + 1] : (audio.duration || a + 5);
        p = Math.max(0, Math.min(1, (t - a) / Math.max(0.5, (b - a) * 0.92)));
        n = Math.ceil(p * words.length);
      }
      for (var k = 0; k < words.length; k++) {
        words[k].classList.toggle("lit", k < n);
        words[k].classList.toggle("edge", k === n - 1 && p < 1);
      }
    }
    function syncTranscript() {
      var t = audio.currentTime, idx = -1;
      for (var i = 0; i < starts.length; i++) if (starts[i] <= t + 0.05) idx = i;
      if (idx !== active) {
        if (active > -1) lines[active].classList.remove("on");
        active = idx;
        lines.forEach(function (l, k) { l.classList.toggle("past", k < idx); });
        if (idx > -1) lines[idx].classList.add("on");
        showLine(idx);
      }
      lightWords();
    }
    audio.addEventListener("timeupdate", function () {
      if (document.activeElement !== seek) seek.value = audio.currentTime;
      timeEl.textContent = fmt(audio.currentTime) + " / " + fmt(audio.duration || parseFloat(seek.max));
      syncTranscript();
    });
    showLine(-1);

    /* --- calm network around the portrait: drifts slowly, swells gently with the voice --- */
    var w = 0, h = 0, dpr = Math.min(window.devicePixelRatio || 1, 2), N = 12, level = 0, visible = false;
    var sm = [], seeds = [];
    for (var s0 = 0; s0 < N; s0++) { sm.push(0); seeds.push(Math.random() * 1000); }
    function size() {
      var r = canvas.getBoundingClientRect(); w = r.width; h = r.height;
      canvas.width = w * dpr; canvas.height = h * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    function draw(ts) {
      if (!w) size();
      var t = ts || 0, target = 0, bands = [];
      var live = analyser && !audio.paused;
      if (live) {
        analyser.getByteFrequencyData(freq);
        analyser.getByteTimeDomainData(wave);
        var sum = 0; for (var i = 0; i < wave.length; i++) { var v = (wave[i] - 128) / 128; sum += v * v; }
        target = Math.min(1, Math.sqrt(sum / wave.length) * 3);
        var step = Math.floor(freq.length * 0.6 / N);
        for (var b = 0; b < N; b++) { var acc = 0; for (var j = 0; j < step; j++) acc += freq[b * step + j]; bands.push(acc / step / 255); }
      }
      level += (target - level) * 0.04;
      for (var n = 0; n < N; n++) {
        var goal = live ? bands[n] : 0;
        sm[n] += (goal - sm[n]) * 0.035;
      }
      ctx.clearRect(0, 0, w, h);
      var cx = w / 2, cy = h / 2, base = Math.min(w, h) * 0.38;
      var g = ctx.createRadialGradient(cx, cy, base * 0.4, cx, cy, base * (0.85 + level * 0.25));
      g.addColorStop(0, "rgba(141,194,75," + (0.1 + level * 0.22) + ")"); g.addColorStop(1, "rgba(141,194,75,0)");
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, base * (0.85 + level * 0.25), 0, 7); ctx.fill();
      var pts = [];
      for (var q = 0; q < N; q++) {
        var drift = Math.sin(t / 2600 + seeds[q]) * 0.035 + Math.sin(t / 4100 + seeds[q] * 2) * 0.02;
        var a = (q / N) * Math.PI * 2 - Math.PI / 2 + t * 0.00003;
        var r = base * (1 + drift + sm[q] * 0.2);
        pts.push({ x: cx + Math.cos(a) * r, y: cy + Math.sin(a) * r, e: sm[q] });
      }
      ctx.lineWidth = 1;
      for (var p = 0; p < N; p++) for (var k = p + 1; k < N; k++) {
        var d = Math.abs(p - k); if (d > 3 && d < N - 3) continue;
        ctx.strokeStyle = "rgba(141,194,75," + (0.07 + (pts[p].e + pts[k].e) * 0.18) + ")";
        ctx.beginPath(); ctx.moveTo(pts[p].x, pts[p].y); ctx.lineTo(pts[k].x, pts[k].y); ctx.stroke();
      }
      pts.forEach(function (P) {
        ctx.strokeStyle = "rgba(141,194,75," + (0.06 + P.e * 0.25) + ")";
        ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(P.x, P.y); ctx.stroke();
        ctx.fillStyle = "rgba(255,255,255," + (0.75 + P.e * 0.25) + ")";
        ctx.beginPath(); ctx.arc(P.x, P.y, 2.6 + P.e * 3, 0, 7); ctx.fill();
        ctx.strokeStyle = "rgba(141,194,75,.45)"; ctx.beginPath(); ctx.arc(P.x, P.y, 5.5 + P.e * 4, 0, 7); ctx.stroke();
      });
      root.style.setProperty("--level", level.toFixed(3));
      if (live) lightWords();
      if (visible && !reduce) requestAnimationFrame(draw);
    }
    size(); window.addEventListener("resize", function () { size(); if (!visible || reduce) draw(0); });
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (es) { es.forEach(function (e) { var was = visible; visible = e.isIntersecting; if (visible && !was) requestAnimationFrame(draw); }); }).observe(canvas);
    } else { visible = true; requestAnimationFrame(draw); }
    if (reduce) draw(0);
  });
})();
