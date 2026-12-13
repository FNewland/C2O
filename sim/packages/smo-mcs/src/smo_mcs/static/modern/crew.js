/* ============================================================================
 * MCS class crews — the participant side (WP5, winter 2027)
 * ============================================================================
 * With a class registry (Garnet and Grey, several operators per position,
 * observers), this module puts a "where am I" bar under the console header:
 * team, the position in view and the person's role there, who holds the
 * position's command key, who is preparing a command at it, the slot and the
 * spacecraft phase, and the class pause. It also gives
 *
 *   observers   a comment panel: one of the five course-pack tags, what
 *               happened, what the operator did or said, the effect; the
 *               time, card and step are captured on the server; their own
 *               comments listed; the observation-log export (print, JSON, CSV);
 *   operators   "Take the command key" / "Ask for the key", presence while
 *               they build a command, and the console-log export.
 *
 * Every rule is enforced on the server (crew_http.py, seats_http.py): this
 * page only shows what the server allows. Without a registry nothing shows.
 * ============================================================================ */
import { I18n, tText, tdb, getLang, onLangChange } from "/static/shared/i18n.js";
import { esc } from "/static/shared/components.js";
import { ensureCrewCss, teamChip, teamName, roleWord, TAGS, tagLabel, localTime, simTime, slotTitle } from "/static/shared/crewui.js";

ensureCrewCss();
const $ = (id) => document.getElementById(id);
const C = { data: null, positions: {}, position: null, presence: {}, comments: [], released: [], panel: false, err: "" };
try { C.position = localStorage.getItem("mcs.position"); } catch (e) { /* */ }

const CSS = `
#crew-bar{display:flex;flex-wrap:wrap;align-items:center;gap:var(--sp-2) var(--sp-3);padding:6px var(--sp-4);
  border-top:1px solid var(--line);background:var(--s1);font-size:var(--fs-label);color:var(--tx2)}
#crew-bar[hidden]{display:none}
#crew-bar b{color:var(--val);font-weight:600}
#crew-bar .grow{flex:1}
#crew-bar .sep{width:1px;height:18px;background:var(--line-2)}
#crew-bar .ds-btn{min-height:24px;padding:0 10px;font-size:var(--fs-label)}
#crew-bar .prep{color:var(--tx)}
#crew-bar .prep.armed{color:var(--warn);font-weight:600}
#crew-pause{display:block}
#crew-pause[hidden]{display:none}
#crew-panel{position:fixed;top:120px;right:12px;bottom:12px;z-index:44;width:min(420px,calc(100vw - 24px));overflow:auto;
  background:var(--s1);border:1px solid var(--line-2);border-radius:var(--radius-lg);box-shadow:0 6px 24px rgba(0,0,0,.4);
  padding:var(--sp-3);display:flex;flex-direction:column;gap:var(--sp-2)}
#crew-panel[hidden]{display:none}
#crew-panel h2{font-size:var(--fs-body);font-weight:600;margin:0;color:var(--val)}
#crew-panel .hd{display:flex;align-items:center;gap:var(--sp-2)}
#crew-panel .hd .grow{flex:1}
#crew-panel fieldset{border:1px solid var(--line-2);border-radius:var(--radius);padding:6px 8px;margin:0}
#crew-panel legend{font-size:var(--fs-label);color:var(--tx2);padding:0 4px}
#crew-panel .tags{display:flex;flex-direction:column;gap:2px}
#crew-panel .tags label{display:flex;gap:6px;align-items:center;font-size:var(--fs-label);color:var(--tx);min-height:24px;cursor:pointer}
#crew-panel .fld{display:flex;flex-direction:column;gap:3px;font-size:var(--fs-label);color:var(--tx2)}
#crew-panel textarea{font:inherit;font-size:var(--fs-body);background:var(--bg);color:var(--val);border:1px solid var(--line-2);
  border-radius:var(--radius);padding:4px 6px;min-height:44px;resize:vertical}
#crew-panel textarea:focus{outline:none;border-color:var(--accent);box-shadow:0 0 0 1px var(--accent)}
#crew-panel .ctx{font-size:var(--fs-label);color:var(--tx3)}
#crew-panel ol{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:6px}
#crew-panel li{border-top:1px solid var(--line);padding-top:6px;font-size:var(--fs-label);color:var(--tx)}
#crew-panel li .m{color:var(--tx3);font-family:var(--mono)}
#crew-panel .err{color:var(--alarm);font-size:var(--fs-label)}
#crew-panel .row{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
#crew-panel a{color:var(--accent)}
body.crew-observer #cmd-send,body.crew-observer #cmd-send-crit,body.crew-observer [data-quick],
body.crew-observer [data-quick-crit],body.crew-observer #gonogo-start,body.crew-observer [id^="proc-btn-"],
body.crew-observer #proc-ov-send,body.crew-observer #s11-add,body.crew-readonly #cmd-send,
body.crew-readonly #cmd-send-crit,body.crew-readonly [data-quick],body.crew-readonly [data-quick-crit],
body.crew-readonly [id^="proc-btn-"],body.crew-readonly #s11-add{display:none!important}
`;
const style = document.createElement("style");
style.textContent = CSS;
document.head.appendChild(style);

async function api(path, body) {
  const r = await fetch(path, body === undefined ? { cache: "no-store" } : {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  let j = null;
  try { j = await r.json(); } catch (e) { /* */ }
  if (!r.ok) { const e = new Error((j && (j.message || j.error)) || `HTTP ${r.status}`); e.code = j && j.code; throw e; }
  return j;
}

const posLabel = (id) => {
  const p = C.positions[id] || {};
  return p.label ? tdb(`pos:${id}:label`, p.label) : (id || "");
};
/* the spacecraft phase (eps.spacecraft_phase, 0x0129) as the server names it */
const phaseWord = (p) => ({ "pre-separation": tText("pre-separation"), "separation timer": tText("separation timer"),
  "initial power": tText("initial power"), bootloader: tText("bootloader"), LEOP: tText("LEOP"),
  commissioning: tText("commissioning"), nominal: tText("nominal") }[p] || p);
/* French puts a (non-breaking) space before a colon */
const colon = () => (getLang() === "fr" ? "\u00a0: " : ": ");
const me = () => (C.data && C.data.me) || null;
function seatAt(pos) { return ((me() || {}).seats || []).find((s) => s.position === pos) || null; }
function rosterRow(pos) { return ((C.data || {}).roster || []).find((r) => r.position === pos) || null; }

/* ── the bar ─────────────────────────────────────────────────────────── */
function ensureDom() {
  if (!$("crew-bar")) {
    const hdr = $("top-bar") || document.body;
    const d = document.createElement("div");
    d.id = "crew-bar"; d.hidden = true;
    hdr.appendChild(d);
  }
  const bar = $("crew-bar");
  bar.setAttribute("role", "region");
  bar.setAttribute("aria-label", tText("Where am I"));
  if (!$("crew-pause")) {
    const p = document.createElement("div");
    p.id = "crew-pause"; p.className = "ds-banner stale"; p.hidden = true; p.setAttribute("role", "status");
    bar.insertAdjacentElement("afterend", p);
  }
  if (!$("crew-panel")) {
    const p = document.createElement("section");
    p.id = "crew-panel"; p.hidden = true; p.setAttribute("aria-labelledby", "crew-panel-h");
    document.body.appendChild(p);
  }
}

function render() {
  ensureDom();
  const bar = $("crew-bar");
  const d = C.data;
  const m = me();
  if (!d || !d.active || !m || m.mode !== "registry") { bar.hidden = true; document.body.classList.remove("crew-observer", "crew-readonly"); return; }
  const lang = getLang();
  const pos = C.position;
  const seat = seatAt(pos);
  const role = m.access === "instructor" ? "instructor" : seat ? seat.role : (m.access === "viewer" ? "viewer" : null);
  document.body.classList.toggle("crew-observer", role === "observer");
  document.body.classList.toggle("crew-readonly", role === "viewer");
  const parts = [];
  if (m.team) parts.push(teamChip(m.team, { prefix: tText("Team") }));
  else if (m.access === "instructor") parts.push(`<span class="role-chip">${esc(tText("Instructor"))}</span>`);
  if (pos) parts.push(`<span>${esc(tText("Position"))}${colon()} <b>${esc(posLabel(pos))}</b></span>`);
  if (role && role !== "instructor") {
    const of = role === "observer" && seat ? ` ${tText("of team {{team}}", { team: teamName(seat.team) })}` : "";
    parts.push(`<span class="role-chip ${role}">${esc(roleWord(role) + of)}</span>`);
  }
  // the command key and the people preparing commands at this position
  const row = rosterRow(pos);
  if (row && (role === "operator" || role === "observer" || role === "instructor")) {
    const mine = (m.seats || []).some((s) => s.position === pos && s.role === "operator");
    const holderIsMe = row.key && (d.my_name && row.key === d.my_name);
    if (row.policy === "any") parts.push(`<span>${esc(tText("Every operator may send here"))}</span>`);
    else parts.push(`<span>${esc(tText("Command key"))}${colon()} <b>${esc(row.key ? (holderIsMe ? tText("you") : row.key) : tText("free"))}</b></span>`);
    if (mine && row.policy !== "any" && !holderIsMe) {
      parts.push(row.key
        ? `<button type="button" class="ds-btn" data-crew="ask">${esc(tText("Ask for the key"))}</button>`
        : `<button type="button" class="ds-btn primary" data-crew="take">${esc(tText("Take the command key"))}</button>`);
    }
  }
  const prep = (C.presence[pos] || []).filter((x) => x.name !== d.my_name);
  for (const x of prep) {
    parts.push(`<span class="prep${x.armed ? " armed" : ""}" role="status">${esc(x.armed
      ? tText("{{name}} armed {{cmd}}", { name: x.name, cmd: x.command || tText("a command") })
      : tText("{{name}} is preparing {{cmd}}", { name: x.name, cmd: x.command || tText("a command") }))}</span>`);
  }
  parts.push('<span class="grow"></span>');
  const slot = m.slot;
  if (slot) {
    parts.push(`<span>${esc(slotTitle(slot, lang))} · ${esc(slot.start || "")}–${esc(slot.end || "")}${m.overrun ? " · " + esc(tText("running past its end")) : ""}</span>`);
  } else if (m.next) {
    parts.push(`<span>${esc(tText("Next session"))}${colon()} ${esc(slotTitle(m.next, lang))}, ${esc(m.next.date || "")} ${esc(m.next.start || "")}</span>`);
  }
  if (d.phase) parts.push(`<span>${esc(tText("Phase"))}${colon()} <b>${esc(phaseWord(d.phase))}</b></span>`);
  // the role's own tools
  if (role === "observer") {
    parts.push(`<button type="button" class="ds-btn primary" data-crew="panel" aria-expanded="${C.panel}" aria-controls="crew-panel">${esc(tText("Comment"))} (${(C.comments || []).filter((c) => c.mine).length})</button>`);
  } else if (role === "operator" || (m.seats || []).some((s) => s.role === "operator")) {
    parts.push(`<a class="ds-btn ghost" target="_blank" rel="noopener" href="/api/seats/export/console?lang=${lang}">${esc(tText("My console log"))}</a>`);
    if ((C.released || []).length) parts.push(`<button type="button" class="ds-btn" data-crew="panel" aria-expanded="${C.panel}" aria-controls="crew-panel">${esc(tText("Observer comments"))} (${C.released.length})</button>`);
  }
  bar.innerHTML = parts.join("");
  bar.hidden = false;
  const paused = (d.plan || {}).paused;
  const pb = $("crew-pause");
  pb.hidden = !paused;
  if (paused) pb.textContent = tText("Paused for the break. Commands are refused until the instructor resumes the session; nothing has shut down.");
  renderPanel(role);
}

/* ── the observer's panel (and released comments for operators) ────────── */
function renderPanel(role) {
  const p = $("crew-panel");
  if (!C.panel) { p.hidden = true; return; }
  const lang = getLang();
  const pos = C.position;
  if (role !== "observer") {
    p.innerHTML = `<div class="hd"><h2 id="crew-panel-h">${esc(tText("Observer comments"))}</h2><span class="grow"></span>
      <button type="button" class="ds-btn ghost" data-crew="close">${esc(tText("Close"))}</button></div>
      <p class="ctx">${esc(tText("The instructor released these comments to your team after the session."))}</p>
      <ol>${C.released.map(liComment).join("")}</ol>`;
    p.hidden = false;
    return;
  }
  const seat = seatAt(pos);
  const mine = (C.comments || []).filter((c) => c.mine);
  const prev = {
    tag: (p.querySelector('input[name="crew-tag"]:checked') || {}).value || "",
    happened: ($("crew-happened") || {}).value || "", did: ($("crew-did") || {}).value || "",
    effect: ($("crew-effect") || {}).value || "",
  };
  const focusId = document.activeElement && p.contains(document.activeElement) ? document.activeElement.id : null;
  p.innerHTML = `<div class="hd"><h2 id="crew-panel-h">${esc(tText("Comment on {{position}}", { position: posLabel(pos) }))}</h2>
      <span class="grow"></span><button type="button" class="ds-btn ghost" data-crew="close">${esc(tText("Close"))}</button></div>
    <p class="ctx">${seat ? teamChip(seat.team) + " " : ""}${esc(tText("Only you and the instructor see your comments during the session. The time, the card and the step in progress are recorded when you save."))}</p>
    <form id="crew-form" novalidate>
      <fieldset><legend>${esc(tText("Tag"))}</legend><div class="tags">
        ${TAGS.map((k) => `<label><input type="radio" name="crew-tag" value="${k}"${prev.tag === k ? " checked" : ""} required>
          <span class="tag-chip">${k}</span><span>${esc(tagLabel(k))}</span></label>`).join("")}</div></fieldset>
      <div class="fld"><label for="crew-happened">${esc(tText("What happened (what the telemetry or the team showed)"))}</label>
        <textarea id="crew-happened" maxlength="1000" required aria-required="true">${esc(prev.happened)}</textarea></div>
      <div class="fld"><label for="crew-did">${esc(tText("What the operator did or said"))}</label>
        <textarea id="crew-did" maxlength="1000">${esc(prev.did)}</textarea></div>
      <div class="fld"><label for="crew-effect">${esc(tText("Effect"))}</label>
        <textarea id="crew-effect" maxlength="1000">${esc(prev.effect)}</textarea></div>
      <div class="row"><button type="submit" class="ds-btn primary">${esc(tText("Save comment"))}</button>
        <span class="err" id="crew-err" role="alert">${esc(C.err)}</span></div>
    </form>
    <h2>${esc(tText("My comments ({{n}})", { n: mine.length }))}</h2>
    <div class="row">
      <a target="_blank" rel="noopener" href="/api/seats/export/observation?lang=${lang}">${esc(tText("Observation log, print or PDF"))}</a>
      <a href="/api/seats/export/observation?format=json">JSON</a>
      <a href="/api/seats/export/observation?format=csv">CSV</a></div>
    <ol>${mine.slice().reverse().map(liComment).join("") || `<li>${esc(tText("No comments yet."))}</li>`}</ol>`;
  p.hidden = false;
  if (focusId && $(focusId)) $(focusId).focus();
  $("crew-form").addEventListener("submit", onSubmit);
}

function liComment(c) {
  const card = c.card && c.card.procedure ? `${c.card.procedure}${c.card.step >= 0 ? ", " + tText("step") + " " + (c.card.step + 1) : ""}` : "";
  return `<li><div class="row"><span class="tag-chip" title="${esc(tagLabel(c.tag))}">${esc(c.tag)}</span>
    <span class="m">${esc(localTime(c.wall))} · ${esc(simTime(c.sim))}</span>${card ? `<span class="m">${esc(card)}</span>` : ""}
    ${c.mine ? `<span class="grow"></span><button type="button" class="ds-btn ghost" data-crew-del="${esc(c.id)}" aria-label="${esc(tText("Delete this comment"))}">${esc(tText("Delete"))}</button>` : `<span class="m">${esc(c.name || "")}</span>`}</div>
    <div>${esc(c.happened)}</div>${c.did ? `<div>${esc(tText("Operator"))}${colon()}${esc(c.did)}</div>` : ""}${c.effect ? `<div>${esc(tText("Effect"))}${colon()}${esc(c.effect)}</div>` : ""}</li>`;
}

async function onSubmit(ev) {
  ev.preventDefault();
  const tag = (document.querySelector('input[name="crew-tag"]:checked') || {}).value;
  const happened = $("crew-happened").value.trim();
  if (!tag) { C.err = tText("Choose one of the five tags"); renderPanel("observer"); document.querySelector('input[name="crew-tag"]').focus(); return; }
  if (!happened) { C.err = tText("Write what happened"); renderPanel("observer"); $("crew-happened").focus(); return; }
  try {
    await api("/api/seats/comments", { position: C.position, tag, happened,
      did: $("crew-did").value, effect: $("crew-effect").value });
    C.err = "";
    $("crew-form").reset();
    await loadComments();
    announce(tText("Comment saved"));
    $("crew-happened") && $("crew-happened").focus();
  } catch (e) { C.err = e.message; renderPanel("observer"); }
}

function announce(msg) {
  const el = $("alert-live");
  if (el) { el.textContent = ""; setTimeout(() => { el.textContent = msg; }, 30); }
}

/* ── data ────────────────────────────────────────────────────────────── */
async function load() {
  try {
    const d = await api("/api/seats/crew");
    const seats = window.__c2oSeats;
    d.my_name = seats && seats.me ? seats.me.name : null;
    C.data = d;
    C.presence = Object.assign({}, d.presence || {});
    if (!C.position && d.me && d.me.seats && d.me.seats[0]) C.position = d.me.seats[0].position;
  } catch (e) { C.data = null; }
  render();
}
async function loadComments() {
  const m = me();
  if (!m || m.mode !== "registry") return;
  try {
    const j = await api("/api/seats/comments");
    C.comments = j.comments || [];
    C.released = C.comments.filter((c) => !c.mine);
  } catch (e) { /* */ }
  render();
}

document.addEventListener("click", async (ev) => {
  const b = ev.target.closest("[data-crew],[data-crew-del]");
  if (!b) return;
  const act = b.dataset.crew;
  try {
    if (act === "panel") { C.panel = !C.panel; render(); if (C.panel) { const f = $("crew-happened") || $("crew-panel").querySelector("button"); f && f.focus(); } }
    else if (act === "close") { C.panel = false; render(); const pb = document.querySelector('[data-crew="panel"]'); pb && pb.focus(); }
    else if (act === "take") { await api("/api/seats/claim", { position: C.position }); document.dispatchEvent(new CustomEvent("c2o:seats-refresh")); await load(); announce(tText("You have the command key")); }
    else if (act === "ask") { await api("/api/seats/request", { position: C.position }); announce(tText("Request sent to the key holder")); }
    else if (b.dataset.crewDel) { await api("/api/seats/comments/delete", { id: b.dataset.crewDel }); await loadComments(); }
  } catch (e) { announce(e.message); }
});

/* presence while a command is being built at a shared position */
let prepTimer = null;
let lastPrep = 0;
function sendPreparing(armed) {
  const m = me();
  const seat = seatAt(C.position);
  if (!m || !seat || seat.role !== "operator") return;
  const now = Date.now();
  if (!armed && now - lastPrep < 4000) return;
  lastPrep = now;
  const name = ($("cmd-name") && $("cmd-name").value) || "";
  api("/api/seats/preparing", { position: C.position, command: name, armed: !!armed, on: true }).catch(() => {});
  clearTimeout(prepTimer);
  prepTimer = setTimeout(() => api("/api/seats/preparing", { position: C.position, on: false }).catch(() => {}), 40000);
}
document.addEventListener("change", (ev) => { if (ev.target && ev.target.closest && ev.target.closest("#cmd-catalog,#cmd-fields,#cmd-data,#cmd-service,#cmd-subtype")) sendPreparing(false); });
document.addEventListener("input", (ev) => { if (ev.target && ev.target.closest && ev.target.closest("#cmd-fields,#cmd-data")) sendPreparing(false); });
document.addEventListener("click", (ev) => { if (ev.target && ev.target.closest && ev.target.closest("#cmd-send-crit,[data-quick-crit]")) sendPreparing(true); }, true);

document.addEventListener("c2o:crew-ws", (ev) => {
  const m = ev.detail || {};
  if (m.type === "crew_presence") { C.presence[m.position] = m.items || []; render(); }
  else if (m.type === "crew_pause") { if (C.data) { C.data.plan = Object.assign({}, C.data.plan, { paused: m.paused }); } render(); }
});
document.addEventListener("c2o:position", (ev) => { C.position = ev.detail; render(); });
document.addEventListener("c2o:seats", () => { if (C.data) { C.data.my_name = (window.__c2oSeats && window.__c2oSeats.me || {}).name; render(); } });

(async () => {
  await I18n.ready;
  try { C.positions = (await api("/api/positions")).positions || {}; } catch (e) { /* */ }
  await load();
  await loadComments();
  onLangChange(() => render());
  setInterval(load, 10000);
  setInterval(loadComments, 15000);
})();
