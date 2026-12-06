"""launch_if: the dispenser envelope and the centre of gravity against its allowed box (plan view to
scale), mass against the slot limit, the compliance matrix by status, timers against the rules,
inhibit counts against the requirement, procurement float."""
from __future__ import annotations

from ._generic import with_generic
from ._h import K, col, get, num, panel, raw, table, tile

VERDICT = {"pass": "pass", "fail": "fail", "open": "warn", "info": "info"}


def adapt(r):
    fn = {"fit": _fit, "massprops": _massprops, "icd": _icd, "inhibits": _inhibits, "timeline": _timeline,
          "procurement": _procurement}.get(r.get("kind"))
    if fn is None:
        return None
    panels, verdicts = fn(r)
    out = with_generic(r, panels, verdicts)
    if panels:
        out["panels"] = [p for p in out["panels"] if not p["id"].startswith("gen-table") and not (panels and p["id"] == "gen-limits")]
    return out


def _cg_plan(pid, title, env, cg, box, moves=()):
    """Spacecraft y-z plane: envelope (to scale), allowed CoG box, CoG point(s)."""
    rects, pts = [], []
    if env and len(env) == 3:
        rects.append({"x0": -env[1] / 2, "x1": env[1] / 2, "y0": -env[2] / 2, "y1": env[2] / 2, "role": "body",
                      "label": "viz.li.envelope"})
    if box and len(box) == 3:
        rects.append({"x0": -box[1], "x1": box[1], "y0": -box[2], "y1": box[2], "role": "allowed", "label": "viz.li.cg_box"})
    if cg and len(cg) == 3:
        inside = box is None or (abs(cg[1]) <= box[1] and abs(cg[2]) <= box[2] and abs(cg[0]) <= box[0])
        pts.append({"x": cg[1], "y": cg[2], "label": "viz.li.cg", "status": "pass" if inside else "fail"})
    for m in moves:
        c = m.get("cg_mm") or []
        if len(c) == 3:
            pts.append({"x": c[1], "y": c[2], "label": raw(m.get("name", "")), "status": "info"})
    return panel("plan", pid, title, say=K("viz.li.cg_say", y=cg[1] if cg else 0, z=cg[2] if cg else 0,
                                          by=box[1] if box else 0, bz=box[2] if box else 0),
                 unit="mm", x={"label": "viz.li.y", "unit": "mm"}, y={"label": "viz.li.z", "unit": "mm"},
                 rects=rects, points=pts, point_label="viz.li.cg")


def _matrix(t):
    i_n, i_r, i_v, i_l, i_m, i_s = (col(t, "no."), col(t, "requirement"), col(t, "value"), col(t, "limit"),
                                    col(t, "margin"), col(t, "verdict"))
    rows = [raw(f"{row[i_n]} {row[i_r]}") for row in t["rows"]]
    cells = [[{"v": raw(row[i_v])}, {"v": raw(row[i_l])}, {"v": raw(row[i_m])},
              {"status": VERDICT.get(str(row[i_s]).lower(), "info"), "v": raw(row[i_s])}] for row in t["rows"]]
    return panel("matrix", "li-matrix", "viz.li.matrix_title", say="viz.li.matrix_say", corner="viz.li.rule",
                 rows=rows, cols=["viz.li.value", "viz.li.limit", "viz.li.margin", "viz.status"], cells=cells)


def _fit(r):
    d = r["data"]
    m = d.get("mass") or {}
    cg = d.get("cg") or {}
    verdicts, panels = [], []
    if num(m.get("mass_kg")) is not None:
        verdicts.append(tile("viz.li.mass", num(m["mass_kg"]), "kg", num(m.get("limit_kg")), "<=", digits=2,
                             # three decimals: 12.378 kg must not read as the former 12.40 kg
                             say=K("viz.li.mass_say", m=raw(f'{num(m["mass_kg"]):.3f}'),
                                   l=raw(f'{(num(m.get("limit_kg")) or 0):.2f}'),
                                   r=num(m.get("margin_kg")) or 0, p=num(m.get("margin_pct_of_limit")) or 0, d=raw(d.get("dispenser", "")))))
    c = d.get("matrix_counts") or {}
    if c:
        verdicts.append(tile("viz.li.rules_failed", num(c.get("fail")), "", 0.0, "<=", digits=0,
                             say=K("viz.li.rules_say", p=num(c.get("pass")) or 0, f=num(c.get("fail")) or 0, o=num(c.get("open")) or 0)))
    if cg.get("cg_mm"):
        panels.append(_cg_plan("li-plan", K("viz.li.plan_title", d=raw(d.get("dispenser", "")), s=raw(d.get("slot", ""))),
                               d.get("envelope_mm"), cg["cg_mm"], cg.get("box_mm_spacecraft_axes")))
    tab = table(r, "mass_table")
    if tab:
        i_d, i_l = col(tab, "dispenser"), col(tab, "limit")
        mk = num(m.get("mass_kg"))
        items = [{"name": raw(row[i_d]), "value": mk, "limit": num(row[i_l]), "cmp": "≤",
                  "status": "pass" if mk <= num(row[i_l]) else "fail"} for row in tab["rows"] if num(row[i_l]) is not None]
        panels.append(panel("bars", "li-mass", "viz.li.mass_title", say="viz.li.mass_bars_say", unit="kg",
                            x={"label": "viz.li.mass_axis", "unit": "kg"}, items=items, limit_label="viz.li.slot_limit"))
    t = table(r, "matrix")
    if t:
        panels.append(_matrix(t))
    return panels, verdicts


def _massprops(r):
    d = r["data"]
    box = None
    src = get(r, "data", "cg_box", "source", default="")
    # the allowed half-widths are not in data; use the share of the box the CoG uses on each axis
    use = (d.get("cg_box") or {}).get("wet") or {}
    cg = d.get("cg_mm") or []
    if use and cg and len(cg) == 3:
        box = [abs(cg[i]) * 100.0 / num(use[a]) if num(use.get(a)) else None for i, a in enumerate("xyz")]
        box = [b for b in box]
    panels = []
    if box and box[1] and box[2]:
        panels.append(_cg_plan("li-plan", K("viz.li.cg_title", s=raw(src)), None, cg, [box[0] or 0, box[1], box[2]],
                               d.get("moves") or []))
    t = d.get("tipoff") or {}
    verdicts = [tile("viz.li.mass", num(d.get("mass_kg")), "kg", st="info", digits=2,
                     say=K("viz.li.massprops_say", y=num(use.get("y")) or 0, z=num(use.get("z")) or 0))]
    if num(t.get("unguided_rate_deg_s")) is not None:
        verdicts.append(tile("viz.li.tipoff", num(t["unguided_rate_deg_s"]), "°/s", st="info", digits=1,
                             say=K("viz.li.tipoff_say", o=num(t.get("offset_xy_mm")) or 0)))
    use_items = [{"name": {"raw": f"{a.upper()} ({k})"}, "value": num(v.get(a)), "limit": 100.0, "cmp": "≤",
                  "status": "pass" if (num(v.get(a)) or 0) <= 100 else "fail"}
                 for k, v in (d.get("cg_box") or {}).items() if isinstance(v, dict) for a in "xyz" if num(v.get(a)) is not None]
    if use_items:
        panels.append(panel("bars", "li-cg-use", "viz.li.cg_use_title", say="viz.li.cg_use_say", unit="%",
                            x={"label": "viz.li.cg_use", "unit": "%"}, items=use_items, limit_label="viz.li.box_edge"))
    return panels, verdicts


def _icd(r):
    d = r["data"]
    t = table(r, "icd")
    verdicts = [tile("viz.li.icd_open", num(d.get("tbd", 0)) + num(d.get("tbc", 0)), "", st="info", digits=0,
                     say=K("viz.li.icd_say", n=num(d.get("rows")) or 0, d=num(d.get("tbd")) or 0, c=num(d.get("tbc")) or 0,
                           x=num(d.get("non_compliant")) or 0, r=num(d.get("closure_rate_per_month")) or 0))]
    panels = []
    if t:
        i_s, i_st = col(t, "section"), col(t, "status")
        by = {}
        for row in t["rows"]:
            by.setdefault(str(row[i_s]), {}).setdefault(str(row[i_st]), 0)
            by[str(row[i_s])][str(row[i_st])] += 1
        sts = sorted({k for v in by.values() for k in v})
        panels.append(panel("stack", "li-icd", "viz.li.icd_title", say="viz.li.icd_bars_say", unit="", x={"label": "viz.li.rows"},
                            groups=[{"name": raw(s), "parts": [{"name": raw(k), "value": float(v.get(k, 0))} for k in sts]}
                                    for s, v in by.items()]))
    return panels, verdicts


def _inhibits(r):
    paths = get(r, "data", "paths") or {}
    items = []
    for k, v in paths.items():
        n, req = num(v.get("inhibit_count")), num(v.get("required"))
        items.append({"name": raw(f"{k} · {v.get('hazard', '')}"), "value": n, "limit": req, "cmp": "≥",
                      "status": ("pass" if n >= req else "fail") if req is not None and n is not None else None})
    return [panel("bars", "li-inhibits", "viz.li.inhibits_title", say="viz.li.inhibits_say", unit="",
                  x={"label": "viz.li.inhibit_count"}, items=[i for i in items if i["value"] is not None], limit_label="viz.li.required")], []


def _timeline(r):
    t = table(r, "timeline")
    if not t:
        return [], []
    i_d, i_dep, i_rf = col(t, "design"), col(t, "deploy (s)"), col(t, "first rf (min)")
    items = []
    for row in t["rows"]:
        dep, rf = num(row[i_dep]), num(row[i_rf])
        if dep is not None:
            items.append({"name": K("viz.li.deploy_of", d=raw(row[i_d])), "lane": raw(row[i_d]), "start": 0.0, "end": dep / 60.0,
                          "status": "pass" if dep / 60.0 >= 30 - 1e-9 else "fail"})
        if rf is not None:
            items.append({"name": K("viz.li.rf_of", d=raw(row[i_d])), "lane": raw(row[i_d]), "start": dep / 60.0 if dep else 0.0, "end": rf,
                          "status": "pass" if rf >= 45 - 1e-9 else "fail"})
    return [panel("gantt", "li-timers", "viz.li.timers_title", say="viz.li.timers_say", unit="min",
                  x={"label": "viz.li.after_sep", "unit": "min"}, items=items,
                  vlines=[{"x": 45.0, "label": "viz.li.rf_rule"}], status_labels={"pass": "viz.li.meets", "fail": "viz.li.too_early"})], []


def _procurement(r):
    lines = get(r, "data", "lines") or []
    items = [{"name": raw(x.get("id")), "value": num(x.get("float_d")), "limit": 0.0, "cmp": "≥",
              "status": "pass" if (num(x.get("float_d")) or 0) >= 0 else "fail"} for x in lines if num(x.get("float_d")) is not None]
    items.sort(key=lambda it: it["value"])
    verdicts = [tile("viz.mf.float_min", items[0]["value"], "d", 0.0, ">=", digits=0,
                     say=K("viz.mf.float_say", p=items[0]["name"], f=items[0]["value"]))] if items else []
    return ([panel("bars", "li-float", "viz.mf.float_title", say="viz.mf.float_bars_say", unit="d",
                   x={"label": "viz.mf.float_axis", "unit": "d"}, items=items, limit_label="viz.mf.need_date")] if items else []), verdicts
