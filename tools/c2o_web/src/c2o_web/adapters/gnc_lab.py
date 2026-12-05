"""gnc_lab: detumble rate decay, phase margin per mode and axis; other kinds use the generic view."""
from __future__ import annotations

import re

from ._generic import with_generic
from ._h import K, check, get, num, panel, raw, series, vs


def adapt(r):
    panels = []
    if r.get("kind") == "control":
        s = (r.get("series") or {}).get("bdot")
        if isinstance(s, list) and len(s) == 2 and s[0]:
            t_min = [float(v) / 60.0 for v in s[0]]
            _, lim = vs(check(r, "detumble within"))
            panels.append(panel("line", "gn-detumble", "viz.gn.detumble_title",
                                say=K("viz.gn.detumble_say", t=(num(get(r, "data", "bdot", "simulated_exit_s")) or 0) / 60.0),
                                x={"label": "viz.ax.time", "unit": "min"}, y={"label": "viz.gn.rate", "unit": "°/s", "zero": True},
                                series=[series("viz.gn.rate", t_min, s[1])],
                                vlines=[{"x": lim / 60.0, "label": "viz.gn.allowed"}] if lim and lim / 60.0 <= 1.5 * t_min[-1] else []))
        loops = get(r, "data", "loops") or {}
        req = None
        for c in r.get("checks") or []:
            m = re.search(r">= ([\d.]+) deg", c.get("detail", ""))
            if m and "phase margin" in c["name"].lower():
                req = float(m.group(1))
        items = []
        for mode, lp in loops.items():
            for ax in (lp or {}).get("axes") or []:
                pm = num(ax.get("phase_margin_delay_deg"))
                if pm is not None:
                    items.append({"name": raw(f"{mode} · {ax.get('axis')}"), "value": pm, "limit": req, "cmp": "≥",
                                  "status": ("pass" if pm >= req else "fail") if req is not None else None,
                                  "note": K("viz.gn.crossover", w=num(ax.get("crossover_rad_s")))})
        if items:
            panels.append(panel("bars", "gn-pm", "viz.gn.pm_title", say="viz.gn.pm_say", unit="°",
                                x={"label": "viz.gn.pm", "unit": "°"}, items=items))
    out = with_generic(r, panels)
    if panels:
        out["panels"] = [p for p in out["panels"] if p["id"] != "gen-table-1"]
    return out
