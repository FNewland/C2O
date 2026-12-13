/* The welcome page's class card (sim/tools/c2o_registry/views.py, /class/panel.js). Fills
 * <section id="pt-class"> on https://app.<domain>/ for a signed-in class member or a member of a
 * teaching team: the session in force or the next one, and links to /class and /teach. Stays
 * hidden for anyone else. Follows the page's language switch (html lang) without a reload. */
const host = document.getElementById("pt-class");
const TZ = "America/Toronto";
let FR = {};
let data = null;
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const lang = () => ((document.documentElement.lang || "en").toLowerCase().startsWith("fr") ? "fr" : "en");
const T = (k, v = {}) => String((lang() === "fr" ? FR[k] : null) ?? k).replace(/\{\{(\w+)\}\}/g, (m, n) => (v[n] ?? m));
const loc = () => (lang() === "fr" ? "fr-CA" : "en-CA");
const when = (iso) => new Intl.DateTimeFormat(loc(), { timeZone: TZ, weekday: "long", day: "numeric", month: "long", hour: "2-digit", minute: "2-digit", hour12: false }).format(new Date(iso));
const time = (iso) => new Intl.DateTimeFormat(loc(), { timeZone: TZ, hour: "2-digit", minute: "2-digit", hour12: false }).format(new Date(iso));
const title = (s) => (s && s.title && (s.title[lang()] || s.title.en)) || "";

function paint() {
  if (!host || !data) return;
  const { me, now } = data;
  const mine = (me.classes || []).filter((c) => c.role === "student");
  const teaches = me.instructor || (me.teaching || []).length > 0;
  if (!mine.length && !teaches) { host.hidden = true; return; }
  const q = lang() === "fr" ? "?lang=fr" : "";
  const c = mine[0];
  let line;
  if (now && now.slot) line = esc(T("Now: {{s}}, until {{t}}", { s: title(now.slot), t: time(now.slot.ends_at) }));
  else if (now && now.next) line = esc(T("Your next session: {{w}}, {{t}}", { w: when(now.next.starts_at), t: title(now.next) }));
  else line = esc(T("No session planned."));
  const team = c && c.team ? ` · ${esc(T(c.team === "garnet" ? "Garnet" : "Grey"))}` : "";
  host.innerHTML = `<h2 class="pt-sec-h" id="h-class">${esc(T(c ? "Your class" : "Your teaching"))}</h2>
    <p class="pt-sec-sub">${c ? esc(c.title[lang()] || c.title.en) + team : ""}</p>
    <p>${line}</p>
    <p class="pt-class-links">${c ? `<a href="/class${q}">${esc(T("Open my class page"))}</a>` : ""}${c && teaches ? " · " : ""}${teaches ? `<a href="/teach${q}">${esc(T("Open the instructor view"))}</a>` : ""}</p>`;
  host.hidden = false;
}

async function load() {
  if (!host) return;
  try {
    const [me, now, fr] = await Promise.all(["/api/registry/me", "/api/registry/now", "/class/panel-strings"].map(
      (u) => fetch(u, { credentials: "same-origin", cache: "no-store" }).then((r) => (r.ok ? r.json() : null))));
    if (!me) return;
    FR = (fr && fr.fr) || {};
    data = { me, now };
    paint();
  } catch (e) { /* the card is a convenience: the page works without it */ }
}
window.addEventListener("smo:langchange", () => setTimeout(paint, 0));
window.addEventListener("smo:i18nready", paint);
load();
