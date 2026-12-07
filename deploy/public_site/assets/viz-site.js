/* C2O public site: draws the worked example's stored results with the tools host's chart
   library (tools/c2o_web/static/viz/viz.js, unchanged), as viz_app.js does there: every element
   with data-viz-run (a stored run's view spec, JSON) becomes the run's verdict tiles and
   pictures. The catalogue comes from a static file named on <body data-viz-i18n> (one per
   language), not from the tools host's /api/i18n. MIT, like tools/. */
(function () {
  "use strict";
  function result(box, viz, T, hid) {
    if (!window.C2OViz || !viz || !((viz.panels || []).length || (viz.verdicts || []).length)) return false;
    var sec = document.createElement("section");
    sec.className = "viz-result";
    sec.setAttribute("aria-labelledby", hid);
    var hd = document.createElement("h4");
    hd.id = hid;
    hd.textContent = T("viz.results");
    sec.appendChild(hd);
    box.appendChild(sec);
    window.C2OViz.render(sec, viz, T);
    return true;
  }
  function draw() {
    var runs = document.querySelectorAll("[data-viz-run]");
    if (!runs.length || !window.C2OViz) return;
    var url = document.body.getAttribute("data-viz-i18n");
    var go = function (cat) {
      var T = function (k, kw) {
        var s = cat[k] || k;
        for (var n in kw || {}) s = s.split("{" + n + "}").join(String(kw[n]));
        return s;
      };
      for (var i = 0; i < runs.length; i++) {
        try { result(runs[i], JSON.parse(runs[i].getAttribute("data-viz-run")), T, "viz-result-h-" + i); }
        catch (e) { if (window.console) console.error(e); }
      }
    };
    if (!url) { go({}); return; }
    fetch(url, { credentials: "omit" }).then(function (r) { return r.ok ? r.json() : {}; })
      .catch(function () { return {}; }).then(go);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", draw);
  else draw();
})();
