"""orbenv: density against altitude, orbital lifetime against the rule, atomic-oxygen erosion."""
from __future__ import annotations

from ._h import get, K, num, panel, raw, series, tile, vs


def adapt(r):
    fn = {"density": _density, "lifetime": _lifetime, "ao": _ao}.get(r.get("kind"))
    return fn(r) if fn else None


def _density(r):
    d = r["data"]
    pts = d.get("points") or []
    by = {}
    for p in pts:
        if num(p.get("h_km")) is not None and num(p.get("rho_kg_m3")):
            by.setdefault(num(p.get("f107")), []).append((num(p["h_km"]), num(p["rho_kg_m3"])))
    lines = [series(f"F10.7 = {f:g}", [q[0] for q in sorted(v)], [q[1] for q in sorted(v)]) for f, v in sorted(by.items())]
    h = num(get(d, "track", "mean_h_km"))
    verdicts = []
    for f in ("F70", "F140", "F200"):
        rho = num(get(d, "track", f, "rho"))
        if rho is not None:
            verdicts.append(tile(K("viz.oe.rho_at", f=raw(f)), rho, "kg/m³", st="info", say=K("viz.oe.rho_say", h=h)))
    return {"verdicts": verdicts,
            "panels": [panel("line", "oe-density", "viz.oe.density_title", say="viz.oe.density_say",
                             x={"label": "viz.ax.altitude", "unit": "km"},
                             y={"label": "viz.ax.density", "unit": "kg/m³", "scale": "log"}, series=lines, area=False,
                             vlines=[{"x": h, "label": "viz.oe.mean_alt"}] if h is not None else [])] if lines else []}


def _lifetime(r):
    d = r["data"]
    life = d.get("lifetimes") or {}
    lims = [vs(c)[1] for c in r.get("checks") or [] if " vs " in c.get("detail", "")]
    lim = lims[0] if lims else None
    items = []
    for k, v in life.items():
        y = num((v or {}).get("lifetime_yr"))
        if y is None:
            continue
        parts = k.split("|")
        sc = get(d, "scenarios", parts[0], default=parts[0])
        name = f"{sc} · {parts[1][1:]} km · B {parts[2][1:]}" if len(parts) == 3 else k
        items.append({"name": raw(name), "value": y, "limit": lim, "cmp": "≤",
                      "status": ("pass" if y <= lim else "fail") if lim is not None else None})
    if not items:
        return None
    worst = max(items, key=lambda it: it["value"])
    panels = []
    lines = []
    for (k, v), it in zip([(k, v) for k, v in life.items() if num((v or {}).get("lifetime_yr")) is not None], items):
        h = (v or {}).get("history") or []
        if h:
            lines.append(series(it["name"]["raw"], [p[0] for p in h], [p[1] for p in h]))
    if lines:
        lines.sort(key=lambda s_: -max(x for x in s_["x"] if x is not None))
        panels.append(panel("line", "oe-decay", "viz.oe.decay_title", say=K("viz.oe.decay_say", w=worst["value"], t=lim or 0),
                            x={"label": "viz.ax.time", "unit": "yr"}, y={"label": "viz.oe.altitude", "unit": "km", "zero": False},
                            series=lines[:6], vlines=[{"x": lim, "label": K("viz.co.rule_yr", l=lim)}] if lim else [], area=False))
    panels.append(panel("bars", "oe-life", "viz.oe.life_title", say=K("viz.oe.life_say", t=lim), unit="viz.dv.years",
                        x={"label": "viz.dv.lifetime", "unit": "yr"}, items=items))
    return {"verdicts": [tile("viz.oe.life_worst", worst["value"], "viz.dv.years", lim, "<=", digits=1,
                              say=K("viz.oe.life_worst_say", s=worst["name"]))],
            "panels": panels}


def _ao(r):
    d = r["data"]
    case = get(d, "constant", "F140") or next(iter((get(d, "constant") or {}).values()), None)
    if not isinstance(case, dict):
        return None
    lims = [vs(c) for c in r.get("checks") or [] if "um" in c.get("detail", "")]
    lim = lims[0][1] if lims else None
    panels, verdicts = [], []
    ero = case.get("erosion_um") or {}
    items = []
    for mat, faces in ero.items():
        if isinstance(faces, dict):
            v = max((num(x) or 0) for x in faces.values())
            items.append({"name": raw(mat), "value": v, "limit": lim, "cmp": "≤",
                          "status": ("pass" if v <= lim else "fail") if lim is not None else None})
    if items:
        worst = max(items, key=lambda it: it["value"])
        verdicts.append(tile("viz.oe.ero_worst", worst["value"], "µm", lim, "<=", digits=1,
                             say=K("viz.oe.ero_say", m=worst["name"], y=num(d.get("duration_yr")))))
        panels.append(panel("bars", "oe-ero", "viz.oe.ero_title", say="viz.oe.ero_say_panel", unit="µm",
                            x={"label": "viz.oe.erosion", "unit": "µm"}, items=items))
    flu = case.get("fluence_cm2") or {}
    if flu:
        panels.append(panel("bars", "oe-fluence", "viz.oe.flu_title", say="viz.oe.flu_say", unit="cm⁻²", scale="log",
                            x={"label": "viz.oe.fluence", "unit": "atoms/cm²"},
                            items=[{"name": raw(k), "value": num(v)} for k, v in flu.items() if (num(v) or 0) > 1]))
    return {"verdicts": verdicts, "panels": panels}
