/* C2O public site: theme before first paint (loaded in <head>, no inline script).
   Rule: the visitor's saved choice (localStorage "c2o.theme", the same key as the signed-in
   screens), else the system setting. Nothing leaves the browser; no cookie. */
(function () {
  "use strict";
  var d = document.documentElement, t = null;
  try { t = localStorage.getItem("c2o.theme"); } catch (e) { t = null; }
  if (t !== "light" && t !== "dark") {
    try { t = window.matchMedia && window.matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark"; }
    catch (e) { t = "dark"; }
  }
  d.setAttribute("data-theme", t);
})();
