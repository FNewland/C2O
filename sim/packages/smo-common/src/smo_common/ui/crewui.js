/* ============================================================================
 * C2O DESIGN SYSTEM — crewui.js  (served at /static/shared/crewui.js)
 * ============================================================================
 * Small pieces shared by the MCS crew bar and the instructor's class panel
 * (WP5, winter 2027): team chips (name + shape, never colour alone), role
 * words, the five comment tags of the course pack, times.
 * ============================================================================ */
import { tText } from "/static/shared/i18n.js";
import { esc } from "/static/shared/components.js";

export const TEAMS = ["garnet", "grey"];
export const TAGS = ["P", "C", "D", "T", "A"];

export function ensureCrewCss() {
  if (document.querySelector('link[data-crew-css]')) return;
  const l = document.createElement("link");
  l.rel = "stylesheet"; l.href = "/static/shared/crew.css"; l.dataset.crewCss = "1";
  document.head.appendChild(l);
}

export function teamName(t) {
  return t === "garnet" ? tText("Garnet") : t === "grey" ? tText("Grey") : "";
}

const SHAPE = {
  garnet: '<svg viewBox="0 0 10 10" aria-hidden="true"><path d="M5 0 10 5 5 10 0 5z"/></svg>',
  grey: '<svg viewBox="0 0 10 10" aria-hidden="true"><rect x="1" y="1" width="8" height="8"/></svg>',
};

/** "◆ Garnet" chip; `prefix` (optional) is read before the name ("Team Garnet"). */
export function teamChip(t, { prefix = "" } = {}) {
  if (!TEAMS.includes(t)) return "";
  const name = teamName(t);
  return `<span class="team-chip ${t}">${SHAPE[t]}<span>${esc(prefix ? `${prefix} ${name}` : name)}</span></span>`;
}

export function roleWord(r) {
  return { operator: tText("Operator"), observer: tText("Observer"), viewer: tText("Watching, read-only"),
    instructor: tText("Instructor") }[r] || r || "";
}

export function tagLabel(k) {
  return { P: tText("Procedure followed or departed from"), C: tText("Communication on the loop"),
    D: tText("A decision"), T: tText("Teamwork across positions"),
    A: tText("An anomaly noticed, missed or handled") }[k] || k;
}

export function localTime(iso) {
  if (!iso) return "";
  try { return new Date(iso).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit", hour12: false }); }
  catch (e) { return ""; }
}

export function simTime(ts) {
  if (ts == null) return "";
  try { return new Date(Number(ts) * 1000).toISOString().slice(11, 19) + " UTC"; } catch (e) { return ""; }
}

export function slotTitle(slot, lang) {
  if (!slot) return "";
  const t = slot.title;
  return (t && typeof t === "object" ? (t[lang] || t.en) : t) || slot.id || "";
}
