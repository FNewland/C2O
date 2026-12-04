"""Command line: ``c2o-gnc_lab <command> ...``.

    c2o-gnc_lab attitude   --input case.yaml      vector-observation solvers and covariance
    c2o-gnc_lab estimator  --input case.yaml      MEKF steady state, coast, NEES
    c2o-gnc_lab magcal     --input case.yaml      magnetometer calibration
    c2o-gnc_lab control    --input case.yaml      loop design, B-dot, momentum dump
    c2o-gnc_lab closedloop --input case.yaml      closed-loop Monte Carlo and verification
    c2o-gnc_lab od         --input case.yaml      orbit determination and manoeuvre hand-off
    c2o-gnc_lab export     --input case.yaml      simulator aocs.yaml overlay (+ SIL)
    c2o-gnc_lab run        --input case.yaml      dispatch on the schema line
    c2o-gnc_lab gains      --inertia 0.180,0.150,0.060 --wn 0.04 --zeta 0.7 [--delay "0.75 s"]
    c2o-gnc_lab riccati    --arw "0.001 deg/rt(s)" --meas "16.43 arcsec" --bias "2.8e-5 deg/s" --tau "1800 s"
    c2o-gnc_lab validate   [--report md|json|yaml] [--write VALIDATION.md]

Common options: ``--eosat1 PATH``, ``--lang en|fr``, ``--format md|json|yaml``,
``--out DIR`` (writes <kind>_result.<fmt>, NUMBERS.md rows and the files a case produces),
``--plot``. Exit status 1 when a check fails or a benchmark fails.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import yaml

from . import __version__
from ._core import bench, i18n, numbers
from .caseio import ARCSEC, DEG, q
from .cases import (CaseResult, run_attitude, run_case, run_closed_loop, run_control, run_estimator,
                    run_export, run_magcal, run_od)

PKG = Path(__file__).resolve().parent
BENCH_DIR = PKG.parents[1] / "benchmarks"


def _fmt(v) -> str:
    return f"{v:.4g}" if isinstance(v, float) else str(v)


def _jsonable(obj):
    import numpy as np
    if isinstance(obj, dict):
        return {str(k): _jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_jsonable(v) for v in obj]
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, (np.floating, np.integer)):
        return obj.item()
    if isinstance(obj, Path):
        return str(obj)
    return obj


def render_md(res: CaseResult, lang: str | None = None) -> str:
    out = [f"# {res.title}", ""]
    if res.status:
        out.append(i18n.t("gnc_lab.method_status", lang) + ": " + ", ".join(
            f"{k} = {i18n.t('gnc_lab.status.' + ('benchmarked' if v == 'benchmarked' else 'estimate'), lang)}"
            for k, v in res.status.items()))
        out.append("")
    for name, head, rows in res.tables:
        out += [f"## {name}", "", "| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
        for r in rows:
            out.append("| " + " | ".join(_fmt(c).replace("|", "\\|") for c in r) + " |")
        out.append("")
    if res.checks:
        out += [f"## {i18n.t('gnc_lab.checks', lang)}", ""]
        for c in res.checks:
            mark = i18n.t("gnc_lab.pass" if c.passed else "gnc_lab.fail", lang)
            out.append(f"- **{mark}** {c.name}: {c.detail}")
        out.append("")
    out += [f"## {i18n.t('gnc_lab.result', lang)}", "", "```yaml",
            yaml.safe_dump(_jsonable(res.data), sort_keys=False, allow_unicode=True).rstrip(), "```", ""]
    return "\n".join(out)


def _body(res: CaseResult, fmt: str, lang) -> str:
    if fmt == "json":
        return json.dumps(_jsonable(res.as_dict()), indent=2)
    if fmt == "yaml":
        return yaml.safe_dump(_jsonable(res.as_dict()), sort_keys=False, allow_unicode=True)
    return render_md(res, lang)


def _plot(res: CaseResult, out: Path, lang) -> Path | None:
    if "bdot" not in res.series:
        return None
    from c2o_core import plotting
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plotting.apply_style()
    t, w = res.series["bdot"]
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    ax.plot(t / 60.0, w, color=plotting.COLORS["accent"])
    ax.set_xlabel(i18n.t("gnc_lab.axis.time_min", lang))
    ax.set_ylabel(i18n.t("gnc_lab.axis.rate_dps", lang))
    return plotting.save(fig, "gnc_lab_bdot", out, lang, strict=False)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="c2o-gnc_lab", description="AOCS/GNC design and test lab (C2O T24)")
    p.add_argument("--version", action="version", version=f"c2o-gnc_lab {__version__}")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=("md", "json", "yaml"), default="md")
    common.add_argument("--lang", choices=i18n.LANGS, default=None)
    common.add_argument("--eosat1", default=None, help="EOSAT-1 config root (default sim/configs/eosat1)")
    common.add_argument("--out", default=None, help="write the result, NUMBERS.md and case files here")
    common.add_argument("--plot", action="store_true")
    sub = p.add_subparsers(dest="cmd", required=True)
    runners = {"attitude": run_attitude, "estimator": run_estimator, "magcal": run_magcal,
               "control": run_control, "closedloop": run_closed_loop, "od": run_od, "export": run_export,
               "run": run_case}
    for name in runners:
        sp = sub.add_parser(name, parents=[common], help=f"{name} case file")
        sp.add_argument("--input", required=True)
    sg = sub.add_parser("gains", parents=[common], help="PD gains and loop numbers")
    sg.add_argument("--inertia", required=True, help="Ixx,Iyy,Izz in kg m2")
    sg.add_argument("--wn", type=float, required=True, help="omega_n, rad/s")
    sg.add_argument("--zeta", type=float, required=True)
    sg.add_argument("--delay", default="0 s")
    sr = sub.add_parser("riccati", parents=[common], help="single-axis steady-state attitude filter")
    sr.add_argument("--arw", required=True)
    sr.add_argument("--meas", required=True)
    sr.add_argument("--dt", default="1 s")
    sr.add_argument("--bias", default=None, help="steady-state bias sigma (with --tau)")
    sr.add_argument("--tau", default=None)
    sr.add_argument("--rrw", default=None, help="rate random walk (instead of --bias/--tau)")
    sv = sub.add_parser("validate", parents=[common], help="run the benchmark cases")
    sv.add_argument("--report", choices=("md", "json", "yaml"), default="md")
    sv.add_argument("--dir", default=str(BENCH_DIR))
    sv.add_argument("--write", default=None, help="write the whole VALIDATION.md here")

    a = p.parse_args(argv)
    lang = a.lang

    if a.cmd in runners:
        fn = runners[a.cmd]
        kw = {"out_dir": a.out} if fn in (run_od, run_export, run_case) else {}
        res = fn(a.input, a.eosat1, lang, **kw)
        print(_body(res, a.format, lang))
        if a.out:
            out = Path(a.out)
            out.mkdir(parents=True, exist_ok=True)
            (out / f"{res.kind}_result.{a.format}").write_text(_body(res, a.format, lang), encoding="utf-8")
            if res.rows:
                path = numbers.write_numbers_md(res.rows, out / "NUMBERS.md", append=True)
                print(i18n.t("gnc_lab.numbers_written", lang, path=path), file=sys.stderr)
            if a.plot:
                fig = _plot(res, out, lang)
                if fig:
                    print(i18n.t("gnc_lab.figure_written", lang, path=fig), file=sys.stderr)
        return 0 if res.passed else 1

    if a.cmd == "gains":
        from .control import loop_design
        I = [float(x) for x in a.inertia.split(",")]
        d = q(a.delay, "time", "delay")
        rows = [ax.to_dict() for ax in loop_design(I, a.wn, a.zeta, d)]
        print(json.dumps(rows, indent=2) if a.format == "json" else yaml.safe_dump(rows, sort_keys=False))
        return 0

    if a.cmd == "riccati":
        from .mekf import steady_state_axis
        arw = q(a.arw, "x", "arw")
        meas = q(a.meas, "angle", "meas")
        dt = q(a.dt, "time", "dt")
        if a.rrw:
            s = steady_state_axis(arw, meas, dt, sigma_u=q(a.rrw, "x", "rrw"), exact_q=True)
        else:
            s = steady_state_axis(arw, meas, dt, sigma_b=q(a.bias, "angular_rate", "bias"),
                                  tau=q(a.tau, "time", "tau"))
        out = {"prior_arcsec": s.prior_angle / ARCSEC, "post_arcsec": s.post_angle / ARCSEC,
               "bias_post_deg_h": s.post_bias / DEG * 3600, "gain": s.gain_angle}
        print(yaml.safe_dump(out, sort_keys=False))
        return 0

    if a.cmd == "validate":
        from . import validation
        results = bench.run(bench.load_dir(a.dir))
        if a.write:
            Path(a.write).write_text(validation.document(results), encoding="utf-8")
        print(bench.report(results, a.report), end="")
        return 0 if all(r.passed for r in results) else 1
    return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
