"""fpga_flow: resource use against the device, timing slack per design, SEU and scrub budget,
EDAC uncorrectable words, TMR reliability, beam-test campaign sizing."""
from __future__ import annotations

from ._generic import with_generic
from ._h import K, col, get, num, panel, raw, sci, table, tile

RES = (("ICESTORM_LC", "viz.fp.lc"), ("ICESTORM_RAM", "viz.fp.bram"), ("ICESTORM_DSP", "viz.fp.dsp"),
       ("ICESTORM_SPRAM", "viz.fp.spram"), ("SB_IO", "viz.fp.io"))


def adapt(r):
    fn = {"flow": _flow, "seu": _seu, "edac": _edac, "tmr": _tmr, "campaign": _campaign}.get(r.get("kind"))
    if fn is None:
        return None
    panels, verdicts = fn(r)
    out = with_generic(r, panels, verdicts)
    if panels:
        out["panels"] = [p for p in out["panels"] if not p["id"].startswith("gen-table") and not (panels and p["id"] == "gen-limits")]
    return out


def _flow(r):
    d = r["data"]
    designs = d.get("designs") or {}
    target = d.get("target") or {}
    f_req = num(target.get("freq_mhz"))
    panels, verdicts = [], []
    util_items, worst = [], None
    for name, ds in designs.items():
        pnr = (ds.get("pnr") or [{}])[0]
        u = pnr.get("utilization") or {}
        for key, label in RES:
            x = u.get(key) or {}
            used, avail = num(x.get("used")), num(x.get("available"))
            if used is None or not avail:
                continue
            if key != "ICESTORM_LC" and used == 0:
                continue
            pct = 100.0 * used / avail
            util_items.append({"name": K("viz.fp.res_of", d=raw(name), r=K(label)), "value": pct, "limit": 100.0, "cmp": "≤",
                               "status": "pass" if pct <= 100 else "fail",
                               "note": K("viz.fp.used_of", u=used, a=avail)})
            if worst is None or pct > worst[1]:
                worst = (name, pct, label, used, avail)
    if util_items:
        verdicts.append(tile("viz.fp.util_worst", worst[1], "%", 100.0, "<=", digits=1,
                             say=K("viz.fp.util_say", d=raw(worst[0]), r=worst[2], u=worst[3], a=worst[4],
                                   dev=raw(target.get("device", "")))))
        panels.append(panel("bars", "fp-util", K("viz.fp.util_title", dev=raw(target.get("device", ""))),
                            say="viz.fp.util_bars_say", unit="%", x={"label": "viz.fp.util", "unit": "%"},
                            items=util_items, limit_label="viz.fp.device"))
    if f_req:
        items = []
        for name, ds in designs.items():
            fmax = num(ds.get("fmax_mhz"))
            if fmax is None:
                fmax = num(((ds.get("pnr") or [{}])[0]).get("fmax_mhz"))
            if fmax is None:
                continue
            slack = 1e3 / f_req - 1e3 / fmax
            items.append({"name": raw(name), "value": slack, "limit": 0.0, "cmp": "≥",
                          "status": "pass" if slack >= 0 else "fail", "note": K("viz.fp.fmax", f=fmax)})
        if items:
            w = min(items, key=lambda it: it["value"])
            verdicts.append(tile("viz.fp.slack_min", w["value"], "ns", 0.0, ">=", digits=1,
                                 say=K("viz.fp.slack_say", d=w["name"], s=w["value"], f=f_req)))
            panels.append(panel("bars", "fp-slack", K("viz.fp.slack_title", f=f_req), say="viz.fp.slack_bars_say",
                                unit="ns", x={"label": "viz.fp.slack", "unit": "ns"}, items=items, limit_label="viz.fp.zero_slack"))
    ratios = d.get("ratios") or {}
    if ratios:
        items = [{"name": raw(k), "value": num(v)} for k, v in ratios.items() if num(v) is not None]
        if items:
            panels.append(panel("bars", "fp-ratios", "viz.fp.ratios_title", say="viz.fp.ratios_say", unit="×",
                                x={"label": "viz.fp.ratio"}, items=items, target=1.0))
    t = table(r, "formal")
    if t:
        i_p, i_s = col(t, "proof"), col(t, "status")
        rows = [raw(row[i_p]) for row in t["rows"]]
        cells = [[{"v": raw(row[i_s]), "status": "pass" if str(row[i_s]).upper() == "PASS" else "fail"}] for row in t["rows"]]
        panels.append(panel("matrix", "fp-formal", "viz.fp.formal_title", say="viz.fp.formal_say",
                            corner="viz.fp.proof", rows=rows, cols=["viz.status"], cells=cells))
    return panels, verdicts


def _seu(r):
    d = r["data"]
    panels, verdicts = [], []
    t = table(r, "scrub")
    for c in r.get("checks") or []:
        det = str(c.get("detail", ""))
        if " / " in det:
            v, lim = (num(x) for x in det.split(" / ", 1))
            if v is not None and lim:
                verdicts.append(tile(raw(c["name"]), v, "", lim, "<=", st="pass" if c["passed"] else "fail",
                                     say=K("viz.fp.ratio_say", v=sci(v), l=sci(lim), p=100 * v / lim)))
    if t:
        i_p, i_u, i_t = col(t, "scrub period"), col(t, "u simplex"), col(t, "g = 1")
        lim_u = next((num(c["detail"].split(" / ")[1]) for c in r.get("checks") or [] if "unavailability" in c["name"]
                      and " / " in c.get("detail", "")), None)
        items = [{"name": raw(row[i_p]), "value": num(row[i_u]), "limit": lim_u, "cmp": "≤",
                  "status": ("pass" if num(row[i_u]) <= lim_u else "fail") if lim_u else None}
                 for row in t["rows"] if num(row[i_u]) is not None]
        panels.append(panel("bars", "fp-scrub", "viz.fp.scrub_title", say="viz.fp.scrub_say", unit="", scale="log",
                            x={"label": "viz.fp.unavail"}, items=items, limit_label="viz.fp.limit"))
    rates = d.get("rates") or {}
    if rates:
        items = [{"name": raw(k), "value": num(v.get("mean_days_between"))} for k, v in rates.items()
                 if num(v.get("mean_days_between")) is not None]
        life = num(get(d, "inputs", "life_days"))
        panels.append(panel("bars", "fp-between", "viz.fp.between_title", say=K("viz.fp.between_say", l=life or 0),
                            unit="d", scale="log", x={"label": "viz.fp.days_between", "unit": "d"}, items=items,
                            target=life))
    return panels, verdicts


def _edac(r):
    t = table(r, "edac")
    if not t:
        return [], []
    i_c, i_s, i_u = col(t, "case"), col(t, "scrub"), col(t, "uncorrectable")
    lim = None
    for c in r.get("checks") or []:
        if " / " in c.get("detail", ""):
            lim = num(c["detail"].split(" / ")[1])
    items = [{"name": raw(f"{row[i_c]} · {row[i_s]}"), "value": num(row[i_u]), "limit": lim, "cmp": "≤",
              "status": ("pass" if num(row[i_u]) <= lim else "fail") if lim else None}
             for row in t["rows"] if num(row[i_u]) is not None]
    sp = num(get(r, "data", "max_scrub_period_h", "exact"))
    verdicts = [tile("viz.fp.scrub_max", sp * 60 if sp else None, "min", st="info", digits=1,
                     say=K("viz.fp.scrub_max_say", m=(sp or 0) * 60))] if sp else []
    return [panel("bars", "fp-edac", "viz.fp.edac_title", say="viz.fp.edac_say", unit="/yr", scale="log",
                  x={"label": "viz.fp.ue", "unit": "/yr"}, items=items, limit_label="viz.fp.limit")], verdicts


def _tmr(r):
    d = r["data"]
    items = [{"name": "viz.fp.simplex", "value": num(d.get("R_simplex"))},
             {"name": "viz.fp.tmr", "value": num(d.get("R_tmr"))},
             {"name": "viz.fp.tmr_voter", "value": num(d.get("R_tmr_voter"))}]
    items += [{"name": K("viz.fp.beta", b=num(k)), "value": num(v)} for k, v in (d.get("beta") or {}).items()]
    items = [it for it in items if it["value"] is not None]
    part = d.get("partitioned") or {}
    panels = [panel("bars", "fp-tmr", "viz.fp.tmr_title", say=K("viz.fp.tmr_say", c=num(d.get("crossover_years")) or 0),
                    unit="", x={"label": "viz.dep.reliability"}, items=items, zero=False)]
    if part:
        panels.append(panel("line", "fp-part", "viz.fp.part_title",
                            say=K("viz.fp.part_say", n=num(get(d, "partitioned_optimum", "modules")) or 0,
                                  r=num(get(d, "partitioned_optimum", "reliability")) or 0, m=num(d.get("partitioned_min_modules")) or 0),
                            x={"label": "viz.fp.modules", "scale": "log"}, y={"label": "viz.dep.reliability"},
                            series=[{"name": "viz.fp.tmr_part", "x": [num(k) for k in part], "y": [num(v) for v in part.values()]}],
                            hlines=[{"y": num(d.get("R_simplex")), "label": "viz.fp.simplex"}] if num(d.get("R_simplex")) else [],
                            area=False))
    verdicts = [tile("viz.fp.tmr_gain", num(d.get("unreliability_ratio")), "×", st="info", digits=1,
                     say=K("viz.fp.tmr_gain_say", s=num(d.get("R_simplex")) or 0, t=num(d.get("R_tmr_voter")) or 0))]
    return panels, verdicts


def _campaign(r):
    d = r["data"]
    zf = d.get("zero_failure") or {}
    beam = d.get("beam") or {}
    items = [{"name": K("viz.fp.zf", p=100 * num(k)), "value": num(v)} for k, v in zf.items() if num(v) is not None]
    panels = [panel("bars", "fp-zf", "viz.fp.zf_title", say="viz.fp.zf_say", unit="", scale="log",
                    x={"label": "viz.fp.tests"}, items=items)] if items else []
    verdicts = []
    if num(beam.get("time_design_days")) is not None:
        verdicts.append(tile("viz.fp.beam_days", num(beam["time_design_days"]), "d", st="info", digits=0,
                             say=K("viz.fp.beam_say", f=sci(beam.get("fluence_design_cm2")), x=num(beam.get("flux_max_cm2_s")) or 0)))
    if num(d.get("exhaustive_h")) is not None:
        verdicts.append(tile("viz.fp.exhaustive", num(d["exhaustive_h"]), "h", st="info", digits=1, say="viz.fp.exhaustive_say"))
    return panels, verdicts
