"""dvbud: delta-v budget waterfall against capability, propellant used and left, disposal options."""
from __future__ import annotations

from ._h import check, col, get, K, num, panel, raw, series, table, tile, vs


def adapt(r):
    fn = {"budget": _budget, "disposal": _disposal}.get(r.get("kind"))
    return fn(r) if fn else None


def _budget(r):
    d = r["data"]
    lines = d.get("lines") or []
    steps = [{"name": raw(ln.get("name")), "value": num(ln.get("dv_m_s")), "kind": "delta"} for ln in lines
             if num(ln.get("dv_m_s")) is not None]
    if num(d.get("subtotal_m_s")) is not None:
        steps.append({"name": "viz.dv.subtotal", "value": num(d["subtotal_m_s"]), "kind": "total"})
    for m in d.get("margins") or []:
        if num(m.get("dv_m_s")) is not None:
            steps.append({"name": K("viz.dv.margin_line", n=raw(m.get("name")), p=num(m.get("pct"))), "value": num(m["dv_m_s"]),
                          "kind": "delta"})
    total = num(d.get("total_m_s"))
    if total is not None:
        steps.append({"name": "viz.dv.total", "value": total, "kind": "total"})
    caps = d.get("capability") or {}
    cap = None
    for key in ("blowdown", "mean_isp", "blowdown_floor"):
        if isinstance(caps.get(key), dict) and num(caps[key].get("capability_m_s")) is not None:
            cap = num(caps[key]["capability_m_s"])
            break
    verdicts = []
    c = check(r, "dv margin")
    if c is not None:
        margin = num(str(c.get("detail", "")).split("=")[-1])
        import re
        m = re.search(r"at least ([\d.]+)", c["name"])
        verdicts.append(tile("viz.dv.margin", margin, "m/s", float(m.group(1)) if m else None, ">=", digits=0,
                             say=K("viz.dv.margin_say", cap=cap, tot=total)))
    pc = get(d, "propellant_check") or {}
    c = check(r, "propellant lasts")
    if pc:
        left = 1e3 * (num(pc.get("left_kg")) or 0)
        floor = 1e3 * num(pc.get("floor_kg")) if num(pc.get("floor_kg")) is not None else None
        verdicts.append(tile("viz.dv.left", left, "g", floor, ">=", digits=0,
                             say=K("viz.dv.left_say", used=1e3 * (num(pc.get("used_kg")) or 0))))
    panels = []
    if steps:
        panels.append(panel("waterfall", "dv-budget", "viz.dv.budget_title", say=K("viz.dv.budget_say", tot=total, cap=cap),
                            unit="m/s", y={"label": "viz.dv.dv", "unit": "m/s"}, steps=steps,
                            limit={"value": cap, "label": "viz.dv.capability"} if cap is not None else None,
                            gain_label="viz.dv.need", loss_label="viz.loss"))
    t = table(r, "lines")
    if t and col(t, "propellant") is not None:
        i_l, i_p = col(t, "line"), col(t, "propellant")
        groups = [{"name": "viz.dv.propellant", "parts": [{"name": raw(row[i_l]), "value": num(row[i_p])} for row in t["rows"]
                                                         if num(row[i_p])]}]
        if pc and num(pc.get("used_kg")) is not None:
            groups[0]["total"] = {"value": 1e3 * ((num(pc.get("used_kg")) or 0) + (num(pc.get("left_kg")) or 0)), "label": "viz.dv.loaded"}
        panels.append(panel("stack", "dv-prop", "viz.dv.prop_title", say="viz.dv.prop_say", unit="g",
                            x={"label": "viz.dv.propellant", "unit": "g"}, groups=groups, total_label="viz.dv.loaded"))
    return {"verdicts": verdicts, "panels": panels}


def _disposal(r):
    d = r["data"]
    target = num(get(d, "inputs", "target_lifetime_yr"))
    t = table(r, "options")
    panels, verdicts = [], []
    life = get(d, "natural", "lifetime_yr") or {}
    if life:
        items = [{"name": raw(get(d, "inputs", "models", k, default=k)), "value": num(v), "limit": target, "cmp": "≤",
                  "status": ("pass" if num(v) <= target else "fail") if target is not None else None}
                 for k, v in life.items() if num(v) is not None]
        worst = max(items, key=lambda it: it["value"])
        verdicts.append(tile("viz.dv.natural", worst["value"], "viz.dv.years", target, "<=", digits=1,
                             say=K("viz.dv.natural_say", m=worst["name"])))
        panels.append(panel("bars", "dv-life", "viz.dv.life_title", say=K("viz.dv.life_say", t=target), unit="viz.dv.years",
                            x={"label": "viz.dv.lifetime", "unit": "yr"}, items=items))
    prop = d.get("propulsive") or {}
    lines = []
    for k, h in (get(d, "natural", "history") or {}).items():
        if h:
            lines.append(series(K("viz.dv.natural_of", m=raw(get(d, "inputs", "models", k, default=k))), [p[0] for p in h], [p[1] for p in h]))
    first = next(iter(get(d, "natural", "history") or {}), None)
    hp = (prop.get("history") or {}).get(first) if first else None
    if hp:
        lines.insert(0, series(K("viz.dv.lowered_of", p=num(prop.get("perigee_km")) or 0, m=raw(get(d, "inputs", "models", first, default=first))),
                               [p[0] for p in hp], [p[1] for p in hp]))
    if lines:
        panels.append(panel("line", "dv-decay", "viz.dv.decay_title", say=K("viz.dv.decay_say", t=target or 0),
                            x={"label": "viz.ax.time", "unit": "yr"}, y={"label": "viz.co.perigee", "unit": "km", "zero": False},
                            series=lines[:6], vlines=[{"x": target, "label": K("viz.co.rule_yr", l=target)}] if target else [], area=False))
    if num(prop.get("dv_m_s")) is not None:
        verdicts.append(tile("viz.dv.lower", num(prop["dv_m_s"]), "m/s", st="info", digits=1,
                             say=K("viz.dv.lower_say", p=num(prop.get("perigee_km")), n=num(prop.get("burns")))))
    if t and len(t["rows"]) > 1 and target is not None:
        heads = [h for h in t["head"] if h.startswith("life:")]
        groups = []
        for row in t["rows"]:
            vals = [num(row[t["head"].index(h)]) for h in heads]
            vals = [v for v in vals if v is not None]
            if vals:
                groups.append({"name": raw(row[0]), "value": max(vals), "limit": target, "cmp": "≤",
                               "status": "pass" if max(vals) <= target else "fail"})
        panels.append(panel("bars", "dv-options", "viz.dv.options_title", say="viz.dv.options_say", unit="viz.dv.years",
                            x={"label": "viz.dv.lifetime_worst", "unit": "yr"}, items=groups))
    return {"verdicts": verdicts, "panels": panels}
