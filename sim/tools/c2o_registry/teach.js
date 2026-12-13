/* C2O instructor view (sim/tools/c2o_registry/views.py, /teach). For a class's teaching team
 * (instructor or teaching assistant) and the owner. The server checks every request; a hidden
 * control is never the guard. Strings come from the page (B.S, English keys). */
const B = JSON.parse(document.getElementById("ad-boot").textContent);
const S = B.S || {};
const T = (k, v = {}) => String(S[k] ?? k).replace(/\{\{(\w+)\}\}/g, (m, n) => (v[n] ?? m));
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];
const body = $("#ad-body");
const statusEl = $("#ad-status");
const LANG = B.lang === "fr" ? "fr" : "en";
const C = LANG === "fr" ? " : " : ": ";   // French puts a space before the colon
const LOC = LANG === "fr" ? "fr-CA" : "en-CA";
const TZ = "America/Toronto";
const CLS = B.cls;

function say(msg, kind = "") { statusEl.textContent = msg; statusEl.className = "ad-status" + (kind ? ` is-${kind}` : ""); }
async function api(method, path, data) {
  const headers = { "X-C2O-CSRF": B.csrf };
  let payload;
  if (data !== undefined) { headers["Content-Type"] = "application/json"; payload = JSON.stringify(data); }
  const r = await fetch(path, { method, headers, body: payload, credentials: "same-origin" });
  let d = null; try { d = await r.json(); } catch (e) { d = null; }
  return { ok: r.ok, status: r.status, data: d };
}
const fail = (r) => say(T("Not done: {{msg}}", { msg: (r.data && r.data.message) || `HTTP ${r.status}` }), "err");
const fmt = {
  time: (iso) => new Intl.DateTimeFormat(LOC, { timeZone: TZ, hour: "2-digit", minute: "2-digit", hour12: false }).format(new Date(iso)),
  when: (iso) => new Intl.DateTimeFormat(LOC, { timeZone: TZ, weekday: "long", day: "numeric", month: "long", hour: "2-digit", minute: "2-digit", hour12: false }).format(new Date(iso)),
  day: (iso) => new Intl.DateTimeFormat(LOC, { timeZone: TZ, weekday: "short", day: "numeric", month: "short" }).format(new Date(iso)),
  stamp: (iso) => iso ? new Intl.DateTimeFormat(LOC, { timeZone: TZ, hour: "2-digit", minute: "2-digit", hour12: false }).format(new Date(iso)) : "",
};
const qs = (extra = {}) => { const u = new URLSearchParams(); if (LANG === "fr") u.set("lang", "fr"); if (CLS) u.set("class", CLS); for (const [k, v] of Object.entries(extra)) u.set(k, v); const s = u.toString(); return s ? `?${s}` : ""; };
const teamLabel = (t) => T(t === "garnet" ? "Garnet" : "Grey");
const title = (s) => (s && s.title && (s.title[LANG] || s.title.en)) || (s && s.id) || "";
const nameOf = (p) => `${p.given} ${p.family}`;
const byName = (a, b) => (a.family + a.given).localeCompare(b.family + b.given, LOC);

function classPicker() {
  const host = $("#ad-classpick");
  if ((B.classes || []).length < 2) return;
  host.innerHTML = `<div class="ds-field"><label for="ad-cls">${esc(T("Class"))}</label>
    <select id="ad-cls" class="ds-select">${B.classes.map((c) => `<option value="${esc(c.id)}"${c.id === CLS ? " selected" : ""}>${esc(c.title[LANG] || c.id)}</option>`).join("")}</select></div>`;
  $("#ad-cls").addEventListener("change", (e) => { const u = new URL(location.href); u.searchParams.set("class", e.target.value); location.assign(u); });
}

function slotLine(s) {
  const who = s.audience === "team" ? teamLabel(s.team) : s.audience === "instructors" ? T("instructors") : T("the whole class");
  const cons = s.sim && s.sim.on_console ? ` · ${T("On console")}${C}${teamLabel(s.sim.on_console)}${s.sim.observing ? ` · ${T("Observing")}${C}${teamLabel(s.sim.observing)}` : ""}` : "";
  return `${fmt.when(s.starts_at)}–${fmt.time(s.ends_at)} · ${T(s.kind)} · ${who}${cons}`;
}

async function main() {
  if (!CLS) { body.innerHTML = `<p class="ad-p">${esc(T("You are not on the teaching team of a class yet."))}</p>`; return; }
  const [rt, rc, rk] = await Promise.all([api("GET", `/api/registry/teach/${CLS}`), api("GET", `/api/registry/classes/${CLS}`), api("GET", "/api/registry/catalog")]);
  if (!rt.ok) return fail(rt);
  const t = rt.data, cls = rc.ok ? rc.data : null, cat = rk.ok ? rk.data : { positions: [], design_roles: [] };
  const L = B.links || {};
  const cur = t.now.find((s) => s.kind === "sim") || t.now[0] || null;
  const focus = cur || t.today.find((s) => s.state === "later") || t.next[0] || null;
  const simSlot = focus && focus.kind === "sim" ? focus : null;

  const weekOpts = [`<option value="">${esc(T("from the calendar"))}</option>`, ...[...Array(12)].map((_, i) => `<option value="${i + 1}"${(t.settings || {}).week === i + 1 ? " selected" : ""}>${i + 1}</option>`)].join("");
  let html = `<section class="ad-sec" aria-labelledby="h-now"><h3 id="h-now">${esc(T(cur ? "Now" : "Next session"))}</h3>`;
  if (focus) {
    html += `<div class="vw-now"><p class="vw-big">${esc(title(focus))}</p><p>${esc(slotLine(focus))}</p>
      ${focus.note ? `<p>${esc(focus.note)}</p>` : ""}${focus.draft ? `<p><span class="ad-badge warn">${esc(T("draft"))}</span> ${esc(T("Draft: only instructors see it and the machines ignore it"))}</p>` : ""}</div>`;
  } else html += `<p class="ad-p">${esc(T("No session planned."))}</p>`;
  html += `<div class="ad-form"><div class="ds-field"><label for="tc-week">${esc(T("Course week"))}</label><select id="tc-week" class="ds-select" aria-describedby="tc-week-h">${weekOpts}</select>
      <span class="hint" id="tc-week-h">${esc(T("Now: week {{n}}. The task lists and the decision-log file names follow the course week.", { n: t.week ?? "–" }))}</span></div></div></section>`;

  // the simulator
  if (simSlot) {
    const a = (simSlot.agent || {}).loaded;
    const pick = simSlot.pick || {};
    const scen = (t.scenarios[(simSlot.sim || {}).config || "eosat1"] || []);
    const ordered = [...(pick.failures || []), ...scen.filter((x) => !(pick.failures || []).includes(x))];
    const bps = [(simSlot.sim.start || {}).name, ...(simSlot.sim.also || [])].filter(Boolean);
    const can = t.can_drive && t.link_up;
    const why = !t.can_drive ? T("This server does not drive the simulator (laptop or fixture run). Use the instructor console.") : !t.link_up ? T("The simulator is not connected. It runs only in simulator slots.") : "";
    html += `<section class="ad-sec" aria-labelledby="h-sim"><h3 id="h-sim">${esc(T("Simulator"))}</h3>
      <dl class="ad-kv"><dt>${esc(T("Start point"))}</dt><dd class="ds-id">${esc((simSlot.sim.start || {}).name || T("cold boot"))}</dd>
        <dt>${esc(T("Loaded by the registry"))}</dt><dd>${a ? esc(a.ok ? T("at {{t}}", { t: fmt.stamp(a.at) }) + (a.held ? ` · ${T("frozen until you start it")}` : "") : T("failed at {{t}}: {{why}}", { t: fmt.stamp(a.at), why: a.error || "" })) : esc(T("not yet (from 15 minutes before the slot)"))}</dd>
        <dt>${esc(T("Simulator link"))}</dt><dd>${esc(T(t.link_up ? "connected" : "not connected"))}</dd></dl>
      ${why ? `<p class="ds-banner info" role="note">${esc(why)}</p>` : ""}
      <div class="ad-acts"><button type="button" class="ds-btn primary" data-act="resume"${can ? "" : " disabled"}>${esc(T("Start (resume the simulator)"))}</button>
        <button type="button" class="ds-btn" data-act="freeze"${can ? "" : " disabled"}>${esc(T("Pause (freeze the simulator)"))}</button></div>
      <div class="ad-acts"><label for="tc-bp">${esc(T("Breakpoint of this slot"))}</label><select id="tc-bp" class="ds-select" style="width:auto">${bps.map((b) => `<option>${esc(b)}</option>`).join("")}</select>
        <button type="button" class="ds-btn" data-act="load"${can && bps.length ? "" : " disabled"}>${esc(T("Load it and freeze"))}</button></div>
      <div class="ad-acts"><label for="tc-sc">${esc(T("Failure scenario"))}</label><select id="tc-sc" class="ds-select" style="width:auto">${ordered.map((x) => `<option value="${esc(x)}">${esc(x)}${(pick.failures || []).includes(x) ? ` (${esc(T("your pick"))})` : ""}</option>`).join("")}</select>
        <button type="button" class="ds-btn" data-act="scenario"${can && ordered.length ? "" : " disabled"}>${esc(T("Start this scenario"))}</button>
        <button type="button" class="ds-btn ghost" data-act="stop_scenario"${can ? "" : " disabled"}>${esc(T("Stop the scenario"))}</button></div>
      <p class="ad-sub">${esc(T("The pause for the break and the console plan by position are on the class panel, which also notes them in the console log."))}</p></section>`;
  }

  // operations screens
  const link = (href, label) => href ? `<li><a href="${esc(href)}" target="_blank" rel="noopener">${esc(T(label))}</a></li>` : "";
  html += `<section class="ad-sec" aria-labelledby="h-ops"><h3 id="h-ops">${esc(T("Screens for the session"))}</h3>
    <ul class="vw-links">${link(L.seats, "Class panel (teams on console, pause, observers' comments: release)")}${link(L.crew, "Instructor console (Crew view)")}${link(L.design ? `${L.design.replace(/\/$/, "")}/` : "", "SpaceCDF (Seats, Roles)")}${B.owner ? `<li><a href="/admin/today${qs()}">${esc(T("Administration"))}</a></li>` : ""}</ul>
    <p class="ad-sub">${esc(T("Observers' comments stay private until you release them on the class panel."))}</p></section>`;

  // the private pick for the next simulator slots
  if (t.sim_slots.length) {
    html += `<section class="ad-sec" aria-labelledby="h-pick"><h3 id="h-pick">${esc(T("Failure scenarios kept on the server"))}</h3>
      <p class="ad-p">${esc(T("Choose before class which scenarios you plan to start in each simulator slot. Only the teaching team sees this choice: it is never shown to students, never in the timetable they receive, and never in the repository."))}</p>
      <div class="ad-tablewrap"><table class="ds-table"><thead><tr><th scope="col">${esc(T("When"))}</th><th scope="col">${esc(T("What"))}</th><th scope="col">${esc(T("Failure scenarios"))}</th><th scope="col">${esc(T("Note"))}</th><th scope="col"><span class="ds-sr">${esc(T("Save"))}</span></th></tr></thead><tbody>
      ${t.sim_slots.map((s, i) => {
        const sc = t.scenarios[(s.sim || {}).config || "eosat1"] || [];
        const pk = (s.pick && s.pick.failures) || [];
        return `<tr><td>${esc(fmt.day(s.starts_at))} ${esc(s.start)}</td><td>${esc(title(s))}</td>
          <td><details><summary>${esc(pk.length ? pk.join(", ") : T("none chosen"))} <span class="ad-sub">(${esc(T("change"))})</span></summary>
            <fieldset class="ad-fs"><legend class="ds-sr">${esc(T("Failure scenarios"))} · ${esc(title(s))}</legend><div class="ad-checks">${sc.map((x) => `<label><input type="checkbox" data-pk="${i}" value="${esc(x)}"${pk.includes(x) ? " checked" : ""}>${esc(x)}</label>`).join("") || `<span class="ad-empty">${esc(T("none"))}</span>`}</div></fieldset></details></td>
          <td><label class="ds-sr" for="pn-${i}">${esc(T("Note"))} · ${esc(title(s))}</label><input id="pn-${i}" class="ds-input" style="min-width:16ch" maxlength="400" value="${esc((s.pick && s.pick.note) || "")}"></td>
          <td><button type="button" class="ds-btn sm" data-pksave="${i}">${esc(T("Save"))}<span class="ds-sr"> ${esc(title(s))}</span></button></td></tr>`;
      }).join("")}</tbody></table></div></section>`;
  }

  // who is where
  if (cls) {
    const people = cls.people.filter((p) => p.status === "active").sort(byName);
    const roleLabel = (key) => key.split("+").map((x) => { const r = (cat.design_roles || []).find((y) => y.id === x); return r ? r[LANG] : x; }).join(" + ");
    const posLabel = (p) => { const x = (cat.positions || []).find((y) => y.id === p); return x ? x[LANG] : p; };
    const roles = (pid) => Object.entries(cls.design.roles || {}).filter(([, v]) => v.includes(pid)).map(([k]) => roleLabel(k));
    const team = (pid) => (cls.teams.garnet.members.includes(pid) ? "garnet" : cls.teams.grey.members.includes(pid) ? "grey" : "");
    const pos = (pid) => { const out = []; for (const tm of ["garnet", "grey"]) for (const [p, d] of Object.entries((cls.ops || {})[tm] || {})) { if (d.operators.includes(pid)) out.push(`${posLabel(p)} (${teamLabel(tm)}, ${T("operator")})`); if (d.observers.includes(pid)) out.push(`${posLabel(p)} (${teamLabel(tm)}, ${T("observer")})`); } return out; };
    html += `<section class="ad-sec" aria-labelledby="h-who"><h3 id="h-who">${esc(T("Who is where"))}</h3>
      <div class="ds-field" style="max-width:320px"><label for="tc-q">${esc(T("Search by name"))}</label><input id="tc-q" class="ds-input" type="search" autocomplete="off"></div>
      <div class="ad-tablewrap"><table class="ds-table" id="tc-who"><thead><tr><th scope="col">${esc(T("Name"))}</th><th scope="col">${esc(T("Design roles"))}</th><th scope="col">${esc(T("Team"))}</th><th scope="col">${esc(T("Operations positions"))}</th></tr></thead><tbody>
      ${people.map((p) => `<tr data-n="${esc(nameOf(p).toLowerCase())}"><th scope="row">${esc(nameOf(p))}</th><td>${esc(roles(p.id).join(", ") || "–")}</td><td>${esc(team(p.id) ? teamLabel(team(p.id)) : T("No team"))}</td><td>${esc(pos(p.id).join("; ") || "–")}</td></tr>`).join("")}</tbody></table></div>
      ${(cls.staff || []).length ? `<p class="ad-sub">${esc(T("Teaching team"))}${C}${esc(cls.staff.map((m) => `${m.given} ${m.family} (${T(m.role === "ta" ? "teaching assistant" : "instructor")})`).join(", "))}</p>` : ""}</section>`;
    const sets = Object.entries(cls.staged || {});
    html += `<section class="ad-sec" aria-labelledby="h-sets"><h3 id="h-sets">${esc(T("Prepared sets"))}</h3>
      <p class="ad-p">${esc(T("Apply a set prepared before class in one action, for example when the class moves from everyone as customer to the subteams."))}</p>
      ${sets.length ? `<ul class="vw-plan">${sets.map(([k, v]) => `<li><span class="ds-id">${esc(k)}</span><span class="vw-row">${esc(v.title || "")} <button type="button" class="ds-btn sm primary" data-apply="${esc(k)}">${esc(T("Apply now"))}<span class="ds-sr"> ${esc(k)}</span></button></span></li>`).join("")}</ul>` : `<p class="ad-empty">${esc(T("none"))}</p>`}
      ${B.owner ? `<p class="ad-sub"><a href="/admin/roles${qs()}">${esc(T("Edit roles and teams"))}</a></p>` : ""}</section>`;
  }
  body.innerHTML = html;

  const q = $("#tc-q");
  if (q) q.addEventListener("input", () => { const v = q.value.trim().toLowerCase(); $$("#tc-who tbody tr").forEach((tr) => { tr.hidden = !!v && !tr.dataset.n.includes(v); }); });
  $("#tc-week").addEventListener("change", async (e) => {
    const r = await api("PUT", `/api/registry/classes/${CLS}/settings`, { week: e.target.value ? Number(e.target.value) : null });
    if (!r.ok) return fail(r);
    $("#tc-week-h").textContent = T("Now: week {{n}}. The task lists and the decision-log file names follow the course week.", { n: r.data.week ?? "–" });
    say(T("Saved."), "ok");
  });
  body.addEventListener("click", async (e) => {
    const act = e.target.closest("[data-act]");
    if (act) {
      const a = act.dataset.act;
      const payload = { action: a };
      if (a === "load") payload.name = $("#tc-bp").value;
      if (a === "scenario") {
        payload.name = $("#tc-sc").value;
        if (!confirm(T("Start the scenario {{name}} now?", { name: payload.name }))) return;
      }
      act.disabled = true;
      const r = await api("POST", `/api/registry/teach/${CLS}/sim`, payload);
      act.disabled = false;
      if (!r.ok) return fail(r);
      say(T({ resume: "Simulator running.", freeze: "Simulator frozen.", load: "Loaded and frozen. Start it when the class is ready.", scenario: "Scenario started.", stop_scenario: "Scenario stopped." }[a]), "ok");
      return;
    }
    const sv = e.target.closest("[data-pksave]");
    if (sv) {
      const i = Number(sv.dataset.pksave), s = t.sim_slots[i];
      const failures = $$(`[data-pk="${i}"]`).filter((c) => c.checked).map((c) => c.value);
      const r = await api("PUT", `/api/registry/teach/${CLS}/picks/${encodeURIComponent(s.id)}`, { failures, note: $(`#pn-${i}`).value });
      if (!r.ok) return fail(r);
      const sm = sv.closest("tr").querySelector("summary");
      if (sm) sm.firstChild.textContent = `${failures.length ? failures.join(", ") : T("none chosen")} `;
      say(T("Saved."), "ok");
      return;
    }
    const ap = e.target.closest("[data-apply]");
    if (ap) {
      if (!confirm(T("Apply {{name}} now? The roles and teams change for everyone at once.", { name: ap.dataset.apply }))) return;
      const r = await api("POST", `/api/registry/classes/${CLS}/staged/${encodeURIComponent(ap.dataset.apply)}/apply`, {});
      if (!r.ok) return fail(r);
      say(T("Applied."), "ok"); location.reload();
    }
  });
}

classPicker();
main().catch((e) => say(String((e && e.message) || e), "err"));
