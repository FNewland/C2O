"""Command line: ``c2o-ait_kit <command> ...``.

    c2o-ait_kit procedure --input case.yaml [--out DIR]   card -> AIT test procedure (.md + canonical .yaml)
    c2o-ait_kit coverage  --input case.yaml               ground-test coverage of a set of cards
    c2o-ait_kit report    --input case.yaml [--out DIR]   as-run record -> test report, NCR stubs, VCD evidence
    c2o-ait_kit ncr       --input log.yaml                NCR forms and completeness checks
    c2o-ait_kit ncr-new   [--id NCR-001]                  blank NCR record (ECSS-Q-ST-10-09C Annex A fields)
    c2o-ait_kit run       --input case.yaml               dispatch on the schema line
    c2o-ait_kit card      --card commissioning/eps_checkout.md   counts and findings for one card
    c2o-ait_kit duration  --tc 20 --verify 30 [--setup "30 min"]  functional-test duration (engineering estimate)
    c2o-ait_kit drd [tpro|trpt|ncr]                       the DRD headings the documents answer
    c2o-ait_kit validate [--report md|json|yaml] [--document]   benchmark cases (whole VALIDATION.md)

Common options: ``--format md|json|yaml``, ``--lang en|fr``, ``--eosat1 PATH``
(config root, default sim/configs/eosat1), ``--out DIR`` (writes the documents,
``<kind>_result.<fmt>`` and appends rows to ``DIR/NUMBERS.md``), ``--plot``
(accepted for symmetry with the other tools; this tool draws no figures).
Exit status 1 when a check fails (schema or catalogue errors, a failed or
unrecorded step, an expected number not reproduced, an incomplete closed NCR)
or a benchmark fails. Nothing is ever written into ``sim/``.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

from . import __version__, card as _card, catalog as _catalog, coverage as _cov, drd as _drd, ncr as _ncr
from ._core import bench, i18n, numbers, units
from .cases import CaseResult, run_case, run_coverage, run_ncr_log, run_procedure, run_report
from .procedure import build

PKG = Path(__file__).resolve().parent
BENCH_DIR = PKG.parents[1] / "benchmarks"



def render_md(res: CaseResult, lang: str | None = None) -> str:
    out = [res.markdown.rstrip(), ""]
    if res.checks:
        out += [f"## {i18n.t('ait.checks', lang)}", ""]
        for c in res.checks:
            mark = i18n.t("ait.pass" if c.passed else "ait.fail", lang)
            out.append(f"- **{mark}** {c.name}: {c.detail}")
        out.append("")
    return "\n".join(out)


def _dump(obj, fmt: str) -> str:
    if fmt == "json":
        return json.dumps(obj, indent=2, default=str, ensure_ascii=False)
    return yaml.safe_dump(json.loads(json.dumps(obj, default=str)), sort_keys=False, allow_unicode=True)


def _emit(res: CaseResult, fmt: str, lang: str | None) -> None:
    print(render_md(res, lang) if fmt == "md" else _dump(res.as_dict(), fmt), end="" if fmt != "md" else "\n")


def write_out(res: CaseResult, out: Path, fmt: str, lang: str | None) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for name, text in res.documents.items():
        p = out / name
        p.write_text(text, encoding="utf-8")
        written.append(p)
    body = render_md(res, lang) if fmt == "md" else _dump(res.as_dict(), fmt)
    p = out / f"{res.kind}_result.{fmt}"
    p.write_text(body, encoding="utf-8")
    written.append(p)
    if res.rows:
        written.append(numbers.write_numbers_md(res.rows, out / "NUMBERS.md", append=True))
    return written


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="c2o-ait_kit", description="AIT procedures and test reports (C2O T16)")
    p.add_argument("--version", action="version", version=f"c2o-ait_kit {__version__}")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=("md", "json", "yaml"), default="md")
    common.add_argument("--lang", choices=i18n.LANGS, default=None)
    common.add_argument("--eosat1", default=None, help="EOSAT-1 config root (default sim/configs/eosat1)")
    common.add_argument("--out", default=None, help="write the documents, result and NUMBERS.md here")
    common.add_argument("--plot", action="store_true", help="no figures in this tool (accepted, ignored)")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("procedure", "coverage", "report", "ncr", "run"):
        sp = sub.add_parser(name, parents=[common], help=f"{name} case file")
        sp.add_argument("--input", required=True)
    sn = sub.add_parser("ncr-new", parents=[common], help="blank NCR record")
    sn.add_argument("--id", default="NCR-XXX")
    sk = sub.add_parser("card", parents=[common], help="convert one card with default options")
    sk.add_argument("--card", required=True, help="path, or path under procedures/")
    sk.add_argument("--grammar", choices=("strict", "lenient"), default="strict")
    sd = sub.add_parser("duration", parents=[common], help="functional-test duration (engineering estimate)")
    sd.add_argument("--tc", type=int, required=True)
    sd.add_argument("--verify", type=int, required=True)
    sd.add_argument("--setup", default="60 min")
    sd.add_argument("--per-tc", default="1 min")
    sd.add_argument("--per-verify", default="0.5 min")
    sr = sub.add_parser("drd", parents=[common], help="list the DRD headings")
    sr.add_argument("id", nargs="?")
    sv = sub.add_parser("validate", parents=[common], help="run the benchmark cases")
    sv.add_argument("--report", choices=("md", "json", "yaml"), default="md")
    sv.add_argument("--dir", default=str(BENCH_DIR))
    sv.add_argument("--document", action="store_true", help="print the whole VALIDATION.md")

    a = p.parse_args(argv)
    lang = a.lang

    if a.cmd in ("procedure", "coverage", "report", "ncr", "run"):
        fn = {"procedure": run_procedure, "coverage": run_coverage, "report": run_report,
              "ncr": run_ncr_log, "run": run_case}[a.cmd]
        res = fn(a.input, a.eosat1, lang)
        _emit(res, a.format, lang)
        if a.out:
            for path in write_out(res, Path(a.out), a.format, lang):
                print(i18n.t("ait.written", lang, path=path), file=sys.stderr)
        return 0 if res.passed else 1

    if a.cmd == "ncr-new":
        rec = _ncr.template(a.id)
        print(_dump({"schema": "c2o.ait_kit.ncr_log/1", "project": "", "ncrs": [rec]},
                    "json" if a.format == "json" else "yaml"), end="")
        return 0

    if a.cmd == "card":
        cat = _catalog.load(a.eosat1)
        crd = _card.load(_card.find_card(a.card, cat.procedures_dir))
        proc = build(crd, cat, grammar=a.grammar)
        out = {"card": crd.summary(), "counts": {k: v for k, v in proc.counts.items() if k != "verify"},
               "findings": [f.as_dict() for f in proc.findings]}
        print(_dump(out, "json" if a.format == "json" else "yaml"), end="")
        return 0 if not proc.errors else 1

    if a.cmd == "duration":
        sm = units.parse(a.setup, "time") / 60
        tm = units.parse(a.per_tc, "time") / 60
        vm = units.parse(a.per_verify, "time") / 60
        h = _cov.duration_h(a.tc, a.verify, sm, tm, vm)
        print(_dump({"hours": h, "n_tc": a.tc, "n_verify": a.verify, "setup_min": sm, "tc_min": tm,
                     "verify_min": vm, "label": _cov.ENGINEERING_ESTIMATE},
                    "json" if a.format == "json" else "yaml"), end="")
        return 0

    if a.cmd == "drd":
        ids = [a.id] if a.id else list(_drd.FILES)
        for i in ids:
            d = _drd.load(i)
            print(f"{d.id}: {d.drd}, {d.cite()} [{d.status}, {d.date_checked}] <{d.url}>")
            for h in d.headings:
                title = i18n.t("ait.drd." + d.id + "." + h["key"], lang)
                print(f"  {h['n']:>2}. {title}")
        return 0

    if a.cmd == "validate":
        results = bench.run(bench.load_dir(a.dir))
        if a.document:
            from .validation_doc import document
            print(document())
            return 0 if all(r.passed for r in results) else 1
        print(bench.report(results, a.report), end="")
        return 0 if all(r.passed for r in results) else 1
    return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
