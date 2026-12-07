/* C2O public site: the Dark | Light switch. Shown only when JavaScript runs (it is hidden in
   the HTML), so a visitor without JavaScript never meets a control that does nothing.
   MIT, like tools/. */
(function () {
  "use strict";
  var root = document.documentElement;
  var seg = document.getElementById("ps-theme");
  if (!seg) return;
  function paint() {
    var th = root.getAttribute("data-theme") || "dark";
    var bs = seg.querySelectorAll("[data-theme-set]");
    for (var i = 0; i < bs.length; i++) bs[i].setAttribute("aria-pressed", String(bs[i].getAttribute("data-theme-set") === th));
  }
  seg.addEventListener("click", function (ev) {
    var b = ev.target.closest ? ev.target.closest("[data-theme-set]") : null;
    if (!b || b.getAttribute("aria-pressed") === "true") return;
    var th = b.getAttribute("data-theme-set");
    root.setAttribute("data-theme", th);
    try { localStorage.setItem("c2o.theme", th); } catch (e) { /* private mode: this page only */ }
    paint();
    window.dispatchEvent(new CustomEvent("c2o:themechange", { detail: { theme: th } }));
  });
  seg.hidden = false;
  paint();
})();
