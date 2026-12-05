"""powerbal: battery state of charge, the year's energy balance, sizing, array generation."""
from __future__ import annotations

from ._h import K, check, col, get, num, panel, raw, series, spans, status, table, tile, vs

FACE = {"px": "+X", "mx": "−X", "py": "+Y", "my": "−Y", "pz": "+Z", "mz": "−Z", "wings": "viz.pb.wings"}


def adapt(r):
    kind = r.get("kind")
    fn = {"battery": _battery, "balance": _balance, "sizing": _sizing, "array": _array,
          "radiation": _radiation}.get(kind)
    return fn(r) if fn else None


def _battery(r):
    d = r["data"]
    v = d.get("values") or {}
    tr = d.get("trace") or {}
    t_min = [float(x) / 60.0 for x in tr.get("t_s") or []]
    soc = [100.0 * float(x) for x in tr.get("soc") or []]
    verdicts = []
    soc_min = num(v.get("soc_min"))
    swing = num(v.get("swing"))
    if soc_min is not None:
        verdicts.append(tile("viz.pb.soc_min", 100 * soc_min, "%", st="info", digits=1,
                             say=K("viz.pb.soc_min_say", soc=100 * soc_min, dod=100 * (swing or 0))))
    vmin, vlim = vs(check(r, "voltage"))
    if vmin is not None:
        verdicts.append(tile("viz.pb.v_min", vmin, "V", vlim, ">=", digits=2,
                             say=K("viz.pb.v_min_say", v=vmin, lim=vlim) if vlim is not None else None))
    panels = []
    if t_min and soc:
        # discharging spans: where the charge falls (the profile's eclipse or load peaks)
        falling = [True] + [soc[i] < soc[i - 1] - 1e-9 for i in range(1, len(soc))]
        bands = [b for b in spans(t_min, falling, on=True) if b[1] - b[0] > 0.5]
        panels.append(panel("line", "pb-soc", "viz.pb.soc_title", say=K("viz.pb.soc_say", soc=100 * (soc_min or 0)),
                            x={"label": "viz.ax.time", "unit": "min"}, y={"label": "viz.ax.soc", "unit": "%", "max": 100},
                            series=[series("SoC", t_min, soc)], bands=[[round(a, 2), round(b, 2)] for a, b in bands],
                            bands_label="viz.pb.discharging"))
    return {"verdicts": verdicts, "panels": panels}


def _balance(r):
    d = r["data"]
    v = d.get("values") or {}
    rows = d.get("year_table") or []
    verdicts = []
    ratio, rlim = vs(check(r, "generation/load"))
    if ratio is None:
        ratio = num(v.get("margin_ratio_min"))
    verdicts.append(tile("viz.pb.ratio", ratio, "", rlim, ">=", digits=2,
                         say=K("viz.pb.ratio_say", gen=num(v.get("gen_EOL_min_W")), load=num(v.get("load_W")),
                               day=num(v.get("gen_EOL_min_day")))))
    dod, dlim = vs(check(r, "depth of discharge"))
    if dod is not None:
        verdicts.append(tile("viz.pb.dod", dod, "%", dlim, "<=", digits=1, say=K("viz.pb.dod_say", dod=dod, lim=dlim)))
    cyc, clim = vs(check(r, "cycle life"))
    if cyc is not None:
        verdicts.append(tile("viz.pb.cycle", cyc, "", clim, ">=", digits=2, say=K("viz.pb.cycle_say", r=cyc)))
    vmin, vlim = vs(check(r, "voltage"))
    if vmin is not None:
        verdicts.append(tile("viz.pb.v_min", vmin, "V", vlim, ">=", digits=2, say=K("viz.pb.v_min_say", v=vmin, lim=vlim)))
    panels = []
    if rows:
        day = [x.get("day") for x in rows]
        load = num(v.get("load_W"))
        worst = min(rows, key=lambda x: num(x.get("gen_W")) or 1e9)
        panels.append(panel("line", "pb-gen", "viz.pb.gen_title",
                            say=K("viz.pb.gen_say", gen=num(worst.get("gen_W")), day=num(worst.get("day")), load=load),
                            x={"label": "viz.ax.day"}, y={"label": "viz.ax.power", "unit": "W", "zero": True},
                            series=[series(_t("viz.pb.generation"), day, [x.get("gen_W") for x in rows])],
                            hlines=[{"y": load, "label": "viz.pb.load"}] if load is not None else [],
                            markers=[{"x": num(worst.get("day")), "y": num(worst.get("gen_W")), "label": "viz.pb.worst_day"}]))
        dod_pct = [100.0 * (num(x.get("dod")) or 0) for x in rows]
        panels.append(panel("line", "pb-dod", "viz.pb.dod_title",
                            say=K("viz.pb.dod_title_say", dod=max(dod_pct), lim=dlim),
                            x={"label": "viz.ax.day"}, y={"label": "viz.ax.dod", "unit": "%", "zero": True},
                            series=[series(_t("viz.pb.dod_series"), day, dod_pct)],
                            hlines=[{"y": dlim, "label": "viz.limit"}] if dlim is not None else []))
    t = table(r, "sizing cases")
    if t:
        ic, ig = col(t, "case"), col(t, "gen EOL")
        load = num(v.get("load_W"))
        items = [{"name": raw(row[ic]), "value": num(row[ig]), "limit": load, "cmp": "≥",
                  "status": status(num(row[ig]), load)} for row in t["rows"]]
        panels.append(panel("bars", "pb-cases", "viz.pb.cases_title", say=K("viz.pb.cases_say", load=load),
                            unit="W", x={"label": "viz.pb.gen_eol", "unit": "W"}, items=items, limit_label="viz.pb.load"))
    return {"verdicts": verdicts, "panels": panels}


def _sizing(r):
    v = r["data"].get("values") or {}
    verdicts = []
    rat, lim = vs(check(r, "configured wing area"))
    if rat is not None:
        verdicts.append(tile("viz.pb.area_ratio", rat, "", lim, ">=", digits=2, say=K("viz.pb.area_ratio_say", r=rat)))
    panels = []
    t = table(r, "wing sizing")
    if t:
        il, ic, ia, ir = col(t, "load"), col(t, "case"), col(t, "wing area"), col(t, "configured")
        items = [{"name": raw(f"{row[il]} · {row[ic]}"), "value": num(row[ir]), "limit": 1.0, "cmp": "≥",
                  "status": status(num(row[ir]), 1.0), "note": K("viz.pb.area_needed", a=num(row[ia]))} for row in t["rows"]]
        panels.append(panel("bars", "pb-wing", "viz.pb.wing_title", say="viz.pb.wing_say", unit="",
                            x={"label": "viz.pb.configured_over_required"}, items=items))
    t = table(r, "battery sizing")
    if t:
        ic, ie = col(t, "case"), col(t, "E Wh")
        items = [{"name": raw(row[ic]), "value": num(row[ie])} for row in t["rows"]]
        need = max((i["value"] or 0) for i in items) if items else None
        panels.append(panel("bars", "pb-batt", "viz.pb.batt_title", say=K("viz.pb.batt_say", e=need), unit="Wh",
                            x={"label": "viz.pb.energy_needed", "unit": "Wh"}, items=items))
    return {"verdicts": verdicts, "panels": panels}


def _array(r):
    d = r["data"]
    comps = d.get("components") or {}
    v = d.get("values") or {}
    groups = []
    for case, parts in comps.items():
        if not isinstance(parts, dict):
            continue
        groups.append({"name": raw(case.replace("_", " ")),
                       "parts": [{"name": FACE.get(k, k) if k == "wings" else raw(FACE.get(k, k)), "value": num(val)}
                                 for k, val in parts.items() if (num(val) or 0) > 0]})
    verdicts = [tile("viz.pb.gen_eol_worst", num(v.get("gen_EOL_worst_beta_W")), "W", st="info", digits=1,
                     say=K("viz.pb.gen_eol_worst_say", k=num(v.get("K_EOL_W_m2")), beta=num(v.get("beta_abs_max_deg"))))]
    panels = []
    if groups:
        panels.append(panel("stack", "pb-array", "viz.pb.array_title", say="viz.pb.array_say", unit="W",
                            x={"label": "viz.pb.orbit_avg", "unit": "W"}, groups=groups))
    return {"verdicts": verdicts, "panels": panels}


def _radiation(r):
    t = table(r, "radiation")
    if not t:
        return None
    ip, ic, irf = col(t, "parameter"), col(t, "cell"), col(t, "remaining")
    items = [{"name": raw(f"{row[ip]} · {row[ic]}"), "value": num(row[irf]), "limit": 1.0} for row in t["rows"]]
    worst = min((i["value"] for i in items if i["value"] is not None), default=None)
    return {"verdicts": [tile("viz.pb.rf_worst", worst, "", st="info", digits=3, say=K("viz.pb.rf_say", f=worst))],
            "panels": [panel("bars", "pb-rad", "viz.pb.rad_title", say="viz.pb.rad_say", unit="",
                             x={"label": "viz.pb.remaining"}, items=items, zero=True, limit_label="viz.pb.new_cell")]}


def _t(key):
    """Series names are words of the page: the key, translated when drawn."""
    return key
