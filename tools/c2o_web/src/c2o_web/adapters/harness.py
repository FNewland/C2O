"""harness: wiring diagram between units, connector contacts used and spare, voltage drop against
the allocation, wire current against the derated rating, per-line drop and trip ratio."""
from __future__ import annotations

import re

from ._generic import with_generic
from ._h import K, col, get, num, panel, raw, table, tile


def adapt(r):
    fn = {"harness": _harness, "lines": _lines}.get(r.get("kind"))
    if fn is None:
        return None
    panels, verdicts = fn(r)
    out = with_generic(r, panels, verdicts)
    out["panels"] = [p for p in out["panels"] if not p["id"].startswith("gen-table") and not (panels and p["id"] == "gen-limits")]
    return out


def _harness(r):
    panels, verdicts = [], []
    icd = table(r, "icd")
    if icd:
        i_n, i_t, i_e = col(icd, "net"), col(icd, "type"), col(icd, "ends")
        links, units = {}, []
        for row in icd["rows"]:
            ends = [x.strip() for x in re.split(r"->|→|<->", str(row[i_e])) if x.strip()]
            if len(ends) < 2:
                continue
            for u in ends:
                if u not in units:
                    units.append(u)
            for a, b in zip(ends, ends[1:]):
                k = (a, b)
                links.setdefault(k, {}).setdefault(str(row[i_t]), 0)
                links[k][str(row[i_t])] += 1
        # one link per pair of units (either direction), its nets counted by type; layers by distance
        # from the unit with the most connections (the power distribution unit or the computer)
        pair = {}
        for (a_, b_), by in links.items():
            k = tuple(sorted((a_, b_)))
            for t_, n_ in by.items():
                pair.setdefault(k, {}).setdefault(t_, 0)
                pair[k][t_] += n_
        deg = {u: 0 for u in units}
        for (a_, b_), by in pair.items():
            deg[a_] += sum(by.values())
            deg[b_] += sum(by.values())
        hub = max(units, key=lambda u: deg[u])
        layer, frontier = {hub: 0}, [hub]
        while frontier:
            nxt = []
            for u in frontier:
                for (a_, b_) in pair:
                    v = b_ if a_ == u else a_ if b_ == u else None
                    if v is not None and v not in layer:
                        layer[v] = layer[u] + 1
                        nxt.append(v)
            frontier = nxt
        nodes = [{"id": u, "name": raw(u), "layer": layer.get(u, 0), "sub": K("viz.hn.n_nets", n=deg[u]) if deg[u] != 1 else "viz.hn.one_net"} for u in units]
        edges = []
        for (a_, b_), by in pair.items():
            src, dst = (a_, b_) if layer.get(a_, 0) <= layer.get(b_, 0) else (b_, a_)
            edges.append({"from": src, "to": dst, "label": {"raw": str(sum(by.values()))},
                          "tip": {"raw": ", ".join(f"{n} {t}" for t, n in sorted(by.items()))}})
        panels.append(panel("graph", "hn-wiring", "viz.hn.wiring_title", say=K("viz.hn.wiring_say", u=len(units), n=len(icd["rows"]), h=raw(hub)),
                            nodes=nodes, edges=edges, direction="right", node_label="viz.hn.unit", parent_label="viz.hn.linked_to"))
    nets = table(r, "nets")
    if nets:
        i_n, i_d, i_a, i_i, i_r = col(nets, "net"), col(nets, "drop_mv"), col(nets, "alloc_mv"), col(nets, "i_wire"), col(nets, "derated")
        drop = [{"name": raw(row[i_n]), "value": num(row[i_d]), "limit": num(row[i_a]), "cmp": "≤",
                 "status": "pass" if num(row[i_d]) <= num(row[i_a]) else "fail"} for row in nets["rows"]
                if num(row[i_d]) is not None and num(row[i_a]) is not None]
        if drop:
            drop.sort(key=lambda it: -it["value"] / it["limit"])
            w = drop[0]
            verdicts.append(tile("viz.hn.drop_worst", 100 * w["value"] / w["limit"], "%", 100.0, "<=", digits=0,
                                 say=K("viz.hn.drop_say", n=w["name"], d=w["value"], a=w["limit"])))
            panels.append(panel("bars", "hn-drop", "viz.hn.drop_title", say="viz.hn.drop_bars_say", unit="mV",
                                x={"label": "viz.hn.drop", "unit": "mV"}, items=drop[:20], limit_label="viz.hn.alloc"))
        cur = [{"name": raw(row[i_n]), "value": num(row[i_i]), "limit": num(row[i_r]), "cmp": "≤",
                "status": "pass" if num(row[i_i]) <= num(row[i_r]) else "fail"} for row in nets["rows"]
               if num(row[i_i]) is not None and num(row[i_r]) is not None]
        if cur:
            cur.sort(key=lambda it: -it["value"] / it["limit"])
            panels.append(panel("bars", "hn-derate", "viz.hn.derate_title",
                                say=K("viz.hn.derate_say", n=cur[0]["name"], i=cur[0]["value"], r=cur[0]["limit"]),
                                unit="A", x={"label": "viz.hn.current", "unit": "A"}, items=cur[:20], limit_label="viz.hn.derated"))
    con = table(r, "connectors")
    if con:
        i_c, i_u, i_s, i_k = col(con, "connector"), col(con, "used"), col(con, "spare"), col(con, "keepout")
        groups = [{"name": raw(row[i_c]), "parts": [{"name": "viz.hn.used", "value": num(row[i_u])},
                                                    {"name": "viz.hn.keepout", "value": num(row[i_k]) if i_k is not None else 0},
                                                    {"name": "viz.hn.spare", "value": max(0.0, (num(row[i_s]) or 0) - (num(row[i_k]) or 0))}]}
                  for row in con["rows"]]
        tot = get(r, "data", "totals") or {}
        verdicts.append(tile("viz.hn.contacts", num(tot.get("contacts_used")), K("viz.hn.of_n", n=num(tot.get("contacts_total")) or 0),
                             st="info", digits=0, say=K("viz.hn.contacts_say", u=num(tot.get("contacts_used")) or 0,
                                                       t=num(tot.get("contacts_total")) or 0, c=num(tot.get("connectors")) or 0)))
        panels.append(panel("stack", "hn-contacts", "viz.hn.contacts_title", say="viz.hn.contacts_bars_say", unit="",
                            x={"label": "viz.hn.n_contacts"}, groups=groups))
    pins = table(r, "pins")
    if pins:
        i_c, i_p, i_n, i_r = col(pins, "connector"), col(pins, "pin"), col(pins, "net"), col(pins, "role")
        conns, maxpin, cell = [], 0, {}
        for row in pins["rows"]:
            c, p = str(row[i_c]), int(num(row[i_p]) or 0)
            if c not in conns:
                conns.append(c)
            maxpin = max(maxpin, p)
            cell[(c, p)] = (str(row[i_r]), str(row[i_n]))
        maxpin = min(maxpin, 40)
        letter = {"supply": "S", "return": "R", "signal": "D", "shield": "Sh", "data": "D", "rf": "RF"}
        cells = [[({"v": {"raw": letter.get(cell[(c, p)][0], cell[(c, p)][0][:2].upper())}, "status": "info"} if (c, p) in cell else {})
                  for p in range(1, maxpin + 1)] for c in conns]
        panels.append(panel("matrix", "hn-pins", "viz.hn.pins_title", say="viz.hn.pins_say", corner="viz.hn.connector_pin",
                            rows=[raw(c) for c in conns], cols=[{"raw": str(p)} for p in range(1, maxpin + 1)], cells=cells,
                            key=[{"v": "S", "label": "viz.hn.role_supply"}, {"v": "R", "label": "viz.hn.role_return"},
                                 {"v": "D", "label": "viz.hn.role_signal"}, {"v": "Sh", "label": "viz.hn.role_shield"}]))
    m = get(r, "data", "mass") or {}
    if num(m.get("total_kg")) is not None:
        verdicts.append(tile("viz.hn.mass", 1e3 * num(m["total_kg"]), "g", st="info", digits=0,
                             say=K("viz.hn.mass_say", l=num(get(r, "data", "totals", "wire_length_m")) or 0, k=raw(m.get("kind", "")))))
    return panels, verdicts


def _lines(r):
    t = table(r, "lines")
    if not t:
        return [], []
    i_l, i_t = col(t, "line"), col(t, "trip_over_worst")
    drops = [j for j, h in enumerate(t["head"]) if str(h).startswith("drop_mV")]
    panels = []
    groups = []
    for j in drops:
        awg = t["head"][j].replace("drop_mV_", "").upper()
        groups.append((awg, [{"name": raw(row[i_l]), "value": num(row[j])} for row in t["rows"] if num(row[j]) is not None]))
    for awg, items in groups:
        panels.append(panel("bars", f"hn-line-drop-{awg.lower()}", K("viz.hn.line_drop_title", g=raw(awg)), say="viz.hn.line_drop_say",
                            unit="mV", x={"label": "viz.hn.drop", "unit": "mV"}, items=items))
    if i_t is not None:
        items = [{"name": raw(row[i_l]), "value": num(row[i_t]), "limit": 1.0, "cmp": "≥",
                  "status": "pass" if (num(row[i_t]) or 0) >= 1 else "fail"} for row in t["rows"] if num(row[i_t]) is not None]
        panels.append(panel("bars", "hn-trip", "viz.hn.trip_title", say="viz.hn.trip_say", unit="×", scale="log",
                            x={"label": "viz.hn.trip_ratio"}, items=items, limit_label="viz.hn.trip_one"))
    b = table(r, "bundle")
    verdicts = []
    if b:
        i_c, i_d, i_a = col(b, "case"), col(b, "derated_a"), col(b, "trips_above")
        for row in b["rows"]:
            verdicts.append(tile(raw(row[i_c]), num(row[i_d]), "A", st="info", digits=2,
                                 say=K("viz.hn.bundle_say", t=raw(row[i_a] or "–"))))
    return panels, verdicts
