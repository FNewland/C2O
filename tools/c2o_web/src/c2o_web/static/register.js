/* c2o-web tool page: mission values from the SpaceCDF parameter register. MIT (tools/LICENSE).
   The person loads the file exported from SpaceCDF; each of their cases is then compared with it:
   which values the case takes from the register, which typed values differ, and whether the
   register has moved since the case last ran. A state is always a word and a symbol, never a
   colour alone. Talks only to this server's /api. */
(function () {
  "use strict";
  const body = document.body;
  const TOOL = body.dataset.tool;
  const LANG = body.dataset.lang || "en";
  const statusBox = document.getElementById("mv-status");
  const casesBox = document.getElementById("mv-cases");
  if (!TOOL || !statusBox || !casesBox) return;
  const API = "/api/tools/" + encodeURIComponent(TOOL);
  let CAT = {};

  function T(key, kw) {
    let s = CAT[key] || key;
    if (kw) for (const k in kw) s = s.split("{" + k + "}").join(String(kw[k]));
    return s;
  }
  function h(tag, attrs, text) {
    const n = document.createElement(tag);
    for (const k in attrs || {}) {
      if (attrs[k] === false || attrs[k] === undefined || attrs[k] === null) continue;
      n.setAttribute(k, attrs[k] === true ? "" : attrs[k]);
    }
    if (text !== undefined) n.textContent = text;
    return n;
  }
  function say(msg) {
    const live = document.getElementById("live");
    if (!live) return;
    live.textContent = "";
    window.setTimeout(() => { live.textContent = msg; }, 50);
  }
  async function api(method, url, data) {
    const opt = { method: method, headers: { "X-C2O-Tools": "1", "Accept": "application/json" }, credentials: "same-origin" };
    if (data !== undefined) { opt.headers["Content-Type"] = "application/json"; opt.body = JSON.stringify(data); }
    const r = await fetch(url, opt);
    let j = {};
    try { j = await r.json(); } catch (e) { j = {}; }
    if (!r.ok) { const err = new Error(j.message || (T("err.http") + " " + r.status)); err.data = j; err.status = r.status; throw err; }
    return j;
  }
  function fmt(v, unit) {
    if (v === null || v === undefined || v === "") return T("mv.unknown");
    if (typeof v === "object") return JSON.stringify(v);
    return String(v) + (unit ? " " + unit : "");
  }
  function when(iso) {
    const d = new Date(iso);
    if (!iso || isNaN(d)) return iso || "–";
    return d.toLocaleString(LANG === "fr" ? "fr-CA" : "en-CA", { dateStyle: "medium", timeStyle: "short" });
  }
  function state(kind, text) {
    const icons = { follows: "↗", same: "=", differs: "≠", cannot: "?", problem: "!" };
    const s = h("span", { class: "mv-state " + kind });
    s.appendChild(h("span", { class: "icon", "aria-hidden": "true" }, icons[kind] || "?"));
    s.appendChild(h("span", {}, text));
    return s;
  }
  function problemText(kind) {
    if (kind === "no_register") return T("mv.problem.no_register");
    if (kind === "no_key") return T("mv.problem.no_key");
    return T("mv.problem.unknown");
  }
  function pname(row) {
    const n = row.name && (row.name[LANG] || row.name.en);
    return n ? n + " (" + row.key + ")" : row.key;
  }

  /* ---------------------------------------------------------------- the loaded register */
  function renderStatus(reg, message) {
    statusBox.textContent = "";
    if (message) statusBox.appendChild(h("p", { class: message.bad ? "notice" : "note", role: message.bad ? "alert" : null }, message.text));
    if (reg && reg.loaded) {
      statusBox.appendChild(h("p", {}, T("mv.loaded", {
        study: (reg.study && (reg.study.name || reg.study.id)) || "–", version: reg.version,
        when: when(reg.exported_at), known: reg.known, n: reg.parameters })));
    } else {
      statusBox.appendChild(h("p", {}, T("mv.none")));
    }
    const form = h("form", { class: "mv-load" });
    const fid = "mv-file", tid = "mv-text";
    form.appendChild(h("label", { for: fid }, T("mv.load_file")));
    const file = h("input", { id: fid, type: "file", accept: ".json,.yaml,.yml,application/json" });
    form.appendChild(file);
    form.appendChild(h("label", { for: tid }, T("mv.paste")));
    const text = h("textarea", { id: tid, rows: "3", class: "mono", spellcheck: "false" });
    form.appendChild(text);
    const buttons = h("p", { class: "buttons" });
    buttons.appendChild(h("button", { type: "submit" }, T("mv.btn_load")));
    if (reg && reg.loaded) {
      const rm = h("button", { type: "button" }, T("mv.btn_remove"));
      rm.addEventListener("click", async () => {
        try { await api("DELETE", "/api/register"); say(T("mv.removed")); await refresh({ text: T("mv.removed") }); }
        catch (e) { renderStatus(reg, { text: e.message, bad: true }); }
      });
      buttons.appendChild(rm);
    }
    form.appendChild(buttons);
    form.addEventListener("submit", async (ev) => {
      ev.preventDefault();
      let content = text.value;
      if (file.files && file.files[0]) {
        try { content = await file.files[0].text(); } catch (e) { content = ""; }
      }
      try {
        await api("PUT", "/api/register", { text: content });
        say(T("mv.loaded_ok"));
        await refresh({ text: T("mv.loaded_ok") });
      } catch (e) { renderStatus(reg, { text: e.message, bad: true }); }
    });
    statusBox.appendChild(form);
  }

  /* ---------------------------------------------------------------- my cases against it */
  function caseBlock(c) {
    const box = h("div", { class: "mv-case" });
    box.appendChild(h("h4", {}, c.name));
    if (c.stale && c.stale.length) {
      const n = h("div", { class: "notice", role: "status" });
      n.appendChild(h("p", {}, T("mv.stale")));
      const ul = h("ul");
      c.stale.forEach((s) => ul.appendChild(h("li", {}, T("mv.stale_row", { key: pname(s), was: fmt(s.was, s.unit), now: fmt(s.now, s.unit) }))));
      n.appendChild(ul);
      box.appendChild(n);
    }
    box.appendChild(h("p", {}, c.follows ? T("mv.follows", { n: c.follows }) : T("mv.follows_none")));
    if (c.follows && !(c.stale && c.stale.length)) {
      box.appendChild(h("p", { class: "note" }, c.last_run && c.last_run.register_version !== null && c.last_run.register_version !== undefined
        ? T("mv.up_to_date") : T("mv.not_run")));
    }
    const rows = [];
    (c.references || []).forEach((r) => rows.push({
      path: r.path, key: r, inCase: "{register: " + r.key + "}", inReg: r.problem === "no_key" ? "–" : fmt(r.value, r.unit),
      st: r.problem ? state("problem", problemText(r.problem)) : state("follows", T("mv.state.follows")) }));
    (c.typed || []).forEach((r) => {
      let st;
      if (r.other_reference) st = state("cannot", T("mv.state.other_ref", { form: r.other_reference }));
      else if (r.differs === true) st = state("differs", T("mv.state.differs"));
      else if (r.differs === false) st = state("same", T("mv.state.same"));
      else st = state("cannot", T("mv.state.cannot"));
      rows.push({ path: r.path, key: r, inCase: r.other_reference ? "{" + r.other_reference + ": …}" : fmt(r.typed, ""),
        inReg: fmt(r.register_value, r.unit), st: st, use: !r.other_reference });
    });
    if (!rows.length) return box;
    const wrap = h("div", { class: "table-wrap" });
    const table = h("table", { class: "mv-table" });
    table.appendChild(h("caption", { class: "visually-hidden" }, T("mv.table") + ": " + c.name));
    const tr0 = h("tr");
    ["mv.col.field", "mv.col.param", "mv.col.case", "mv.col.register", "mv.col.state"].forEach((k) => tr0.appendChild(h("th", { scope: "col" }, T(k))));
    const thA = h("th", { scope: "col" });
    thA.appendChild(h("span", { class: "visually-hidden" }, T("mv.col.action")));
    tr0.appendChild(thA);
    const thead = h("thead"); thead.appendChild(tr0); table.appendChild(thead);
    const tb = h("tbody");
    rows.forEach((r) => {
      const tr = h("tr");
      tr.appendChild(h("th", { scope: "row", class: "mono" }, r.path));
      tr.appendChild(h("td", {}, pname(r.key)));
      tr.appendChild(h("td", { class: "mono" }, r.inCase));
      tr.appendChild(h("td", { class: "mono" }, r.inReg));
      const tdS = h("td"); tdS.appendChild(r.st); tr.appendChild(tdS);
      const tdA = h("td");
      if (r.use) {
        const b = h("button", { type: "button" }, T("mv.use"));
        b.appendChild(h("span", { class: "visually-hidden" }, " " + r.path));
        b.addEventListener("click", async () => {
          try {
            const res = await api("POST", API + "/cases/" + encodeURIComponent(c.name) + "/register", { paths: [r.path] });
            say(T("mv.use_done", { n: (res.changed || []).length }));
            await refresh();
            document.dispatchEvent(new CustomEvent("c2o:cases-changed"));
          } catch (e) { box.appendChild(h("p", { class: "notice", role: "alert" }, e.message)); }
        });
        tdA.appendChild(b);
      }
      tr.appendChild(tdA);
      tb.appendChild(tr);
    });
    table.appendChild(tb); wrap.appendChild(table); box.appendChild(wrap);
    return box;
  }

  async function renderCases() {
    casesBox.textContent = "";
    casesBox.appendChild(h("h3", {}, T("mv.cases")));
    let list = [];
    try { list = (await api("GET", API + "/cases")).cases || []; } catch (e) { casesBox.appendChild(h("p", { class: "notice" }, e.message)); return; }
    if (!list.length) { casesBox.appendChild(h("p", {}, T("mv.no_cases"))); }
    for (const c of list) {
      try { casesBox.appendChild(caseBlock(await api("GET", API + "/cases/" + encodeURIComponent(c.name) + "/register"))); }
      catch (e) { const b = h("div", { class: "mv-case" }); b.appendChild(h("h4", {}, c.name)); b.appendChild(h("p", { class: "note" }, e.message)); casesBox.appendChild(b); }
    }
    casesBox.appendChild(h("p", { class: "note" }, T("mv.howto")));
    const again = h("button", { type: "button" }, T("mv.check_again"));
    again.addEventListener("click", () => refresh());
    const p = h("p", { class: "buttons" }); p.appendChild(again); casesBox.appendChild(p);
  }

  async function refresh(message) {
    let reg = null;
    try { reg = await api("GET", "/api/register"); } catch (e) { message = { text: e.message, bad: true }; }
    renderStatus(reg, message);
    await renderCases();
  }

  (async function init() {
    try { CAT = (await api("GET", "/api/i18n")).t || {}; } catch (e) { CAT = {}; }
    await refresh();
  })();
})();
