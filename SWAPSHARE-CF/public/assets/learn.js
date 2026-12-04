/* SWAP — How it works page: play each infographic's light animation once it scrolls into view. */
(function () {
  "use strict";
  var igs = document.querySelectorAll(".ig-sec");
  if (!("IntersectionObserver" in window)) { igs.forEach(function (el) { el.classList.add("play"); }); return; }
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("play"); io.unobserve(e.target); } });
  }, { threshold: 0.25 });
  igs.forEach(function (el) { io.observe(el); });
})();
