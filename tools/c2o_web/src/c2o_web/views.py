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
