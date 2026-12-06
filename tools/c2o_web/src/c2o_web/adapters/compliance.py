"""compliance: every debris-mitigation rule as a status matrix; the decay curve against the disposal
rule; the lifetime spread over the solar cycle; casualty and collision numbers."""
from __future__ import annotations

from ._generic import with_generic
from ._h import K, get, num, panel, raw, sci, series, tile

VERDICT = {"pass": "pass", "fail": "fail", "open": "warn", "n/a": "info"}


def adapt(r):
    fn = {"report": _report, "lifetime": _lifetime, "casualty": _casualty, "collision": _collision}.get(r.get("kind"))
    if fn is None:
        return None
    panels, verdicts = fn(r)
    out = with_generic(r, panels, verdicts)
    out["panels"] = [p for p in out["panels"] if not p["id"].startswith("gen-table") and p["id"] != "gen-limits"]
    return out


def _report(r):
    d = r["data"]
    rules = d.get("rules") or []
    s = d.get("summary") or {}
    verdicts = [tile("viz.co.rules_pass", num(s.get("pass")), K("viz.co.of_n", n=len(rules)), st="fail" if num(s.get("FAIL")) else "pass",
                     digits=0, say=K("viz.co.rules_say", p=num(s.get("pass")) or 0, f=num(s.get("FAIL")) or 0, o=num(s.get("open")) or 0,
                                     n=num(s.get("n/a")) or 0))]
    sets = []
    for x in rules:
        if x.get("set") not in sets:
            sets.append(x.get("set"))
    rows = [raw(f"{x.get('rule')} {x.get('requirement', '')[:70]}") for x in rules]
    cells = [[{"v": raw(x.get("limit") or "–")}, {"v": raw(x.get("value_text") or "–")},
              {"v": raw(x.get("verdict")), "status": VERDICT.get(str(x.get("verdict")).lower(), "info")}] for x in rules]
    panels = [panel("matrix", "co-rules", "viz.co.rules_title", say="viz.co.rules_matrix_say", corner="viz.co.rule", rows=rows,
                    cols=["viz.li.limit", "viz.li.value", "viz.status"], cells=cells)]
    sc = get(d, "spacecdf_assess_disposal", "scenarios") or []
    if sc:
        lim = next((num(x.get("limit")) for x in rules if x.get("measure") == "lifetime_post_mission"), None)
        items = [{"name": raw(f"{x.get('case')} · {x.get('scenario')}"), "value": num(x.get("lifetime_years")),
                  "limit": 25.0, "cmp": "≤", "status": "pass" if (num(x.get("lifetime_years")) or 0) <= 25 else "fail"} for x in sc]
        del lim
        panels.append(panel("bars", "co-scen", "viz.co.scen_title", say="viz.co.scen_say", unit="yr",
                            x={"label": "viz.co.lifetime", "unit": "yr"}, items=items, limit_label="viz.co.limit_25"))
    return panels, verdicts


def _lifetime(r):
    d = r["data"]
    hist = d.get("history") or {}
    life = d.get("lifetime_yr") or {}
    prob = d.get("probabilistic") or {}
    lim = num(next((v.get("limit_yr") for v in prob.values() if isinstance(v, dict) and v.get("limit_yr")), None)) or 5.0
    verdicts, panels = [], []
    disp = life.get("disposal") or {}
    if disp:
        worst = max(num(v) for v in disp.values())
        verdicts.append(tile("viz.co.disposal_life", worst, "yr", lim, "<=", digits=2,
                             say=K("viz.co.disposal_say", t=worst, l=lim, m=lim - worst)))
    nat = life.get("natural") or {}
    if nat:
        worst = max(num(v) for v in nat.values())
        verdicts.append(tile("viz.co.natural_life", worst, "yr", st="info", digits=2, say=K("viz.co.natural_say", t=worst)))
    lines = []
    for orbit, acts in hist.items():
        for act, h in acts.items():
            if h:
                lines.append(series(f"{orbit} · {act}", [p[0] for p in h], [p[1] for p in h]))
    if lines:
        panels.append(panel("line", "co-decay", "viz.co.decay_title", say=K("viz.co.decay_say", l=lim),
                            x={"label": "viz.ax.time", "unit": "yr"}, y={"label": "viz.co.perigee", "unit": "km", "zero": False},
                            series=lines[:6], vlines=[{"x": lim, "label": K("viz.co.rule_yr", l=lim)}], area=False))
    if prob:
        items = []
        for orbit, p in prob.items():
            if isinstance(p, dict) and num(p.get("p50_yr")) is not None:
                items.append({"name": raw(orbit), "lo": num(p.get("min_yr")), "hi": num(p.get("max_yr")), "mean": num(p.get("p50_yr")),
                              "lim_lo": 0.0, "lim_hi": lim, "status": "pass" if num(p.get("p90_yr")) <= lim else "fail",
                              "margin_text": K("viz.co.p_text", a=num(p.get("p50_yr")), b=num(p.get("p90_yr")), s=100 * (num(p.get("share_over_limit")) or 0))})
        if items:
            panels.append(panel("ranges", "co-spread", "viz.co.spread_title", say=K("viz.co.spread_say", l=lim), unit="yr",
                                x={"label": "viz.co.lifetime", "unit": "yr"}, items=items, range_label="viz.co.over_cycle"))
    return panels, verdicts


def _casualty(r):
    d = r["data"]
    e = num(d.get("casualty_expectation"))
    verdicts = [tile("viz.co.casualty", e, "", st="info", digits=6,
                     say=K("viz.co.casualty_say", e=sci(e), n=num(d.get("one_in")) or 0, a=num(d.get("casualty_area_m2")) or 0))]
    fr = d.get("fragments") or {}
    items = [{"name": raw(k), "value": num(v.get("impact_energy_j")), "limit": num(d.get("ke_threshold_j")), "cmp": "≤",
              "status": "info", "note": K("viz.co.frag_note", n=num(v.get("n")) or 0, m=num(v.get("mass_kg")) or 0)}
             for k, v in fr.items() if num(v.get("impact_energy_j")) is not None]
    panels = [panel("bars", "co-frag", "viz.co.frag_title", say=K("viz.co.frag_say", t=num(d.get("ke_threshold_j")) or 0), unit="J",
                    x={"label": "viz.co.energy", "unit": "J"}, items=items, limit_label="viz.co.ke_threshold")] if items else []
    return panels, verdicts


def _collision(r):
    ph = get(r, "data", "phases") or {}
    items = [{"name": raw(k), "value": num(v.get("probability"))} for k, v in ph.items() if num(v.get("probability"))]
    return [panel("bars", "co-coll", "viz.co.coll_title", say="viz.co.coll_say", unit="", scale="log",
                  x={"label": "viz.co.probability"}, items=items)], []
