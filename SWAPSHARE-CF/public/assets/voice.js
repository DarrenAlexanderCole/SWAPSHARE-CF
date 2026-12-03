/* SWAP — "Hear from the team" voice player.
   Each .voice block: play/pause, mute (remembered across visits), scrub bar,
   synced transcript (click a line to jump), and a network visual that reacts to the voice. */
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
    var tx = root.querySelector(".v-tx"), lines = Array.prototype.slice.call(root.querySelectorAll(".v-tx [data-t]"));
    var txToggle = root.querySelector(".v-tx-toggle");
    var canvas = root.querySelector(".vz-canvas"), ctx = canvas.getContext("2d");
    var actx = null, analyser = null, freq = null, wave = null, active = -1;

    /* --- audio graph (created on first play: browsers require a click first) --- */
    function ensureGraph() {
      if (actx || !(window.AudioContext || window.webkitAudioContext)) return;
      try {
        actx = new (window.AudioContext || window.webkitAudioContext)();
        var src = actx.createMediaElementSource(audio);
        analyser = actx.createAnalyser(); analyser.fftSize = 256; analyser.smoothingTimeConstant = 0.8;
        src.connect(analyser); analyser.connect(actx.destination);
        freq = new Uint8Array(analyser.frequencyBinCount); wave = new Uint8Array(analyser.fftSize);
      } catch (e) { actx = null; analyser = null; }
    }

    /* --- controls --- */
    function setPlayUI(on) {
      root.classList.toggle("playing", on);
      playBtn.setAttribute("aria-label", on ? "Pause" : "Play");
      playBtn.setAttribute("aria-pressed", on ? "true" : "false");
    }
    function setMuteUI() {
      muteBtn.setAttribute("aria-pressed", audio.muted ? "true" : "false");
      muteBtn.setAttribute("aria-label", audio.muted ? "Turn sound on" : "Turn sound off");
      root.classList.toggle("muted", audio.muted);
    }
    audio.muted = getMuted(); setMuteUI();

    playBtn.addEventListener("click", function () {
      ensureGraph();
      if (actx && actx.state === "suspended") actx.resume();
      if (audio.paused) audio.play(); else audio.pause();
    });
    muteBtn.addEventListener("click", function () { audio.muted = !audio.muted; setMuted(audio.muted); setMuteUI(); });
    audio.addEventListener("play", function () { setPlayUI(true); });
    audio.addEventListener("pause", function () { setPlayUI(false); });
    audio.addEventListener("ended", function () { setPlayUI(false); });

    audio.addEventListener("loadedmetadata", function () { seek.max = audio.duration; });
    seek.addEventListener("input", function () { audio.currentTime = parseFloat(seek.value); });

    /* --- transcript sync --- */
    function syncTranscript() {
      var t = audio.currentTime, idx = -1;
      for (var i = 0; i < lines.length; i++) if (parseFloat(lines[i].getAttribute("data-t")) <= t + 0.05) idx = i;
      if (idx === active) return;
      if (active > -1) lines[active].classList.remove("on");
      active = idx;
      lines.forEach(function (l, k) { l.classList.toggle("past", k < idx); });
      if (idx > -1) {
        var el = lines[idx]; el.classList.add("on");
        if (!tx.hidden) tx.scrollTo({ top: el.offsetTop - tx.clientHeight / 3, behavior: reduce ? "auto" : "smooth" });
      }
    }
    audio.addEventListener("timeupdate", function () {
      if (document.activeElement !== seek) seek.value = audio.currentTime;
      timeEl.textContent = fmt(audio.currentTime) + " / " + fmt(audio.duration || parseFloat(seek.max));
      syncTranscript();
    });
    lines.forEach(function (l) {
      l.addEventListener("click", function () {
        ensureGraph(); if (actx && actx.state === "suspended") actx.resume();
        audio.currentTime = parseFloat(l.getAttribute("data-t")); audio.play();
      });
    });
    if (txToggle) txToggle.addEventListener("click", function () {
      tx.hidden = !tx.hidden;
      txToggle.setAttribute("aria-expanded", tx.hidden ? "false" : "true");
      txToggle.textContent = tx.hidden ? "Show transcript" : "Hide transcript";
    });

    /* --- voice-reactive network --- */
    var w = 0, h = 0, dpr = Math.min(window.devicePixelRatio || 1, 2), N = 12, t0 = 0, level = 0, visible = false;
    function size() {
      var r = canvas.getBoundingClientRect(); w = r.width; h = r.height;
      canvas.width = w * dpr; canvas.height = h * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    function draw(ts) {
      if (!w) size();
      t0 = ts || 0;
      var bands = [], target = 0;
      if (analyser && !audio.paused) {
        analyser.getByteFrequencyData(freq);
        analyser.getByteTimeDomainData(wave);
        var sum = 0; for (var i = 0; i < wave.length; i++) { var v = (wave[i] - 128) / 128; sum += v * v; }
        target = Math.min(1, Math.sqrt(sum / wave.length) * 4);
        var step = Math.floor(freq.length * 0.7 / N);
        for (var b = 0; b < N; b++) { var acc = 0; for (var j = 0; j < step; j++) acc += freq[b * step + j]; bands.push(acc / step / 255); }
      } else {
        for (var q = 0; q < N; q++) bands.push(0.12 + 0.08 * Math.sin(t0 / 900 + q));
      }
      level += (target - level) * 0.25;
      ctx.clearRect(0, 0, w, h);
      var cx = w / 2, cy = h / 2, base = Math.min(w, h) * 0.36;
      // glow ring around the portrait
      var g = ctx.createRadialGradient(cx, cy, base * 0.35, cx, cy, base * (0.75 + level * 0.5));
      g.addColorStop(0, "rgba(141,194,75," + (0.18 + level * 0.5) + ")"); g.addColorStop(1, "rgba(141,194,75,0)");
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, base * (0.75 + level * 0.5), 0, 7); ctx.fill();
      // nodes on a ring, pushed out by their frequency band
      var pts = [];
      for (var n = 0; n < N; n++) {
        var a = (n / N) * Math.PI * 2 - Math.PI / 2 + t0 * 0.00008;
        var r = base * (1 + bands[n] * 0.45);
        pts.push({ x: cx + Math.cos(a) * r, y: cy + Math.sin(a) * r, e: bands[n] });
      }
      for (var p = 0; p < N; p++) for (var k = p + 1; k < N; k++) {
        var A = pts[p], B = pts[k], d = Math.abs(p - k);
        if (d > 3 && d < N - 3) continue;
        ctx.strokeStyle = "rgba(141,194,75," + (0.08 + (A.e + B.e) * 0.35) + ")";
        ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(A.x, A.y); ctx.lineTo(B.x, B.y); ctx.stroke();
      }
      pts.forEach(function (P) {
        ctx.strokeStyle = "rgba(141,194,75," + (0.1 + P.e * 0.5) + ")";
        ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(P.x, P.y); ctx.stroke();
        ctx.fillStyle = "#fff"; ctx.beginPath(); ctx.arc(P.x, P.y, 3 + P.e * 7, 0, 7); ctx.fill();
        ctx.strokeStyle = "rgba(141,194,75,.7)"; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.arc(P.x, P.y, 6 + P.e * 10, 0, 7); ctx.stroke();
      });
      root.style.setProperty("--level", level.toFixed(3));
      if (visible && !reduce) requestAnimationFrame(draw);
    }
    size(); window.addEventListener("resize", function () { size(); if (!visible || reduce) draw(); });
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (es) { es.forEach(function (e) { var was = visible; visible = e.isIntersecting; if (visible && !was) requestAnimationFrame(draw); }); }).observe(canvas);
    } else { visible = true; requestAnimationFrame(draw); }
    if (reduce) draw(0);
  });
})();
