"""The instructor view (``/teach``) and the student view (``/class``) of the welcome page, and the
small card the welcome page itself shows a signed-in class member (``/class/panel.js``).

* ``/teach``: a class's teaching team (CLASS_REGISTRY.md §2: instructor or teaching assistant)
  and the owner. Today's slot and plan, who holds which role, team and position, the start
  points of the slot (load, freeze, start), the failure scenarios kept on the server (the private
  pick), the prepared role sets, links to the class panel and the Crew view. No account routes.
* ``/class``: any signed-in account. A student's class, team, roles and position for the slot in
  force or the next one, what is open now and until when, the next session, links to what they
  may open, where to submit, and a plain message when nothing runs.

Both pages are rendered in the language of ``?lang=`` (the frame's EN | FR switch reloads with
it); their content is drawn by ``teach.js`` and ``class.js`` from the registry API with the
strings of ``admin_strings``. The server checks every request; hiding a control is never the
guard.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

from aiohttp import web

from . import admin_strings
from .admin import PAGE_CSS, _lang
from .api import REG_KEY, ApiError

HERE = Path(__file__).resolve().parent
SCRIPTS = {"teach.js": HERE / "teach.js", "class.js": HERE / "class.js", "panel.js": HERE / "panel.js"}

VIEW_CSS = PAGE_CSS


def page(kind: str, *, lang: str, boot: dict, title: str, h1: str) -> str:
    import tool_frame
    e = html.escape
    T = lambda s: admin_strings.t(s, lang)  # noqa: E731
    q = f"?lang={lang}" if lang == "fr" else ""
    bar = tool_frame.bar(f'<span>{e(T(h1))}</span>', meta_html=f'<a href="/{q}">{e(T("Welcome page"))}</a>')
    data = json.dumps(boot, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<meta name="robots" content="noindex,nofollow">
<title>{e(T(title))} · C2O</title>
{tool_frame.head(extra_css=VIEW_CSS)}
</head><body data-server-lang="{lang}">
<a class="ds-skip" href="#ad-main">{e(T("Skip to content"))}</a>
{bar}
<main id="ad-main" class="ad-main" tabindex="-1">
<div class="ad-top"><h2 id="ad-h">{e(T(title))}</h2><div id="ad-classpick"></div></div>
<p id="ad-status" class="ad-status" role="status" aria-live="polite"></p>
<div id="ad-body"><p class="ad-p">{e(T("Loading…"))}</p></div>
</main>
<script id="ad-boot" type="application/json">{data}</script>
{tool_frame.SCRIPT}
<script type="module" src="/{"teach" if kind == "teach" else "class"}/{kind}.js"></script>
<script type="module">
window.addEventListener("smo:langchange", (e) => {{
  const u = new URL(location.href);
  if (u.searchParams.get("lang") !== e.detail.lang) {{ u.searchParams.set("lang", e.detail.lang); location.replace(u); }}
}});
</script>
</body></html>"""


def _refused(lang: str, contact: str, msg_en: str, msg_fr: str, status: int = 403) -> web.Response:
    e = html.escape
    T = lambda s: admin_strings.t(s, lang)  # noqa: E731
    msg = msg_fr if lang == "fr" else msg_en
    more = T("For anything you need, contact Franz Newland at")
    body = (f'<!DOCTYPE html><html lang="{lang}"><head><meta charset="UTF-8"><title>C2O</title>'
            f'<meta name="viewport" content="width=device-width,initial-scale=1.0"></head><body>'
            f'<main><h1>C2O</h1><p>{e(msg)}</p>'
            f'<p>{e(more)} <a href="mailto:{e(contact)}">{e(contact)}</a>.</p>'
            f'<p><a href="/">{e(T("Welcome page"))}</a></p></main></body></html>')
    return web.Response(text=body, content_type="text/html", status=status, headers={"Cache-Control": "no-store"})


def register(app: web.Application, *, contact: str, links=None) -> None:
    """``links(request)`` gives the addresses of the screens by service key (``design``, ``ops``,
    ``plan``, ``tools``, ``tm``, ``orbit``, ``radio``, ``sim``) plus ``seats`` and ``crew``."""
    from smo_common.web.http import tool_html_response

    def _links(request) -> dict:
        try:
            return links(request) if links else {}
        except Exception:  # noqa: BLE001 -- links are a convenience
            return {}

    async def teach(request):
        reg = app[REG_KEY]
        lang = _lang(request)
        try:
            ident = await reg.ident(request)
        except ApiError:
            ident = None
        if ident is None or not (ident.instructor or ident.staff):
            return _refused(lang, contact, "The instructor view is for the teaching team of a class.",
                            "La vue enseignant est réservée à l’équipe pédagogique d’une classe.")
        all_cls = reg.store.classes()
        mine = [c for c in all_cls.values() if ident.instructor or c["id"] in ident.staff]
        classes = [{"id": c["id"], "title": c["title"], "role": "owner" if ident.instructor else ident.staff[c["id"]]}
                   for c in mine]
        want = request.query.get("class") or ""
        cls = want if any(c["id"] == want for c in classes) else (classes[0]["id"] if classes else None)
        boot = {"view": "teach", "lang": lang, "csrf": reg.csrf_token(ident), "cls": cls, "classes": classes,
                "owner": ident.instructor, "read_only": reg.store.read_only,
                "S": admin_strings.table(lang), "links": _links(request)}
        r = tool_html_response(page("teach", lang=lang, boot=boot, title="Instructor view",
                                    h1="Instructor view"), app)
        r.headers["Cache-Control"] = "no-store"
        return r

    async def klass(request):
        reg = app[REG_KEY]
        lang = _lang(request)
        try:
            ident = await reg.ident(request)
        except ApiError:
            return _refused(lang, contact, "Your sign-in could not be verified. Reload the page.",
                            "Votre connexion n’a pas pu être vérifiée. Rechargez la page.")
        L = _links(request)
        # only what a student may open: never the instructor screens
        keep = {k: v for k, v in L.items() if k in ("design", "ops", "plan", "tools", "tm", "orbit", "radio", "videos")}
        boot = {"view": "class", "lang": lang, "account": ident.account, "teaches": bool(ident.instructor or ident.staff),
                "S": admin_strings.table(lang), "links": keep}
        r = tool_html_response(page("class", lang=lang, boot=boot, title="My class", h1="My class"), app)
        r.headers["Cache-Control"] = "no-store"
        return r

    def script(name: str):
        async def h(request):
            return web.Response(text=SCRIPTS[name].read_text(encoding="utf-8"), content_type="application/javascript",
                                headers={"Cache-Control": "no-cache"})
        return h

    async def panel_strings(request):
        """The welcome page card's few strings, both languages (the card follows the page's
        language switch without a reload)."""
        keys = admin_strings.PANEL_KEYS
        return web.json_response({"fr": {k: admin_strings.t(k, "fr") for k in keys}},
                                 headers={"Cache-Control": "no-cache"})

    app.router.add_get("/teach", teach)
    app.router.add_get("/teach/teach.js", script("teach.js"))
    app.router.add_get("/class", klass)
    app.router.add_get("/class/class.js", script("class.js"))
    app.router.add_get("/class/panel.js", script("panel.js"))
    app.router.add_get("/class/panel-strings", panel_strings)
