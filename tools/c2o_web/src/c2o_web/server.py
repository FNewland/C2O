"""c2o-web: the web front-end of the C2O engineering tools (tools.<domain>).

    c2o-web [--host 127.0.0.1] [--port 8100]

Paths served (every one behind IAP on c2o.live; see docs/plan_2026-12/TOOLS_WEB.md):

    /                       every installed tool, in the design-to-operations chain
    /<tool>                 one tool: case types, EOSAT-1 examples, my cases, editor, results
    /admin                  instructors: usage counts (never case text)
    /missions[/<id>]        the worked example(s) as a thread of tool steps (worked.py)
    /<tool>/example         the worked example's step for one tool, read only
    /<tool>/compare         my case next to the example's
    /healthz                load-balancer health check (no identity needed)
    /static/<file>          the page's own CSS and JavaScript
    /api/...                JSON used by the pages (listed in make_app)

``<tool>`` is the name after ``c2o-`` in the tool's command (thermnet,
se_trace, ...). ``/<tool-with-hyphens>`` and ``/<tool>/`` redirect to it.
"""
from __future__ import annotations

import argparse
import asyncio
import html
import io
import json
import logging
import os
import re
import time
import zipfile
from pathlib import Path

import yaml
from aiohttp import web

from . import __version__, chain, i18n, mdrender, mission_values, registry, runner as runner_mod, worked, workspace as ws_mod
from . import toolpage
from .auth import COOKIE, AuthError, Identity, Person
from .config import Config

log = logging.getLogger("c2o_web")
STATIC = Path(__file__).resolve().parent / "static"
STATIC_FILES = {"app.css": "text/css", "app.js": "text/javascript", "form.js": "text/javascript",
                "register.js": "text/javascript",
                "chart.js": "text/javascript", "worked.js": "text/javascript", "worked.css": "text/css"}
CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
       "connect-src 'self'; font-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'")
CSRF_HEADER = "X-C2O-Tools"
MAX_BODY = 512 * 1024
e = html.escape


# ---------------------------------------------------------------------- helpers
def _t(request, key, **kw):
    return i18n.t(key, request.get("lang", "en"), **kw)


def _json_error(request, status: int, key: str, **kw) -> web.Response:
    body = {"error": key, "message": _t(request, key, **{k: v for k, v in kw.items() if k != "problems"})}
    if "problems" in kw:
        body["problems"] = [dict(p, message=_t(request, p["key"])) for p in kw["problems"]]
    return web.json_response(body, status=status)


async def person(request) -> Person:
    if "person" in request:
        return request["person"]
    p, cookie = await request.app["identity"].identify(request)
    request["person"] = p
    if cookie:
        request["set_cookie"] = cookie
    return p


def tool_of(request) -> registry.Tool:
    key = request.match_info.get("tool", "")
    t = request.app["tools"].get(key)
    if t is None:
        raise web.HTTPNotFound(text=json.dumps({"error": "err.tool", "message": _t(request, "err.tool")}),
                               content_type="application/json")
    return t


def ws_of(request, p: Person) -> ws_mod.Workspace:
    return ws_mod.Workspace(request.app["cfg"].data_dir, p.id)


async def body_json(request) -> dict:
    if request.content_length and request.content_length > MAX_BODY:
        raise web.HTTPRequestEntityTooLarge(max_size=MAX_BODY, actual_size=request.content_length)
    try:
        data = await request.json()
    except (ValueError, UnicodeDecodeError):
        raise web.HTTPBadRequest(text='{"error":"err.json"}', content_type="application/json")
    if not isinstance(data, dict):
        raise web.HTTPBadRequest(text='{"error":"err.json"}', content_type="application/json")
    return data


#: Who to ask for access (the owner's decision of 2026-12-06); C2O_CONTACT_EMAIL overrides it.
CONTACT_EMAIL = os.environ.get("C2O_CONTACT_EMAIL", "franz.newland@gmail.com").strip() or "franz.newland@gmail.com"


def contact_html(request) -> str:
    """The contact line, on every page that refuses an account (no role, no sign-in)."""
    mail = f'<a href="mailto:{e(CONTACT_EMAIL)}">{e(CONTACT_EMAIL)}</a>'
    return f'<p class="contact">{e(_t(request, "contact.line"))} {mail}.</p>'


# ---------------------------------------------------------------------- middleware
@web.middleware
async def mw(request, handler):
    request["lang"] = i18n.pick_lang(request.query.get("lang"), request.cookies.get("c2o_lang"),
                                     request.headers.get("Accept-Language"))
    if request.method not in ("GET", "HEAD", "OPTIONS"):
        if request.headers.get(CSRF_HEADER) != "1":
            return web.json_response({"error": "err.csrf"}, status=403)
        origin = request.headers.get("Origin")
        if origin and origin != "null":
            host = re.sub(r"^https?://", "", origin).rstrip("/")
            if host != request.host:
                return web.json_response({"error": "err.csrf"}, status=403)
    try:
        resp = await handler(request)
    except AuthError as exc:
        if request.path.startswith("/api/"):
            resp = web.json_response({"error": exc.key, "message": _t(request, exc.key)}, status=401)
        else:
            resp = web.Response(text=page(request, _t(request, "auth.title"),
                                          f'<h1>{e(_t(request, "auth.title"))}</h1><p>{e(_t(request, exc.key))}</p>'
                                          + contact_html(request), who=None), content_type="text/html", status=401)
    except ws_mod.WorkspaceError as exc:
        kw = dict(exc.kw)
        status = 429 if exc.key in ("err.queue_full", "err.one_at_a_time") else (
            413 if exc.key in ("err.quota", "err.case_too_big", "err.register_too_big") else (
                409 if exc.key in ("err.register_missing", "err.register_unknown", "err.register_no_key") else 400))
        resp = _json_error(request, status, exc.key, **kw)
    except FileNotFoundError:
        resp = _json_error(request, 404, "err.not_found")
    except web.HTTPException as exc:
        if isinstance(exc, web.HTTPRedirection):
            resp = web.Response(status=exc.status, headers={"Location": exc.location})
        else:
            resp = web.Response(status=exc.status, body=exc.body if exc.body is not None else exc.reason,
                                content_type=exc.content_type if exc.body is not None else "text/plain")
    h = resp.headers
    h.setdefault("Content-Security-Policy", CSP)
    h.setdefault("X-Content-Type-Options", "nosniff")
    h.setdefault("Referrer-Policy", "same-origin")
    h.setdefault("X-Frame-Options", "DENY")
    if request.path.startswith("/api/"):
        h.setdefault("Cache-Control", "no-store")
    if request.get("set_cookie"):
        resp.set_cookie(COOKIE, request["set_cookie"], max_age=30 * 86400, httponly=True, samesite="Lax",
                        path="/")
    if request.query.get("lang") in i18n.LANGS:
        resp.set_cookie("c2o_lang", request.query["lang"], max_age=365 * 86400, samesite="Lax", path="/")
    return resp


# ---------------------------------------------------------------------- HTML
def _other_lang(lang):
    return "fr" if lang == "en" else "en"


def page(request, title: str, body: str, who: Person | None, tool: str = "", extra_head: str = "") -> str:
    lang = request.get("lang", "en")
    other = _other_lang(lang)
    who_html = ""
    if who is not None:
        label = _t(request, "who.local") if who.local else who.email
        who_html = (f'<p class="who">{e(_t(request, "who.signed_in"))} <strong>{e(label)}</strong>'
                    + (f' · <a href="/admin">{e(_t(request, "nav.admin"))}</a>' if who.instructor else "")
                    + "</p>")
    q = f"?lang={other}"
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} · {e(_t(request, "site.name"))}</title>
<link rel="stylesheet" href="/static/app.css?v={__version__}">
{extra_head}
</head>
<body data-lang="{lang}" data-tool="{e(tool)}">
<a class="skip" href="#main">{e(_t(request, "nav.skip"))}</a>
<header class="site">
  <p class="brand"><a href="/">{e(_t(request, "site.name"))}</a></p>
  <nav aria-label="{e(_t(request, "nav.label"))}">
    <ul>
      <li><a href="/">{e(_t(request, "nav.all_tools"))}</a></li>
      <li><a href="{q}" lang="{other}" hreflang="{other}">{e(i18n.t("nav.switch_lang", other))}</a></li>
    </ul>
  </nav>
  {who_html}
</header>
{context_bar(request)}
<main id="main" tabindex="-1">
{body}
</main>
<div id="live" class="visually-hidden" role="status" aria-live="polite"></div>
<footer class="site"><p>{e(_t(request, "footer.text"))}</p></footer>
</body>
</html>"""


def context_bar(request) -> str:
    """The one slot every page has for the coming shared mission context (phase and review
    gate, product-tree breadcrumb, baseline). Empty and hidden until that design lands;
    fill it here only, never per page (docs/plan_2026-12/TOOLS_WEB.md, "Hooks").
    The worked-example pages put their read-only mission context in
    ``request["context_html"]`` (worked.context_html)."""
    if request.get("context_html"):
        return request["context_html"]
    return '<div id="context-bar" class="context-bar" data-slot="mission-context" hidden></div>'


def _sibling_url(request, label: str) -> str | None:
    """https://<label>.<domain>/ when served as tools.<domain>, else None."""
    host = request.host.split(":")[0]
    if host.startswith("tools.") and host.count(".") >= 2:
        return f"https://{label}.{host[len('tools.'):]}/"
    return None


def _tool_link(request, key: str) -> str:
    t = request.app["tools"].get(key)
    if t is None:
        title = chain.TOOLS[key][1] if key in chain.TOOLS else {"en": key}
        txt = title.get(request["lang"]) or title["en"]
        return f'<span class="not-installed">{e(txt)} <span class="note">({e(_t(request, "index.not_installed"))})</span></span>'
    txt, tl = t.title(request["lang"])
    return f'<a href="/{e(key)}"{"" if tl == request["lang"] else f" lang={tl}"}>{e(txt)}</a>'


def _fed_by(tools: dict, key: str) -> list[str]:
    out = [k for k, v in chain.TOOLS.items() if key in v[3]]
    return out + [k for k, t in tools.items() if k not in chain.TOOLS and key in t.feeds]


async def index(request):
    p = await person(request)
    lang = request["lang"]
    tools = request.app["tools"]
    cfg = request.app["cfg"]
    parts = [f'<h1>{e(_t(request, "index.title"))}</h1>',
             f'<p class="lead">{e(_t(request, "index.lead"))}</p>',
             f'<p>{e(_t(request, "index.privacy", days=round(cfg.retention_h / 24), hours=cfg.run_retention_h))}</p>',
             f'<h2 id="chain">{e(_t(request, "index.chain"))}</h2>',
             '<ol class="chain" aria-labelledby="chain">']
    for skey, stitle, sblurb in chain.STAGES:
        members = sorted([t for t in tools.values() if t.stage == skey], key=lambda t: t.key)
        if skey == "other" and not members:
            continue
        items = []
        if skey == "design":
            url = _sibling_url(request, "design")
            link = (f'<a href="{e(url)}">SpaceCDF</a>' if url else "SpaceCDF")
            items.append(f'<li class="tool"><h4>{link}</h4><p>{e(_t(request, "index.spacecdf"))}</p></li>')
        for t in members:
            blurb, bl = t.blurb(lang)
            feeds = [k for k in t.feeds]
            feeds_html = ""
            if feeds:
                feeds_html = (f'<p class="feeds">{e(_t(request, "tool.feeds"))} '
                              + ", ".join(_tool_link(request, k) for k in feeds) + "</p>")
            items.append(f'<li class="tool"><h4>{_tool_link(request, t.key)}</h4>'
                         f'<p{"" if bl == lang else f" lang={bl}"}>{e(blurb)}</p>{feeds_html}</li>')
        planned = [k for k, v in chain.TOOLS.items() if v[0] == skey and k not in tools]
        if planned:
            items.append(f'<li class="planned"><p>{e(_t(request, "index.planned"))} '
                         + ", ".join(_tool_link(request, k) for k in planned) + "</p></li>")
        if skey == "compliance":
            url = _sibling_url(request, "ops")
            link = f'<a href="{e(url)}">{e(_t(request, "index.ops"))}</a>' if url else e(_t(request, "index.ops"))
            items.append(f'<li class="tool"><h4>{link}</h4><p>{e(_t(request, "index.ops_blurb"))}</p></li>')
        parts.append(f'<li class="stage"><h3>{e(stitle[lang])}</h3><p>{e(sblurb[lang])}</p>'
                     f'<ul class="tools">{"".join(items)}</ul></li>')
    parts.append("</ol>")
    if not tools:
        parts.append(f'<p class="notice">{e(_t(request, "index.none"))}</p>')
    skipped = os.environ.get("C2O_WEB_SKIPPED_FILE")
    if skipped and os.path.isfile(skipped):
        names = [ln.strip() for ln in open(skipped, encoding="utf-8") if ln.strip()]
        if names:
            parts.append(f'<p class="notice">{e(_t(request, "index.skipped", names=", ".join(names)))}</p>')
    return web.Response(text=page(request, _t(request, "index.title"), "\n".join(parts), p),
                        content_type="text/html")


async def tool_page(request):
    key = request.match_info["tool"]
    tools = request.app["tools"]
    if key not in tools:
        alt = key.replace("-", "_").rstrip("/")
        if alt in tools:
            raise web.HTTPMovedPermanently(f"/{alt}")
        raise web.HTTPNotFound(text=page(request, _t(request, "err.not_found"),
                                         f'<h1>{e(_t(request, "err.not_found"))}</h1>'
                                         f'<p><a href="/">{e(_t(request, "nav.all_tools"))}</a></p>', None),
                               content_type="text/html")
    p = await person(request)
    t = tools[key]
    lang = request["lang"]
    await request.app["runner"].describe(t)
    title, tl = t.title(lang)
    blurb, bl = t.blurb(lang)
    feeds = t.feeds
    fed = _fed_by(tools, key)
    rel = ""
    if feeds:
        rel += f'<p>{e(_t(request, "tool.feeds"))} ' + ", ".join(_tool_link(request, k) for k in feeds) + "</p>"
    if fed:
        rel += f'<p>{e(_t(request, "tool.fed_by"))} ' + ", ".join(_tool_link(request, k) for k in fed) + "</p>"
    types_html = []
    for ct in t.case_types():
        exs = []
        for ex_id in ct.examples:
            ex = t.examples[ex_id]
            exs.append(
                f'<li><span class="ex-title" lang="en">{e(ex.title)}</span> <code>{e(ex_id)}</code>'
                f'<span class="actions"><button type="button" data-act="run-example" data-name="{e(ex_id)}">'
                f'{e(_t(request, "btn.run"))}<span class="visually-hidden"> {e(ex_id)}</span></button>'
                f'<button type="button" data-act="edit-example" data-name="{e(ex_id)}">'
                f'{e(_t(request, "btn.edit_copy"))}<span class="visually-hidden"> {e(ex_id)}</span></button></span></li>')
        if not exs:
            exs.append(f'<li>{e(_t(request, "tool.no_examples"))}</li>')
        types_html.append(
            f'<li class="case-type"><h3>{e(_t(request, "tool.case_type", kind=ct.kind))} <code>{e(ct.schema)}</code></h3>'
            f'<ul class="examples">{"".join(exs)}</ul>'
            f'<p><button type="button" data-act="new-case" data-schema="{e(ct.schema)}">'
            f'{e(_t(request, "btn.new_case", kind=ct.kind))}</button></p></li>')
    if not types_html:
        types_html.append(f'<li>{e(_t(request, "tool.no_types"))}</li>')
    types_json = json.dumps([{"schema": c.schema, "kind": c.kind, "keys": c.keys, "examples": c.examples}
                             for c in t.case_types()])
    fields_json = json.dumps(((t.describe or {}).get("fields") or {}).get(lang) or {})
    types_json_safe = types_json.replace("</", "<\\/")      # outside the f-string: Python before 3.12
    fields_json_safe = fields_json.replace("</", "<\\/")
    body = f"""
<nav class="crumbs" aria-label="{e(_t(request, "nav.crumbs"))}"><ol><li><a href="/">{e(_t(request, "nav.all_tools"))}</a></li><li aria-current="page">{e(title)}</li></ol></nav>
<h1{"" if tl == lang else f" lang={tl}"}>{e(title)} <span class="cli">c2o-{e(key)} {e(t.version)}</span></h1>
<p class="lead"{"" if bl == lang else f" lang={bl}"}>{e(blurb)}</p>
{('<p class="summary" lang="en">' + e(t.summary) + "</p>") if t.summary and t.summary != blurb else ""}
{toolpage.header(request, key, [_tool_link(request, k) for k in fed], [_tool_link(request, k) for k in feeds]) or rel}
{worked.tool_section(request, key)}
<noscript><p class="notice">{e(_t(request, "tool.noscript"))}</p></noscript>
<section aria-labelledby="h-start"><h2 id="h-start">{e(_t(request, "tool.start"))}</h2>
<p>{e(_t(request, "tool.start_help"))}</p>
<ul class="case-types">{"".join(types_html)}</ul></section>
<section aria-labelledby="h-mine"><h2 id="h-mine">{e(_t(request, "tool.mine"))}</h2>
<div id="my-cases" data-empty="{e(_t(request, "tool.no_cases"))}"><p>{e(_t(request, "tool.loading"))}</p></div></section>
<section id="mission-values" aria-labelledby="h-mv"><h2 id="h-mv">{e(_t(request, "mv.title"))}</h2>
<p>{e(_t(request, "mv.lead"))}</p>
<div id="mv-status"><p>{e(_t(request, "tool.loading"))}</p></div>
<div id="mv-cases"></div></section>
<section id="editor" aria-labelledby="h-editor" hidden><h2 id="h-editor" tabindex="-1">{e(_t(request, "ed.title"))}</h2>
<div id="editor-body"></div></section>
<section aria-labelledby="h-results"><h2 id="h-results" tabindex="-1">{e(_t(request, "res.title"))}</h2>
<div id="runs"><p>{e(_t(request, "tool.loading"))}</p></div>
<div id="result"></div></section>
<script type="application/json" id="case-types">{types_json_safe}</script>
<script type="application/json" id="case-fields">{fields_json_safe}</script>
"""
    head = ('<script src="/static/chart.js?v=%s" defer></script><script src="/static/form.js?v=%s" defer></script>'
            '<script src="/static/app.js?v=%s" defer></script>'
            '<script src="/static/register.js?v=%s" defer></script>') % (__version__, __version__, __version__, __version__)
    head += toolpage.head_html()
    return web.Response(text=page(request, title, body, p, tool=key, extra_head=head), content_type="text/html")


async def admin(request):
    p = await person(request)
    if not p.instructor:
        return web.Response(text=page(request, _t(request, "admin.title"),
                                      f'<h1>{e(_t(request, "admin.title"))}</h1><p>{e(_t(request, "admin.only"))}</p>'
                                      + contact_html(request), p),
                            content_type="text/html", status=403)
    cfg = request.app["cfg"]
    u = await asyncio.get_running_loop().run_in_executor(None, ws_mod.usage, cfg.data_dir)
    q = request.app["runner"].queue_state()
    rows = "".join(f'<tr><th scope="row">{e(k)}</th><td>{v["cases"]}</td><td>{v["runs"]}</td></tr>'
                   for k, v in sorted(u["by_tool"].items()))
    body = f"""<h1>{e(_t(request, "admin.title"))}</h1>
<p>{e(_t(request, "admin.privacy"))}</p>
<dl class="stats">
<dt>{e(_t(request, "admin.workspaces"))}</dt><dd>{u["workspaces"]}</dd>
<dt>{e(_t(request, "admin.active"))}</dt><dd>{u["active_24h"]}</dd>
<dt>{e(_t(request, "admin.cases"))}</dt><dd>{u["cases"]}</dd>
<dt>{e(_t(request, "admin.runs"))}</dt><dd>{u["runs"]} ({u["runs_24h"]} {e(_t(request, "admin.last24"))})</dd>
<dt>{e(_t(request, "admin.disk"))}</dt><dd>{u["bytes"] / 1e6:.1f} MB</dd>
<dt>{e(_t(request, "admin.queue"))}</dt><dd>{e(_t(request, "admin.queue_state", **q))}</dd>
<dt>{e(_t(request, "admin.limits"))}</dt><dd>{e(_t(request, "admin.limits_text", t=cfg.run_timeout_s, m=cfg.run_mem_mb, c=cfg.concurrency))}</dd>
</dl>
<div class="table-wrap" role="region" tabindex="0" aria-labelledby="h-by-tool"><table>
<caption id="h-by-tool">{e(_t(request, "admin.by_tool"))}</caption>
<thead><tr><th scope="col">{e(_t(request, "admin.tool"))}</th><th scope="col">{e(_t(request, "admin.cases"))}</th><th scope="col">{e(_t(request, "admin.runs"))}</th></tr></thead>
<tbody>{rows}</tbody></table></div>"""
    return web.Response(text=page(request, _t(request, "admin.title"), body, p), content_type="text/html")


async def healthz(request):
    return web.Response(text="ok")


async def static(request):
    name = request.match_info["name"]
    if name not in STATIC_FILES:
        raise web.HTTPNotFound()
    return web.Response(body=(STATIC / name).read_bytes(), content_type=STATIC_FILES[name],
                        headers={"Cache-Control": "public, max-age=300"})


# ---------------------------------------------------------------------- API
async def api_i18n(request):
    lang = request["lang"]
    cat = {**i18n.catalogue("en"), **i18n.catalogue(lang)}
    return web.json_response({"lang": lang, "t": cat}, headers={"Cache-Control": "no-store"})


async def api_me(request):
    p = await person(request)
    cfg = request.app["cfg"]
    w = ws_of(request, p)
    meta = w.meta()
    last = meta.get("last_write")
    return web.json_response({
        "who": p.email or None, "local": p.local, "instructor": p.instructor, "verified": p.verified,
        "retention_h": cfg.retention_h, "run_retention_h": cfg.run_retention_h,
        "delete_at": (last + cfg.retention_h * 3600) if last else None,
        "bytes": w.size(), "quota_mb": cfg.user_quota_mb})


async def api_me_delete(request):
    p = await person(request)
    ws_of(request, p).delete_all()
    return web.json_response({"deleted": True})


def _tool_json(request, t: registry.Tool) -> dict:
    lang = request["lang"]
    title, tl = t.title(lang)
    blurb, bl = t.blurb(lang)
    return {"key": t.key, "title": title, "title_lang": tl, "blurb": blurb, "blurb_lang": bl,
            "summary": t.summary, "version": t.version, "stage": t.stage, "feeds": t.feeds,
            "fed_by": _fed_by(request.app["tools"], t.key), "url": f"/{t.key}",
            "case_types": [{"schema": c.schema, "kind": c.kind, "keys": c.keys, "examples": c.examples}
                           for c in t.case_types()],
            "examples": [{"id": x.id, "schema": x.schema, "title": x.title} for x in t.examples.values()]}


async def api_tools(request):
    await person(request)
    return web.json_response({"tools": [_tool_json(request, t) for t in request.app["tools"].values()],
                              "stages": [s[0] for s in chain.STAGES]})


async def api_tool(request):
    await person(request)
    t = tool_of(request)
    await request.app["runner"].describe(t)
    return web.json_response(_tool_json(request, t))


async def api_example(request):
    await person(request)
    t = tool_of(request)
    ex = t.examples.get(request.match_info["ex"])
    if ex is None:
        return _json_error(request, 404, "err.no_example")
    # the text a copy starts from: declared data inputs point at the run folder's copy
    return web.json_response({"id": ex.id, "yaml": registry.localise_inputs(t, ex.path.read_text(encoding="utf-8")),
                              "read_only": True})


async def api_cases(request):
    p = await person(request)
    t = tool_of(request)
    return web.json_response({"cases": ws_of(request, p).list_cases(t.key)})


async def api_case_get(request):
    p = await person(request)
    t = tool_of(request)
    name = ws_mod.normal_case_name(request.match_info["name"])
    return web.json_response({"name": name, "yaml": ws_of(request, p).read_case(t.key, name)})


async def api_case_put(request):
    p = await person(request)
    t = tool_of(request)
    data = await body_json(request)
    text = data.get("yaml")
    if not isinstance(text, str):
        return _json_error(request, 400, "err.json")
    _doc, problems = runner_mod.check_case_text(text)
    if any(pr["key"] in ("err.yaml", "err.not_mapping") for pr in problems):
        return _json_error(request, 400, "err.case_refused", problems=problems)
    name = ws_of(request, p).write_case(t.key, request.match_info["name"], text,
                                        request.app["cfg"].user_quota_mb)
    return web.json_response({"name": name, "problems": [dict(pr, message=_t(request, pr["key"]))
                                                         for pr in problems]})


async def api_case_delete(request):
    p = await person(request)
    t = tool_of(request)
    ok = ws_of(request, p).delete_case(t.key, request.match_info["name"])
    return web.json_response({"deleted": ok}, status=200 if ok else 404)


async def api_case_download(request):
    p = await person(request)
    t = tool_of(request)
    name = ws_mod.normal_case_name(request.match_info["name"])
    text = ws_of(request, p).read_case(t.key, name)
    return web.Response(text=text, content_type="application/x-yaml", charset="utf-8",
                        headers={"Content-Disposition": f'attachment; filename="{name}"'})


async def api_parse(request):
    await person(request)
    data = await body_json(request)
    text = data.get("yaml")
    if not isinstance(text, str):
        return _json_error(request, 400, "err.json")
    if len(text.encode("utf-8")) > ws_mod.MAX_CASE_BYTES:
        return _json_error(request, 413, "err.case_too_big", kb=ws_mod.MAX_CASE_BYTES // 1024)
    doc, problems = runner_mod.check_case_text(text)
    t = request.app["tools"].get(request.match_info.get("tool", ""))
    if t is not None and isinstance(doc, dict) and isinstance(doc.get("schema"), str):
        types = {c.schema: c for c in t.case_types()}
        ct = types.get(doc["schema"])
        if ct is None:
            problems.append({"key": "err.unknown_schema", "where": "schema"})
        elif ct.keys:
            for k in doc:
                if k != "schema" and k not in ct.keys and k not in runner_mod.META_KEYS:
                    problems.append({"key": "err.unknown_key", "where": str(k)})
    ok = doc is not None and not any(p["key"] in ("err.yaml",) for p in problems)
    return web.json_response({"data": json.loads(json.dumps(doc, default=str)) if ok else None,
                              "problems": [dict(pr, message=_t(request, pr["key"])) for pr in problems]})


async def api_dump(request):
    await person(request)
    data = await body_json(request)
    doc = data.get("data")
    if not isinstance(doc, dict):
        return _json_error(request, 400, "err.json")
    text = yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=100, default_flow_style=None)
    return web.json_response({"yaml": text})


async def api_run_start(request):
    p = await person(request)
    t = tool_of(request)
    data = await body_json(request)
    source = data.get("source")
    name = data.get("name")
    if source not in ("example", "case") or not isinstance(name, str):
        return _json_error(request, 400, "err.json")
    if source == "case":
        name = ws_mod.normal_case_name(name)
    lang = data.get("lang") if data.get("lang") in i18n.LANGS else request["lang"]
    run_id = request.app["runner"].submit(t, ws_of(request, p), source, name, lang)
    return web.json_response({"id": run_id}, status=202)


async def api_runs(request):
    p = await person(request)
    t = tool_of(request)
    ws = ws_of(request, p)
    # own runs first (newest first), then the worked example's runs of unchanged loaded cases
    return web.json_response({"runs": ws.list_runs(t.key) + worked.linked_runs(request.app, ws, t.key),
                              "queue": request.app["runner"].queue_state()})


async def api_run(request):
    p = await person(request)
    t = tool_of(request)
    ws = ws_of(request, p)
    d = ws.run_path(t.key, request.match_info["run"])
    if not d.is_dir():
        out = worked.linked_result(request, ws, t.key, request.match_info["run"])
        if out is None:
            return _json_error(request, 404, "err.not_found")
        return web.json_response(out)
    out = await asyncio.get_running_loop().run_in_executor(None, runner_mod.read_run, d)
    if "markdown" in out:
        out["markdown_html"] = mdrender.render(out.pop("markdown"), table_label=_t(request, "res.table"))
    return web.json_response(out)


async def api_run_delete(request):
    p = await person(request)
    t = tool_of(request)
    ws = ws_of(request, p)
    d = ws.run_path(t.key, request.match_info["run"])
    if not d.is_dir():                        # an example run: forget the link, never touch the package
        return web.json_response({"deleted": worked.unlink_run(request.app, ws, t.key, request.match_info["run"])})
    st = runner_mod.read_run(d)["status"]
    if st.get("state") in ("queued", "running"):
        return _json_error(request, 409, "err.run_busy")
    import shutil
    shutil.rmtree(d, ignore_errors=True)
    return web.json_response({"deleted": True})


def _run_file(d: Path, name: str) -> Path | None:
    od = d / "out"
    if not od.is_dir() or "/" in name or "\\" in name or name.startswith("."):
        return None
    for p in od.iterdir():                    # only a file that is really there, by exact name
        if p.name == name and p.is_file() and not p.is_symlink():
            return p
    return None


_TYPES = {".png": "image/png", ".svg": "image/svg+xml", ".md": "text/markdown", ".json": "application/json",
          ".yaml": "application/x-yaml", ".yml": "application/x-yaml", ".csv": "text/csv", ".txt": "text/plain"}


async def api_run_file(request):
    p = await person(request)
    t = tool_of(request)
    ws = ws_of(request, p)
    d = ws.run_path(t.key, request.match_info["run"])
    if d.is_dir():
        f = _run_file(d, request.match_info["name"])
        hit = (f.name, f.read_bytes()) if f is not None else None
    else:
        hit = worked.linked_file(request, ws, t.key, request.match_info["run"], request.match_info["name"])
    if hit is None:
        return _json_error(request, 404, "err.not_found")
    fname, body = hit
    ctype = _TYPES.get(Path(fname).suffix.lower(), "application/octet-stream")
    headers = {"Cache-Control": "private, max-age=3600"}
    if ctype not in ("image/png",):
        headers["Content-Disposition"] = f'attachment; filename="{fname}"'
    if ctype == "image/svg+xml":
        headers["Content-Security-Policy"] = "default-src 'none'; style-src 'unsafe-inline'; sandbox"
    return web.Response(body=body, content_type=ctype, headers=headers)


async def api_run_download(request):
    p = await person(request)
    t = tool_of(request)
    ws = ws_of(request, p)
    d = ws.run_path(t.key, request.match_info["run"])
    if not d.is_dir():
        body = worked.linked_zip(request, ws, t.key, request.match_info["run"],
                                 _t(request, "res.zip_readme", tool=t.key, run=request.match_info["run"]))
        if body is None:
            return _json_error(request, 404, "err.not_found")
        return web.Response(body=body, content_type="application/zip", headers={
            "Content-Disposition": f'attachment; filename="c2o-{t.key}-{request.match_info["run"]}-example.zip"'})
    st = runner_mod.read_run(d)["status"]
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        case = st.get("case", "")
        src = d / "input" / case if case else None
        if src and src.is_file() and src.resolve().is_relative_to((d / "input").resolve()):
            z.write(src, f"case/{Path(case).name}")
        od = d / "out"
        if od.is_dir():
            for f in sorted(od.iterdir()):
                if f.is_file() and not f.is_symlink():
                    z.write(f, f"results/{f.name}")
        if (d / "web_result.json").is_file():
            z.write(d / "web_result.json", "results/web_result.json")
        z.writestr("README.txt", _t(request, "res.zip_readme", tool=t.key, run=d.name))
    name = f"c2o-{t.key}-{d.name}.zip"
    return web.Response(body=buf.getvalue(), content_type="application/zip",
                        headers={"Content-Disposition": f'attachment; filename="{name}"'})


async def api_admin(request):
    p = await person(request)
    if not p.instructor:
        return _json_error(request, 403, "admin.only")
    cfg = request.app["cfg"]
    u = await asyncio.get_running_loop().run_in_executor(None, ws_mod.usage, cfg.data_dir)
    return web.json_response({"usage": u, "queue": request.app["runner"].queue_state()})


# ---------------------------------------------------------------------- app
async def _purge_loop(app):
    cfg = app["cfg"]
    while True:
        try:
            stats = await asyncio.get_running_loop().run_in_executor(
                None, ws_mod.purge, cfg.data_dir, cfg.retention_h, cfg.run_retention_h, cfg.max_age_h)
            if any(stats.values()):
                log.info("retention purge: %s", stats)
        except Exception as exc:  # noqa: BLE001
            log.warning("retention purge failed: %s", exc)
        await asyncio.sleep(3600)


async def _on_startup(app):
    app["runner"] = runner_mod.Runner(app["cfg"], app["tools"])
    app["purge_task"] = asyncio.ensure_future(_purge_loop(app))


async def _on_cleanup(app):
    app["purge_task"].cancel()
    for task in list(app["runner"].tasks):
        task.cancel()


def make_app(cfg: Config | None = None, tools: dict | None = None) -> web.Application:
    cfg = cfg or Config.from_env()
    Path(cfg.data_dir).mkdir(parents=True, exist_ok=True)
    app = web.Application(middlewares=[mw], client_max_size=MAX_BODY)
    app["cfg"] = cfg
    app["tools"] = tools if tools is not None else registry.discover(cfg.only_tools)
    app["identity"] = Identity(cfg)
    app.on_startup.append(_on_startup)
    app.on_cleanup.append(_on_cleanup)
    r = app.router
    r.add_get("/", index)
    r.add_get("/healthz", healthz)
    r.add_get("/static/{name}", static)
    r.add_get("/static/viz/{name}", toolpage.static_viz)
    r.add_get("/admin", admin)
    r.add_get("/api/i18n", api_i18n)
    r.add_get("/api/me", api_me)
    r.add_delete("/api/me", api_me_delete)
    r.add_get("/api/admin/usage", api_admin)
    r.add_post("/api/yaml/parse", api_parse)
    r.add_post("/api/yaml/dump", api_dump)
    r.add_get("/api/tools", api_tools)
    r.add_get("/api/tools/{tool}", api_tool)
    r.add_post("/api/tools/{tool}/parse", api_parse)
    r.add_get("/api/tools/{tool}/examples/{ex:.+}", api_example)
    r.add_get("/api/tools/{tool}/cases", api_cases)
    r.add_get("/api/tools/{tool}/cases/{name}", api_case_get)
    r.add_put("/api/tools/{tool}/cases/{name}", api_case_put)
    r.add_delete("/api/tools/{tool}/cases/{name}", api_case_delete)
    r.add_get("/api/tools/{tool}/cases/{name}/download", api_case_download)
    r.add_post("/api/tools/{tool}/runs", api_run_start)
    r.add_get("/api/tools/{tool}/runs", api_runs)
    r.add_get("/api/tools/{tool}/runs/{run}", api_run)
    r.add_delete("/api/tools/{tool}/runs/{run}", api_run_delete)
    r.add_get("/api/tools/{tool}/runs/{run}/files/{name}", api_run_file)
    r.add_get("/api/tools/{tool}/runs/{run}/download", api_run_download)
    mission_values.add_routes(app, person, ws_of, tool_of, body_json, _json_error)   # /api/register, …/cases/{name}/register
    worked.add_routes(app)                   # /missions, /<tool>/example, /<tool>/compare, /api/missions
    r.add_get("/{tool}", tool_page)
    r.add_get("/{tool}/", _slash)
    return app


async def _slash(request):
    raise web.HTTPMovedPermanently("/" + request.match_info["tool"])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="c2o-web", description="Web front-end of the C2O engineering tools")
    ap.add_argument("--host", default=os.environ.get("C2O_WEB_HOST", "127.0.0.1"))
    ap.add_argument("--port", type=int, default=int(os.environ.get("C2O_WEB_PORT", "8100")))
    ap.add_argument("--list", action="store_true", help="list the tools found and exit")
    a = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
    cfg = Config.from_env()
    if a.list:
        for k, t in sorted(registry.discover(cfg.only_tools).items()):
            print(f"{k:14s} {t.version:8s} {len(t.examples):3d} examples  {t.cli_module}")
        return 0
    if cfg.auth == "iap-header":
        log.warning("C2O_WEB_AUTH=iap-header: the sign-in header is trusted without verification")
    if cfg.auth == "local" and a.host not in ("127.0.0.1", "localhost", "::1"):
        log.warning("C2O_WEB_AUTH=local on %s: anyone who reaches this port gets a workspace", a.host)
    app = make_app(cfg)
    log.info("c2o-web %s: %d tools on http://%s:%d/ (auth %s)", __version__, len(app["tools"]), a.host,
             a.port, cfg.auth)
    web.run_app(app, host=a.host, port=a.port, access_log=None)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
