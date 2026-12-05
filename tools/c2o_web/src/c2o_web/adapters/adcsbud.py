"""adcsbud: pointing error budget, wheel momentum by source, disturbance torques."""
from __future__ import annotations

from ._h import K, check, col, get, num, panel, raw, series, status, table, tile, vs

SRC = {"gg": "viz.ad.gg", "aero": "viz.ad.aero", "srp": "viz.ad.srp", "mag": "viz.ad.mag", "gyro": "viz.ad.gyro",
       "total": "viz.total"}


def adapt(r):
    fn = {"pointing": _pointing, "momentum": _momentum, "disturbances": _disturbances}.get(r.get("kind"))
    return fn(r) if fn else None


def _pointing(r):
    d = r["data"]
    unit = d.get("unit", "arcsec")
    verdicts, panels = [], []
    for budget, idx in d.items():
        if not isinstance(idx, dict) or not any(isinstance(v, dict) and "radial" in v for v in idx.values()):
            continue
        items = []
        for name, v in idx.items():
            if not isinstance(v, dict) or num(v.get("radial")) is None:
                continue
            req = num(v.get("requirement"))
            items.append({"name": raw(name), "value": num(v["radial"]), "limit": req, "cmp": "≤",
                          "status": status(num(v["radial"]), req, "<=") if req is not None else None,
                          "note": K("viz.ad.per_axis", v=num(v.get("total")), u=unit)})
            if req is not None:
                verdicts.append(tile(raw(f"{budget}: {name}"), num(v["radial"]), unit, req, "<=", digits=0,
                                     say=K("viz.ad.idx_say", m=num(v.get("margin_pct")))))
        panels.append(panel("bars", "ad-pt-" + _slug(budget), K("viz.ad.pt_title", b=raw(budget)), say="viz.ad.pt_say",
                            unit=unit, x={"label": "viz.ad.los", "unit": unit}, items=items))
        t = table(r, f"{budget} lines")
        if t:
            i_c, i_s = col(t, "contributor"), col(t, "share")
            items = sorted(({"name": raw(row[i_c]), "value": num(row[i_s])} for row in t["rows"] if num(row[i_s]) is not None),
                           key=lambda it: -it["value"])
            panels.append(panel("bars", "ad-share-" + _slug(budget), K("viz.ad.share_title", b=raw(budget)), say="viz.ad.share_say",
                                unit="%", x={"label": "viz.ad.share", "unit": "%"}, items=items))
    return {"verdicts": verdicts, "panels": panels}


def _momentum(r):
    s = r.get("series") or {}
    verdicts, panels = [], []
    orbits, lim = vs(check(r, "momentum threshold"))
    if orbits is not None:
        verdicts.append(tile("viz.ad.dump", orbits, "viz.ad.orbits_u", lim, ">=", digits=1, say=K("viz.ad.dump_say", n=orbits)))
    g = num(get(r, "data", "growth_per_orbit_Nms"))
    if g is not None:
        verdicts.append(tile("viz.ad.growth", 1e3 * g, "mN m s", st="info", digits=2, say="viz.ad.growth_say"))
    if s.get("t") and s.get("h"):
        period = num(s.get("period")) or 1.0
        t = [float(v) / period for v in s["t"]]
        lines = [series(SRC.get(k, k), t, [1e3 * float(v) for v in h]) for k, h in s["h"].items()]
        panels.append(panel("line", "ad-mom", "viz.ad.mom_title", say="viz.ad.mom_say",
                            x={"label": "viz.ax.orbits"}, y={"label": "viz.ax.momentum", "unit": "mN m s", "zero": True},
                            series=lines, area=False))
    return {"verdicts": verdicts, "panels": panels}


def _disturbances(r):
    d = r["data"]
    names = {"gravity_gradient": "viz.ad.gg", "aerodynamic": "viz.ad.aero", "solar_pressure": "viz.ad.srp", "magnetic": "viz.ad.mag"}
    items = [{"name": names[k], "value": 1e6 * num(d[k])} for k in names if num(d.get(k)) is not None]
    items.sort(key=lambda it: -it["value"])
    dom = K(names[d["dominant"]]) if d.get("dominant") in names else raw(d.get("dominant"))
    return {"verdicts": [tile("viz.ad.total_torque", 1e6 * (num(d.get("total")) or 0), "µN m", st="info", digits=2,
                              say=K("viz.ad.total_say", rss=1e6 * (num(d.get("rss")) or 0), dom=dom))],
            "panels": [panel("bars", "ad-dist", "viz.ad.dist_title", say=K("viz.ad.dist_say", dom=dom), unit="µN m",
                             x={"label": "viz.ad.torque", "unit": "µN m"}, items=items)]}


def _slug(s):
    return "".join(c if c.isalnum() else "-" for c in str(s).lower()).strip("-")
