"""testlevels: random ASD (log-log), sine levels, shock SRS, thermal-vacuum ranges against limits."""
from __future__ import annotations

import re

from ._h import K, check, get, num, panel, raw, series, tile, vs

MODELS = ("mpe", "acceptance", "protoflight", "qualification")


def adapt(r):
    fn = {"random": _random, "sine": _sine, "shock": _shock, "thermal": _thermal}.get(r.get("kind"))
    return fn(r) if fn else None


def _bp(v):
    pts = [(num(p[0]), num(p[1])) for p in (v or []) if isinstance(p, (list, tuple)) and len(p) >= 2]
    return [p for p in pts if p[0] and p[1] and p[0] > 0 and p[1] > 0]


def _checks_tiles(r):
    out = []
    for c in r.get("checks") or []:
        if "reproduces" in c["name"]:
            continue
        v, lim = vs(c)
        m = re.search(r"\d\s*([a-zA-Z]+)\s*$", c.get("detail", ""))
        out.append(tile(raw(c["name"]), v, m.group(1) if m else "", lim, "<=", digits=2,
                        st="pass" if c["passed"] else "fail"))
    return out


def _random(r):
    d = r["data"]
    lines, desc = [], []
    for k in d:
        v = d[k]
        if not isinstance(v, dict) or not v.get("breakpoints"):
            continue
        pts = _bp(v["breakpoints"])
        g = num(v.get("grms"))
        name = f"{k} ({g:.2f} g rms)" if g is not None else k
        lines.append(series(name, [p[0] for p in pts], [p[1] for p in pts]))
        if k != "mpe" and g is not None:
            desc.append((k, g, num(v.get("margin_db")), num(v.get("duration_s"))))
    verdicts = _checks_tiles(r)
    for k, g, mdb, dur in desc:
        verdicts.insert(0, tile(K("viz.tl.level", m=raw(k)), g, "g rms", st="info", digits=2,
                                say=K("viz.tl.level_say", db=mdb or 0, s=dur or 0)))
    panels = [panel("line", "tl-psd", "viz.tl.psd_title", say="viz.tl.psd_say",
                    x={"label": "viz.ax.freq", "unit": "Hz", "scale": "log"},
                    y={"label": "viz.ax.asd", "unit": "g²/Hz", "scale": "log"}, series=lines, area=False)] if lines else []
    return {"verdicts": verdicts, "panels": panels}


def _sine(r):
    lines = []
    for model, axes in r["data"].items():
        if not isinstance(axes, dict):
            continue
        for axis, v in axes.items():
            if isinstance(v, dict) and v.get("breakpoints"):
                pts = _bp(v["breakpoints"])
                lines.append(series(f"{model} {axis} ({num(v.get('level_g')):.2f} g)", [p[0] for p in pts], [p[1] for p in pts]))
    need = get(r, "data", "sine_test_needed")
    verdicts = []
    if isinstance(need, dict):
        verdicts.append(tile("viz.tl.sine_needed", num(need.get("first_mode_hz")), "Hz", st="info", digits=0,
                             text=None, say=K("viz.tl.sine_needed_say" if need.get("needed") else "viz.tl.sine_not_needed_say",
                                              f=num(need.get("first_mode_hz")), t=num(need.get("threshold_hz")))))
    panels = [panel("line", "tl-sine", "viz.tl.sine_title", say="viz.tl.sine_say",
                    x={"label": "viz.ax.freq", "unit": "Hz", "scale": "log"},
                    y={"label": "viz.ax.accel", "unit": "g", "zero": True}, series=lines, area=False)] if lines else []
    return {"verdicts": verdicts, "panels": panels}


def _shock(r):
    d = r["data"]
    lines = []
    for k, v in d.items():
        if isinstance(v, dict) and v.get("breakpoints"):
            pts = _bp(v["breakpoints"])
            if pts and pts[-1][0] < 10000:
                pts.append((10000.0, pts[-1][1]))          # the SRS stays flat to 10 kHz
            lines.append(series(k if k != "mefe" else "MEFE", [p[0] for p in pts], [p[1] for p in pts]))
    re_ = get(d, "random_equivalent", "points")
    if re_:
        pts = _bp(re_)
        lines.append(series("viz.tl.random_equiv", [p[0] for p in pts], [p[1] for p in pts]))
    return {"verdicts": [], "panels": [panel("line", "tl-srs", "viz.tl.srs_title", say="viz.tl.srs_say",
                                             x={"label": "viz.ax.freq", "unit": "Hz", "scale": "log"},
                                             y={"label": "viz.ax.srs", "unit": "g", "scale": "log"}, series=lines, area=False)]}


def _thermal(r):
    units = get(r, "data", "units") or {}
    items, verdicts = [], []
    for unit, routes in units.items():
        for route, v in (routes or {}).items():
            rng = v.get("ranges_c") or {}
            pf = v.get("protoflight_capped_c") or rng.get("protoflight")
            lim = v.get("limits_c")
            if not pf:
                continue
            short = v.get("protoflight_shortfall_K") or [0, 0]
            st = None
            if lim:
                c = None
                for ch in r.get("checks") or []:
                    if ch["name"].startswith(str(unit)):
                        c = ch
                st = ("pass" if c["passed"] else "fail") if c else None
            items.append({"name": raw(f"{unit} ({route})"), "lo": num(rng.get("protoflight", pf)[0]), "hi": num(rng.get("protoflight", pf)[1]),
                          "lim_lo": num(lim[0]) if lim else None, "lim_hi": num(lim[1]) if lim else None, "status": st,
                          "mark_lo": num((rng.get("predicted") or [None, None])[0]), "mark_hi": num((rng.get("predicted") or [None, None])[1]),
                          "margin_text": K("viz.tl.shortfall", c=num(short[0]), h=num(short[1])) if lim else None})
    cyc = get(r, "data", "cycle")
    if isinstance(cyc, dict):
        verdicts.append(tile("viz.tl.campaign", num(cyc.get("campaign_d")), "viz.tl.days", st="info", digits=1,
                             say=K("viz.tl.campaign_say", n=num(cyc.get("n_cycles")), hot=num(cyc.get("hot_plateau_c")),
                                   cold=num(cyc.get("cold_plateau_c")))))
    for c in r.get("checks") or []:
        if "reproduces" not in c["name"] and not c["passed"]:
            verdicts.append(tile(raw(c["name"]), None, st="fail", text=raw(c.get("detail", ""))))
    return {"verdicts": verdicts,
            "panels": [panel("ranges", "tl-tvac", "viz.tl.tvac_title", say="viz.tl.tvac_say", unit="°C",
                             x={"label": "viz.ax.temp", "unit": "°C"}, items=items, range_label="viz.tl.pf_range", mark_label="viz.tl.predicted")] if items else []}
