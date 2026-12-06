"""review_pack: gate criteria as a status matrix, margins against policy, the risk matrix
(likelihood x consequence), RID status, earned value curves (PV model with EV and AC at the status
month) and the stale-result list."""
from __future__ import annotations

import math

from ._generic import with_generic
from ._h import K, get, num, panel, raw, series, tile

GATE = {"P": "pass", "PASS": "pass", "PA": "warn", "F": "fail", "FAIL": "fail", "O": "warn", "OPEN": "warn", "NA": "info"}
BAND = {"low": "pass", "medium": "warn", "high": "fail", "critical": "fail", "very high": "fail"}


def adapt(r):
    fn = {"pack": _pack, "gates": _gates_only, "risks": _risks_only, "evm": _evm, "items": _items, "stale": _stale}.get(r.get("kind"))
    if fn is None:
        return None
    panels, verdicts = fn(r)
    out = with_generic(r, panels, verdicts)
    out["panels"] = [p for p in out["panels"] if not p["id"].startswith("gen-table") and p["id"] != "gen-limits"]
    return out


def _gate_panel(g):
    rows = g.get("rows") or []
    st = lambda s: GATE.get(str(s).split(" ")[0].upper(), "warn" if "open" in str(s).lower() else "info")  # noqa: E731
    return panel("matrix", "rp-gates", K("viz.rp.gates_title", r=raw(g.get("review", ""))),
                 say=K("viz.rp.gates_say", o=raw(g.get("outcome", "")), m=num(g.get("must")) or 0, f=num(g.get("must_fail")) or 0,
                       p=num(g.get("must_partial")) or 0, x=num(g.get("must_open")) or 0),
                 corner="viz.rp.criterion", rows=[raw(f"{x.get('id')} {x.get('question')}") for x in rows],
                 cols=["viz.rp.priority", "viz.status", "viz.rp.evidence"],
                 cells=[[{"v": raw(x.get("priority"))}, {"v": raw(x.get("status")), "status": st(x.get("status"))},
                         {"v": raw(str(x.get("evidence") or "")[:60])}] for x in rows],
                 key=[{"v": "P", "label": "viz.rp.key_p"}, {"v": "PA", "label": "viz.rp.key_pa"}, {"v": "F", "label": "viz.rp.key_f"},
                      {"v": "O", "label": "viz.rp.key_o"}])


def _risk_panel(rk):
    rows = rk.get("rows") or []
    grid = {}
    for x in rows:
        grid.setdefault((int(num(x.get("likelihood")) or 0), int(num(x.get("consequence")) or 0)), []).append(x)
    L = range(5, 0, -1)
    C = range(1, 6)
    cells = []
    for li in L:
        line = []
        for ci in C:
            xs = grid.get((li, ci))
            if xs:
                band = xs[0].get("band", "")
                line.append({"v": {"raw": " ".join(str(x.get("id")) for x in xs)}, "status": BAND.get(str(band).lower(), "info")})
            else:
                line.append({})
        cells.append(line)
    c = rk.get("counts") or {}
    return panel("matrix", "rp-risks", "viz.rp.risk_title",
                 say=K("viz.rp.risk_say", c=num(c.get("critical")) or 0, h=num(c.get("high")) or 0, m=num(c.get("medium")) or 0,
                       u=len(rk.get("unacceptable") or [])),
                 corner="viz.rp.l_c", rows=[K("viz.rp.l", n=li) for li in L], cols=[K("viz.rp.c", n=ci) for ci in C], cells=cells)


def _margin_panel(ms):
    items = []
    for m in ms:
        mp = num(m.get("margin_pct"))
        if mp is None:
            continue
        need = num(m.get("system_margin_pct"))
        items.append({"name": raw(f"{m.get('budget')} ({m.get('policy')})"), "value": mp, "limit": need if need is not None else 0.0,
                      "cmp": "≥", "status": "pass" if m.get("passed") else "fail", "note": raw(m.get("detail", ""))})
    if not items:
        return None
    return panel("bars", "rp-margins", "viz.rp.margins_title", say="viz.rp.margins_say", unit="%",
                 x={"label": "viz.rp.margin", "unit": "%"}, items=items, limit_label="viz.rp.policy")


def _pack(r):
    res = get(r, "data", "result") or {}
    panels, verdicts = [], []
    g = res.get("gates") or {}
    if g:
        verdicts.append(tile("viz.rp.outcome", None, st="pass" if g.get("ready") else "fail", text={"raw": g.get("outcome", "")},
                             say=K("viz.rp.outcome_say", r=raw(g.get("review", "")), m=num(g.get("must")) or 0,
                                   x=num(g.get("must_open")) or 0, f=num(g.get("must_fail")) or 0)))
        panels.append(_gate_panel(g))
    mp = _margin_panel(res.get("margins") or [])
    if mp:
        panels.append(mp)
    if res.get("risks"):
        panels.append(_risk_panel(res["risks"]))
    rc = res.get("rid_closure") or {}
    if num(rc.get("t90")) is not None:
        tau_n, tau_j = num(rc.get("tau_minor")), num(rc.get("tau_major"))
        n_n, n_j = num(rc.get("actions_minor")) or 0, num(rc.get("actions_major")) or 0
        hz = num(rc.get("horizon")) or 3 * (tau_j or 10)
        ts = [hz * k / 60 for k in range(61)]
        lines = [series("viz.rp.minor_open", ts, [n_n * math.exp(-t / tau_n) for t in ts]),
                 series("viz.rp.major_open", ts, [n_j * math.exp(-t / tau_j) for t in ts])]
        verdicts.append(tile("viz.rp.t90", num(rc["t90"]), "viz.rp.weeks", st="info", digits=1,
                             say=K("viz.rp.t90_say", n=n_n + n_j, t=num(rc["t90"]), p=100 * (num(rc.get("p_major_open")) or 0), h=hz)))
        panels.append(panel("line", "rp-rids", "viz.rp.rid_title", say=K("viz.rp.rid_say", a=tau_n, b=tau_j),
                            x={"label": "viz.rp.after_review", "unit": "viz.rp.weeks"}, y={"label": "viz.rp.open_actions", "zero": True},
                            series=lines, vlines=[{"x": num(rc["t90"]), "label": "viz.rp.t90_line"}], area=False))
    return panels, verdicts


def _gates_only(r):
    d = r["data"]
    return [_gate_panel(d)], [tile("viz.rp.outcome", None, st="pass" if d.get("ready") else "fail", text={"raw": d.get("outcome", "")},
                                   say=K("viz.rp.outcome_say", r=raw(d.get("review", "")), m=num(d.get("must")) or 0,
                                         x=num(d.get("must_open")) or 0, f=num(d.get("must_fail")) or 0))]


def _risks_only(r):
    d = r["data"]
    return [_risk_panel(d)], [tile("viz.rp.unacceptable", float(len(d.get("unacceptable") or [])), "", 0.0, "<=", digits=0,
                                   say=K("viz.rp.unacc_say", n=num(d.get("n")) or 0, s=num(d.get("sum_of_scores")) or 0))]


def _beta_cdf(x, a, b, n=400):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    f = lambda t: t ** (a - 1) * (1 - t) ** (b - 1)  # noqa: E731
    def integ(hi):
        h = hi / n
        s = f(1e-12) + f(hi)
        for k in range(1, n):
            s += (4 if k % 2 else 2) * f(k * h)
        return s * h / 3
    return integ(x) / integ(1.0 - 1e-12)


def _evm(r):
    d = r["data"]
    ind = d.get("indicators") or {}
    pv = d.get("pv_model") or {}
    T, tm = num(d.get("duration_months")), num(d.get("status_month"))
    bac, unit = num(ind.get("bac")), str(d.get("unit", ""))
    verdicts = [tile("viz.rp.cpi", num(ind.get("cpi")), "", 1.0, ">=", digits=2,
                     say=K("viz.rp.cpi_say", c=num(ind.get("cpi")) or 0, v=num(ind.get("cv")) or 0, u=raw(unit))),
                tile("viz.rp.spi", num(ind.get("spi")), "", 1.0, ">=", digits=2,
                     say=K("viz.rp.spi_say", s=num(ind.get("spi")) or 0, m=num(d.get("slip_spi_months")) or 0)),
                tile("viz.rp.eac", num(ind.get("eac_cpi")), unit, bac, "<=", digits=0,
                     say=K("viz.rp.eac_say", e=num(ind.get("eac_cpi")) or 0, b=bac or 0, u=raw(unit)))]
    panels = []
    if T and bac and pv.get("curve") == "beta":
        a, b = num(pv.get("a")), num(pv.get("b"))
        ms = [T * k / 62 for k in range(63)]
        pvs = [bac * _beta_cdf(m / T, a, b) for m in ms]
        panels.append(panel("line", "rp-evm", "viz.rp.evm_title",
                            say=K("viz.rp.evm_say", m=tm or 0, p=num(ind.get("pv")) or 0, e=num(ind.get("ev")) or 0,
                                  a=num(ind.get("ac")) or 0, u=raw(unit)),
                            x={"label": "viz.rp.month"}, y={"label": "viz.rp.cost", "unit": unit, "zero": True},
                            series=[series("viz.rp.pv", ms, pvs)],
                            markers=[{"x": tm, "y": num(ind.get("ev")), "label": K("viz.rp.ev_pt", v=num(ind.get("ev")) or 0)},
                                     {"x": tm, "y": num(ind.get("ac")), "label": K("viz.rp.ac_pt", v=num(ind.get("ac")) or 0), "cls": "c-2"}],
                            hlines=[{"y": bac, "label": "viz.rp.bac"}], vlines=[{"x": tm, "label": "viz.rp.status_month"}], area=False))
    els = d.get("elements") or []
    if els:
        panels.append(panel("bars", "rp-bac", K("viz.rp.bac_title", u=raw(unit)), say="viz.rp.bac_say", unit=unit,
                            x={"label": "viz.rp.budget", "unit": unit},
                            items=sorted(({"name": raw(f"{x.get('wbs')} {x.get('name')}"), "value": num(x.get("bac"))} for x in els
                                          if num(x.get("bac")) is not None), key=lambda it: -it["value"])))
    return panels, verdicts


def _items(r):
    d = r["data"]
    tal = d.get("tallies") or []
    groups = [{"name": raw(f"{x.get('type')} {x.get('review') or ''}"),
               "parts": [{"name": "viz.rp.closed_col", "value": num(x.get("closed_collocation"))},
                         {"name": "viz.rp.with_action", "value": num(x.get("with_action"))},
                         {"name": "viz.rp.to_board", "value": num(x.get("to_board"))},
                         {"name": "viz.rp.rejected", "value": (num(x.get("withdrawn")) or 0) + (num(x.get("rejected")) or 0)}]}
              for x in tal]
    by = d.get("by_type") or {}
    verdicts = [tile(K("viz.rp.open_of", t=raw(k)), num(v.get("open")), "", 0.0, "<=", digits=0,
                     say=K("viz.rp.open_say", l=num(v.get("listed")) or 0, m=num(v.get("open_major")) or 0)) for k, v in by.items()]
    return ([panel("stack", "rp-rids-tally", "viz.rp.tally_title", say="viz.rp.tally_say", unit="", x={"label": "viz.rp.rids"},
                   groups=groups)] if groups else []), verdicts


def _stale(r):
    res = get(r, "data", "results") or []
    rows = [raw(x.get("id")) for x in res]
    cells = [[{"v": raw(x.get("status")), "status": "pass" if str(x.get("status")).upper() == "CURRENT" else "warn"},
              {"v": raw(", ".join(x.get("changed") or []) or "–")}, {"v": raw(", ".join(x.get("requirements") or []))}] for x in res]
    return [panel("matrix", "rp-stale", "viz.rp.stale_title", say="viz.rp.stale_say", corner="viz.rp.result", rows=rows,
                  cols=["viz.status", "viz.rp.changed", "viz.rp.reqs"], cells=cells)], []
