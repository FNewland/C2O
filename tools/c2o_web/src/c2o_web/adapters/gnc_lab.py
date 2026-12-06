"""gnc_lab: detumble rate decay, phase margin per mode and axis; other kinds use the generic view."""
from __future__ import annotations

import re

from ._generic import with_generic
from ._h import K, check, get, num, panel, raw, series, vs


def adapt(r):
    panels = []
    if r.get("kind") == "export":
        g = get(r, "data", "gains_in_simulator") or {}
        if g:
            panels.append(panel("matrix", "gn-gains", "viz.gn.gains_title", say="viz.gn.gains_say", corner="viz.gn.mode",
                                rows=[raw(m) for m in g], cols=[{"raw": "Kp (N m/rad)"}, {"raw": "Kd (N m s/rad)"}],
                                cells=[[{"v": {"raw": f"{num(v.get(k)):.3e}" if num(v.get(k)) is not None else "–"}} for k in ("kp", "kd")]
                                       for v in g.values()]))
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
        panels += _bode(loops, req)
    out = with_generic(r, panels)
    if panels:
        out["panels"] = [p for p in out["panels"] if p["id"] != "gen-table-1"]
    return out


def _bode(loops, req):
    """Open-loop gain and phase (axis X: the gains scale with inertia, so the axes share one
    response) for the mode with the smallest phase margin and NOMINAL, as two charts on one
    frequency axis from a decade below to a decade above crossover; crossover and margin marked."""
    cand = []
    for mode, lp in (loops or {}).items():
        b = lp.get("bode") or {}
        ax = next(iter(b.values()), None) if b else None
        axd = next((a for a in lp.get("axes") or [] if a.get("axis") == "X"), (lp.get("axes") or [{}])[0])
        pm, wc = num(axd.get("phase_margin_delay_deg")), num((ax or {}).get("crossover_rad_s"))
        if ax and ax.get("w_rad_s") and pm is not None and wc:
            cand.append((pm, mode, ax, wc))
    if not cand:
        return []
    cand.sort(key=lambda c: c[0])
    pick = [cand[0]] + [c for c in cand[1:] if c[1] == "NOMINAL"][:1]
    lo = min(c[3] for c in pick) / 10.0
    hi = max(c[3] for c in pick) * 10.0
    gain, phase, marks, vl = [], [], [], []
    for pm, mode, ax, wc in pick:
        keep = [i for i, w in enumerate(ax["w_rad_s"]) if lo <= w <= hi]
        w = [ax["w_rad_s"][i] for i in keep]
        gain.append(series(mode, w, [ax["gain_db"][i] for i in keep]))
        phase.append(series(mode, w, [ax["phase_deg"][i] for i in keep]))
        marks.append({"x": wc, "y": pm - 180.0, "label": K("viz.gn.pm_mark", m=raw(mode), p=pm)})
        vl.append({"x": wc, "label": K("viz.gn.wc_mark", m=raw(mode))})
    worst = pick[0]
    say_g = K("viz.gn.gain_say", w=worst[3])
    say_p = K("viz.gn.phase_say", m=raw(worst[1]), p=worst[0], r=req or 0, d=worst[0] - (req or 0))
    return [panel("line", "gn-bode-gain", "viz.gn.bode_gain", say=say_g, x={"label": "viz.gn.freq", "unit": "rad/s", "scale": "log"},
                  y={"label": "viz.gn.gain", "unit": "dB"}, series=gain, hlines=[{"y": 0.0, "label": "viz.gn.zero_db"}],
                  vlines=vl[:1], area=False),
            panel("line", "gn-bode-phase", "viz.gn.bode_phase", say=say_p, x={"label": "viz.gn.freq", "unit": "rad/s", "scale": "log"},
                  y={"label": "viz.gn.phase", "unit": "°"}, series=phase,
                  hlines=[{"y": -180.0, "label": "viz.gn.minus180"}] + ([{"y": (req or 0) - 180.0, "label": "viz.gn.pm_req_line"}] if req else []),
                  markers=marks[:1], vlines=vl[:1], area=False)]
