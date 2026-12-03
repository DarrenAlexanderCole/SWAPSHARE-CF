/* SWAP — Media Center story viewer. Loaded only on /media-center/, after site.js
   (uses window.SwapFlow for the live animation). */
(function () {
  "use strict";
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var SwapFlow = window.SwapFlow || function () {};
  /* Story viewer (Media Center): full-screen, swipe/arrow through every feed item.
     Data comes from <script id="feed-data">; cards open it with [data-story="<id>"].
     Each item has its own link: /media-center/#story-<id> */
  var story = document.getElementById("story"), dataEl = document.getElementById("feed-data");
  if (story && dataEl) {
    var items = JSON.parse(dataEl.textContent), cur = -1;
    var stage = story.querySelector(".st-stage"), prog = story.querySelector(".st-prog");
    var countEl = story.querySelector(".st-count"), shareBtn = story.querySelector(".st-share");
    var LABEL = { article: "News", video: "Video", motion: "Motion" };
    prog.innerHTML = items.map(function () { return "<i></i>"; }).join("");
    function h(t) { var d = document.createElement("div"); d.textContent = t == null ? "" : String(t); return d.innerHTML; }
    function meta(it) {
      return '<p class="meta"><span class="kind k-' + it.type + '">' + LABEL[it.type] + "</span>" + h(it.source) +
        (it.date ? " · " + h(it.date) : "") + (it.new ? '<span class="newtag">New</span>' : "") + "</p>";
    }
    function slide(it) {
      if (it.type === "article") {
        var body = (it.body || []).map(function (p) { return "<p>" + h(p) + "</p>"; }).join("");
        return '<article class="sl sl-article"><div class="sl-media"><img src="' + h(it.img) + '" alt=""></div>' +
          '<div class="sl-read">' + meta(it) + "<h2>" + h(it.title) + '</h2><p class="dek">' + h(it.summary) + "</p>" + body +
          (it.quote ? "<blockquote>" + h(it.quote) + "</blockquote>" : "") +
          '<div class="btns"><a class="btn btn-green" href="' + h(it.url) + '" target="_blank" rel="noopener">Read the full story on ' + h(it.source) + " ↗</a></div></div></article>";
      }
      var media;
      if (it.type === "video") {
        media = '<iframe src="https://player.vimeo.com/video/' + encodeURIComponent(it.vimeo) +
          '?autoplay=1&dnt=1&title=0&byline=0&portrait=0&color=8dc24b" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen title="' + h(it.title) + '"></iframe>';
      } else if (it.live === "swapflow") {
        media = '<canvas class="swapflow" aria-label="Animation of resources moving between nonprofits"></canvas>';
      } else {
        media = '<video src="' + h(it.mp4) + '" autoplay muted loop playsinline aria-label="' + h(it.title) + '"></video>';
      }
      return '<article class="sl sl-media-item sl-' + it.type + '"><div class="sl-frame">' + media + "</div>" +
        '<div class="sl-cap">' + meta(it) + "<h2>" + h(it.title) + "</h2><p>" + h(it.summary) + "</p></div></article>";
    }
    function show(i, dir) {
      cur = (i + items.length) % items.length;
      var it = items[cur];
      stage.innerHTML = slide(it);
      var el = stage.firstChild;
      if (!reduce) { el.classList.add(dir < 0 ? "from-left" : "from-right"); requestAnimationFrame(function () { el.classList.add("in"); }); }
      else el.classList.add("in");
      var c = stage.querySelector("canvas.swapflow"); if (c) SwapFlow(c);
      prog.querySelectorAll("i").forEach(function (b, k) { b.className = k < cur ? "done" : k === cur ? "on" : ""; });
      countEl.textContent = (cur + 1) + " / " + items.length;
      shareBtn.textContent = "Copy link";
      try { history.replaceState(null, "", "#story-" + it.id); } catch (e) {}
      if (!story.open) story.showModal();
    }
    function openId(id, dir) { for (var k = 0; k < items.length; k++) if (items[k].id === id) return show(k, dir || 1); }
    function close() { if (story.open) story.close(); }
    story.addEventListener("close", function () {
      stage.innerHTML = "";
      try { history.replaceState(null, "", location.pathname); } catch (e) {}
    });
    document.addEventListener("click", function (e) {
      var b = e.target.closest("[data-story]");
      if (b) { e.preventDefault(); openId(b.getAttribute("data-story")); }
    });
    story.querySelector(".st-next").addEventListener("click", function () { show(cur + 1, 1); });
    story.querySelector(".st-prev").addEventListener("click", function () { show(cur - 1, -1); });
    story.querySelector(".st-close").addEventListener("click", close);
    prog.addEventListener("click", function (e) {
      var seg = e.target.closest("i"); if (!seg) return;
      var k = Array.prototype.indexOf.call(prog.children, seg); show(k, k < cur ? -1 : 1);
    });
    story.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight") { e.preventDefault(); show(cur + 1, 1); }
      if (e.key === "ArrowLeft") { e.preventDefault(); show(cur - 1, -1); }
    });
    var x0 = null;
    stage.addEventListener("touchstart", function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    stage.addEventListener("touchend", function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0; x0 = null;
      if (Math.abs(dx) > 50) show(cur + (dx < 0 ? 1 : -1), dx < 0 ? 1 : -1);
    });
    shareBtn.addEventListener("click", function () {
      var url = location.href;
      function done() { shareBtn.textContent = "Link copied ✓"; }
      if (navigator.clipboard) navigator.clipboard.writeText(url).then(done, function () { prompt("Copy this link:", url); });
      else prompt("Copy this link:", url);
    });
    var m0 = location.hash.match(/^#story-(.+)$/);
    if (m0) openId(decodeURIComponent(m0[1]));
  }
})();
