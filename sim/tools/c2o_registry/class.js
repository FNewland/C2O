/* C2O student view (sim/tools/c2o_registry/views.py, /class): the signed-in student's class,
 * team, roles and position for the slot in force or the next one, what is open and until when,
 * the next sessions, links to what they may open, and where to submit. Nothing about other
 * students. Strings come from the page (B.S, English keys). */
const B = JSON.parse(document.getElementById("ad-boot").textContent);
const S = B.S || {};
const T = (k, v = {}) => String(S[k] ?? k).replace(/\{\{(\w+)\}\}/g, (m, n) => (v[n] ?? m));
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const $ = (sel, root = document) => root.querySelector(sel);
const body = $("#ad-body");
const LANG = B.lang === "fr" ? "fr" : "en";
const LOC = LANG === "fr" ? "fr-CA" : "en-CA";
const TZ = "America/Toronto";
const q = LANG === "fr" ? "?lang=fr" : "";

const fmt = {
  time: (iso) => new Intl.DateTimeFormat(LOC, { timeZone: TZ, hour: "2-digit", minute: "2-digit", hour12: false }).format(new Date(iso)),
  when: (iso) => new Intl.DateTimeFormat(LOC, { timeZone: TZ, weekday: "long", day: "numeric", month: "long", hour: "2-digit", minute: "2-digit", hour12: false }).format(new Date(iso)),
};
const title = (s) => (s && s.title && (s.title[LANG] || s.title.en)) || "";
const teamLabel = (t) => T(t === "garnet" ? "Garnet" : "Grey");
async function get(path) {
  const r = await fetch(path, { credentials: "same-origin", cache: "no-store" });
  return r.ok ? r.json() : null;
}

async function main() {
  const [me, now, cat] = await Promise.all([get("/api/registry/me"), get("/api/registry/now"), get("/api/registry/catalog")]);
  if (!me) { body.innerHTML = `<p class="ad-p">${esc(T("This page could not reach its server. Reload it in a minute."))}</p>`; return; }
  const posLabel = (p) => { const x = ((cat || {}).positions || []).find((y) => y.id === p); return x ? x[LANG] : p; };
  const roleLabel = (key) => key.split("+").map((x) => { const r = ((cat || {}).design_roles || []).find((y) => y.id === x); return r ? r[LANG] : x; }).join(" + ");
  const mine = (me.classes || []).filter((c) => c.role === "student");
  let html = "";
  if (B.teaches || (me.teaching || []).length || me.instructor) {
    html += `<p class="ds-banner info" role="note">${esc(T("You are on a teaching team."))} <a href="/teach${q}">${esc(T("Open the instructor view"))}</a></p>`;
  }
  if (!mine.length) {
    html += `<div class="vw-now is-off"><h3>${esc(T("You are not on a class list yet"))}</h3><p>${esc(T("Your instructor adds you when the class list arrives. Until then the videos and the open books are available."))}</p></div>`;
    html += links({ videos: "/videos" + q });
    body.innerHTML = html; return;
  }
  const c = mine[0];
  const slot = now && now.slot, nxt = now && now.next;
  const sim = (now && now.sim) || {};
  const open = (now && now.open) || {};
  const until = slot ? fmt.time(slot.ends_at) : "";

  // now
  if (slot) {
    const seats = (sim.seats || []).map((x) => `${posLabel(x.position)} (${teamLabel(x.team)}, ${T(x.role === "operator" ? "operator" : "observer")})`);
    const as = { operator: T("You command from your position."), observer: T("You observe: you see what the operators see, cannot command, and write timed comments."), viewer: T("You can watch the simulator screens."), none: "" }[sim.as] || "";
    html += `<section class="ad-sec" aria-labelledby="h-now"><h3 id="h-now">${esc(T("Now"))}</h3><div class="vw-now">
      <p class="vw-big">${esc(title(slot))}</p><p>${esc(T("Until {{t}}", { t: until }))}${slot.team ? ` · ${esc(teamLabel(slot.team))}` : ""}</p>
      ${seats.length ? `<p>${esc(T("Your position now: {{p}}", { p: seats.join("; ") }))}</p>` : ""}${as ? `<p>${esc(as)}</p>` : ""}
      ${now.stopping ? `<p>${esc(T("The platform stops at {{t}}. Download your logbook before then.", { t: fmt.time(now.stopping.at) }))}</p>` : ""}</div></section>`;
  } else {
    html += `<section class="ad-sec" aria-labelledby="h-now"><h3 id="h-now">${esc(T("Now"))}</h3><div class="vw-now is-off">
      <p class="vw-big">${esc(T("No session for you right now"))}</p>
      <p>${esc(T("The platform runs during timetabled sessions only, and the simulator only in simulator sessions. Outside them the screens may be closed or show the last recorded data."))}</p>
      ${nxt ? `<p>${esc(T("Your next session: {{w}}, {{t}}", { w: fmt.when(nxt.starts_at), t: title(nxt) }))}</p>` : ""}</div></section>`;
  }

  // open now
  const L = B.links || {};
  const avail = {};
  if (open.design && L.design) avail.design = L.design;
  if (open.tools && L.tools) avail.tools = L.tools;
  if (sim.may_view) { for (const k of ["ops", "plan", "tm", "orbit", "radio"]) if (L[k]) avail[k] = L[k]; }
  avail.videos = "/videos" + q;
  html += `<section class="ad-sec" aria-labelledby="h-open"><h3 id="h-open">${esc(T("Open now"))}</h3>${links(avail)}
    ${!sim.may_view && slot ? `<p class="ad-sub">${esc(T("The simulator screens open in simulator sessions."))}</p>` : ""}</section>`;

  // my class
  const op = (c.ops || {}).operator || [], ob = (c.ops || {}).observer || [];
  html += `<section class="ad-sec" aria-labelledby="h-me"><h3 id="h-me">${esc(T("My class"))}</h3><dl class="ad-kv">
    <dt>${esc(T("Class"))}</dt><dd>${esc(c.title[LANG] || c.title.en)}</dd>
    <dt>${esc(T("Team"))}</dt><dd>${esc(c.team ? teamLabel(c.team) : T("No team yet"))}</dd>
    <dt>${esc(T("Design roles"))}</dt><dd>${esc(((c.design || {}).roles || []).map(roleLabel).join(", ") || T("none yet"))}</dd>
    <dt>${esc(T("Operations positions"))}</dt><dd>${esc([...op.map((x) => `${posLabel(x.position)} (${teamLabel(x.team)}, ${T("operator")})`), ...ob.map((x) => `${posLabel(x.position)} (${teamLabel(x.team)}, ${T("observer")})`)].join("; ") || T("none yet"))}</dd></dl></section>`;

  // next sessions
  const tt = await get("/api/registry/timetable");
  const later = ((tt && tt.slots) || []).filter((s) => s.state === "later" && s.class === c.id && (s.audience !== "team" || s.team === c.team)).slice(0, 5);
  html += `<section class="ad-sec" aria-labelledby="h-next"><h3 id="h-next">${esc(T("Next sessions"))}</h3>${later.length ? `<ul class="vw-plan">${later.map((s) =>
    `<li><span class="t">${esc(fmt.when(s.starts_at))}</span><span>${esc(title(s))}</span></li>`).join("")}</ul>` : `<p class="ad-p">${esc(T("No session planned."))}</p>`}
    <p class="ad-sub">${esc(T("Times are Toronto time. A weekly copy keeps the same clock time across the change to summer time."))}</p></section>`;

  // submitting
  html += `<section class="ad-sec" aria-labelledby="h-sub"><h3 id="h-sub">${esc(T("Handing in your work"))}</h3>
    <p class="ad-p">${esc(T("Submit every piece of work in Brightspace, in the folder of the week, before Thursday 23:59. The course site on communiversity.studio has the instructions and the file names. Nothing is submitted here."))}</p></section>`;
  body.innerHTML = html;
}

function links(map) {
  const label = { design: "SpaceCDF (design)", tools: "Engineering tools", ops: "Mission control", plan: "Mission planner", tm: "Delayed telemetry", orbit: "Orbit tools", radio: "Radio view", videos: "Course videos" };
  const items = Object.entries(map).filter(([, v]) => v).map(([k, v]) => `<li><a href="${esc(v)}">${esc(T(label[k] || k))}</a></li>`);
  return items.length ? `<ul class="vw-links">${items.join("")}</ul>` : "";
}

main().catch((e) => { body.innerHTML = `<p class="ad-p">${esc(String((e && e.message) || e))}</p>`; });
