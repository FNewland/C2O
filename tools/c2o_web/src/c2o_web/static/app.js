/* c2o-web tool page: cases, editor, runs and results. MIT (tools/LICENSE).
   Talks only to this server's /api (same origin, IAP sign-in cookie). Every
   result is shown as text first: pass/fail is a word and an icon, never a
   colour alone; charts come with a data table. */
(function () {
  "use strict";
  const body = document.body;
  const TOOL = body.dataset.tool;
  const LANG = body.dataset.lang || "en";
  const API = "/api/tools/" + encodeURIComponent(TOOL);
  let CAT = {};
  const caseTypes = JSON.parse((document.getElementById("case-types") || {}).textContent || "[]");
  const caseFields = JSON.parse((document.getElementById("case-fields") || {}).textContent || "{}");
  const state = { editor: null, watching: null, shown: null, runs: [], pollTimer: null };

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
  function when(ts) {
    if (!ts) return "–";
    return new Date(ts * 1000).toLocaleString(LANG === "fr" ? "fr-CA" : "en-CA",
      { dateStyle: "medium", timeStyle: "short" });
  }
  function outcome(kind, text) {
    const icons = { pass: "✓", fail: "✗", error: "!", busy: "…" };
    const s = h("span", { class: "outcome " + kind });
    s.appendChild(h("span", { class: "icon", "aria-hidden": "true" }, icons[kind] || "?"));
    s.appendChild(h("span", {}, text));
    return s;
  }
  function runOutcome(r) {
    const st = r.state || (r.status && r.status.state);
    if (st === "queued") return outcome("busy", T("run.queued"));
    if (st === "running") return outcome("busy", T("run.running"));
    if (st === "timeout") return outcome("error", T("run.timeout"));
    if (st === "failed" || st === "crashed") return outcome("error", T("run.failed"));
    if (st === "done") return r.passed === false || r.exit_code === 1 ? outcome("fail", T("run.not_passed")) : outcome("pass", T("run.passed"));
    return outcome("error", T("run.unknown"));
  }
  function problemsList(el, problems, intro) {
    el.textContent = "";
    if (!problems || !problems.length) return;
    el.appendChild(h("p", {}, intro || T("ed.problems")));
    const ul = h("ul");
    problems.forEach((p) => {
      let txt = p.message || T(p.key);
      if (p.where) txt += " (" + p.where + ")";
      if (p.line) txt += " " + T("ed.line", { n: p.line });
      if (p.detail) txt += ": " + p.detail;
      ul.appendChild(h("li", {}, txt));
    });
    el.appendChild(ul);
  }

  /* ---------------------------------------------------------------- my cases */
  async function refreshCases() {
    const box = document.getElementById("my-cases");
    let data;
    try { data = await api("GET", API + "/cases"); } catch (e) { box.textContent = e.message; return; }
    box.textContent = "";
    if (!data.cases.length) { box.appendChild(h("p", {}, box.dataset.empty)); return; }
    const wrap = h("div", { class: "table-wrap", role: "region", tabindex: "0", "aria-labelledby": "h-mine" });
    const tbl = h("table");
    tbl.appendChild(h("caption", { class: "visually-hidden" }, T("tool.mine")));
    const tr = h("tr");
    [T("cases.name"), T("cases.changed"), T("cases.actions")].forEach((c) => tr.appendChild(h("th", { scope: "col" }, c)));
    const thead = h("thead"); thead.appendChild(tr); tbl.appendChild(thead);
    const tb = h("tbody");
    data.cases.forEach((c) => {
      const r = h("tr");
      r.appendChild(h("th", { scope: "row", class: "mono" }, c.name));
      r.appendChild(h("td", {}, when(c.modified)));
      const td = h("td");
      const acts = h("span", { class: "actions" });
      const mk = (label, fn, cls) => {
        const b = h("button", { type: "button", class: cls });
        b.appendChild(document.createTextNode(label));
        b.appendChild(h("span", { class: "visually-hidden" }, " " + c.name));
        b.addEventListener("click", fn);
        acts.appendChild(b);
      };
      mk(T("btn.edit"), () => openEditor({ from: "case", name: c.name }));
      mk(T("btn.run"), () => startRun("case", c.name));
      const dl = h("a", { class: "button", href: API + "/cases/" + encodeURIComponent(c.name) + "/download", download: c.name });
      dl.appendChild(document.createTextNode(T("btn.download")));
      dl.appendChild(h("span", { class: "visually-hidden" }, " " + c.name));
      acts.appendChild(dl);
      mk(T("btn.delete"), async () => {
        if (!window.confirm(T("cases.confirm_delete", { name: c.name }))) return;
        try { await api("DELETE", API + "/cases/" + encodeURIComponent(c.name)); say(T("cases.deleted", { name: c.name })); }
        catch (e) { say(e.message); }
        refreshCases();
        document.getElementById("h-mine").focus();
      }, "danger");
      td.appendChild(acts); r.appendChild(td); tb.appendChild(r);
    });
    tbl.appendChild(tb); wrap.appendChild(tbl); box.appendChild(wrap);
  }
  document.getElementById("h-mine") && document.getElementById("h-mine").setAttribute("tabindex", "-1");

  /* ---------------------------------------------------------------- editor */
  function caseTypeOf(doc) {
    const s = doc && doc.schema;
    return caseTypes.find((c) => c.schema === s) || { keys: [] };
  }
  async function openEditor(src) {
    let text = "", name = "";
    try {
      if (src.from === "example") {
        const j = await api("GET", API + "/examples/" + src.name.split("/").map(encodeURIComponent).join("/"));
        text = j.yaml;
        name = "my_" + src.name.split("/").pop().replace(/\.ya?ml$/, "") + ".yaml";
      } else if (src.from === "case") {
        const j = await api("GET", API + "/cases/" + encodeURIComponent(src.name));
        text = j.yaml; name = j.name;
      } else {
        const kind = (caseTypes.find((c) => c.schema === src.schema) || {}).kind || "case";
        text = "schema: " + src.schema + "\ntitle: \n";
        name = "new_" + kind + ".yaml";
      }
    } catch (e) { say(e.message); return; }
    renderEditor(text, name, src);
  }

  function renderEditor(text, name, src) {
    const sec = document.getElementById("editor");
    const box = document.getElementById("editor-body");
    sec.hidden = false;
    box.textContent = "";
    const ed = { mode: "form", text: text, doc: null, dirty: false, saved: src.from === "case" ? name : null, form: null };
    state.editor = ed;
    const intro = h("p", {}, src.from === "example" ? T("ed.from_example", { name: src.name })
      : src.from === "case" ? T("ed.from_case", { name: name }) : T("ed.new"));
    box.appendChild(intro);
    // name
    const nf = h("div", { class: "field" });
    nf.appendChild(h("label", { for: "ed-name" }, T("ed.name")));
    const nameIn = h("input", { id: "ed-name", class: "mono", value: name, size: 40, "aria-describedby": "ed-name-h",
      autocomplete: "off", spellcheck: "false" });
    nf.appendChild(nameIn);
    nf.appendChild(h("span", { id: "ed-name-h", class: "hint" }, T("ed.name_hint")));
    box.appendChild(nf);
    // tabs
    const tabs = h("div", { role: "tablist", "aria-label": T("ed.view") });
    const tForm = h("button", { type: "button", role: "tab", id: "tab-form", "aria-controls": "panel-form", "aria-selected": "true" }, T("ed.form"));
    const tYaml = h("button", { type: "button", role: "tab", id: "tab-yaml", "aria-controls": "panel-yaml", "aria-selected": "false", tabindex: "-1" }, T("ed.yaml"));
    tabs.appendChild(tForm); tabs.appendChild(tYaml);
    box.appendChild(tabs);
    const pForm = h("div", { role: "tabpanel", id: "panel-form", "aria-labelledby": "tab-form" });
    const pYaml = h("div", { role: "tabpanel", id: "panel-yaml", "aria-labelledby": "tab-yaml", hidden: true });
    pYaml.appendChild(h("label", { for: "ed-yaml" }, T("ed.yaml_label")));
    const ta = h("textarea", { id: "ed-yaml", class: "yaml", spellcheck: "false", "aria-describedby": "ed-yaml-h" });
    ta.value = text;
    pYaml.appendChild(ta);
    pYaml.appendChild(h("span", { id: "ed-yaml-h", class: "hint" }, T("ed.yaml_hint")));
    const formHost = h("div");
    pForm.appendChild(h("p", { class: "hint" }, T("ed.form_hint")));
    pForm.appendChild(formHost);
    box.appendChild(pForm); box.appendChild(pYaml);
    const probs = h("div", { class: "problems", id: "ed-problems", tabindex: "-1" });
    box.appendChild(probs);
    const savedMsg = h("p", { class: "saved", "aria-live": "polite" });
    // buttons
    const btns = h("div", { class: "buttons" });
    const bCheck = h("button", { type: "button" }, T("ed.check"));
    const bSave = h("button", { type: "button" }, T("ed.save"));
    const bRun = h("button", { type: "button", class: "primary" }, T("ed.save_run"));
    const bClose = h("button", { type: "button" }, T("ed.close"));
    [bCheck, bSave, bRun, bClose].forEach((b) => btns.appendChild(b));
    box.appendChild(btns);
    box.appendChild(savedMsg);

    async function toForm() {
      try {
        const j = await api("POST", API + "/parse", { yaml: ta.value });
        if (!j.data || typeof j.data !== "object" || Array.isArray(j.data)) {
          problemsList(probs, j.problems, T("ed.cannot_form")); probs.focus(); return false;
        }
        ed.doc = j.data;
        ed.form = window.C2OForm.build(formHost, ed.doc, { T: T, keys: caseTypeOf(ed.doc).keys, meta: caseFields,
          onChange: () => { ed.dirty = true; ed.formChanged = true; if (window.C2OVizApp) window.C2OVizApp.preview(pForm, TOOL, ed.form.getDoc(), T); } });
        if (window.C2OVizApp) window.C2OVizApp.preview(pForm, TOOL, ed.doc, T);
        ed.formChanged = false;
        problemsList(probs, j.problems);
        return true;
      } catch (e) { problemsList(probs, [{ message: e.message }]); return false; }
    }
    async function toYaml() {
      if (ed.formChanged) {
        const j = await api("POST", "/api/yaml/dump", { data: ed.form.getDoc() });
        ta.value = j.yaml;
        ed.formChanged = false;
      }
      return true;
    }
    async function select(mode, focusTab) {
      if (mode === ed.mode) return;
      const ok = mode === "yaml" ? await toYaml() : await toForm();
      if (!ok) return;
      ed.mode = mode;
      tForm.setAttribute("aria-selected", mode === "form" ? "true" : "false");
      tYaml.setAttribute("aria-selected", mode === "yaml" ? "true" : "false");
      tForm.tabIndex = mode === "form" ? 0 : -1;
      tYaml.tabIndex = mode === "yaml" ? 0 : -1;
      pForm.hidden = mode !== "form";
      pYaml.hidden = mode !== "yaml";
      if (focusTab) (mode === "form" ? tForm : tYaml).focus();
    }
    tForm.addEventListener("click", () => select("form"));
    tYaml.addEventListener("click", () => select("yaml"));
    tabs.addEventListener("keydown", (ev) => {
      if (ev.key === "ArrowRight" || ev.key === "ArrowLeft" || ev.key === "Home" || ev.key === "End") {
        ev.preventDefault();
        const next = (ev.key === "Home") ? "form" : (ev.key === "End") ? "yaml" : (ed.mode === "form" ? "yaml" : "form");
        select(next, true);
      }
    });
    ta.addEventListener("input", () => { ed.dirty = true; });

    async function currentText() {
      if (ed.mode === "form" && ed.formChanged) await toYaml();
      return ta.value;
    }
    async function check() {
      const j = await api("POST", API + "/parse", { yaml: await currentText() });
      problemsList(probs, j.problems);
      if (j.problems.length) { probs.focus(); return false; }
      say(T("ed.check_ok"));
      savedMsg.textContent = T("ed.check_ok");
      return true;
    }
    async function save() {
      const nm = nameIn.value.trim();
      nameIn.removeAttribute("aria-invalid");
      try {
        const j = await api("PUT", API + "/cases/" + encodeURIComponent(nm), { yaml: await currentText() });
        ed.saved = j.name; ed.dirty = false;
        nameIn.value = j.name;
        savedMsg.textContent = T("ed.saved", { name: j.name });
        problemsList(probs, j.problems);
        say(T("ed.saved", { name: j.name }));
        refreshCases();
        return j.name;
      } catch (e) {
        if (e.data && e.data.error === "err.case_name") { nameIn.setAttribute("aria-invalid", "true"); nameIn.focus(); }
        problemsList(probs, (e.data && e.data.problems) || [{ message: e.message }], e.message);
        if (!(e.data && e.data.error === "err.case_name")) probs.focus();
        return null;
      }
    }
    bCheck.addEventListener("click", check);
    bSave.addEventListener("click", save);
    bRun.addEventListener("click", async () => { const nm = await save(); if (nm) startRun("case", nm); });
    bClose.addEventListener("click", () => {
      if (ed.dirty && !window.confirm(T("ed.discard"))) return;
      sec.hidden = true; state.editor = null; box.textContent = "";
      document.getElementById("h-mine").focus();
    });
    toForm().then((ok) => {
      if (!ok) { ed.mode = "form"; select("yaml"); }
      document.getElementById("h-editor").focus();
    });
  }

  /* ---------------------------------------------------------------- runs */
  async function startRun(source, name) {
    try {
      const j = await api("POST", API + "/runs", { source: source, name: name, lang: LANG });
      state.watching = j.id;
      say(T("run.started", { name: name }));
      await refreshRuns();
    } catch (e) {
      say(e.message);
      const box = document.getElementById("result");
      box.textContent = "";
      const p = h("div", { class: "problems", tabindex: "-1" });
      problemsList(p, (e.data && e.data.problems) || [{ message: e.message }], e.message);
      box.appendChild(p);
      p.focus();
    }
  }

  async function refreshRuns() {
    const box = document.getElementById("runs");
    let data;
    try { data = await api("GET", API + "/runs"); } catch (e) { box.textContent = e.message; return; }
    state.runs = data.runs;
    box.textContent = "";
    if (!data.runs.length) {
      box.appendChild(h("p", {}, T("runs.none")));
    } else {
      const wrap = h("div", { class: "table-wrap", role: "region", tabindex: "0", "aria-labelledby": "runs-cap" });
      const tbl = h("table");
      tbl.appendChild(h("caption", { id: "runs-cap" }, T("runs.caption", { n: data.runs.length })));
      const tr = h("tr");
      [T("runs.started"), T("runs.case"), T("runs.outcome"), T("runs.actions")].forEach((c) => tr.appendChild(h("th", { scope: "col" }, c)));
      const thead = h("thead"); thead.appendChild(tr); tbl.appendChild(thead);
      const tb = h("tbody");
      data.runs.forEach((r) => {
        const row = h("tr");
        row.appendChild(h("td", {}, when(r.created)));
        const c = h("th", { scope: "row" });
        c.appendChild(h("span", { class: "mono" }, r.case || "–"));
        if (r.source === "example") c.appendChild(h("span", { class: "note" }, " (" + T("runs.example") + ")"));
        if (r.source === "worked") c.appendChild(h("span", { class: "note" }, " (" + T("runs.worked") + ")"));
        row.appendChild(c);
        const o = h("td"); o.appendChild(runOutcome(r)); row.appendChild(o);
        const a = h("td"); const acts = h("span", { class: "actions" });
        if (r.state !== "queued" && r.state !== "running") {
          const b = h("button", { type: "button", "data-run": r.id, "aria-pressed": state.shown === r.id ? "true" : "false" });
          b.appendChild(document.createTextNode(T("btn.show")));
          b.appendChild(h("span", { class: "visually-hidden" }, " " + (r.case || "") + " " + when(r.created)));
          b.addEventListener("click", () => showRun(r.id, true));
          acts.appendChild(b);
          const dl = h("a", { class: "button", href: API + "/runs/" + r.id + "/download" });
          dl.appendChild(document.createTextNode(T("btn.download_zip")));
          dl.appendChild(h("span", { class: "visually-hidden" }, " " + (r.case || "")));
          acts.appendChild(dl);
        }
        a.appendChild(acts); row.appendChild(a); tb.appendChild(row);
      });
      tbl.appendChild(tb); wrap.appendChild(tbl); box.appendChild(wrap);
      box.appendChild(h("p", { class: "note" }, T("runs.queue", data.queue)));
    }
    const busy = data.runs.some((r) => r.state === "queued" || r.state === "running");
    if (state.watching) {
      const w = data.runs.find((r) => r.id === state.watching);
      if (w && w.state !== "queued" && w.state !== "running") {
        state.watching = null;
        say(T("run.finished", { name: w.case, outcome: runOutcome(w).textContent }));
        showRun(w.id, false);
      }
    }
    window.clearTimeout(state.pollTimer);
    if (busy) state.pollTimer = window.setTimeout(refreshRuns, 1500);
  }

  async function showRun(id, focus) {
    const box = document.getElementById("result");
    let r;
    try { r = await api("GET", API + "/runs/" + id); } catch (e) { box.textContent = e.message; return; }
    state.shown = id;
    box.textContent = "";
    const st = r.status || {};
    const head = h("h3", { id: "result-h", tabindex: "-1" }, T("res.heading", { name: st.case || "" }));
    box.appendChild(head);
    if (r.title) box.appendChild(h("p", { class: "lead" }, r.title));
    if (st.source === "worked") box.appendChild(h("p", { class: "note" }, T("res.worked_note")));
    // mission context and seeding (stored and shown, not yet enforced)
    if (st.context || (st.seeded_from && st.seeded_from.length)) {
      const dl = h("dl", { class: "stats" });
      if (st.context) {
        [["phase", "meta.phase"], ["element", "meta.element"], ["baseline", "meta.baseline"]].forEach((p) => {
          if (st.context[p[0]]) { dl.appendChild(h("dt", {}, T(p[1]))); dl.appendChild(h("dd", {}, st.context[p[0]])); }
        });
      }
      (st.seeded_from || []).forEach((s) => {
        dl.appendChild(h("dt", {}, T("meta.seeded_from")));
        dl.appendChild(h("dd", {}, [s.tool, s.case, s.output].filter(Boolean).join(" / ") +
          (s.value !== undefined ? " = " + s.value : "")));
      });
      box.appendChild(h("p", { class: "note" }, T("meta.not_enforced")));
      box.appendChild(dl);
    }
    // summary: words first
    const checks = r.checks || [];
    const failed = checks.filter((c) => !c.passed).length;
    let kind = "pass", line;
    if (st.state === "timeout") { kind = "error"; line = T("res.timeout"); }
    else if (st.state !== "done") { kind = "error"; line = T("res.error"); }
    else if (failed || r.exit_code === 1 || r.passed === false) { kind = "fail"; line = T("res.failed", { f: failed, n: checks.length }); }
    else { line = checks.length ? T("res.passed", { n: checks.length }) : T("res.passed_nochecks"); }
    const sb = h("div", { class: "summary-box " + kind });
    const p = h("p"); p.appendChild(outcome(kind, kind === "pass" ? T("run.passed") : kind === "fail" ? T("run.not_passed") : T("run.failed")));
    sb.appendChild(p);
    sb.appendChild(h("p", {}, line));
    if (r.error) sb.appendChild(h("p", { class: "mono" }, r.error));
    if (st.state !== "done" && r.denied) sb.appendChild(h("p", {}, T("res.denied")));
    if (r.seconds) sb.appendChild(h("p", { class: "note" }, T("res.seconds", { s: r.seconds })));
    box.appendChild(sb);
    // graphic view (static/viz): verdicts and pictures before the tables
    const drewViz = !!(r.viz && window.C2OVizApp && window.C2OVizApp.result(box, r, T));
    // downloads
    const dl = h("p", { class: "buttons" });
    const z = h("a", { class: "button", href: API + "/runs/" + id + "/download" }, T("btn.download_zip"));
    dl.appendChild(z);
    if (st.source === "case" || st.source === "worked") {
      dl.appendChild(h("a", { class: "button", href: API + "/cases/" + encodeURIComponent(st.case) + "/download" }, T("btn.download_case")));
    }
    box.appendChild(dl);
    // checks
    if (checks.length) {
      box.appendChild(h("h4", {}, T("res.checks")));
      const wrap = h("div", { class: "table-wrap", role: "region", tabindex: "0", "aria-label": T("res.checks") });
      const tbl = h("table");
      const tr = h("tr");
      [T("res.check"), T("res.result"), T("res.detail")].forEach((c) => tr.appendChild(h("th", { scope: "col" }, c)));
      const th = h("thead"); th.appendChild(tr); tbl.appendChild(th);
      const tb = h("tbody");
      checks.forEach((c) => {
        const row = h("tr");
        row.appendChild(h("th", { scope: "row" }, c.name));
        const td = h("td"); td.appendChild(outcome(c.passed ? "pass" : "fail", c.passed ? T("res.pass") : T("res.fail"))); row.appendChild(td);
        row.appendChild(h("td", {}, c.detail));
        tb.appendChild(row);
      });
      tbl.appendChild(tb); wrap.appendChild(tbl); box.appendChild(wrap);
    }
    // custom view
    if (!drewViz && r.view && r.view.charts && r.view.charts.length && window.C2OChart) {
      box.appendChild(h("h4", {}, T("res.view")));
      r.view.charts.forEach((c) => window.C2OChart.draw(box, c, T));
    }
    // figures from the tool
    if ((r.figures || []).length) {
      box.appendChild(h("h4", {}, T("res.figures")));
      r.figures.forEach((f) => {
        const fig = h("figure", { class: "png" });
        fig.appendChild(h("img", { src: API + "/runs/" + id + "/files/" + encodeURIComponent(f),
          alt: T("res.figure_alt", { name: f }), loading: "lazy" }));
        fig.appendChild(h("figcaption", { class: "mono" }, f));
        box.appendChild(fig);
      });
    }
    // NUMBERS rows
    if (r.numbers && r.numbers.rows && r.numbers.rows.length) {
      box.appendChild(h("h4", {}, T("res.numbers")));
      box.appendChild(h("p", { class: "note" }, T("res.numbers_hint")));
      const wrap = h("div", { class: "table-wrap", role: "region", tabindex: "0", "aria-label": T("res.numbers") });
      const tbl = h("table");
      const tr = h("tr"); r.numbers.head.forEach((c) => tr.appendChild(h("th", { scope: "col" }, c)));
      const th = h("thead"); th.appendChild(tr); tbl.appendChild(th);
      const tb = h("tbody");
      r.numbers.rows.forEach((row) => {
        const rr = h("tr");
        row.forEach((c, i) => rr.appendChild(h(i === 0 ? "th" : "td", i === 0 ? { scope: "row" } : { class: i === 1 ? "num" : undefined }, c)));
        tb.appendChild(rr);
      });
      tbl.appendChild(tb); wrap.appendChild(tbl); box.appendChild(wrap);
    }
    // the tool's own Markdown result (rendered and escaped on the server)
    if (r.markdown_html) {
      const det = h("details", { open: true });
      det.appendChild(h("summary", {}, T("res.full")));
      const div = h("div", { class: "result-md" });
      div.innerHTML = r.markdown_html;
      det.appendChild(div);
      box.appendChild(det);
    }
    // other files
    const others = (r.files || []).filter((f) => (r.figures || []).indexOf(f) < 0);
    if (others.length) {
      box.appendChild(h("h4", {}, T("res.files")));
      const ul = h("ul");
      others.forEach((f) => {
        const li = h("li");
        li.appendChild(h("a", { href: API + "/runs/" + id + "/files/" + encodeURIComponent(f), class: "mono" }, f));
        ul.appendChild(li);
      });
      box.appendChild(ul);
    }
    if (r.stderr) {
      const det = h("details");
      det.appendChild(h("summary", {}, T("res.log")));
      det.appendChild(h("pre", { class: "code", tabindex: "0" }, r.stderr));
      box.appendChild(det);
    }
    if (focus) head.focus();
    refreshRunsPressed();
  }
  function refreshRunsPressed() {
    document.querySelectorAll("#runs button[data-run]").forEach((b) =>
      b.setAttribute("aria-pressed", b.dataset.run === state.shown ? "true" : "false"));
  }

  /* ---------------------------------------------------------------- wiring */
  document.addEventListener("click", (ev) => {
    const b = ev.target.closest("button[data-act]");
    if (!b) return;
    const act = b.dataset.act;
    if (act === "run-example") startRun("example", b.dataset.name);
    else if (act === "edit-example") openEditor({ from: "example", name: b.dataset.name });
    else if (act === "new-case") openEditor({ from: "new", schema: b.dataset.schema });
  });

  async function init() {
    try {
      const j = await (await fetch("/api/i18n?lang=" + LANG, { credentials: "same-origin" })).json();
      CAT = j.t || {};
    } catch (e) { CAT = {}; }
    if (!TOOL) return;
    refreshCases();
    refreshRuns();
  }
  init();
})();
