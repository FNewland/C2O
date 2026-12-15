"""Command line: ``c2o-thermnet <command> ...``.

    c2o-thermnet orbit      --input case.yaml [--out DIR] [--plot] [--format md|json|yaml]
    c2o-thermnet viewfactor --input case.yaml
    c2o-thermnet run        --input case.yaml          (dispatch on the schema line)
    c2o-thermnet network    [--input network.yaml]     (summary, time constants, eigenvalues)
    c2o-thermnet export     [--input network.yaml]     (ESATAN-style listing)
    c2o-thermnet vf parallel|perpendicular|discs A B C (lengths with units)
    c2o-thermnet environments
    c2o-thermnet validate   [--report md|json|yaml] [--write PATH]

Common options: ``--eosat1 PATH`` (config root), ``--lang en|fr``, ``--format``,
``--out DIR`` (result file, NUMBERS.md rows, attachments), ``--plot``.
Exit status 1 when a check of the case fails (a margin, an installed heater
power, an expected value not reproduced, no periodic convergence) or a
benchmark fails, so CI can own a closure claim.
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import replace
from datetime import date
from pathlib import Path

import yaml

from . import __version__
from ._core import bench, i18n, numbers, units
from .cases import CaseResult, Msg, run_case, run_orbit, run_viewfactor, text, load_network_file
from .environment import presets
from .export import esatan_text
from .methods import BENCH_DIR, METHODS
from .methods import status as method_status
from .network import from_eosat1
from . import viewfactor as vf

PKG = Path(__file__).resolve().parent


def status_text(s: str, lang: str | None) -> str:
    if s == "engineering estimate":
        return i18n.t("thermnet.status.estimate", lang)
    if s.startswith("validated (") and s.endswith(")"):
        return i18n.t("thermnet.status.validated", lang, ids=s[len("validated ("):-1])
    return s


def _cell(v, lang) -> str:
    if isinstance(v, float):
        return f"{v:.4g}"
    return text(v, lang)


def render_md(res: CaseResult, lang: str | None = None) -> str:
    out = [f"# {res.title}", ""]
    for name, head, rows in res.tables:
        key = f"thermnet.table.{name}"
        try:
            out += [f"## {i18n.t(key, lang)}", ""]
        except KeyError:
            pass
        out.append("| " + " | ".join(text(h, lang) for h in head) + " |")
        out.append("|" + "---|" * len(head))
        for r in rows:
            cells = [status_text(c, lang) if isinstance(c, str) else _cell(c, lang) for c in r]
            out.append("| " + " | ".join(c.replace("|", "\\|") for c in cells) + " |")
        out.append("")
    meth = res.data.get("methods") or {}
    if meth:
        out += [f"## {i18n.t('thermnet.methods', lang)}", ""]
        out += [f"- {m}: {status_text(s, lang)}" for m, s in meth.items()]
        if any(s == "engineering estimate" for s in meth.values()):
            out += ["", i18n.t("thermnet.estimate_note", lang)]
        out.append("")
    if getattr(res, "findings", None):
        out += [f"## {i18n.t('thermnet.findings', lang)}", ""]
        out += [f"- {text(f['text'], lang)}" for f in res.findings] + [""]
    if res.checks:
        out += [f"## {i18n.t('thermnet.checks', lang)}", ""]
        for c in res.checks:
            mark = i18n.t("thermnet.pass" if c.passed else "thermnet.fail", lang)
            out.append(f"- **{mark}** {text(c.name, lang)}: {text(c.detail, lang)}")
        out.append("")
    data = {k: v for k, v in res.data.items() if k not in ("methods",)}
    out += [f"## {i18n.t('thermnet.result', lang)}", "", "```yaml",
            yaml.safe_dump(json.loads(json.dumps(data, default=str)), sort_keys=False,
                           allow_unicode=True).rstrip(), "```", ""]
    return "\n".join(out)


def _dump(res: CaseResult, fmt: str, lang: str | None) -> str:
    if fmt == "json":
        return json.dumps(res.as_dict(), indent=2, default=str)
    if fmt == "yaml":
        return yaml.safe_dump(json.loads(json.dumps(res.as_dict(), default=str)), sort_keys=False, allow_unicode=True)
    return render_md(res, lang)


def localised_rows(res: CaseResult, lang: str | None) -> list[numbers.NumberRow]:
    return [replace(r, label=text(r.label, lang), check=text(r.check, lang)) for r in res.rows]


def _plot(res: CaseResult, out_dir: Path, lang: str | None) -> Path | None:
    """Node temperatures over the last orbit (orbit cases with a periodic solution)."""
    if res.kind != "orbit" or "trace" not in res.data.get("_plot", {}):
        return None
    from c2o_core import plotting
    import matplotlib.pyplot as plt
    tr = res.data["_plot"]["trace"]
    plotting.apply_style()
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    t = [x / 60 for x in tr["t_s"]]
    for nm, T in tr["nodes"].items():
        ax.plot(t, T, label=nm)
    lit = tr["lit"]
    for k, v in enumerate(lit):
        if not v:
            ax.axvspan(t[k] - (t[1] - t[0]), t[k], color=plotting.COLORS["grey"], alpha=0.08, lw=0)
    ax.set_xlabel(i18n.t("thermnet.axis.time", lang))
    ax.set_ylabel(i18n.t("thermnet.axis.temperature", lang))
    ax.legend(fontsize=7, ncol=2)
    return plotting.save(fig, "thermnet_orbit", out_dir, lang, strict=False)


# ---------------------------------------------------------------------- validation report
ROUTES = [
    ("Steady state (Newton)", "single radiating node against T = (Q/(sigma eps A))^1/4; held neighbours give exactly P/G",
     "exact (1e-9 K)", "test_solver.py::test_steady_closed_forms"),
    ("Implicit, explicit and BDF transients", "two-node closed form, radiative cooling closed form; three integrators against each other",
     "0.01-0.1 K (step-size error)", "test_solver.py::test_transients_against_closed_forms"),
    ("Slab node breakdown", "k-node network against the Carslaw & Jaeger series; error falls as 1/k^2 (fitted order -2.0)",
     "books/S2 L1-L4 reproduced", "test_solver.py::test_slab_convergence_matches_book"),
    ("Periodic solution", "energy closure over the last orbit; Radau (solve_ivp) against implicit Euler on the EOSAT-1 network",
     "closure < 1e-6 J; 0.19 K (books/S2 R4)", "test_eosat1_book.py::test_we63_energy_closure_and_radau"),
    ("Orbit heat loads", "closed-form orbit averages: zenith sun alpha S A cos(beta)/pi, -Y sun alpha S A |sin beta|(1-f), nadir IR eps A q (R/(R+h))^2",
     "1e-6 relative (zenith, IR); 1e-3 (eclipse edges)", "test_environment.py::test_closed_form_orbit_averages"),
    ("Earth view factor", "closed form against quadrature over the Earth disc, and the orientation average",
     "3e-4", "test_viewfactor.py::test_plate_to_sphere_quadrature"),
    ("Configuration factors", "reciprocity, the closed cube summing to 1, Gebhart rows summing to 1 and eps A B symmetric",
     "1e-12", "test_viewfactor.py::test_reciprocity_and_enclosure"),
    ("Heater authority", "analytic P/G against a network steady state with the neighbours held",
     "exact", "test_heaters.py::test_authority_and_required_power"),
    ("EOSAT-1 network", "books/S2 ch06_network.py (independent implicit solver): all 16 nodes, mean/min/max, nominal and hot",
     "< 1e-9 K", "test_eosat1_book.py::test_we63_reproduces_book_json"),
    ("EOSAT-1 single node", "books/S2 00_baseline_check.py H3/H4 face fluxes, T_eq and the explicit transient",
     "1e-9 W; 0.01 K", "test_eosat1_book.py::test_baseline_h3_h4"),
    ("Simulator engine", "recorded engine run (docs/plan_2026-11/obc_thermal/network_summary.json, sim/ run as a separate "
     "program): the residuals books/S2 R6/R7 explains are reproduced node by node; solver against solver on identical "
     "inputs is books/S2 R5 (0.26 K), which the tool inherits by matching the book's solver to 1e-9 K",
     "body nodes < 1 K; R5 < 0.5 K", "test_eosat1_book.py::test_against_recorded_engine_run"),
    ("SpaceCDF Phase A limiting case", "single isothermal node against spacecdf-common physics/thermal.py at the same inputs (hot radiator holds T_max; cold heater)",
     "1e-6 K; 1e-9 relative", "test_thermnet_cases_cli.py::test_spacecdf_phase_a_limiting_case"),
]

NOT_USED = [
    ("SATMO six-node CubeSat model, arXiv 2512.07896 (Chipps, Forgette, Cahoy)",
     "full text read 2026-12-04: the Earth validation case inputs are given (1U, 0.25 kg, alpha = eps = 1, 400 km, beta 45 deg, "
     "1414 / 0.40 / 218, 0.12 W/K) but only SATMO minus Thermal Desktop differences are printed, no absolute temperatures; "
     "nothing to compare with. Not used."),
    ("Meijering 2024, TU Delft MSc (FUNcube-1 flight data)", "not fetched in this pass; listed for the correlation increment."),
    ("ECSS-E-HB-31-01 Part 1A view factors", "page reachable from S2 SOURCES; its worked values not read in this pass. "
     "The Howell catalogue cases are used instead."),
]


def validation_report(fmt: str = "md", lang: str | None = None) -> tuple[str, bool]:
    results = bench.run(bench.load_dir(BENCH_DIR))
    ok = all(r.passed for r in results)
    if fmt != "md":
        return bench.report(results, fmt), ok
    import platform
    import numpy
    import scipy
    lines = [f"# {i18n.t('thermnet.validate.title', lang)}", "",
             f"Generated by `c2o-thermnet validate --report md` (c2o_thermnet {__version__}) on "
             f"{date.today().isoformat()} with Python {platform.python_version()}, numpy {numpy.__version__}, "
             f"scipy {scipy.__version__}. Do not edit by hand: rerun the command.", "",
             "Status column: **V** = source page read on the date given (or by books/S2 on 2026-12-01, as its "
             "SOURCES.md records); **closed form** = analytic result, no external source needed; "
             "**consistency** = agreement with a number books/S2 prints (its analysis scripts compute it "
             "independently).", "",
             f"## 1. {i18n.t('thermnet.validate.benchmarks', lang)}", "", bench.report(results, "md").rstrip(), "",
             f"## 2. {i18n.t('thermnet.validate.methods', lang)}", "",
             "| Method | Benchmarks | Status |", "|---|---|---|"]
    for m, ids in METHODS.items():
        lines.append(f"| {m} | {', '.join(ids) or '-'} | {status_text(method_status(m), lang)} |")
    lines += ["", f"## 3. {i18n.t('thermnet.validate.routes', lang)}", "",
              "| # | Quantity | Check | Agreement | Test |", "|---|---|---|---|---|"]
    esc = lambda x: x.replace("|", "\\|")   # noqa: E731
    lines += [f"| {i} | {esc(a)} | {esc(b)} | {esc(c)} | `{d}` |" for i, (a, b, c, d) in enumerate(ROUTES, 1)]
    lines += ["", f"## 4. {i18n.t('thermnet.validate.not_reproduced', lang)}", ""]
    lines += [f"* **{a}**: {b}" for a, b in NOT_USED]
    lines.append("")
    return "\n".join(lines), ok


# ---------------------------------------------------------------------- main
def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="c2o-thermnet", description="Thermal network solver (C2O T6)")
    p.add_argument("--version", action="version", version=f"c2o-thermnet {__version__}")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=("md", "json", "yaml"), default="md")
    common.add_argument("--lang", choices=i18n.LANGS, default=None)
    common.add_argument("--eosat1", default=None, help="EOSAT-1 config root (default sim/configs/eosat1)")
    common.add_argument("--out", default=None, help="write the result, NUMBERS.md rows and attachments here")
    common.add_argument("--plot", action="store_true", help="write a figure (orbit cases)")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("orbit", "viewfactor", "run"):
        sp = sub.add_parser(name, parents=[common], help=f"{name} case file")
        sp.add_argument("--input", required=True)
    for name in ("network", "export"):
        sp = sub.add_parser(name, parents=[common], help=f"{name} of a network file (default: EOSAT-1)")
        sp.add_argument("--input", default=None)
        sp.add_argument("--t-ref", default="15 degC")
    sf = sub.add_parser("vf", parents=[common], help="closed-form configuration factor")
    sf.add_argument("kind", choices=("parallel", "perpendicular", "discs"))
    sf.add_argument("dims", nargs=3, help='three lengths with units, e.g. "1 m" "1 m" "1 m"')
    sub.add_parser("environments", parents=[common], help="environment presets and their sources")
    sv = sub.add_parser("validate", parents=[common], help="run the benchmark cases")
    sv.add_argument("--report", choices=("md", "json", "yaml"), default="md")
    sv.add_argument("--write", default=None, help="also write the report to this file (VALIDATION.md)")

    a = p.parse_args(argv)
    lang = a.lang

    if a.cmd in ("orbit", "viewfactor", "run"):
        fn = {"orbit": run_orbit, "viewfactor": run_viewfactor, "run": run_case}[a.cmd]
        res = fn(a.input, a.eosat1)
        plot_data = res.data.pop("_plot", None)
        body = _dump(res, a.format, lang)
        print(body)
        if a.out:
            out = Path(a.out)
            out.mkdir(parents=True, exist_ok=True)
            (out / f"{res.kind}_result.{a.format}").write_text(body, encoding="utf-8")
            path = numbers.write_numbers_md(localised_rows(res, lang), out / "NUMBERS.md", append=True)
            print(i18n.t("thermnet.numbers_written", lang, path=path), file=sys.stderr)
            for name, txt in res.attachments.items():
                (out / name).write_text(txt, encoding="utf-8")
                print(i18n.t("thermnet.file_written", lang, path=out / name), file=sys.stderr)
            if a.plot and plot_data:
                res.data["_plot"] = plot_data
                fig = _plot(res, out, lang)
                if fig:
                    print(i18n.t("thermnet.figure_written", lang, path=fig), file=sys.stderr)
        return 0 if res.passed else 1

    if a.cmd in ("network", "export"):
        if a.input:
            net = load_network_file(a.input)
        else:
            from c2o_core import eosat1
            net = from_eosat1(eosat1.load(a.eosat1) if a.eosat1 else None, heaters=("battery", "obc"))
        if a.cmd == "export":
            print(esatan_text(net), end="")
            return 0
        T_ref = units.parse(a.t_ref, "temperature")
        d = {"source": net.source, **net.summary(), "time_constants_s": net.time_constants(T_ref),
             "eigen": {k: v for k, v in net.eigen(T_ref).items() if k != "rates_per_s"}}
        print(json.dumps(d, indent=2) if a.format == "json" else yaml.safe_dump(d, sort_keys=False))
        return 0

    if a.cmd == "vf":
        x, y, z = (units.parse(s, "length") for s in a.dims)
        F = {"parallel": vf.parallel_rectangles, "perpendicular": vf.perpendicular_rectangles,
             "discs": vf.coaxial_discs}[a.kind](x, y, z)
        print(yaml.safe_dump({"kind": a.kind, "dims_m": [x, y, z], "F": F,
                              "method": status_text(method_status("viewfactor.closed_form"), lang)}, sort_keys=False,
                             allow_unicode=True))
        return 0

    if a.cmd == "environments":
        for k, e in presets().items():
            print(f"{k:11s} S {e.S:7.1f} W/m2  albedo {e.albedo:5.3f}  OLR {e.olr:5.1f} W/m2  {e.source}")
        return 0

    if a.cmd == "validate":
        rep, ok = validation_report(a.report, lang)
        print(rep, end="")
        if a.write:
            Path(a.write).write_text(rep, encoding="utf-8")
        return 0 if ok else 1
    return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
