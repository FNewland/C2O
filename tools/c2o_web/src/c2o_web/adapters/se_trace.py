"""se_trace: verification status matrix, budget margins against policy, requirement-set coverage."""
from __future__ import annotations

import re

from ._h import col, get, K, num, panel, raw, table, tile

METHODS = ("A", "T", "I", "R", "D")


def adapt(r):
    fn = {"vcd": _vcd, "margins": _margins, "check": _check}.get(r.get("kind"))
    return fn(r) if fn else None


def _vcd(r):
    t = table(r, "vcd")
    panels, verdicts = [], []
    roll = get(r, "data", "rollup") or {}
    st = roll.get("status") or {}
    if st:
        n = sum(int(v) for v in st.values())
        closed = sum(int(v) for k, v in st.items() if str(k).startswith("closed"))
        verdicts.append(tile("viz.se.closed", 100.0 * closed / n if n else None, "%", st="info", digits=0,
                             say=K("viz.se.closed_say", c=closed, n=n, at=raw(roll.get("at", "")))))
        panels.append(panel("bars", "se-status", "viz.se.status_title", say="viz.se.status_say", unit="",
                            x={"label": "viz.se.lines"},
                            items=[{"name": raw(k), "value": float(v),
                                    "status": "pass" if str(k).startswith("closed") else ("fail" if "ncr" in str(k) else "warn")}
                                   for k, v in st.items()]))
    if t:
        i_id, i_m, i_c = col(t, "identifier"), col(t, "methods"), col(t, "close-out")
        rows, cells = [], []
        for row in t["rows"]:
            ms = [m.strip() for m in str(row[i_m]).split(",")]
            state = str(row[i_c]).strip().lower()
            s = "pass" if state.startswith("closed") else "warn"
            rows.append(raw(row[i_id]))
            cells.append([{"v": raw(m), "status": s} if m in ms else {} for m in METHODS])
        panels.append(panel("matrix", "se-vcd", "viz.se.vcd_title", say="viz.se.vcd_say", rows=rows,
                            cols=[f"viz.se.m.{m}" for m in METHODS], cells=cells, corner="viz.se.requirement",
                            key=[{"v": raw("✓"), "label": "viz.se.key_closed"}, {"v": raw("!"), "label": "viz.se.key_open"}]))
    return {"verdicts": verdicts, "panels": panels}


def _margins(r):
    verdicts, panels = [], []
    for t in r.get("tables") or []:
        i_pct = next((i for i, h in enumerate(t["head"]) if h.startswith("Margin (%")), None)
        i_rev, i_pol = col(t, "review"), col(t, "policy")
        if i_pct is None or i_rev is None:
            continue
        items = []
        for row in t["rows"]:
            v = num(row[i_pct])
            if v is None:
                continue
            c = next((c for c in r.get("checks") or [] if c["name"].startswith(f"{t['name']} at {row[i_rev]} under {row[i_pol]}")), None)
            items.append({"name": raw(f"{row[i_rev]} · {row[i_pol]}"), "value": v,
                          "status": ("pass" if c["passed"] else "fail") if c else None,
                          "note": raw(c["detail"]) if c else None})
        if not items:
            continue
        worst = min(items, key=lambda it: it["value"])
        verdicts.append(tile(K("viz.se.margin_tile", b=raw(t["name"])), worst["value"], "%", 0.0, ">=", digits=1,
                             st=worst["status"] or None, say=K("viz.se.margin_say", w=worst["name"])))
        panels.append(panel("bars", f"se-{re.sub(r'[^a-z0-9]+', '-', t['name'].lower())}", K("viz.se.margin_title", b=raw(t["name"])),
                            say="viz.se.margin_panel_say", unit="%", x={"label": "viz.se.margin_pct", "unit": "%"},
                            items=items, target=0.0))
    return {"verdicts": verdicts, "panels": panels}


def _check(r):
    d = r["data"]
    keys = (("upward_coverage_pct", "viz.se.up"), ("downward_coverage_pct", "viz.se.down"),
            ("method_coverage_pct", "viz.se.method"), ("verification_coverage_pct", "viz.se.verif"))
    items = [{"name": lbl, "value": num(d.get(k)), "limit": 100.0, "cmp": "≥",
              "status": "pass" if (num(d.get(k)) or 0) >= 100 else "warn"} for k, lbl in keys if num(d.get(k)) is not None]
    verdicts = [tile("viz.se.n_req", num(d.get("n")), "", st="info", digits=0,
                     say=K("viz.se.levels", s=raw(", ".join(f"{k} {v}" for k, v in (d.get("by_level") or {}).items()))))]
    for k, lbl in (("orphans", "viz.se.orphans"), ("widows", "viz.se.widows")):
        v = d.get(k)
        if isinstance(v, list):
            verdicts.append(tile(lbl, float(len(v)), "", 0.0, "<=", digits=0,
                                 say=raw(", ".join(map(str, v))) if v else "viz.se.none_found", st="pass" if not v else "warn"))
    lv = d.get("by_level") or {}
    graph = _trace_graph(d)
    panels = ([graph] if graph else []) + [panel("bars", "se-cov", "viz.se.cov_title", say="viz.se.cov_say", unit="%",
                    x={"label": "viz.se.coverage", "unit": "%"}, items=items)]
    if lv:
        panels.append(panel("bars", "se-levels", "viz.se.levels_title", say="viz.se.levels_say", unit="",
                            x={"label": "viz.se.count"}, items=[{"name": raw(k), "value": float(v)} for k, v in lv.items()]))
    return {"verdicts": verdicts, "panels": panels}


LEVEL_ORDER = ("mission", "system", "subsystem", "interface", "operations")


def _trace_graph(d):
    """Requirement -> child requirement, one column per level; orphans and widows marked."""
    links = d.get("links") or []
    if not links:
        return None
    levels = [lv for lv in LEVEL_ORDER if any(x.get("level") == lv for x in links)]
    levels += sorted({x.get("level") for x in links} - set(levels))
    orphans, widows = set(d.get("orphans") or []), set(d.get("widows") or [])
    no_method = set(d.get("no_method") or [])
    nodes, edges = [], []
    for x in links:
        st = "fail" if x["id"] in orphans else ("warn" if x["id"] in widows or x["id"] in no_method else None)
        sub = "/".join(x.get("method") or []) or None
        nodes.append({"id": x["id"], "name": raw(x["id"]), "sub": raw(sub) if sub else None, "layer": levels.index(x.get("level")),
                      "status": st, "tip": [["viz.se.level", raw(x.get("level"))]]})
        for p_ in x.get("parents") or []:
            edges.append({"from": p_, "to": x["id"]})
    return panel("graph", "se-trace", "viz.se.trace_title",
                 say=K("viz.se.trace_say", n=len(nodes), e=len(edges), o=len(orphans), w=len(widows)),
                 nodes=nodes, edges=edges, direction="right", node_label="viz.se.requirement", parent_label="viz.se.parent",
                 key=[{"label": "viz.se.key_ok", "cls": "viz-node"}, {"label": "viz.se.key_orphan", "cls": "viz-node st-fail-line"},
                      {"label": "viz.se.key_widow", "cls": "viz-node st-warn-line"}])
