"""Command line: ``c2o-fsw_kit <command> ...``.

    c2o-fsw_kit sched     --input case.yaml [--out DIR] [--plot] [--format md|json|yaml]
    c2o-fsw_kit inversion --input case.yaml
    c2o-fsw_kit dictdiff  --input case.yaml
    c2o-fsw_kit pus       --input case.yaml
    c2o-fsw_kit run       --input case.yaml               (dispatch on the schema line)
    c2o-fsw_kit rta       --tasks "RG-A:500ms:70ms,RG-1:1s:120ms,RG-S:10s:300ms" [--order rm|dm]
    c2o-fsw_kit bound     --n 3
    c2o-fsw_kit coverage                                   (EOSAT-1 against ECSS-E-ST-70-41C)
    c2o-fsw_kit standard  [SERVICE]                        (message types of the standard)
    c2o-fsw_kit export-fprime --out eosat1_dictionary.json [--deployment EOSAT1]
    c2o-fsw_kit validate  [--report md|json|yaml] [--document]

Common options: ``--eosat1 PATH`` (config root, default sim/configs/eosat1),
``--lang en|fr``, ``--format``, ``--out DIR``, ``--plot``. Exit status is 1 when
a check of the case fails (a deadline missed, a published number not reproduced,
dictionaries that disagree where the case expects agreement) or a benchmark
fails, so CI can own a closure claim.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

from . import __version__
from ._core import bench, i18n, numbers, units
from . import dictionary as dct
from . import pus as pusmod
from . import sched
from .cases import CaseResult, run_case, run_dictdiff, run_inversion, run_pus, run_sched

PKG = Path(__file__).resolve().parent
BENCH_DIR = PKG.parents[1] / "benchmarks"
i18n.register(PKG / "i18n")

CELL_WORDS = {"yes": "fsw.yes", "NO": "fsw.no"}


def _fmt_cell(v, lang) -> str:
    if isinstance(v, float):
        return f"{v:.6g}"
    if isinstance(v, str) and v in CELL_WORDS:
        return i18n.t(CELL_WORDS[v], lang)
    return str(v)


def _head(h: str, lang) -> str:
    try:
        return i18n.t(f"fsw.col.{h}", lang)
    except KeyError:
        return h


def render_md(res: CaseResult, lang: str | None = None) -> str:
    out = [f"# {res.title}", ""]
    for name, head, rows in res.tables:
        out.append("| " + " | ".join(_head(h, lang) for h in head) + " |")
        out.append("|" + "---|" * len(head))
        for r in rows:
            out.append("| " + " | ".join(_fmt_cell(c, lang).replace("|", "\\|") for c in r) + " |")
        out.append("")
        if name == "services":
            out += [i18n.t("fsw.legend_mission", lang), ""]
    if res.labels:
        out += [f"## {i18n.t('fsw.labels', lang)}", ""] + [f"- {x}" for x in res.labels] + [""]
    if res.data.get("findings_text"):
        out += [f"## {i18n.t('fsw.findings', lang)}", ""] + [f"- {x}" for x in res.data["findings_text"]] + [""]
    if res.checks:
        out += [f"## {i18n.t('fsw.checks', lang)}", ""]
        for c in res.checks:
            mark = i18n.t("fsw.pass" if c.passed else "fsw.fail", lang)
            out.append(f"- **{mark}** {c.text(lang)}: {c.detail}")
        out.append("")
    data = {k: v for k, v in res.data.items() if k not in ("findings_text",)}
    out += [f"## {i18n.t('fsw.result', lang)}", "", "```yaml",
            yaml.safe_dump(json.loads(json.dumps(data, default=str)), sort_keys=False,
                           allow_unicode=True, width=120).rstrip(), "```", ""]
    return "\n".join(out)


def _body(res: CaseResult, fmt: str, lang) -> str:
    if fmt == "json":
        return json.dumps(res.as_dict(), indent=2, default=str)
    if fmt == "yaml":
        return yaml.safe_dump(json.loads(json.dumps(res.as_dict(), default=str)), sort_keys=False,
                              allow_unicode=True)
    return render_md(res, lang)


def plot(res: CaseResult, case_path: str, out_dir: Path, lang, eosat1_root=None) -> list[Path]:
    """Gantt charts: the schedule of a ``sched`` case from a synchronous release (first
    two longest periods, at most 2 s shown), or the three protocols of an ``inversion``
    case."""
    from c2o_core import plotting
    import matplotlib.pyplot as plt
    from .cases import _load, jobs_from_case, tasks_from_case, SCHED_KEYS, INV_KEYS
    from . import inversion as inv
    plotting.apply_style()
    colours = list(plotting.SERIES)
    files = []
    if res.kind == "sched":
        case, _ = _load(case_path, "c2o.fsw_kit.sched/1", SCHED_KEYS, eosat1_root)
        ts = sched.order_tasks(tasks_from_case(case), case.get("order", "rm"))
        horizon = min(sched.hyperperiod(ts), 2 * max(t.period for t in ts[:-1] or ts))
        sim = sched.simulate(ts, case.get("order", "rm"), horizon=horizon)
        fig, ax = plt.subplots(figsize=(7.0, 0.6 + 0.45 * len(ts)))
        names = [t.name for t in ts]
        for a, b, n in sim.segments:
            i = names.index(n)
            ax.broken_barh([(a * 1e3, (b - a) * 1e3)], (len(ts) - 1 - i - 0.35, 0.7), color=colours[i % len(colours)])
        ax.set_yticks(range(len(ts)))
        ax.set_yticklabels(list(reversed(names)))
        ax.set_xlabel(i18n.t("fsw.axis.time_ms", lang))
        ax.set_title(i18n.t("fsw.title.schedule", lang))
        files.append(plotting.save(fig, "fsw_kit_schedule", out_dir, lang, strict=False))
    elif res.kind == "inversion":
        case, _ = _load(case_path, "c2o.fsw_kit.inversion/1", INV_KEYS, eosat1_root)
        jobs = jobs_from_case(case)
        protos = case.get("protocols", list(inv.PROTOCOLS))
        fig, axes = plt.subplots(len(protos), 1, figsize=(7.0, 1.0 + 1.1 * len(protos)), sharex=True)
        axes = [axes] if len(protos) == 1 else list(axes)
        names = [j.name for j in jobs]
        for ax, p in zip(axes, protos):
            r = inv.simulate_jobs(jobs, p)
            for a, b, n, m in r.segments:
                i = names.index(n)
                ax.broken_barh([(a * 1e3, (b - a) * 1e3)], (len(jobs) - 1 - i - 0.35, 0.7),
                               color=colours[i % len(colours)], alpha=0.5 if m else 1.0, edgecolor="black",
                               linewidth=0.3)
            ax.set_yticks(range(len(jobs)))
            ax.set_yticklabels(list(reversed(names)))
            ax.set_title(i18n.t("fsw.title.inversion", lang, p=i18n.t(f"fsw.proto.{p}", lang)), fontsize=9)
        axes[-1].set_xlabel(i18n.t("fsw.axis.time_ms", lang) + "; " + i18n.t("fsw.axis.cs_shaded", lang))
        fig.subplots_adjust(hspace=0.6)
        files.append(plotting.save(fig, "fsw_kit_inversion", out_dir, lang, strict=False))
    return [f for f in files if f]


def _parse_tasks(text: str) -> list[sched.Task]:
    out = []
    for item in text.split(","):
        if not item.strip():
            continue
        parts = item.strip().split(":")
        if len(parts) < 3:
            raise SystemExit(f"task {item!r}: name:period:wcet[:deadline]")
        name, T, C = parts[0], units.parse(parts[1], "time"), units.parse(parts[2], "time")
        D = units.parse(parts[3], "time") if len(parts) > 3 else None
        out.append(sched.Task(name, T, C, D))
    return out


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="c2o-fsw_kit", description="Flight-software analysis helpers (C2O T18)")
    p.add_argument("--version", action="version", version=f"c2o-fsw_kit {__version__}")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=("md", "json", "yaml"), default="md")
    common.add_argument("--lang", choices=i18n.LANGS, default=None)
    common.add_argument("--eosat1", default=None, help="EOSAT-1 config root (default sim/configs/eosat1)")
    common.add_argument("--out", default=None, help="write <kind>_result.<fmt> and NUMBERS.md here")
    common.add_argument("--plot", action="store_true", help="write a figure (sched, inversion)")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("sched", "inversion", "dictdiff", "pus", "run"):
        sp = sub.add_parser(name, parents=[common], help=f"{name} case file")
        sp.add_argument("--input", required=True)
    sr = sub.add_parser("rta", parents=[common], help="quick response-time analysis")
    sr.add_argument("--tasks", required=True, help='"name:period:wcet[:deadline],..." with units')
    sr.add_argument("--order", choices=("rm", "dm"), default="rm")
    sb = sub.add_parser("bound", parents=[common], help="Liu-Layland bound n(2^(1/n) - 1)")
    sb.add_argument("--n", type=int, required=True)
    sub.add_parser("coverage", parents=[common], help="PUS-C coverage of the EOSAT-1 catalogue")
    ss = sub.add_parser("standard", parents=[common], help="message types of ECSS-E-ST-70-41C")
    ss.add_argument("service", nargs="?", type=int)
    se = sub.add_parser("export-fprime", parents=[common], help="EOSAT-1 dictionary as F Prime JSON")
    se.add_argument("--deployment", default="EOSAT1")
    sv = sub.add_parser("validate", parents=[common], help="run the benchmark cases")
    sv.add_argument("--report", choices=("md", "json", "yaml"), default="md")
    sv.add_argument("--document", action="store_true", help="print the whole VALIDATION.md")
    sv.add_argument("--dir", default=str(BENCH_DIR))

    a = p.parse_args(argv)
    lang = a.lang

    if a.cmd in ("sched", "inversion", "dictdiff", "pus", "run"):
        fn = {"sched": run_sched, "inversion": run_inversion, "dictdiff": run_dictdiff, "pus": run_pus,
              "run": run_case}[a.cmd]
        res = fn(a.input, a.eosat1)
        body = _body(res, a.format, lang)
        print(body)
        if a.out:
            out = Path(a.out)
            out.mkdir(parents=True, exist_ok=True)
            (out / f"{res.kind}_result.{a.format}").write_text(body, encoding="utf-8")
            path = numbers.write_numbers_md(res.rows, out / "NUMBERS.md", append=True)
            print(i18n.t("fsw.numbers_written", lang, path=path), file=sys.stderr)
            if a.plot:
                for f in plot(res, a.input, out, lang, a.eosat1):
                    print(i18n.t("fsw.figure_written", lang, path=f), file=sys.stderr)
        return 0 if res.passed else 1

    if a.cmd == "rta":
        ts = _parse_tasks(a.tasks)
        ut = sched.utilisation_tests(ts)
        rs = sched.rta(ts, a.order)
        sim = sched.simulate(ts, a.order, keep_segments=False)
        rows = {"utilisation": ut.as_dict(),
                "response_ms": {r.name: (None if r.response is None else r.response * 1e3) for r in rs},
                "simulated_ms": {k: v * 1e3 for k, v in sim.worst_response.items()},
                "schedulable": all(r.schedulable for r in rs)}
        print(json.dumps(rows, indent=2) if a.format == "json" else yaml.safe_dump(rows, sort_keys=False))
        return 0 if rows["schedulable"] else 1

    if a.cmd == "bound":
        print(yaml.safe_dump({"n": a.n, "bound": sched.ll_bound(a.n)}, sort_keys=False), end="")
        return 0

    if a.cmd == "coverage":
        cov = pusmod.coverage(a.eosat1)
        d = cov.as_dict()
        print(json.dumps(d, indent=2, default=str) if a.format == "json" else
              yaml.safe_dump(json.loads(json.dumps(d, default=str)), sort_keys=False, allow_unicode=True))
        return 0

    if a.cmd == "standard":
        std = pusmod.load_standard()
        print(f"{std.document} <{std.url}> [{std.status}, {std.date_checked}]")
        for s in sorted(std.names):
            if a.service is not None and s != a.service:
                continue
            print(f"ST[{s:02d}] {std.names[s]}: subservices {', '.join(std.subservices[s])}")
            for kind in ("TC", "TM"):
                for m in std.of(kind, s):
                    print(f"  {kind}[{s},{m.subtype}] {m.title} ({m.subservice}; clause {m.clause})")
        return 0

    if a.cmd == "export-fprime":
        d = dct.load_eosat1(a.eosat1)
        out = Path(a.out or "eosat1_fprime_dictionary.json")
        if out.is_dir():
            out = out / "eosat1_fprime_dictionary.json"
        dct.write_fprime(d, out, a.deployment)
        print(i18n.t("fsw.exported", lang, path=out))
        return 0

    if a.cmd == "validate":
        results = bench.run(bench.load_dir(a.dir))
        if a.document:
            from .validation_doc import document
            print(document(results), end="")
        else:
            print(bench.report(results, a.report), end="")
        return 0 if all(r.passed for r in results) else 1
    return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
