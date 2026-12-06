"""The worked example: a read-only mission package seen from every tool page.

Pages (server-rendered; they read without JavaScript, and the buttons that
write use worked.js):

    /missions                       the installed worked examples
    /missions/<id>                  one example's thread as a lifecycle: phases,
                                    then the steps in order and what seeded what
    /<tool>/example[?mission=<id>]  the example's case(s) for the tool, the
                                    approval record, the upstream and downstream
                                    steps, and the approved run results
    /<tool>/compare?mission=&mine=&example=[&only=diff]
                                    my case next to the example's, field by
                                    field, then the key outputs of both runs

API (JSON; writes need the X-C2O-Tools header like every other write):

    GET  /api/missions                          ids, titles, tools
    GET  /api/missions/<id>                     the thread
    GET  /api/missions/<id>/files/<path>        a file of the package (manifest only,
                                                hash checked on every read)
    GET  /api/missions/<id>/workspace           my case and run counts per tool of the thread
    POST /api/missions/<id>/load                {tool?, overwrite?} copy the example's cases
                                                into my workspace (one tool, or all)
    POST /api/missions/<id>/clear               {tool?, confirm} delete my cases and runs of
                                                one tool, or of every tool of the thread;
                                                confirm must repeat the tool key or mission id
    GET  /api/missions/<id>/compare/<tool>?mine=&example=   the comparison as JSON

The package is never written: the only writes go to the person's own
workspace through ``Workspace`` (same name rules, quota and confinement as the
case editor).

Loading a case also links it to the example's approved run (``links/<tool>.json``
in the workspace: case name, mission id, run id, SHA-256 of the text written).
While the case's text is unchanged the tool page lists that run beside the
person's own runs, served read-only from the package (``linked_runs``,
``linked_run``); once the case is edited, replaced or deleted the link no
longer matches and the run disappears from the list. Nothing is copied. Packages live in ``C2O_WEB_MISSIONS`` (default ``tools/missions``);
when there is none the pages say so and the tool pages show nothing extra.

Chart hook for the comparison: if ``c2o_web.views`` (module or package) has
``compare_charts(tool, mine, example, lang)`` it is called with the two
``read_run`` results and may return a list of chart dicts in the
``views.py`` format (series named for "mine" and "example"), drawn by
``chart.js``. Without it, or when it returns None, the page shows each run's own
charts side by side when both have them, and always the field tables.
"""
from __future__ import annotations

import hashlib
import html
import importlib
import io
import json
import logging
import os
import shutil
import zipfile
from pathlib import Path, PurePosixPath

import yaml
from aiohttp import web

from . import __version__, chain, compare, i18n, mdrender, registry
from . import runner as runner_mod
from . import workspace as ws_mod
from . import toolpage

try:                                  # c2o_core is installed beside c2o_web (Dockerfile)
    from c2o_core import mission as mission_mod
except ImportError:                   # pragma: no cover
    mission_mod = None

log = logging.getLogger("c2o_web.worked")
e = html.escape
DEFAULT_DIR = Path(__file__).resolve().parents[3] / "missions"     # tools/missions
PHASES = ("0", "A", "B", "C", "D", "E", "F")
ICONS = {"same": "=", "close": "≈", "differs": "≠", "unit": "?", "only_mine": "+", "only_example": "−"}
DECISION_ICON = {"approved": "✓", "approved_with_changes": "✓", "rejected": "✗"}


# ---------------------------------------------------------------------- the packages
class MissionStore:
    """The packages under one folder, checked once per change of their mission.yaml."""

    def __init__(self, base: Path | None):
        self.base = Path(base) if base else DEFAULT_DIR
        self._cache: dict[str, tuple[tuple, object, list]] = {}

    def _entry(self, mid: str, root: Path):
        st = (root / "mission.yaml").stat()
        key = (st.st_mtime_ns, st.st_size)
        hit = self._cache.get(mid)
        if hit and hit[0] == key:
            return hit[1], hit[2]
        m, problems = mission_mod.check(root)
        if problems:
            log.warning("mission package %s refused: %d problems, first %s", mid, len(problems), problems[0])
        self._cache[mid] = (key, m, problems)
        return m, problems

    def all(self) -> list[tuple[str, object, list]]:
        if mission_mod is None:
            return []
        out = []
        for mid, root in mission_mod.discover(self.base).items():
            try:
                m, problems = self._entry(mid, root)
            except OSError:
                continue
            out.append((mid, m, problems))
        return out

    def valid(self) -> list:
        return [m for _mid, m, _p in self.all() if m is not None]

    def get(self, mid: str):
        if mission_mod is None or not mission_mod.ID_RE.match(mid or ""):
            return None
        root = self.base / mid
        if not (root / "mission.yaml").is_file() or root.is_symlink():
            return None
        try:
            return self._entry(mid, root)[0]
        except OSError:
            return None

    def for_tool(self, tool: str, mid: str | None = None):
        """The mission to show for a tool: the one asked for, else the first with the tool."""
        if mid:
            m = self.get(mid)
            return m if m is not None and m.steps_for(tool) else None
        return next((m for m in self.valid() if m.steps_for(tool)), None)


def read_verified(m, rel: str) -> bytes:
    """A package file's bytes, refused (FileNotFoundError) unless listed and unchanged."""
    if rel not in m.manifest:
        raise FileNotFoundError(rel)
    p = m.root / rel
    if p.is_symlink() or not p.is_file():
        raise FileNotFoundError(rel)
    data = p.read_bytes()
    import hashlib
    if hashlib.sha256(data).hexdigest() != m.manifest[rel]:
        log.warning("mission %s: %s changed since the manifest was written", m.id, rel)
        raise FileNotFoundError(rel)
    return data


# ---------------------------------------------------------------------- loaded cases linked to the example's runs
def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _links_path(ws, tool: str) -> Path:
    return ws.root / "links" / f"{ws._tool(tool)}.json"


def read_links(ws, tool: str) -> dict:
    try:
        doc = json.loads(_links_path(ws, tool).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return doc if isinstance(doc, dict) else {}


def _write_links(ws, tool: str, links: dict) -> None:
    p = _links_path(ws, tool)
    if not links:
        p.unlink(missing_ok=True)
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(json.dumps(links, sort_keys=True), encoding="utf-8")
    os.replace(tmp, p)


def _step_run(m, tool: str, run_id: str, name: str):
    """The package run ``run_id`` of ``tool`` whose case is copied under ``name``, or None."""
    for st in m.steps_for(tool):
        for r in st.runs:
            if r.id == run_id and ws_mod.normal_case_name(PurePosixPath(r.case).name) == name:
                return r
    return None


def _live_links(store, ws, tool: str):
    """(name, mission, run) for each loaded case still equal to the text that was loaded."""
    for name, ln in sorted(read_links(ws, tool).items()):
        if not isinstance(ln, dict):
            continue
        m = store.get(str(ln.get("mission") or ""))
        run = _step_run(m, tool, str(ln.get("run") or ""), name) if m is not None else None
        if run is None:
            continue
        try:
            text = ws.read_case(tool, name)
        except (FileNotFoundError, ws_mod.WorkspaceError):
            continue
        if _sha(text) == ln.get("sha"):
            yield name, m, run


def linked_runs(app, ws, tool: str) -> list[dict]:
    """Run-list entries (as ``Workspace.list_runs``) for the example runs of unchanged loaded cases."""
    out = []
    for name, m, run in _live_links(app["missions"], ws, tool):
        try:
            st = json.loads(read_verified(m, f"{run.dir}/status.json"))
        except (FileNotFoundError, ValueError):
            st = {"state": "done"}
        if not isinstance(st, dict):
            st = {"state": "done"}
        try:
            res = json.loads(read_verified(m, f"{run.dir}/web_result.json"))
        except (FileNotFoundError, ValueError):
            res = {}
        st.update(id=run.id, case=name, source="worked", mission=m.id, created=int(run.id.split("-")[0]),
                  passed=res.get("passed", st.get("passed")), exit_code=res.get("exit_code", st.get("exit_code")))
        out.append(st)
    return out


def linked_run(app, ws, tool: str, run_id: str):
    """(mission, run, case name) when ``run_id`` is the example run of an unchanged loaded case."""
    for name, m, run in _live_links(app["missions"], ws, tool):
        if run.id == run_id:
            return m, run, name
    return None


def linked_result(request, ws, tool: str, run_id: str) -> dict | None:
    hit = linked_run(request.app, ws, tool, run_id)
    if hit is None:
        return None
    m, run, name = hit
    out = _run_result(m, run, request.get("lang", "en"))
    out["status"] = dict(out.get("status") or {}, case=name, source="worked", mission=m.id)
    return out


def linked_file(request, ws, tool: str, run_id: str, fname: str) -> tuple[str, bytes] | None:
    hit = linked_run(request.app, ws, tool, run_id)
    if hit is None or "/" in fname or "\\" in fname or fname.startswith("."):
        return None
    m, run, _name = hit
    try:
        return fname, read_verified(m, f"{run.dir}/out/{fname}")
    except FileNotFoundError:
        return None


def linked_zip(request, ws, tool: str, run_id: str, readme: str) -> bytes | None:
    hit = linked_run(request.app, ws, tool, run_id)
    if hit is None:
        return None
    m, run, name = hit
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(f"case/{name}", read_verified(m, run.case))
        prefix = f"{run.dir}/out/"
        for rel in sorted(m.manifest):
            if rel.startswith(prefix) and "/" not in rel[len(prefix):]:
                z.writestr(f"results/{rel[len(prefix):]}", read_verified(m, rel))
        if f"{run.dir}/web_result.json" in m.manifest:
            z.writestr("results/web_result.json", read_verified(m, f"{run.dir}/web_result.json"))
        z.writestr("README.txt", readme)
    return buf.getvalue()


def unlink_run(app, ws, tool: str, run_id: str) -> bool:
    """Forget the link that shows ``run_id`` (the person's "Delete" on an example run)."""
    links = read_links(ws, tool)
    keep = {k: v for k, v in links.items() if not (isinstance(v, dict) and v.get("run") == run_id)}
    if keep == links:
        return False
    _write_links(ws, tool, keep)
    return True


def _run_result(m, run, lang: str) -> dict:
    out = runner_mod.read_run(m.root / run.dir)
    if "markdown" in out:
        out["markdown_html"] = mdrender.render(out.pop("markdown"), table_label=i18n.t("res.table", lang))
    files = [f for f in out.get("files") or [] if f"{run.dir}/out/{f}" in m.manifest]
    if run.show:
        files = [f for f in files if f in run.show] or files
    out["files"] = files
    out["figures"] = [f for f in out.get("figures") or [] if f in files]
    return out


# ---------------------------------------------------------------------- small helpers
def _srv():
    from . import server
    return server


def _t(request, key, **kw):
    return i18n.t(key, request.get("lang", "en"), **kw)


def _bi(request, d: dict | None, fallback: str = "") -> tuple[str, str]:
    lang = request.get("lang", "en")
    if isinstance(d, dict):
        if d.get(lang):
            return str(d[lang]), lang
        if d.get("en"):
            return str(d["en"]), "en"
    return fallback, "en"


def _lang_attr(request, tl):
    return "" if tl == request.get("lang", "en") else f' lang="{tl}"'


def _tool_title(request, key: str) -> tuple[str, str]:
    t = request.app["tools"].get(key)
    if t is not None:
        return t.title(request["lang"])
    if key in chain.TOOLS:
        ti = chain.TOOLS[key][1]
        return (ti.get(request["lang"]) or ti["en"]), (request["lang"] if ti.get(request["lang"]) else "en")
    name = _t(request, f"wx.tool.{key}")         # steps recorded by the thread job (spacecdf, simconfig)
    if name != f"wx.tool.{key}":
        return name, request["lang"]
    return key, "en"


def _stage_title(request, key: str | None) -> str:
    for s in chain.STAGES:
        if s[0] == key:
            return s[1][request["lang"]]
    return ""


def _step_title(request, m, st) -> tuple[str, str]:
    if st.title:
        return _bi(request, st.title)
    t, tl = _tool_title(request, st.tool)
    return t, tl


def _step_url(m, st) -> str:
    return f"/{st.tool}/example?mission={m.id}#step-{st.id}"


def _outcome(kind: str, text: str) -> str:
    icons = {"pass": "✓", "fail": "✗", "error": "!", "busy": "…"}
    return (f'<span class="outcome {kind}"><span class="icon" aria-hidden="true">{icons.get(kind, "?")}</span>'
            f'<span>{e(text)}</span></span>')


def _decision(request, rec: dict | None) -> str:
    if not rec:
        return e(_t(request, "wx.no_approval"))
    d = rec.get("decision", "")
    kind = "fail" if d == "rejected" else "pass"
    return _outcome(kind, _t(request, f"wx.decision.{d}" if d in DECISION_ICON else "wx.decision.unknown"))


def _crumbs(request, items: list[tuple[str, str | None]]) -> str:
    lis = []
    for text, href in items:
        lis.append(f'<li><a href="{e(href)}">{e(text)}</a></li>' if href else f'<li aria-current="page">{e(text)}</li>')
    return f'<nav class="crumbs" aria-label="{e(_t(request, "nav.crumbs"))}"><ol>{"".join(lis)}</ol></nav>'


def context_html(request, m, where: str = "") -> str:
    """The mission-context slot filled for the worked-example pages."""
    title, tl = _bi(request, m.title, m.id)
    phases = sorted({s.phase for s in m.thread if s.phase}, key=PHASES.index)
    phase_txt = ", ".join(phases) if phases else "–"
    return (f'<nav id="context-bar" class="context-bar wx-context" data-slot="mission-context" '
            f'aria-label="{e(_t(request, "wx.ctx.label"))}"><dl>'
            f'<div><dt>{e(_t(request, "wx.ctx.mission"))}</dt><dd><a href="/missions/{e(m.id)}"{_lang_attr(request, tl)}>{e(title)}</a></dd></div>'
            f'<div><dt>{e(_t(request, "wx.ctx.mode"))}</dt><dd>{e(_t(request, "wx.ctx.read_only", v=m.version))}</dd></div>'
            f'<div><dt>{e(_t(request, "wx.ctx.phases"))}</dt><dd>{e(phase_txt)}</dd></div>'
            + (f'<div><dt>{e(_t(request, "wx.ctx.where"))}</dt><dd>{e(where)}</dd></div>' if where else "")
            + "</dl></nav>")


def _page(request, title, body, p, tool="", m=None, where="", scripts=("worked.js",)):
    if m is not None:
        request["context_html"] = context_html(request, m, where)
    head = f'<link rel="stylesheet" href="/static/worked.css?v={__version__}">' + toolpage.head_html() + "".join(
        f'<script src="/static/{s}?v={__version__}" defer></script>' for s in scripts)
    return web.Response(text=_srv().page(request, title, body, p, tool=tool, extra_head=head),
                        content_type="text/html")


def _table(caption: str, head: list[str], rows: list[list[str]], cls: str = "", label_id: str = "") -> str:
    """rows: already-escaped cell HTML; the first cell is a row header."""
    th = "".join(f'<th scope="col">{e(h)}</th>' for h in head)
    body = []
    for r in rows:
        cells = [f'<th scope="row" data-label="{e(head[0])}">{r[0]}</th>']
        cells += [f'<td data-label="{e(head[i + 1])}">{c}</td>' for i, c in enumerate(r[1:])]
        body.append(f"<tr>{''.join(cells)}</tr>")
    cid = f' id="{label_id}"' if label_id else ""
    return (f'<div class="table-wrap" role="region" tabindex="0" aria-label="{e(caption)}">'
            f'<table class="{cls}"><caption{cid}>{e(caption)}</caption><thead><tr>{th}</tr></thead>'
            f'<tbody>{"".join(body)}</tbody></table></div>')


def _actions(request, m, tool: str | None) -> str:
    """Load / clear buttons with the confirmation panel (worked.js)."""
    scope = tool or ""
    load = _t(request, "wx.load_tool") if tool else _t(request, "wx.load_all")
    clear = _t(request, "wx.clear_tool") if tool else _t(request, "wx.clear_all")
    confirm_word = tool or m.id
    return f"""<div class="wx-actions" data-mission="{e(m.id)}" data-tool="{e(scope)}" data-confirm="{e(confirm_word)}">
<div class="buttons">
<button type="button" class="primary" data-wx="load">{e(load)}</button>
{f'<a class="button" href="/{e(tool)}/compare?mission={e(m.id)}">{e(_t(request, "wx.compare"))}</a>' if tool else ''}
<button type="button" class="danger" data-wx="clear" aria-expanded="false" aria-controls="wx-confirm-{e(scope or 'all')}">{e(clear)}</button>
</div>
<div class="wx-confirm" id="wx-confirm-{e(scope or 'all')}" role="group" aria-labelledby="wx-confirm-h-{e(scope or 'all')}" hidden>
<h3 id="wx-confirm-h-{e(scope or 'all')}" tabindex="-1">{e(_t(request, "wx.confirm_title"))}</h3>
<p class="wx-confirm-text">{e(_t(request, "wx.confirm_text_tool" if tool else "wx.confirm_text_all"))}</p>
<p class="wx-counts" aria-live="polite"></p>
<div class="buttons"><button type="button" class="danger" data-wx="clear-yes">{e(_t(request, "wx.confirm_yes"))}</button>
<button type="button" data-wx="clear-no">{e(_t(request, "wx.confirm_no"))}</button></div>
</div>
<div class="wx-replace" role="group" hidden>
<p class="wx-replace-text"></p>
<div class="buttons"><button type="button" class="danger" data-wx="load-replace">{e(_t(request, "wx.replace_yes"))}</button>
<button type="button" data-wx="load-keep">{e(_t(request, "wx.replace_no"))}</button></div>
</div>
<p class="wx-status" tabindex="-1"></p>
<noscript><p class="notice">{e(_t(request, "wx.noscript"))}</p></noscript>
</div>"""


def _no_package(request, p, title: str, extra: str = ""):
    body = (_crumbs(request, [(_t(request, "nav.all_tools"), "/"), (title, None)])
            + f'<h1>{e(title)}</h1><p class="notice">{e(_t(request, "wx.none"))}</p>{extra}')
    resp = _page(request, title, body, p, scripts=())
    resp.set_status(404)
    return resp


# ---------------------------------------------------------------------- pages
async def missions_page(request):
    p = await _srv().person(request)
    title = _t(request, "wx.missions_title")
    rows = []
    bad = []
    for mid, m, problems in request.app["missions"].all():
        if m is None:
            bad.append((mid, problems))
            continue
        t, tl = _bi(request, m.title, m.id)
        d, dl = _bi(request, m.description)
        first = {}                                # each tool once, linked to its first step
        for s in m.thread:
            first.setdefault(s.tool, s)
        tools = ", ".join(
            (f'<a href="{e(_step_url(m, s))}">{e(_tool_title(request, s.tool)[0])}</a>' if s.tool in request.app["tools"]
             else f'<a href="/missions/{e(mid)}#s-{e(s.id)}">{e(_tool_title(request, s.tool)[0])}</a>')
            for s in first.values())
        rows.append(f'<li class="wx-card"><h2><a href="/missions/{e(mid)}"{_lang_attr(request, tl)}>{e(t)}</a></h2>'
                    f'<p{_lang_attr(request, dl)}>{e(d)}</p><p>{e(_t(request, "wx.thread_tools"))} {tools}</p></li>')
    body = _crumbs(request, [(_t(request, "nav.all_tools"), "/"), (title, None)]) + f"<h1>{e(title)}</h1>"
    body += f'<p class="lead">{e(_t(request, "wx.missions_lead"))}</p>'
    body += f'<ul class="wx-cards">{"".join(rows)}</ul>' if rows else f'<p class="notice">{e(_t(request, "wx.none"))}</p>'
    if bad and p.instructor:
        items = "".join(f'<li><code>{e(mid)}</code>: ' + "; ".join(
            e(f"{x['code']} {x.get('where', '')} {x.get('detail', '')}".strip()) for x in probs[:8]) + "</li>"
            for mid, probs in bad)
        body += f'<h2>{e(_t(request, "wx.refused"))}</h2><ul class="problems">{items}</ul>'
    return _page(request, title, body, p, scripts=())


def _phase_rail(request, m) -> str:
    lis = []
    for ph in PHASES:
        steps = [s for s in m.thread if s.phase == ph]
        name = _t(request, f"wx.phase.{ph}")
        if steps:
            chips = "".join(f'<li><a href="#s-{e(s.id)}">{e(_step_title(request, m, s)[0])}</a></li>' for s in steps)
            lis.append(f'<li class="wx-phase has"><span class="wx-ph">{e(ph)}</span> <span class="wx-ph-name">{e(name)}</span>'
                       f'<ul>{chips}</ul></li>')
        else:
            lis.append(f'<li class="wx-phase"><span class="wx-ph">{e(ph)}</span> <span class="wx-ph-name">{e(name)}</span>'
                       f'<p class="note">{e(_t(request, "wx.phase_empty"))}</p></li>')
    no_phase = [s for s in m.thread if not s.phase]
    extra = ""
    if no_phase and len(no_phase) == len(m.thread):
        return ""
    if no_phase:
        extra = (f'<p class="note">{e(_t(request, "wx.no_phase"))} '
                 + ", ".join(f'<a href="#s-{e(s.id)}">{e(_step_title(request, m, s)[0])}</a>' for s in no_phase) + "</p>")
    return (f'<section aria-labelledby="h-phases"><h2 id="h-phases">{e(_t(request, "wx.phases"))}</h2>'
            f'<ol class="wx-rail">{"".join(lis)}</ol>{extra}</section>')


def _seed_list(request, m, st, compact=False) -> str:
    if not st.seeded_from:
        return f'<p class="note">{e(_t(request, "wx.seed_none"))}</p>'
    items = []
    for s in st.seeded_from:
        if s.get("step"):
            up = m.step(s["step"])
            src = (f'<a href="{e(_step_url(m, up))}">{e(_step_title(request, m, up)[0])}</a>' if up else e(s["step"]))
        else:
            src = e(_t(request, f"wx.source.{s.get('source')}"))
        parts = [src]
        if s.get("output") is not None:
            parts.append(f'<code>{e(str(s["output"]))}</code>')
        if s.get("value") is not None:
            parts.append(f'= <span class="mono">{e(str(s["value"]))}{(" " + e(str(s["unit"]))) if s.get("unit") else ""}</span>')
        if s.get("into") and not compact:
            parts.append(f'{e(_t(request, "wx.seed_into"))} <code>{e(str(s["into"]))}</code>')
        items.append(f"<li>{' '.join(parts)}</li>")
    return f'<ul class="wx-seeds">{"".join(items)}</ul>'


async def mission_page(request):
    p = await _srv().person(request)
    m = request.app["missions"].get(request.match_info["mid"])
    if m is None:
        return _no_package(request, p, _t(request, "wx.missions_title"))
    title, tl = _bi(request, m.title, m.id)
    desc, dl = _bi(request, m.description)
    meta = [f'<dt>{e(_t(request, "wx.version"))}</dt><dd>{m.version}</dd>']
    if m.spacecraft:
        meta.append(f'<dt>{e(_t(request, "wx.spacecraft"))}</dt><dd>{e(m.spacecraft)}</dd>')
    if m.built:
        meta.append(f'<dt>{e(_t(request, "wx.built"))}</dt><dd>{e(m.built)}</dd>')
    steps = []
    for i, st in enumerate(m.thread, 1):
        stt, stl = _step_title(request, m, st)
        tt, ttl = _tool_title(request, st.tool)
        installed = st.tool in request.app["tools"]
        down = [m.step(d) for d in m.downstream(st.id)]
        feeds = (", ".join(f'<a href="#s-{e(d.id)}">{e(_step_title(request, m, d)[0])}</a>' for d in down)
                 if down else e(_t(request, "wx.feeds_none")))
        links = (f'<a href="{e(_step_url(m, st))}">{e(_t(request, "wx.view"))}<span class="visually-hidden"> {e(stt)}</span></a>'
                 f' · <a href="/{e(st.tool)}/compare?mission={e(m.id)}">{e(_t(request, "wx.compare_short"))}'
                 f'<span class="visually-hidden"> {e(stt)}</span></a>') if installed else \
            f'<span class="note">{e(_t(request, "index.not_installed"))}</span>'
        tags = []
        if st.stage:
            tags.append(e(_stage_title(request, st.stage) or st.stage))
        if st.phase:
            tags.append(e(_t(request, "wx.phase_n", n=st.phase)))
        steps.append(
            f'<li class="wx-step" id="s-{e(st.id)}"><div class="wx-step-head"><span class="wx-n" aria-hidden="true">{i}</span>'
            f'<h3><span class="visually-hidden">{e(_t(request, "wx.step_n", n=i))} </span>'
            f'<span{_lang_attr(request, stl)}>{e(stt)}</span></h3>'
            f'<p class="wx-tags"><span{_lang_attr(request, ttl)}>{e(tt)}</span>'
            + (f' <code>c2o-{e(st.tool)}</code>' if installed else "")
            + ''
            + (" · " + " · ".join(tags) if tags else "") + "</p></div>"
            f'<dl class="wx-dl"><dt>{e(_t(request, "wx.seeded_from"))}</dt><dd>{_seed_list(request, m, st, compact=True)}</dd>'
            f'<dt>{e(_t(request, "wx.feeds"))}</dt><dd>{feeds}</dd>'
            f'<dt>{e(_t(request, "wx.approval"))}</dt><dd>{_decision(request, st.approval)}'
            + (f' <code>{e(str(st.approval.get("id", "")))}</code>' if st.approval else "") + "</dd>"
            f'<dt>{e(_t(request, "wx.cases"))}</dt><dd>' + ", ".join(f'<code>{e(PurePosixPath(c).name)}</code>' for c in st.cases)
            + "</dd>" + _notes_dd(request, st) + _actions_dd(request, st, compact=True)
            + f'</dl><p class="wx-links">{links}</p></li>')
    body = (_crumbs(request, [(_t(request, "nav.all_tools"), "/"), (_t(request, "wx.missions_title"), "/missions"),
                              (title, None)])
            + f'<h1{_lang_attr(request, tl)}>{e(title)}</h1><p class="lead"{_lang_attr(request, dl)}>{e(desc)}</p>'
            + f'<dl class="stats">{"".join(meta)}</dl>'
            + f'<p>{e(_t(request, "wx.mission_help"))}</p>'
            + f'<section aria-labelledby="h-ws"><h2 id="h-ws">{e(_t(request, "wx.my_workspace"))}</h2>'
            + f'<p>{e(_t(request, "wx.ws_help_all"))}</p>{_actions(request, m, None)}</section>'
            + _phase_rail(request, m)
            + f'<section aria-labelledby="h-thread"><h2 id="h-thread">{e(_t(request, "wx.thread"))}</h2>'
            + f'<p>{e(_t(request, "wx.thread_help"))}</p><ol class="wx-thread">{"".join(steps)}</ol></section>')
    return _page(request, title, body, p, m=m)


def _approval_block(request, st) -> str:
    rec = st.approval
    if not rec:
        return f'<p>{e(_t(request, "wx.no_approval"))}</p>'
    rows = [(_t(request, "wx.ap.decision"), _decision(request, rec)),
            (_t(request, "wx.ap.id"), f'<code>{e(str(rec.get("id", "")))}</code>')]
    for k in ("ci", "baseline", "version", "phase", "element"):
        if rec.get(k) is not None:
            rows.append((_t(request, f"wx.ap.{k}"), e(str(rec[k]))))
    by = "".join(f'<li>{e(str(d.get("person") or ""))}{" · " if d.get("person") and (d.get("seat") or d.get("role")) else ""}'
                 f'{e(" · ".join(str(d[k]) for k in ("seat", "role") if d.get(k)))} · <time>{e(str(d.get("at", "")))}</time></li>'
                 for d in rec.get("decided_by") or [])
    rows.append((_t(request, "wx.ap.decided_by"), f"<ul>{by}</ul>"))
    rows.append((_t(request, "wx.ap.rationale"), f'<span lang="en">{e(str(rec.get("rationale", "")))}</span>'))
    if rec.get("changes"):
        ch = "".join(f'<li><code>{e(str(c.get("key")))}</code>: {e(str(c.get("proposed")))} → {e(str(c.get("approved")))}</li>'
                     for c in rec["changes"] if isinstance(c, dict))
        rows.append((_t(request, "wx.ap.changes"), f"<ul>{ch}</ul>"))
    if rec.get("evidence"):
        ev = "".join(f'<li class="mono">{e(", ".join(f"{k} {v}" for k, v in x.items()))}</li>'
                     for x in rec["evidence"] if isinstance(x, dict))
        rows.append((_t(request, "wx.ap.evidence"), f"<ul>{ev}</ul>"))
    rows.append((_t(request, "wx.ap.content"), f'<code>{e(str(rec.get("content_sha", ""))[:16])}…</code> '
                 + _outcome("pass", _t(request, "wx.ap.content_ok"))))
    if st.approval_file:
        rows.append((_t(request, "wx.ap.file"), f'<code>{e(st.approval_file)}</code>'))
    return ('<dl class="wx-dl">' + "".join(f"<dt>{e(k)}</dt><dd>{v}</dd>" for k, v in rows)
            + _actions_dd(request, st) + _notes_dd(request, st) + "</dl>")


def _notes_dd(request, st) -> str:
    """The step's notes (how it was run, platform notes), in the page language."""
    if not getattr(st, "notes", None):
        return ""
    t, tl = _bi(request, st.notes)
    return f'<dt>{e(_t(request, "wx.notes"))}</dt><dd class="wx-notes"{_lang_attr(request, tl)}>{e(t)}</dd>'


def _actions_dd(request, st, compact: bool = False) -> str:
    """The approval's actions: id, text, owner and due gate (WORKFLOW 3.4); compact gives ids and gates only."""
    acts = [a for a in ((st.approval or {}).get("actions") or []) if isinstance(a, dict)]
    if not acts:
        return ""
    if compact:
        items = ", ".join(f'<span class="mono">{e(str(a.get("id", "")))}</span> ({e(_t(request, "wx.ap.due_short", g=str(a.get("due", "–"))))})'
                          for a in acts)
        return f'<dt>{e(_t(request, "wx.ap.actions"))}</dt><dd>{items}</dd>'
    lis = []
    for a in acts:
        txt = a.get("text")
        t, tl = _bi(request, txt) if isinstance(txt, dict) else (str(txt or ""), "en")
        meta = _t(request, "wx.ap.owner_due", owner=str(a.get("owner", "")), g=str(a.get("due", "–")))
        if a.get("assigned"):
            meta += " · " + _t(request, "wx.ap.assigned")
        if a.get("merges"):
            meta += " · " + _t(request, "wx.ap.merges", ids=", ".join(str(x) for x in a["merges"]))
        lis.append(f'<li><span class="mono">{e(str(a.get("id", "")))}</span> <span{_lang_attr(request, tl)}>{e(t)}</span>'
                   f' <span class="note">({e(meta)})</span></li>')
    return f'<dt>{e(_t(request, "wx.ap.actions"))}</dt><dd><ul class="wx-acts">{"".join(lis)}</ul></dd>'


def _result_block(request, m, run, res: dict) -> str:
    files_url = f"/api/missions/{m.id}/files/{run.dir}/out/"
    st = res.get("status") or {}
    checks = res.get("checks") or []
    failed = [c for c in checks if not c.get("passed")]
    if res.get("error"):
        kind, word = "error", _t(request, "run.failed")
    elif res.get("passed") is False or failed or res.get("exit_code") == 1:
        kind, word = "fail", _t(request, "run.not_passed")
    else:
        kind, word = "pass", _t(request, "run.passed")
    parts = [f'<div class="summary-box {kind}"><p>{_outcome(kind, word)}</p>']
    if checks:
        parts.append(f'<p>{e(_t(request, "wx.checks_count", n=len(checks) - len(failed), total=len(checks)))}</p>')
    if res.get("error"):
        parts.append(f'<p lang="en">{e(str(res["error"]))}</p>')
    parts.append(f'<p class="note">{e(_t(request, "wx.run_id", id=run.id))}'
                 + (f' · {e(_t(request, "wx.run_lang", language=st.get("lang")))}' if st.get("lang") else "") + "</p></div>")
    viz = res.get("viz") or {}
    if viz.get("panels") or viz.get("verdicts"):     # the graphic view, drawn by static/viz (viz_app.js)
        parts.append(f'<div class="wx-viz-run" data-viz-run="{e(json.dumps(viz))}"></div>')
    if checks:
        rows = [[e(str(c.get("name", ""))),
                 _outcome("pass" if c.get("passed") else "fail", _t(request, "res.pass" if c.get("passed") else "res.fail")),
                 e(str(c.get("detail", "")))] for c in checks]
        parts.append(_table(_t(request, "res.checks"), [_t(request, "res.check"), _t(request, "res.result"),
                                                         _t(request, "res.detail")], rows))
    nums = res.get("numbers") or {}
    if nums.get("rows"):
        head = nums["head"]
        rows = [[e(r[0])] + [f'<span class="mono">{e(c)}</span>' for c in r[1:len(head)]] for r in nums["rows"]]
        parts.append(_table(_t(request, "res.numbers"), head, rows))
    view = res.get("view") or {}
    if view.get("charts") and not (viz.get("panels") or viz.get("verdicts")):
        parts.append(f'<div class="wx-charts" data-charts="{e(json.dumps(view["charts"]))}"></div>')
    for f in res.get("figures") or []:
        parts.append(f'<figure class="png"><img src="{e(files_url + f)}" alt="{e(_t(request, "res.figure_alt", name=f))}">'
                     f'<figcaption class="mono">{e(f)}</figcaption></figure>')
    if res.get("markdown_html"):
        parts.append(f'<details><summary>{e(_t(request, "res.full"))}</summary>'
                     f'<div class="result-md" lang="{e(st.get("lang") or "en")}">{res["markdown_html"]}</div></details>')
    others = [f for f in res.get("files") or [] if f not in (res.get("figures") or [])]
    if others:
        parts.append(f'<h4>{e(_t(request, "res.files"))}</h4><ul>' + "".join(
            f'<li><a class="mono" href="{e(files_url + f)}" download>{e(f)}</a></li>' for f in others) + "</ul>")
    return "".join(parts)


async def example_page(request):
    p = await _srv().person(request)
    key = request.match_info["tool"]
    if key not in request.app["tools"]:
        raise web.HTTPNotFound()
    tt, ttl = _tool_title(request, key)
    m = request.app["missions"].for_tool(key, request.query.get("mission"))
    title = _t(request, "wx.example_title", tool=tt)
    if m is None:
        return _no_package(request, p, title,
                           f'<p><a href="/{e(key)}">{e(_t(request, "wx.back_tool", tool=tt))}</a></p>')
    mt, mtl = _bi(request, m.title, m.id)
    parts = [_crumbs(request, [(_t(request, "nav.all_tools"), "/"), (tt, f"/{key}"), (_t(request, "wx.worked_example"), None)]),
             f"<h1>{e(title)}</h1>",
             f'<p class="lead">{e(_t(request, "wx.example_lead"))} <a href="/missions/{e(m.id)}"{_lang_attr(request, mtl)}>{e(mt)}</a>.</p>',
             f'<p>{e(_t(request, "wx.read_only_help"))}</p>',
             f'<section aria-labelledby="h-ws"><h2 id="h-ws">{e(_t(request, "wx.my_workspace"))}</h2>'
             f'<p>{e(_t(request, "wx.ws_help_tool"))}</p>{_actions(request, m, key)}'
             f'<p><a href="/{e(key)}">{e(_t(request, "wx.back_tool", tool=tt))}</a></p></section>']
    steps = m.steps_for(key)
    for st in steps:
        stt, stl = _step_title(request, m, st)
        idx = m.thread.index(st) + 1
        down = [m.step(d) for d in m.downstream(st.id)]
        parts.append(f'<section class="wx-step-view" id="step-{e(st.id)}" aria-labelledby="h-step-{e(st.id)}">'
                     f'<h2 id="h-step-{e(st.id)}">{e(_t(request, "wx.step_n", n=idx))} <span{_lang_attr(request, stl)}>{e(stt)}</span></h2>')
        tags = [e(_stage_title(request, st.stage))] if st.stage else []
        if st.phase:
            tags.append(e(_t(request, "wx.phase_n", n=st.phase)))
        if tags:
            parts.append(f'<p class="wx-tags">{" · ".join(tags)}</p>')
        parts.append(f'<h3>{e(_t(request, "wx.where_thread"))}</h3><dl class="wx-dl">'
                     f'<dt>{e(_t(request, "wx.seeded_from"))}</dt><dd>{_seed_list(request, m, st)}</dd>'
                     f'<dt>{e(_t(request, "wx.feeds"))}</dt><dd>'
                     + (", ".join(f'<a href="{e(_step_url(m, d))}">{e(_step_title(request, m, d)[0])}</a>' for d in down)
                        if down else e(_t(request, "wx.feeds_none")))
                     + f'</dd></dl><p><a href="/missions/{e(m.id)}#s-{e(st.id)}">{e(_t(request, "wx.see_thread"))}</a></p>')
        parts.append(f'<h3>{e(_t(request, "wx.cases"))}</h3>')
        for c in st.cases:
            name = PurePosixPath(c).name
            try:
                text = read_verified(m, c).decode("utf-8")
            except (FileNotFoundError, UnicodeDecodeError):
                text = None
            if text is None:
                parts.append(f'<p class="notice">{e(_t(request, "wx.file_changed", name=name))}</p>')
                continue
            parts.append(f'<h4 class="mono">{e(name)}</h4>'
                         f'<pre class="code wx-yaml" tabindex="0" aria-label="{e(_t(request, "wx.case_text", name=name))}">{e(text)}</pre>'
                         f'<p><a class="button" href="/api/missions/{e(m.id)}/files/{e(c)}" download="{e(name)}">'
                         f'{e(_t(request, "btn.download"))}<span class="visually-hidden"> {e(name)}</span></a></p>')
        parts.append(f'<h3>{e(_t(request, "wx.approval"))}</h3>{_approval_block(request, st)}')
        parts.append(f'<h3>{e(_t(request, "wx.results"))}</h3>')
        if not st.runs:
            parts.append(f'<p>{e(_t(request, "wx.no_runs"))}</p>')
        for run in st.runs:
            res = _run_result(m, run, request["lang"])
            parts.append(f'<h4>{e(_t(request, "wx.result_of", name=PurePosixPath(run.case).name))}</h4>')
            parts.append(_result_block(request, m, run, res))
        parts.append("</section>")
    return _page(request, title, "\n".join(parts), p, tool=key, m=m, where=tt,
                 scripts=("chart.js", "worked.js"))


def _hook_charts(tool: str, mine: dict | None, example: dict | None, lang: str):
    """The graphic agent's comparison charts, when c2o_web.views provides them."""
    try:
        views = importlib.import_module("c2o_web.views")
    except ImportError:
        return None
    fn = getattr(views, "compare_charts", None)
    if fn is None or mine is None or example is None:
        return None
    try:
        return fn(tool, mine, example, lang)
    except Exception as exc:  # noqa: BLE001  a view must never break the page
        log.warning("compare_charts(%s) failed: %s", tool, exc)
        return None


def _latest_run(ws, tool: str, case: str):
    for r in ws.list_runs(tool):
        if r.get("case") == case and r.get("source") == "case" and r.get("state") == "done":
            return r["id"]
    return None


def _mine_result(request, ws, tool: str, name: str):
    """(run id, read_run result) of my latest run of ``name``, else of the example run it is
    still linked to (an unchanged loaded case), else (None, None)."""
    rid = _latest_run(ws, tool, name)
    if rid:
        return rid, runner_mod.read_run(ws.run_path(tool, rid))
    for n, m, run in _live_links(request.app["missions"], ws, tool):
        if n == name:
            return run.id, _run_result(m, run, request.get("lang", "en"))
    return None, None


def comparison(request, m, tool: str, mine_name: str | None, ex_path: str | None) -> dict:
    """Everything the compare page and API show. Reads only the person's own workspace."""
    p = request["person"]
    ws = _srv().ws_of(request, p)
    steps = m.steps_for(tool)
    ex_cases = [c for st in steps for c in st.cases]
    mine_cases = [c["name"] for c in ws.list_cases(tool)]
    if ex_path not in ex_cases:
        ex_path = None
    if mine_name not in mine_cases:
        mine_name = None
    if mine_name is None and mine_cases:
        names = {PurePosixPath(c).name: c for c in ex_cases}
        ran = {PurePosixPath(r.case).name for st in steps for r in st.runs}     # not a sibling data file
        mine_name = next((n for n in mine_cases if n in ran),
                         next((n for n in mine_cases if n in names), mine_cases[0]))
    if ex_path is None and ex_cases:
        ex_path = next((c for c in ex_cases if PurePosixPath(c).name == mine_name), ex_cases[0])
    out = {"mission": m.id, "tool": tool, "mine": mine_name, "example": ex_path, "mine_cases": mine_cases,
           "example_cases": ex_cases, "rel_tol": m.rel_tol, "abs_tol": m.abs_tol}
    if ex_path is None:
        return out
    ex_text = read_verified(m, ex_path).decode("utf-8")
    out["example_yaml"] = ex_text
    ex_run = next((r for st in steps for r in st.runs if r.case == ex_path), None)
    ex_res = _run_result(m, ex_run, request["lang"]) if ex_run else None
    out["example_run"] = ex_run.id if ex_run else None
    if mine_name is None:
        return out
    mine_text = ws.read_case(tool, mine_name)
    out["mine_yaml"] = mine_text
    try:
        mine_doc = yaml.safe_load(mine_text)
    except yaml.YAMLError:
        mine_doc = None
        out["mine_unreadable"] = True
    out["inputs"] = compare.diff_docs(mine_doc, yaml.safe_load(ex_text), m.rel_tol, m.abs_tol)
    rid, mine_res = _mine_result(request, ws, tool, mine_name)
    out["mine_run"] = rid
    if mine_res is not None and ex_res is not None:
        out["outputs"] = compare.diff_outputs(mine_res, ex_res, m.rel_tol, m.abs_tol)
        out["checks"] = compare.diff_checks(mine_res, ex_res)
        if mine_res.get("viz") and ex_res.get("viz"):     # the graphic view, drawn by static/viz
            out["viz"] = {"mine": mine_res["viz"], "example": ex_res["viz"]}
        hooked = _hook_charts(tool, mine_res, ex_res, request["lang"])
        if hooked:
            out["charts"] = {"overlay": hooked}
        elif (mine_res.get("view") or {}).get("charts") and (ex_res.get("view") or {}).get("charts"):
            out["charts"] = {"mine": mine_res["view"]["charts"], "example": ex_res["view"]["charts"]}
    return out


def _diff_table(request, rows: list[dict], caption: str, only_diff: bool, first_col: str) -> str:
    head = [first_col, _t(request, "wx.cmp.mine"), _t(request, "wx.cmp.example"), _t(request, "wx.cmp.delta"),
            _t(request, "wx.cmp.result")]
    out = []
    for r in rows:
        if only_diff and r["status"] in ("same", "close"):
            continue
        delta = ""
        if r.get("delta") is not None:
            delta = f'{r["delta"]:+.4g}{(" " + r["unit"]) if r.get("unit") else ""}'
            if r.get("rel") is not None and r["rel"] != 0:
                delta += f' ({100 * r["rel"]:+.2g} %)'
            if r.get("converted_from"):
                delta += " · " + _t(request, "viz.cmp.converted", u=r["converted_from"], to=r.get("unit", ""))

        def cell(v):
            if v is None:
                return f'<span class="note">{e(_t(request, "wx.cmp.absent"))}</span>'
            if isinstance(v, bool):
                return e(_t(request, "res.pass" if v else "res.fail"))
            return f'<span class="mono">{e(str(v))}</span>'
        st = r["status"]
        out.append([f'<code>{e(r["path"])}</code>', cell(r.get("mine")), cell(r.get("example")),
                    f'<span class="mono">{e(delta)}</span>',
                    f'<span class="wx-st {e(st)}"><span class="icon" aria-hidden="true">{ICONS[st]}</span> '
                    f'{e(_t(request, f"wx.st.{st}"))}</span>'])
    if not out:
        return f'<p>{e(_t(request, "wx.cmp.no_diff"))}</p>'
    return _table(caption, head, out, cls="wx-diff")


def _counts_line(request, rows) -> str:
    c = compare.counts(rows)
    items = "".join(f'<li><span class="wx-st {k}"><span class="icon" aria-hidden="true">{ICONS[k]}</span> '
                    f'{e(_t(request, f"wx.st.{k}"))}</span>: {n}</li>' for k, n in c.items() if n)
    return f'<ul class="wx-counts-list">{items}</ul>'


async def compare_page(request):
    p = await _srv().person(request)
    key = request.match_info["tool"]
    if key not in request.app["tools"]:
        raise web.HTTPNotFound()
    tt, _ttl = _tool_title(request, key)
    m = request.app["missions"].for_tool(key, request.query.get("mission"))
    title = _t(request, "wx.cmp.title", tool=tt)
    if m is None:
        return _no_package(request, p, title, f'<p><a href="/{e(key)}">{e(_t(request, "wx.back_tool", tool=tt))}</a></p>')
    mine_q = request.query.get("mine")
    try:
        mine_q = ws_mod.normal_case_name(mine_q) if mine_q else None
    except ws_mod.WorkspaceError:
        mine_q = None
    only = request.query.get("only") == "diff"
    c = comparison(request, m, key, mine_q, request.query.get("example"))
    parts = [_crumbs(request, [(_t(request, "nav.all_tools"), "/"), (tt, f"/{key}"),
                               (_t(request, "wx.worked_example"), f"/{key}/example?mission={m.id}"),
                               (_t(request, "wx.cmp.crumb"), None)]),
             f"<h1>{e(title)}</h1>",
             f'<p class="lead">{e(_t(request, "wx.cmp.lead"))}</p>']
    # the chooser: a plain GET form
    def opts(values, sel, label_fn):
        return "".join(f'<option value="{e(v)}"{" selected" if v == sel else ""}>{e(label_fn(v))}</option>' for v in values)
    if c["mine_cases"]:
        mine_sel = (f'<div class="field"><label for="cmp-mine">{e(_t(request, "wx.cmp.pick_mine"))}</label>'
                    f'<select id="cmp-mine" name="mine">{opts(c["mine_cases"], c["mine"], str)}</select></div>')
    else:
        mine_sel = ""
    parts.append(f'<form class="wx-pick" method="get" action="/{e(key)}/compare">'
                 f'<input type="hidden" name="mission" value="{e(m.id)}">{mine_sel}'
                 f'<div class="field"><label for="cmp-ex">{e(_t(request, "wx.cmp.pick_example"))}</label>'
                 f'<select id="cmp-ex" name="example">{opts(c["example_cases"], c["example"], lambda v: PurePosixPath(v).name)}</select></div>'
                 f'<div class="field wx-check"><input type="checkbox" id="cmp-only" name="only" value="diff"{" checked" if only else ""}>'
                 f'<label for="cmp-only">{e(_t(request, "wx.cmp.only_diff"))}</label></div>'
                 f'<p><button type="submit" class="primary">{e(_t(request, "wx.cmp.go"))}</button></p></form>')
    parts.append(f'<p class="note">{e(_t(request, "wx.cmp.tolerance", pct=f"{100 * m.rel_tol:g}"))}</p>')
    if not c["mine_cases"]:
        parts.append(f'<div class="notice"><p>{e(_t(request, "wx.cmp.no_mine"))}</p></div>'
                     f'<section aria-labelledby="h-ws"><h2 id="h-ws">{e(_t(request, "wx.my_workspace"))}</h2>'
                     f'{_actions(request, m, key)}</section>')
    if c.get("example_yaml") is not None:
        mine_name = c.get("mine") or "–"
        ex_name = PurePosixPath(c["example"]).name
        mine_pre = (f'<pre class="code wx-yaml" tabindex="0" aria-label="{e(_t(request, "wx.case_text", name=mine_name))}">'
                    f'{e(c["mine_yaml"])}</pre>') if c.get("mine_yaml") is not None else \
            f'<p>{e(_t(request, "wx.cmp.no_mine_short"))}</p>'
        parts.append(f'<section aria-labelledby="h-side"><h2 id="h-side">{e(_t(request, "wx.cmp.side"))}</h2>'
                     f'<div class="wx-pair"><section aria-labelledby="h-pm"><h3 id="h-pm">{e(_t(request, "wx.cmp.mine_case", name=mine_name))}</h3>{mine_pre}'
                     f'<p><a href="/{e(key)}">{e(_t(request, "wx.cmp.edit_mine"))}</a></p></section>'
                     f'<section aria-labelledby="h-pe"><h3 id="h-pe">{e(_t(request, "wx.cmp.example_case", name=ex_name))}</h3>'
                     f'<pre class="code wx-yaml" tabindex="0" aria-label="{e(_t(request, "wx.case_text", name=ex_name))}">{e(c["example_yaml"])}</pre>'
                     f'<p><a href="/{e(key)}/example?mission={e(m.id)}">{e(_t(request, "wx.cmp.see_example"))}</a></p></section></div></section>')
    if "inputs" in c:
        parts.append(f'<section aria-labelledby="h-in"><h2 id="h-in">{e(_t(request, "wx.cmp.inputs"))}</h2>')
        if c.get("mine_unreadable"):
            parts.append(f'<p class="notice">{e(_t(request, "err.yaml"))}</p>')
        parts.append(_counts_line(request, c["inputs"]))
        parts.append(_diff_table(request, c["inputs"], _t(request, "wx.cmp.inputs"), only, _t(request, "wx.cmp.field")))
        parts.append("</section>")
        parts.append(f'<section aria-labelledby="h-out"><h2 id="h-out">{e(_t(request, "wx.cmp.outputs"))}</h2>')
        if not c.get("example_run"):
            parts.append(f'<p>{e(_t(request, "wx.cmp.no_example_run"))}</p>')
        elif not c.get("mine_run"):
            parts.append(f'<p>{e(_t(request, "wx.cmp.no_mine_run", name=c["mine"]))} '
                         f'<a href="/{e(key)}">{e(_t(request, "wx.cmp.go_run"))}</a></p>')
        else:
            key = "wx.cmp.runs_linked" if c["mine_run"] == c["example_run"] else "wx.cmp.runs"
            parts.append(f'<p class="note">{e(_t(request, key, mine=c["mine_run"], example=c["example_run"]))}</p>')
            if c.get("viz"):
                labels = {"mine": _t(request, "wx.cmp.mine"), "example": _t(request, "wx.cmp.example")}
                parts.append(f'<div class="wx-viz" data-viz-mine="{e(json.dumps(c["viz"]["mine"]))}" '
                             f'data-viz-example="{e(json.dumps(c["viz"]["example"]))}" data-viz-labels="{e(json.dumps(labels))}"></div>')
            parts.append(_counts_line(request, c.get("outputs", [])))
            parts.append(_diff_table(request, c.get("outputs", []), _t(request, "wx.cmp.outputs"), only,
                                     _t(request, "wx.cmp.output")))
            if c.get("checks"):
                parts.append(_diff_table(request, c["checks"], _t(request, "res.checks"), only, _t(request, "res.check")))
            ch = None if c.get("viz") else c.get("charts")
            if ch and ch.get("overlay"):
                parts.append(f'<div class="wx-charts" data-charts="{e(json.dumps(ch["overlay"]))}"></div>')
            elif ch:
                parts.append(f'<div class="wx-pair"><section aria-labelledby="h-cm"><h3 id="h-cm">{e(_t(request, "wx.cmp.mine"))}</h3>'
                             f'<div class="wx-charts" data-charts="{e(json.dumps(ch["mine"]))}"></div></section>'
                             f'<section aria-labelledby="h-ce"><h3 id="h-ce">{e(_t(request, "wx.cmp.example"))}</h3>'
                             f'<div class="wx-charts" data-charts="{e(json.dumps(ch["example"]))}"></div></section></div>')
        parts.append("</section>")
    return _page(request, title, "\n".join(parts), p, tool=key, m=m, where=tt, scripts=("chart.js", "worked.js"))


def tool_section(request, key: str) -> str:
    """The short "Worked example" block on a tool's own page (empty when there is none)."""
    store = request.app.get("missions")
    m = store.for_tool(key) if store is not None else None
    if m is None:
        return ""
    mt, mtl = _bi(request, m.title, m.id)
    return (f'<section aria-labelledby="h-wx" class="wx-tool"><h2 id="h-wx">{e(_t(request, "wx.worked_example"))}</h2>'
            f'<p>{e(_t(request, "wx.tool_blurb"))} <a href="/missions/{e(m.id)}"{_lang_attr(request, mtl)}>{e(mt)}</a>.</p>'
            f'<p class="buttons"><a class="button" href="/{e(key)}/example?mission={e(m.id)}">{e(_t(request, "wx.view_example"))}</a>'
            f'<a class="button" href="/{e(key)}/compare?mission={e(m.id)}">{e(_t(request, "wx.compare"))}</a></p></section>')


# ---------------------------------------------------------------------- API
def _mission_json(request, m) -> dict:
    return {"id": m.id, "version": m.version, "title": m.title, "description": m.description,
            "spacecraft": m.spacecraft, "built": m.built, "tools": m.tools,
            "compare": {"rel_tol": m.rel_tol, "abs_tol": m.abs_tol},
            "thread": [{"id": s.id, "tool": s.tool, "stage": s.stage, "phase": s.phase, "title": s.title,
                        "cases": s.cases, "seeded_from": s.seeded_from, "upstream": s.upstream,
                        "downstream": m.downstream(s.id),
                        "approval": s.approval, "runs": [{"id": r.id, "case": r.case} for r in s.runs],
                        "installed": s.tool in request.app["tools"]} for s in m.thread]}


def _mission_or_404(request):
    m = request.app["missions"].get(request.match_info["mid"])
    if m is None:
        raise web.HTTPNotFound(text=json.dumps({"error": "wx.err.no_mission",
                                                "message": _t(request, "wx.err.no_mission")}),
                               content_type="application/json")
    return m


async def api_missions(request):
    await _srv().person(request)
    return web.json_response({"missions": [{"id": m.id, "title": m.title, "version": m.version, "tools": m.tools}
                                           for m in request.app["missions"].valid()]})


async def api_mission(request):
    await _srv().person(request)
    return web.json_response(_mission_json(request, _mission_or_404(request)))


_TYPES = {".png": "image/png", ".svg": "image/svg+xml", ".md": "text/markdown", ".json": "application/json",
          ".yaml": "application/x-yaml", ".yml": "application/x-yaml", ".csv": "text/csv", ".txt": "text/plain"}


async def api_file(request):
    await _srv().person(request)
    m = _mission_or_404(request)
    rel = request.match_info["path"]
    data = read_verified(m, rel)          # manifest-listed and unchanged, else 404
    ext = PurePosixPath(rel).suffix.lower()
    ctype = _TYPES.get(ext, "application/octet-stream")
    headers = {"Cache-Control": "private, max-age=3600"}
    if ctype != "image/png":
        headers["Content-Disposition"] = f'attachment; filename="{PurePosixPath(rel).name}"'
    if ctype == "image/svg+xml":
        headers["Content-Security-Policy"] = "default-src 'none'; style-src 'unsafe-inline'; sandbox"
    return web.Response(body=data, content_type=ctype, headers=headers)


def _counts(ws, tools) -> dict:
    out = {}
    for t in tools:
        out[t] = {"cases": len(ws.list_cases(t)), "runs": len(ws.list_runs(t))}
    return out


async def api_workspace(request):
    p = await _srv().person(request)
    m = _mission_or_404(request)
    return web.json_response({"tools": _counts(_srv().ws_of(request, p), m.tools)})


def _scope(request, m, tool) -> list[str]:
    if tool in (None, ""):
        return [t for t in m.tools if t in request.app["tools"]]
    if not isinstance(tool, str) or tool not in m.tools or tool not in request.app["tools"]:
        raise ws_mod.WorkspaceError("wx.err.no_step")
    return [tool]


async def api_load(request):
    p = await _srv().person(request)
    m = _mission_or_404(request)
    data = await _srv().body_json(request)
    tools = _scope(request, m, data.get("tool"))
    overwrite = data.get("overwrite") is True
    ws = _srv().ws_of(request, p)
    plan, conflicts, links = [], [], {}
    for t in tools:
        for st in m.steps_for(t):
            run_of = {r.case: r.id for r in st.runs}
            for c in st.cases:
                name = ws_mod.normal_case_name(PurePosixPath(c).name)
                text = read_verified(m, c).decode("utf-8")
                text = registry.localise_inputs(request.app["tools"][t], text)
                if c in run_of:                  # show the approved run until the case is edited
                    links.setdefault(t, {})[name] = {"mission": m.id, "run": run_of[c], "sha": _sha(text)}
                try:
                    have = ws.read_case(t, name)
                except FileNotFoundError:
                    have = None
                if have == text:
                    continue
                if have is not None and not overwrite:
                    conflicts.append({"tool": t, "name": name})
                plan.append((t, name, text))
    if conflicts:
        return web.json_response({"error": "wx.err.exists", "conflicts": conflicts,
                                  "message": _t(request, "wx.err.exists",
                                                names=", ".join(c["name"] for c in conflicts))}, status=409)
    cfg = request.app["cfg"]
    written = []
    for t, name, text in plan:
        ws.write_case(t, name, text, cfg.user_quota_mb)
        written.append({"tool": t, "name": name})
    for t, new in links.items():
        _write_links(ws, t, {**read_links(ws, t), **new})
    msg = _t(request, "wx.loaded", n=len(written)) if written else _t(request, "wx.loaded_none")
    return web.json_response({"written": written, "message": msg})


async def api_clear(request):
    p = await _srv().person(request)
    m = _mission_or_404(request)
    data = await _srv().body_json(request)
    tool = data.get("tool") or None
    tools = _scope(request, m, tool)
    if data.get("confirm") != (tool or m.id):
        return web.json_response({"error": "wx.err.confirm", "message": _t(request, "wx.err.confirm")}, status=400)
    if p.id in request.app["runner"].busy_people:
        return web.json_response({"error": "err.run_busy", "message": _t(request, "err.run_busy")}, status=409)
    ws = _srv().ws_of(request, p)
    n_cases = n_runs = 0
    for t in tools:
        for c in ws.list_cases(t):
            if ws.delete_case(t, c["name"]):
                n_cases += 1
        _write_links(ws, t, {})
        rd = ws.runs_dir(t)
        if rd.is_dir():
            for r in list(rd.iterdir()):
                if ws_mod.RUN_RE.match(r.name):
                    shutil.rmtree(r, ignore_errors=True)
                    n_runs += 1
    if n_cases or n_runs:
        ws.touch()
    return web.json_response({"deleted_cases": n_cases, "deleted_runs": n_runs,
                              "message": _t(request, "wx.cleared", cases=n_cases, runs=n_runs)})


async def api_compare(request):
    p = await _srv().person(request)
    m = _mission_or_404(request)
    tool = request.match_info["tool"]
    if tool not in m.tools or tool not in request.app["tools"]:
        raise ws_mod.WorkspaceError("wx.err.no_step")
    mine = request.query.get("mine")
    mine = ws_mod.normal_case_name(mine) if mine else None
    del p
    return web.json_response(comparison(request, m, tool, mine, request.query.get("example")))


def add_routes(app: web.Application) -> None:
    """Register before the server's catch-all ``/{tool}`` route."""
    app["missions"] = MissionStore(getattr(app["cfg"], "missions_dir", None))
    r = app.router
    r.add_get("/missions", missions_page)
    r.add_get("/missions/{mid}", mission_page)
    r.add_get("/api/missions", api_missions)
    r.add_get("/api/missions/{mid}", api_mission)
    r.add_get("/api/missions/{mid}/files/{path:.+}", api_file)
    r.add_get("/api/missions/{mid}/workspace", api_workspace)
    r.add_post("/api/missions/{mid}/load", api_load)
    r.add_post("/api/missions/{mid}/clear", api_clear)
    r.add_get("/api/missions/{mid}/compare/{tool}", api_compare)
    r.add_get("/{tool}/example", example_page)
    r.add_get("/{tool}/compare", compare_page)
