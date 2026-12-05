"""fsw_kit: response time against deadline per task and processor utilisation; other kinds generic."""
from __future__ import annotations

from ._generic import with_generic
from ._h import K, col, get, num, panel, raw, table, tile


def adapt(r):
    panels, verdicts = [], []
    if r.get("kind") == "sched":
        u = get(r, "data", "utilisation") or {}
        if num(u.get("u")) is not None:
            verdicts.append(tile("viz.fk.util", 100 * num(u["u"]), "%", 100 * num(u.get("ll_bound")) if num(u.get("ll_bound")) else None,
                                 "<=", digits=1, say=K("viz.fk.util_say", n=num(u.get("n")))))
        t = table(r, "rta")
        if t:
            i_t, i_d, i_r = col(t, "task"), col(t, "D (ms)"), col(t, "R (ms)")
            items = [{"name": raw(row[i_t]), "value": num(row[i_r]), "limit": num(row[i_d]), "cmp": "≤",
                      "status": "pass" if (num(row[i_r]) or 0) <= (num(row[i_d]) or 0) else "fail"} for row in t["rows"]
                     if num(row[i_r]) is not None]
            log = items and max(i["limit"] for i in items) / max(1e-9, min(i["value"] for i in items)) > 50
            panels.append(panel("bars", "fk-rta", "viz.fk.rta_title", say="viz.fk.rta_say", unit="ms", scale="log" if log else "linear",
                                x={"label": "viz.fk.response", "unit": "ms"}, items=items, limit_label="viz.fk.deadline"))
    out = with_generic(r, panels, verdicts)
    if panels:
        out["panels"] = [p for p in out["panels"] if p["id"] != "gen-table-1"]
    return out
