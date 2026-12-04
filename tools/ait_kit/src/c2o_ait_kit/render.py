"""Markdown renderers: test procedure (TPRO), coverage table, test report (TRPT), NCR log.

Every user-facing string goes through ``c2o_core.i18n`` (keys ``ait.*`` in
``i18n/en.yaml`` and ``i18n/fr.yaml``). Identifiers, parameter names,
mnemonics and YAML keys stay English.
"""
from __future__ import annotations

import math

from ._core import i18n
from . import canonical, drd as _drd

TODO_KEY = "ait.todo"


def _t(lang, key, **kw) -> str:
    return i18n.t(f"ait.{key}", lang, **kw)


def _cell(x) -> str:
    if x is None:
        return "–"
    if isinstance(x, float):
        return "–" if math.isnan(x) else f"{x:.4g}"
    return str(x).replace("|", "\\|").replace("\n", " ")


def _table(head: list[str], rows: list[list]) -> list[str]:
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(_cell(c) for c in r) + " |" for r in rows]
    return out + [""]


def _list(items, lang) -> list[str]:
    items = [i for i in (items or []) if str(i).strip()]
    if not items:
        return [_t(lang, "todo"), ""]
    return [f"- {i}" for i in items] + [""]


def _text(x, lang) -> list[str]:
    if x is None or (isinstance(x, (str, list, dict)) and not x):
        return [_t(lang, "todo"), ""]
    if isinstance(x, list):
        return _list(x, lang)
    if isinstance(x, dict):
        return _table([_t(lang, "col.field"), _t(lang, "col.value")], [[k, v] for k, v in x.items()])
    return [str(x), ""]


def drd_titles(drd_id: str, lang) -> dict[str, str]:
    d = _drd.load(drd_id)
    return {h["key"]: _t(lang, f"drd.{drd_id}.{h['key']}") for h in d.headings}


def _h(lang, drd_id: str, n: int, key: str) -> str:
    return _drd.heading_line(n, _t(lang, f"drd.{drd_id}.{key}"))


# ------------------------------------------------------------------ procedure
def step_action(s: dict, lang) -> str:
    k = s["type"]
    if k == "command":
        return f"TC[{s['service']},{s['subtype']}] {s.get('description', s.get('mnemonic', ''))}"
    if k == "tlm_check":
        return _t(lang, "step.check_tm")
    if k == "go_nogo":
        return f"GO/NO-GO: {s.get('label', '')}"
    return canonical.describe(s)


def step_expected(s: dict, lang) -> str:
    k = s["type"]
    if k == "command":
        return _t(lang, "step.expect_command")
    if k == "tlm_check":
        unit = f" {s['unit']}" if s.get("unit") else ""
        return f"`{s['parameter']}` {s.get('condition', '==')} {s.get('value')}{unit} " + \
            _t(lang, "step.within", t=f"{s.get('timeout_s', 30):g}")
    if k == "go_nogo":
        return _t(lang, "step.expect_operator" if s.get("ait") == "operator_check" else "step.expect_gonogo")
    if k == "branch":
        return canonical.describe(s)
    return "–"


def procedure_md(proc, lang=None, duration: dict | None = None) -> str:
    h = proc.header
    card = proc.card
    L = [f"# {proc.id} v{proc.version}: {proc.title}", ""]
    L += _table([_t(lang, "col.field"), _t(lang, "col.value")], [
        [_t(lang, "proc.id"), proc.id], [_t(lang, "proc.version"), proc.version],
        [_t(lang, "proc.derived_from"), f"{card.id} ({card.title}), {_t(lang, 'proc.revision')} "
                                        f"{card.fields.get('Revision', '–').split(' ')[0]}"],
        [_t(lang, "proc.test_spec"), (h.get("test_spec") or {}).get("id", _t(lang, "todo"))],
        [_t(lang, "proc.status"), _t(lang, "proc.status_draft")]])
    L += [_h(lang, "tpro", 1, "introduction"), ""]
    L += _text(h.get("purpose") or card.sections.get("Purpose"), lang)
    if h.get("open_issues"):
        L += [f"**{_t(lang, 'proc.open_issues')}**", ""] + _list(h["open_issues"], lang)
    L += [_h(lang, "tpro", 2, "documents"), ""]
    docs = list(h.get("documents") or [])
    docs.append(f"{_t(lang, 'proc.card')}: `{_rel(card.path)}`")
    for f, sha in proc.provenance.items():
        docs.append(f"{_t(lang, 'proc.database')}: `{f}` (git blob {sha[:12]})")
    docs.append(_t(lang, "proc.schema_doc"))
    if h.get("test_spec"):
        docs.append(f"{_t(lang, 'proc.test_spec')}: {h['test_spec'].get('id', '')} {h['test_spec'].get('title', '')}")
    L += _list(docs, lang)
    L += [_h(lang, "tpro", 3, "definitions"), ""]
    L += _list(h.get("definitions") or [_t(lang, "proc.def_classes"), _t(lang, "proc.def_ref")], lang)
    L += [_h(lang, "tpro", 4, "req_mapping"), ""]
    reqs = h.get("requirements") or []
    if reqs:
        rows = []
        for r in reqs:
            st = {str(x) for x in r.get("steps", [])}
            refs = [s["ref"] for s in proc.steps if s.get("card_step") in st and s["type"] != "note"]
            rows.append([r["id"], r.get("text", ""), ", ".join(sorted(st)) or "–",
                         ", ".join(refs) if len(refs) <= 12 else f"{refs[0]} … {refs[-1]} ({len(refs)})"])
        L += _table([_t(lang, "col.requirement"), _t(lang, "col.text"), _t(lang, "col.card_steps"),
                     _t(lang, "col.proc_steps")], rows)
    else:
        L += [_t(lang, "todo"), ""]
    L += [_h(lang, "tpro", 5, "item_under_test"), ""]
    L += _text(h.get("item_under_test"), lang)
    if card.fields.get("Entry state"):
        L += [f"**{_t(lang, 'proc.entry_state')}** {card.fields['Entry state']}", ""]
    L += [_h(lang, "tpro", 6, "setup"), ""]
    L += _list(h.get("setup"), lang)
    pre = list(h.get("preconditions") or []) + [f"({card.id}) {p}" for p in card.prerequisites]
    L += [f"**{_t(lang, 'proc.preconditions')}**", ""] + _list(pre, lang)
    L += [_h(lang, "tpro", 7, "gse"), ""]
    gse = h.get("gse") or []
    if gse:
        L += _table([_t(lang, "col.item"), _t(lang, "col.id"), _t(lang, "col.version"), _t(lang, "col.cal_due")],
                    [[g.get("name"), g.get("id", "–"), g.get("version", "–"), g.get("cal_due", "–")] for g in gse])
    else:
        L += [_t(lang, "todo"), ""]
    L += [_h(lang, "tpro", 8, "instrumentation"), ""] + _list(h.get("instrumentation"), lang)
    L += [_h(lang, "tpro", 9, "facility"), ""] + _text(h.get("facility"), lang)
    L += [_h(lang, "tpro", 10, "conditions"), ""] + _list(h.get("conditions"), lang)
    L += [_h(lang, "tpro", 11, "documentation"), ""]
    L += _list(list(h.get("documentation") or []) + [_t(lang, "proc.asrun_rule")], lang)
    L += [_h(lang, "tpro", 12, "participants"), ""]
    parts = h.get("participants") or []
    L += (_table([_t(lang, "col.role"), _t(lang, "col.name")], [[p.get("role"), p.get("name", "–")] for p in parts])
          if parts else [_t(lang, "todo"), ""])
    L += [_h(lang, "tpro", 13, "constraints"), ""]
    cons = h.get("constraints") or {}
    for key in ("safety", "hazards", "change_rules", "qa"):
        if cons.get(key):
            L += [f"**{_t(lang, 'proc.c_' + key)}**", ""] + _list(cons[key], lang)
    L += [f"**{_t(lang, 'proc.abort')}**", ""] + _list(h.get("abort_criteria"), lang)
    L += [f"**{_t(lang, 'proc.redline_rule')}**", ""]
    off = card.sections.get("Off-Nominal Handling")
    if off:
        L += [f"**{_t(lang, 'proc.contingency', card=card.id)}**", "", off, ""]
    L += [_h(lang, "tpro", 14, "steps"), ""]
    rows = []
    for s in proc.steps:
        if s.get("ait") == "step":
            rows.append([f"**{s['ref']}**", s.get("ground", ""), f"**{s['text']}**", "", "", "", "", "", ""])
            continue
        rows.append([s["ref"], s.get("ground", ""), step_action(s, lang), step_expected(s, lang), "", "", "", "", ""])
    L += _table([_t(lang, "col.step"), _t(lang, "col.class"), _t(lang, "col.action"), _t(lang, "col.expected"),
                 _t(lang, "col.measured"), _t(lang, "col.pf"), _t(lang, "col.time"), _t(lang, "col.signature"),
                 _t(lang, "col.notes")], rows)
    if card.postconditions:
        L += [f"**{_t(lang, 'proc.postconditions', card=card.id)}**", ""] + _list(card.postconditions, lang)
    L += [f"**{_t(lang, 'proc.closing')}**", ""]
    L += _table([_t(lang, "col.role"), _t(lang, "col.name"), _t(lang, "col.signature"), _t(lang, "col.date")],
                [[_t(lang, "proc.role_tc"), "", "", ""], [_t(lang, "proc.role_qa"), "", "", ""],
                 [_t(lang, "proc.role_facility"), "", "", ""]])
    L += conversion_md(proc, lang, duration)
    return "\n".join(L)


def conversion_md(proc, lang=None, duration: dict | None = None) -> list[str]:
    c = proc.counts
    L = [f"## {_t(lang, 'proc.annex')}", ""]
    rows = [[_t(lang, "cnt.commands"), c["commands"]], [_t(lang, "cnt.card_gonogo"), c["card_gonogo"]],
            [_t(lang, "cnt.verify_lines"), c["verify_lines"]],
            [_t(lang, "cnt.convertible"), f"{c['verify_convertible']} / {c['verify_operator']}"],
            [_t(lang, "cnt.tlm_checks"), c["tlm_checks"]], [_t(lang, "cnt.canonical"), c["canonical_steps"]],
            [_t(lang, "cnt.grammar"), proc.options["grammar"]]]
    if "verify_by_class" in c:
        v = c["verify_by_class"]
        rows.append([_t(lang, "cnt.verify_by_class"), f"{v['G']} / {v['S']} / {v['O']}"])
    if duration:
        rows.append([_t(lang, "cnt.duration"), f"{duration['hours']:.2f} h [{_t(lang, 'engineering_estimate')}]"])
    L += _table([_t(lang, "col.quantity"), _t(lang, "col.value")], rows)
    if proc.findings:
        L += [f"**{_t(lang, 'proc.findings')}**", ""]
        L += _table([_t(lang, "col.severity"), _t(lang, "col.code"), _t(lang, "col.step"), _t(lang, "col.message")],
                    [[_t(lang, "sev." + f.severity), f.code, f.ref, f.message] for f in proc.findings])
    return L


def _rel(path: str) -> str:
    p = str(path).replace("\\", "/")
    i = p.find("sim/configs/")
    return p[i:] if i >= 0 else p


# ------------------------------------------------------------------ coverage
def coverage_md(data: dict, lang=None) -> list[str]:
    rows = []
    for c in data["cards"]:
        b = c["by_class"]
        rows.append([c["card"], c["steps"], c["tc"], c["verify"],
                     f"{b['G']['steps']} / {b['S']['steps']} / {b['O']['steps']}",
                     f"{b['G']['tc'] + b['S']['tc']} / {b['G']['verify'] + b['S']['verify']}"])
    t = data["totals"]
    b = t["by_class"]
    rows.append([f"**{_t(lang, 'cov.total')}**", t["steps"], t["tc"], t["verify"],
                 f"{b['G']['steps']} / {b['S']['steps']} / {b['O']['steps']}",
                 f"{b['G']['tc'] + b['S']['tc']} / {b['G']['verify'] + b['S']['verify']}"])
    L = _table([_t(lang, "col.card"), _t(lang, "col.steps"), "TC", _t(lang, "col.verify"),
                _t(lang, "col.gso"), _t(lang, "col.ground_tc_verify")], rows)
    s = t["share_pct"]
    L += [_t(lang, "cov.shares", g=f"{s['G']:.0f}", s=f"{s['S']:.0f}", o=f"{s['O']:.0f}"), ""]
    for v in data.get("variants", []):
        sh = v["share_pct"]
        L += [_t(lang, "cov.variant", name=v["name"], n=v["moved"], g=v["by_class"]["G"]["steps"],
                 s=v["by_class"]["S"]["steps"], o=v["by_class"]["O"]["steps"], po=f"{sh['O']:.0f}"), ""]
    if "duration" in data:
        d = data["duration"]
        L += [_t(lang, "cov.duration", h=f"{d['hours']:.2f}", tc=d["n_tc"], v=d["n_verify"],
                 setup=f"{d['setup_min']:g}", ttc=f"{d['tc_min']:g}", tv=f"{d['verify_min']:g}")
              + f" [{_t(lang, 'engineering_estimate')}]", ""]
    return L


# ------------------------------------------------------------------ report
def report_md(rep, lang=None) -> str:
    proc, a, s = rep.procedure, rep.asrun, rep.summary
    info = rep.info
    L = [f"# {rep.id}: {rep.title}", ""]
    if a.get("synthetic"):
        L += [f"> **{_t(lang, 'rep.synthetic')}** {a.get('note', '')}", ""]
    L += _table([_t(lang, "col.field"), _t(lang, "col.value")], [
        [_t(lang, "rep.procedure"), f"{proc.id} v{proc.version}"], [_t(lang, "rep.run_id"), a["run_id"]],
        [_t(lang, "rep.item"), " ".join(f"{k}={v}" for k, v in (a.get("item") or {}).items()) or "–"],
        [_t(lang, "rep.dates"), f"{a.get('start_utc', '–')} … {a.get('end_utc', '–')}"],
        [_t(lang, "rep.verdict"), _t(lang, "rep.v_" + info.get("verdict", "open"))]])
    L += [_h(lang, "trpt", 1, "introduction"), ""] + _text(info.get("purpose"), lang)
    for key in ("open_issues", "assumptions", "constraints"):
        if info.get(key):
            L += [f"**{_t(lang, 'rep.' + key)}**", ""] + _list(info[key], lang)
    L += [_h(lang, "trpt", 2, "documents"), ""]
    docs = list(info.get("documents") or [])
    docs.insert(0, f"{_t(lang, 'rep.applied_procedure')}: {proc.id} v{proc.version} ({_t(lang, 'proc.derived_from')} {proc.card.id})")
    if (proc.header.get("test_spec") or {}).get("id"):
        docs.insert(1, f"{_t(lang, 'proc.test_spec')}: {proc.header['test_spec']['id']} {proc.header['test_spec'].get('title', '')}")
    L += _list(docs, lang)
    L += [_h(lang, "trpt", 3, "definitions"), ""]
    L += _list(info.get("definitions") or [_t(lang, "rep.def_margin"), _t(lang, "proc.def_classes")], lang)
    L += [_h(lang, "trpt", 4, "results"), ""]
    conf = a.get("configuration") or {}
    if conf:
        L += [f"**{_t(lang, 'rep.configuration')}**", ""] + _table(
            [_t(lang, "col.field"), _t(lang, "col.value")], [[k, v] for k, v in conf.items()])
    rows = []
    for r in rep.results:
        rows.append([r.ref, r.step.get("ground", ""), canonical.describe(r.step), step_expected(r.step, lang),
                     r.measured, _t(lang, "st." + r.status), r.margin_pct, r.time_utc, r.by, r.note or r.anomaly])
    L += [f"**{_t(lang, 'rep.asrun')}**", ""]
    L += _table([_t(lang, "col.step"), _t(lang, "col.class"), _t(lang, "col.action"), _t(lang, "col.expected"),
                 _t(lang, "col.measured"), _t(lang, "col.result"), _t(lang, "col.margin"), _t(lang, "col.time"),
                 _t(lang, "col.by"), _t(lang, "col.notes")], rows)
    L += [f"**{_t(lang, 'rep.synthesis')}**", ""]
    L += [_t(lang, "rep.synthesis_text", req=s["steps_required"], rec=s["steps_recorded"], p=s["pass"],
             f=s["fail"], k=s["skip"], d=s["done"], n=s["not_run"], c=s["tlm_checks"], cp=s["tlm_checks_passed"],
             m=_cell(s["min_margin_pct"])), ""]
    pct = f"{info.get('near_limit_pct', 10):g}"
    L += [f"**{_t(lang, 'rep.near_limit', pct=pct)}**", ""]
    if rep.near_limit:
        L += _table([_t(lang, "col.step"), _t(lang, "col.parameter"), _t(lang, "col.measured"), _t(lang, "col.limit"),
                     _t(lang, "col.margin"), _t(lang, "col.assessment")],
                    [[x["ref"], x["parameter"], f"{x['measured']} {x['unit']}".strip(),
                      f"{x['condition']} {x['limit']}", x["margin_pct"],
                      x["assessment"] or f"**{_t(lang, 'rep.assessment_needed')}**"] for x in rep.near_limit])
    else:
        L += [_t(lang, "none"), ""]
    if info.get("assessment"):
        L += [f"**{_t(lang, 'rep.assessment')}**", ""] + _text(info["assessment"], lang)
    L += [_h(lang, "trpt", 5, "anomalies"), ""]
    if rep.deviations:
        L += _table([_t(lang, "col.kind"), _t(lang, "col.step"), _t(lang, "col.text")],
                    [[_t(lang, "dev." + d["kind"]), d["ref"], d["text"]] for d in rep.deviations])
    else:
        L += [_t(lang, "rep.no_deviations"), ""]
    L += [f"**{_t(lang, 'rep.ncrs')}**", ""]
    L += (_table([_t(lang, "col.ncr"), _t(lang, "col.step"), _t(lang, "col.text")],
                 [[n["ncr_no"], n["procedure_no"], n["description"]] for n in rep.ncrs])
          if rep.ncrs else [_t(lang, "none"), ""])
    L += [_h(lang, "trpt", 6, "conclusions"), ""]
    if rep.requirements:
        L += _table([_t(lang, "col.requirement"), _t(lang, "col.text"), _t(lang, "col.method"), _t(lang, "col.card_steps"),
                     _t(lang, "col.verdict"), _t(lang, "col.evidence")],
                    [[r["requirement"], r["text"], r["method"], ", ".join(r["card_steps"]),
                      _t(lang, "vd." + r["verdict"]), f"{rep.id}; {r['evidence']['run_id']}"] for r in rep.requirements])
    L += [f"**{_t(lang, 'rep.judgement')}**", ""] + _text(info.get("judgement") or _t(lang, "rep.v_" + info.get("verdict", "open")), lang)
    L += [f"**{_t(lang, 'rep.open_items')}**", ""] + _list(info.get("open_items") or [_t(lang, "none")], lang)
    L += [f"**{_t(lang, 'rep.analyses')}**", ""] + _list(info.get("analyses") or [_t(lang, "none")], lang)
    L += _table([_t(lang, "col.role"), _t(lang, "col.name"), _t(lang, "col.signature"), _t(lang, "col.date")],
                [[_t(lang, "proc.role_tc"), "", "", ""], [_t(lang, "proc.role_qa"), "", "", ""]])
    return "\n".join(L)


# ------------------------------------------------------------------ NCR
def ncr_md(doc: dict, problems: dict[str, list[str]], lang=None) -> str:
    d = _drd.load("ncr")
    L = [f"# {doc.get('title') or _t(lang, 'ncr.title', project=doc.get('project', ''))}", ""]
    recs = doc.get("ncrs", [])
    L += _table([_t(lang, "col.ncr"), _t(lang, "col.status"), _t(lang, "drd.ncr.classification"),
                 _t(lang, "col.disposition"), _t(lang, "drd.ncr.nc_item"), _t(lang, "drd.ncr.procedure_no"),
                 _t(lang, "col.problems")],
                [[r.get("ncr_no"), _t(lang, "ncr.s_" + r.get("status", "open")), r.get("classification") or "–",
                  r.get("disposition") or "–", r.get("nc_item") or "–", r.get("procedure_no") or "–",
                  len(problems.get(r.get("ncr_no"), []))] for r in recs])
    for r in recs:
        L += [f"## {r.get('ncr_no')}", ""]
        rows = [[h["n"], _t(lang, f"drd.ncr.{h['key']}"), r.get(h["key"]) or "–"] for h in d.headings]
        for k in ("disposition", "retest", "vcd_effect", "rfw_id"):
            if r.get(k):
                rows.append(["–", _t(lang, "col." + k), r[k]])
        L += _table(["#", _t(lang, "col.field"), _t(lang, "col.value")], rows)
        if problems.get(r.get("ncr_no")):
            L += [f"**{_t(lang, 'col.problems')}**", ""] + _list(problems[r["ncr_no"]], lang)
    return "\n".join(L)
