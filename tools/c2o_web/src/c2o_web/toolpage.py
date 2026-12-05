"""The graphic parts of a tool page: where the tool sits, what it draws, and the chart library.

Kept apart from ``server.py`` so the page layout of docs/plan_2026-12/TOOLS_GRAPHIC_UI.md §2
can change without touching the routes:

* ``header(request, key, fed_links, feed_links)``: the lifecycle strip (the seven stages of the
  welcome page, this tool's stage marked), the flow strip (fed by → this tool → feeds) and
  "What you get" (the pictures this tool draws, from the catalogue ``viz.get.<tool>``);
* ``head_html()``: the chart library's CSS and script tags;
* ``static_viz``: serves ``static/viz/<file>`` from an allowlist.
"""
from __future__ import annotations

import html
from pathlib import Path

from aiohttp import web

from . import __version__, i18n

e = html.escape
VIZ_DIR = Path(__file__).resolve().parent / "static" / "viz"
VIZ_FILES = {"viz.css": "text/css", "viz.js": "text/javascript", "viz_app.js": "text/javascript"}

#: the welcome page's seven lifecycle stages (sim/tools/portal.py), in order
LIFECYCLE = ("design", "detailed", "build", "test", "launch", "operate", "review")

STAGE_KEYS = {st: f"viz.stage.{st}" for st in LIFECYCLE}

#: where each tool sits on the welcome page (docs/plan_2026-12/portal_redesign/README.md)
TOOL_STAGE = {
    **{k: "detailed" for k in ("se_trace", "struct", "fe_bridge", "thermnet", "powerbal", "adcsbud", "gnc_lab",
                                "dvbud", "orbenv", "radenv", "mmod", "sclink", "optpay", "dependability")},
    **{k: "build" for k in ("pcb", "harness", "fpga_flow", "fsw_kit", "mfg")},
    **{k: "test" for k in ("fsw_sil", "testlevels", "ait_kit")},
    "launch_if": "launch",
    **{k: "review" for k in ("review_pack", "compliance")},
}


def _t(request, key, **kw):
    return i18n.t(key, request.get("lang", "en"), **kw)


def header(request, key: str, fed_links: list[str], feed_links: list[str]) -> str:
    """Lifecycle strip, flow strip and "What you get" (links are already escaped HTML)."""
    stage = TOOL_STAGE.get(key)
    steps = []
    for n, st in enumerate(LIFECYCLE, 1):
        cur = ' aria-current="step"' if st == stage else ""
        stage_key = STAGE_KEYS[st]
        steps.append(f'<li><span class="step st-{st}"{cur}><span class="n" aria-hidden="true">{n}</span>'
                     f'{e(i18n.t(stage_key, request.get("lang", "en")))}'
                     + (f'<span class="visually-hidden"> ({e(_t(request, "viz.this_stage"))})</span>' if cur else "")
                     + "</span></li>")
    strip = (f'<ol class="lifecycle" aria-label="{e(_t(request, "viz.lifecycle"))}">{"".join(steps)}</ol>'
             if stage else "")
    title = e(_t(request, f"viz.tool.{key}")) if f"viz.tool.{key}" in i18n.catalogue("en") else e(key)

    def col(label, links, cur=False):
        if cur:
            inner = f'<div class="node cur"><strong>{title}</strong> <span class="note">{e(_t(request, "viz.this_tool"))}</span></div>'
        elif links:
            inner = "".join(f'<div class="node">{lk}</div>' for lk in links)
        else:
            inner = f'<div class="node note">{e(_t(request, "viz.none"))}</div>'
        return f'<div class="col"><span class="lbl">{e(label)}</span>{inner}</div>'

    flow = (f'<div class="flow-strip" role="group" aria-label="{e(_t(request, "viz.flow"))}">'
            + col(_t(request, "viz.fed_by"), fed_links)
            + '<span class="arrow" aria-hidden="true">→</span>'
            + col(_t(request, "viz.this_tool"), [], cur=True)
            + '<span class="arrow" aria-hidden="true">→</span>'
            + col(_t(request, "viz.feeds"), feed_links) + "</div>")
    get_key = f"viz.get.{key}"
    get = ""
    if get_key in i18n.catalogue("en"):
        items = [s.strip() for s in _t(request, get_key).split("|") if s.strip()]
        get = (f'<p class="lbl"><strong>{e(_t(request, "viz.what_you_get"))}</strong></p>'
               f'<ul class="what-you-get">{"".join(f"<li>{e(s)}</li>" for s in items)}</ul>')
    return f'<div class="tool-where">{strip}{flow}<div>{get}</div></div>'


def head_html() -> str:
    v = __version__
    return (f'<link rel="stylesheet" href="/static/viz/viz.css?v={v}">'
            f'<script src="/static/viz/viz.js?v={v}" defer></script>'
            f'<script src="/static/viz/viz_app.js?v={v}" defer></script>')


async def static_viz(request):
    name = request.match_info["name"]
    if name not in VIZ_FILES:
        raise web.HTTPNotFound()
    return web.Response(body=(VIZ_DIR / name).read_bytes(), content_type=VIZ_FILES[name],
                        headers={"Cache-Control": "public, max-age=300"})
