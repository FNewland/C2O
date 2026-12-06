"""fsw_sil: SIL test steps as a message sequence (TC out, verification and telemetry back, pass or fail),
the S1 latency per step, PUS compatibility vectors and findings, the HK budget against the link tier."""
from __future__ import annotations

from ._generic import with_generic
from ._h import K, col, get, num, panel, raw, table, tile


def adapt(r):
    fn = {"sil": _sil, "compat": _compat, "budget": _budget, "obsw": _obsw}.get(r.get("kind"))
    if fn is None:
        return None
    panels, verdicts = fn(r)
    out = with_generic(r, panels, verdicts)
    out["panels"] = [p for p in out["panels"] if p["id"] not in ("gen-steps",) and not p["id"].startswith("gen-table")]
    return out


def _tc_text(st):
    tc = st.get("tc") or {}
    mn = tc.get("mnemonic")
    if mn:
        args = ", ".join(f"{k}={v}" for k, v in (tc.get("args") or {}).items())
        return f"{mn}({args})" if args else str(mn)
    if st.get("instructor"):
        return None
    return None


def _sil(r):
    run = get(r, "data", "run") or {}
    steps = run.get("steps") or []
    seq, lat = [], []
    for st in steps[:60]:
        back = []
        ver = st.get("verification") or []
        if ver:
            back.append({"raw": "TM" + " ".join(f"[1,{v}]" for v in ver)})
        for rep, ok in (st.get("reports") or {}).items():
            back.append({"raw": f"TM[{rep}] {'✓' if ok else '✗'}"})
        for v in st.get("verify") or []:
            back.append({"raw": f"{v.get('param')} {v.get('last')} {v.get('op')} {v.get('value')} {'✓' if v.get('passed') else '✗'}"})
        for e in st.get("events_seen") or []:
            back.append(K("viz.fs.event", e=raw(hex(e) if isinstance(e, int) else e)))
        out = _tc_text(st)
        if out is None and (st.get("tc") or {}).get("seq") is not None:
            out = "TC (raw)"
        status = "pass" if st.get("passed") else "fail"
        note = st.get("failure")
        seq.append({"name": raw(st.get("name", "")), "out": raw(out) if out else (K("viz.fs.instructor") if not st.get("tc") else None),
                    "back": back, "status": status, "note": raw(note) if note else None})
        l7 = num((st.get("s1_latency_s") or {}).get("1.7"))
        if l7 is not None:
            lat.append({"name": raw(st.get("name", "")), "value": 1e3 * l7, "status": status})
    n_pass = sum(1 for s in seq if s["status"] == "pass")
    mode = run.get("mode", "")
    lanes = ["viz.fs.ground", "viz.fs.obsw" if mode in ("proxy", "replace") else "viz.fs.sim"]
    verdicts = [tile("viz.fs.steps_passed", float(n_pass), K("viz.fs.of_n", n=len(seq)), float(len(seq)), ">=", digits=0,
                     say=K("viz.fs.steps_say", p=n_pass, n=len(seq), m=raw(mode)))] if seq else []
    panels = []
    if seq:
        panels.append(panel("sequence", "fs-seq", K("viz.fs.seq_title", m=raw(mode)), say="viz.fs.seq_say", lanes=lanes, steps=seq))
    if lat:
        panels.append(panel("bars", "fs-lat", "viz.fs.lat_title", say="viz.fs.lat_say", unit="ms",
                            scale="log" if max(i["value"] for i in lat) / max(1e-6, min(i["value"] for i in lat)) > 100 else "linear",
                            x={"label": "viz.fs.latency", "unit": "ms"}, items=lat))
    t = table(r, "comparison")
    if t:
        i_s, i_same, i_d = col(t, "step"), col(t, "same"), col(t, "differences")
        rows = [raw(row[i_s]) for row in t["rows"]]
        cells = [[{"v": "viz.fs.same" if row[i_same] in (True, "True", "yes") else "viz.fs.differs",
                   "status": "pass" if row[i_same] in (True, "True", "yes") else "warn"}] for row in t["rows"]]
        panels.append(panel("matrix", "fs-cmp", "viz.fs.cmp_title", say="viz.fs.cmp_say", corner="viz.step",
                            rows=rows, cols=["viz.fs.vs_sim"], cells=cells))
    return panels, verdicts


def _compat(r):
    panels = []
    t = table(r, "vectors")
    if t:
        i_v, i_p, i_r = col(t, "vector"), col(t, "profile"), col(t, "result")
        rows = [raw(row[i_v]) for row in t["rows"]]
        cells = [[{"v": raw(row[i_p])}, {"v": raw(row[i_r]), "status": "pass" if str(row[i_r]) == "pass" else "fail"}]
                 for row in t["rows"]]
        panels.append(panel("matrix", "fs-vectors", "viz.fs.vectors_title", say="viz.fs.vectors_say", corner="viz.fs.vector",
                            rows=rows, cols=["viz.fs.profile", "viz.status"], cells=cells))
    t = table(r, "findings")
    if t:
        i_id, i_it, i_c = col(t, "id"), col(t, "item"), col(t, "class")
        rows = [raw(f"{row[i_id]} {row[i_it]}") for row in t["rows"]]
        cells = [[{"v": raw(row[i_c]), "status": "warn" if "deviation" in str(row[i_c]) else "info"}] for row in t["rows"]]
        panels.append(panel("matrix", "fs-findings", "viz.fs.findings_title", say=K("viz.fs.findings_say", n=len(rows)),
                            corner="viz.fs.finding", rows=rows, cols=["viz.fs.class"], cells=cells))
    ov = get(r, "data", "overhead") or {}
    if ov:
        groups = [{"name": raw(p), "parts": [{"name": "viz.fs.tm_hdr", "value": num(v.get("tm"))},
                                             {"name": "viz.fs.tc_hdr", "value": num(v.get("tc"))}]} for p, v in ov.items()]
        panels.append(panel("stack", "fs-overhead", "viz.fs.overhead_title", say="viz.fs.overhead_say", unit="B",
                            x={"label": "viz.fs.octets", "unit": "B"}, groups=groups))
    return panels, []


def _budget(r):
    t = table(r, "totals")
    panels, verdicts = [], []
    if t:
        i_p, i_f = col(t, "profile"), col(t, "fraction")
        items = [{"name": raw(row[i_p]), "value": 100 * num(row[i_f]), "limit": 100.0, "cmp": "≤",
                  "status": "pass" if num(row[i_f]) <= 1 else "fail"} for row in t["rows"] if num(row[i_f]) is not None]
        if items:
            w = max(items, key=lambda it: it["value"])
            verdicts.append(tile("viz.fs.hk_share", w["value"], "%", 100.0, "<=", digits=1,
                                 say=K("viz.fs.hk_say", p=w["name"], v=w["value"], m=100 - w["value"], tier=raw(t["name"]))))
            panels.append(panel("bars", "fs-hk", K("viz.fs.hk_title", tier=raw(t["name"])), say="viz.fs.hk_bars_say", unit="%",
                                x={"label": "viz.fs.share", "unit": "%"}, items=items, limit_label="viz.fs.tier"))
    t = table(r, "packets")
    if t:
        i_s, i_n = col(t, "sid"), col(t, "name")
        cols_ = [j for j, h in enumerate(t["head"]) if str(h).startswith("bit/s")]
        groups = [{"name": raw(t["head"][j].replace("bit/s ", "")), "parts": [{"name": raw(f"SID {row[i_s]} {row[i_n]}"), "value": num(row[j])}
                                                                         for row in t["rows"]]} for j in cols_]
        panels.append(panel("stack", "fs-sids", "viz.fs.sids_title", say="viz.fs.sids_say", unit="bit/s",
                            x={"label": "viz.fs.rate", "unit": "bit/s"}, groups=groups))
    return panels, verdicts


def _obsw(r):
    t = table(r, "monitors")
    panels = []
    if t:
        i_p, i_lo, i_hi, i_e = col(t, "parameter"), col(t, "low"), col(t, "high"), col(t, "event")
        rows = [raw(row[i_p]) for row in t["rows"]]
        cells = [[{"v": raw(row[i_lo]) if str(row[i_lo]) else None}, {"v": raw(row[i_hi]) if str(row[i_hi]) else None},
                  {"v": raw(row[i_e])}] for row in t["rows"]]
        panels.append(panel("matrix", "fs-mon", "viz.fs.mon_title", say="viz.fs.mon_say", corner="viz.fs.parameter",
                            rows=rows, cols=["viz.fs.low", "viz.fs.high", "viz.fs.event_col"], cells=cells))
    t = table(r, "ownership")
    if t:
        rows = [raw(row[0]) for row in t["rows"]]
        cells = [[{"v": raw(row[1])}, {"v": raw(row[2]) if len(row) > 2 and row[2] else None}] for row in t["rows"]]
        panels.append(panel("matrix", "fs-own", "viz.fs.own_title", say="viz.fs.own_say", corner="viz.fs.service",
                            rows=rows, cols=["viz.fs.owned", "viz.fs.notes"], cells=cells))
    return panels, []
