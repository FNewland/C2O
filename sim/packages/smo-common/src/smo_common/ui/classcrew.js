/* ============================================================================
 * C2O DESIGN SYSTEM — classcrew.js  (served at /static/shared/classcrew.js)
 * ============================================================================
 * The instructor's class panel for operations sessions (WP5, winter 2027),
 * mounted in the instructor console's Crew view and on the MCS seat page:
 *
 *   - the slot in force, the registry's "session running" mark, pause for the
 *     break (and resume);
 *   - which team is on console, for all positions at once or one by one
 *     (week 9: a mixed crew), and the command rule per position (one command
 *     key, or every operator sends);
 *   - who sits where: per position, Garnet and Grey operators and observers,
 *     connected or not, and who holds the command key;
 *   - the slot's breakpoints, to reload during the session;
 *   - observers' comments as they arrive, and their release to the observed
 *     team after the session.
 *
 * Every action goes to /api/seats/crew* (the MCS on the ground; from the
 * instructor console through the GSG) and is checked there.
 *
 *   mountClassCrew(host, { base, positions, onToast, onPause(on), onLoadBreakpoint(name) })
 * ============================================================================ */
import { tText, tdb, getLang, onLangChange } from "/static/shared/i18n.js";
import { esc } from "/static/shared/components.js";
import { ensureCrewCss, teamChip, teamName, roleWord, TEAMS, tagLabel, localTime, simTime, slotTitle } from "/static/shared/crewui.js";

const CSS = `
.cc{display:flex;flex-direction:column;gap:var(--sp-3);font-size:var(--fs-body)}
.cc h3{font-size:var(--fs-body);font-weight:600;color:var(--val);margin:0}
.cc .cc-bar{display:flex;flex-wrap:wrap;gap:var(--sp-2);align-items:center}
.cc .cc-bar .cc-grow{flex:1}
.cc .cc-muted{color:var(--tx3);font-size:var(--fs-label)}
.cc .ds-btn{min-height:26px;padding:0 10px;font-size:var(--fs-label)}
.cc .ds-btn[aria-pressed="true"]{background:var(--accent-wash);border-color:var(--accent);color:var(--val)}
.cc table{width:100%;border-collapse:collapse;font-size:var(--fs-label)}
.cc th{font-weight:600;color:var(--tx2);text-align:left;padding:4px 6px;border-bottom:1px solid var(--line-2);white-space:nowrap}
.cc td{padding:4px 6px;border-bottom:1px solid var(--line);vertical-align:top}
.cc td ul{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:2px}
.cc select{font:inherit;font-size:var(--fs-label);background:var(--s2);color:var(--tx);border:1px solid var(--line-2);border-radius:var(--radius-sm);padding:2px 4px;min-height:24px}
.cc .cc-key{font-weight:600;color:var(--val)}
.cc .cc-feed{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:6px;max-height:420px;overflow:auto}
.cc .cc-feed li{border:1px solid var(--line);border-radius:var(--radius);padding:6px 8px;background:var(--s1)}
.cc .cc-feed .cc-m{color:var(--tx3);font-family:var(--mono);font-size:var(--fs-label)}
.cc .cc-feed .cc-h{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.cc .cc-paused{border:1px solid var(--warn);background:var(--warn-wash);border-radius:var(--radius);padding:6px 8px}
`;

const colon = () => (getLang() === "fr" ? "\u00a0: " : ": ");

export function mountClassCrew(host, opts = {}) {
  ensureCrewCss();
  if (!document.querySelector("style[data-classcrew]")) {
    const st = document.createElement("style"); st.dataset.classcrew = "1"; st.textContent = CSS; document.head.appendChild(st);
  }
  const base = opts.base || "/api/seats";
  const toast = opts.onToast || (() => {});
  const S = { crew: null, comments: [], seen: new Set(), filter: "", err: "" };
  const posLabel = (id) => {
    const p = (opts.positions || {})[id] || {};
    return p.label ? tdb(`pos:${id}:label`, p.label) : id;
  };

  async function api(path, body) {
    const r = await fetch(base + path, body === undefined ? { cache: "no-store" } : {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    let j = null;
    try { j = await r.json(); } catch (e) { /* */ }
    if (!r.ok) throw new Error((j && (j.message || j.error)) || `HTTP ${r.status}`);
    return j;
  }

  function personLi(p) {
    const conn = p.connected ? tText("connected") : tText("not connected");
    return `<li><span class="conn-dot${p.connected ? " on" : ""}" aria-hidden="true"></span>${esc(p.name)}
      <span class="cc-muted">(${esc(roleWord(p.role))}; ${esc(conn)})</span>${p.key ? ` <span class="cc-key">${esc(tText("command key"))}</span>` : ""}</li>`;
  }

  function render() {
    const d = S.crew;
    const lang = getLang();
    if (!d) { host.innerHTML = `<p class="cc-muted">${esc(S.err || tText("Loading…"))}</p>`; return; }
    if (!d.active) {
      host.innerHTML = `<p class="cc-muted">${esc(tText("No class registry on this mission control: the seat board below works as before (anyone claims a free desk)."))}</p>`;
      return;
    }
    const m = d.me || {};
    const slot = d.slot || m.slot;
    const paused = (d.plan || {}).paused;
    const cons = (d.plan || {}).console || {};
    const allSame = (t) => Object.values(cons).length && Object.values(cons).every((v) => v.length === t.length && t.every((x) => v.includes(x)));
    const preset = (key, teams, label) => `<button type="button" class="ds-btn" data-cc-preset="${key}" aria-pressed="${teams ? allSame(teams) : "false"}">${esc(label)}</button>`;
    const slotLine = slot
      ? `<b>${esc(slotTitle(slot, lang))}</b> · ${esc(slot.date || "")} ${esc(slot.start || "")}–${esc(slot.end || "")}${m.overrun ? " · " + esc(tText("running past its end")) : ""}`
      : esc(tText("No simulator slot in force: students outside a slot only watch (or are kept out, per the setting)."));
    const bps = slot && slot.sim ? [slot.sim.start && slot.sim.start.name, ...(slot.sim.also || [])].filter(Boolean) : [];
    const rows = (d.roster || []).map((r) => {
      const sel = r.console.length === 2 ? "both" : r.console[0];
      return `<tr><th scope="row">${esc(posLabel(r.position))}</th>
        <td><label class="ds-sr" for="cc-con-${r.position}">${esc(tText("Teams on console at {{position}}", { position: posLabel(r.position) }))}</label>
          <select id="cc-con-${r.position}" data-cc-console="${esc(r.position)}">
          <option value="garnet"${sel === "garnet" ? " selected" : ""}>${esc(teamName("garnet"))}</option>
          <option value="grey"${sel === "grey" ? " selected" : ""}>${esc(teamName("grey"))}</option>
          <option value="both"${sel === "both" ? " selected" : ""}>${esc(tText("Both teams"))}</option></select></td>
        <td><label class="ds-sr" for="cc-pol-${r.position}">${esc(tText("Who may send at {{position}}", { position: posLabel(r.position) }))}</label>
          <select id="cc-pol-${r.position}" data-cc-policy="${esc(r.position)}">
          <option value="one"${r.policy === "one" ? " selected" : ""}>${esc(tText("One command key"))}</option>
          <option value="any"${r.policy === "any" ? " selected" : ""}>${esc(tText("Every operator"))}</option></select>
          ${r.key ? `<div class="cc-muted">${esc(tText("Key"))}${colon()} ${esc(r.key)}</div>` : ""}</td>
        ${TEAMS.map((t) => `<td>${r.console.includes(t) ? "" : `<div class="cc-muted">${esc(tText("observing"))}</div>`}<ul>${(r.teams[t] || []).map(personLi).join("") || `<li class="cc-muted">${esc(tText("nobody"))}</li>`}</ul></td>`).join("")}
      </tr>`;
    }).join("");
    const rel = (d.session || {}).released || {};
    const shown = S.comments.filter((c) => !S.filter || c.observed_team === S.filter).slice().reverse();
    host.innerHTML = `<div class="cc">
      <div class="cc-bar"><h3>${esc(tText("Class session"))}</h3><span>${slotLine}</span><span class="cc-grow"></span>
        <span class="cc-muted">${esc(m.session_running ? tText("Marked running on the admin page") : tText("Not marked running on the admin page"))}</span>
        <button type="button" class="ds-btn${paused ? " primary" : ""}" data-cc="pause" aria-pressed="${!!paused}">${esc(paused ? tText("Resume after the break") : tText("Pause for the break"))}</button></div>
      ${paused ? `<div class="cc-paused" role="status">${esc(tText("Paused since {{t}}: students cannot send commands; nobody loses their desk; nothing shuts down.", { t: localTime(paused.at) }))}</div>` : ""}
      <div class="cc-bar"><span>${esc(tText("On console"))}${colon()}</span>
        ${preset("garnet", ["garnet"], tText("Garnet on console"))}${preset("grey", ["grey"], tText("Grey on console"))}
        ${preset("both", ["garnet", "grey"], tText("Both teams"))}
        <button type="button" class="ds-btn ghost" data-cc-preset="slot">${esc(tText("As the timetable says"))}</button></div>
      ${bps.length ? `<div class="cc-bar"><span>${esc(tText("Breakpoints of this slot"))}${colon()}</span>
        ${bps.map((b) => `<button type="button" class="ds-btn" data-cc-bp="${esc(b)}">${esc(tText("Load {{name}}", { name: b }))}</button>`).join("")}</div>` : ""}
      <table><caption class="ds-sr">${esc(tText("Who sits where"))}</caption><thead><tr><th scope="col">${esc(tText("Position"))}</th>
        <th scope="col">${esc(tText("On console"))}</th><th scope="col">${esc(tText("Commanding"))}</th>
        <th scope="col">${teamChip("garnet")}</th><th scope="col">${teamChip("grey")}</th></tr></thead><tbody>${rows}</tbody></table>
      <div class="cc-bar"><h3>${esc(tText("Observer comments ({{n}})", { n: S.comments.length }))}</h3><span class="cc-grow"></span>
        <label for="cc-filter" class="cc-muted">${esc(tText("About team"))}</label>
        <select id="cc-filter" data-cc-filter><option value="">${esc(tText("Both teams"))}</option>
          ${TEAMS.map((t) => `<option value="${t}"${S.filter === t ? " selected" : ""}>${esc(teamName(t))}</option>`).join("")}</select>
        ${TEAMS.map((t) => `<button type="button" class="ds-btn" data-cc-release="${t}" aria-pressed="${!!rel[t]}">${esc(rel[t]
          ? tText("Released to {{team}}: take back", { team: teamName(t) })
          : tText("Release to {{team}}", { team: teamName(t) }))}</button>`).join("")}</div>
      <p class="cc-muted">${esc(tText("Operators do not see these comments until you release them to their team."))}</p>
      <ol class="cc-feed" aria-live="polite" aria-relevant="additions">${shown.map((c) => `<li><div class="cc-h">
          <span class="tag-chip" title="${esc(tagLabel(c.tag))}">${esc(c.tag)}</span>
          <span class="cc-m">${esc(localTime(c.wall))} · ${esc(simTime(c.sim))}</span>
          <b>${esc(c.name || "")}</b><span class="cc-muted">${esc(tText("on"))}</span>${teamChip(c.observed_team)}<span>${esc(posLabel(c.position))}</span>
          ${c.card && c.card.procedure ? `<span class="cc-m">${esc(c.card.procedure)}${c.card.step >= 0 ? ", " + esc(tText("step")) + " " + (c.card.step + 1) : ""}</span>` : ""}</div>
        <div>${esc(c.happened)}</div>${c.did ? `<div class="cc-muted">${esc(tText("Operator"))}${colon()}${esc(c.did)}</div>` : ""}${c.effect ? `<div class="cc-muted">${esc(tText("Effect"))}${colon()}${esc(c.effect)}</div>` : ""}</li>`).join("")
        || `<li class="cc-muted">${esc(tText("No comments yet."))}</li>`}</ol>
      <p class="cc-muted">${esc(tText("Comments and console records of this session are kept until {{d}}.", { d: ((d.session || {}).delete_after || "").slice(0, 10) }))}</p>
    </div>`;
  }

  async function refresh() {
    try { S.crew = await api("/crew"); S.err = ""; } catch (e) { S.err = e.message; }
    try {
      const j = await api("/comments");
      const fresh = (j.comments || []).filter((c) => !S.seen.has(c.id));
      fresh.forEach((c) => S.seen.add(c.id));
      S.comments = j.comments || [];
    } catch (e) { /* not an instructor, or no seats */ }
    const f = document.activeElement && host.contains(document.activeElement) ? document.activeElement.id || document.activeElement.dataset.cc : null;
    render();
    if (f) { const el = document.getElementById(f) || host.querySelector(`[data-cc="${f}"]`); if (el) el.focus(); }
  }

  host.addEventListener("change", async (ev) => {
    const t = ev.target;
    try {
      if (t.dataset.ccConsole) {
        const v = t.value;
        await api("/crew/console", { position: t.dataset.ccConsole, teams: v === "both" ? TEAMS : [v] });
      } else if (t.dataset.ccPolicy) {
        await api("/crew/policy", { position: t.dataset.ccPolicy, policy: t.value });
      } else if (t.hasAttribute("data-cc-filter")) { S.filter = t.value; render(); return; }
      else return;
      await refresh();
    } catch (e) { toast(e.message, "error"); }
  });
  host.addEventListener("click", async (ev) => {
    const b = ev.target.closest("button");
    if (!b) return;
    try {
      if (b.dataset.cc === "pause") {
        const on = !(S.crew && S.crew.plan && S.crew.plan.paused);
        await api("/crew/pause", { on });
        if (opts.onPause) await opts.onPause(on);
        toast(on ? tText("Paused for the break") : tText("Session resumed"));
      } else if (b.dataset.ccPreset) {
        await api("/crew/console", { preset: b.dataset.ccPreset });
      } else if (b.dataset.ccRelease) {
        const t = b.dataset.ccRelease;
        const on = !((S.crew.session || {}).released || {})[t];
        await api("/comments/release", { team: t, on });
        toast(on ? tText("Released to {{team}}", { team: teamName(t) }) : tText("Taken back from {{team}}", { team: teamName(t) }));
      } else if (b.dataset.ccBp) {
        if (!opts.onLoadBreakpoint) { toast(tText("Load breakpoints from the instructor console"), "error"); return; }
        if (b.dataset.armed !== "1") {
          b.dataset.armed = "1"; b.textContent = tText("Press again to load {{name}}", { name: b.dataset.ccBp });
          setTimeout(() => { if (b.isConnected) { b.dataset.armed = ""; b.textContent = tText("Load {{name}}", { name: b.dataset.ccBp }); } }, 6000);
          return;
        }
        await opts.onLoadBreakpoint(b.dataset.ccBp);
        await api("/crew/mark", { kind: "breakpoint", name: b.dataset.ccBp });
      } else return;
      await refresh();
    } catch (e) { toast(e.message, "error"); }
  });

  onLangChange(() => render());
  render();
  refresh();
  const timer = setInterval(refresh, 5000);
  return { refresh, stop: () => clearInterval(timer) };
}
