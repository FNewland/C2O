"""Render a pack: Markdown (the pack), HTML (the same content, series colours), CSV (the RID sheet).

Plain string building from the standard library (no template engine: TOOL_MAP principle 1 keeps
runtime dependencies to the standard set). Output is a pure function of the pack, so an unchanged
baseline gives identical bytes.
"""
from __future__ import annotations

import csv
import html
import io
import math
import re
from pathlib import Path

import yaml

from ._core import i18n

RID_FIELDS = Path(__file__).resolve().parent / "data" / "rid_fields.yaml"


def _t(key: str, lang: str | None, **kw) -> str:
    return i18n.t(f"review_pack.{key}", lang, **kw)


def num(v, fmt: str = ".2f") -> str:
    if v is None:
        return "-"
    if isinstance(v, bool):
        return str(v)
    if isinstance(v, (int, float)):
        if isinstance(v, float) and not math.isfinite(v):
            return str(v)
        return format(v, fmt)
    return str(v)


def table(head: list[str], rows: list[list]) -> list[str]:
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "\\|").replace("\n", " ") for c in r) + " |")
    out.append("")
    return out


def status_word(st: str, lang: str | None) -> str:
    return _t(f"status.{st}", lang)


def band_word(b: str, lang: str | None) -> str:
    try:
        return _t(f"band.{b}", lang)
    except KeyError:          # a user's own scheme may name other bands
        return b


def outcome_word(o: str, lang: str | None) -> str:
    return _t("outcome." + o.lower().replace(" ", "_"), lang)


# ------------------------------------------------------------------ sections
def _sec_answers(pk, lang) -> list[str]:
    from .reviews import questions
    S = pk.sections
    ans = {}
    ans["baseline"] = _t("ans.baseline", lang, baseline=pk.baseline or "-", n=len(pk.inputs), sha=pk.inputs_sha[:12])
    r = S.get("requirements")
    ans["requirements"] = (_t("ans.requirements", lang, n=r["n"], method=num(r.get("method_pct"), ".1f"),
                                tbx=r.get("tbx_open", "-")) if r else _t("ans.none", lang))
    m = S.get("margins")
    if m:
        fails = [x for x in m if not x["passed"]]
        ans["margins"] = _t("ans.margins", lang, n=len(m), fail=len(fails),
                            names=", ".join(f"{x['budget']}/{x['policy']}" for x in fails) or "-")
    else:
        ans["margins"] = _t("ans.none", lang)
    v = S.get("vcd")
    ans["vcd"] = (_t("ans.vcd", lang, at=v["at"], due=v["due"], closed=v["closed"],
                      open=len(v["open_due"]), iov=len(v["open_iov"])) if v else _t("ans.none", lang))
    rk = S.get("risks")
    ans["risks"] = (_t("ans.risks", lang, n=rk["n"], counts=", ".join(f"{v_} {band_word(k, lang)}" for k, v_ in rk["counts"].items() if v_),
                         sum=rk["sum_of_scores"]) if rk else _t("ans.none", lang))
    rows = [[q["id"], _t(f"q.{q['id']}", lang), ans[q["section"]]] for q in questions()]
    return [f"## 1. {_t('h.questions', lang)}", ""] + table(
        [_t("col.q", lang), _t("col.question", lang), _t("col.answer", lang)], rows)


def _sec_gates(pk, lang) -> list[str]:
    g = pk.sections.get("gates")
    if not g:
        return []
    out = [f"## 2. {_t('h.gates', lang)}", ""]
    if g.get("source"):
        out += [_t("gates.source", lang, title=g.get("title") or g["review"], source=g["source"]), ""]
    rows = [[r["id"], r["question"], _t(f"prio.{r['priority']}", lang), status_word(r["status"], lang),
             r["evidence"], r["disposition"] or "-"] for r in g["rows"]]
    out += table([_t("col.id", lang), _t("col.criterion", lang), _t("col.priority", lang), _t("col.status", lang),
                  _t("col.evidence", lang), _t("col.disposition", lang)], rows)
    out += [f"**{_t('gates.outcome', lang, outcome=outcome_word(g['outcome'], lang))}** "
            + _t("gates.counts", lang, must=g["must"], fail=g["must_fail"], part=g["must_partial"], open=g["must_open"]), ""]
    if g["fail_without_disposition"]:
        out += [_t("gates.undisposed", lang, ids=", ".join(g["fail_without_disposition"])), ""]
    if g["actions"]:
        out += [_t("gates.actions", lang, ids=", ".join(g["actions"])), ""]
    out += [_t("gates.rule", lang, max=g["rule"]["max_must_fail"],
               disp=_t("yes" if g["rule"]["fail_needs_disposition"] else "no", lang)), ""]
    return out


def _sec_requirements(pk, lang) -> list[str]:
    r = pk.sections.get("requirements")
    if not r:
        return []
    out = [f"## 3. {_t('h.requirements', lang)}", ""]
    rows = [[_t("req.n", lang), r["n"]]]
    for k, v in (r.get("by_level") or {}).items():
        rows.append([_t("req.level", lang, level=k), v])
    for k, f in (("sr_allocated_pct", ".1f"), ("method_pct", ".1f"), ("upward_pct", ".1f"),
                 ("verification_pct", ".1f"), ("tbx_open", "d"), ("tbx_pct", ".1f")):
        if r.get(k) is not None:
            rows.append([_t(f"req.{k}", lang), num(r[k], f)])
    out += table([_t("col.quantity", lang), _t("col.value", lang)], rows)
    if r.get("source"):
        out += [_t("source", lang, source=r["source"]), ""]
    return out


def _sec_margins(pk, lang) -> list[str]:
    m = pk.sections.get("margins")
    if not m:
        return []
    out = [f"## 4. {_t('h.margins', lang, review=pk.review, phase=pk.phase)}", ""]
    rows = []
    for x in m:
        u = x["unit"]
        if x["kind"] == "allocation":
            rows.append([x["budget"], x["policy"], f"{num(x['total'], '.3f')} {u}", f"{num(x['allocation'], '.2f')} {u}",
                         f"{num(x['margin'], '+.3f')} {u}", f"{num(x['margin_pct'], '+.1f')} %",
                         _t("margins.zero_alloc", lang, v=num(x["allocation_for_zero_margin"], ".2f"), u=u),
                         status_word("P" if x["passed"] else "F", lang)])
        else:
            thr = f"; {_t('margins.threshold', lang, v=num(x['threshold_pct'], 'g'))}" if "threshold_pct" in x else ""
            rows.append([x["budget"], x["policy"], f"{num(x['capability'], '.2f')} {u}", f"{num(x['required'], '.2f')} {u}",
                         f"{num(x['margin'], '+.2f')} {u}", f"{num(x['margin_pct'], '+.1f')} %",
                         f"(C - D)/C {num(x['margin_vs_capability_pct'], '.1f')} %{thr}",
                         status_word("P" if x["passed"] else "F", lang)])
    out += table([_t("col.budget", lang), _t("col.policy", lang), _t("col.estimate", lang), _t("col.limit", lang),
                  _t("col.margin", lang), _t("col.margin_pct", lang), _t("col.notes", lang), _t("col.status", lang)], rows)
    out += [_t("margins.note", lang), ""]
    return out


def _sec_vcd(pk, lang) -> list[str]:
    v = pk.sections.get("vcd")
    if not v:
        return []
    out = [f"## 5. {_t('h.vcd', lang, at=v['at'])}", ""]
    rows = [[_t("vcd.n", lang), v["n"]], [_t("vcd.due", lang, at=v["at"]), v["due"]],
            [_t("vcd.closed", lang), v["closed"]], [_t("vcd.open_due", lang), f"{len(v['open_due'])}: {', '.join(v['open_due']) or '-'}"],
            [_t("vcd.open_iov", lang), f"{len(v['open_iov'])}: {', '.join(v['open_iov']) or '-'}"],
            [_t("vcd.rfd", lang), ", ".join(v["closed_rfd"] + v["closed_rfw"]) or "-"],
            [_t("vcd.ops", lang), ", ".join(v["closed_ops"]) or "-"]]
    out += table([_t("col.quantity", lang), _t("col.value", lang)], rows)
    rows = [[s, v["planned_cum"].get(s, "-"), v["achieved_cum"].get(s, "-")] for s in v["planned_cum"]]
    out += table([_t("col.review", lang), _t("vcd.planned", lang), _t("vcd.achieved", lang)], rows)
    rows = [[x["id"], x["methods"], x["level_stage"], x["status"], x["compliance"] or "-", x["documents"] or "-"]
            for x in v["lines"]]
    out += table([_t("col.id", lang), _t("col.method", lang), _t("col.level_stage", lang), _t("col.status", lang),
                  _t("col.compliance", lang), _t("col.documents", lang)], rows)
    return out


def _sec_risks(pk, lang) -> list[str]:
    r = pk.sections.get("risks")
    if not r:
        return []
    out = [f"## 6. {_t('h.risks', lang, review=pk.review)}", "", _t("risks.scheme", lang, name=r["scheme_name"]), ""]
    cmp_ = bool(r.get("compare_scheme"))
    head = [_t("col.id", lang), _t("col.risk", lang), "L", "C", _t("col.score", lang), _t("col.band", lang)]
    if cmp_:
        head += [_t("risks.compare", lang, scheme=r["compare_scheme"])]
    head += [_t("col.status", lang), _t("col.mitigation", lang)]
    rows = []
    for x in r["rows"]:
        row = [x["id"], x["title"], x["likelihood"], x["consequence"], x["score"], band_word(x["band"], lang)]
        if cmp_:
            ok = _t("acceptable" if x["compare_acceptable"] else "unacceptable", lang)
            row += [f"{x['compare_cell']} {band_word(x['compare_band'], lang)} ({ok})"]
        row += [x["status"], "; ".join(s for s in (x["mitigation"], x["disposition"]) if s) or "-"]
        rows.append(row)
    out += table(head, rows)
    out += [_t("risks.counts", lang, counts=", ".join(f"{band_word(k, lang)} {v}" for k, v in r["counts"].items()),
               sum=r["sum_of_scores"], unacc=len(r["unacceptable"])), ""]
    if r["blocking"]:
        out += [_t("risks.blocking", lang, ids=", ".join(r["blocking"])), ""]
    return out


def _sec_items(pk, lang) -> list[str]:
    s = pk.sections.get("items")
    if not s:
        return []
    out = [f"## 7. {_t('h.items', lang, review=pk.review)}", ""]
    if s["by_type"]:
        rows = [[t, d["listed"], d["open"], d["open_major"], ", ".join(d["open_ids"]) or "-"] for t, d in s["by_type"].items()]
        out += table([_t("col.type", lang), _t("items.listed", lang), _t("items.open", lang),
                      _t("items.open_major", lang), _t("items.open_ids", lang)], rows)
    for t in s["tallies"]:
        keys = ("raised", "withdrawn", "rejected", "valid", "major", "minor") + (
            ("closed_collocation", "with_action", "to_board") if t["type"] == "RID" else ())
        rows = [[_t(f"tally.{k}", lang), t[k]] for k in keys if k in t]
        for rv, d in (t.get("open_by_review") or {}).items():
            rows.append([_t("tally.open_at", lang, review=rv), f"{d['open']} ({_t('tally.major_n', lang, n=d['open_major'])})"])
        out += [f"**{_t('items.tally', lang, type=t['type'], review=t['review'] or '-')}**", ""]
        out += table([_t("col.quantity", lang), _t("col.value", lang)], rows)
    c = pk.sections.get("rid_closure")
    if c:
        u = c["unit"]
        out += [f"**{_t('rid.title', lang)}** ({_t('engineering_estimate', lang)})", ""]
        out += table([_t("col.quantity", lang), _t("col.value", lang)], [
            [_t("rid.actions", lang), f"{c['actions_minor']} minor (tau {num(c['tau_minor'], 'g')} {u}), "
                                      f"{c['actions_major']} major (tau {num(c['tau_major'], 'g')} {u})"],
            [_t("rid.expected_open", lang, h=num(c["horizon"], "g"), u=u), num(c["expected_open"], ".2f")],
            [_t("rid.t90", lang), f"{num(c['t90'], '.2f')} {u}"],
            [_t("rid.p_major", lang, h=num(c["horizon"], "g"), u=u), num(c["p_major_open"], ".3f")]])
    return out


def _sec_evm(pk, lang) -> list[str]:
    e = pk.sections.get("evm")
    if not e:
        return []
    i, u = e["indicators"], e["unit"]
    out = [f"## 8. {_t('h.evm', lang, month=num(e['status_month'], 'g'))}", ""]
    rows = [["BAC", f"{num(i['bac'], '.1f')} {u}"], ["PV", f"{num(i['pv'], '.1f')} {u}"],
            ["EV", f"{num(i['ev'], '.1f')} {u}"], ["AC", f"{num(i['ac'], '.1f')} {u}"],
            ["CV = EV - AC", f"{num(i['cv'], '+.1f')} {u}"], ["SV = EV - PV", f"{num(i['sv'], '+.1f')} {u}"],
            ["CPI = EV / AC", num(i["cpi"], ".3f")], ["SPI = EV / PV", num(i["spi"], ".3f")],
            ["EAC = BAC / CPI", f"{num(i['eac_cpi'], '.1f')} {u}"],
            ["EAC = AC + (BAC - EV)", f"{num(i['eac_budget'], '.1f')} {u}"],
            ["EAC = AC + (BAC - EV) / (CPI SPI)", f"{num(i['eac_composite'], '.1f')} {u}"],
            ["VAC = BAC - EAC", f"{num(i['vac'], '+.1f')} {u}"],
            ["TCPI = (BAC - EV) / (BAC - AC)", num(i["tcpi_bac"], ".3f")]]
    if "tcpi_eac" in i:
        rows.append(["TCPI = (BAC - EV) / (EAC - AC)", num(i["tcpi_eac"], ".3f")])
    rows.append([_t("evm.forecast_spi", lang), _t("evm.months", lang, v=num(e["forecast_spi_months"], ".1f"),
                                                    slip=num(e["slip_spi_months"], "+.1f"))])
    es = e.get("earned_schedule")
    if es:
        rows += [[_t("evm.es", lang), _t("evm.es_v", lang, es=num(es["es"], ".2f"), at=num(es["at"], "g"))],
                 ["SV(t) = ES - AT", num(es["sv_t"], "+.2f")], ["SPI(t) = ES / AT", num(es["spi_t"], ".3f")],
                 [_t("evm.forecast_es", lang), _t("evm.months", lang, v=num(es["ieac_t"], ".1f"), slip=num(es["slip_t"], "+.1f"))]]
    out += table([_t("col.quantity", lang), _t("col.value", lang)], rows)
    if any("cpi" in x for x in e["elements"]):
        rows = [[x["wbs"], x["name"], num(x["bac"], ".1f"), num(x.get("pv"), ".1f"), num(x.get("ev"), ".1f"),
                 num(x.get("ac"), ".1f"), num(x.get("cv"), "+.1f"), num(x.get("sv"), "+.1f"), num(x.get("cpi"), ".3f"),
                 num(x.get("spi"), ".3f")] for x in e["elements"]]
        out += table(["WBS", _t("col.element", lang), "BAC", "PV", "EV", "AC", "CV", "SV", "CPI", "SPI"], rows)
    return out


def _sec_results(pk, lang) -> list[str]:
    r = pk.sections.get("results")
    if r is None:
        return []
    out = [f"## 9. {_t('h.results', lang)}", ""]
    rows = [[x["id"], x["tool"] or "-", x["produced"] or "-", _t(f"stale.{x['status']}", lang),
             ", ".join(x["changed"] + x["missing_inputs"]) or "-",
             ", ".join(f"{k} ({x['vcd'][k]})" if k in x["vcd"] else k for k in x["requirements"]) or "-",
             {True: _t("status.P", lang), False: _t("status.F", lang), None: "-"}[x["passed"]]] for x in r]
    out += table([_t("col.id", lang), _t("col.tool", lang), _t("col.produced", lang), _t("col.status", lang),
                  _t("col.changed", lang), _t("col.requirements", lang), _t("col.result", lang)], rows)
    return out


def _sec_inputs(pk, lang) -> list[str]:
    out = [f"## 10. {_t('h.inputs', lang)}", ""]
    out += table([_t("col.file", lang), "SHA-256"], [[p, s[:16]] for p, s in pk.inputs])
    if pk.assumptions:
        out += [f"**{_t('h.assumptions', lang)}**", ""] + [f"- {a}" for a in pk.assumptions] + [""]
    if pk.findings:
        out += [f"**{_t('h.findings', lang)}**", ""] + [f"- {f}" for f in pk.findings] + [""]
    out += [f"## {_t('h.checks', lang)}", ""]
    for c in pk.checks:
        out.append(f"- **{_t('pass' if c.passed else 'fail', lang)}** {c.name}: {c.detail}")
    out.append("")
    return out


def markdown(pk, lang: str | None = None) -> str:
    from . import TOOL, __version__
    rv = pk.sections.get("review", {})
    title = pk.title or _t("title", lang, project=pk.project, review=pk.review)
    out = [f"# {title}", "",
           _t("header", lang, name=rv.get("name", pk.review), objective=rv.get("objective", "")), "",
           table([_t("col.quantity", lang), _t("col.value", lang)], [
               [_t("meta.baseline", lang), pk.baseline or "-"], [_t("meta.date", lang), pk.date or "-"],
               [_t("meta.phase", lang), pk.phase], [_t("meta.nasa", lang), rv.get("nasa", "-")],
               [_t("meta.tool", lang), f"{TOOL} {__version__}"], [_t("meta.inputs_sha", lang), pk.inputs_sha]])]
    out = out[:4] + out[4]
    if pk.note:
        out += [pk.note.strip(), ""]
    for f in (_sec_answers, _sec_gates, _sec_requirements, _sec_margins, _sec_vcd, _sec_risks, _sec_items,
              _sec_evm, _sec_results, _sec_inputs):
        out += f(pk, lang)
    return "\n".join(out).rstrip() + "\n"


# ------------------------------------------------------------------ HTML
_CSS = ("body{font-family:Montserrat,'DejaVu Sans',sans-serif;max-width:60em;margin:2em auto;color:#222}"
        "table{border-collapse:collapse;margin:0.5em 0 1em}td,th{border:1px solid #bbb;padding:0.2em 0.5em;"
        "vertical-align:top}th{background:#e8eef5}h1,h2{color:#1f4e79}code{background:#f4f4f4}")


def _inline(s: str) -> str:
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return re.sub(r"`(.+?)`", r"<code>\1</code>", s)


def to_html(md: str, title: str, lang: str | None = None) -> str:
    """The pack's Markdown as a standalone HTML page (headings, tables, lists, paragraphs only)."""
    out = [f'<!DOCTYPE html>\n<html lang="{lang or "en"}">\n<head>\n<meta charset="utf-8">',
           f"<title>{html.escape(title)}</title>\n<style>{_CSS}</style>\n</head>\n<body>"]
    lines = md.splitlines()
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("#"):
            n = len(ln) - len(ln.lstrip("#"))
            out.append(f"<h{n}>{_inline(ln[n:].strip())}</h{n}>")
        elif ln.startswith("| "):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(lines[i])
                i += 1
            cells = [[c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", r)[1:-1]] for r in rows]
            out.append("<table>")
            out.append("<tr>" + "".join(f"<th>{_inline(c)}</th>" for c in cells[0]) + "</tr>")
            for r in cells[2:]:
                out.append("<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in r) + "</tr>")
            out.append("</table>")
            continue
        elif ln.startswith("- "):
            out.append("<ul>")
            while i < len(lines) and lines[i].startswith("- "):
                out.append(f"<li>{_inline(lines[i][2:])}</li>")
                i += 1
            out.append("</ul>")
            continue
        elif ln.strip():
            out.append(f"<p>{_inline(ln)}</p>")
        i += 1
    out.append("</body>\n</html>\n")
    return "\n".join(out)


# ------------------------------------------------------------------ RID sheet
def rid_columns(lang: str | None = None) -> list[tuple[str, str]]:
    d = yaml.safe_load(RID_FIELDS.read_text(encoding="utf-8"))
    return [(c["key"], _t(f"rid.col.{c['key']}", lang)) for c in d["columns"]]


def rid_sheet(pk, items=None, lang: str | None = None, blank_rows: int = 5) -> str:
    """CSV with the ECSS-M-ST-10-01C Annex B fields: the RIDs on record, then blank rows to fill."""
    cols = rid_columns(lang)
    buf = io.StringIO(newline="")
    w = csv.writer(buf, lineterminator="\n")
    w.writerow([h for _, h in cols])
    for it in (items.items if items else []):
        if it.type != "RID":
            continue
        rec = {"id": it.id, "review": it.review, "title": it.title, "severity": it.severity, "status": it.status,
               **it.fields}
        w.writerow([rec.get(k, "") for k, _ in cols])
    for n in range(blank_rows):
        w.writerow([f"{pk.review}-RID-NEW-{n + 1:02d}" if k == "id" else (pk.review if k == "review" else "")
                    for k, _ in cols])
    return buf.getvalue()
