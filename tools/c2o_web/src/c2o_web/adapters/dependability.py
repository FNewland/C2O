"""dependability: fault tree, reliability over time against the target, FMECA criticality matrix,
derating stress against the allowed ratio, failure rate by part."""
from __future__ import annotations

import re

from ._generic import with_generic
from ._h import K, col, get, num, panel, raw, sci, series, table, tile


def adapt(r):
    fn = {"fta": _fta, "rbd": _rbd, "fmeca": _fmeca, "derate": _derate, "partscount": _parts}.get(r.get("kind"))
    if fn is None:
        return None
    panels, verdicts = fn(r)
    out = with_generic(r, panels, verdicts)
    out["panels"] = [p for p in out["panels"] if not p["id"].startswith("gen-table") and not (panels and p["id"] == "gen-limits")]
    return out


def _fta(r):
    d = r["data"]
    tree, q = d.get("tree") or {}, d.get("q") or {}
    exact = num(d.get("exact"))
    verdicts = [tile("viz.dep.top", exact, "", digits=4, st="info",
                     say=K("viz.dep.top_say", q=sci(exact), n=len(d.get("cut_sets") or [])))] if exact is not None else []
    panels = []
    gates = tree.get("gates") or {}
    if gates:
        nodes, edges = [], []
        for g, spec in gates.items():
            typ = spec.get("type", "or")
            shape = typ if typ in ("and", "or") else ("vote" if typ == "vote" else "or")
            sub = K("viz.dep.vote", k=spec.get("k"), n=len(spec.get("inputs") or [])) if typ == "vote" else ""
            nodes.append({"id": g, "name": raw(g), "shape": shape, "sub": sub or None,
                          "status": None})
            for x in spec.get("inputs") or []:
                edges.append({"from": g, "to": x})
        for e, v in q.items():
            nodes.append({"id": e, "name": raw(e), "shape": "event", "sub": K("viz.dep.q", q=sci(v, 2)),
                          "tip": [["viz.dep.prob", {"raw": f"{num(v):.3e}"}]]})
        # a fault tree reads from the top event down: invert the edges' direction for layering
        panels.append(panel("graph", "dep-tree", K("viz.dep.tree_title", top=raw(tree.get("top", ""))),
                            say=K("viz.dep.tree_say", q=sci(exact), n=len(q)), nodes=nodes, edges=edges,
                            direction="down", gate_room=True, node_label="viz.dep.event_or_gate",
                            parent_label="viz.dep.above"))
    imp = d.get("importance") or []
    if imp:
        items = sorted(({"name": raw(x["event"]), "value": 100 * num(x.get("fv"))} for x in imp
                        if num(x.get("fv")) is not None), key=lambda it: -it["value"])
        panels.append(panel("bars", "dep-fv", "viz.dep.fv_title", say=K("viz.dep.fv_say", e=items[0]["name"], v=items[0]["value"]),
                            unit="%", x={"label": "viz.dep.fv", "unit": "%"}, items=items))
    return panels, verdicts


def _rbd(r):
    d = r["data"]
    rt = d.get("r_of_t") or {}
    req = d.get("requirement") or {}
    T = num(d.get("mission_time_h"))
    nums = d.get("numbers") or {}
    rm = next((num(v) for k, v in nums.items() if k.startswith("R@")), None)
    verdicts, panels = [], []
    if rm is not None:
        lim = num(req.get("R_min"))
        verdicts.append(tile("viz.dep.r_mission", rm, "", lim, ">=", digits=4,
                             say=K("viz.dep.r_say", r=rm, y=(T or 0) / 8766.0, req=lim if lim is not None else 0,
                                   m=(rm - lim) if lim is not None else 0) if lim is not None
                             else K("viz.dep.r_say_nolim", r=rm, y=(T or 0) / 8766.0)))
    if rt.get("t_h") and rt.get("R"):
        yrs = [num(t) / 8766.0 for t in rt["t_h"]]
        lines = [series("viz.dep.system", yrs, rt["R"])]
        if rt.get("R_single_string"):
            lines.append(series("viz.dep.single_string", yrs, rt["R_single_string"], dash="5 3"))
        hl = [{"y": num(req["R_min"]), "label": "viz.dep.target"}] if num(req.get("R_min")) is not None else []
        vl = [{"x": num(req.get("at_h") or T) / 8766.0, "label": "viz.dep.mission_end"}] if (req.get("at_h") or T) else []
        panels.append(panel("line", "dep-rt", "viz.dep.rt_title" if hl else "viz.dep.rt_title_nolim",
                            say=K("viz.dep.rt_say" if hl else "viz.dep.rt_say_nolim", r=rm or 0, y=(T or 0) / 8766.0),
                            x={"label": "viz.ax.time", "unit": "yr"}, y={"label": "viz.dep.reliability", "zero": False},
                            series=lines, hlines=hl, vlines=vl, area=False))
        blocks = rt.get("blocks") or {}
        if blocks and T:
            k = min(range(len(rt["t_h"])), key=lambda i: abs(num(rt["t_h"][i]) - T))
            items = sorted(({"name": raw(n), "value": 100 * (1 - num(v[k]))} for n, v in blocks.items() if num(v[k]) is not None),
                           key=lambda it: -it["value"])[:20]
            panels.append(panel("bars", "dep-blocks", "viz.dep.blocks_title",
                                say=K("viz.dep.blocks_say", b=items[0]["name"], v=items[0]["value"], y=T / 8766.0),
                                unit="%", x={"label": "viz.dep.unrel", "unit": "%"}, items=items))
    return panels, verdicts


_SEV = re.compile(r"^\s*(\d+)")


def _fmeca(r):
    t = table(r, "worksheet")
    if not t:
        return [], []
    i_s, i_p, i_c, i_crit, i_id = col(t, "severity"), col(t, "pn"), col(t, "cn"), col(t, "critical"), col(t, "id")
    i_spf = col(t, "spf")
    sev_names, cells = {}, {}
    n_crit = 0
    for row in t["rows"]:
        m = _SEV.match(str(row[i_s]))
        if not m:
            continue
        sev = int(m.group(1))
        sev_names[sev] = str(row[i_s])
        pn = int(num(row[i_p]) or 0)
        crit = str(row[i_crit]).lower() in ("yes", "true", "oui")
        n_crit += crit
        c = cells.setdefault((sev, pn), {"n": 0, "crit": False, "ids": []})
        c["n"] += 1
        c["crit"] = c["crit"] or crit
        c["ids"].append(str(row[i_id]))
    sevs = sorted(sev_names)                  # 1 (catastrophic) on top
    pns = sorted({p for _, p in cells} | {1, 2, 3, 4})
    rows = [raw(sev_names[s]) for s in sevs]
    grid = [[({"v": {"raw": str(cells[(s, p)]["n"])}, "status": "fail" if cells[(s, p)]["crit"] else "pass"}
              if (s, p) in cells else {}) for p in pns] for s in sevs]
    n_spf = sum(1 for row in t["rows"] if i_spf is not None and str(row[i_spf]).lower() in ("yes", "true", "oui"))
    verdicts = [tile("viz.dep.n_critical", float(n_crit), "", st="info", digits=0,
                     say=K("viz.dep.crit_say", c=n_crit, n=len(t["rows"]), s=n_spf))]
    panels = [panel("matrix", "dep-crit", "viz.dep.crit_title", say=K("viz.dep.crit_matrix_say", c=n_crit),
                    corner="viz.dep.sev_pn", rows=rows, cols=[K("viz.dep.pn", p=p) for p in pns], cells=grid,
                    key=[{"v": "✗", "label": "viz.dep.key_critical"}, {"v": "✓", "label": "viz.dep.key_not_critical"}])]
    if i_c is not None:
        items = sorted(({"name": raw(f"{row[i_id]} {row[col(t, 'item')]}"), "value": num(row[i_c])}
                        for row in t["rows"] if num(row[i_c]) is not None), key=lambda it: -it["value"])[:15]
        panels.append(panel("bars", "dep-cn", "viz.dep.cn_title", say="viz.dep.cn_say", unit="",
                            x={"label": "viz.dep.cn"}, items=items))
    return panels, verdicts


def _derate(r):
    t = table(r, "stress")
    if not t:
        return [], []
    i_p, i_par, i_s, i_a = col(t, "part"), col(t, "parameter"), col(t, "stress ratio"), col(t, "allowed ratio")
    items = []
    for row in t["rows"]:
        s, a = num(row[i_s]), num(row[i_a])
        if s is None or a is None:
            continue
        items.append({"name": raw(f"{row[i_p]} · {row[i_par]}"), "value": 100 * s, "limit": 100 * a, "cmp": "≤",
                      "status": "pass" if s <= a + 1e-12 else "fail"})
    items.sort(key=lambda it: it["value"] - it["limit"], reverse=True)
    verdicts = []
    if items:
        w = items[0]
        verdicts.append(tile("viz.dep.stress_worst", w["value"], "%", w["limit"], "<=", digits=0,
                             say=K("viz.dep.stress_say", p=w["name"], v=w["value"], a=w["limit"], m=w["limit"] - w["value"])))
    tj = get(r, "data", "numbers") or {}
    for k, v in tj.items():
        if k.startswith("tj:"):
            part = k[3:]
            lim = num(tj.get(f"tj_limit:{part}"))
            verdicts.append(tile(K("viz.dep.tj", p=raw(part)), num(v), "°C", lim, "<=", digits=0,
                                 say=K("viz.dep.tj_say", t=num(v), l=lim or 0, m=num(tj.get(f"tj_margin:{part}")) or 0)))
    panels = [panel("bars", "dep-stress", "viz.dep.stress_title", say="viz.dep.stress_bars_say", unit="%",
                    x={"label": "viz.dep.stress", "unit": "%"}, items=items, limit_label="viz.dep.allowed")] if items else []
    return panels, verdicts


def _parts(r):
    d = r["data"]
    t = table(r, "parts")
    verdicts = []
    if num(d.get("R")) is not None:
        verdicts.append(tile("viz.dep.r_mission", num(d["R"]), "", digits=4, st="info",
                             say=K("viz.dep.parts_say", f=num(d.get("fit")), m=num(d.get("mtbf_h")))))
    panels = []
    if t:
        i_p, i_f = col(t, "part"), col(t, "fit")
        i_f = next((i for i, h in enumerate(t["head"]) if str(h).strip().upper() == "FIT"), i_f)
        items = sorted(({"name": raw(row[i_p]), "value": num(row[i_f])} for row in t["rows"] if num(row[i_f]) is not None),
                       key=lambda it: -it["value"])
        panels.append(panel("bars", "dep-fit", "viz.dep.fit_title", say=K("viz.dep.fit_say", p=items[0]["name"], f=items[0]["value"]),
                            unit="FIT", x={"label": "viz.dep.fit", "unit": "FIT"}, items=items))
    return panels, verdicts
