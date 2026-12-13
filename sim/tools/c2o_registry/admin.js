/* C2O admin pages (sim/tools/c2o_registry/admin.py). Instructors only; the server checks every
 * request, hiding a control is never the guard. Strings come from the page (B.S, English keys).
 * Keyboard: every drag and drop has a select-then-add alternative (WCAG 2.2, 2.5.7). */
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
let dirty = false;

function say(msg, kind = "") {
  statusEl.textContent = msg;
  statusEl.className = "ad-status" + (kind ? ` is-${kind}` : "");
}
window.addEventListener("beforeunload", (e) => { if (dirty) { e.preventDefault(); e.returnValue = ""; } });

async function api(method, path, data, { etag, form } = {}) {
  const headers = { "X-C2O-CSRF": B.csrf };
  let payload;
  if (form) payload = form;
  else if (data !== undefined) { headers["Content-Type"] = "application/json"; payload = JSON.stringify(data); }
  if (etag !== undefined && etag !== null) headers["If-Match"] = `"${etag}"`;
  const r = await fetch(path, { method, headers, body: payload, credentials: "same-origin" });
  let d = null;
  try { d = await r.json(); } catch (e) { d = null; }
  const tag = (r.headers.get("ETag") || "").replace(/"/g, "");
  return { ok: r.ok, status: r.status, data: d, rev: tag === "" ? null : Number(tag) };
}

function fail(r) {
  if (r.status === 409 && r.data && r.data.error === "stale") {
    say(T("Someone else changed this class. Reload the page to see their change, then try again."), "err");
  } else {
    say(T("Not saved: {{msg}}", { msg: (r.data && r.data.message) || `HTTP ${r.status}` }), "err");
  }
}

const fmt = {
  day: (iso) => new Intl.DateTimeFormat(LOC, { timeZone: TZ, weekday: "short", day: "numeric", month: "short" }).format(new Date(iso)),
  time: (iso) => new Intl.DateTimeFormat(LOC, { timeZone: TZ, hour: "2-digit", minute: "2-digit", hour12: false }).format(new Date(iso)),
  when: (iso) => new Intl.DateTimeFormat(LOC, { timeZone: TZ, weekday: "long", day: "numeric", month: "long", hour: "2-digit", minute: "2-digit", hour12: false }).format(new Date(iso)),
  stamp: (iso) => iso ? new Intl.DateTimeFormat(LOC, { timeZone: TZ, dateStyle: "medium", timeStyle: "short" }).format(new Date(iso)) : "",
};
const qs = (extra = {}) => {
  const u = new URLSearchParams();
  if (LANG === "fr") u.set("lang", "fr");
  if (CLS) u.set("class", CLS);
  for (const [k, v] of Object.entries(extra)) u.set(k, v);
  const s = u.toString();
  return s ? `?${s}` : "";
};
const nameOf = (p) => `${p.given} ${p.family}`;
const byName = (a, b) => (a.family + a.given).localeCompare(b.family + b.given, LOC);
const roleLabel = (key, cat) => key.split("+").map((s) => {
  const r = (cat.design_roles || []).find((x) => x.id === s);
  return r ? r[LANG] : s;
}).join(" + ");
const teamLabel = (t) => T(t === "garnet" ? "Garnet" : "Grey");
const posLabel = (p, cat) => { const x = (cat.positions || []).find((y) => y.id === p); return x ? x[LANG] : p; };
/** Links to the instructor's operations views (WP5): the class panel on mission control's seat page
 * and the instructor console, whose Crew view holds the same panel. */
function crewLinks() {
  const L = B.links || {};
  if (!L.seats && !L.crew) return "";
  const a = (href, label) => href ? `<a href="${esc(href)}" target="_blank" rel="noopener">${esc(T(label))}</a>` : "";
  return `<p class="ad-p">${esc(T("During an operations session, the class panel (teams on console per position, pause, breakpoints, observers' comments) is on:"))} ${[a(L.seats, "Mission control, seat page"), a(L.crew, "Instructor console, Crew view")].filter(Boolean).join(" · ")}</p>`;
}

function classPicker() {
  const host = $("#ad-classpick");
  if (!B.classes.length) return;
  host.innerHTML = `<div class="ds-field"><label for="ad-cls">${esc(T("Class"))}</label>
    <select id="ad-cls" class="ds-select">${B.classes.map((c) => `<option value="${esc(c.id)}"${c.id === CLS ? " selected" : ""}>${esc(c.title[LANG] || c.id)}</option>`).join("")}</select></div>`;
  $("#ad-cls").addEventListener("change", (e) => {
    const u = new URL(location.href); u.searchParams.set("class", e.target.value); location.assign(u);
  });
}

function download(name, obj) {
  const blob = new Blob([JSON.stringify(obj, null, 1)], { type: "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob); a.download = name; document.body.appendChild(a); a.click();
  setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
}

/* ── people picker shared by the role and team editors ─────────────────── */
function peoplePicker(host, people, { onDragStart, extra = () => "" }) {
  const sel = new Set();
  host.innerHTML = `<div class="ds-field"><label for="ad-q">${esc(T("Search by name"))}</label>
      <input id="ad-q" class="ds-input" type="search" autocomplete="off"></div>
    <div class="ad-acts"><button type="button" class="ds-btn sm" id="ad-all">${esc(T("Select all shown"))}</button>
      <button type="button" class="ds-btn sm" id="ad-none">${esc(T("Clear the selection"))}</button>
      <span class="ad-sub" id="ad-nsel" aria-live="polite"></span></div>
    <ul id="ad-plist" aria-label="${esc(T("People in the class"))}"></ul>`;
  const list = $("#ad-plist", host);
  const paint = () => {
    const q = $("#ad-q", host).value.trim().toLowerCase();
    list.innerHTML = people.filter((p) => !q || nameOf(p).toLowerCase().includes(q)).map((p) =>
      `<li draggable="true" data-pid="${esc(p.id)}"><label><input type="checkbox" value="${esc(p.id)}"${sel.has(p.id) ? " checked" : ""}>
        <span>${esc(nameOf(p))}</span></label><span class="meta">${extra(p)}</span></li>`).join("");
    $("#ad-nsel", host).textContent = T("{{n}} selected", { n: sel.size });
  };
  host.addEventListener("input", (e) => { if (e.target.id === "ad-q") paint(); });
  host.addEventListener("change", (e) => {
    if (e.target.type !== "checkbox") return;
    if (e.target.checked) sel.add(e.target.value); else sel.delete(e.target.value);
    $("#ad-nsel", host).textContent = T("{{n}} selected", { n: sel.size });
  });
  $("#ad-all", host).addEventListener("click", () => { $$("#ad-plist input", host).forEach((c) => sel.add(c.value)); paint(); });
  $("#ad-none", host).addEventListener("click", () => { sel.clear(); paint(); });
  host.addEventListener("dragstart", (e) => {
    const li = e.target.closest("li[data-pid]"); if (!li) return;
    const ids = sel.has(li.dataset.pid) ? [...sel] : [li.dataset.pid];
    e.dataTransfer.setData("text/plain", JSON.stringify(ids)); e.dataTransfer.effectAllowed = "copy";
    if (onDragStart) onDragStart(ids);
  });
  paint();
  return { selected: () => [...sel], clear: () => { sel.clear(); paint(); }, repaint: paint };
}

function dropZone(el, onDrop) {
  el.addEventListener("dragover", (e) => { e.preventDefault(); el.classList.add("is-over"); });
  el.addEventListener("dragleave", () => el.classList.remove("is-over"));
  el.addEventListener("drop", (e) => {
    e.preventDefault(); el.classList.remove("is-over");
    try { onDrop(JSON.parse(e.dataTransfer.getData("text/plain")) || []); } catch (err) { /* not ours */ }
  });
}

function chips(ids, people, label, removeTitle) {
  if (!ids.length) return `<p class="ad-empty">${esc(T("Nobody yet"))}</p>`;
  const by = Object.fromEntries(people.map((p) => [p.id, p]));
  return `<ul class="ad-chips">${ids.map((id) => {
    const n = by[id] ? nameOf(by[id]) : id;
    return `<li class="ad-chip">${esc(n)}<button type="button" data-rm="${esc(id)}" aria-label="${esc(removeTitle(n))}" title="${esc(removeTitle(n))}">×</button></li>`;
  }).join("")}</ul>`;
}

/* ── Today: the landing page ─────────────────────────────────────────── */
const ATTN = {
  "controller-silent": "The timetable controller has not reported yet. Check with c2o schedule show.",
  "controller-stale": "The controller's last report is old ({{at}}). Check with c2o schedule show.",
  "controller-warning": "Controller: {{w}}",
  "controller-paused": "The controller is paused: it starts and stops nothing. Resume with c2o schedule resume.",
  "override-up": "Started by hand (c2o up) until {{until}}.",
  "override-down": "Stopped by hand (c2o down) until {{until}}.",
  "extended": "Extended until {{until}}.",
  "drafts": "Draft slots in the next two weeks: {{n}}, the first on {{first}}. Students do not see them and nothing starts for them.",
  "breakpoint-not-built": "{{date}}: the start point {{name}} is not built on the simulator yet. Run c2o breakpoints build outside class time (about 25 minutes).",
  "breakpoint-unknown": "{{date}}: the start point {{name}} is not in the simulator's list.",
  "breakpoints-never-read": "The simulator's breakpoint list has not been read yet. It is read while the simulator runs; c2o breakpoints check tests the course start points.",
  "no-pick": "{{date}}: no failure scenario chosen for the graded simulation {{slot}} (instructor view).",
  "clock-change": "The clocks change on {{date}}. Slots keep their Toronto clock time.",
  "load-failed": "The start point {{name}} of {{slot}} did not load. Load it from the instructor view or the instructor console.",
  "no-account": "People without an account yet: {{n}}. Accounts, Prepare a batch.",
  "batch-waiting": "Accounts in a batch not applied yet: {{n}}. Run c2o users import on your computer.",
  "account-missing": "Accounts no longer in the directory: {{n}}.",
  "no-2sv": "Accounts without 2-step verification: {{n}}.",
  "no-team": "People in no operations team, with simulator sessions coming: {{n}}.",
  "no-role": "People in no design role: {{n}}.",
};
async function todaySection() {
  const r = await api("GET", "/api/registry/admin/today");
  if (!r.ok) return fail(r);
  const d = r.data, L = B.links || {};
  const line = (s) => `${esc(fmt.time(s.starts_at))}–${esc(fmt.time(s.ends_at))} · ${esc(T(s.kind))} · ${esc((s.title && s.title[LANG]) || s.id)}${s.draft ? ` · <span class="ad-badge warn">${esc(T("draft"))}</span>` : ""}${s.audience === "team" ? ` · ${esc(teamLabel(s.team))}` : s.sim && s.sim.on_console ? ` · ${esc(T("On console"))}${C}${esc(teamLabel(s.sim.on_console))}` : ""}`;
  const onoff = (v) => `<span class="ad-badge ${v === "on" ? "ok" : ""}">${esc(T(v || "unknown"))}</span>`;
  const item = (a) => { const v = { ...a }; for (const k of ["until", "at"]) if (v[k]) v[k] = fmt.stamp(v[k]); for (const k of ["date", "first"]) if (v[k]) v[k] = fmt.day(`${v[k]}T17:00:00Z`); if (a.warning) v.w = a.warning.vm ? `${a.warning.vm}: ${a.warning.code}` : JSON.stringify(a.warning); return `<li><span class="ad-badge ${a.level === "warn" ? "warn" : "info"}">${esc(T(a.level === "warn" ? "check" : "note"))}</span> ${esc(T(ATTN[a.code] || a.code, v))}${a.class && B.classes.length > 1 ? ` <span class="ad-sub">(${esc(a.class)})</span>` : ""}</li>`; };
  const link = (href, label, ext = true) => href ? `<li><a href="${esc(href)}"${ext ? ' target="_blank" rel="noopener"' : ""}>${esc(T(label))}</a></li>` : "";
  body.innerHTML = `<section class="ad-sec" aria-labelledby="h-td"><h3 id="h-td">${esc(T("Today, {{d}}", { d: fmt.day(`${d.date}T17:00:00Z`) }))}</h3>
      ${d.today.length ? `<ul class="vw-plan">${d.today.map((s) => `<li>${line(s)}</li>`).join("")}</ul>` : `<p class="ad-p">${esc(T("No slot today."))}</p>`}
      ${d.next ? `<p class="ad-p">${esc(T("Next session"))}${C}${esc(fmt.when(d.next.starts_at))} · ${esc((d.next.title && d.next.title[LANG]) || d.next.id)}</p>` : ""}
      <p class="ad-sub">${esc(T("Times are Toronto time. A weekly copy keeps the same clock time across the change to summer time."))}</p></section>
    <section class="ad-sec" aria-labelledby="h-att"><h3 id="h-att">${esc(T("Needs attention"))}</h3>
      ${d.attention.length ? `<ul class="ad-attn">${d.attention.map(item).join("")}</ul>` : `<p class="ad-p">${esc(T("Nothing needs attention."))}</p>`}</section>
    <section class="ad-sec" aria-labelledby="h-on"><h3 id="h-on">${esc(T("What runs now"))}</h3>
      <div class="ad-tablewrap"><table class="ds-table"><thead><tr><th scope="col"><span class="ds-sr">VM</span></th><th scope="col">${esc(T("wanted"))}</th><th scope="col">${esc(T("actual"))}</th></tr></thead><tbody>
      ${[["ground", "Ground (design, tools, mission control)"], ["sim", "Simulator"], ["voice", "Voice"]].map(([k, l]) => `<tr><th scope="row">${esc(T(l))}</th><td>${onoff(d.wanted[k])}</td><td>${esc(d.actual[k] || T("unknown"))}</td></tr>`).join("")}</tbody></table></div>
      <dl class="ad-kv"><dt>${esc(T("Controller, last report"))}</dt><dd>${d.controller_at ? esc(fmt.stamp(d.controller_at)) : esc(T("none"))}</dd>
        <dt>${esc(T("Simulator link"))}</dt><dd>${esc(T(d.link_up ? "connected" : "not connected"))}</dd>
        <dt>${esc(T("Stops at"))}</dt><dd>${d.ground_off_at ? esc(fmt.stamp(d.ground_off_at)) : "–"}</dd></dl>
      <p class="ad-sub"><a href="/admin/platform${qs()}">${esc(T("Platform"))}</a></p></section>
    <section class="ad-sec" aria-labelledby="h-cl"><h3 id="h-cl">${esc(T("Your classes"))}</h3>
      <div class="ad-tablewrap"><table class="ds-table"><thead><tr><th scope="col">${esc(T("Class"))}</th><th scope="col" class="n">${esc(T("People"))}</th><th scope="col" class="n">${esc(T("Course week"))}</th><th scope="col" class="n">${esc(T("Teaching team"))}</th></tr></thead><tbody>
      ${d.classes.map((c) => `<tr><td><a href="/admin/classes${qs({ class: c.id })}">${esc(c.title[LANG] || c.id)}</a></td><td class="n">${c.people}</td><td class="n">${c.week ?? "–"}</td><td class="n">${c.staff}</td></tr>`).join("")}</tbody></table></div></section>
    <section class="ad-sec" aria-labelledby="h-tl"><h3 id="h-tl">${esc(T("Instructor screens of each tool"))}</h3>
      <ul class="vw-links">${link(`/teach${qs()}`, "Instructor view (today's session)", false)}${link(L.seats, "Mission control: class panel")}${link(L.crew, "Instructor console (Crew view)")}${link(L.design, "SpaceCDF: Seats and Roles")}</ul>
      <p class="ad-sub">${esc(T("In the instructor console, choose Crew in the list of views."))}</p></section>`;
}

/* ── Classes ─────────────────────────────────────────────────────────── */
async function classesSection() {
  const r = await api("GET", "/api/registry/admin/classes");
  if (!r.ok) return fail(r);
  const list = r.data.classes;
  let html = `<section class="ad-sec" aria-labelledby="h-cls"><h3 id="h-cls">${esc(T("Your classes"))}</h3>`;
  html += list.length ? `<div class="ad-tablewrap"><table class="ds-table"><thead><tr><th scope="col">${esc(T("Class"))}</th><th scope="col">${esc(T("Class id"))}</th>
      <th scope="col" class="n">${esc(T("People"))}</th><th scope="col">${esc(T("State"))}</th></tr></thead><tbody>${list.map((c) =>
      `<tr><td><a href="/admin/classes${qs({ class: c.id })}">${esc(c.title[LANG] || c.id)}</a></td><td class="ds-id">${esc(c.id)}</td>
        <td class="n">${c.people}</td><td>${esc(T(c.state))}</td></tr>`).join("")}</tbody></table></div>`
    : `<p class="ad-p">${esc(T("No class yet. Create one below."))}</p>`;
  html += `</section>`;
  if (CLS) html += `<section class="ad-sec" aria-labelledby="h-roster"><h3 id="h-roster">${esc(T("Roster"))}</h3><div id="ad-roster"></div></section>
    <section class="ad-sec" aria-labelledby="h-up"><h3 id="h-up">${esc(T("Upload a class list"))}</h3>
      <p class="ad-p">${esc(T("A CSV or XLSX file exported from the university's systems. Columns in English or French are recognised: given name, family name, e-mail, language, level. Other columns (student number, programme) are dropped and never kept."))}</p>
      <form id="ad-upform" class="ad-form"><div class="ds-field ad-wide"><label for="ad-file">${esc(T("Class list file"))}</label>
        <input id="ad-file" name="file" type="file" accept=".csv,.xlsx,text/csv,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" required></div>
        <div><button class="ds-btn primary" type="submit">${esc(T("Check the list"))}</button></div>
        <p class="ad-sub ad-wide">${esc(T("Nothing is saved until you apply. The file is read and then discarded."))}</p></form>
      <div id="ad-preview"></div></section>`;
  html += `<section class="ad-sec" aria-labelledby="h-new"><h3 id="h-new">${esc(T("Create a class"))}</h3>
    <form id="ad-newcls" class="ad-form">
      <div class="ds-field"><label for="nc-id">${esc(T("Class id"))}</label><input id="nc-id" class="ds-input" required pattern="[a-z0-9][a-z0-9-]{1,59}" aria-describedby="nc-id-h"><span class="hint" id="nc-id-h">${esc(T("Lower-case letters, digits and dashes, for example orbit-north-2027w."))}</span></div>
      <div class="ds-field"><label for="nc-en">${esc(T("Title in English"))}</label><input id="nc-en" class="ds-input" required maxlength="160"></div>
      <div class="ds-field"><label for="nc-fr">${esc(T("Title in French"))}</label><input id="nc-fr" class="ds-input" maxlength="160"></div>
      <div class="ds-field"><label for="nc-a">${esc(T("First day"))}</label><input id="nc-a" class="ds-input" type="date"></div>
      <div class="ds-field"><label for="nc-b">${esc(T("Last day"))}</label><input id="nc-b" class="ds-input" type="date"></div>
      <div><button class="ds-btn primary" type="submit">${esc(T("Create"))}</button></div></form></section>`;
  body.innerHTML = html;
  $("#ad-newcls").addEventListener("submit", async (e) => {
    e.preventDefault();
    const r2 = await api("POST", "/api/registry/admin/classes", { id: $("#nc-id").value.trim(), title_en: $("#nc-en").value, title_fr: $("#nc-fr").value, starts: $("#nc-a").value, ends: $("#nc-b").value });
    if (!r2.ok) return fail(r2);
    location.assign(`/admin/classes${qs({ class: r2.data.id })}`);
  });
  if (CLS) { await roster(); uploadForm(); await staffForm(); }
}

/** The teaching team (instructors and teaching assistants: the instructor view, no accounts) and
 * the course week. */
async function staffForm() {
  const r = await api("GET", `/api/registry/classes/${CLS}`);
  if (!r.ok) return;
  let rev = r.rev;
  const staff = (r.data.staff || []).map((m) => ({ ...m }));
  const st = r.data.settings || {};
  const sec = document.createElement("section");
  sec.className = "ad-sec"; sec.setAttribute("aria-labelledby", "h-staff");
  body.insertBefore(sec, body.children[1] || null);
  const paint = () => {
    sec.innerHTML = `<h3 id="h-staff">${esc(T("Teaching team"))}</h3>
      <p class="ad-p">${esc(T("Instructors and teaching assistants of this class open the instructor view: today's plan, who is where, start points, failure scenarios, prepared sets. They have no rights over accounts, class lists, the timetable or the platform."))}</p>
      <div class="ad-tablewrap"><table class="ds-table"><thead><tr><th scope="col">${esc(T("Given name"))}</th><th scope="col">${esc(T("Family name"))}</th><th scope="col">${esc(T("Account"))}</th><th scope="col">${esc(T("Role"))}</th><th scope="col"><span class="ds-sr">${esc(T("Remove"))}</span></th></tr></thead><tbody>
      ${staff.map((m, i) => `<tr><td><label class="ds-sr" for="sf-g-${i}">${esc(T("Given name"))}</label><input id="sf-g-${i}" class="ds-input" data-sf="${i}" data-k="given" value="${esc(m.given)}"></td>
        <td><label class="ds-sr" for="sf-f-${i}">${esc(T("Family name"))}</label><input id="sf-f-${i}" class="ds-input" data-sf="${i}" data-k="family" value="${esc(m.family)}"></td>
        <td><label class="ds-sr" for="sf-a-${i}">${esc(T("Account"))}</label><input id="sf-a-${i}" class="ds-input" data-sf="${i}" data-k="account" value="${esc(m.account)}"></td>
        <td><label class="ds-sr" for="sf-r-${i}">${esc(T("Role"))}</label><select id="sf-r-${i}" class="ds-select" data-sf="${i}" data-k="role"><option value="instructor"${m.role === "instructor" ? " selected" : ""}>${esc(T("instructor"))}</option><option value="ta"${m.role === "ta" ? " selected" : ""}>${esc(T("teaching assistant"))}</option></select></td>
        <td><button type="button" class="ds-btn sm danger" data-sfrm="${i}">${esc(T("Remove"))}<span class="ds-sr"> ${esc(m.account)}</span></button></td></tr>`).join("")}</tbody></table></div>
      <div class="ad-acts"><button type="button" class="ds-btn" id="sf-add">${esc(T("Add a member of the teaching team"))}</button><button type="button" class="ds-btn primary" id="sf-save">${esc(T("Save the teaching team"))}</button></div>
      <p class="ad-sub">${esc(T("Give them a c2o.live account with c2o users add (role student is enough). For the instructor screens of the simulator and mission control, add them to the instructors with c2o users role NAME instructor."))}</p>
      <h4 class="ds-h">${esc(T("Course week"))}</h4>
      <div class="ad-form"><div class="ds-field"><label for="sf-week">${esc(T("Course week"))}</label><select id="sf-week" class="ds-select"><option value="">${esc(T("from the calendar"))}</option>${[...Array(12)].map((_, i) => `<option value="${i + 1}"${st.week === i + 1 ? " selected" : ""}>${i + 1}</option>`).join("")}</select></div>
        <div class="ds-field"><label for="sf-breaks">${esc(T("Weeks without class (Mondays)"))}</label><input id="sf-breaks" class="ds-input" value="${esc((st.breaks || []).join(" "))}" aria-describedby="sf-breaks-h"><span class="hint" id="sf-breaks-h">${esc(T("Dates separated by spaces, for example 2027-02-15 2027-03-29."))}</span></div>
        <div><button type="button" class="ds-btn" id="sf-wsave">${esc(T("Save the course week"))}</button></div></div>`;
  };
  paint();
  sec.addEventListener("input", (e) => { const el = e.target.closest("[data-sf]"); if (el) { staff[Number(el.dataset.sf)][el.dataset.k] = el.value; dirty = true; } });
  sec.addEventListener("change", (e) => { const el = e.target.closest("[data-sf]"); if (el) { staff[Number(el.dataset.sf)][el.dataset.k] = el.value; dirty = true; } });
  sec.addEventListener("click", async (e) => {
    if (e.target.closest("#sf-add")) { staff.push({ given: "", family: "", account: "", role: "ta" }); paint(); $(`#sf-g-${staff.length - 1}`).focus(); return; }
    const rm = e.target.closest("[data-sfrm]"); if (rm) { staff.splice(Number(rm.dataset.sfrm), 1); dirty = true; paint(); return; }
    if (e.target.closest("#sf-save")) {
      const r2 = await api("PUT", `/api/registry/admin/classes/${CLS}/staff`, { staff }, { etag: rev });
      if (!r2.ok) return fail(r2);
      rev = r2.rev; dirty = false; say(T("Saved."), "ok"); return;
    }
    if (e.target.closest("#sf-wsave")) {
      const w = $("#sf-week").value;
      const r2 = await api("PUT", `/api/registry/classes/${CLS}/settings`, { week: w ? Number(w) : null, breaks: $("#sf-breaks").value.split(/\s+/).filter(Boolean) }, { etag: rev });
      if (!r2.ok) return fail(r2);
      rev = r2.rev; say(T("Saved. Course week now: {{n}}.", { n: r2.data.week ?? "–" }), "ok");
    }
  });
}

async function roster() {
  const host = $("#ad-roster");
  const r = await api("GET", `/api/registry/admin/classes/${CLS}/people`);
  if (!r.ok) return fail(r);
  let rev = r.rev;
  const people = r.data.people.slice().sort(byName);
  const lv = (v) => T(v === "grad" ? "Graduate" : "Undergraduate");
  const lg = (v) => T(v === "fr" ? "French" : "English");
  host.innerHTML = `<p class="ad-sub">${esc(T("{{n}} people", { n: people.filter((p) => p.status === "active").length }))}</p>
    <div class="ad-tablewrap"><table class="ds-table"><thead><tr><th scope="col">${esc(T("Family name"))}</th><th scope="col">${esc(T("Given name"))}</th>
    <th scope="col">${esc(T("Account"))}</th><th scope="col">${esc(T("Language"))}</th><th scope="col">${esc(T("Level"))}</th><th scope="col">${esc(T("Account state"))}</th>
    <th scope="col"><span class="ds-sr">${esc(T("Edit"))}</span></th></tr></thead><tbody>${people.map((p) =>
      `<tr${p.status !== "active" ? ' class="is-stale"' : ""}><td>${esc(p.family)}</td><td>${esc(p.given)}</td><td class="ds-id">${esc(p.account)}</td>
      <td>${esc(lg(p.lang))}</td><td>${esc(lv(p.level))}</td><td>${stateBadge(p.account_state)}</td>
      <td><div class="ad-acts"><button type="button" class="ds-btn sm" data-edit="${esc(p.id)}">${esc(T("Edit"))}<span class="ds-sr"> ${esc(nameOf(p))}</span></button>
      <button type="button" class="ds-btn sm danger" data-del="${esc(p.id)}">${esc(T("Remove"))}<span class="ds-sr"> ${esc(nameOf(p))}</span></button></div></td></tr>`).join("")}</tbody></table></div>
    <div class="ad-acts"><button type="button" class="ds-btn" id="ad-add">${esc(T("Add a person"))}</button></div>
    <div id="ad-removed" class="ad-p"></div>`;
  const dlg = personDialog(async (vals, pid) => {
    const r2 = pid ? await api("PUT", `/api/registry/admin/classes/${CLS}/people/${pid}`, vals, { etag: rev })
      : await api("POST", `/api/registry/admin/classes/${CLS}/people`, vals, { etag: rev });
    if (!r2.ok) { fail(r2); return false; }
    say(T("Saved."), "ok"); await roster(); return true;
  });
  $("#ad-add", host).addEventListener("click", () => dlg.open(null));
  host.addEventListener("click", async (e) => {
    const ed = e.target.closest("[data-edit]"); const del = e.target.closest("[data-del]");
    if (ed) dlg.open(people.find((p) => p.id === ed.dataset.edit));
    if (del) {
      const p = people.find((x) => x.id === del.dataset.del);
      if (!confirm(T("Remove {{name}} from the class?", { name: nameOf(p) }))) return;
      const r2 = await api("DELETE", `/api/registry/admin/classes/${CLS}/people/${p.id}`, undefined, { etag: rev });
      if (!r2.ok) return fail(r2);
      await roster();
      const out = $("#ad-removed");
      out.innerHTML = `<p>${esc(T("{{name}} is out of the class and of every role, team and position.", { name: nameOf(p) }))}</p>` +
        (["active", "suspended"].includes(r2.data.account_state) ? `<p>${esc(T("The account {{acct}} still exists. To delete it and free a place, run on your computer:", { acct: r2.data.account }))}</p><code class="ad-cmd">c2o users remove ${esc(r2.data.account)}</code>` : "");
      say(T("Saved."), "ok");
    }
  });
}

function stateBadge(s) {
  const k = { active: "ok", prepared: "info", suspended: "warn", missing: "err", error: "err" }[s] || "";
  const label = { none: "none", active: "active", prepared: "prepared", suspended: "suspended", missing: "missing", error: "error" }[s] || s;
  return `<span class="ad-badge ${k}">${esc(T(label))}</span>`;
}

function personDialog(onSave) {
  let dlg = $("#ad-pdlg");
  if (dlg) dlg.remove();
  dlg = document.createElement("dialog");
  dlg.id = "ad-pdlg"; dlg.className = "ad-dlg"; dlg.setAttribute("aria-labelledby", "ad-pdlg-h");
  dlg.innerHTML = `<h3 id="ad-pdlg-h"></h3><form method="dialog" class="ad-form" id="ad-pform">
    <div class="ds-field"><label for="pf-g">${esc(T("Given name"))}</label><input id="pf-g" class="ds-input" required maxlength="120" autocomplete="off"></div>
    <div class="ds-field"><label for="pf-f">${esc(T("Family name"))}</label><input id="pf-f" class="ds-input" required maxlength="120" autocomplete="off"></div>
    <div class="ds-field"><label for="pf-c">${esc(T("Contact address"))}</label><input id="pf-c" class="ds-input" type="email" maxlength="254" autocomplete="off"></div>
    <div class="ds-field"><label for="pf-a">${esc(T("Account"))}</label><input id="pf-a" class="ds-input" maxlength="64" autocomplete="off" aria-describedby="pf-a-h"><span class="hint" id="pf-a-h">${esc(T("Leave the account empty to make one from the name."))}</span></div>
    <div class="ds-field"><label for="pf-l">${esc(T("Language"))}</label><select id="pf-l" class="ds-select"><option value="en">${esc(T("English"))}</option><option value="fr">${esc(T("French"))}</option></select></div>
    <div class="ds-field"><label for="pf-v">${esc(T("Level"))}</label><select id="pf-v" class="ds-select"><option value="ug">${esc(T("Undergraduate"))}</option><option value="grad">${esc(T("Graduate"))}</option></select></div>
    <div class="ds-field"><label for="pf-s">${esc(T("Status"))}</label><select id="pf-s" class="ds-select"><option value="active">${esc(T("active"))}</option><option value="withdrawn">${esc(T("withdrawn"))}</option></select></div>
    <div class="ad-acts ad-wide"><button class="ds-btn primary" value="save">${esc(T("Save"))}</button><button class="ds-btn" value="cancel" formnovalidate>${esc(T("Cancel"))}</button></div></form>`;
  document.body.appendChild(dlg);
  let cur = null, opener = null;
  dlg.addEventListener("close", async () => {
    if (dlg.returnValue === "save") {
      const vals = { given: $("#pf-g").value, family: $("#pf-f").value, contact: $("#pf-c").value, lang: $("#pf-l").value, level: $("#pf-v").value, status: $("#pf-s").value };
      const a = $("#pf-a").value.trim(); if (a || cur) vals.account = a;
      const ok = await onSave(vals, cur && cur.id);
      if (!ok) { dlg.showModal(); return; }
    }
    if (opener) opener.focus();
  });
  return {
    open(p) {
      opener = document.activeElement; cur = p;
      $("#ad-pdlg-h").textContent = p ? `${T("Edit")} · ${nameOf(p)}` : T("Add a person");
      $("#pf-g").value = p ? p.given : ""; $("#pf-f").value = p ? p.family : ""; $("#pf-c").value = p ? (p.contact || "") : "";
      $("#pf-a").value = p ? (p.account || "") : ""; $("#pf-a").readOnly = !!(p && ["active", "suspended", "prepared"].includes(p.account_state));
      $("#pf-l").value = p ? p.lang : "en"; $("#pf-v").value = p ? p.level : "ug"; $("#pf-s").value = p ? p.status : "active";
      dlg.returnValue = ""; dlg.showModal(); $("#pf-g").focus();
    },
  };
}

function uploadForm() {
  const form = $("#ad-upform");
  let last = null;
  const send = async (apply, extra = {}) => {
    const fd = new FormData();
    fd.append("file", $("#ad-file").files[0]);
    fd.append("accounts", JSON.stringify(extra.accounts || {}));
    fd.append("skip", JSON.stringify(extra.skip || []));
    return api("POST", `/api/registry/admin/classes/${CLS}/import${apply ? "?apply=1" : ""}`, undefined, { form: fd });
  };
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const r = await send(false);
    if (!r.ok) return fail(r);
    last = r.data; showPreview(r.data);
  });
  const NOTES = { "lang-default": "Language missing, set to English", "lang-unknown": "Language not recognised, set to English",
    "level-default": "Level missing, set to undergraduate", "level-unknown": "Level not recognised, set to undergraduate",
    "contact-invalid": "Contact address not valid, left empty", "same-name": "Same name as another person; check it is not the same student",
    "needs-account": "The name has no Latin letters; type an account name", "account-numbered": "Account numbered, the name was taken",
    "name-missing": "Name missing", "account-unusable": "This account name cannot be used" };
  const notes = (r) => (r.notes || []).map((n) => T(NOTES[n] || n)).join("; ");
  const badge = (s) => `<span class="ad-badge ${{ new: "ok", check: "warn", exists: "", duplicate: "warn", error: "err" }[s]}">${esc(T(s))}</span>`;
  function showPreview(d) {
    const c = d.counts;
    const host = $("#ad-preview");
    const keepable = (r) => (r.status === "new" || r.status === "check");
    host.innerHTML = `<h4 class="ds-h">${esc(T("Preview"))}</h4>
      <p class="ad-p">${esc(T("{{n}} new, {{c}} to check, {{e}} already in the class, {{d}} duplicates, {{x}} errors.", { n: c.new, c: c.check, e: c.exists, d: c.duplicate, x: c.error }))}</p>
      ${seatLine(d.seats)}
      <div class="ad-tablewrap"><table class="ds-table"><thead><tr><th scope="col" class="n">${esc(T("Row"))}</th><th scope="col">${esc(T("Keep"))}</th><th scope="col">${esc(T("Family name"))}</th><th scope="col">${esc(T("Given name"))}</th>
      <th scope="col">${esc(T("Account"))}</th><th scope="col">${esc(T("Language"))}</th><th scope="col">${esc(T("Level"))}</th><th scope="col">${esc(T("Result"))}</th><th scope="col">${esc(T("Notes"))}</th></tr></thead>
      <tbody>${d.rows.map((r) => `<tr><td class="n">${r.row}</td>
        <td>${keepable(r) ? `<input type="checkbox" data-keep="${r.row}" checked aria-label="${esc(T("Keep"))} ${esc(r.given)} ${esc(r.family)}">` : ""}</td>
        <td>${esc(r.family)}</td><td>${esc(r.given)}</td>
        <td>${r.notes && r.notes.includes("needs-account") ? `<label class="ds-sr" for="acc-${r.row}">${esc(T("Account for row {{row}}", { row: r.row }))}</label><input id="acc-${r.row}" class="ds-input" data-acct="${r.row}" size="18">` : `<span class="ds-id">${esc(r.account || "")}</span>`}</td>
        <td>${esc(r.lang)}</td><td>${esc(r.level)}</td><td>${badge(r.status)}</td><td>${esc(notes(r))}</td></tr>`).join("")}</tbody></table></div>
      <div class="ad-acts"><button type="button" class="ds-btn primary" id="ad-apply"></button></div>`;
    const count = () => $$("[data-keep]", host).filter((x) => x.checked).length;
    const label = () => { $("#ad-apply").textContent = T("Add {{n}} people to the class", { n: count() }); };
    host.addEventListener("change", label); label();
    $("#ad-apply").addEventListener("click", async () => {
      const skip = $$("[data-keep]", host).filter((x) => !x.checked).map((x) => Number(x.dataset.keep));
      const accounts = Object.fromEntries($$("[data-acct]", host).filter((x) => x.value.trim()).map((x) => [x.dataset.acct, x.value.trim()]));
      if (Object.keys(accounts).length) {
        const r0 = await send(false, { accounts, skip });
        if (!r0.ok) return fail(r0);
        if (JSON.stringify(r0.data.counts) !== JSON.stringify(last.counts)) { last = r0.data; showPreview(r0.data); return; }
      }
      const r = await send(true, { accounts, skip });
      if (!r.ok) return fail(r);
      host.innerHTML = "";
      say(T("{{n}} people added. Everyone new also holds the Customer role.", { n: r.data.added.length }), "ok");
      form.reset(); await roster();
    });
  }
}

function seatLine(seats) {
  if (!seats || seats.used === null || seats.used === undefined) return `<p class="ad-sub">${esc(T("Not read from Google yet. Run c2o class sync on your computer."))}</p>`;
  const after = seats.after ?? seats.used;
  const warn = after >= seats.cap - 5;
  return `<div class="ad-meter"><progress max="${seats.cap}" value="${Math.min(after, seats.cap)}" aria-label="${esc(T("{{used}} of {{cap}} accounts used", { used: after, cap: seats.cap }))}"></progress>
    <span>${esc(T("{{used}} of {{cap}} accounts used", { used: after, cap: seats.cap }))}</span></div>
    ${warn ? `<p class="ds-banner warn" role="note">${esc(T("Close to the limit of {{cap}} accounts of Cloud Identity Free. Suspended accounts count; deleted ones do not. Remove old accounts, or ask Google for more weeks before term.", { cap: seats.cap }))}</p>` : ""}`;
}

/* ── Accounts ────────────────────────────────────────────────────────── */
async function accountsSection() {
  const [ra, rp] = await Promise.all([api("GET", "/api/registry/admin/accounts"), CLS ? api("GET", `/api/registry/admin/classes/${CLS}/people`) : null]);
  if (!ra.ok) return fail(ra);
  const a = ra.data;
  const people = rp && rp.ok ? rp.data.people.filter((p) => p.status === "active").sort(byName) : [];
  const waiting = people.filter((p) => ["none", "error", "missing"].includes(p.account_state));
  const enrolled = people.filter((p) => p.twosv === true).length;
  const seats = a.read_at ? { cap: a.cap, used: a.count, after: a.count } : null;
  body.innerHTML = `<section class="ad-sec" aria-labelledby="h-seats"><h3 id="h-seats">${esc(T("Accounts on {{domain}}", { domain: B.domain }))}</h3>
      ${seatLine(seats)}<p class="ad-sub">${a.read_at ? esc(T("Last read from Google: {{at}}", { at: fmt.stamp(a.read_at) })) : ""}</p></section>
    <section class="ad-sec" aria-labelledby="h-make"><h3 id="h-make">${esc(T("Create the accounts"))}</h3>
      <p class="ad-p">${esc(T("1. Prepare a batch of the people below who have no account yet. The page downloads a signed file. It holds names and account names, no password and no contact address."))}</p>
      <p class="ad-p">${esc(T("2. On your computer, run the command shown. It checks the signature, shows a dry run, creates the accounts with your administrator sign-in, opens a sheet of slips to print (one per student, in their language, each with a first password) and sends the account states back here."))}</p>
      <p class="ad-p">${esc(T("3. Hand out the slips in the first class. Everyone signs in, chooses a password and sets up 2-step verification together."))}</p>
      <div class="ad-acts">${waiting.length ? `<button type="button" class="ds-btn primary" id="ad-batch">${esc(T("Prepare a batch for {{n}} people", { n: waiting.length }))}</button>` : `<span class="ad-p">${esc(T("Nobody is waiting for an account."))}</span>`}</div>
      <div id="ad-batchout"></div>
      <details class="ad-p"><summary>${esc(T("Why the computer and not this page"))}</summary><p>${esc(T("Creating accounts needs Google administrator rights. This server runs the public-facing screens, so it holds none: if it were ever broken into, nobody could create, reset or delete accounts from it. Your computer uses your own administrator sign-in, and you see every account before it is made."))}</p></details></section>
    <section class="ad-sec" aria-labelledby="h-2sv"><h3 id="h-2sv">${esc(T("2-step verification for every account"))}</h3>
      <p class="ad-p">${esc(T("Every c2o.live account must use 2-step verification. New accounts get two weeks to set it up, so the first class can do it together. An authenticator app or a passkey is the method to choose; text messages are not allowed. Everyone prints or saves their backup codes."))}</p>
      <p class="ad-p">${esc(T("No smartphone: a passkey on the student's own laptop, or a password manager on the laptop that makes the codes, or a security key lent by the department. Locked out: the instructor gives backup codes from the Admin console (Users, the student, Security)."))}</p>
      <p class="ad-p"><strong>${esc(T("{{n}} of {{m}} enrolled", { n: enrolled, m: people.length }))}</strong></p></section>
    <section class="ad-sec" aria-labelledby="h-acc"><h3 id="h-acc">${esc(T("Roster"))}</h3>
      <div class="ad-tablewrap"><table class="ds-table"><thead><tr><th scope="col">${esc(T("Family name"))}</th><th scope="col">${esc(T("Given name"))}</th><th scope="col">${esc(T("Account"))}</th>
      <th scope="col">${esc(T("Account state"))}</th><th scope="col">${esc(T("2-step verification"))}</th></tr></thead><tbody>${people.map((p) =>
        `<tr><td>${esc(p.family)}</td><td>${esc(p.given)}</td><td class="ds-id">${esc(p.account)}</td><td>${stateBadge(p.account_state)}</td>
         <td>${p.twosv === true ? `<span class="ad-badge ok">${esc(T("enrolled"))}</span>` : p.twosv === false ? `<span class="ad-badge warn">${esc(T("not yet"))}</span>` : `<span class="ad-badge">${esc(T("unknown"))}</span>`}</td></tr>`).join("")}</tbody></table></div></section>
    <section class="ad-sec" aria-labelledby="h-b"><h3 id="h-b">${esc(T("Earlier batches"))}</h3>
      ${a.batches.length ? `<div class="ad-tablewrap"><table class="ds-table"><thead><tr><th scope="col">Id</th><th scope="col">${esc(T("Class"))}</th><th scope="col">${esc(T("Prepared"))}</th><th scope="col" class="n">${esc(T("People"))}</th><th scope="col">${esc(T("Signed"))}</th><th scope="col"><span class="ds-sr">${esc(T("Download again"))}</span></th></tr></thead><tbody>${a.batches.map((b) =>
        `<tr><td class="ds-id">${esc(b.id)}</td><td>${esc(b.class)}</td><td>${esc(fmt.stamp(b.made_at))}</td><td class="n">${b.count}</td><td>${esc(T(b.signed ? "Yes" : "No"))}</td>
         <td><a class="ds-btn sm" href="/api/registry/admin/batches/${esc(b.id)}" download="c2o-${esc(b.id)}.json">${esc(T("Download again"))}<span class="ds-sr"> ${esc(b.id)}</span></a></td></tr>`).join("")}</tbody></table></div>` : `<p class="ad-empty">${esc(T("none"))}</p>`}</section>`;
  const btn = $("#ad-batch");
  if (btn) btn.addEventListener("click", async () => {
    let r = await api("POST", `/api/registry/admin/classes/${CLS}/batches`, { people: waiting.map((p) => p.id) });
    if (r.status === 409 && r.data && r.data.error === "over-cap") {
      if (!confirm(T("This batch would pass the limit of {{cap}} accounts. Prepare it anyway?", { cap: r.data.cap }))) return;
      r = await api("POST", `/api/registry/admin/classes/${CLS}/batches`, { people: waiting.map((p) => p.id), over_cap: true });
    }
    if (!r.ok) return fail(r);
    download(`c2o-${r.data.id}.json`, r.data);
    $("#ad-batchout").innerHTML = `<p class="ad-p">${esc(T("Batch {{id}} is ready and downloaded. Run on your computer:", { id: r.data.id }))}</p>
      <code class="ad-cmd">c2o users import ~/Downloads/c2o-${esc(r.data.id)}.json --apply</code>`;
    say(T("Saved."), "ok");
  });
}

/* ── Roles: design roles and operations teams ────────────────────────── */
async function rolesSection() {
  if (!CLS) { body.innerHTML = `<p class="ad-p">${esc(T("No class yet. Create one below."))}</p>`; return; }
  const [rc, rk] = await Promise.all([api("GET", `/api/registry/classes/${CLS}`), api("GET", "/api/registry/catalog")]);
  if (!rc.ok) return fail(rc);
  const cls = rc.data, cat = rk.data;
  let rev = rc.rev;
  const people = cls.people.filter((p) => p.status === "active").sort(byName);
  const design = JSON.parse(JSON.stringify(cls.design));
  const teams = { garnet: [...cls.teams.garnet.members], grey: [...cls.teams.grey.members] };
  const ops = JSON.parse(JSON.stringify(cls.ops));
  const markDirty = () => { dirty = true; say(T("Unsaved changes")); };

  body.innerHTML = `<section class="ad-sec" aria-labelledby="h-dr"><h3 id="h-dr">${esc(T("Design roles"))}</h3>
      <div class="ad-form"><div class="ds-field"><label for="dr-size">${esc(T("Room size"))}</label><select id="dr-size" class="ds-select">
        ${[["solo", "solo"], ["4", "4 roles"], ["6", "6 roles"], ["9", "7 to 9 roles"]].map(([v, l]) => `<option value="${v}">${esc(T(l))}</option>`).join("")}</select></div>
        <fieldset class="ad-fs"><legend>${esc(T("Optional roles"))}</legend><div class="ad-checks">${(cat.optional_roles || []).map((o) =>
          `<label><input type="checkbox" data-opt="${esc(o)}">${esc(roleLabel(o, cat))}</label>`).join("")}</div></fieldset>
        <div class="ds-field"><label for="dr-m">${esc(T("Mission"))}</label><select id="dr-m" class="ds-select">${cls.missions.map((m) =>
          `<option value="${esc(m.id)}">${esc(m.title[LANG] || m.id)}</option>`).join("")}</select></div></div>
      <p class="ad-p">${esc(T("Select people, choose a role, then add them. You can also drag a name onto a role."))}</p>
      <div class="ad-edit"><aside class="ad-people" id="dr-people" aria-label="${esc(T("People in the class"))}"></aside>
        <div><div class="ad-acts"><label for="dr-target">${esc(T("Add the selected people to"))}</label><select id="dr-target" class="ds-select" style="width:auto"></select>
          <button type="button" class="ds-btn" id="dr-add">${esc(T("Add"))}</button></div>
          <div class="ad-cards" id="dr-cards"></div>
          <div class="ad-acts"><button type="button" class="ds-btn primary" id="dr-save">${esc(T("Save the design roles"))}</button></div></div></div></section>
    <section class="ad-sec" aria-labelledby="h-ops"><h3 id="h-ops">${esc(T("Operations teams"))}</h3>
      <p class="ad-p">${esc(T("Observers are normally members of the other team. They see what the operators see, cannot command, and leave timed comments."))}</p>
      <div class="ad-edit"><aside class="ad-people" id="op-people" aria-label="${esc(T("People in the class"))}"></aside>
        <div><div class="ad-acts"><label for="op-team">${esc(T("Move the selected people to"))}</label>
            <select id="op-team" class="ds-select" style="width:auto"><option value="">${esc(T("No team"))}</option><option value="garnet">${esc(T("Garnet"))}</option><option value="grey">${esc(T("Grey"))}</option></select>
            <button type="button" class="ds-btn" id="op-move">${esc(T("Add"))}</button></div>
          <div class="ad-acts"><span>${esc(T("Add the selected people to a position"))}</span>
            <label class="ds-sr" for="op-pt">${esc(T("Team"))}</label><select id="op-pt" class="ds-select" style="width:auto"><option value="garnet">${esc(T("Garnet"))}</option><option value="grey">${esc(T("Grey"))}</option></select>
            <label class="ds-sr" for="op-pp">${esc(T("Position"))}</label><select id="op-pp" class="ds-select" style="width:auto">${(cat.positions || []).map((p) => `<option value="${esc(p.id)}">${esc(p[LANG])}</option>`).join("")}</select>
            <label class="ds-sr" for="op-pk">${esc(T("Kind"))}</label><select id="op-pk" class="ds-select" style="width:auto"><option value="operators">${esc(T("as operator"))}</option><option value="observers">${esc(T("as observer"))}</option></select>
            <button type="button" class="ds-btn" id="op-add">${esc(T("Add"))}</button></div>
          ${crewLinks()}
          <div class="ad-cards" id="op-teams"></div>
          <div id="op-pos"></div>
          <div class="ad-acts"><button type="button" class="ds-btn primary" id="op-save">${esc(T("Save the teams and positions"))}</button></div></div></div></section>
    <section class="ad-sec" aria-labelledby="h-st"><h3 id="h-st">${esc(T("Prepared sets"))}</h3>
      <p class="ad-p">${esc(T("Prepare roles and teams before class, then apply them in one action at the right moment, for example when the class moves from everyone as customer to the subteams."))}</p>
      <form id="st-form" class="ad-form"><div class="ds-field"><label for="st-name">${esc(T("Name of the set"))}</label><input id="st-name" class="ds-input" required pattern="[a-z0-9][a-z0-9-]{0,39}" aria-describedby="st-name-h"><span class="hint" id="st-name-h">${esc(T("Lower-case letters, digits and dashes, for example week2-subteams."))}</span></div>
        <div class="ds-field"><label for="st-title">${esc(T("Title"))}</label><input id="st-title" class="ds-input" maxlength="120"></div>
        <fieldset class="ad-fs"><legend>${esc(T("What the set holds"))}</legend><div class="ad-checks"><label><input type="checkbox" id="st-d" checked>${esc(T("Design roles"))}</label><label><input type="checkbox" id="st-o">${esc(T("Operations teams"))}</label></div></fieldset>
        <div><button class="ds-btn" type="submit">${esc(T("Keep the editors above as a prepared set"))}</button></div></form>
      <div id="st-list"></div></section>`;

  $("#dr-size").value = design.preset; $("#dr-m").value = design.mission || "";
  $$("[data-opt]").forEach((c) => { c.checked = (design.optional || []).includes(c.dataset.opt); });
  const roleKeys = () => {
    const keys = [...(cat.presets[design.preset] || [])].filter((k) => !["customer", "observer"].includes(k));
    // optional seats: a group of their own in the 7-9 room, joined to their fallback otherwise (server decides; mirror it)
    const fallback = { propulsion_engineer: "aocs_engineer", cost_engineer: "systems_engineer" };
    for (const o of design.optional || []) {
      if (design.preset === "solo") continue;
      if (design.preset === "9") keys.push(o);
      else { const i = keys.findIndex((k) => k.split("+").includes(fallback[o])); if (i >= 0) keys[i] = `${keys[i]}+${o}`; }
    }
    return [...keys, "customer", "observer"];
  };
  const reshape = () => {
    const old = design.roles; const nr = {};
    for (const k of roleKeys()) {
      const seats = k.split("+"); const set = new Set();
      for (const [ok, ids] of Object.entries(old)) if (ok.split("+").some((s) => seats.includes(s))) ids.forEach((i) => set.add(i));
      nr[k] = [...set];
    }
    design.roles = nr;
  };
  const rolesOf = (pid) => Object.entries(design.roles).filter(([, v]) => v.includes(pid)).map(([k]) => k);
  const drPick = peoplePicker($("#dr-people"), people, { extra: (p) => { const n = rolesOf(p.id).length; return n ? esc(String(n)) : esc(T("Not in a role yet")); } });
  const paintRoles = () => {
    $("#dr-target").innerHTML = Object.keys(design.roles).map((k) => `<option value="${esc(k)}">${esc(roleLabel(k, cat))}</option>`).join("");
    $("#dr-cards").innerHTML = Object.entries(design.roles).map(([k, ids]) => `<section class="ad-card" data-role="${esc(k)}" aria-labelledby="rh-${esc(k)}">
      <h4 id="rh-${esc(k)}">${esc(roleLabel(k, cat))}<span class="n">${esc(T("{{n}} people", { n: ids.length }))}</span></h4>
      ${chips(ids, people, roleLabel(k, cat), (n) => T("Remove {{name}} from {{role}}", { name: n, role: roleLabel(k, cat) }))}
      <div class="ad-acts"><button type="button" class="ds-btn sm" data-everyone="${esc(k)}">${esc(T("Everyone to this role"))}<span class="ds-sr"> ${esc(roleLabel(k, cat))}</span></button>
      <button type="button" class="ds-btn sm ghost" data-empty="${esc(k)}">${esc(T("Empty this role"))}<span class="ds-sr"> ${esc(roleLabel(k, cat))}</span></button></div></section>`).join("");
    $$("#dr-cards [data-role]").forEach((card) => dropZone(card, (ids) => { add(card.dataset.role, ids); }));
    drPick.repaint();
  };
  const add = (k, ids) => { const cur = design.roles[k]; ids.forEach((i) => { if (!cur.includes(i)) cur.push(i); }); markDirty(); paintRoles(); };
  $("#dr-add").addEventListener("click", () => { const ids = drPick.selected(); if (ids.length) { add($("#dr-target").value, ids); drPick.clear(); } });
  $("#dr-cards").addEventListener("click", (e) => {
    const card = e.target.closest("[data-role]"); if (!card) return; const k = card.dataset.role;
    if (e.target.closest("[data-rm]")) { design.roles[k] = design.roles[k].filter((i) => i !== e.target.closest("[data-rm]").dataset.rm); markDirty(); paintRoles(); $(`#rh-${CSS.escape(k)}`).focus?.(); }
    if (e.target.closest("[data-everyone]")) { design.roles[k] = people.map((p) => p.id); markDirty(); paintRoles(); }
    if (e.target.closest("[data-empty]")) { design.roles[k] = []; markDirty(); paintRoles(); }
  });
  $("#dr-size").addEventListener("change", (e) => { design.preset = e.target.value; reshape(); markDirty(); paintRoles(); });
  $$("[data-opt]").forEach((c) => c.addEventListener("change", () => { design.optional = $$("[data-opt]").filter((x) => x.checked).map((x) => x.dataset.opt); reshape(); markDirty(); paintRoles(); }));
  $("#dr-m").addEventListener("change", (e) => { design.mission = e.target.value; markDirty(); });
  $("#dr-save").addEventListener("click", async () => {
    const r = await api("PUT", `/api/registry/classes/${CLS}/design-roles`, { preset: design.preset, optional: design.optional, mission: design.mission, roles: design.roles }, { etag: rev });
    if (!r.ok) return fail(r);
    rev = r.rev; dirty = false; say(T("Saved."), "ok");
  });
  paintRoles();

  // operations
  const teamOf = (pid) => (teams.garnet.includes(pid) ? "garnet" : teams.grey.includes(pid) ? "grey" : "");
  const opPick = peoplePicker($("#op-people"), people, { extra: (p) => esc(teamOf(p.id) ? teamLabel(teamOf(p.id)) : T("No team")) });
  const POS = (cat.positions || []).map((p) => p.id);
  const setTeam = (ids, t) => {
    ids.forEach((pid) => {
      for (const x of ["garnet", "grey"]) {
        teams[x] = teams[x].filter((i) => i !== pid);
        if (x !== t) for (const p of POS) ops[x][p].operators = ops[x][p].operators.filter((i) => i !== pid);
      }
      if (t) teams[t].push(pid);
    });
    markDirty(); paintOps();
  };
  const addPos = (t, p, kind, ids) => {
    const other = t === "garnet" ? "grey" : "garnet";
    ids.forEach((pid) => {
      if (kind === "operators") { if (teamOf(pid) !== t) setTeam([pid], t); ops[t][p].observers = ops[t][p].observers.filter((i) => i !== pid); }
      else { ops[t][p].operators = ops[t][p].operators.filter((i) => i !== pid); }
      if (!ops[t][p][kind].includes(pid)) ops[t][p][kind].push(pid);
    });
    markDirty(); paintOps();
  };
  function paintOps() {
    const none = people.filter((p) => !teamOf(p.id)).map((p) => p.id);
    $("#op-teams").innerHTML = [["", T("No team"), none], ["garnet", T("Garnet"), teams.garnet], ["grey", T("Grey"), teams.grey]].map(([t, l, ids]) =>
      `<section class="ad-card${t ? ` ad-team-${t}` : ""}" data-team="${t}" aria-labelledby="th-${t || "none"}"><h4 id="th-${t || "none"}">${esc(l)}<span class="n">${esc(T("{{n}} people", { n: ids.length }))}</span></h4>
        ${t ? chips(ids, people, l, (n) => T("Remove {{name}} from {{role}}", { name: n, role: l })) : chips(ids, people, l, (n) => n).replace(/<button[^>]*>×<\/button>/g, "")}</section>`).join("");
    $$("#op-teams [data-team]").forEach((c) => dropZone(c, (ids) => setTeam(ids, c.dataset.team)));
    $("#op-pos").innerHTML = ["garnet", "grey"].map((t) => `<h4 class="ds-h" style="margin:var(--sp-4) 0 var(--sp-2)">${esc(teamLabel(t))}</h4>
      <div class="ad-cards">${POS.map((p) => `<section class="ad-card ad-team-${t}" aria-labelledby="ph-${t}-${p}"><h4 id="ph-${t}-${p}">${esc(posLabel(p, cat))}</h4>
        <div class="ad-pos"><div data-drop="${t}|${p}|operators"><p class="ad-sub">${esc(T("Operators"))}</p>${chips(ops[t][p].operators, people, "", (n) => T("Remove {{name}} from {{role}}", { name: n, role: `${posLabel(p, cat)} (${teamLabel(t)}), ${T("Operators")}` }))}</div>
        <div data-drop="${t}|${p}|observers"><p class="ad-sub">${esc(T("Observers"))}</p>${chips(ops[t][p].observers, people, "", (n) => T("Remove {{name}} from {{role}}", { name: n, role: `${posLabel(p, cat)} (${teamLabel(t)}), ${T("Observers")}` }))}</div></div></section>`).join("")}</div>`).join("");
    $$("#op-pos [data-drop]").forEach((z) => dropZone(z, (ids) => { const [t, p, k] = z.dataset.drop.split("|"); addPos(t, p, k, ids); }));
    opPick.repaint();
  }
  $("#op-move").addEventListener("click", () => { const ids = opPick.selected(); if (ids.length) { setTeam(ids, $("#op-team").value); opPick.clear(); } });
  $("#op-add").addEventListener("click", () => { const ids = opPick.selected(); if (ids.length) { addPos($("#op-pt").value, $("#op-pp").value, $("#op-pk").value, ids); opPick.clear(); } });
  $("#op-teams").addEventListener("click", (e) => { const b = e.target.closest("[data-rm]"); if (b) setTeam([b.dataset.rm], ""); });
  $("#op-pos").addEventListener("click", (e) => {
    const b = e.target.closest("[data-rm]"); if (!b) return;
    const [t, p, k] = b.closest("[data-drop]").dataset.drop.split("|");
    ops[t][p][k] = ops[t][p][k].filter((i) => i !== b.dataset.rm); markDirty(); paintOps();
  });
  $("#op-save").addEventListener("click", async () => {
    let r = await api("PUT", `/api/registry/classes/${CLS}/teams`, teams, { etag: rev });
    if (!r.ok) return fail(r);
    rev = r.rev;
    r = await api("PUT", `/api/registry/classes/${CLS}/ops`, ops, { etag: rev });
    if (!r.ok) return fail(r);
    rev = r.rev; dirty = false; say(T("Saved."), "ok");
  });
  paintOps();

  async function paintStaged() {
    const r = await api("GET", `/api/registry/classes/${CLS}/staged`);
    if (!r.ok) return;
    rev = r.rev ?? rev;
    const sets = Object.entries(r.data);
    $("#st-list").innerHTML = sets.length ? `<div class="ad-tablewrap"><table class="ds-table"><thead><tr><th scope="col">${esc(T("Name of the set"))}</th><th scope="col">${esc(T("Title"))}</th><th scope="col">${esc(T("What the set holds"))}</th><th scope="col"><span class="ds-sr">${esc(T("Apply now"))}</span></th></tr></thead><tbody>${sets.map(([k, v]) =>
      `<tr><td class="ds-id">${esc(k)}</td><td>${esc(v.title || "")}</td><td>${[v.design ? T("Design roles") : "", v.ops ? T("Operations teams") : ""].filter(Boolean).map(esc).join(", ")}</td>
       <td><div class="ad-acts"><button type="button" class="ds-btn sm primary" data-apply="${esc(k)}">${esc(T("Apply now"))}<span class="ds-sr"> ${esc(k)}</span></button>
       <button type="button" class="ds-btn sm danger" data-strm="${esc(k)}">${esc(T("Remove"))}<span class="ds-sr"> ${esc(k)}</span></button></div></td></tr>`).join("")}</tbody></table></div>` : `<p class="ad-empty">${esc(T("none"))}</p>`;
  }
  $("#st-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const b = { title: $("#st-title").value };
    if ($("#st-d").checked) b.design = { preset: design.preset, optional: design.optional, mission: design.mission, roles: design.roles };
    if ($("#st-o").checked) { b.teams = teams; b.ops = ops; }
    const r = await api("PUT", `/api/registry/classes/${CLS}/staged/${encodeURIComponent($("#st-name").value.trim())}`, b);
    if (!r.ok) return fail(r);
    say(T("Saved."), "ok"); await paintStaged();
  });
  $("#st-list").addEventListener("click", async (e) => {
    const ap = e.target.closest("[data-apply]"), rm = e.target.closest("[data-strm]");
    if (ap) {
      if (dirty && !confirm(T("Apply {{name}} now? The editors above have unsaved changes, which are lost.", { name: ap.dataset.apply }))) return;
      const r = await api("POST", `/api/registry/classes/${CLS}/staged/${encodeURIComponent(ap.dataset.apply)}/apply`, {});
      if (!r.ok) return fail(r);
      dirty = false; location.reload();
    }
    if (rm) {
      const r = await api("DELETE", `/api/registry/classes/${CLS}/staged/${encodeURIComponent(rm.dataset.strm)}`);
      if (!r.ok) return fail(r);
      await paintStaged();
    }
  });
  await paintStaged();
}

/* ── Missions and simulator access ───────────────────────────────────── */
async function missionsSection() {
  if (!CLS) { body.innerHTML = `<p class="ad-p">${esc(T("No class yet. Create one below."))}</p>`; return; }
  const [rc, rk] = await Promise.all([api("GET", `/api/registry/classes/${CLS}`), api("GET", "/api/registry/catalog")]);
  if (!rc.ok) return fail(rc);
  const cls = rc.data, cat = rk.data;
  let rev = rc.rev;
  const missions = JSON.parse(JSON.stringify(cls.missions));
  const acc = JSON.parse(JSON.stringify(cls.access));
  const sp = new Set(acc.sim.start_points || []);
  const cfgs = new Set(acc.sim.configs || []);
  const accSel = (id, v, extra = "") => `<select id="${id}" class="ds-select" ${extra}>${extra.includes("team") ? `<option value="">${esc(T("same as the class"))}</option>` : ""}${["edit", "view", "none"].map((a) => `<option value="${a}"${a === v ? " selected" : ""}>${esc(T(a))}</option>`).join("")}</select>`;
  function paint() {
    const cards = cat.start_points.filter((b) => b.kind === "card"), course = cat.start_points.filter((b) => b.kind === "course"),
      saved = cat.start_points.filter((b) => !["card", "cold", "course"].includes(b.kind));
    body.innerHTML = `<section class="ad-sec" aria-labelledby="h-m"><h3 id="h-m">${esc(T("Missions"))}</h3>
      <div class="ad-tablewrap"><table class="ds-table"><thead><tr><th scope="col">${esc(T("Id"))}</th><th scope="col">${esc(T("Title (English)"))}</th><th scope="col">${esc(T("Title (French)"))}</th>
      <th scope="col">${esc(T("Kind"))}</th><th scope="col">${esc(T("Starts from"))}</th><th scope="col">${esc(T("SpaceCDF study"))}</th><th scope="col">${esc(T("Class access"))}</th><th scope="col">${esc(T("Garnet"))}</th><th scope="col">${esc(T("Grey"))}</th><th scope="col"><span class="ds-sr">${esc(T("Remove"))}</span></th></tr></thead>
      <tbody>${missions.map((m, i) => {
        const a = acc.missions[m.id] || { class: "view" };
        return `<tr><td><label class="ds-sr" for="m-id-${i}">${esc(T("Id"))}</label><input id="m-id-${i}" class="ds-input" data-m="${i}" data-f="id" value="${esc(m.id)}" size="10"></td>
          <td><label class="ds-sr" for="m-en-${i}">${esc(T("Title (English)"))}</label><input id="m-en-${i}" class="ds-input" data-m="${i}" data-f="en" value="${esc(m.title.en)}"></td>
          <td><label class="ds-sr" for="m-fr-${i}">${esc(T("Title (French)"))}</label><input id="m-fr-${i}" class="ds-input" data-m="${i}" data-f="fr" value="${esc(m.title.fr)}"></td>
          <td><label class="ds-sr" for="m-k-${i}">${esc(T("Kind"))}</label><select id="m-k-${i}" class="ds-select" data-m="${i}" data-f="kind">${["design", "example"].map((k) => `<option value="${k}"${k === m.kind ? " selected" : ""}>${esc(T(k))}</option>`).join("")}</select></td>
          <td><label class="ds-sr" for="m-from-${i}">${esc(T("Starts from"))}</label><select id="m-from-${i}" class="ds-select" data-m="${i}" data-f="from">${["blank", "eosat1"].map((k) => `<option value="${k}"${k === m.from ? " selected" : ""}>${esc(k === "blank" ? T("blank") : "EOSAT-1")}</option>`).join("")}</select></td>
          <td><label class="ds-sr" for="m-s-${i}">${esc(T("SpaceCDF study"))}</label><input id="m-s-${i}" class="ds-input" data-m="${i}" data-f="study" value="${esc(m.spacecdf_study || "")}" size="12"></td>
          <td><label class="ds-sr" for="m-a-${i}">${esc(T("Class access"))}</label>${accSel(`m-a-${i}`, a.class, `data-m="${i}" data-f="acc"`)}</td>
          <td><label class="ds-sr" for="m-g-${i}">${esc(T("Garnet"))}</label>${accSel(`m-g-${i}`, (a.teams || {}).garnet, `data-m="${i}" data-f="team-garnet"`)}</td>
          <td><label class="ds-sr" for="m-y-${i}">${esc(T("Grey"))}</label>${accSel(`m-y-${i}`, (a.teams || {}).grey, `data-m="${i}" data-f="team-grey"`)}</td>
          <td><button type="button" class="ds-btn sm danger" data-mrm="${i}">${esc(T("Remove"))}<span class="ds-sr"> ${esc(m.id)}</span></button></td></tr>`;
      }).join("")}</tbody></table></div>
      <div class="ad-acts"><button type="button" class="ds-btn" id="m-add">${esc(T("Add a mission"))}</button></div></section>
      <section class="ad-sec" aria-labelledby="h-sc"><h3 id="h-sc">${esc(T("Simulator configurations"))}</h3>
        <div class="ad-checks">${cat.sim_configs.map((c) => `<label><input type="checkbox" data-cfg="${esc(c.id)}"${cfgs.has(c.id) ? " checked" : ""}>${esc(c.id)}</label>`).join("")}</div></section>
      <section class="ad-sec" aria-labelledby="h-sp"><h3 id="h-sp">${esc(T("Start points the class may use"))}</h3>
        ${course.length ? `<fieldset class="ad-fs"><legend>${esc(T("Course start points (weeks 7 to 11, built on the simulator by c2o breakpoints build)"))}</legend><div class="ad-checks">
          ${course.map((b) => `<label><input type="checkbox" data-sp="${esc(b.name)}"${sp.has(b.name) ? " checked" : ""}><span class="ds-id">${esc(b.name)}</span>${b.built === false ? ` <span class="ad-badge warn">${esc(T("not built yet"))}</span>` : ""}</label>`).join("")}</div></fieldset>` : ""}
        <fieldset class="ad-fs"><legend>${esc(T("Card breakpoints (entry state of each LEOP and commissioning card)"))}</legend><div class="ad-checks">
          <label><input type="checkbox" data-sp="cold"${sp.has("cold") ? " checked" : ""}>${esc(T("cold boot"))}</label>
          ${cards.map((b) => `<label><input type="checkbox" data-sp="${esc(b.name)}"${sp.has(b.name) ? " checked" : ""}><span class="ds-id">${esc(b.name)}</span></label>`).join("")}</div></fieldset>
        ${saved.length ? `<fieldset class="ad-fs"><legend>${esc(T("Breakpoints saved in the simulator"))}</legend><div class="ad-checks">${saved.map((b) => `<label><input type="checkbox" data-sp="${esc(b.name)}"${sp.has(b.name) ? " checked" : ""}><span class="ds-id">${esc(b.name)}</span></label>`).join("")}</div>
          ${saved[0].seen ? `<p class="ad-sub">${esc(T("Read from the simulator on {{at}}. The list is refreshed while the simulator runs.", { at: fmt.stamp(saved[0].seen) }))}</p>` : ""}</fieldset>` : ""}
        <fieldset class="ad-fs"><legend>${esc(T("Outside the class's own slots, class members may"))}</legend><div class="ad-checks">
          <label><input type="radio" name="outside" value="view"${acc.sim.outside_slot !== "blocked" ? " checked" : ""}>${esc(T("watch the simulator screens"))}</label>
          <label><input type="radio" name="outside" value="blocked"${acc.sim.outside_slot === "blocked" ? " checked" : ""}>${esc(T("not open them"))}</label></div></fieldset></section>
      <div class="ad-acts"><button type="button" class="ds-btn primary" id="m-save">${esc(T("Save the missions and access"))}</button></div>`;
  }
  paint();
  body.addEventListener("change", (e) => {
    const el = e.target; dirty = true; say(T("Unsaved changes"));
    if (el.dataset.cfg) { if (el.checked) cfgs.add(el.dataset.cfg); else cfgs.delete(el.dataset.cfg); return; }
    if (el.dataset.sp) { if (el.checked) sp.add(el.dataset.sp); else sp.delete(el.dataset.sp); return; }
    if (el.name === "outside") { acc.sim.outside_slot = el.value; return; }
    if (el.dataset.m === undefined) return;
    const m = missions[Number(el.dataset.m)], f = el.dataset.f;
    const a = acc.missions[m.id] || (acc.missions[m.id] = { class: "view" });
    if (f === "id") { const old = m.id; m.id = el.value.trim().toLowerCase(); acc.missions[m.id] = acc.missions[old]; delete acc.missions[old]; }
    else if (f === "en" || f === "fr") m.title[f] = el.value;
    else if (f === "kind") m.kind = el.value;
    else if (f === "from") m.from = el.value;
    else if (f === "study") m.spacecdf_study = el.value.trim() || null;
    else if (f === "acc") a.class = el.value;
    else if (f.startsWith("team-")) { a.teams = a.teams || {}; const t = f.slice(5); if (el.value) a.teams[t] = el.value; else delete a.teams[t]; }
  });
  body.addEventListener("click", async (e) => {
    if (e.target.closest("#m-add")) { missions.push({ id: `mission${missions.length + 1}`, title: { en: "", fr: "" }, kind: "design", from: "blank", spacecdf_study: null }); paint(); $(`#m-id-${missions.length - 1}`).focus(); return; }
    const rm = e.target.closest("[data-mrm]");
    if (rm) { const m = missions.splice(Number(rm.dataset.mrm), 1)[0]; delete acc.missions[m.id]; dirty = true; paint(); return; }
    if (e.target.closest("#m-save")) {
      acc.sim.configs = [...cfgs]; acc.sim.start_points = [...sp];
      const r = await api("PUT", `/api/registry/classes/${CLS}/missions`, { missions, access: acc }, { etag: rev });
      if (!r.ok) return fail(r);
      rev = r.rev; dirty = false; say(T("Saved."), "ok");
    }
  });
}

/* ── Timetable ───────────────────────────────────────────────────────── */
const DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
const isoDate = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
const mondayOf = (s) => { const d = new Date(`${s}T12:00:00`); const w = (d.getDay() + 6) % 7; d.setDate(d.getDate() - w); return d; };
const addDays = (d, n) => { const x = new Date(d); x.setDate(x.getDate() + n); return x; };

async function timetableSection() {
  const [rt, rk, rp] = await Promise.all([api("GET", "/api/registry/timetable"), api("GET", "/api/registry/catalog"), api("GET", "/api/registry/admin/platform")]);
  if (!rt.ok) return fail(rt);
  const cat = rk.data;
  let tt = rt.data;
  let cost = rp.ok ? rp.data.cost : null;
  const today = new Intl.DateTimeFormat("en-CA", { timeZone: TZ }).format(new Date());
  const params = new URLSearchParams(location.search);
  let week = mondayOf(params.get("week") || (tt.slots.find((s) => s.date >= today) || {}).date || today);
  const reload = async () => {
    const [r, r2] = await Promise.all([api("GET", "/api/registry/timetable"), api("GET", "/api/registry/admin/platform")]);
    if (r.ok) tt = r.data; if (r2.ok) cost = r2.data.cost; paint();
  };
  const money = (v) => T("CAD {{v}}", { v: LANG === "fr" ? v.toFixed(2).replace(".", ",") : v.toFixed(2) });
  /** The date in this week (Mon..Sun) on which Toronto's UTC offset changes, if any. */
  const clockChange = (days) => {
    const off = (d) => { const p = new Intl.DateTimeFormat("en-US", { timeZone: TZ, timeZoneName: "shortOffset" }).formatToParts(new Date(`${d}T17:00:00Z`)).find((x) => x.type === "timeZoneName"); return p ? p.value : ""; };
    for (let i = 1; i < days.length; i++) if (off(days[i]) !== off(days[i - 1])) return days[i];
    const prev = isoDate(addDays(new Date(`${days[0]}T12:00:00`), -1));
    return off(prev) !== off(days[0]) ? days[0] : null;
  };
  function slotBtn(s) {
    const team = s.team ? ` · ${teamLabel(s.team)}` : (s.sim && s.sim.on_console ? ` · ${T("On console")}${C}${teamLabel(s.sim.on_console)}` : "");
    return `<button type="button" class="ad-slot k-${esc(s.kind)}" data-slot="${esc(s.id)}"><span class="t">${esc(s.start)}–${esc(s.end)}</span>
      <span>${esc((s.title && s.title[LANG]) || s.id)}</span><span class="k">${s.draft ? `${esc(T("draft"))} · ` : ""}${esc(T(s.kind))}${esc(team)}${s.audience === "instructors" ? ` · ${esc(T("instructors"))}` : ""}</span></button>`;
  }
  function paint() {
    const days = [...Array(7)].map((_, i) => isoDate(addDays(week, i)));
    const nxt = tt.slots.find((s) => s.state === "now") || tt.slots.find((s) => s.state === "later");
    const weeks = [...Array(16)].map((_, i) => isoDate(addDays(week, 7 * (i + 1))));
    const cc = clockChange(days);
    const costHtml = cost && cost.months.length ? `<section class="ad-sec" aria-labelledby="h-tcost"><h3 id="h-tcost">${esc(T("Cost of this timetable"))}</h3>
        <div class="ad-tablewrap"><table class="ds-table"><thead><tr><th scope="col">${esc(T("Month"))}</th><th scope="col" class="n">${esc(T("Machine hours (ground / simulator / voice)"))}</th><th scope="col" class="n">${esc(T("Total with fixed costs"))}</th></tr></thead>
        <tbody>${cost.months.map((m) => `<tr><td>${esc(m.month)}</td><td class="n">${m.hours.ground} / ${m.hours.sim} / ${m.hours.voice}</td><td class="n">${esc(money(m.total_cad))}</td></tr>`).join("")}</tbody></table></div>
        <p class="ad-sub">${esc(T("Term total: {{v}}. Drafts are not counted. Simulator days run until 23:00 and the machines stop at 23:10.", { v: money(cost.total_cad) }))}</p></section>` : "";
    body.innerHTML = `<section class="ad-sec" aria-labelledby="h-next"><h3 id="h-next">${esc(T("Next session"))}</h3>
        <p class="ad-p">${nxt ? `${esc(fmt.when(nxt.starts_at))}–${esc(fmt.time(nxt.ends_at))} · ${esc(T(nxt.kind))} · ${esc((nxt.title && nxt.title[LANG]) || "")}` : esc(T("No session planned."))}</p>
        <p class="ad-sub">${esc(T("Times are Toronto time. A weekly copy keeps the same clock time across the change to summer time."))}</p>${crewLinks()}</section>
      <section class="ad-sec" aria-labelledby="h-week"><div class="ad-acts"><h3 id="h-week" style="margin-right:auto">${esc(T("Week of {{d}}", { d: fmt.day(`${days[0]}T17:00:00Z`) }))}</h3>
        <button type="button" class="ds-btn" data-wk="-1">${esc(T("Previous week"))}</button><button type="button" class="ds-btn" data-wk="0">${esc(T("This week"))}</button>
        <button type="button" class="ds-btn" data-wk="1">${esc(T("Next week"))}</button><button type="button" class="ds-btn primary" id="tt-new">${esc(T("New slot"))}</button></div>
        ${cc ? `<p class="ds-banner info" role="note">${esc(T("The clocks change on {{d}}. Slots keep their Toronto clock time; the machines follow it.", { d: fmt.day(`${cc}T17:00:00Z`) }))}</p>` : ""}
        <div class="ad-week">${days.map((d, i) => `<section class="ad-day${d === today ? " is-today" : ""}" aria-labelledby="d-${d}"><h4 id="d-${d}">${esc(T(DAYS[i]))} ${esc(d.slice(8))}/${esc(d.slice(5, 7))}</h4>
          ${tt.slots.filter((s) => s.date === d).map(slotBtn).join("")}</section>`).join("")}</div>
        <form id="tt-copy" class="ad-p"><fieldset class="ad-fs"><legend>${esc(T("Copy this week to"))}</legend><div class="ad-checks">${weeks.map((w) => `<label><input type="checkbox" value="${w}">${esc(fmt.day(`${w}T17:00:00Z`))}</label>`).join("")}</div>
          <div class="ad-acts"><button class="ds-btn" type="submit">${esc(T("Copy"))}</button></div></fieldset></form></section>
      <section class="ad-sec" aria-labelledby="h-imp"><h3 id="h-imp">${esc(T("Import from the course schedule"))}</h3>
        <p class="ad-p">${esc(T("Reads design/docs/orbit_north/winter2027/schedule.yaml (written with the course plan). Slots with the same id are replaced; others are kept."))}</p>
        <div class="ad-acts"><button type="button" class="ds-btn" id="tt-dry">${esc(T("Show what would change"))}</button></div><div id="tt-impout"></div></section>
      <section class="ad-sec" aria-labelledby="h-all"><h3 id="h-all">${esc(T("All slots"))}</h3>
        <p class="ad-sub">${esc(T("Failure scenarios for a simulator slot are chosen in the instructor view and kept on the server, never in the timetable."))} <a href="/teach${qs()}">${esc(T("Instructor view"))}</a></p>
        <div class="ad-tablewrap"><table class="ds-table"><thead><tr><th scope="col">${esc(T("When"))}</th><th scope="col">${esc(T("What"))}</th><th scope="col">${esc(T("Who"))}</th><th scope="col">${esc(T("Runs"))}</th><th scope="col">${esc(T("Start point"))}</th><th scope="col"><span class="ds-sr">${esc(T("Publish"))}</span></th></tr></thead>
        <tbody>${tt.slots.map((s) => `<tr><td><button type="button" class="ds-btn sm ghost" data-slot="${esc(s.id)}">${esc(fmt.day(s.starts_at))} ${esc(s.start)}–${esc(s.end)}</button></td><td>${s.draft ? `<span class="ad-badge warn">${esc(T("draft"))}</span> ` : ""}${esc(T(s.kind))} · ${esc((s.title && s.title[LANG]) || s.id)}</td>
          <td>${esc(s.audience === "team" ? teamLabel(s.team) : s.audience === "instructors" ? T("instructors") : T("the whole class"))}${s.sim && s.sim.on_console ? ` · ${esc(T("On console"))}${C}${esc(teamLabel(s.sim.on_console))}` : ""}</td>
          <td>${esc([...s.runs.map((r) => T(r)), ...(s.sim && s.sim.voice ? [T("voice")] : [])].join(", "))}</td><td class="ds-id">${esc(s.sim ? (s.sim.start.name || T("cold boot")) : "")}${s.sim && s.sim.start.type === "saved" ? ` <span class="ad-sub">(${esc(T("saved"))})</span>` : ""}</td>
          <td>${s.draft ? `<button type="button" class="ds-btn sm" data-publish="${esc(s.id)}">${esc(T("Publish"))}<span class="ds-sr"> ${esc(s.id)}</span></button>` : ""}</td></tr>`).join("")}</tbody></table></div></section>
      ${costHtml}`;
  }
  paint();
  const dlg = slotDialog(cat, async (slot, isNew, del) => {
    let r;
    if (del) r = await api("DELETE", `/api/registry/timetable/slots/${encodeURIComponent(slot.id)}`, undefined, { etag: tt.rev });
    else if (isNew) r = await api("POST", "/api/registry/timetable/slots", slot, { etag: tt.rev });
    else r = await api("PUT", `/api/registry/timetable/slots/${encodeURIComponent(isNew === false ? slot._orig : slot.id)}`, slot, { etag: tt.rev });
    if (!r.ok) { fail(r); return false; }
    say(T("Saved."), "ok"); await reload(); return true;
  });
  body.addEventListener("click", async (e) => {
    const wk = e.target.closest("[data-wk]");
    if (wk) { const n = Number(wk.dataset.wk); week = n === 0 ? mondayOf(today) : addDays(week, 7 * n); paint(); return; }
    const pub = e.target.closest("[data-publish]");
    if (pub) {
      const s0 = tt.slots.find((s) => s.id === pub.dataset.publish);
      const keep = { ...s0 }; for (const k of ["starts_at", "ends_at", "state"]) delete keep[k];
      keep.draft = false;
      const r = await api("PUT", `/api/registry/timetable/slots/${encodeURIComponent(s0.id)}`, keep, { etag: tt.rev });
      if (!r.ok) return fail(r);
      say(T("Published: {{id}}. Students see it and the machines start for it.", { id: s0.id }), "ok"); await reload(); return;
    }
    const sb = e.target.closest("[data-slot]");
    if (sb) { dlg.open(tt.slots.find((s) => s.id === sb.dataset.slot), null, tt.slots); return; }
    if (e.target.closest("#tt-new")) { dlg.open(null, isoDate(week), tt.slots); return; }
    if (e.target.closest("#tt-dry")) {
      const r = await api("POST", "/api/registry/timetable/import", {});
      if (!r.ok) return fail(r);
      $("#tt-impout").innerHTML = `<p class="ad-p">${esc(T("Dry run: nothing is saved yet. {{n}} slots read; {{r}} replace existing slots; {{d}} come in as drafts.", { n: r.data.slots.length, r: r.data.replaces.length, d: r.data.slots.filter((x) => x.draft).length }))}</p>
        <ul>${r.data.slots.map((s) => `<li>${esc(s.date)} ${esc(s.start)}–${esc(s.end)} · ${esc(T(s.kind))} · ${esc(s.title[LANG] || s.id)}${s.note ? ` <span class="ad-sub">(${esc(s.note.slice(0, 80))})</span>` : ""}</li>`).join("")}</ul>
        <div class="ad-acts"><button type="button" class="ds-btn primary" id="tt-apply">${esc(T("Import {{n}} slots", { n: r.data.slots.length }))}</button></div>`;
      return;
    }
    if (e.target.closest("#tt-apply")) {
      const r = await api("POST", "/api/registry/timetable/import?apply=1", {}, { etag: tt.rev });
      if (!r.ok) return fail(r);
      say(T("Saved."), "ok"); await reload();
    }
  });
  body.addEventListener("submit", async (e) => {
    if (e.target.id !== "tt-copy") return;
    e.preventDefault();
    const to = $$("#tt-copy input:checked").map((c) => c.value);
    if (!to.length) return;
    const r = await api("POST", "/api/registry/timetable/copy", { week_of: isoDate(week), to }, { etag: tt.rev });
    if (!r.ok) return fail(r);
    say(T("Saved."), "ok"); await reload();
  });
}

function slotDialog(cat, onSave) {
  const dlg = document.createElement("dialog");
  dlg.className = "ad-dlg"; dlg.setAttribute("aria-labelledby", "sd-h");
  const opt = (v, l, cur) => `<option value="${esc(v)}"${v === cur ? " selected" : ""}>${esc(l)}</option>`;
  const classes = B.classes;
  document.body.appendChild(dlg);
  let cur = null, opener = null;
  /** Start points in groups: cold, course (crs-), cards, saved in the simulator, and the end state
   * the registry saves after each earlier simulator slot (value "saved:<name>"). */
  function startOptions(sim, s) {
    const curv = sim.start.type === "cold" ? "cold" : sim.start.type === "saved" ? `saved:${sim.start.name}` : sim.start.name;
    const g = (label, items) => items.length ? `<optgroup label="${esc(T(label))}">${items.join("")}</optgroup>` : "";
    const sp = cat.start_points || [];
    const course = sp.filter((b) => b.kind === "course").map((b) => opt(b.name, `${b.name} · ${(b.title || {})[LANG] || ""}${b.built === false ? ` (${T("not built yet")})` : ""}`, curv));
    const cards = sp.filter((b) => b.kind === "card").map((b) => opt(b.name, b.name, curv));
    const other = sp.filter((b) => b.kind === "saved" || b.kind === "auto").map((b) => opt(b.name, b.name, curv));
    const cls = s ? s.class : B.cls;
    const ends = (window.__ttSlots || []).filter((x) => x.kind === "sim" && x.class === cls && (!s || x.id !== s.id) && (!s || `${x.date} ${x.end}` <= `${s.date} ${s.start}`))
      .map((x) => opt(`saved:${cls}-${x.id}-end`.slice(0, 106), T("End of {{id}} ({{d}})", { id: x.id, d: x.date }), curv));
    const known = new Set([...sp.map((b) => b.name), ...ends.map(() => "")]);
    const extra = curv && curv !== "cold" && !curv.startsWith("saved:") && !known.has(curv) ? opt(curv, curv, curv) : "";
    const extraSaved = curv && curv.startsWith("saved:") && !ends.some((o) => o.includes(`value="${esc(curv)}"`)) ? opt(curv, curv.slice(6), curv) : "";
    return opt("cold", T("cold boot"), curv) + g("Course start points", course) + g("Card breakpoints", cards) + g("Saved in the simulator", other) + g("End state of an earlier slot", ends) + extra + extraSaved;
  }
  function render(s, date) {
    const sim = (s && s.sim) || { config: "eosat1", start: { type: "cold" }, voice: true, others: "view" };
    const kind = s ? s.kind : "class";
    const cfg = cat.sim_configs.find((c) => c.id === sim.config) || cat.sim_configs[0] || { scenarios: [] };
    dlg.innerHTML = `<h3 id="sd-h">${esc(T(s ? "Edit slot" : "New slot"))}</h3><form method="dialog" class="ad-form" id="sd-form">
      <div class="ds-field"><label for="sd-id">${esc(T("Id"))}</label><input id="sd-id" class="ds-input" required pattern="[a-z0-9][a-z0-9._-]{0,79}" value="${esc(s ? s.id : `slot-${date}`)}"></div>
      <div class="ds-field"><label for="sd-date">${esc(T("Date"))}</label><input id="sd-date" class="ds-input" type="date" required value="${esc(s ? s.date : date)}"></div>
      <div class="ds-field"><label for="sd-a">${esc(T("Start"))}</label><input id="sd-a" class="ds-input" type="time" required value="${esc(s ? s.start : "17:30")}"></div>
      <div class="ds-field"><label for="sd-b">${esc(T("End"))}</label><input id="sd-b" class="ds-input" type="time" required value="${esc(s ? s.end : "20:30")}"></div>
      <div class="ds-field"><label for="sd-k">${esc(T("Kind"))}</label><select id="sd-k" class="ds-select">${["class", "open-lab", "sim"].map((k) => opt(k, T(k), kind)).join("")}</select></div>
      <div class="ds-field"><label for="sd-c">${esc(T("Class"))}</label><select id="sd-c" class="ds-select">${classes.map((c) => opt(c.id, c.title[LANG] || c.id, s ? s.class : B.cls)).join("")}</select></div>
      <div class="ds-field"><label for="sd-au">${esc(T("Audience"))}</label><select id="sd-au" class="ds-select">${[["class", "the whole class"], ["team", "one team"], ["instructors", "instructors"]].map(([v, l]) => opt(v, T(l), s ? s.audience : "class")).join("")}</select></div>
      <div class="ds-field"><label for="sd-t">${esc(T("Team"))}</label><select id="sd-t" class="ds-select">${opt("", T("none"), s ? s.team || "" : "")}${opt("garnet", T("Garnet"), s ? s.team : "")}${opt("grey", T("Grey"), s ? s.team : "")}</select></div>
      <fieldset class="ad-fs ad-wide"><legend>${esc(T("Hosts on in this slot"))}</legend><div class="ad-checks">${["design", "tools"].map((r) => `<label><input type="checkbox" data-run="${r}"${!s || s.runs.includes(r) ? " checked" : ""}>${esc(T(r))}</label>`).join("")}</div></fieldset>
      <div class="ds-field"><label for="sd-en">${esc(T("Title in English"))}</label><input id="sd-en" class="ds-input" maxlength="160" value="${esc(s ? s.title.en : "")}"></div>
      <div class="ds-field"><label for="sd-fr">${esc(T("Title in French"))}</label><input id="sd-fr" class="ds-input" maxlength="160" value="${esc(s ? s.title.fr : "")}"></div>
      <fieldset class="ad-fs ad-wide" id="sd-sim"${kind === "sim" ? "" : " hidden"}><legend>${esc(T("Simulator"))}</legend><div class="ad-form" style="margin:0">
        <div class="ds-field"><label for="sd-cfg">${esc(T("Configuration"))}</label><select id="sd-cfg" class="ds-select">${cat.sim_configs.map((c) => opt(c.id, c.id, sim.config)).join("")}</select></div>
        <div class="ds-field ad-wide"><label for="sd-sp">${esc(T("Start point"))}</label><select id="sd-sp" class="ds-select">${startOptions(sim, s)}</select>
          <span class="hint">${esc(T("Course start points (crs-) are built on the simulator by c2o breakpoints build. An end state is saved by the registry 0 to 10 minutes after a simulator slot ends."))}</span></div>
        <div class="ds-field"><label for="sd-sc">${esc(T("Scenario"))}</label><select id="sd-sc" class="ds-select" aria-describedby="sd-sc-h">${opt("", T("none"), sim.scenario || "")}${(cfg.scenarios || []).map((x) => opt(x, x, sim.scenario)).join("")}</select>
          <span class="hint" id="sd-sc-h">${esc(T("Teaching team only. For the failures of a graded simulation, use the instructor view."))}</span></div>
        <label class="ds-check ad-wide"><input type="checkbox" id="sd-hold"${(sim.hold ?? ((s ? s.audience : "class") === "class")) ? " checked" : ""}> ${esc(T("Hold: freeze after the start point loads, until the instructor starts the simulator"))}</label>
        <div class="ds-field"><label for="sd-on">${esc(T("On console"))}</label><select id="sd-on" class="ds-select">${opt("", T("both teams"), sim.on_console || "")}${opt("garnet", T("Garnet"), sim.on_console)}${opt("grey", T("Grey"), sim.on_console)}</select></div>
        <div class="ds-field"><label for="sd-ob">${esc(T("Observing"))}</label><select id="sd-ob" class="ds-select">${opt("", T("none"), sim.observing || "")}${opt("garnet", T("Garnet"), sim.observing)}${opt("grey", T("Grey"), sim.observing)}</select></div>
        <fieldset class="ad-fs ad-wide"><legend>${esc(T("Console plan by position"))}</legend>
          <p class="hint" id="sd-cp-h">${esc(T("Which team flies each position when the slot starts (a mixed crew, as in week 9). A position left on \"as the slot\" follows On console. The instructor can still switch a position during the slot."))}</p>
          <div class="ad-form" style="margin:0">${(cat.positions || []).map((ps) => `<div class="ds-field"><label for="sd-cp-${esc(ps.id)}">${esc(ps[LANG] || ps.id)}</label><select id="sd-cp-${esc(ps.id)}" class="ds-select" data-cp="${esc(ps.id)}" aria-describedby="sd-cp-h">${opt("", T("as the slot"), (sim.console || {})[ps.id] || "")}${opt("garnet", T("Garnet"), (sim.console || {})[ps.id])}${opt("grey", T("Grey"), (sim.console || {})[ps.id])}</select></div>`).join("")}</div></fieldset>
        <div class="ds-field"><label for="sd-ot">${esc(T("People outside the slot"))}</label><select id="sd-ot" class="ds-select">${opt("view", T("watch the simulator screens"), sim.others)}${opt("blocked", T("not open them"), sim.others)}</select></div>
        <label class="ds-check"><input type="checkbox" id="sd-v"${sim.voice !== false ? " checked" : ""}> ${esc(T("Voice loops"))}</label></div></fieldset>
      <label class="ds-check ad-wide"><input type="checkbox" id="sd-draft"${s && s.draft ? " checked" : ""}> ${esc(T("Draft: only instructors see it and the machines ignore it"))}</label>
      <div class="ds-field"><label for="sd-also">${esc(T("Other breakpoints for this slot"))}</label><input id="sd-also" class="ds-input" value="${esc(((s && s.sim && s.sim.also) || []).join(" "))}" aria-describedby="sd-also-h"><span class="hint" id="sd-also-h">${esc(T("Names separated by spaces. The instructor loads them from the instructor console during the slot."))}</span></div>
      <div class="ds-field ad-wide"><label for="sd-n">${esc(T("Note"))}</label><input id="sd-n" class="ds-input" maxlength="400" value="${esc((s && s.note) || "")}"></div>
      <div class="ad-acts ad-wide"><button class="ds-btn primary" value="save">${esc(T("Save"))}</button><button class="ds-btn" value="cancel" formnovalidate>${esc(T("Cancel"))}</button>
        ${s ? `<button class="ds-btn danger" value="delete" formnovalidate>${esc(T("Delete this slot"))}</button>` : ""}</div></form>`;
    $("#sd-k", dlg).addEventListener("change", (e) => { $("#sd-sim", dlg).hidden = e.target.value !== "sim"; });
  }
  dlg.addEventListener("close", async () => {
    const v = dlg.returnValue;
    if (v === "save" || v === "delete") {
      if (v === "delete" && !confirm(T("Delete the slot {{id}}?", { id: cur.id }))) { dlg.showModal(); return; }
      const kind = $("#sd-k", dlg).value;
      const sp = $("#sd-sp", dlg).value;
      const slot = { id: $("#sd-id", dlg).value.trim().toLowerCase(), date: $("#sd-date", dlg).value, start: $("#sd-a", dlg).value, end: $("#sd-b", dlg).value,
        kind, class: $("#sd-c", dlg).value, audience: $("#sd-au", dlg).value, team: $("#sd-t", dlg).value || null,
        runs: [...$$("[data-run]", dlg).filter((c) => c.checked).map((c) => c.dataset.run), ...(kind === "sim" ? ["sim"] : [])],
        title: { en: $("#sd-en", dlg).value, fr: $("#sd-fr", dlg).value }, note: $("#sd-n", dlg).value, draft: $("#sd-draft", dlg).checked };
      if (kind === "sim") slot.sim = { config: $("#sd-cfg", dlg).value, start: sp === "cold" ? { type: "cold" } : sp.startsWith("saved:") ? { type: "saved", name: sp.slice(6) } : { type: "breakpoint", name: sp },
        hold: $("#sd-hold", dlg).checked,
        scenario: $("#sd-sc", dlg).value || null, voice: $("#sd-v", dlg).checked, on_console: $("#sd-on", dlg).value || null,
        observing: $("#sd-ob", dlg).value || null, others: $("#sd-ot", dlg).value,
        also: $("#sd-also", dlg).value.split(/\s+/).filter(Boolean),
        console: Object.fromEntries($$("[data-cp]", dlg).filter((s) => s.value).map((s) => [s.dataset.cp, s.value])) };
      if (cur) slot._orig = cur.id;
      const ok = await onSave(v === "delete" ? cur : slot, cur ? false : true, v === "delete");
      if (!ok) { dlg.showModal(); return; }
    }
    if (opener) opener.focus();
  });
  return { open(s, date, all) { if (all) window.__ttSlots = all; opener = document.activeElement; cur = s; render(s, date || (s && s.date)); dlg.returnValue = ""; dlg.showModal(); $("#sd-id", dlg).focus(); } };
}

/* ── Platform ────────────────────────────────────────────────────────── */
async function platformSection() {
  const r = await api("GET", "/api/registry/admin/platform");
  if (!r.ok) return fail(r);
  const p = r.data;
  const c = p.controller || null;
  const sess = (p.control && p.control.session) || {};
  const onoff = (v) => `<span class="ad-badge ${v === "on" ? "ok" : ""}">${esc(T(v || "unknown"))}</span>`;
  const act = (vm) => (c && c.actual && c.actual[vm]) ? esc(c.actual[vm]) : esc(T("unknown"));
  const WARN = { "held-session": "Stop held until {{until}} because a session is marked running",
    "hold-expired": "Stopped although a session was marked running (one hour past the planned stop)", "stopping-soon": "Stops at {{at}}" };
  const warn = (w) => esc(T(WARN[w.code] || w.code, { until: w.until ? fmt.time(w.until) : "", at: w.at ? fmt.time(w.at) : "" }));
  const money = (v) => T("CAD {{v}}", { v: LANG === "fr" ? String(v.toFixed(2)).replace(".", ",") : v.toFixed(2) });
  body.innerHTML = `<section class="ad-sec" aria-labelledby="h-run"><h3 id="h-run">${esc(T("What runs now"))}</h3>
      <div class="ad-tablewrap"><table class="ds-table"><thead><tr><th scope="col"><span class="ds-sr">VM</span></th><th scope="col">${esc(T("wanted"))}</th><th scope="col">${esc(T("actual"))}</th></tr></thead><tbody>
      ${[["ground", "Ground (design, tools, mission control)"], ["sim", "Simulator"], ["voice", "Voice"]].map(([k, l]) => `<tr><th scope="row">${esc(T(l))}</th><td>${onoff(p.wanted[k])}</td><td>${act(k)}</td></tr>`).join("")}</tbody></table></div>
      <dl class="ad-kv"><dt>${esc(T("Simulator link"))}</dt><dd>${esc(T(p.link_up ? "connected" : "not connected"))}</dd>
        <dt>${esc(T("Next change"))}</dt><dd>${p.next_change ? `${esc(fmt.when(p.next_change.at))}: ${Object.entries(p.next_change.wanted).map(([k, v]) => `${esc(k)} ${esc(T(v))}`).join(", ")}` : esc(T("none"))}</dd></dl>
      ${p.ground_off_at ? `<p class="ds-banner info">${esc(T("The platform stops at {{t}}.", { t: fmt.time(p.ground_off_at) }))}</p>` : ""}
      ${c && c.warnings && c.warnings.length ? `<ul class="ds-banner warn">${c.warnings.map((w) => `<li>${esc(w.vm)}: ${warn(w)}</li>`).join("")}</ul>` : ""}
      <div class="ad-acts"><button type="button" class="ds-btn primary" id="pf-ext">${esc(T("Extend this session by 30 minutes"))}</button>
        <label class="ds-check"><input type="checkbox" id="pf-sess"${sess.running ? " checked" : ""}> ${esc(T("A simulator session is running"))}</label></div>
      <p class="ad-sub">${esc(T("While this is on, the controller holds the machines for up to an hour past the planned stop and warns here."))}</p></section>
    <section class="ad-sec" aria-labelledby="h-ctl"><h3 id="h-ctl">${esc(T("Controller"))}</h3>
      <p class="ad-p">${c ? esc(T("Last run: {{at}}", { at: fmt.stamp(c.at) })) : esc(T("The controller has not reported yet."))}</p>
      ${c && c.paused ? `<p class="ds-banner warn">${esc(T("Paused: it starts and stops nothing. Resume with c2o schedule resume."))}</p>` : ""}
      <dl class="ad-kv"><dt>${esc(T("Started by hand until"))}</dt><dd>${p.control.up ? esc(fmt.stamp(p.control.up.until)) : "–"}</dd>
        <dt>${esc(T("Stopped by hand until"))}</dt><dd>${p.control.down ? esc(fmt.stamp(p.control.down.until)) : "–"}</dd>
        <dt>${esc(T("Extended until"))}</dt><dd>${p.control.extend ? esc(fmt.stamp(p.control.extend.until)) : "–"}</dd>
        <dt>${esc(T("Paused"))}</dt><dd>${esc(T(p.control.paused ? "Yes" : "No"))}</dd></dl>
      <h4 class="ds-h">${esc(T("By hand, from your computer"))}</h4>
      <code class="ad-cmd">c2o up --for 3h      # ${esc(T("start everything now, for 3 hours"))}
c2o down            # ${esc(T("stop everything until the next slot"))}
c2o schedule show   # ${esc(T("what the controller plans"))}
c2o breakpoints build   # ${esc(T("build the course start points on the simulator (outside class, about 25 minutes)"))}</code></section>
    <section class="ad-sec" aria-labelledby="h-cost"><h3 id="h-cost">${esc(T("Cost of this timetable"))}</h3>
      <div class="ad-tablewrap"><table class="ds-table"><thead><tr><th scope="col">${esc(T("Month"))}</th><th scope="col" class="n">${esc(T("Machine hours (ground / simulator / voice)"))}</th><th scope="col" class="n">${esc(T("Machines"))}</th><th scope="col" class="n">${esc(T("Total with fixed costs"))}</th></tr></thead>
      <tbody>${p.cost.months.map((m) => `<tr><td>${esc(m.month)}</td><td class="n">${m.hours.ground} / ${m.hours.sim} / ${m.hours.voice}</td><td class="n">${esc(money(m.vms_cad))}</td><td class="n">${esc(money(m.total_cad))}</td></tr>`).join("")}</tbody></table></div>
      <p class="ad-sub">${esc(T("Rough list prices in Toronto, CAD at 1.39 to the US dollar. Fixed costs (load balancer, disks, addresses) are about CAD {{f}} a month whatever runs. Running everything around the clock would add about CAD {{a}} a month.", { f: Math.round(p.cost.fixed_cad_month), a: Math.round(p.cost.always_on_vms_cad_month || 0) }))}</p></section>`;
  $("#pf-ext").addEventListener("click", async () => {
    const r2 = await api("POST", "/api/registry/admin/platform/extend", { minutes: 30 });
    if (!r2.ok) return fail(r2);
    say(T("Extended until {{t}}.", { t: fmt.time(r2.data.extend.until) }), "ok");
  });
  $("#pf-sess").addEventListener("change", async (e) => {
    const r2 = await api("POST", "/api/registry/admin/platform/session", { running: e.target.checked });
    if (!r2.ok) { e.target.checked = !e.target.checked; return fail(r2); }
    say(T("Saved."), "ok");
  });
}

const SECTIONS = { today: todaySection, classes: classesSection, accounts: accountsSection, roles: rolesSection, missions: missionsSection,
  timetable: timetableSection, platform: platformSection };
classPicker();
(SECTIONS[B.section] || todaySection)().catch((e) => say(String(e && e.message || e), "err"));
