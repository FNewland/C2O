"""struct: margins of safety, modal frequencies, plate modes and random response."""
from __future__ import annotations

import re

from ._h import K, check, col, num, panel, raw, table, tile


def adapt(r):
    kind = r.get("kind")
    if kind == "modal":
        return _modal(r)
    if kind == "plate":
        return _plate(r)
    if kind in ("random", "sine"):
        return _response(r)
    return _margins(r)


def _margins(r):
    """Every 'MoS ... >= 0' check as a bar against zero, the smallest first."""
    items = []
    for c in r.get("checks") or []:
        if "mos" not in c["name"].lower():
            continue
        vals = [float(v) for v in re.findall(r"[+\-]\d+(?:\.\d+)?", c.get("detail", "").replace("−", "-"))]
        if not vals:
            continue
        v = min(vals)
        items.append({"name": raw(re.sub(r"\s*>=\s*0\s*$", "", c["name"])), "value": v, "limit": 0.0, "cmp": "≥",
                      "status": "pass" if c["passed"] else "fail", "note": raw(c["name"] + ": " + c.get("detail", ""))})
    if not items:
        t = next((t for t in r.get("tables") or [] if any("MoS" in h for h in t["head"])), None)
        if t:
            idx = [i for i, h in enumerate(t["head"]) if "MoS" in h]
            for row in t["rows"]:
                vals = [num(row[i]) for i in idx if num(row[i]) is not None]
                if vals:
                    items.append({"name": raw(" · ".join(str(x) for x in row[:2])), "value": min(vals), "limit": 0.0, "cmp": "≥",
                                  "status": "pass" if min(vals) >= 0 else "fail"})
    if not items:
        return None
    items.sort(key=lambda it: it["value"])
    worst = items[0]
    return {"verdicts": [tile("viz.st.mos_min", worst["value"], "", 0.0, ">=", digits=2,
                              say=K("viz.st.mos_say", n=worst["name"], k=len(items)))],
            "panels": [panel("bars", "st-mos", "viz.st.mos_title", say="viz.st.mos_panel_say", unit="",
                             x={"label": "viz.st.mos"}, items=items, target=0.0)]}


def _modal(r):
    t = table(r, "modes")
    if not t:
        return None
    i_m, i_f, i_p = col(t, "mode"), col(t, "f Hz"), col(t, "% total")
    req = None
    c = check(r, "first mode above")
    if c:
        m = re.search(r"above ([\d.]+)", c["name"])
        req = float(m.group(1)) if m else None
    items = [{"name": K("viz.st.mode_n", n=raw(row[i_m])), "value": num(row[i_f]),
              "note": K("viz.st.meff", p=num(row[i_p])) if i_p is not None else None} for row in t["rows"]]
    f1 = items[0]["value"] if items else None
    return {"verdicts": [tile("viz.st.f1", f1, "Hz", req, ">=", digits=1, say=K("viz.st.f1_say", f=f1, req=req or 0))],
            "panels": [panel("bars", "st-modes", "viz.st.modes_title", say="viz.st.modes_say", unit="Hz",
                             x={"label": "viz.ax.freq", "unit": "Hz"}, items=items, target=req)]}


def _plate(r):
    t = table(r, "plates")
    if not t:
        return None
    i_p, i_f = col(t, "panel"), col(t, "f1 Hz")
    items = [{"name": raw(row[i_p]), "value": num(row[i_f])} for row in t["rows"] if num(row[i_f]) is not None]
    verdicts = []
    for c in r.get("checks") or []:
        if "first mode" in c["name"]:
            verdicts.append(tile(raw(c["name"]), num(c.get("detail")), "Hz", st="pass" if c["passed"] else "fail", digits=1))
    return {"verdicts": verdicts, "panels": [panel("bars", "st-plates", "viz.st.plates_title", say="viz.st.plates_say", unit="Hz",
                                                   x={"label": "viz.ax.freq", "unit": "Hz"}, items=items)]}


def _response(r):
    t = table(r, "random") or table(r, "sine")
    if not t:
        return None
    first = t["head"][0]
    i_g = col(t, "3-sigma g") if col(t, "3-sigma g") is not None else col(t, "steady g")
    if i_g is None:
        return None
    items = [{"name": raw(row[0]), "value": num(row[i_g])} for row in t["rows"] if num(row[i_g]) is not None]
    return {"verdicts": [], "panels": [panel("bars", "st-resp", "viz.st.resp_title", say=K("viz.st.resp_say", c=raw(t["head"][i_g])),
                                             unit="g", x={"label": "viz.ax.accel", "unit": "g"}, items=items)]} if first else None
