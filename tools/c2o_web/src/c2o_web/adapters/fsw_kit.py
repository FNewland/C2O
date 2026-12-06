"""fsw_kit: task timeline over the major frame and response time against deadline (sched); the
priority-inversion timeline per protocol; PUS service coverage (pus); dictionary differences."""
from __future__ import annotations

import math

from ._generic import with_generic
from ._h import K, col, get, num, panel, raw, table, tile

MAX_SEGMENTS = 400


def adapt(r):
    fn = {"sched": _sched, "inversion": _inversion, "pus": _pus, "dictdiff": _dictdiff}.get(r.get("kind"))
    if fn is None:
        return None
    panels, verdicts = fn(r)
    out = with_generic(r, panels, verdicts)
    if panels:
        out["panels"] = [p for p in out["panels"] if not p["id"].startswith("gen-table") and not (panels and p["id"] == "gen-limits")]
    return out


def timeline(tasks, horizon):
    """Fixed-priority preemptive schedule from a common release at 0: [(start, end, task)].
    tasks: [(name, rank, wcet_s, period_s)], lower rank = higher priority."""
    tasks = sorted(tasks, key=lambda x: x[1])
    rem = {n: 0.0 for n, *_ in tasks}
    nxt = {n: 0.0 for n, *_ in tasks}
    t, segs = 0.0, []
    while t < horizon - 1e-12 and len(segs) < MAX_SEGMENTS:
        for n, _, c, T in tasks:
            while nxt[n] <= t + 1e-12:
                rem[n] += c
                nxt[n] += T
        ready = [x for x in tasks if rem[x[0]] > 1e-12]
        t_rel = min(nxt.values())
        if not ready:
            t = min(t_rel, horizon)
            continue
        n = ready[0][0]
        end = min(t + rem[n], t_rel, horizon)
        if segs and segs[-1][2] == n and abs(segs[-1][1] - t) < 1e-12:
            segs[-1] = (segs[-1][0], end, n)
        else:
            segs.append((t, end, n))
        rem[n] -= end - t
        t = end
    return segs


def _major_frame(periods):
    """The hyperperiod (lcm of the periods, in ms), capped at 3 x the longest period."""
    ms = [max(1, round(p * 1000)) for p in periods]
    lcm = 1
    for m in ms:
        lcm = lcm * m // math.gcd(lcm, m)
    return min(lcm, 3 * max(ms)) / 1000.0


def _sched(r):
    panels, verdicts = [], []
    u = get(r, "data", "utilisation") or {}
    if num(u.get("u")) is not None:
        lb = num(u.get("ll_bound"))
        verdicts.append(tile("viz.fk.util", 100 * num(u["u"]), "%", 100 * lb if lb else None, "<=", digits=1,
                             say=K("viz.fk.util_say2", u=100 * num(u["u"]), b=100 * (lb or 0), n=num(u.get("n")) or 0,
                                   m=100 * ((lb or 0) - num(u["u"])))))
    rta = get(r, "data", "rta") or []
    tasks = [(x["name"], x.get("priority_rank", i), num(x.get("wcet")), num(x.get("period"))) for i, x in enumerate(rta)
             if num(x.get("wcet")) and num(x.get("period"))]
    if tasks:
        frame = _major_frame([t[3] for t in tasks])
        segs = timeline(tasks, frame)
        dl = {x["name"]: num(x.get("deadline")) for x in rta}
        items = []
        for a, b, n in segs:
            items.append({"name": raw(n), "lane": raw(n), "start": 1e3 * a, "end": 1e3 * b, "status": "pass"})
        panels.append(panel("gantt", "fk-timeline", K("viz.fk.tl_title", f=1e3 * frame), say="viz.fk.tl_say",
                            unit="ms", x={"label": "viz.ax.time", "unit": "ms"}, items=items,
                            lanes_order=[raw(t[0]) for t in sorted(tasks, key=lambda x: x[1])]))
        del dl
    t = table(r, "rta")
    if t:
        i_t, i_d, i_r = col(t, "task"), col(t, "D (ms)"), col(t, "R (ms)")
        items = [{"name": raw(row[i_t]), "value": num(row[i_r]), "limit": num(row[i_d]), "cmp": "≤",
                  "status": "pass" if (num(row[i_r]) or 0) <= (num(row[i_d]) or 0) else "fail"} for row in t["rows"]
                 if num(row[i_r]) is not None]
        log = items and max(i["limit"] for i in items) / max(1e-9, min(i["value"] for i in items)) > 50
        panels.append(panel("bars", "fk-rta", "viz.fk.rta_title", say="viz.fk.rta_say", unit="ms", scale="log" if log else "linear",
                            x={"label": "viz.fk.response", "unit": "ms"}, items=items, limit_label="viz.fk.deadline"))
    return panels, verdicts


def _inversion(r):
    panels = []
    for name, pr in (get(r, "data", "protocols") or {}).items():
        segs = pr.get("segments") or []
        items = [{"name": raw(f"{s[2]}{' · ' + s[3] if s[3] else ''}"), "lane": raw(s[2]), "start": 1e3 * num(s[0]),
                  "end": 1e3 * num(s[1]), "status": "warn" if s[3] else "pass"} for s in segs]
        met = (pr.get("deadline_met") or {}).get("H")
        panels.append(panel("gantt", f"fk-inv-{name}", K("viz.fk.inv_title", p=raw(name)),
                            say=K("viz.fk.inv_say", r=1e3 * (num((pr.get("response") or {}).get("H")) or 0),
                                  b=1e3 * (num((pr.get("blocked_time") or {}).get("H")) or 0)),
                            unit="ms", x={"label": "viz.ax.time", "unit": "ms"}, items=items,
                            status_labels={"warn": "viz.fk.holds_lock", "pass": "viz.fk.runs"}))
        del met
    return panels, []


def _pus(r):
    sv = get(r, "data", "services") or []
    if not sv:
        return [], []
    rows, cells, items = [], [], []
    for s in sv:
        rows.append(K("viz.fk.service", n=s.get("service"), l=raw(s.get("label", ""))))
        tc_u, tc_s = num(s.get("std_tc_used")) or 0, num(s.get("std_tc")) or 0
        tm_u, tm_s = num(s.get("std_tm_used")) or 0, num(s.get("std_tm")) or 0
        def cell(u, n):
            if not n:
                return {"v": "viz.fk.none_defined"}
            st = "pass" if u >= n else ("warn" if u > 0 else "info")
            return {"v": {"raw": f"{int(u)}/{int(n)}"}, "status": st}
        cells.append([cell(tc_u, tc_s), cell(tm_u, tm_s), {"v": {"raw": str(int(num(s.get("n_tc")) or 0))}},
                      {"v": "viz.yes" if s.get("configured") else "viz.no", "status": "pass" if s.get("configured") else "warn"}])
        if tc_s:
            items.append({"name": K("viz.fk.service", n=s.get("service"), l=raw(s.get("label", ""))),
                          "value": 100.0 * tc_u / tc_s})
    tot = get(r, "data", "totals") or {}
    verdicts = [tile("viz.fk.tcs", num(tot.get("telecommands")), "", st="info", digits=0,
                     say=K("viz.fk.tcs_say", n=num(tot.get("telecommands")) or 0, s=num(tot.get("tc_services")) or 0,
                           u=num(tot.get("standard_tc_types_used")) or 0, d=num(tot.get("standard_tc_types_in_used_services")) or 0))]
    panels = [panel("matrix", "fk-pus", "viz.fk.pus_title", say="viz.fk.pus_say", corner="viz.fk.service_col", rows=rows,
                    cols=["viz.fk.tc_types", "viz.fk.tm_types", "viz.fk.n_tc", "viz.fk.configured"], cells=cells,
                    key=[{"v": "n/m", "label": "viz.fk.key_used"}]),
              panel("bars", "fk-pus-share", "viz.fk.share_title", say="viz.fk.share_say", unit="%",
                    x={"label": "viz.fk.share", "unit": "%"}, items=items, target=100.0)]
    return panels, verdicts


def _dictdiff(r):
    t = table(r, "dictdiff")
    if not t:
        return [], []
    i_s, i_m, i_a, i_b, i_x = col(t, "section"), col(t, "matched"), col(t, "only a"), col(t, "only b"), col(t, "mismatches")
    groups = [{"name": raw(row[i_s]), "parts": [{"name": "viz.fk.matched", "value": num(row[i_m])},
                                               {"name": "viz.fk.only_a", "value": num(row[i_a])},
                                               {"name": "viz.fk.only_b", "value": num(row[i_b])},
                                               {"name": "viz.fk.mismatch", "value": num(row[i_x])}]} for row in t["rows"]]
    return [panel("stack", "fk-dict", "viz.fk.dict_title", say="viz.fk.dict_say", unit="",
                  x={"label": "viz.fk.entries"}, groups=groups)], []
