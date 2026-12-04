"""Command line: ``c2o-testlevels <command> ...``.

    c2o-testlevels random  --input case.yaml [--out DIR] [--plot] [--format md|json|yaml]
    c2o-testlevels sine    --input case.yaml
    c2o-testlevels shock   --input case.yaml
    c2o-testlevels thermal --input case.yaml
    c2o-testlevels run     --input case.yaml          (dispatch on the schema line)
    c2o-testlevels grms    --bp "20:0.01,50:0.015,700:0.015,800:0.03,925:0.03,2000:0.00644" [--db 3]
    c2o-testlevels miles   --fn 100 --q 10 (--asd 0.04 | --bp ...)
    c2o-testlevels crossover --accel-g 1.875 --stroke "12.7 mm"
    c2o-testlevels standards [ID]
    c2o-testlevels validate [--report md|json|yaml]

Common options: ``--eosat1 PATH`` (config root for ``{eosat1: ...}`` references),
``--lang en|fr``, ``--format``. Exit status is 1 when a check of the case fails
(a margin, a stroke, a published value not reproduced) or a benchmark fails,
so CI can own a closure claim.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

from . import __version__
from ._core import bench, i18n, numbers, units
from .cases import CaseResult, run_case, run_random, run_shock, run_sine, run_thermal
from .psd import PSD
from .response import miles_grms, sdof_grms
from .sine import crossover_frequency
from .standards import load_standard, shipped

PKG = Path(__file__).resolve().parent
BENCH_DIR = PKG.parents[1] / "benchmarks"
i18n.register(PKG / "i18n")


def _bp(text: str) -> PSD:
    pts = [tuple(float(x) for x in item.split(":")) for item in text.split(",") if item.strip()]
    return PSD.from_points(pts)


def _fmt_cell(v) -> str:
    if isinstance(v, float):
        return f"{v:.4g}"
    return str(v)


def render_md(res: CaseResult, lang: str | None = None) -> str:
    out = [f"# {res.title}", ""]
    for _name, head, rows in res.tables:
        out.append("| " + " | ".join(head) + " |")
        out.append("|" + "---|" * len(head))
        for r in rows:
            out.append("| " + " | ".join(_fmt_cell(c).replace("|", "\\|") for c in r) + " |")
        out.append("")
    if any("[TO CONFIRM]" in str(c) for _, _, rows in res.tables for r in rows for c in r):
        out += [i18n.t("testlevels.to_confirm", lang), ""]
    if res.checks:
        out += [f"## {i18n.t('testlevels.checks', lang)}", ""]
        for c in res.checks:
            mark = i18n.t("testlevels.pass" if c.passed else "testlevels.fail", lang)
            out.append(f"- **{mark}** {c.name}: {c.detail}")
        out.append("")
    out += [f"## {i18n.t('testlevels.result', lang)}", "", "```yaml",
            yaml.safe_dump(json.loads(json.dumps(res.data, default=str)), sort_keys=False,
                           allow_unicode=True).rstrip(), "```", ""]
    return "\n".join(out)


def _emit(res: CaseResult, fmt: str, lang: str | None) -> None:
    if fmt == "json":
        print(json.dumps(res.as_dict(), indent=2, default=str))
    elif fmt == "yaml":
        print(yaml.safe_dump(json.loads(json.dumps(res.as_dict(), default=str)), sort_keys=False,
                             allow_unicode=True), end="")
    else:
        print(render_md(res, lang))


def _plot(res: CaseResult, out_dir: Path, lang: str | None) -> Path | None:
    from c2o_core import plotting
    import matplotlib.pyplot as plt
    if res.kind not in ("random", "shock"):
        return None
    plotting.apply_style()
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    if res.kind == "random":
        f, p = zip(*res.data["mpe"]["breakpoints"])
        ax.loglog(f, p, "--", color=plotting.COLORS["grey"],
                  label=f"{i18n.t('testlevels.legend.mpe', lang)} ({res.data['mpe']['grms']:.2f} grms)")
        for k, v in res.data.items():
            if isinstance(v, dict) and "breakpoints" in v and k != "mpe":
                f, p = zip(*v["breakpoints"])
                ax.loglog(f, p, label=f"{k} ({v['grms']:.2f} grms)")
        ax.set_ylabel(i18n.t("testlevels.axis.asd", lang))
    else:
        for k, v in res.data.items():
            if isinstance(v, dict) and "breakpoints" in v:
                f, p = zip(*v["breakpoints"])
                ax.loglog(f, p, label=k)
        ax.set_ylabel(i18n.t("testlevels.axis.srs", lang))
    ax.set_xlabel(i18n.t("testlevels.axis.frequency", lang))
    ax.legend()
    return plotting.save(fig, f"testlevels_{res.kind}", out_dir, lang, strict=False)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="c2o-testlevels", description="Environmental test levels (C2O T5)")
    p.add_argument("--version", action="version", version=f"c2o-testlevels {__version__}")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=("md", "json", "yaml"), default="md")
    common.add_argument("--lang", choices=i18n.LANGS, default=None)
    common.add_argument("--eosat1", default=None, help="EOSAT-1 config root (default sim/configs/eosat1)")
    common.add_argument("--out", default=None, help="write result.<fmt> and NUMBERS.md here")
    common.add_argument("--plot", action="store_true", help="write a figure (random, shock)")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("random", "sine", "shock", "thermal", "run"):
        sp = sub.add_parser(name, parents=[common], help=f"{name} case file")
        sp.add_argument("--input", required=True)
    sg = sub.add_parser("grms", parents=[common], help="g_rms of a break-point ASD")
    sg.add_argument("--bp", required=True, help="f:asd pairs separated by commas")
    sg.add_argument("--db", type=float, default=0.0, help="raise by this many dB first (10^(dB/10))")
    sm = sub.add_parser("miles", parents=[common], help="Miles' equation")
    sm.add_argument("--fn", type=float, required=True)
    sm.add_argument("--q", type=float, required=True)
    sm.add_argument("--asd", type=float, default=None)
    sm.add_argument("--bp", default=None)
    sc = sub.add_parser("crossover", parents=[common], help="sine displacement/acceleration crossover")
    sc.add_argument("--accel-g", type=float, required=True)
    sc.add_argument("--stroke", required=True, help='0-peak displacement, e.g. "12.7 mm"')
    ss = sub.add_parser("standards", parents=[common], help="list or show a standard file")
    ss.add_argument("id", nargs="?")
    sv = sub.add_parser("validate", parents=[common], help="run the benchmark cases")
    sv.add_argument("--report", choices=("md", "json", "yaml"), default="md")
    sv.add_argument("--dir", default=str(BENCH_DIR))

    a = p.parse_args(argv)
    lang = a.lang

    if a.cmd in ("random", "sine", "shock", "thermal", "run"):
        fn = {"random": run_random, "sine": run_sine, "shock": run_shock, "thermal": run_thermal,
              "run": run_case}[a.cmd]
        res = fn(a.input, a.eosat1)
        _emit(res, a.format, lang)
        if a.out:
            out = Path(a.out)
            out.mkdir(parents=True, exist_ok=True)
            ext = {"md": "md", "json": "json", "yaml": "yaml"}[a.format]
            body = render_md(res, lang) if a.format == "md" else (
                json.dumps(res.as_dict(), indent=2, default=str) if a.format == "json" else
                yaml.safe_dump(json.loads(json.dumps(res.as_dict(), default=str)), sort_keys=False))
            (out / f"{res.kind}_result.{ext}").write_text(body, encoding="utf-8")
            path = numbers.write_numbers_md(res.rows, out / "NUMBERS.md", append=True)
            print(i18n.t("testlevels.numbers_written", lang, path=path), file=sys.stderr)
            if a.plot:
                fig = _plot(res, out, lang)
                if fig:
                    print(i18n.t("testlevels.figure_written", lang, path=fig), file=sys.stderr)
        return 0 if res.passed else 1

    if a.cmd == "grms":
        psd = _bp(a.bp)
        if a.db:
            psd = psd.scaled_db(a.db)
        rows = {"grms": psd.grms(), "grms_numeric": psd.grms_numeric(),
                "velocity_rms_m_s": psd.velocity_rms(), "displacement_rms_mm": psd.displacement_rms() * 1e3,
                "segments": psd.segment_table()}
        print(json.dumps(rows, indent=2) if a.format == "json" else yaml.safe_dump(rows, sort_keys=False))
        return 0

    if a.cmd == "miles":
        if a.bp:
            psd = _bp(a.bp)
            asd = psd.value_at(a.fn)
            res = {"asd_at_fn": asd, "miles_grms": miles_grms(a.fn, a.q, asd),
                   "sdof_grms": sdof_grms(psd, a.fn, a.q)}
        elif a.asd is not None:
            res = {"asd_at_fn": a.asd, "miles_grms": miles_grms(a.fn, a.q, a.asd)}
        else:
            p.error("miles needs --asd or --bp")
        res["peak_3sigma_g"] = 3 * res["miles_grms"]
        print(yaml.safe_dump(res, sort_keys=False))
        return 0

    if a.cmd == "crossover":
        d = units.parse(a.stroke, "length")
        print(yaml.safe_dump({"accel_g": a.accel_g, "displacement_0pk_mm": d * 1e3,
                              "crossover_hz": crossover_frequency(a.accel_g, d)}, sort_keys=False))
        return 0

    if a.cmd == "standards":
        if a.id:
            std = load_standard(a.id)
            print(Path(std.path).read_text(encoding="utf-8"))
        else:
            for k, path in shipped().items():
                std = load_standard(k)
                print(f"{k:14s} {std.document}  ({path.name})")
        return 0

    if a.cmd == "validate":
        results = bench.run(bench.load_dir(a.dir))
        print(bench.report(results, a.report), end="")
        return 0 if all(r.passed for r in results) else 1
    return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
