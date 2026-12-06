"""sclink: link budget waterfall, margin against elevation, volume, statistics, antennas."""
from __future__ import annotations

import re

from ._h import K, check, col, get, num, panel, raw, series, table, tile

TOTALS = ("c/n0", "eb/n0", "margin")


def adapt(r):
    fn = {"budget": _budget, "volume": _volume, "stats": _stats, "antenna": _antenna}.get(r.get("kind"))
    return fn(r) if fn else None


def _policy(r):
    for c in r.get("checks") or []:
        m = re.search(r"at least ([\d.]+) dB", c.get("name", ""))
        if m:
            return float(m.group(1)), c
    return None, None


def _budget(r):
    pol, pc = _policy(r)
    verdicts, panels = [], []
    if pc is not None:
        worst = num(pc.get("detail"))
        where = re.search(r"\((.*)\)", pc.get("detail", ""))
        verdicts.append(tile("viz.sl.worst", worst, "dB", pol, ">=", digits=1,
                             say=K("viz.sl.worst_say", m=worst, where=raw(where.group(1) if where else ""), p=pol)))
    dt = get(r, "data", "design_table") or {}
    t = table(r, "design_table")
    if num(dt.get("eirp_dbw")) is not None:          # the numbers the tool gives (no table text parsing)
        L = [("viz.sl.eirp", dt.get("eirp_dbw"), "start"), ("viz.sl.fspl", -(num(dt.get("fspl_db")) or 0), "delta"),
             ("viz.sl.atm", -(num(dt.get("atm_db")) or 0), "delta"), ("viz.sl.pol", -(num(dt.get("pol_db")) or 0), "delta"),
             ("viz.sl.point", -(num(dt.get("pointing_db")) or 0), "delta"), ("viz.sl.impl", -(num(dt.get("impl_db")) or 0), "delta"),
             ("viz.sl.other", -(num(dt.get("other_db")) or 0), "delta"), ("viz.sl.gt", dt.get("gt_dbk"), "delta"),
             ("viz.sl.k", -(num(dt.get("k_dbw")) or 0), "delta"), ("viz.sl.cn0", dt.get("cn0_dbhz"), "total"),
             ("viz.sl.rate", -(num(dt.get("rate_dbhz")) or 0), "delta"), ("viz.sl.ebn0", dt.get("ebn0_db"), "total"),
             ("viz.sl.req", -(num(dt.get("required_ebn0_db")) or 0), "delta"), ("viz.sl.margin", dt.get("margin_db"), "total")]
        steps = [{"name": n, "value": num(v), "kind": k} for n, v, k in L if num(v) is not None and (k != "delta" or abs(num(v)) > 1e-12)]
        panels.append(panel("waterfall", "sl-dct", K("viz.sl.dct_title", what=K("viz.sl.dct_what", s=raw(dt.get("station", "")),
                                                                                   t=raw(dt.get("tier", "")), e=num(dt.get("elevation_deg")) or 0)),
                            say=K("viz.sl.dct_say", m=num(dt.get("margin_db")) or 0, p=pol if pol is not None else 0),
                            unit="dB", y={"label": "viz.sl.level", "unit": "dB"}, steps=steps,
                            limit={"value": pol, "label": "viz.sl.policy"} if pol is not None else None,
                            gain_label="viz.sl.gain", loss_label="viz.sl.loss"))
        t = None
    if t:
        steps = []
        for name, val, unit in (row[:3] for row in t["rows"]):
            v = num(val)
            if v is None or not str(unit).lower().startswith("db"):
                continue
            low = str(name).lower()
            kind = "start" if not steps else ("total" if any(low.startswith(k) for k in TOTALS) else "delta")
            steps.append({"name": raw(name), "value": v, "kind": kind})
        if steps:
            title = t["head"][0] if t.get("head") else ""
            last = steps[-1]["value"]
            panels.append(panel("waterfall", "sl-dct", K("viz.sl.dct_title", what=raw(title.split(":", 1)[-1].strip())),
                                say=K("viz.sl.dct_say", m=last, p=pol if pol is not None else 0),
                                unit="dB", y={"label": "viz.sl.level", "unit": "dB"}, steps=steps,
                                limit={"value": pol, "label": "viz.sl.policy"} if pol is not None else None,
                                gain_label="viz.sl.gain", loss_label="viz.sl.loss"))
    t = table(r, "margins")
    if t and len(t["head"]) > 3:
        ie, ist = col(t, "elevation"), col(t, "station")
        rungs = list(range(3, len(t["head"])))
        lines, worst_txt = [], []
        for j in rungs:
            by_el = {}
            for row in t["rows"]:
                e, m = num(row[ie]), num(row[j])
                if e is None or m is None:
                    continue
                if e not in by_el or m < by_el[e][0]:
                    by_el[e] = (m, row[ist])
            els = sorted(by_el)
            if els:
                lines.append(series(t["head"][j].replace(" (dB)", ""), els, [by_el[e][0] for e in els]))
                worst_txt.append(by_el[els[0]][1])
        if lines:
            panels.append(panel("line", "sl-elev", "viz.sl.elev_title",
                                say=K("viz.sl.elev_say", st=raw(", ".join(sorted(set(worst_txt))))),
                                x={"label": "viz.ax.elevation", "unit": "°"}, y={"label": "viz.ax.margin", "unit": "dB", "zero": True},
                                series=lines, area=False,
                                hlines=[{"y": pol, "label": "viz.sl.policy"}] if pol is not None else []))
    t = table(r, "pattern")
    if t:
        ie, im = col(t, "elevation"), col(t, "margin with")
        pts = [(num(row[ie]), num(row[im])) for row in t["rows"] if num(row[ie]) is not None]
        if pts:
            panels.append(panel("line", "sl-pattern", "viz.sl.pattern_title", say="viz.sl.pattern_say",
                                x={"label": "viz.ax.elevation", "unit": "°"}, y={"label": "viz.ax.margin", "unit": "dB", "zero": True},
                                series=[series("viz.sl.with_pattern", [p[0] for p in pts], [p[1] for p in pts])],
                                hlines=[{"y": pol, "label": "viz.sl.policy"}] if pol is not None else []))
    return {"verdicts": verdicts, "panels": panels}


def _volume(r):
    d = r["data"]
    t = table(r, "stations")
    verdicts = [tile("viz.sl.passes", num(d.get("passes_per_day")), "/d", st="info", digits=1,
                     say=K("viz.sl.passes_say", n=num(d.get("passes_complete")), s=num(d.get("mean_pass_s")))),
                tile("viz.sl.volume", (num(d.get("volume_bits_per_day_best_station")) or 0) / 8e6, "MB/d", st="info", digits=0,
                     say="viz.sl.volume_say")]
    panels = []
    if t:
        i_s, i_v, i_p = col(t, "station"), col(t, "volume"), col(t, "passes")
        panels.append(panel("bars", "sl-vol", "viz.sl.vol_title", say="viz.sl.vol_say", unit="MB/d",
                            x={"label": "viz.sl.volume_axis", "unit": "MB/d"},
                            items=[{"name": raw(row[i_s]), "value": num(row[i_v]),
                                    "note": K("viz.sl.n_passes", n=num(row[i_p]))} for row in t["rows"]]))
    return {"verdicts": verdicts, "panels": panels}


def _stats(r):
    t = table(r, "stats")
    c = check(r, "statistical")
    verdicts = []
    if c is not None:
        v = num(c.get("detail"))
        verdicts.append(tile("viz.sl.stat", v, "dB", 0.0, ">=", digits=1, say=K("viz.sl.stat_say", m=v)))
    if not t:
        return {"verdicts": verdicts, "panels": []}
    items = [{"name": raw(row[0]), "value": num(row[1])} for row in t["rows"]
             if num(row[1]) is not None and "deviation" not in str(row[0]).lower()]
    return {"verdicts": verdicts,
            "panels": [panel("bars", "sl-stats", "viz.sl.stats_title", say="viz.sl.stats_say", unit="dB", target=0.0,
                             x={"label": "viz.ax.margin", "unit": "dB"}, items=items)]}


def _antenna(r):
    t = table(r, "antennas")
    if not t:
        return None
    i_a, i_d, i_b = col(t, "antenna"), col(t, "numerical"), col(t, "beamwidth")
    items = [{"name": raw(row[i_a]), "value": num(row[i_d]),
              "note": K("viz.sl.hpbw", b=num(row[i_b])) if i_b is not None and num(row[i_b]) is not None else None}
             for row in t["rows"] if num(row[i_d]) is not None]
    return {"verdicts": [], "panels": [panel("bars", "sl-ant", "viz.sl.ant_title", say="viz.sl.ant_say", unit="dBi",
                                             x={"label": "viz.sl.directivity", "unit": "dBi"}, items=items)]}
