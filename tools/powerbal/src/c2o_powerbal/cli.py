"""Command line: ``c2o-powerbal <command> ...``.

    c2o-powerbal array     --input case.yaml [--out DIR] [--plot] [--format md|json|yaml]
    c2o-powerbal balance   --input case.yaml
    c2o-powerbal sizing    --input case.yaml
    c2o-powerbal battery   --input case.yaml
    c2o-powerbal radiation --input case.yaml
    c2o-powerbal run       --input case.yaml          (dispatch on the schema line)
    c2o-powerbal d1chain   --p-sun "13.5 W" --p-ecl "4.5 W" --t-sun "58.8 min" --t-ecl "35.8 min" ...
    c2o-powerbal battsize  --p-ecl "22.9 W" --t-ecl "34.9 min" --dod 0.35
    c2o-powerbal crosscheck [--sim PATH] [--orbits 4]
    c2o-powerbal validate  [--report md|json|yaml]
    c2o-powerbal data                                   (check the shipped tables' SHA-256)

Common options: ``--eosat1 PATH`` (config root), ``--lang en|fr``, ``--format``,
``--out DIR`` (writes ``<kind>_result.<fmt>`` and appends ``NUMBERS.md``), ``--plot``.
Exit status 1 when a check of the case fails (a margin, a DoD, a cycle-life ratio,
a reproduced number) or a benchmark fails, so CI can own a closure claim.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

from . import __version__
from ._core import bench, i18n, numbers, units
from .cases import CaseResult, RUNNERS, run_case
from .methods import BENCH_DIR
from .methods import table as method_table

PKG = Path(__file__).resolve().parent
i18n.register(PKG / "i18n")


def _fmt_cell(v) -> str:
    return f"{v:.4g}" if isinstance(v, float) else str(v)


def render_md(res: CaseResult, lang: str | None = None) -> str:
    out = [f"# {res.title}", ""]
    for name, head, rows in res.tables:
        out += [f"## {i18n.t('powerbal.table.' + name.replace(' ', '_'), lang)}", ""]
        out.append("| " + " | ".join(head) + " |")
        out.append("|" + "---|" * len(head))
        for r in rows:
            out.append("| " + " | ".join(_fmt_cell(c).replace("|", "\\|") for c in r) + " |")
        out.append("")
    if res.methods:
        out += [f"## {i18n.t('powerbal.methods', lang)}", ""]
        for m, st in res.methods.items():
            key = "powerbal.status.benchmarked" if st == "benchmarked" else "powerbal.status.estimate"
            out.append(f"- `{m}`: {i18n.t(key, lang)}")
        out.append("")
        if any(st != "benchmarked" for st in res.methods.values()):
            out += [i18n.t("powerbal.estimate_note", lang), ""]
    if res.checks:
        out += [f"## {i18n.t('powerbal.checks', lang)}", ""]
        for c in res.checks:
            mark = i18n.t("powerbal.pass" if c.passed else "powerbal.fail", lang)
            out.append(f"- **{mark}** {c.name}: {c.detail}")
        out.append("")
    vals = res.data.get("values", {})
    if vals:
        out += [f"## {i18n.t('powerbal.values', lang)}", "", "```yaml",
                yaml.safe_dump({k: (float(x) if isinstance(x, (int, float)) else x) for k, x in vals.items()},
                               sort_keys=False).rstrip(), "```", ""]
    return "\n".join(out)


def _dump(res: CaseResult, fmt: str, lang) -> str:
    if fmt == "json":
        return json.dumps(res.as_dict(), indent=2, default=str)
    if fmt == "yaml":
        return yaml.safe_dump(json.loads(json.dumps(res.as_dict(), default=str)), sort_keys=False,
                              allow_unicode=True)
    return render_md(res, lang)


def _plot(res: CaseResult, out_dir: Path, lang) -> Path | None:
    from c2o_core import plotting
    import matplotlib.pyplot as plt
    if res.kind == "balance":
        plotting.apply_style()
        rows = res.data["year_table"]
        fig, ax = plt.subplots(figsize=(6.4, 4.0))
        ax.plot([r["day"] for r in rows], [r["gen_W"] for r in rows],
                label=i18n.t("powerbal.legend.generation", lang))
        ax.axhline(res.data["values"]["load_W"], color=plotting.COLORS["grey"], ls="--",
                   label=i18n.t("powerbal.legend.load", lang))
        ax.set_xlabel(i18n.t("powerbal.axis.day", lang))
        ax.set_ylabel(i18n.t("powerbal.axis.power", lang))
        ax.legend()
        return plotting.save(fig, "powerbal_balance", out_dir, lang, strict=False)
    if res.kind == "battery":
        plotting.apply_style()
        tr = res.data["trace"]
        fig, ax = plt.subplots(figsize=(6.4, 4.0))
        ax.plot([t / 60 for t in tr["t_s"]], [100 * s for s in tr["soc"]])
        ax.set_xlabel(i18n.t("powerbal.axis.time_min", lang))
        ax.set_ylabel(i18n.t("powerbal.axis.soc", lang))
        return plotting.save(fig, "powerbal_soc", out_dir, lang, strict=False)
    return None


def crosscheck(sim_dir: Path, eosat1_root=None, orbits: int = 4, timeout: float = 600.0) -> dict:
    """Run ``sim/tools/power_budget.py`` as an external program (GPL boundary, TOOL_MAP
    principle 8) and compare its EOL generation and closure ratio with the tool's."""
    import math
    from c2o_core.external import run_external
    from . import array as A
    from . import eosat1io
    from .geometry import OrbitCase
    cmd = [sys.executable, str(sim_dir / "tools" / "power_budget.py"), "--profile", "nominal",
           "--report", "json", "--orbits", str(orbits)]
    if eosat1_root:
        cmd += ["--config", str(eosat1_root)]
    import os
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}     # write nothing into sim/
    rr = run_external(cmd, timeout=timeout, env=env)
    if not rr.ok:
        raise RuntimeError(f"power_budget.py failed: {rr.stderr[-500:]}")
    sim = json.loads(rr.stdout)
    cfg = eosat1io.load(eosat1_root)
    ls, _ = eosat1io.loss_stack(cfg)
    geom = eosat1io.geometry(cfg)
    oc = OrbitCase.from_spec(cfg.orbit)
    out = {"program": rr.provenance(), "cases": []}
    for label, rows in sim["results"].items():
        r = rows[0]
        import re
        beta = math.radians(float(re.search(r"β=([-\d.]+)", label).group(1)))
        f = oc.eclipse_fraction(beta)
        g = A.total(A.orbit_average(geom, ls.k(), beta, f))
        out["cases"].append({"case": label, "beta_deg": math.degrees(beta), "f_ecl_tool": f,
                             "gen_sim_W": r["gen_avg_w"], "gen_tool_W": g,
                             "gen_diff_pct": 100 * (g / r["gen_avg_w"] - 1),
                             "load_sim_W": r["load_avg_w"], "ratio_sim": r["margin_ratio"],
                             "ratio_tool": g / r["load_avg_w"],
                             "ratio_diff_pct": 100 * (g / r["load_avg_w"] / r["margin_ratio"] - 1),
                             "soc_min_sim_pct": r["soc_min"]})
    # beta over the year: the simulator's SGP4 sweep against the tool's two node-rate models
    from .geometry import year_sweep
    days = [r["day"] for r in sim.get("beta_sweep", [])]
    if days:
        step = days[1] - days[0] if len(days) > 1 else 1
        for model in ("j2", "sgp4"):
            sw = year_sweep(oc, days[-1], step, node_rate=model)
            d = [abs(math.degrees(sw.beta_rad[i]) - r["beta_deg"]) for i, r in enumerate(sim["beta_sweep"])]
            fd = [abs(oc.eclipse_fraction(sw.beta_rad[i]) - r["eclipse_fraction"])
                  for i, r in enumerate(sim["beta_sweep"])]
            out[f"beta_max_diff_deg_{model}"] = max(d)
            out[f"f_ecl_max_diff_{model}"] = max(fd)
    return out


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="c2o-powerbal", description="Array sizing, energy balance, battery cycling (C2O T7)")
    p.add_argument("--version", action="version", version=f"c2o-powerbal {__version__}")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=("md", "json", "yaml"), default="md")
    common.add_argument("--lang", choices=i18n.LANGS, default=None)
    common.add_argument("--eosat1", default=None, help="EOSAT-1 config root (default sim/configs/eosat1)")
    common.add_argument("--out", default=None, help="write result.<fmt> and NUMBERS.md here")
    common.add_argument("--plot", action="store_true", help="write a figure (balance, battery)")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in (*RUNNERS, "run"):
        sp = sub.add_parser(name, parents=[common], help=f"{name} case file")
        sp.add_argument("--input", required=True)
    sd = sub.add_parser("d1chain", parents=[common], help="D1 array sizing chain")
    for a, dflt in (("--p-sun", None), ("--p-ecl", None), ("--t-sun", None), ("--t-ecl", None),
                    ("--eta-sun", "0.90"), ("--eta-ecl", "0.7866"), ("--annual", "0.025"), ("--life", "3 yr"),
                    ("--temp-coeff", "-0.0019"), ("--cell-temp", "65 degC"), ("--temp-ref", "28 degC"),
                    ("--eta-cell", "0.295"), ("--theta", "0 deg"), ("--f-pack", "0.85"), ("--f-cover", "0.97")):
        sd.add_argument(a, required=dflt is None, default=dflt)
    sb = sub.add_parser("battsize", parents=[common], help="battery energy for an eclipse")
    sb.add_argument("--p-ecl", required=True)
    sb.add_argument("--t-ecl", required=True)
    sb.add_argument("--dod", type=float, required=True)
    sb.add_argument("--eta-dis", type=float, default=1.0)
    sx = sub.add_parser("crosscheck", parents=[common], help="run sim/tools/power_budget.py and compare")
    sx.add_argument("--sim", default=None, help="sim/ directory (default: found from the repository root)")
    sx.add_argument("--orbits", type=int, default=4)
    sx.add_argument("--tol-pct", type=float, default=2.0)
    sv = sub.add_parser("validate", parents=[common], help="run the benchmark cases")
    sv.add_argument("--report", choices=("md", "json", "yaml"), default="md")
    sv.add_argument("--dir", default=str(BENCH_DIR))
    sub.add_parser("data", parents=[common], help="check the shipped data tables")

    a = p.parse_args(argv)
    lang = a.lang

    if a.cmd in (*RUNNERS, "run"):
        fn = RUNNERS.get(a.cmd, run_case)
        res = fn(a.input, a.eosat1, lang)
        print(_dump(res, a.format, lang))
        if a.out:
            out = Path(a.out)
            out.mkdir(parents=True, exist_ok=True)
            (out / f"{res.kind}_result.{a.format}").write_text(_dump(res, a.format, lang), encoding="utf-8")
            path = numbers.write_numbers_md(res.rows, out / "NUMBERS.md", append=True)
            print(i18n.t("powerbal.numbers_written", lang, path=path), file=sys.stderr)
            if a.plot:
                fig = _plot(res, out, lang)
                if fig:
                    print(i18n.t("powerbal.figure_written", lang, path=fig), file=sys.stderr)
        return 0 if res.passed else 1

    if a.cmd == "d1chain":
        from .sizing import d1_chain
        q = units.parse
        r = d1_chain(q(a.p_sun, "power"), q(a.p_ecl, "power"), q(a.t_sun, "time"), q(a.t_ecl, "time"),
                     float(a.eta_sun), float(a.eta_ecl), float(a.annual), q(a.life, "time") / (365.25 * 86400),
                     float(a.temp_coeff), q(a.cell_temp, "temperature"), q(a.temp_ref, "temperature"),
                     float(a.eta_cell), q(a.theta, "angle"), float(a.f_pack), float(a.f_cover))
        print(yaml.safe_dump(r.to_dict(), sort_keys=False), end="")
        return 0

    if a.cmd == "battsize":
        from .sizing import battery_energy
        e = battery_energy(units.parse(a.p_ecl, "power"), units.parse(a.t_ecl, "time"), a.dod, a.eta_dis)
        print(yaml.safe_dump({"energy_Wh": e / 3600, "dod": a.dod, "eta_dis": a.eta_dis}, sort_keys=False), end="")
        return 0

    if a.cmd == "crosscheck":
        from c2o_core import eosat1
        sim = Path(a.sim) if a.sim else (eosat1.find_repo_root(Path.cwd()) or eosat1.find_repo_root(PKG)) / "sim"
        out = crosscheck(sim, a.eosat1, a.orbits)
        ok = all(abs(c["gen_diff_pct"]) <= a.tol_pct and abs(c["ratio_diff_pct"]) <= a.tol_pct for c in out["cases"])
        out["tolerance_pct"], out["passed"] = a.tol_pct, ok
        print(json.dumps(out, indent=2) if a.format == "json" else yaml.safe_dump(out, sort_keys=False), end="")
        return 0 if ok else 1

    if a.cmd == "validate":
        results = bench.run(bench.load_dir(a.dir))
        text = bench.report(results, a.report)
        if a.report == "md":
            text += "\n| Method | Description | Benchmarks | Status |\n|---|---|---|---|\n"
            for m, desc, ids, st in method_table(results):
                text += f"| `{m}` | {desc} | {ids} | {st} |\n"
        print(text, end="")
        return 0 if all(r.passed for r in results) else 1

    if a.cmd == "data":
        from .datafiles import verify_all
        print(yaml.safe_dump(verify_all(), sort_keys=False), end="")
        return 0
    return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
