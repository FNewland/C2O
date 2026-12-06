"""fe_bridge: first mode per axis and support against the launcher's minimum frequency, effective
mass per mode, margins of safety from the FE stresses, beam element errors against closed form."""
from __future__ import annotations

import re

from ._generic import with_generic
from ._h import K, col, get, num, panel, raw, table, tile


def adapt(r):
    fn = {"frame6u": _frame, "beam": _beam, "plate": _beam}.get(r.get("kind"))
    if fn is None:
        return None
    panels, verdicts = fn(r)
    out = with_generic(r, panels, verdicts)
    out["panels"] = [p for p in out["panels"] if not p["id"].startswith("gen-table") and p["id"] != "gen-limits"]
    return out


def _req(r):
    for c in r.get("checks") or []:
        m = re.search(r"first mode >= ([\d.]+) Hz", c.get("name", ""))
        if m:
            return float(m.group(1))
    return None


def _frame(r):
    d = r["data"]
    req = _req(r)
    items, verdicts, panels = [], [], []
    for sup in ("A", "B"):
        ma = d.get(f"modal_{sup}") or {}
        for ax in "xyz":
            f = num(get(ma, f"first_{ax}", "f_Hz"))
            if f is None:
                continue
            items.append({"name": K("viz.fe.first_ax", s=raw(sup), a=raw(ax.upper())), "value": f, "limit": req, "cmp": "≥",
                          "status": ("pass" if f >= req else "fail") if req else None,
                          "note": K("viz.fe.meff", m=num(get(ma, f"first_{ax}", "meff_kg")) or 0, n=num(get(ma, f"first_{ax}", "mode")) or 0)})
    if items:
        w = min(items, key=lambda it: it["value"])
        verdicts.append(tile("viz.fe.f1", w["value"], "Hz", req, ">=", digits=1,
                             say=K("viz.fe.f1_say", f=w["value"], r=req or 0, m=w["value"] - (req or 0), w=w["name"])))
        panels.append(panel("bars", "fe-modes", "viz.fe.modes_title", say=K("viz.fe.modes_say", r=req or 0), unit="Hz",
                            x={"label": "viz.fe.freq", "unit": "Hz"}, items=items, limit_label="viz.fe.min_freq"))
    t = table(r, "modes")
    if t:
        i_s, i_f = col(t, "support"), col(t, "f hz")
        meff = [j for j, h in enumerate(t["head"]) if str(h).startswith("m_eff")]
        rows = [row for row in t["rows"] if str(row[i_s]) == "A"]
        groups = [{"name": K("viz.fe.mode_at", n=row[1], f=num(row[i_f]) or 0),
                   "parts": [{"name": raw(t["head"][j].replace("m_eff ", "").replace(" kg", "")), "value": num(row[j])} for j in meff]}
                  for row in rows]
        mass = num(d.get("mass_python_kg"))
        for g in groups:
            g["total"] = {"value": mass, "label": "viz.fe.total_mass"} if mass else None
        panels.append(panel("stack", "fe-meff", "viz.fe.meff_title", say="viz.fe.meff_say", unit="kg",
                            x={"label": "viz.fe.meff_axis", "unit": "kg"}, groups=groups[:12], total_label="viz.fe.total_mass"))
    t = table(r, "margins")
    if t:
        i_p, i_y, i_u = col(t, "part"), col(t, "mos yield"), col(t, "mos ult")
        items = []
        for row in t["rows"]:
            for j, lbl in ((i_y, "viz.fe.yield"), (i_u, "viz.fe.ultimate")):
                v = num(row[j])
                if v is not None:
                    items.append({"name": K("viz.fe.part_mos", p=raw(row[i_p]), k=K(lbl)), "value": v, "limit": 0.0, "cmp": "≥",
                                  "status": "pass" if v >= 0 else "fail"})
        if items:
            items.sort(key=lambda it: it["value"])
            panels.append(panel("bars", "fe-mos", "viz.fe.mos_title", say=K("viz.fe.mos_say", m=items[0]["value"]), unit="",
                                x={"label": "viz.fe.mos"}, items=items, limit_label="viz.fe.zero"))
    return panels, verdicts


def _beam(r):
    runs = get(r, "data", "runs") or []
    tol = {}
    for c in r.get("checks") or []:
        m = re.match(r"(\w+): f1 and tip deflection within ([\d.]+) %", c.get("name", ""))
        if m:
            tol[m.group(1)] = float(m.group(2))
    items = []
    for x in runs:
        lim = tol.get(x.get("kind"))
        for key, lbl in (("err_f1_pct", "viz.fe.err_f1"), ("err_defl_pct", "viz.fe.err_defl")):
            v = num(x.get(key))
            if v is None:
                continue
            items.append({"name": K("viz.fe.run_of", e=raw(x.get("kind")), q=K(lbl)), "value": abs(v), "limit": lim, "cmp": "≤",
                          "status": ("pass" if abs(v) <= lim else "fail") if lim else None,
                          "note": K("viz.fe.signed", v=v)})
    if not items:
        return [], []
    closed = get(r, "data", "closed") or {}
    return [panel("bars", "fe-err", "viz.fe.err_title", say=K("viz.fe.err_say", f=num(closed.get("f1_Hz")) or 0,
                                                              t=1e3 * (num(closed.get("tip_defl_m")) or 0)),
                  unit="%", x={"label": "viz.fe.err", "unit": "%"}, items=items, limit_label="viz.fe.tol")], []
