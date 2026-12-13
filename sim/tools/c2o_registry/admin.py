"""The admin pages at ``https://app.<domain>/admin`` (instructors only).

Seven sections, one address each: today (the landing page: today's slots, what runs, what needs
attention, links to each tool's instructor screens), classes and class lists (with the teaching
team and the course week), accounts and 2-step verification, design roles and operations teams,
missions and simulator access, the timetable (the scheduling interface), and the platform (what
runs, overrides, extend, costs). The teaching team's own page is ``/teach`` (views.py). The server renders the frame and the navigation in the
language of ``?lang=``; the section content is drawn by ``admin.js`` from the registry API with
the same strings. WCAG 2.2 AA: every control is labelled and keyboard operable; drag and drop
has a select-then-add alternative; status messages go to a live region; nothing relies on
colour alone.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

from aiohttp import web

from . import admin_strings
from .api import REG_KEY, ApiError

SECTIONS = (("today", "Today"), ("classes", "Classes"), ("accounts", "Accounts"), ("roles", "Roles"),
            ("missions", "Missions and simulator"), ("timetable", "Timetable"), ("platform", "Platform"))
JS_FILE = Path(__file__).with_name("admin.js")

PAGE_CSS = """
.ad-main{ max-width:1320px; margin:0 auto; padding:var(--sp-4) var(--sp-5) var(--sp-6); }
.ad-nav{ border-bottom:1px solid var(--line); background:var(--s1); }
.ad-nav ul{ list-style:none; display:flex; flex-wrap:wrap; gap:0 var(--sp-1); max-width:1320px; margin:0 auto;
  padding:0 var(--sp-5); }
.ad-nav a{ display:inline-flex; align-items:center; min-height:44px; padding:0 var(--sp-3); color:var(--tx2);
  text-decoration:none; border-bottom:2px solid transparent; }
.ad-nav a:hover{ color:var(--tx); }
.ad-nav a[aria-current="page"]{ color:var(--val); border-bottom-color:var(--accent); font-weight:600; }
.ad-top{ display:flex; flex-wrap:wrap; align-items:flex-end; gap:var(--sp-3); margin-bottom:var(--sp-4); }
.ad-top h2{ font-size:var(--fs-title); font-weight:600; color:var(--tx); margin-right:auto; }
.ad-status{ min-height:24px; margin:0 0 var(--sp-3); font-size:var(--fs-body); }
.ad-status.is-err{ color:var(--alarm); } .ad-status.is-ok{ color:var(--ok); }
.ad-sec{ margin:0 0 var(--sp-6); }
.ad-sec>h3{ font-size:var(--fs-value); font-weight:600; color:var(--tx); margin:0 0 var(--sp-2); }
.ad-p{ color:var(--tx2); max-width:80ch; margin:0 0 var(--sp-3); }
.ad-form{ display:grid; grid-template-columns:repeat(auto-fill,minmax(200px,1fr)); gap:var(--sp-3);
  align-items:end; max-width:1000px; margin-bottom:var(--sp-3); }
.ad-form .ad-wide{ grid-column:1/-1; }
.ad-acts{ display:flex; flex-wrap:wrap; gap:var(--sp-2); align-items:center; margin:var(--sp-2) 0; }
.ad-tablewrap{ overflow-x:auto; max-width:100%; }
.ad-tablewrap table{ min-width:640px; }
.ds-table td .ds-btn{ min-height:28px; }
.ad-badge{ display:inline-flex; align-items:center; min-height:22px; padding:0 var(--sp-2); border-radius:999px;
  border:1px solid var(--line-2); font-size:var(--fs-label); color:var(--tx2); white-space:nowrap; }
.ad-badge.ok{ color:var(--ok); border-color:var(--ok); }
.ad-badge.warn{ color:var(--warn); border-color:var(--warn); }
.ad-badge.err{ color:var(--alarm); border-color:var(--alarm); }
.ad-badge.info{ color:var(--accent); border-color:var(--accent); }
.ad-cmd{ display:block; font-family:var(--mono); background:var(--s2); border:1px solid var(--line);
  border-radius:var(--radius); padding:var(--sp-2) var(--sp-3); overflow-x:auto; white-space:pre; color:var(--tx); }
.ad-meter{ display:flex; align-items:center; gap:var(--sp-3); }
.ad-meter progress{ width:240px; height:12px; }
/* role and team editors */
.ad-edit{ display:grid; grid-template-columns:minmax(240px,300px) minmax(0,1fr); gap:var(--sp-4); align-items:start; }
@media (max-width:900px){ .ad-edit{ grid-template-columns:1fr; } }
.ad-people{ position:sticky; top:60px; background:var(--s1); border:1px solid var(--line); border-radius:var(--radius-lg);
  padding:var(--sp-3); max-height:calc(100vh - 80px); display:flex; flex-direction:column; gap:var(--sp-2); }
.ad-people ul{ list-style:none; overflow-y:auto; flex:1 1 auto; margin:0; padding:0; }
.ad-people li{ display:flex; align-items:center; gap:var(--sp-2); min-height:32px; padding:0 var(--sp-1);
  border-radius:var(--radius); }
.ad-people li:hover{ background:var(--s2); }
.ad-people li[draggable="true"]{ cursor:grab; }
.ad-people label{ flex:1 1 auto; display:flex; align-items:center; gap:var(--sp-2); min-height:32px; cursor:pointer; }
.ad-people .meta{ font-size:var(--fs-label); color:var(--tx3); }
.ad-cards{ display:grid; grid-template-columns:repeat(auto-fill,minmax(250px,1fr)); gap:var(--sp-3); }
.ad-card{ background:var(--s1); border:1px solid var(--line); border-radius:var(--radius-lg); padding:var(--sp-3);
  display:flex; flex-direction:column; gap:var(--sp-2); min-height:120px; }
.ad-card.is-over{ border-color:var(--accent); background:var(--accent-wash); }
.ad-card h4{ font-size:var(--fs-body); font-weight:600; color:var(--tx); display:flex; gap:var(--sp-2); align-items:baseline; }
.ad-card h4 .n{ margin-left:auto; font-weight:400; color:var(--tx3); font-size:var(--fs-label); }
.ad-chips{ list-style:none; display:flex; flex-wrap:wrap; gap:var(--sp-1); margin:0; padding:0; }
.ad-chip{ display:inline-flex; align-items:center; gap:2px; min-height:28px; padding:0 0 0 var(--sp-2);
  border:1px solid var(--line-2); border-radius:999px; font-size:var(--fs-label); color:var(--tx); background:var(--s2); }
.ad-chip button{ min-width:28px; min-height:28px; border:0; background:transparent; color:var(--tx2); cursor:pointer;
  border-radius:999px; font-size:16px; line-height:1; }
.ad-chip button:hover{ color:var(--alarm); }
.ad-empty{ font-size:var(--fs-label); color:var(--tx3); font-style:italic; }
.ad-sub{ font-size:var(--fs-label); color:var(--tx3); margin:0; }
.ad-pos{ display:grid; grid-template-columns:1fr 1fr; gap:var(--sp-2); }
.ad-pos>div{ border:1px dashed var(--line-2); border-radius:var(--radius); padding:var(--sp-2); min-height:56px; }
.ad-pos>div.is-over{ border-color:var(--accent); background:var(--accent-wash); }
.ad-team-garnet{ box-shadow:inset 3px 0 0 var(--cat-6); }
.ad-team-grey{ box-shadow:inset 3px 0 0 var(--tx3); }
/* timetable */
.ad-week{ display:grid; grid-template-columns:repeat(7,minmax(120px,1fr)); gap:var(--sp-2); overflow-x:auto; }
.ad-day{ background:var(--s1); border:1px solid var(--line); border-radius:var(--radius-lg); min-height:160px;
  padding:var(--sp-2); display:flex; flex-direction:column; gap:var(--sp-2); }
.ad-day h4{ font-size:var(--fs-label); color:var(--tx2); font-weight:600; }
.ad-day.is-today{ border-color:var(--accent); }
.ad-slot{ text-align:left; width:100%; border:1px solid var(--line-2); border-left-width:4px; border-radius:var(--radius);
  background:var(--s2); color:var(--tx); padding:var(--sp-2); cursor:pointer; font:inherit; display:flex;
  flex-direction:column; gap:2px; min-height:44px; }
.ad-slot:hover{ background:var(--s3); }
.ad-slot.k-class{ border-left-color:var(--cat-2); } .ad-slot.k-open-lab{ border-left-color:var(--cat-4); }
.ad-slot.k-sim{ border-left-color:var(--cat-7); }
.ad-slot .t{ font-family:var(--mono); font-size:var(--fs-label); color:var(--tx2); }
.ad-slot .k{ font-size:var(--fs-label); color:var(--tx3); }
dialog.ad-dlg{ border:1px solid var(--line-2); border-radius:var(--radius-lg); background:var(--bg); color:var(--tx);
  padding:var(--sp-4); width:min(760px,94vw); max-height:90vh; overflow:auto; }
dialog.ad-dlg::backdrop{ background:rgba(0,0,0,.5); }
dialog.ad-dlg{ margin:auto; inset:0; }
dialog.ad-dlg .ds-field, dialog.ad-dlg fieldset{ min-width:0; }
dialog.ad-dlg select, dialog.ad-dlg input:not([type=checkbox]):not([type=radio]){ max-width:100%; width:100%; box-sizing:border-box; }
dialog.ad-dlg .hint{ overflow-wrap:anywhere; }
dialog.ad-dlg h3{ font-size:var(--fs-value); font-weight:600; margin-bottom:var(--sp-3); }
fieldset.ad-fs{ border:1px solid var(--line); border-radius:var(--radius); padding:var(--sp-2) var(--sp-3); }
fieldset.ad-fs legend{ font-size:var(--fs-label); color:var(--tx2); padding:0 var(--sp-1); }
.ad-checks{ display:flex; flex-wrap:wrap; gap:var(--sp-1) var(--sp-3); }
.ad-checks label{ display:inline-flex; align-items:center; gap:var(--sp-1); min-height:28px; }
.ad-grid2{ display:grid; grid-template-columns:repeat(auto-fill,minmax(320px,1fr)); gap:var(--sp-3); }
.ad-kv{ display:grid; grid-template-columns:auto 1fr; gap:var(--sp-1) var(--sp-3); }
.ad-kv dt{ color:var(--tx2); } .ad-kv dd{ color:var(--tx); margin:0; }
.ad-attn{ list-style:none; margin:0; padding:0; display:grid; gap:var(--sp-2); max-width:100ch; }
.ad-attn li{ display:flex; gap:var(--sp-2); align-items:baseline; }
/* views shared with /teach and /class (views.py) */
.vw-now{ border:1px solid var(--line-2); border-left:4px solid var(--accent); border-radius:var(--radius-lg);
  background:var(--s1); padding:var(--sp-3) var(--sp-4); margin:0 0 var(--sp-4); max-width:900px; }
.vw-now.is-off{ border-left-color:var(--tx3); }
.vw-now h3{ font-size:var(--fs-value); font-weight:600; margin:0 0 var(--sp-1); color:var(--tx); }
.vw-now p{ margin:var(--sp-1) 0; color:var(--tx2); }
.vw-big{ font-size:var(--fs-title); color:var(--tx); font-weight:600; }
.vw-links{ list-style:none; display:flex; flex-wrap:wrap; gap:var(--sp-2); margin:var(--sp-2) 0; padding:0; }
.vw-links a{ display:inline-flex; align-items:center; min-height:44px; padding:0 var(--sp-3); border:1px solid var(--line-2);
  border-radius:var(--radius); color:var(--tx); text-decoration:none; background:var(--s2); }
.vw-links a:hover{ background:var(--s3); }
.vw-links a:focus-visible, .vw-now a:focus-visible{ outline:2px solid var(--accent); outline-offset:2px; }
.vw-plan{ list-style:none; margin:0; padding:0; display:grid; gap:var(--sp-1); }
.vw-plan li{ display:grid; grid-template-columns:minmax(110px,auto) 1fr; gap:var(--sp-2); }
.vw-plan .t{ font-family:var(--mono); color:var(--tx2); }
.vw-row{ display:flex; flex-wrap:wrap; gap:var(--sp-2); align-items:center; }
"""


def _lang(request) -> str:
    return "fr" if (request.query.get("lang") or "").lower().startswith("fr") else "en"


def page(section: str, *, lang: str, boot: dict) -> str:
    import tool_frame
    e = html.escape
    T = lambda s, **v: admin_strings.t(s, lang, **v)  # noqa: E731
    q = f"?lang={lang}" if lang == "fr" else ""
    cls = boot.get("cls")
    qc = (q + ("&" if q else "?") + f"class={cls}") if cls else q
    cur = ' aria-current="page"'
    nav = "".join(
        f'<li><a href="/admin/{k}{qc}"{cur if k == section else ""}>{e(T(label))}</a></li>'
        for k, label in SECTIONS)
    bar = tool_frame.bar(f'<span>{e(T("Administration"))}</span>',
                         meta_html=(f'<a href="/{q}">{e(T("Welcome page"))}</a> · <a href="/teach{qc}">{e(T("Instructor view"))}</a>'
                                    f' · {e(T("Instructors only"))}'))
    data = json.dumps(boot, ensure_ascii=False).replace("</", "<\\/")
    title = next(T(lbl) for k, lbl in SECTIONS if k == section)
    return f"""<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<meta name="robots" content="noindex,nofollow">
<title>{e(title)} · C2O</title>
{tool_frame.head(extra_css=PAGE_CSS)}
</head><body data-server-lang="{lang}">
<a class="ds-skip" href="#ad-main" data-i18n>Skip to content</a>
{bar}
<nav class="ad-nav" aria-label="{e(T("Sections of the administration"))}"><ul>{nav}</ul></nav>
<main id="ad-main" class="ad-main" tabindex="-1">
<div class="ad-top"><h2 id="ad-h">{e(title)}</h2><div id="ad-classpick"></div></div>
<p id="ad-status" class="ad-status" role="status" aria-live="polite"></p>
<div id="ad-body"><p class="ad-p">{e(T("Loading…"))}</p></div>
</main>
<script id="ad-boot" type="application/json">{data}</script>
{tool_frame.SCRIPT}
<script type="module" src="/admin/admin.js"></script>
<script type="module">
window.addEventListener("smo:langchange", (e) => {{
  const u = new URL(location.href);
  if (u.searchParams.get("lang") !== e.detail.lang) {{ u.searchParams.set("lang", e.detail.lang); location.replace(u); }}
}});
</script>
</body></html>"""


def refused(lang: str, contact: str) -> str:
    T = lambda s: admin_strings.t(s, lang)  # noqa: E731
    e = html.escape
    msg = ("Les pages d’administration sont réservées aux enseignants." if lang == "fr"
           else "The administration pages are for the instructors.")
    more = ("Pour toute question, écrivez à Franz Newland : " if lang == "fr"
            else "For anything you need, contact Franz Newland at ")
    return (f'<!DOCTYPE html><html lang="{lang}"><head><meta charset="UTF-8"><title>{e(T("Administration"))} · C2O</title>'
            f'<meta name="viewport" content="width=device-width,initial-scale=1.0"></head><body>'
            f'<main><h1>{e(T("Administration"))}</h1><p>{e(msg)}</p>'
            f'<p>{e(more)}<a href="mailto:{e(contact)}">{e(contact)}</a>.</p>'
            f'<p><a href="/">{e(T("Welcome page"))}</a></p></main></body></html>')


def register(app: web.Application, *, contact: str, links=None) -> None:
    """``links(request)`` gives {"seats", "crew"}: the instructor's operations views (WP5), shown on
    the Roles and Timetable sections."""
    from smo_common.web.http import tool_html_response

    async def section(request):
        reg = app[REG_KEY]
        lang = _lang(request)
        sec = request.match_info.get("section") or "today"
        if sec not in dict(SECTIONS):
            raise web.HTTPNotFound()
        try:
            ident = await reg.ident(request)
        except ApiError:
            return web.Response(text=refused(lang, contact), content_type="text/html", status=403,
                                headers={"Cache-Control": "no-store"})
        if not ident.instructor:
            return web.Response(text=refused(lang, contact), content_type="text/html", status=403,
                                headers={"Cache-Control": "no-store"})
        classes = [{"id": c["id"], "title": c["title"], "state": c.get("state")} for c in reg.store.classes().values()]
        want = request.query.get("class") or ""
        cls = want if any(c["id"] == want for c in classes) else (classes[0]["id"] if classes else None)
        boot = {"section": sec, "lang": lang, "csrf": reg.csrf_token(ident), "cls": cls, "classes": classes,
                "domain": reg.domain or reg.store.domain, "read_only": reg.store.read_only,
                "account": ident.account, "S": admin_strings.table(lang),
                "links": links(request) if links else {}}
        r = tool_html_response(page(sec, lang=lang, boot=boot), app)
        r.headers["Cache-Control"] = "no-store"
        return r

    async def script(request):
        return web.Response(text=JS_FILE.read_text(encoding="utf-8"), content_type="application/javascript",
                            headers={"Cache-Control": "no-cache"})

    async def root(request):
        raise web.HTTPFound("/admin/today" + (f"?{request.query_string}" if request.query_string else ""))

    app.router.add_get("/admin", root)
    app.router.add_get("/admin/", root)
    app.router.add_get("/admin/admin.js", script)
    app.router.add_get("/admin/{section}", section)
