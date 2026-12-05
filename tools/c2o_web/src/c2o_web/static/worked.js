/* c2o-web worked-example pages: load, clear (with a confirmation step) and the
   charts of a stored or compared run. MIT (tools/LICENSE). Writes go only to the
   person's own workspace through /api/missions/<id>/load and /clear, with the
   same CSRF header as every other write. */
(function () {
  "use strict";
  let CAT = {};
  function T(key, kw) {
    let s = CAT[key] || key;
    if (kw) for (const k in kw) s = s.split("{" + k + "}").join(String(kw[k]));
    return s;
  }
  function say(box, msg) {
    const st = box.querySelector(".wx-status");
    st.textContent = msg;
    st.focus();
    const live = document.getElementById("live");
    if (live) { live.textContent = ""; window.setTimeout(() => { live.textContent = msg; }, 50); }
  }
  async function api(method, url, data) {
    const opt = { method: method, credentials: "same-origin",
                  headers: { "X-C2O-Tools": "1", "Accept": "application/json" } };
    if (data !== undefined) { opt.headers["Content-Type"] = "application/json"; opt.body = JSON.stringify(data); }
    const r = await fetch(url, opt);
    let j = {};
    try { j = await r.json(); } catch (e) { j = {}; }
    if (!r.ok) { const err = new Error(j.message || ("HTTP " + r.status)); err.data = j; err.status = r.status; throw err; }
    return j;
  }

  function wire(box) {
    const mission = box.dataset.mission;
    const tool = box.dataset.tool || null;
    const base = "/api/missions/" + encodeURIComponent(mission);
    const confirmBox = box.querySelector(".wx-confirm");
    const replaceBox = box.querySelector(".wx-replace");
    const clearBtn = box.querySelector('[data-wx="clear"]');
    const loadBtn = box.querySelector('[data-wx="load"]');

    async function load(overwrite) {
      loadBtn.disabled = true;
      say(box, T("wx.working"));
      try {
        const j = await api("POST", base + "/load", { tool: tool, overwrite: overwrite });
        replaceBox.hidden = true;
        say(box, j.message);
      } catch (e) {
        if (e.status === 409 && e.data && e.data.conflicts) {
          box.querySelector(".wx-status").textContent = "";
          replaceBox.querySelector(".wx-replace-text").textContent = e.message;
          replaceBox.hidden = false;
          replaceBox.querySelector('[data-wx="load-replace"]').focus();
        } else { say(box, e.message); }
      } finally { loadBtn.disabled = false; }
    }

    loadBtn.addEventListener("click", () => load(false));
    box.querySelector('[data-wx="load-replace"]').addEventListener("click", () => load(true));
    box.querySelector('[data-wx="load-keep"]').addEventListener("click", () => {
      replaceBox.hidden = true; say(box, T("wx.kept")); loadBtn.focus();
    });

    clearBtn.addEventListener("click", async () => {
      confirmBox.hidden = false;
      clearBtn.setAttribute("aria-expanded", "true");
      confirmBox.querySelector("h3").focus();
      const counts = confirmBox.querySelector(".wx-counts");
      counts.textContent = "";
      try {
        const j = await api("GET", base + "/workspace");
        let c = 0, r = 0;
        Object.keys(j.tools).forEach((k) => { if (!tool || k === tool) { c += j.tools[k].cases; r += j.tools[k].runs; } });
        counts.textContent = T("wx.confirm_counts", { cases: c, runs: r });
      } catch (e) { counts.textContent = e.message; }
    });
    function closeConfirm() {
      confirmBox.hidden = true;
      clearBtn.setAttribute("aria-expanded", "false");
    }
    box.querySelector('[data-wx="clear-no"]').addEventListener("click", () => {
      closeConfirm(); say(box, T("wx.cancelled")); clearBtn.focus();
    });
    confirmBox.addEventListener("keydown", (ev) => {
      if (ev.key === "Escape") { closeConfirm(); clearBtn.focus(); }
    });
    box.querySelector('[data-wx="clear-yes"]').addEventListener("click", async () => {
      try {
        const j = await api("POST", base + "/clear", { tool: tool, confirm: box.dataset.confirm });
        closeConfirm();
        say(box, j.message);
      } catch (e) { say(box, e.message); }
    });
  }

  function charts() {
    if (!window.C2OChart) return;
    document.querySelectorAll(".wx-charts[data-charts]").forEach((el) => {
      let list = [];
      try { list = JSON.parse(el.dataset.charts); } catch (e) { return; }
      list.forEach((c) => window.C2OChart.draw(el, c, T));
    });
  }

  async function start() {
    try {
      const r = await fetch("/api/i18n", { credentials: "same-origin" });
      CAT = (await r.json()).t || {};
    } catch (e) { CAT = {}; }
    document.querySelectorAll(".wx-actions").forEach(wire);
    charts();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
