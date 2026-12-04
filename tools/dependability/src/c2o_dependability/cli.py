"""Command line: ``c2o-dependability <command> ...``.

    c2o-dependability rbd        --input case.yaml [--out DIR] [--plot] [--format md|json|yaml]
    c2o-dependability fta        --input case.yaml
    c2o-dependability fmeca      --input case.yaml
    c2o-dependability partscount --input case.yaml
    c2o-dependability derate     --input case.yaml
    c2o-dependability run        --input case.yaml          (dispatch on the schema line)
    c2o-dependability kofn       --r 0.98 --k 3 --n 4
    c2o-dependability standby    --fit 1500 --time "3 yr" [--n 2] [--dormant 0.1] [--coverage 1]
    c2o-dependability successrun --R 0.98 --C 0.90
    c2o-dependability tables     [ID]                       (derating tables and the FMECA scheme)
    c2o-dependability validate   [--report md|json|yaml] [--write PATH]
    c2o-dependability data                                  (check the shipped tables' SHA-256)

Common options: ``--eosat1 PATH`` (config root for ``{eosat1: ...}`` references and the
FMECA traceability check), ``--lang en|fr``, ``--format``, ``--out DIR`` (writes
``<kind>_result.<fmt>`` and appends rows to ``DIR/NUMBERS.md``), ``--plot``.
Exit status is 1 when a check of the case fails (a requirement, a stress ratio, a junction
temperature, a missing detection reference, a value not reproduced) or a benchmark fails, so
CI can own a closure claim.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import yaml

from . import __version__
from . import life as L
from ._core import bench, i18n, numbers, units
from .cases import CaseResult, RUNNERS, run_case
from .methods import BENCH_DIR, status_text

PKG = Path(__file__).resolve().parent


def _cell(v) -> str:
    if isinstance(v, float):
        return f"{v:.4g}"
    return str(v)


def render_md(res: CaseResult, lang: str | None = None) -> str:
    out = [f"# {res.title}", ""]
    for _name, head, rows in res.tables:
        if not rows:
            continue
        out.append("| " + " | ".join(head) + " |")
        out.append("|" + "---|" * len(head))
        for r in rows:
            out.append("| " + " | ".join(_cell(c).replace("|", "\\|") for c in r) + " |")
        out.append("")
    est = [m for m in res.methods if status_text(m) != "benchmarked"]
    out += [f"## {i18n.t('dep.methods', lang)}", ""]
    for m in dict.fromkeys(res.methods):
        st = status_text(m)
        out.append(f"- `{m}`: {i18n.t('dep.status.' + st.replace(' ', '_'), lang)}")
    out.append("")
    if est:
        out += [i18n.t("dep.engineering_estimate", lang, methods=", ".join(sorted(set(est)))), ""]
    if any("[TO CONFIRM]" in str(c) for _, _, rows in res.tables for r in rows for c in r):
        out += [i18n.t("dep.to_confirm", lang), ""]
    if res.notes:
        out += [f"## {i18n.t('dep.notes', lang)}", ""] + [f"- {n}" for n in res.notes] + [""]
    if res.checks:
        out += [f"## {i18n.t('dep.checks', lang)}", ""]
        for c in res.checks:
            mark = i18n.t("dep.pass" if c.passed else "dep.fail", lang)
            out.append(f"- **{mark}** {c.name}: {c.detail}")
        out.append("")
    data = {k: v for k, v in res.data.items() if k not in ("curve",)}
    out += [f"## {i18n.t('dep.result', lang)}", "", "```yaml",
            yaml.safe_dump(json.loads(json.dumps(data, default=_json_default)), sort_keys=False,
                           allow_unicode=True, width=110).rstrip(), "```", ""]
    return "\n".join(out)


def _json_default(o):
    if isinstance(o, float) and not math.isfinite(o):
        return str(o)
    if isinstance(o, (set, frozenset, tuple)):
        return list(o)
    return str(o)


def _dump(res: CaseResult, fmt: str, lang) -> str:
    if fmt == "json":
        return json.dumps(res.as_dict(), indent=2, default=_json_default)
    if fmt == "yaml":
        return yaml.safe_dump(json.loads(json.dumps(res.as_dict(), default=_json_default)),
                              sort_keys=False, allow_unicode=True)
    return render_md(res, lang)


def _plot(res: CaseResult, out_dir: Path, lang) -> Path | None:
    from c2o_core import plotting
    import matplotlib.pyplot as plt
    plotting.apply_style()
    if res.kind == "rbd":
        cv = res.data.get("curve")
        if not cv:
            return None
        fig, ax = plt.subplots(figsize=(6.4, 4.0))
        yrs = [t / 8766.0 for t in cv["t_h"]]
        ax.plot(yrs, cv["R"], label=i18n.t("dep.legend.redundant", lang))
        if cv.get("R_single_string"):
            ax.plot(yrs, cv["R_single_string"], "--", label=i18n.t("dep.legend.single_string", lang))
        ax.set_xlabel(i18n.t("dep.axis.time_years", lang))
        ax.set_ylabel(i18n.t("dep.axis.reliability", lang))
        ax.set_ylim(0, 1.02)
        ax.legend()
        return plotting.save(fig, "dependability_rbd", out_dir, lang, strict=False)
    if res.kind == "fmeca":
        import numpy as np
        grid = np.zeros((4, 4), int)
        for row in res.tables[0][2]:
            sev, pn = int(str(row[3]).split()[0]), int(row[5])
            grid[4 - sev, pn - 1] += 1
        fig, ax = plt.subplots(figsize=(5.0, 4.2))
        ax.imshow(np.outer(np.arange(1, 5), np.arange(1, 5)), cmap="Greys", alpha=0.35, origin="lower")
        for i in range(4):
            for j in range(4):
                if grid[i, j]:
                    ax.text(j, i, str(grid[i, j]), ha="center", va="center")
        ax.set_xticks(range(4), ["1", "2", "3", "4"])
        ax.set_yticks(range(4), ["4", "3", "2", "1"])
        ax.set_xlabel(i18n.t("dep.axis.pn", lang))
        ax.set_ylabel(i18n.t("dep.axis.severity", lang))
        return plotting.save(fig, "dependability_fmeca_matrix", out_dir, lang, strict=False)
    return None


def validation_md(results) -> str:
    """Section 1 and 2 of VALIDATION.md: the benchmark table and the method table."""
    from .methods import table as method_table
    text = bench.report(results, "md")
    text += "\n| Method | Description | Benchmarks | Status |\n|---|---|---|---|\n"
    for m, desc, ids, st in method_table(results):
        text += f"| `{m}` | {desc} | {ids} | {st} |\n"
    return text


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="c2o-dependability",
                                description="Dependability analyses: FMECA, RBD and FTA, parts count, derating (C2O T13)")
    p.add_argument("--version", action="version", version=f"c2o-dependability {__version__}")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=("md", "json", "yaml"), default="md")
    common.add_argument("--lang", choices=i18n.LANGS, default=None)
    common.add_argument("--eosat1", default=None, help="EOSAT-1 config root (default sim/configs/eosat1)")
    common.add_argument("--out", default=None, help="write <kind>_result.<fmt> and NUMBERS.md here")
    common.add_argument("--plot", action="store_true", help="write a figure (rbd curve, FMECA matrix)")
    common.add_argument("--seed", type=int, default=None, help="override the Monte Carlo seeds of an rbd case")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in (*RUNNERS, "run"):
        sp = sub.add_parser(name, parents=[common], help=f"{name} case file")
        sp.add_argument("--input", required=True)
    sk = sub.add_parser("kofn", parents=[common], help="k of n identical units")
    sk.add_argument("--r", type=float, required=True)
    sk.add_argument("--k", type=int, required=True)
    sk.add_argument("--n", type=int, required=True)
    sb = sub.add_parser("standby", parents=[common], help="cold standby group")
    sb.add_argument("--fit", type=float, required=True)
    sb.add_argument("--time", required=True, help='mission time, e.g. "3 yr"')
    sb.add_argument("--n", type=int, default=2)
    sb.add_argument("--dormant", type=float, default=0.0)
    sb.add_argument("--coverage", type=float, default=1.0)
    ss = sub.add_parser("successrun", parents=[common], help="zero-failure demonstration size")
    ss.add_argument("--R", type=float, required=True)
    ss.add_argument("--C", type=float, required=True)
    st = sub.add_parser("tables", parents=[common], help="list or show a derating table or the FMECA scheme")
    st.add_argument("id", nargs="?")
    sv = sub.add_parser("validate", parents=[common], help="run the benchmark cases")
    sv.add_argument("--report", choices=("md", "json", "yaml"), default="md")
    sv.add_argument("--dir", default=str(BENCH_DIR))
    sv.add_argument("--write", default=None, help="regenerate VALIDATION.md at this path")
    sub.add_parser("data", parents=[common], help="check the shipped data tables")

    a = p.parse_args(argv)
    lang = a.lang

    if a.cmd in (*RUNNERS, "run"):
        if a.cmd in ("rbd", "run"):
            res = RUNNERS.get(a.cmd, run_case)(a.input, a.eosat1, lang, a.seed)
        else:
            res = RUNNERS[a.cmd](a.input, a.eosat1, lang)
        print(_dump(res, a.format, lang))
        if a.out:
            out = Path(a.out)
            out.mkdir(parents=True, exist_ok=True)
            (out / f"{res.kind}_result.{a.format}").write_text(_dump(res, a.format, lang), encoding="utf-8")
            path = numbers.write_numbers_md(res.rows, out / "NUMBERS.md", append=True)
            print(i18n.t("dep.numbers_written", lang, path=path), file=sys.stderr)
            if a.plot:
                fig = _plot(res, out, lang)
                if fig:
                    print(i18n.t("dep.figure_written", lang, path=fig), file=sys.stderr)
        return 0 if res.passed else 1

    if a.cmd == "kofn":
        r = L.r_k_of_n(a.r, a.k, a.n)
        print(yaml.safe_dump({"r_unit": a.r, "k": a.k, "n": a.n, "R": r, "series_R": a.r ** a.n,
                              "parallel_R": 1 - (1 - a.r) ** a.n}, sort_keys=False), end="")
        return 0

    if a.cmd == "standby":
        t = units.parse(a.time, "time")
        lam = L.fit_to_lambda(a.fit)
        r = L.r_standby_markov(lam, t, a.n, a.dormant, a.coverage)
        out = {"fit": a.fit, "t_h": t / L.HOUR, "n": a.n, "dormant_ratio": a.dormant, "coverage": a.coverage,
               "R": r, "R_single": math.exp(-lam * t), "R_hot_1_of_n": 1 - (1 - math.exp(-lam * t)) ** a.n}
        if a.n == 2:
            out["R_closed_form"] = L.r_cold_pair(lam, t, a.dormant, a.coverage)
        print(yaml.safe_dump(out, sort_keys=False), end="")
        return 0

    if a.cmd == "successrun":
        n = L.success_run_n(a.R, a.C)
        print(yaml.safe_dump({"R": a.R, "C": a.C, "n_exact": n, "n": math.ceil(n - 1e-9)}, sort_keys=False), end="")
        return 0

    if a.cmd == "tables":
        from . import derate, fmeca
        if a.id:
            if a.id in derate.SHIPPED:
                print(Path(derate.load_table(a.id).path).read_text(encoding="utf-8"))
            elif a.id == "ecss-q-st-30-02c":
                print((PKG / "data" / "ecss_q_st_30_02c.yaml").read_text(encoding="utf-8"))
            else:
                p.error(f"unknown table {a.id!r}")
        else:
            for k in derate.SHIPPED:
                t = derate.load_table(k)
                print(f"{k:22s} {t.document}  ({', '.join(sorted(t.families))})")
            print(f"{'ecss-q-st-30-02c':22s} {fmeca.scheme()['document']}  (FMECA scheme)")
        return 0

    if a.cmd == "validate":
        results = bench.run(bench.load_dir(a.dir))
        text = validation_md(results) if a.report == "md" else bench.report(results, a.report)
        print(text, end="")
        if a.write:
            from .validation import write_validation
            write_validation(Path(a.write), results)
        return 0 if all(r.passed for r in results) else 1

    if a.cmd == "data":
        from .datafiles import verify_all
        print(yaml.safe_dump(verify_all(), sort_keys=False), end="")
        return 0
    return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
