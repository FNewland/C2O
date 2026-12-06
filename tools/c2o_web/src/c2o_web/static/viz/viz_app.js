/* c2o-web viz glue: puts C2OViz on the tool page and the comparison page. MIT (tools/LICENSE).
   C2OVizApp.result(box, run, T)       the run's verdict tiles and pictures (true when drawn)
   C2OVizApp.preview(form, tool, doc)  the input preview above the editor's form
   Comparison: any element with data-viz-mine and data-viz-example (JSON view specs) is drawn
   with C2OViz.compare when the page loads; data-viz-labels may give {"mine": .., "example": ..}.
   Worked example: any element with data-viz-run (a stored run's view spec) is drawn as a result. */
(function () {
  "use strict";
  function result(box, r, T, hid) {
    if (!window.C2OViz || !r.viz || !((r.viz.panels || []).length || (r.viz.verdicts || []).length)) return false;
    const sec = document.createElement("section");
    sec.className = "viz-result";
    sec.setAttribute("aria-labelledby", hid || "viz-result-h");
    const hd = document.createElement("h4");
    hd.id = hid || "viz-result-h";
    hd.textContent = T("viz.results");
    sec.appendChild(hd);
    box.appendChild(sec);
    window.C2OViz.render(sec, r.viz, T);
    return true;
  }
  let pending = null;
  function preview(form, tool, doc, T) {
    if (!window.C2OViz) return;
    window.clearTimeout(pending);
    pending = window.setTimeout(() => {
      let host = form.querySelector(".viz-preview");
      if (!host) {
        host = document.createElement("div");
        host.className = "viz-preview";
        host.setAttribute("aria-live", "off");
        form.insertBefore(host, form.firstChild);
      }
      host.textContent = "";
      window.C2OViz.preview(host, tool, doc, T);
    }, 250);
  }
  async function compareOnLoad() {
    const boxes = document.querySelectorAll("[data-viz-mine][data-viz-example]");
    const runs = document.querySelectorAll("[data-viz-run]");      // a worked example's stored runs
    if ((!boxes.length && !runs.length) || !window.C2OViz) return;
    let cat = {};
    try {
      const lang = document.body.dataset.lang || "en";
      cat = (await (await fetch("/api/i18n?lang=" + lang, { credentials: "same-origin" })).json()).t || {};
    } catch (e) { cat = {}; }
    const T = (k, kw) => { let s = cat[k] || k; for (const n in kw || {}) s = s.split("{" + n + "}").join(String(kw[n])); return s; };
    runs.forEach((b, i) => {
      try { result(b, { viz: JSON.parse(b.dataset.vizRun) }, T, "viz-result-h-" + i); }
      catch (e) { if (window.console) console.error(e); }
    });
    boxes.forEach((b) => {
      try {
        const mine = JSON.parse(b.dataset.vizMine), ex = JSON.parse(b.dataset.vizExample);
        const lab = b.dataset.vizLabels ? JSON.parse(b.dataset.vizLabels) : {};
        window.C2OViz.compare(b, mine, ex, T, lab);
      } catch (e) { if (window.console) console.error(e); }
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", compareOnLoad);
  else compareOnLoad();
  window.C2OVizApp = { result: result, preview: preview };
})();
