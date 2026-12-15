"""Command line: ``c2o-mfg <command> ...``.

    c2o-mfg bom        --input bom.yaml            BOM roll-up, CIDL, checks
    c2o-mfg explode    --input bom.yaml            indented BOM with extended quantities
    c2o-mfg whereused  --input bom.yaml --pn PN
    c2o-mfg cost       --input cost.yaml           cost roll-up with uncertainty
    c2o-mfg schedule   --input schedule.yaml       CPM of an activity network
    c2o-mfg procure    --input procurement.yaml    procurement plan
    c2o-mfg traveller  --input traveller.yaml      traveller status and printable form
    c2o-mfg asbuilt    --input asbuilt.yaml        ABCL and discrepancies
    c2o-mfg handover   --input handover.yaml       EIDP index, se_trace evidence, ait_kit status, CycloneDX
    c2o-mfg run        --input <any case>          dispatch on the schema line
    c2o-mfg kicad      --csv|--xml FILE --parent PN   KiCad BOM -> c2o.mfg.parts/1 + structure lines
    c2o-mfg pert       --o 8 --m 12 --p 20 [--conf 80]
    c2o-mfg validate   [--report md|json|yaml] [--document]

Common options: ``--format md|json|yaml``, ``--lang en|fr``, ``--eosat1 PATH``,
``--out DIR`` (writes ``<kind>_result.<fmt>``, any extra files of the case and
appends rows to ``DIR/NUMBERS.md``). Exit status 1 when a check fails (a
structural BOM error, mass over its allocation, a late item, a bypassed hold
point, an uncovered as-built discrepancy, a CI not ready, a benchmark not
reproduced), so CI can own a closure claim.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

from . import __version__
from ._core import bench, i18n, numbers
from .cases import CaseResult, run_asbuilt, run_bom, run_case, run_cost, run_handover, run_procurement, run_schedule
from .cases import run_traveller

PKG = Path(__file__).resolve().parent
BENCH_DIR = PKG.parents[1] / "benchmarks"


def _fmt_cell(v, lang=None) -> str:
    if getattr(v, "key", None):
        return i18n.t(v.key, lang, **getattr(v, "kw", {}))
    if isinstance(v, float):
        return f"{v:.4g}"
    return str(v)


def col(key: str, lang: str | None) -> str:
    if key.startswith("cost_"):
        return i18n.t("mfg.col.cost", lang, currency=key[5:])
    if key.startswith("lead_p") and key != "lead_p50":
        return i18n.t("mfg.col.lead_conf", lang, p=key[6:])
    return i18n.t(f"mfg.col.{key}", lang)


def render_md(res: CaseResult, lang: str | None = None) -> str:
    from .cases import legal_notice_block
    out = [f"# {res.title}", ""] + legal_notice_block(lang)
    for name, head, rows in res.tables:
        out += [f"## {i18n.t(f'mfg.table.{name}', lang)}", ""]
        out.append("| " + " | ".join(col(h, lang) for h in head) + " |")
        out.append("|" + "---|" * len(head))
        for r in rows:
            out.append("| " + " | ".join(_fmt_cell(c, lang).replace("|", "\\|") for c in r) + " |")
        out.append("")
    if res.checks:
        out += [f"## {i18n.t('mfg.checks', lang)}", ""]
        for c in res.checks:
            mark = i18n.t("mfg.pass" if c.passed else "mfg.fail", lang)
            out.append(f"- **{mark}** {_fmt_cell(c.name, lang)}: {c.detail}")
        out.append("")
    return "\n".join(out)


def _dump(res: CaseResult, fmt: str, lang) -> str:
    if fmt == "json":
        return json.dumps(res.as_dict(), indent=2, default=str)
    if fmt == "yaml":
        return yaml.safe_dump(json.loads(json.dumps(res.as_dict(), default=str)), sort_keys=False, allow_unicode=True)
    return render_md(res, lang)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="c2o-mfg", description="Manufacturing, procurement and build (C2O T25)")
    p.add_argument("--version", action="version", version=f"c2o-mfg {__version__}")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=("md", "json", "yaml"), default="md")
    common.add_argument("--lang", choices=("en", "fr"), default=None)
    common.add_argument("--eosat1", default=None, help="EOSAT-1 config root (default: sim/configs/eosat1)")
    common.add_argument("--out", default=None, help="directory for result files and NUMBERS.md")
    common.add_argument("--plot", action="store_true", help="accepted for CLI uniformity; mfg draws no figure in P1")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("bom", "cost", "schedule", "procure", "traveller", "asbuilt", "handover", "run", "explode"):
        s = sub.add_parser(name, parents=[common])
        s.add_argument("--input", required=True)
    s = sub.add_parser("whereused", parents=[common])
    s.add_argument("--input", required=True)
    s.add_argument("--pn", required=True)
    s = sub.add_parser("kicad", parents=[common])
    g = s.add_mutually_exclusive_group(required=True)
    g.add_argument("--csv")
    g.add_argument("--xml")
    s.add_argument("--parent", required=True)
    s.add_argument("--pn-field", default="MPN")
    s = sub.add_parser("pert", parents=[common])
    s.add_argument("--o", type=float, required=True)
    s.add_argument("--m", type=float, required=True)
    s.add_argument("--p", type=float, required=True)
    s.add_argument("--conf", type=float, default=80)
    s = sub.add_parser("validate", parents=[common])
    s.add_argument("--report", choices=("md", "json", "yaml"), default="md")
    s.add_argument("--dir", default=str(BENCH_DIR))
    s.add_argument("--document", action="store_true", help="print the whole VALIDATION.md")
    a = p.parse_args(argv)
    lang = a.lang

    runners = {"bom": run_bom, "cost": run_cost, "schedule": run_schedule, "procure": run_procurement,
               "traveller": run_traveller, "asbuilt": run_asbuilt, "handover": run_handover, "run": run_case}
    if a.cmd in runners:
        res = runners[a.cmd](a.input, a.eosat1)
        print(_dump(res, a.format, lang))
        if a.out:
            out = Path(a.out)
            out.mkdir(parents=True, exist_ok=True)
            (out / f"{res.kind}_result.{a.format}").write_text(_dump(res, a.format, lang), encoding="utf-8")
            for name, text in res.files.items():
                (out / name).write_text(text, encoding="utf-8")
                print(i18n.t("mfg.file_written", lang, path=out / name), file=sys.stderr)
            if res.rows:
                path = numbers.write_numbers_md(res.rows, out / "NUMBERS.md", append=True)
                print(i18n.t("mfg.numbers_written", lang, path=path), file=sys.stderr)
        return 0 if res.passed else 1

    if a.cmd == "explode":
        from .bom import load_bom
        bom = load_bom(a.input, a.eosat1)
        rows = [{"level": r["level"], "pn": r["pn"], "name": bom.parts[r["pn"]].name, "qty_ext": r["qty_ext"],
                 "ci": bom.parts[r["pn"]].ci} for r in bom.explode()]
        if a.format == "md":
            print(f"| {col('level', lang)} | {col('pn', lang)} | {col('name', lang)} | {col('qty', lang)} | "
                  f"{col('ci', lang)} |\n|---|---|---|---|---|")
            for r in rows:
                print(f"| {r['level']} | {'.' * r['level']}{r['pn']} | {r['name']} | {r['qty_ext']:g} | {r['ci']} |")
        else:
            print(json.dumps(rows, indent=2) if a.format == "json" else yaml.safe_dump(rows, sort_keys=False))
        return 0

    if a.cmd == "whereused":
        from .bom import load_bom
        bom = load_bom(a.input, a.eosat1)
        print(yaml.safe_dump([{"parent": par, "qty": q} for par, q in bom.where_used(a.pn)], sort_keys=False))
        return 0

    if a.cmd == "kicad":
        from .importers import _group_rows, read_kicad_csv, read_kicad_xml
        rows = read_kicad_csv(Path(a.csv)) if a.csv else read_kicad_xml(Path(a.xml))
        parts, lines = _group_rows(rows, {"parent": a.parent, "pn_field": a.pn_field}, "kicad")
        keep = ("pn", "name", "kind", "supplier", "supplier_pn", "note")
        doc = {"schema": "c2o.mfg.parts/1",
               "parts": [{k: getattr(pt, k) for k in keep if getattr(pt, k) not in (None, "")} for pt in parts],
               "structure": {a.parent: [{"pn": ln.pn, "qty": ln.qty, "refdes": ln.refdes} for ln in lines]}}
        print(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True))
        return 0

    if a.cmd == "pert":
        from .dist import Dist
        d = Dist("pert", a.m, 0.0, a.o, a.m, a.p)
        print(yaml.safe_dump({"te": d.mean(), "sd": d.sd(), "p50": d.ppf(0.5), f"p{a.conf:g}": d.ppf(a.conf / 100)},
                             sort_keys=False))
        return 0

    if a.cmd == "validate" and a.document:
        from .validation_doc import document
        print(document(Path(a.dir)))
        return 0
    if a.cmd == "validate":
        results = bench.run(bench.load_dir(a.dir))
        print(bench.report(results, a.report), end="")
        return 0 if all(r.passed for r in results) else 1
    return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
