"""Adapters: a tool's result, turned into the graphic view the page draws.

Each module here is named after a tool key and has one function::

    adapt(r: dict) -> dict | None

``r`` is the *normalised* result (``normalise`` below): plain JSON with the
case kind, title, checks, the tool's ``data`` (including its private ``_plot``
traces), its tables (headers and cells as text in the run's language) and its
NUMBERS rows. The function returns a **view spec** (``None`` when it has
nothing to draw for this kind of case)::

    {"verdicts": [tile, ...],      # the few numbers that decide pass or fail
     "panels":   [panel, ...]}     # charts and diagrams, drawn by static/viz/viz.js

A tile is ``{"label": text, "value": float, "unit": str, "limit": float,
"cmp": ">=" | "<=", "status": "pass" | "fail" | "info", "say": text}``.
A panel is ``{"type": "line" | "bars" | "waterfall" | "ranges" | "stack" |
"matrix" | "gantt" | "network" | "cubenet" | "frame" | "tree" | "orbit" |
"stackup", "id": str, "title": text, ...}``; each type's fields are listed in
``static/viz/viz.js`` and docs/plan_2026-12/TOOLS_GRAPHIC_UI.md.

``text`` is a web-catalogue key (``viz.*``), or ``{"k": key, "kw": {...}}``
for a sentence with numbers, or ``{"raw": str}`` for words that come from the
tool or the case (node names, station names): the page translates keys and
formats numbers in its own language, and inserts every text with
``textContent``.

The adapters run in the worker, after the tool returned and inside the
sandbox; they import nothing from the tools. The same spec is drawn for a
user's run and for the EOSAT-1 example, so the comparison view can draw the
two side by side or overlaid (``C2OViz.compare``).
"""
from __future__ import annotations

import importlib
import math

LIST_LIMIT = 2000            # points kept per numeric list in a normalised result


def _text(x, lang):
    if hasattr(x, "render"):
        try:
            return x.render(lang)
        except Exception:  # noqa: BLE001
            return str(x)
    if hasattr(x, "label") and callable(getattr(x, "label")) and hasattr(x, "key"):
        try:
            return x.label(lang)
        except Exception:  # noqa: BLE001
            return str(x)
    return "" if x is None else str(x)


def _attr_text(obj, attr, lang, label=False):
    """A check's name or detail: a plain value, a Msg, or a method taking the language."""
    if label and callable(getattr(obj, "label", None)) and getattr(obj, "key", ""):
        try:
            return _text(obj.label(lang), lang)
        except Exception:  # noqa: BLE001
            pass
    v = getattr(obj, attr, "")
    if callable(v) and not hasattr(v, "render"):
        for args in ((lang,), ()):
            try:
                return _text(v(*args), lang)
            except TypeError:
                continue
            except Exception:  # noqa: BLE001
                break
        return ""
    return _text(v, lang)


def jsonable(x, lang="en", depth=0):
    """Plain JSON from a tool's data: numpy arrays, Msg objects, dataclasses, paths."""
    if depth > 30:
        return str(x)
    if x is None or isinstance(x, (bool, int, str)):
        return x
    if isinstance(x, float):
        return x if math.isfinite(x) else None
    if isinstance(x, dict):
        return {str(k): jsonable(v, lang, depth + 1) for k, v in x.items()}
    if isinstance(x, (list, tuple, set)):
        return [jsonable(v, lang, depth + 1) for v in x]
    tolist = getattr(x, "tolist", None)
    if callable(tolist):
        try:
            return jsonable(tolist(), lang, depth + 1)
        except Exception:  # noqa: BLE001
            pass
    item = getattr(x, "item", None)
    if callable(item):
        try:
            return jsonable(item(), lang, depth + 1)
        except Exception:  # noqa: BLE001
            pass
    if hasattr(x, "render"):
        return _text(x, lang)
    if hasattr(x, "__dataclass_fields__"):
        return {k: jsonable(getattr(x, k), lang, depth + 1) for k in x.__dataclass_fields__}
    return str(x)


def normalise(res, lang="en", tool="") -> dict:
    """The CaseResult a tool returned, as plain JSON (see the module docstring)."""
    checks = []
    for c in getattr(res, "checks", []) or []:
        checks.append({"name": _attr_text(c, "name", lang, label=True), "passed": bool(getattr(c, "passed", False)),
                       "detail": _attr_text(c, "detail", lang)})
    tables = []
    for t in getattr(res, "tables", []) or []:
        try:
            name, head, rows = t
        except (TypeError, ValueError):
            continue
        tables.append({"name": _text(name, lang), "head": [_text(h, lang) for h in head],
                       "rows": [[_text(c, lang) if not isinstance(c, (int, float)) else c for c in row]
                                for row in rows]})
    rows = []
    for nr in getattr(res, "rows", []) or []:
        d = jsonable(nr, lang)
        if isinstance(d, dict):
            rows.append(d)
    return {"tool": tool, "kind": getattr(res, "kind", None), "title": _text(getattr(res, "title", ""), lang),
            "passed": all(c["passed"] for c in checks), "checks": checks,
            "data": jsonable(dict(getattr(res, "data", {}) or {}), lang),
            "series": jsonable(getattr(res, "series", None), lang),
            "tables": tables, "rows": rows}


def adapt(tool: str, r: dict):
    """The view spec for one normalised result, or None (no adapter, or nothing to draw)."""
    if not tool.isidentifier() or tool.startswith("_"):
        return None
    try:
        mod = importlib.import_module(f"{__name__}.{tool}")
    except ImportError:
        mod = None
    fn = getattr(mod, "adapt", None)
    view = fn(r) if fn else None
    if view is None and isinstance(r.get("checks"), list):      # no adapter, or none for this kind of case
        from . import _generic
        view = _generic.adapt(r)
    return view


def preload() -> None:
    """Import every adapter before the sandbox's audit hook is installed."""
    import pkgutil
    for m in pkgutil.iter_modules(__path__):
        importlib.import_module(f"{__name__}.{m.name}")
