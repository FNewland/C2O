"""mfg: AIT schedule as a Gantt with the critical path and float, procurement float per part,
traveller steps with inspection results, mass and cost by assembly, cost risk by line, EIDP status."""
from __future__ import annotations

from ._generic import with_generic
from ._h import K, col, get, num, panel, raw, table, tile


def adapt(r):
    fn = {"schedule": _schedule, "procurement": _procurement, "traveller": _traveller, "bom": _bom,
          "cost": _cost, "handover": _handover, "asbuilt": _asbuilt}.get(r.get("kind"))
    if fn is None:
        return None
    panels, verdicts = fn(r)
    out = with_generic(r, panels, verdicts)
    if panels:
        out["panels"] = [p for p in out["panels"] if not p["id"].startswith("gen-table") and not (panels and p["id"] == "gen-limits")]
    return out


def _schedule(r):
    d = r["data"]
    acts = d.get("activities") or {}
    crit = set(d.get("critical") or [])
    items = [{"name": raw(f"{k} {v.get('name', '')}"), "lane": raw(f"{k} {v.get('name', '')}"), "start": num(v.get("es")),
              "end": num(v.get("ef")), "status": "warn" if k in crit else "pass",
              "note": K("viz.mf.float", f=num(v.get("tf")) or 0)} for k, v in acts.items() if num(v.get("es")) is not None]
    dur = num(d.get("duration"))
    margin = num(d.get("margin_wd"))
    verdicts = [tile("viz.mf.duration", dur, "viz.mf.wd", (dur + margin) if dur is not None and margin is not None else None, "<=", digits=0,
                     say=K("viz.mf.duration_say", d=dur or 0, s=raw(d.get("start", "")), f=raw(d.get("finish", "")),
                           a=raw(d.get("anchor", "")), m=margin or 0))]
    vl = [{"x": dur + margin, "label": K("viz.mf.anchor", a=raw(d.get("anchor", "")))}] if dur is not None and margin is not None else []
    return [panel("gantt", "mf-gantt", "viz.mf.gantt_title", say=K("viz.mf.gantt_say", n=len(crit)), unit="viz.mf.wd",
                  x={"label": "viz.mf.working_days", "unit": "viz.mf.wd"}, items=items, vlines=vl,
                  status_labels={"warn": "viz.mf.critical", "pass": "viz.mf.has_float"})], verdicts


def _procurement(r):
    t = table(r, "procurement")
    panels, verdicts = [], []
    if t:
        i_p, i_n, i_f, i_s = col(t, "pn"), col(t, "name"), col(t, "float"), col(t, "status")
        if i_f is None:
            i_f = col(t, "float_d")
        items = [{"name": raw(f"{row[i_p]} {row[i_n]}"), "value": num(row[i_f]), "limit": 0.0, "cmp": "≥",
                  "status": "pass" if (num(row[i_f]) or 0) >= 0 else "fail"} for row in t["rows"] if num(row[i_f]) is not None]
        items.sort(key=lambda it: it["value"])
        if items:
            verdicts.append(tile("viz.mf.float_min", items[0]["value"], "d", 0.0, ">=", digits=0,
                                 say=K("viz.mf.float_say", p=items[0]["name"], f=items[0]["value"])))
            panels.append(panel("bars", "mf-float", "viz.mf.float_title", say="viz.mf.float_bars_say", unit="d",
                                x={"label": "viz.mf.float_axis", "unit": "d"}, items=items[:25], limit_label="viz.mf.need_date"))
    return panels, verdicts


def _traveller(r):
    d = r["data"]
    steps = d.get("steps") or []
    t0, items = 0.0, []
    for s in steps:
        h = num(s.get("time_h")) or 0.0
        res = str(s.get("result") or "").lower()
        st = "pass" if res in ("pass", "accepted", "ok", "done") else ("fail" if res in ("fail", "rejected") else "info")
        items.append({"name": raw(f"{s.get('n')} {s.get('op')}"), "lane": raw(f"{s.get('n')} {s.get('op')}"), "start": t0, "end": t0 + h,
                      "status": st})
        t0 += h
    c = d.get("counts") or {}
    verdicts = [tile("viz.mf.closed", num(c.get("closed")), K("viz.mf.of_n", n=num(c.get("steps")) or 0),
                     num(c.get("steps")), ">=", digits=0, say=K("viz.mf.trav_say", m=num(c.get("MIP")) or 0, k=num(c.get("KIP")) or 0,
                                                                h=num(d.get("hours")) or 0, n=len(d.get("ncrs") or [])))]
    return [panel("gantt", "mf-trav", K("viz.mf.trav_title", i=raw(get(d, "item", "name", default=""))), say="viz.mf.trav_gantt_say",
                  unit="h", x={"label": "viz.mf.hours", "unit": "h"}, items=items)], verdicts


def _bom(r):
    t = table(r, "bom_summary")
    d = r["data"]
    panels, verdicts = [], []
    if num(d.get("mass_kg")) is not None:
        verdicts.append(tile("viz.mf.mass", num(d["mass_kg"]), "kg", num(d.get("allocation_kg")), "<=", digits=3,
                             say=K("viz.mf.mass_say", m=num(d["mass_kg"]), a=num(d.get("allocation_kg")) or 0,
                                   r=num(d.get("mass_margin_kg")) or 0, n=len(d.get("no_mass") or []))))
    if t:
        i_n, i_m, i_c = col(t, "name"), col(t, "mass_kg"), col(t, "cost")
        panels.append(panel("bars", "mf-mass", "viz.mf.mass_title", say="viz.mf.mass_bars_say", unit="kg",
                            x={"label": "viz.mf.mass_axis", "unit": "kg"},
                            items=sorted(({"name": raw(row[i_n]), "value": num(row[i_m])} for row in t["rows"] if num(row[i_m]) is not None),
                                         key=lambda it: -it["value"])))
        if i_c is not None:
            panels.append(panel("bars", "mf-cost", K("viz.mf.cost_title", c=raw(d.get("currency", ""))), say="viz.mf.cost_bars_say",
                                unit=str(d.get("currency", "")), x={"label": "viz.mf.cost_axis", "unit": str(d.get("currency", ""))},
                                items=sorted(({"name": raw(row[i_n]), "value": num(row[i_c])} for row in t["rows"] if num(row[i_c]) is not None),
                                             key=lambda it: -it["value"])))
    return panels, verdicts


def _cost(r):
    d = r["data"]
    cur = str(d.get("currency", ""))
    pc = d.get("percentiles") or {}
    verdicts = [tile("viz.mf.p70", num(pc.get("P70")), cur, st="info", digits=0,
                     say=K("viz.mf.p70_say", p=num(d.get("point")) or 0, q=num(d.get("point_percentile")) or 0,
                           m=num(pc.get("P50")) or 0, e=num(pc.get("P80")) or 0))]
    lines = d.get("lines") or []
    items = sorted(({"name": raw(x.get("name")), "value": 100 * num(x.get("variance_share"))} for x in lines
                    if num(x.get("variance_share")) is not None), key=lambda it: -it["value"])
    panels = [panel("bars", "mf-var", "viz.mf.var_title", say=K("viz.mf.var_say", l=items[0]["name"] if items else raw(""),
                                                                 v=items[0]["value"] if items else 0),
                    unit="%", x={"label": "viz.mf.var_share", "unit": "%"}, items=[it for it in items if it["value"] > 0][:15])] if items else []
    if pc:
        panels.append(panel("bars", "mf-pct", K("viz.mf.pct_title", c=raw(cur)), say="viz.mf.pct_say", unit=cur, zero=False,
                            x={"label": "viz.mf.cost_axis", "unit": cur},
                            items=[{"name": "viz.mf.point", "value": num(d.get("point"))}] +
                                  [{"name": raw(k), "value": num(v)} for k, v in pc.items()]))
    return panels, verdicts


def _handover(r):
    t = table(r, "eidp")
    d = r["data"]
    verdicts = [tile("viz.mf.ready", None, st="pass" if d.get("ready") else "fail",
                     text="viz.yes" if d.get("ready") else "viz.no",
                     say=K("viz.mf.ready_say", m=len(d.get("eidp_missing") or []), n=len(d.get("eidp") or [])))]
    panels = []
    if t:
        i_i, i_s = col(t, "eidp_item"), col(t, "status")
        st = {"complete": "pass", "present": "pass", "ok": "pass", "missing": "fail", "open": "warn"}
        panels.append(panel("matrix", "mf-eidp", "viz.mf.eidp_title", say="viz.mf.eidp_say", corner="viz.mf.eidp_item",
                            rows=[raw(row[i_i]) for row in t["rows"]], cols=["viz.status"],
                            cells=[[{"v": raw(row[i_s]), "status": st.get(str(row[i_s]).lower(), "info")}] for row in t["rows"]]))
    t = table(r, "evidence")
    if t:
        i_id, i_r, i_res, i_n = col(t, "id"), col(t, "requirement"), col(t, "result"), col(t, "note")
        panels.append(panel("matrix", "mf-evidence", "viz.mf.evidence_title", say="viz.mf.evidence_say", corner="viz.mf.evidence",
                            rows=[raw(f"{row[i_id]} {row[i_r]}") for row in t["rows"]], cols=["viz.status", "viz.mf.note"],
                            cells=[[{"v": raw(row[i_res]), "status": "pass" if row[i_res] == "pass" else "fail"}, {"v": raw(row[i_n])}]
                                   for row in t["rows"]]))
    return panels, verdicts


def _asbuilt(r):
    d = r["data"]
    pm, bm, mm = num(d.get("predicted_mass_kg")), num(d.get("as_built_mass_kg")), num(d.get("measured_mass_kg"))
    items = [{"name": "viz.mf.predicted", "value": pm}, {"name": "viz.mf.as_built", "value": bm}, {"name": "viz.mf.measured", "value": mm}]
    items = [it for it in items if it["value"] is not None]
    verdicts = [tile("viz.mf.mass_err", num(d.get("mass_error_pct")), "%", st="info", digits=2,
                     say=K("viz.mf.mass_err_say", b=raw(f"{bm or 0:.3f}"), m=raw(f"{mm or 0:.3f}"),  # 12.025 and 12.030, not 12 and 12
                           n=len(d.get("open_ncrs") or []),
                           x=len(d.get("discrepancies") or [])))]
    panels = [panel("bars", "mf-masses", "viz.mf.masses_title", say="viz.mf.masses_say", unit="kg", zero=False,
                    x={"label": "viz.mf.mass_axis", "unit": "kg"}, items=items)] if items else []
    dis = d.get("discrepancies") or []
    if dis:
        panels.append(panel("matrix", "mf-disc", "viz.mf.disc_title", say="viz.mf.disc_say", corner="viz.mf.part",
                            rows=[raw(x.get("pn")) for x in dis], cols=["viz.mf.kind", "viz.mf.covered"],
                            cells=[[{"v": raw(x.get("kind"))}, {"v": "viz.yes" if x.get("covered") else "viz.no",
                                                                 "status": "pass" if x.get("covered") else "fail"}] for x in dis]))
    return panels, verdicts
