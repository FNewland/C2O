"""ait_kit: test-report steps as a sequence with status, telemetry margins against the band, card
coverage by verification class, procedure step classes, NCR status."""
from __future__ import annotations

from ._generic import with_generic
from ._h import K, get, num, panel, raw, tile

CLASSES = (("G", "viz.ak.class_g"), ("S", "viz.ak.class_s"), ("O", "viz.ak.class_o"))
ST = {"pass": "pass", "fail": "fail", "skip": "warn", "done": "info", "not_run": "warn"}


def adapt(r):
    fn = {"report": _report, "coverage": _coverage, "procedure": _procedure, "ncr": _ncr}.get(r.get("kind"))
    if fn is None:
        return None
    panels, verdicts = fn(r)
    out = with_generic(r, panels, verdicts)
    out["panels"] = [p for p in out["panels"] if not p["id"].startswith("gen-table") and not (panels and p["id"] == "gen-limits")]
    return out


def _report(r):
    d = r["data"]
    s = d.get("summary") or {}
    res = d.get("results") or []
    verdicts = [tile("viz.ak.steps", num(s.get("pass")), K("viz.ak.of_n", n=num(s.get("steps_required")) or 0),
                     st="pass" if d.get("verdict") == "pass" else "fail", digits=0,
                     say=K("viz.ak.steps_say", p=num(s.get("pass")) or 0, d=num(s.get("done")) or 0,
                           f=num(s.get("fail")) or 0, n=num(s.get("steps_required")) or 0)),
                tile("viz.ak.min_margin", num(s.get("min_margin_pct")), "%", 0.0, ">=", digits=1,
                     say=K("viz.ak.min_margin_say", m=num(s.get("min_margin_pct")) or 0, n=num(s.get("near_limit")) or 0))]
    items = [{"name": raw(f"{x.get('ref')} {x.get('step')}"), "lane": raw(x.get("ref")), "start": float(i), "end": float(i + 1),
              "status": ST.get(x.get("status"), "info")} for i, x in enumerate(res)]
    panels = [panel("gantt", "ak-steps", "viz.ak.steps_title", say="viz.ak.steps_seq_say", unit="",
                    x={"label": "viz.gen.step_no"}, items=items,
                    status_labels={"info": "viz.ak.done", "warn": "viz.ak.skipped"})] if items else []
    m = [{"name": raw(f"{x.get('ref')} {x.get('step')}"), "value": num(x.get("margin_pct")), "limit": 0.0, "cmp": "≥",
          "status": "pass" if (num(x.get("margin_pct")) or 0) >= 0 else "fail"} for x in res if num(x.get("margin_pct")) is not None]
    if m:
        m.sort(key=lambda it: it["value"])
        panels.append(panel("bars", "ak-margins", "viz.ak.margins_title", say="viz.ak.margins_say", unit="%",
                            x={"label": "viz.ak.margin", "unit": "%"}, items=m, limit_label="viz.ak.band_edge"))
    reqs = d.get("requirements") or []
    if reqs:
        panels.append(panel("matrix", "ak-reqs", "viz.ak.reqs_title", say="viz.ak.reqs_say", corner="viz.ak.requirement",
                            rows=[raw(x.get("requirement")) for x in reqs], cols=["viz.ak.method", "viz.ak.steps_checked", "viz.ak.verdict"],
                            cells=[[{"v": raw(x.get("method"))}, {"v": raw(x.get("steps_checked"))},
                                    {"v": raw(x.get("verdict")), "status": "pass" if x.get("verdict") == "verified" else "fail"}] for x in reqs]))
    return panels, verdicts


def _coverage(r):
    d = r["data"]
    cards = d.get("cards") or []
    groups = [{"name": raw(f"{c.get('card')} {c.get('title', '')}"),
               "parts": [{"name": lbl, "value": num(get(c, "by_class", k, "verify"))} for k, lbl in CLASSES]} for c in cards]
    tot = d.get("totals") or {}
    share = tot.get("share_pct") or {}
    verdicts = [tile("viz.ak.verify_total", num(tot.get("verify")), "", st="info", digits=0,
                     say=K("viz.ak.cov_say", c=num(tot.get("cards")) or 0, v=num(tot.get("verify")) or 0,
                           g=num(share.get("G")) or 0, s=num(share.get("S")) or 0, o=num(share.get("O")) or 0))]
    dur = d.get("duration") or {}
    if num(dur.get("hours")) is not None:
        verdicts.append(tile("viz.ak.duration", num(dur["hours"]), "h", st="info", digits=1, say=K("viz.ak.duration_say", b=raw(dur.get("label", "")))))
    panels = [panel("stack", "ak-cov", "viz.ak.cov_title", say="viz.ak.cov_bars_say", unit="",
                    x={"label": "viz.ak.verify_lines"}, groups=groups)] if groups else []
    return panels, verdicts


def _procedure(r):
    d = r["data"]
    c = d.get("counts") or {}
    groups = [{"name": "viz.ak.steps_word", "parts": [{"name": lbl, "value": num((c.get("steps_by_class") or {}).get(k))} for k, lbl in CLASSES]},
              {"name": "viz.ak.verify_lines", "parts": [{"name": lbl, "value": num((c.get("verify_by_class") or {}).get(k))} for k, lbl in CLASSES]}]
    dur = d.get("duration") or {}
    verdicts = [tile("viz.ak.convertible", num(c.get("verify_convertible")), K("viz.ak.of_n", n=num(c.get("verify_lines")) or 0),
                     st="info", digits=0, say=K("viz.ak.convertible_say", a=num(c.get("verify_convertible")) or 0,
                                                o=num(c.get("verify_operator")) or 0, t=num(c.get("tlm_checks")) or 0))]
    if num(dur.get("hours")) is not None:
        verdicts.append(tile("viz.ak.duration", num(dur["hours"]), "h", st="info", digits=1, say=K("viz.ak.duration_say", b=raw(dur.get("label", "")))))
    if num(c.get("errors")) is not None:
        verdicts.append(tile("viz.ak.errors", num(c["errors"]), "", 0.0, "<=", digits=0,
                             say=K("viz.ak.errors_say", e=num(c["errors"]), w=num(c.get("warnings")) or 0)))
    panels = [panel("stack", "ak-classes", "viz.ak.classes_title", say="viz.ak.classes_say", unit="",
                    x={"label": "viz.ak.count"}, groups=groups)]
    vl = d.get("verify_lines") or []
    if vl:
        panels.append(panel("matrix", "ak-verify", "viz.ak.verify_title", say="viz.ak.verify_say", corner="viz.ak.ref",
                            rows=[raw(f"{x.get('ref')} {str(x.get('text', ''))[:60]}") for x in vl], cols=["viz.ak.class", "viz.ak.automatic"],
                            cells=[[{"v": raw(x.get("ground") or "-")},
                                    {"v": "viz.yes" if x.get("convertible") else "viz.no", "status": "pass" if x.get("convertible") else "warn"}]
                                   for x in vl]))
    return panels, verdicts


def _ncr(r):
    s = get(r, "data", "summary") or {}
    verdicts = [tile("viz.ak.ncr_open", num(s.get("open")), "", 0.0, "<=", digits=0,
                     say=K("viz.ak.ncr_say", n=num(s.get("ncrs")) or 0, o=num(s.get("open")) or 0, c=num(s.get("closed")) or 0,
                           i=num(s.get("incomplete")) or 0))]
    groups = [{"name": "viz.ak.ncrs", "parts": [{"name": "viz.ak.open", "value": num(s.get("open"))},
                                               {"name": "viz.ak.closed", "value": num(s.get("closed"))}]}]
    probs = get(r, "data", "problems") or {}
    panels = [panel("stack", "ak-ncr", "viz.ak.ncr_title", say="viz.ak.ncr_bars_say", unit="", x={"label": "viz.ak.count"}, groups=groups)]
    if probs:
        panels.append(panel("matrix", "ak-ncr-problems", "viz.ak.problems_title", say="viz.ak.problems_say", corner="viz.ak.ncr",
                            rows=[raw(k) for k in probs], cols=["viz.ak.problem"],
                            cells=[[{"v": raw("; ".join(v)), "status": "warn"}] for v in probs.values()]))
    return panels, verdicts
