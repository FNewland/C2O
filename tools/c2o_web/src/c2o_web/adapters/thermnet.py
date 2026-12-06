"""thermnet: node temperatures over the orbit, ranges against limits, the node layout."""
from __future__ import annotations

import re

from ._h import K, check, col, get, num, panel, raw, series, spans, table, tile

NICE = {"panel_px": "+X panel", "panel_mx": "−X panel", "panel_py": "+Y panel", "panel_my": "−Y panel",
        "panel_pz": "+Z panel", "panel_mz": "−Z panel", "wing_py": "+Y wing", "wing_my": "−Y wing"}
SHORT = {"panel_px": "+X", "panel_mx": "−X", "panel_py": "+Y", "panel_my": "−Y", "panel_pz": "+Z", "panel_mz": "−Z",
         "wing_py": "+Y wing", "wing_my": "−Y wing"}
MAX_LINES = 8


def _limits(t):
    """node -> (lo, hi, cold margin, hot margin) from the nodes table's text."""
    out = {}
    if not t:
        return out
    i_n, i_l, i_c, i_h = col(t, "node"), col(t, "limits"), col(t, "cold margin"), col(t, "hot margin")
    if i_l is None:
        return out
    for row in t["rows"]:
        lim = str(row[i_l])
        m = re.findall(r"[+\-−]?\d+(?:\.\d+)?", lim.replace("−", "-"))
        if len(m) >= 2:
            out[str(row[i_n])] = (float(m[0]), float(m[1]), num(row[i_c]) if i_c is not None else None,
                                  num(row[i_h]) if i_h is not None else None)
    return out


def adapt(r):
    if r.get("kind") == "viewfactor":
        return _viewfactor(r)
    if r.get("kind") != "orbit":
        return None
    d = r["data"]
    env = get(d, "environment", "name", default="")
    t_nodes = table(r, "nodes")
    lim = _limits(t_nodes)
    if d.get("limits_c"):                  # the numbers the tool gives (no table text parsing)
        lim = {n: (num(v.get("low")), num(v.get("high")), num(v.get("cold_margin_k")), num(v.get("hot_margin_k")))
               for n, v in d["limits_c"].items()}
    unc = None
    for c in r.get("checks") or []:
        m = re.search(r"with ([\d.]+) K uncertainty", c.get("name", ""))
        if m:
            unc = float(m.group(1))
    per = get(d, "periodic", "nodes_c") or {}
    steady = get(d, "steady", "T_c") or {}
    verdicts, panels = [], []

    # verdict: the smallest margin among nodes with limits
    if lim:
        worst = min(lim.items(), key=lambda kv: min(v for v in kv[1][2:] if v is not None))
        name, (lo, hi, mc, mh) = worst
        m = min(mc, mh)
        verdicts.append(tile("viz.th.margin", m, "K", 0.0, ">=", digits=1,
                             say=K("viz.th.margin_say", node=raw(NICE.get(name, name)), cold=mc, hot=mh, u=unc or 0)))
    heat = table(r, "heaters")
    if heat:
        i_n, i_d = col(heat, "heater"), col(heat, "duty")
        duties = [(row[i_n], num(row[i_d])) for row in heat["rows"] if num(row[i_d]) is not None]
        if duties:
            hn, hd = max(duties, key=lambda x: x[1])
            hc = check(r, str(hn), "duty")
            verdicts.append(tile("viz.th.duty", 100 * hd, "%", 70.0 if hc else None, "<=", digits=0,
                                 say=K("viz.th.duty_say", node=raw(hn), d=100 * hd)))
    conv = check(r, "steady state")
    if conv is not None:
        verdicts.append(tile("viz.th.converged", None, st="pass" if conv["passed"] else "fail",
                             text="viz.th.reached" if conv["passed"] else "viz.th.not_reached",
                             say=K("viz.th.converged_say", detail=raw(conv.get("detail", "")))))

    # temperatures over one orbit
    tr = get(d, "_plot", "trace") or {}
    if tr.get("t_s") and tr.get("nodes"):
        t_min = [float(v) / 60.0 for v in tr["t_s"]]
        order = list(tr["nodes"])
        names = sorted(order, key=lambda n: (n not in lim, order.index(n)))
        lines = [series(NICE.get(n, n), t_min, tr["nodes"][n]) for n in names[:MAX_LINES]]
        bands = spans(t_min, tr.get("lit") or [], on=False) if tr.get("lit") else []
        hl = []
        if len(lim) == 1:
            (lo, hi, _, _), = lim.values()
            hl = [{"y": lo, "label": "viz.th.low_limit"}, {"y": hi, "label": "viz.th.high_limit"}]
        panels.append(panel("line", "th-orbit", K("viz.th.orbit_title", case=raw(env)),
                            say=K("viz.th.orbit_say", n=len(lines), total=len(names)),
                            x={"label": "viz.ax.time", "unit": "min"}, y={"label": "viz.ax.temp", "unit": "°C"},
                            series=lines, bands=[[round(a, 2), round(b, 2)] for a, b in bands], bands_label="viz.eclipse",
                            hlines=hl, area=False))
    # ranges against limits
    if per:
        items = []
        for n, v in per.items():
            it = {"name": raw(NICE.get(n, n)), "lo": num(v.get("min")), "hi": num(v.get("max")), "mean": num(v.get("mean"))}
            if n in lim:
                lo, hi, mc, mh = lim[n]
                it.update(lim_lo=lo, lim_hi=hi, unc=unc or None,
                          status="pass" if min(mc, mh) >= 0 else "fail",
                          margin_text=K("viz.th.margins", cold=mc, hot=mh))
            items.append(it)
        items.sort(key=lambda it: (it.get("lim_lo") is None, it["name"]["raw"]))
        panels.append(panel("ranges", "th-ranges", "viz.th.ranges_title",
                            say=K("viz.th.ranges_say", n=len(lim)) if lim else "viz.th.ranges_say_nolim",
                            unit="°C", x={"label": "viz.ax.temp", "unit": "°C"}, items=items, range_label="viz.th.orbit_range"))
    # node layout coloured by mean (orbit) or steady temperature
    temps = {n: num(v.get("mean")) for n, v in per.items()} if per else {n: num(v) for n, v in steady.items()}
    if temps:
        nodes = []
        for n, v in temps.items():
            nd = {"id": n, "name": NICE.get(n, n), "short": SHORT.get(n, n), "value": v}
            if per and n in per:
                nd["lo"], nd["hi"] = num(per[n].get("min")), num(per[n].get("max"))
            if n in lim:
                nd["lim_lo"], nd["lim_hi"] = lim[n][0], lim[n][1]
                nd["status"] = "pass" if min(lim[n][2], lim[n][3]) >= 0 else "fail"
            nodes.append(nd)
        lk = d.get("links") or {}
        links = [[a, b, g, "cond"] for a, b, g in lk.get("conductive") or []] + [[a, b, g, "rad"] for a, b, g in lk.get("radiative") or []]
        panels.append(panel("network", "th-layout", K("viz.th.layout_title", case=raw(env)), links=links,
                            say="viz.th.layout_say" if per else "viz.th.layout_say_steady",
                            unit="°C", nodes=nodes, mid=15, step=10,
                            value_label="viz.mean" if per else "viz.th.steady"))
    # absorbed heat per face (face-flux cases)
    if t_nodes and col(t_nodes, "q_abs") is not None:
        i_n, i_q = col(t_nodes, "node"), col(t_nodes, "q_abs")
        faces = {}
        for row in t_nodes["rows"]:
            n = str(row[i_n])
            if n.startswith("panel_") and num(row[i_q]) is not None:
                faces[n[6:]] = {"value": num(row[i_q]), "label": SHORT.get(n, n)}
        if len(faces) >= 4 and any(f["value"] > 0 for f in faces.values()):
            panels.append(panel("cubenet", "th-faces", "viz.th.faces_title", say="viz.th.faces_say", unit="W", faces=faces))
    return {"verdicts": verdicts, "panels": panels}


def _viewfactor(r):
    items = []
    for name, it in (get(r["data"], "items") or {}).items():
        if isinstance(it, dict) and num(it.get("F")) is not None:
            items.append({"name": raw(name.replace("_", " ")), "value": num(it.get("F")), "note": raw(it.get("check", ""))})
    if not items:
        return None
    return {"verdicts": [], "panels": [panel("bars", "th-vf", "viz.th.vf_title", say="viz.th.vf_say", unit="",
                                             x={"label": "viz.th.vf"}, items=items)]}
