"""Documents a video shows but a headless browser cannot open: a review pack's files and the course templates.

The capture browser downloads a ZIP or a PDF without showing it. These helpers read the real file
off camera (the PDR review data pack the study exports, or a course template of
``design/docs/orbit_north/winter2027/templates``) and return a part of its text, base64-encoded,
for the storyboard's document panel (``DOC_JS``: ``window.__vdoc(title, b64)``). Nothing is
invented: the panel shows the file's own lines. Storyboards::

    - python: {call: "video/c2ovideo/doc_seed.py:pack_file", app: spacecdf, save: index,
               args: [client, "${study}", pdr, "${lang}", INDEX.md]}
    - js: "__vdoc('PDR_….zip › INDEX.md', '${index}')"

Kept out of ``helpers.py`` so that adding it does not change the fingerprint of every other video.
"""
from __future__ import annotations

import base64
import io
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TEMPLATES = REPO / "design" / "docs" / "orbit_north" / "winter2027" / "templates"

#: The document panel. ``__vdoc(title, b64)`` opens it with the text's lines (a Markdown table row
#: is shown as its cells joined by " · "; separator rows are dropped); each line carries its text
#: in ``data-t`` so that a step can ring it (``#vdoc [data-t*='master_budget']``).
#: ``__vdocClose()`` removes it.
DOC_JS = (
    "window.__vdoc = function (title, b64) { var o = document.getElementById('vdoc'); if (o) o.remove(); "
    "var md = decodeURIComponent(escape(atob(b64))); var d = document.createElement('div'); d.id = 'vdoc'; "
    "d.style.cssText = 'position:fixed;left:6%;top:5%;width:88%;height:88%;z-index:2147483640;background:#fff;color:#13181f;"
    "border:1px solid #c8ccd2;border-radius:6px;box-shadow:0 10px 32px rgba(0,0,0,.3);display:flex;flex-direction:column;"
    "opacity:0;transition:opacity .4s'; var h = document.createElement('div'); h.textContent = title; "
    "h.style.cssText = 'font:600 13px/2.4 \"IBM Plex Mono\",monospace;padding:0 16px;background:#eef1f4;"
    "border-bottom:1px solid #c8ccd2;border-radius:6px 6px 0 0'; var b = document.createElement('div'); "
    "b.style.cssText = 'overflow:auto;flex:1;padding:12px 22px;font:14px/1.5 \"IBM Plex Sans\",system-ui,sans-serif'; "
    "md.split('\\n').forEach(function (ln) { if (/^\\|[-| :]+\\|$/.test(ln.trim())) return; var t = ln; "
    "if (/^\\|.*\\|$/.test(ln.trim())) t = ln.trim().slice(1, -1).split('|').map(function (c) { return c.trim(); })"
    ".filter(function (c) { return c; }).join('  \\u00b7  '); t = t.replace(/\\*\\*/g, ''); var e = document.createElement('div'); e.textContent = t || ' '; "
    "e.setAttribute('data-t', t.trim()); e.style.padding = '1px 4px'; "
    "if (/^#/.test(t)) { e.textContent = t.replace(/^#+ */, ''); e.style.cssText = 'font-weight:700;margin-top:10px;padding:1px 4px'; } "
    "if (/^> /.test(t)) { e.textContent = t.replace(/^> */, ''); e.style.fontWeight = '600'; } "
    "b.appendChild(e); }); d.append(h, b); document.body.appendChild(d); "
    "requestAnimationFrame(function () { d.style.opacity = 1; }); }; "
    "window.__vdocClose = function () { var o = document.getElementById('vdoc'); if (o) o.remove(); };"
)


def _b64(text: str) -> str:
    return base64.b64encode(text.encode("utf-8")).decode("ascii")


def _part(text: str, start: str = "", end: str = "") -> str:
    """The lines from the first that starts with ``start`` up to (not including) the first after it
    that starts with ``end``; the whole text when ``start`` is empty."""
    lines = text.splitlines()
    i = next((k for k, ln in enumerate(lines) if ln.startswith(start)), None) if start else 0
    if i is None:
        raise RuntimeError(f"no line starts with {start!r}")
    j = next((k for k in range(i + 1, len(lines)) if end and lines[k].startswith(end)), len(lines))
    return "\n".join(lines[i:j])


def pack_file(client, study: str, review: str = "pdr", lang: str = "en", name: str = "INDEX.md",
              start: str = "", end: str = "") -> str:
    """A text file of the review data pack the Export panel downloads (``POST
    /api/exports/docs/{study}?review=…&fmt=zip``), or the part of it between ``start`` and ``end``."""
    path = f"/api/exports/docs/{study}?review={review}&fmt=zip" + ("&lang=fr" if lang == "fr" else "")
    r = client.post(path)
    r.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        text = z.read(name).decode("utf-8")
    return _b64(_part(text, start, end))


def template(name: str, lang: str = "en", start: str = "", end: str = "") -> str:
    """A part of a course template, ``templates/<name>.<lang>.md``."""
    text = (TEMPLATES / f"{name}.{lang if lang in ('en', 'fr') else 'en'}.md").read_text(encoding="utf-8")
    return _b64(_part(text, start, end))


def doc_js() -> str:
    """``DOC_JS``, for a storyboard: ``python: {call: "video/c2ovideo/doc_seed.py:doc_js", args: [], save: docjs}``
    then ``js: "${docjs}"``."""
    return DOC_JS
