"""Per-tool custom views: the series the browser draws as accessible SVG charts.

``extract(tool, result)`` runs inside the worker on the ``CaseResult`` a tool
returned and gives ``{"charts": [chart, ...]}`` or ``None``. A chart is::

    {"id": "...", "title": "<catalogue key>", "x": {"label": key, "scale": "linear|log"},
     "y": {"label": key, "scale": ...}, "series": [{"name": str, "x": [...], "y": [...]}],
     "bands": [[x0, x1], ...],       # shaded spans (thermnet: eclipse), each also listed in text
     "bands_label": key, "hlines": [{"name": str, "y": float}]}

Labels are web-catalogue keys (``view.*``) so the chart is drawn in the page's
language. Every chart is also offered as a data table in the page, and series
are told apart by line pattern and a direct label, never by colour alone.

A tool with no entry here still shows its figures (PNG files from ``--plot``)
and every other part of the result. Add a function and register it in
``EXTRACTORS`` to give a tool its own view.
"""
from __future__ import annotations

import math


def _num(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) else None


def _series(name, xs, ys, limit=1500):
    from .worker import downsample
    xs = [_num(v) for v in xs]
    ys = [_num(v) for v in ys]
    xs2, d = downsample(xs, {"y": ys}, limit)
    return {"name": str(name), "x": xs2, "y": d["y"]}


def _bands(t, flags):
    """Spans of t where flags is false (eclipse when flags = sunlit)."""
    out, start = [], None
    for x, lit in zip(t, flags):
        if not lit and start is None:
            start = x
        elif lit and start is not None:
            out.append([start, x])
            start = None
    if start is not None and t:
        out.append([start, t[-1]])
    return out


def thermnet(res):
    if getattr(res, "kind", None) != "orbit":
        return None
    tr = (res.data.get("_plot") or {}).get("trace")
    if not tr:
        return None
    t_min = [float(v) / 60.0 for v in tr["t_s"]]
    series = [_series(n, t_min, v) for n, v in tr["nodes"].items()]
    bands = _bands(t_min, [bool(x) for x in tr.get("lit", [])]) if tr.get("lit") else []
    return {"charts": [{"id": "thermnet-nodes", "title": "view.thermnet.title",
                        "x": {"label": "view.axis.time_min", "scale": "linear"},
                        "y": {"label": "view.axis.temp_c", "scale": "linear"},
                        "series": series, "bands": [[round(a, 3), round(b, 3)] for a, b in bands],
                        "bands_label": "view.eclipse"}]}


def testlevels(res):
    kind = getattr(res, "kind", None)
    if kind not in ("random", "shock"):
        return None
    series = []
    for k, v in res.data.items():
        if isinstance(v, dict) and v.get("breakpoints"):
            pts = [p for p in v["breakpoints"] if _num(p[0]) and _num(p[1]) and float(p[0]) > 0 and float(p[1]) > 0]
            if not pts:
                continue
            label = k
            if _num(v.get("grms")) is not None:
                label = f"{k} ({float(v['grms']):.2f} grms)"
            series.append(_series(label, [p[0] for p in pts], [p[1] for p in pts]))
    if not series:
        return None
    if kind == "random":
        return {"charts": [{"id": "testlevels-psd", "title": "view.testlevels.psd_title",
                            "x": {"label": "view.axis.freq_hz", "scale": "log"},
                            "y": {"label": "view.axis.asd", "scale": "log"}, "series": series}]}
    return {"charts": [{"id": "testlevels-srs", "title": "view.testlevels.srs_title",
                        "x": {"label": "view.axis.freq_hz", "scale": "log"},
                        "y": {"label": "view.axis.srs", "scale": "log"}, "series": series}]}


def powerbal(res):
    kind = getattr(res, "kind", None)
    if kind == "battery" and res.data.get("trace"):
        tr = res.data["trace"]
        t = [float(v) / 60.0 for v in tr["t_s"]]
        soc = [100.0 * float(v) for v in tr["soc"]]
        return {"charts": [{"id": "powerbal-soc", "title": "view.powerbal.soc_title",
                            "x": {"label": "view.axis.time_min", "scale": "linear"},
                            "y": {"label": "view.axis.soc_pct", "scale": "linear"},
                            "series": [_series("SoC", t, soc)]}]}
    if kind == "balance" and res.data.get("year_table"):
        rows = res.data["year_table"]
        day = [r.get("day") for r in rows]
        charts = [{"id": "powerbal-dod", "title": "view.powerbal.dod_title",
                   "x": {"label": "view.axis.day", "scale": "linear"},
                   "y": {"label": "view.axis.soc_pct", "scale": "linear"},
                   "series": [_series("SoC", day, [100.0 * (1.0 - float(r.get("dod", 0.0))) for r in rows])]},
                  {"id": "powerbal-gen", "title": "view.powerbal.gen_title",
                   "x": {"label": "view.axis.day", "scale": "linear"},
                   "y": {"label": "view.axis.power_w", "scale": "linear"},
                   "series": [_series("generation", day, [r.get("gen_W") for r in rows])],
                   "hlines": []}]
        load = _num((res.data.get("values") or {}).get("load_W"))
        if load is not None:
            charts[1]["hlines"].append({"name": "load", "y": load})
        return {"charts": charts}
    return None


def adcsbud(res):
    if getattr(res, "kind", None) != "momentum":
        return None
    s = getattr(res, "series", None) or {}
    if "t" not in s or "h" not in s:
        return None
    period = float(s.get("period") or 1.0)
    t = [float(v) / period for v in list(s["t"])]
    series = [_series(k, t, [1e3 * float(v) for v in list(h)]) for k, h in s["h"].items()]
    return {"charts": [{"id": "adcsbud-momentum", "title": "view.adcsbud.title",
                        "x": {"label": "view.axis.orbits", "scale": "linear"},
                        "y": {"label": "view.axis.momentum_mnms", "scale": "linear"},
                        "series": series}]}


EXTRACTORS = {"thermnet": thermnet, "testlevels": testlevels, "powerbal": powerbal, "adcsbud": adcsbud}


def extract(tool: str, res):
    fn = EXTRACTORS.get(tool)
    return fn(res) if fn else None


# ---------------------------------------------------------------------- comparison (worked example)
def _overlay(mine_chart: dict, ex_chart: dict, mine_lbl: str, ex_lbl: str) -> dict:
    out = dict(mine_chart)
    out["series"] = ([dict(s, name=f"{s['name']} · {mine_lbl}") for s in mine_chart.get("series", [])]
                     + [dict(s, name=f"{s['name']} · {ex_lbl}") for s in ex_chart.get("series", [])[:4]])
    return out


def _text_of(x, lang: str) -> str:
    """A view-spec text (key, {k, kw} or {raw}) as a string in ``lang``."""
    from . import i18n
    if isinstance(x, dict):
        if "raw" in x:
            return str(x["raw"])
        if "k" in x:
            kw = {k: (_text_of(v, lang) if isinstance(v, dict) else (f"{v:g}" if isinstance(v, float) else v))
                  for k, v in (x.get("kw") or {}).items()}
            try:
                return i18n.t(x["k"], lang, **kw)
            except Exception:  # noqa: BLE001
                return str(x["k"])
    if isinstance(x, str) and x.startswith("viz."):
        return i18n.t(x, lang)
    return "" if x is None else str(x)


def _from_viz(p: dict, lang: str = "en") -> dict | None:
    """A static/viz line panel in the chart.js format (titles and labels are catalogue keys)."""
    if p.get("type") != "line" or not isinstance(p.get("title"), str):
        return None
    return {"id": p.get("id"), "title": p["title"],
            "x": {"label": p.get("x", {}).get("label", ""), "scale": p.get("x", {}).get("scale", "linear")},
            "y": {"label": p.get("y", {}).get("label", ""), "scale": p.get("y", {}).get("scale", "linear")},
            "series": [{"name": _text_of(s.get("name", ""), lang), "x": s.get("x", []), "y": s.get("y", [])} for s in p.get("series", [])],
            "bands": p.get("bands") or [], "bands_label": "view.eclipse",
            "hlines": [{"name": "limit", "y": h["y"]} for h in p.get("hlines") or [] if h.get("y") is not None]}


def compare_charts(tool: str, mine: dict, example: dict, lang: str):
    """Charts of a user's run overlaid on the worked example's run, for the compare page.

    ``mine`` and ``example`` are ``runner.read_run`` results. Charts with the same id in both
    runs are overlaid, series named "<name> · My case" / "<name> · EOSAT-1 example" in the page's
    language. Uses the runs' ``view`` charts, else the line panels of their ``viz`` spec.
    None when nothing pairs (the page then shows each run's own charts)."""
    from . import i18n
    mine_lbl, ex_lbl = i18n.t("viz.mine", lang), i18n.t("viz.example", lang)

    def charts(r):
        out = list(((r or {}).get("view") or {}).get("charts") or [])
        if not out:
            out = [c for c in (_from_viz(p, lang) for p in ((r or {}).get("viz") or {}).get("panels") or []) if c]
        return {c.get("id"): c for c in out}
    cm, ce = charts(mine), charts(example)
    res = [_overlay(cm[k], ce[k], mine_lbl, ex_lbl) for k in cm if k in ce]
    return res or None
