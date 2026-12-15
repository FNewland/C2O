"""Command line: ``c2o-compliance <command> ...``.

    c2o-compliance lifetime  --input case.yaml [--out DIR] [--plot] [--format md|json|yaml]
    c2o-compliance casualty  --input case.yaml
    c2o-compliance collision --input case.yaml
    c2o-compliance report    --input case.yaml       (the evidence table)
    c2o-compliance run       --input case.yaml       (dispatch on the schema line)
    c2o-compliance decay     --altitude "513 km" [--perigee "390 km"] --b "77.9 kg/m^2"
                             [--model cira72 --scale 0.35 | --model nrlmsis_table --f107 140]
    c2o-compliance dv        --altitude "513 km" --perigee "390 km"
    c2o-compliance rules     [ised|esa|iadc|fcc|PATH]
    c2o-compliance methods
    c2o-compliance validate  [--report md|json|yaml] [--write VALIDATION.md]

Common options: ``--eosat1 PATH`` (config root for ``{eosat1: ...}`` references),
``--lang en|fr``, ``--format``, ``--out DIR`` (writes ``<kind>_result.<fmt>`` and appends rows
to ``DIR/NUMBERS.md``), ``--plot``. Exit status is 1 when a check fails: a rule verdict FAIL, a
published number not reproduced, a benchmark missed.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

from . import __version__
from ._core import bench, i18n, numbers, result, units
from . import disposal as dsp
from . import lifetime as lt
from . import rules as rl
from .cases import run_case, run_casualty, run_collision, run_lifetime, run_report
from .methods import METHODS
from .text import language, legal_notice_all, legal_notice_block

PKG = Path(__file__).resolve().parent
BENCH_DIR = PKG.parents[1] / "benchmarks"
CASE_COMMANDS = {"lifetime": run_lifetime, "casualty": run_casualty, "collision": run_collision,
                 "report": run_report, "run": run_case}


def render(res: result.CaseResult, fmt: str, lang: str | None) -> str:
    with language(lang):
        if fmt == "md":
            text = result.render_md(res, lang, table_prefix="compliance.table.",
                                    header_prefix="compliance.col.")
            head, sep, rest = text.partition("\n\n")
            return head + sep + "\n".join(legal_notice_block(lang)) + "\n" + rest
        d = json.loads(json.dumps(res.as_dict(lang or "en"), default=result.jsonable))
        out = {}
        for k, v in d.items():                  # the notice sits beside "passed", before the checks
            out[k] = v
            if k == "passed":
                out["notice"] = legal_notice_all()
        if fmt == "json":
            return json.dumps(out, indent=2, ensure_ascii=False)
        return yaml.safe_dump(out, sort_keys=False, allow_unicode=True)


def _plot(res: result.CaseResult, out_dir: Path, lang: str | None) -> Path | None:
    if res.kind not in ("lifetime", "collision"):
        return None
    from c2o_core import plotting
    import matplotlib.pyplot as plt
    plotting.apply_style()
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    if res.kind == "lifetime":
        labels, vals = [], []
        for orbit, cases in res.data["lifetime_yr"].items():
            for name, v in cases.items():
                labels.append(f"{orbit}\n{name}")
                vals.append(v)
        for orbit, p in (res.data.get("probabilistic") or {}).items():
            labels.append(f"{orbit}\np50")
            vals.append(p["p50_yr"])
        ax.bar(range(len(vals)), vals, color=plotting.COLORS.get("blue", None))
        ax.axhline(5.0, color=plotting.COLORS.get("vermillion", "red"), ls="--",
                   label=i18n.t("compliance.legend.five_years", lang))
        ax.set_xticks(range(len(vals)), labels, fontsize=7)
        ax.set_ylabel(i18n.t("compliance.axis.lifetime", lang))
        ax.legend()
    else:
        names = list(res.data["phases"])
        vals = [res.data["phases"][n]["probability"] for n in names]
        ax.bar(range(len(vals)), vals)
        ax.set_yscale("log")
        ax.set_xticks(range(len(vals)), names, fontsize=7, rotation=20)
        ax.set_ylabel(i18n.t("compliance.axis.probability", lang))
    return plotting.save(fig, f"compliance_{res.kind}", out_dir, lang, strict=False)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="c2o-compliance",
                                description="Debris-mitigation compliance evidence (C2O T20)")
    p.add_argument("--version", action="version", version=f"c2o-compliance {__version__}")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=("md", "json", "yaml"), default="md")
    common.add_argument("--lang", choices=i18n.LANGS, default=None)
    common.add_argument("--eosat1", default=None, help="EOSAT-1 config root (default sim/configs/eosat1)")
    common.add_argument("--out", default=None, help="write <kind>_result.<fmt> and NUMBERS.md here")
    common.add_argument("--plot", action="store_true", help="write a figure (lifetime, collision)")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in CASE_COMMANDS:
        sp = sub.add_parser(name, parents=[common], help=f"{name} case file")
        sp.add_argument("--input", required=True)
    sd = sub.add_parser("decay", parents=[common], help="lifetime of one orbit")
    sd.add_argument("--altitude", required=True, help='circular altitude or apogee, e.g. "513 km"')
    sd.add_argument("--perigee", default=None)
    sd.add_argument("--b", required=True, help='ballistic coefficient m/(C_D A), e.g. "77.9 kg/m^2"')
    sd.add_argument("--model", default="cira72", choices=("cira72", "cira72_f107", "nrlmsis_table"))
    sd.add_argument("--scale", type=float, default=1.0)
    sd.add_argument("--f107", type=float, default=None)
    sd.add_argument("--reentry", default="120 km")
    sv_ = sub.add_parser("dv", parents=[common], help="perigee-lowering delta-v")
    sv_.add_argument("--altitude", required=True)
    sv_.add_argument("--perigee", required=True)
    sr = sub.add_parser("rules", parents=[common], help="list or show a rule set")
    sr.add_argument("id", nargs="?")
    sub.add_parser("methods", parents=[common], help="validation status of each method")
    sv = sub.add_parser("validate", parents=[common], help="run the benchmark cases")
    sv.add_argument("--report", choices=("md", "json", "yaml"), default="md")
    sv.add_argument("--dir", default=str(BENCH_DIR))
    sv.add_argument("--write", default=None, help="write the full VALIDATION.md to this path")

    a = p.parse_args(argv)
    lang = a.lang

    if a.cmd in CASE_COMMANDS:
        res = CASE_COMMANDS[a.cmd](a.input, a.eosat1)
        body = render(res, a.format, lang)
        print(body, end="" if body.endswith("\n") else "\n")
        if a.out:
            out = Path(a.out)
            out.mkdir(parents=True, exist_ok=True)
            (out / f"{res.kind}_result.{a.format}").write_text(body, encoding="utf-8")
            path = numbers.write_numbers_md(res.rows, out / "NUMBERS.md", append=True)
            print(i18n.t("compliance.numbers_written", lang, path=path), file=sys.stderr)
            if a.plot:
                fig = _plot(res, out, lang)
                if fig:
                    print(i18n.t("compliance.figure_written", lang, path=fig), file=sys.stderr)
        return res.exit_code

    if a.cmd == "decay":
        ha = units.parse(a.altitude, "length")
        hp = units.parse(a.perigee, "length") if a.perigee else ha
        B = units.parse(a.b, "areal_density")
        dens = lt.density_fn(a.model, scale=a.scale if a.model == "cira72" else None, f107=a.f107)
        t = lt.lifetime(ha, hp, B, dens, units.parse(a.reentry, "length"))
        out = {"apogee_km": ha / 1e3, "perigee_km": hp / 1e3, "B_kg_m2": B, "model": a.model,
               "lifetime_yr": round(t, 4)}
        print(json.dumps(out, indent=2) if a.format == "json" else yaml.safe_dump(out, sort_keys=False), end="")
        return 0

    if a.cmd == "dv":
        h = units.parse(a.altitude, "length")
        hp = units.parse(a.perigee, "length")
        out = {"dv_m_s": round(dsp.perigee_lowering_dv(h, hp), 4),
               "linearised_m_s": round(dsp.perigee_lowering_dv_linear(h, hp), 4)}
        print(json.dumps(out, indent=2) if a.format == "json" else yaml.safe_dump(out, sort_keys=False), end="")
        return 0

    if a.cmd == "rules":
        if a.id:
            rs = rl.load_rules(a.id)
            print(f"# {rs.document}\n\n{rs.url}\n")
            for r in rs.rules:
                cond = f" ({i18n.t('compliance.applies_if', lang)} {r.applies_if['measure']} " \
                       f"{r.applies_if['comparator']} {rl.display(r.applies_if['measure'], r.applies_if['limit'])})" \
                    if r.applies_if else ""
                if r.kind == "information":
                    line = f"- {r.id} [{r.clause}, {r.status}] {i18n.t('compliance.verdict.info', lang)}: {r.text(lang)}"
                else:
                    line = (f"- {r.id} [{r.clause}, {r.status}] {r.measure} {r.limit_text()} "
                            f"({r.statistic}){cond}: {r.text(lang)}")
                if r.status != "V":
                    line += " [TO CONFIRM]"
                print(line)
                if r.source or r.confidence:
                    print(f"  {i18n.t('compliance.rules.source', lang)}: {r.source or '-'}; "
                          f"{i18n.t('compliance.rules.confidence', lang)}: {r.confidence or '-'}")
                if r.note:
                    print(f"  {r.note_text(lang)}")
            print("\n" + "\n".join(legal_notice_block(lang)), end="")
        else:
            for k, path in rl.shipped().items():
                print(f"{k:6s} {rl.load_rules(k).document.split(',')[0]}  ({path.name})")
        return 0

    if a.cmd == "methods":
        for m, ids in METHODS.items():
            print(f"- {m}: {i18n.t('compliance.status.' + m, lang)} [{', '.join(ids) or '-'}]")
        return 0

    if a.cmd == "validate":
        if a.write:
            from .validation import document
            text, ok = document()
            Path(a.write).write_text(text, encoding="utf-8")
            return 0 if ok else 1
        results = bench.run(bench.load_dir(a.dir))
        print(bench.report(results, a.report, kind_header=i18n.t("compliance.kind", lang)), end="")
        return 0 if all(r.passed for r in results) else 1
    return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
