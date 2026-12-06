"""pcb: stack-up cross-section; power tree with current and loss per element; trace temperature
rise and drop against their limits; board thermal Tj against the limit; derating stress."""
from __future__ import annotations

from ._generic import with_generic
from ._h import K, col, get, num, panel, raw, table, tile


def adapt(r):
    kind = r.get("kind")
    panels, verdicts = [], []
    if kind == "stackup":
        panels += _stackup(r)
    elif kind == "powertree":
        panels, verdicts = _powertree(r)
    elif kind == "traces":
        panels, verdicts = _traces(r)
    elif kind == "thermal":
        panels, verdicts = _thermal(r)
    elif kind == "derating":
        panels, verdicts = _derating(r)
    out = with_generic(r, panels, verdicts)
    if panels:
        out["panels"] = [p for p in out["panels"] if not p["id"].startswith("gen-table") and not (panels and p["id"] == "gen-limits")]
    return out


def _stackup(r):
    layers = get(r, "data", "layers")
    if not (isinstance(layers, list) and layers):
        return []
    return [panel("stackup", "pc-stackup", K("viz.pc.stack_title", n=get(r, "data", "name", default="")),
                  say=K("viz.pc.stack_say", t=num(get(r, "data", "thickness_mm")),
                        n=sum(1 for x in layers if x.get("type") == "copper")),
                  layers=[{"name": str(x.get("name", "")), "kind": str(x.get("type", "")),
                           "um": num(x.get("thickness_um")), "role": str(x.get("role") or x.get("material") or ""),
                           "net": str(x.get("net") or "")} for x in layers])]


def _powertree(r):
    d = r["data"]
    top = d.get("topology") or {}
    els = d.get("elements") or {}
    loads = d.get("loads") or {}
    net_i = d.get("design_current_A") or {}
    panels, verdicts = [], []
    bud = d.get("budget") or {}
    nom = get(d, "corners", "nom") or get(d, "corners", "min") or {}
    if num(bud.get("allocation_W")) is not None:
        verdicts.append(tile("viz.pc.p_in", num(bud.get("p_in_W")), "W", num(bud["allocation_W"]), "<=", digits=2,
                             say=K("viz.pc.p_in_say", p=num(bud.get("p_in_W")) or 0, a=num(bud["allocation_W"]),
                                   m=num(bud.get("margin_W")) or 0, e=100 * (num(nom.get("efficiency")) or 0))))
    elif num(nom.get("efficiency")) is not None:
        verdicts.append(tile("viz.pc.eff", 100 * num(nom["efficiency"]), "%", st="info", digits=1,
                             say=K("viz.pc.eff_say", p=num(nom.get("p_in_W")) or 0, l=num(nom.get("p_loads_W")) or 0)))
    if top.get("elements"):
        nodes = [{"id": "net:" + top.get("source", "source"), "name": raw(top.get("source", "")), "shape": "event",
                  "sub": K("viz.pc.net_i", i=num(net_i.get(top.get("source"))) or num(nom.get("i_in_A")) or 0)}]
        edges, seen = [], {"net:" + top.get("source", "")}
        for e in top["elements"]:
            nid = "el:" + str(e["name"])
            ld = loads.get(e["name"]) or {}
            ev = els.get(e["name"]) or {}
            st = None
            sub = raw(e.get("type") or "")
            if num(ev.get("i_ratio")) is not None:
                st = "pass" if num(ev["i_ratio"]) <= 1 else "fail"
                sub = K("viz.pc.el_ratio", t=raw(e.get("type") or ""), r=100 * num(ev["i_ratio"]))
            elif ld:
                sub = K("viz.pc.load_i", i=1e3 * (num(ld.get("current_a")) or 0))
                if num(ld.get("trip_ratio")) is not None:
                    st = "pass" if num(ld["trip_ratio"]) >= 1 else "fail"
            tip = []
            for k_, lbl in (("current_out_a", "viz.pc.i_out"), ("current_a", "viz.pc.current"), ("loss_w", "viz.pc.loss"),
                            ("loss_w_at_min", "viz.pc.loss"), ("i_rating_a", "viz.pc.rating")):
                if num(ev.get(k_)) is not None:
                    tip.append([lbl, {"raw": f"{num(ev[k_]):.3g}"}])
            nodes.append({"id": nid, "name": raw(e["name"]), "sub": sub, "status": st, "tip": tip,
                          "shape": "load" if e.get("type") == "load" else "box"})
            if e.get("from"):
                src = "net:" + str(e["from"])
                if src not in seen:
                    nodes.append({"id": src, "name": raw(e["from"]), "shape": "event",
                                  "sub": K("viz.pc.net_i", i=num(net_i.get(e["from"])) or 0)})
                    seen.add(src)
                edges.append({"from": src, "to": nid})
            if e.get("to"):
                dst = "net:" + str(e["to"])
                if dst not in seen:
                    nodes.append({"id": dst, "name": raw(e["to"]), "shape": "event",
                                  "sub": K("viz.pc.net_i", i=num(net_i.get(e["to"])) or 0)})
                    seen.add(dst)
                edges.append({"from": nid, "to": dst})
        panels.append(panel("graph", "pc-tree", "viz.pc.tree_title", say="viz.pc.tree_say", nodes=nodes, edges=edges,
                            direction="down", node_label="viz.pc.node", parent_label="viz.pc.fed_from",
                            key=[{"label": "viz.pc.key_net", "cls": "viz-node viz-node-event"}, {"label": "viz.pc.key_element", "cls": "viz-node"}]))
    rated = [(k, v) for k, v in els.items() if num(v.get("i_ratio")) is not None]
    if rated:
        items = [{"name": raw(k), "value": 100 * num(v["i_ratio"]), "limit": 100.0, "cmp": "≤",
                  "status": "pass" if num(v["i_ratio"]) <= 1 else "fail",
                  "note": K("viz.pc.i_of", i=num(v.get("current_a") or v.get("current_out_a")) or 0, r=num(v.get("i_rating_a")) or 0)}
                 for k, v in rated]
        items.sort(key=lambda it: -it["value"])
        panels.append(panel("bars", "pc-rating", "viz.pc.rating_title", say=K("viz.pc.rating_say", e=items[0]["name"], v=items[0]["value"]),
                            unit="%", x={"label": "viz.pc.of_rating", "unit": "%"}, items=items, limit_label="viz.pc.rating"))
    trips = [(k, v) for k, v in loads.items() if num(v.get("trip_ratio")) is not None]
    if trips:
        items = [{"name": raw(k), "value": num(v["trip_ratio"]), "limit": 1.0, "cmp": "≥",
                  "status": "pass" if num(v["trip_ratio"]) >= 1 else "fail"} for k, v in trips]
        panels.append(panel("bars", "pc-trip", "viz.pc.trip_title", say="viz.pc.trip_say", unit="×", scale="log",
                            x={"label": "viz.pc.trip_ratio"}, items=items, limit_label="viz.pc.trip_one"))
    return panels, verdicts


def _traces(r):
    nets = get(r, "data", "nets") or {}
    t = table(r, "widths")
    panels, verdicts = [], []
    rise = []
    for n, v in nets.items():
        dt_lim, dt = num(v.get("dt_K")), num(v.get("dt_at_width_K"))
        if dt is None or dt_lim is None:
            continue
        rise.append({"name": raw(n), "value": dt, "limit": dt_lim, "cmp": "≤", "status": "pass" if dt <= dt_lim + 1e-6 else "fail",
                     "note": K("viz.pc.trace_note", i=num(v.get("current_a")) or 0, w=num(v.get("width_mm")) or 0, g=raw(v.get("governing", "")))})
    if rise:
        rise.sort(key=lambda it: -it["value"] / it["limit"])
        verdicts.append(tile("viz.pc.rise_worst", rise[0]["value"], "K", rise[0]["limit"], "<=", digits=1,
                             say=K("viz.pc.rise_say", n=rise[0]["name"], r=rise[0]["value"], l=rise[0]["limit"])))
        panels.append(panel("bars", "pc-rise", "viz.pc.rise_title", say="viz.pc.rise_bars_say", unit="K",
                            x={"label": "viz.pc.rise", "unit": "K"}, items=rise, limit_label="viz.pc.rise_lim"))
    cur = [{"name": raw(n), "value": num(v.get("width_mm")), "limit": max(num(v.get("width_ipc2221_mm")) or 0, num(v.get("width_brooks_adam_mm")) or 0,
                                                                         num(v.get("width_drop_mm")) or 0, num(v.get("min_width_mm")) or 0),
            "cmp": "≥"} for n, v in nets.items() if num(v.get("width_mm")) is not None]
    for it in cur:
        it["status"] = "pass" if it["value"] >= it["limit"] - 1e-3 else "fail"
    if cur:
        panels.append(panel("bars", "pc-width", "viz.pc.width_title", say="viz.pc.width_say", unit="mm",
                            x={"label": "viz.pc.width", "unit": "mm"}, items=cur, limit_label="viz.pc.width_needed"))
    if t:
        i_n, i_d = col(t, "net"), col(t, "drop mv")
        items = [{"name": raw(row[i_n]), "value": num(row[i_d])} for row in t["rows"] if num(row[i_d]) is not None]
        if items:
            panels.append(panel("bars", "pc-drop", "viz.pc.drop_title", say="viz.pc.drop_say", unit="mV",
                                x={"label": "viz.pc.drop", "unit": "mV"}, items=items))
    return panels, verdicts


def _thermal(r):
    parts = get(r, "data", "parts") or {}
    items = [{"name": raw(n), "value": num(v.get("tj_C")), "limit": num(v.get("tj_limit_C")), "cmp": "≤",
              "status": "pass" if (num(v.get("tj_C")) or 0) <= (num(v.get("tj_limit_C")) or 1e9) else "fail"}
             for n, v in parts.items() if num(v.get("tj_C")) is not None]
    verdicts = []
    if items:
        w = min(items, key=lambda it: (it["limit"] or 1e9) - it["value"])
        verdicts.append(tile("viz.pc.tj", w["value"], "°C", w["limit"], "<=", digits=1,
                             say=K("viz.pc.tj_say", p=w["name"], t=w["value"], l=w["limit"] or 0, m=(w["limit"] or 0) - w["value"])))
    return ([panel("bars", "pc-tj", "viz.pc.tj_title", say=K("viz.pc.tj_bars_say", e=num(get(r, "data", "edge_temperature_C")) or 0),
                   unit="°C", x={"label": "viz.pc.tj_axis", "unit": "°C"}, items=items, limit_label="viz.pc.tj_limit")] if items else []), verdicts


def _derating(r):
    rows = get(r, "data", "rows") or []
    items = []
    for x in rows:
        s = num(x.get("stress"))
        lim = x.get("limits")
        lv = None
        if isinstance(lim, dict):
            vals = [num(v) for v in lim.values() if num(v) is not None]
            lv = min(vals) if vals else None
        elif isinstance(lim, (list, tuple)):
            vals = [num(v) for v in lim if num(v) is not None]
            lv = min(vals) if vals else None
        if s is None:
            continue
        items.append({"name": raw(f"{x.get('ref')} · {x.get('parameter')}"), "value": 100 * s,
                      "limit": 100 * lv if lv is not None else None, "cmp": "≤",
                      "status": ("pass" if x.get("passes") not in (False,) and (lv is None or s <= lv + 1e-9) else "fail")})
    if not items:
        return [], []
    return [panel("bars", "pc-derate", "viz.pc.derate_title", say="viz.pc.derate_say", unit="%",
                  x={"label": "viz.dep.stress", "unit": "%"}, items=items, limit_label="viz.dep.allowed")], []
