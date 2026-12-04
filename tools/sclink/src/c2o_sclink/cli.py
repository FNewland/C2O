"""Command line: ``c2o-sclink <command> ...``.

    c2o-sclink budget  --input case.yaml [--out DIR] [--plot] [--format md|json|yaml]
    c2o-sclink antenna --input case.yaml
    c2o-sclink volume  --input case.yaml
    c2o-sclink stats   --input case.yaml
    c2o-sclink run     --input case.yaml          (dispatch on the schema line)
    c2o-sclink range   --altitude "513 km" --elevation "5 deg" [--frequency "2200 MHz"] [--earth-radius "6371 km"]
    c2o-sclink ber     --ebn0-db 9.6 | --target 1e-5
    c2o-sclink pointing --offset "1 deg" --hpbw "10 deg"
    c2o-sclink polloss --ar1-db 3 --ar2-db 1 [--opposite] [--tilt "90 deg"]
    c2o-sclink vswr    --vswr 1.5
    c2o-sclink crosscheck [--sim DIR] [--tol-db 0.05]
    c2o-sclink methods
    c2o-sclink data
    c2o-sclink validate [--report md|json|yaml]

Common options: ``--eosat1 PATH`` (config root), ``--lang en|fr``, ``--format``,
``--out DIR``, ``--plot``. Exit status 1 when a check fails (a margin below the
policy, a published value not reproduced) or a benchmark fails.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

import yaml

from . import __version__
from . import antenna as A
from . import budget as B
from . import modcod as M
from ._core import bench, i18n, numbers, units
from .cases import RUNNERS, CaseResult, run_case
from .methods import BENCH_DIR, METHODS, status as method_status, table as method_table

PKG = Path(__file__).resolve().parent


def _fmt_cell(v) -> str:
    return f"{v:.4g}" if isinstance(v, float) else str(v)


def render_md(res: CaseResult, lang: str | None = None) -> str:
    t = lambda k, **kw: i18n.t(k, lang, **kw)
    out = [f"# {res.title}", ""]
    est = res.estimates
    if est:
        out += [f"> {t('sclink.estimate_note', methods=', '.join(est))}", ""]
    for _name, head, rows in res.tables:
        out.append("| " + " | ".join(head) + " |")
        out.append("|" + "---|" * len(head))
        for r in rows:
            out.append("| " + " | ".join(_fmt_cell(c).replace("|", "\\|") for c in r) + " |")
        out.append("")
    out += [f"## {t('sclink.methods')}", ""]
    for m in res.methods:
        st = method_status(m)
        out.append(f"- `{m}`: {t('sclink.status.' + ('benchmarked' if st == 'benchmarked' else 'estimate'))}")
    out.append("")
    if res.checks:
        out += [f"## {t('sclink.checks')}", ""]
        for c in res.checks:
            mark = t("sclink.pass" if c.passed else "sclink.fail")
            out.append(f"- **{mark}** {c.name}: {c.detail}")
        out.append("")
    out += [f"## {t('sclink.result')}", "", "```yaml",
            yaml.safe_dump(res.as_dict()["result"], sort_keys=False, allow_unicode=True).rstrip(), "```", ""]
    return "\n".join(out)


def _dump(res: CaseResult, fmt: str, lang) -> str:
    if fmt == "json":
        return json.dumps(res.as_dict(), indent=2, default=str)
    if fmt == "yaml":
        return yaml.safe_dump(json.loads(json.dumps(res.as_dict(), default=str)), sort_keys=False, allow_unicode=True)
    return render_md(res, lang)


def _plot(res: CaseResult, out_dir: Path, lang) -> Path | None:
    from c2o_core import plotting
    import matplotlib.pyplot as plt
    plotting.apply_style()
    t = lambda k, **kw: i18n.t(k, lang, **kw)
    if res.kind == "budget":
        fig, ax = plt.subplots(figsize=(6.4, 4.0))
        m = res.data["margins"]
        els = sorted(m)
        for s in next(iter(m.values())):
            for tier in next(iter(next(iter(m.values())).values())):
                ax.plot(els, [m[e][s][tier]["margin_db"] for e in els], marker="o", label=f"{s} {tier}")
        ax.set_xlabel(t("sclink.axis.elevation"))
        ax.set_ylabel(t("sclink.axis.margin"))
        ax.legend(fontsize=7, ncol=2)
        return plotting.save(fig, "sclink_budget", out_dir, lang, strict=False)
    if res.kind == "antenna":
        import numpy as np
        fig, ax = plt.subplots(figsize=(6.4, 4.0))
        th = np.linspace(0, math.pi, 721)
        for name, v in res.data.items():
            if not isinstance(v, dict) or "kind" not in v:
                continue
            kind = v["kind"]
            if kind == "dipole":
                g = A.dipole(th, v["length_over_lambda"])
            elif kind == "cosq":
                g = A.cosq(th, v["q"], v.get("floor_dbi"))
            elif kind == "short_dipole":
                g = A.short_dipole(th)
            else:
                continue
            with np.errstate(divide="ignore"):
                ax.plot(np.degrees(th), np.maximum(10 * np.log10(g), -30), label=name)
        ax.set_xlabel(t("sclink.axis.theta"))
        ax.set_ylabel(t("sclink.axis.gain"))
        ax.legend()
        return plotting.save(fig, "sclink_patterns", out_dir, lang, strict=False)
    return None


def crosscheck(sim_dir: Path, tol_db: float = 0.05, eosat1_root=None) -> dict:
    """Run ``sim/tools/link_budget_ladder.py`` as a separate program (GPL boundary) and compare
    every printed margin with this tool at the same Earth radius (6378.137 km)."""
    from c2o_core.external import run_external
    from . import eosat1io as E
    script = sim_dir / "tools" / "link_budget_ladder.py"
    import os
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")     # leave no __pycache__ in sim/
    rr = run_external([sys.executable, str(script)], version_args=None, timeout=300, env=env)
    if not rr.ok:
        raise RuntimeError(f"link_budget_ladder.py failed: {rr.stderr[-500:]}")
    cfg = E.load(eosat1_root)
    tiers = {x.name: x for x in E.tiers(cfg)}
    gts = E.station_gt(cfg)
    m = re.search(r"EARTH_RADIUS_KM\s*=\s*([\d.]+)", script.read_text(encoding="utf-8"))
    r_earth = float(m.group(1)) * 1e3 if m else 6378137.0
    rows, worst = [], 0.0
    for blk in rr.stdout.split("Link margin (dB) at ")[1:]:
        el = float(blk.split(" deg")[0])
        head = re.search(r"station\s+G/T\s+(.*)", blk).group(1).split()
        for line in blk.splitlines()[2:]:
            mm = re.match(r"^\s+(\S+(?: \S+)?)\s+(-?[\d.]+)((?:\s+-?[\d.]+)+)\s*$", line)
            if not mm:
                break
            st, vals = mm.group(1), [float(x) for x in mm.group(3).split()]
            link = E.downlink(cfg, gts[st]).with_(r_earth_m=r_earth)
            for tn, v in zip(head, vals):
                mine = float(B.margin_db(link, math.radians(el), tiers[tn]))
                worst = max(worst, abs(mine - v))
                rows.append({"elevation_deg": el, "station": st, "tier": tn, "sim_db": v, "sclink_db": mine,
                             "diff_db": mine - v})
    return {"program": rr.provenance(), "earth_radius_km": r_earth / 1e3, "rows": rows,
            "max_abs_diff_db": worst, "tolerance_db": tol_db, "passed": bool(rows) and worst <= tol_db}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="c2o-sclink", description="Spacecraft-side link budget and antennas (C2O T14)")
    p.add_argument("--version", action="version", version=f"c2o-sclink {__version__}")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=("md", "json", "yaml"), default="md")
    common.add_argument("--lang", choices=i18n.LANGS, default=None)
    common.add_argument("--eosat1", default=None, help="EOSAT-1 config root (default sim/configs/eosat1)")
    common.add_argument("--out", default=None, help="write <kind>_result.<fmt> and NUMBERS.md here")
    common.add_argument("--plot", action="store_true", help="write a figure (budget, antenna)")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in (*RUNNERS, "run"):
        sp = sub.add_parser(name, parents=[common], help=f"{name} case file")
        sp.add_argument("--input", required=True)
    sr = sub.add_parser("range", parents=[common], help="slant range, nadir angle and free-space loss")
    sr.add_argument("--altitude", required=True)
    sr.add_argument("--elevation", required=True)
    sr.add_argument("--earth-radius", default="6371 km")
    sr.add_argument("--frequency", default=None)
    sb = sub.add_parser("ber", parents=[common], help="uncoded BPSK/QPSK bit error rate")
    g = sb.add_mutually_exclusive_group(required=True)
    g.add_argument("--ebn0-db", type=float)
    g.add_argument("--target", type=float)
    sp_ = sub.add_parser("pointing", parents=[common], help="pointing loss 12 (theta/theta_3dB)^2")
    sp_.add_argument("--offset", required=True)
    sp_.add_argument("--hpbw", required=True)
    sl = sub.add_parser("polloss", parents=[common], help="polarisation mismatch from axial ratios")
    sl.add_argument("--ar1-db", type=float, required=True, help="axial ratio dB (inf for linear)")
    sl.add_argument("--ar2-db", type=float, required=True)
    sl.add_argument("--opposite", action="store_true", help="opposite senses")
    sl.add_argument("--tilt", default="0 deg")
    sv_ = sub.add_parser("vswr", parents=[common], help="mismatch and return loss")
    sv_.add_argument("--vswr", type=float, required=True)
    sx = sub.add_parser("crosscheck", parents=[common], help="run sim/tools/link_budget_ladder.py and compare")
    sx.add_argument("--sim", default=None)
    sx.add_argument("--tol-db", type=float, default=0.05)
    sub.add_parser("methods", parents=[common], help="method status (benchmarked or engineering estimate)")
    sub.add_parser("data", parents=[common], help="check the shipped data tables")
    sv = sub.add_parser("validate", parents=[common], help="run the benchmark cases")
    sv.add_argument("--report", choices=("md", "json", "yaml"), default="md")
    sv.add_argument("--dir", default=str(BENCH_DIR))

    a = p.parse_args(argv)
    lang = a.lang
    dump = (lambda d: json.dumps(d, indent=2, default=str)) if a.format == "json" else \
        (lambda d: yaml.safe_dump(d, sort_keys=False, allow_unicode=True))

    if a.cmd in (*RUNNERS, "run"):
        fn = RUNNERS.get(a.cmd, run_case)
        res = fn(a.input, a.eosat1, lang)
        text = _dump(res, a.format, lang)
        print(text)
        if a.out:
            out = Path(a.out)
            out.mkdir(parents=True, exist_ok=True)
            (out / f"{res.kind}_result.{a.format}").write_text(text, encoding="utf-8")
            path = numbers.write_numbers_md(res.rows, out / "NUMBERS.md", append=True)
            print(i18n.t("sclink.numbers_written", lang, path=path), file=sys.stderr)
            if a.plot:
                fig = _plot(res, out, lang)
                if fig:
                    print(i18n.t("sclink.figure_written", lang, path=fig), file=sys.stderr)
        return 0 if res.passed else 1

    if a.cmd == "range":
        alt = units.parse(a.altitude, "length")
        el = units.parse(a.elevation, "angle")
        re_ = units.parse(a.earth_radius, "length")
        d = float(B.slant_range(el, alt, re_))
        r = {"slant_range_km": d / 1e3, "nadir_angle_deg": math.degrees(float(B.nadir_angle(el, alt, re_))),
             "earth_central_angle_deg": math.degrees(float(B.earth_central_angle(el, alt, re_)))}
        if a.frequency:
            f = units.parse(a.frequency, "frequency")
            r["fspl_db"] = float(B.fspl_db(d, f))
            r["fspl_p525_eq4_db"] = float(B.fspl_db_p525(d, f))
        print(dump(r), end="")
        return 0
    if a.cmd == "ber":
        r = ({"ebn0_db": a.ebn0_db, "ber": M.ber_bpsk(a.ebn0_db)} if a.ebn0_db is not None
             else {"target_ber": a.target, "required_ebn0_db": M.required_ebn0_db(a.target)})
        print(dump(r), end="")
        return 0
    if a.cmd == "pointing":
        off, bw = units.parse(a.offset, "angle"), units.parse(a.hpbw, "angle")
        print(dump({"pointing_loss_db": float(A.pointing_loss_db(off, bw))}), end="")
        return 0
    if a.cmd == "polloss":
        tilt = units.parse(a.tilt, "angle")
        r = {"loss_db": A.polarisation_loss_db(a.ar1_db, a.ar2_db, not a.opposite, tilt),
             "loss_jones_db": A.polarisation_loss_jones(a.ar1_db, a.ar2_db, not a.opposite, tilt)}
        print(dump(r), end="")
        return 0
    if a.cmd == "vswr":
        print(dump({"mismatch_loss_db": A.mismatch_loss_db(a.vswr), "return_loss_db": A.return_loss_db(a.vswr)}),
              end="")
        return 0
    if a.cmd == "crosscheck":
        from c2o_core import eosat1
        sim = Path(a.sim) if a.sim else (eosat1.find_repo_root(Path.cwd()) or eosat1.find_repo_root(PKG)) / "sim"
        r = crosscheck(sim, a.tol_db, a.eosat1)
        print(dump(r), end="")
        return 0 if r["passed"] else 1
    if a.cmd == "methods":
        for m, desc, ids, st in method_table():
            print(f"{m:20s} {st:22s} {desc}")
        return 0
    if a.cmd == "data":
        from .datafiles import verify_all
        print(dump(verify_all()), end="")
        return 0
    if a.cmd == "validate":
        results = bench.run(bench.load_dir(a.dir))
        text = bench.report(results, a.report)
        if a.report == "md":
            text += "\n| Method | Description | Benchmarks | Status |\n|---|---|---|---|\n"
            for m, desc, ids, st in method_table(results):
                text += f"| `{m}` | {desc} | {ids} | {st} |\n"
        print(text, end="")
        return 0 if all(r.passed for r in results) else 1
    return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
