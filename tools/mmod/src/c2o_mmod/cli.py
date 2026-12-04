"""Command line: ``c2o-mmod <command> ...``.

    c2o-mmod flux    --input case.yaml [--out DIR] [--plot] [--format md|json|yaml]
    c2o-mmod ble     --input case.yaml
    c2o-mmod risk    --input case.yaml
    c2o-mmod run     --input case.yaml                  (dispatch on the schema line)
    c2o-mmod dcrit   --thickness "1.5 mm" --speed "10 km/s" --density "2.8 g/cm3" [--angle "0 deg"]
                     [--material al6061-t6] [--mode perforation]
    c2o-mmod nasa90  --d "1 mm" --altitude "505.8 km" --inclination "97.39 deg" --year 2027 --sfu 139.3
    c2o-mmod grun    (--d "1 mm" [--density spenvis_piecewise] | --mass "1e-6 gram") [--altitude "505.8 km"]
    c2o-mmod import  --file SIZEFLUX_SC.OUT --kind ordem_sizeflux|ordem_bfly|table
    c2o-mmod altitude [--hours 24 --step 30]            (mean WGS-84 altitude of the EOSAT-1 TLE track)
    c2o-mmod data    [verify]
    c2o-mmod validate [--report md|json|yaml] [--write [PATH]]

Common options: ``--eosat1 PATH`` (config root), ``--lang en|fr``, ``--format``,
``--out DIR`` (result file plus rows appended to DIR/NUMBERS.md), ``--plot``.
Exit status 1 when a check of the case fails or a benchmark fails, so CI can own
a closure claim.
"""
from __future__ import annotations

import argparse
import json
import math
import platform
import sys
from datetime import date
from pathlib import Path

import numpy as np
import yaml

from . import __version__, ble, debris, importers, meteoroid, models
from ._core import YEAR_S, bench, i18n, numbers, units
from .cases import CaseResult, parse_density, run_ble, run_case, run_flux, run_risk

PKG = Path(__file__).resolve().parent
TOOLDIR = PKG.parents[1]
BENCH_DIR = TOOLDIR / "benchmarks"
i18n.register(PKG / "i18n")

#: method -> benchmark ids that validate it (VALIDATION.md section 2).
METHODS = {
    "meteoroid.grun_flux (ECSS-E-ST-10-04C cl. 10.2.4.1)":
        ["ecss-j5-grun-m1em12g", "ecss-j5-grun-m1em9g", "ecss-j5-grun-m1em6g", "ecss-j5-grun-m1em3g",
         "ecss-j5-grun-m1g", "ecss-j5-grun-m100g", "ecss-j5-diameter-m1em6g"],
    "meteoroid.focusing_factor, shielding_mean (SPENVIS closed forms)":
        ["ecss-j6-focusing-400km", "ecss-j6-focusing-800km", "ecss-j6-shielding-400km",
         "ecss-j6-shielding-800km", "closed-form-shielding-sphere"],
    "ble.critical_diameter (Cour-Palais, JSC-64399)":
        ["jsc64399-fig42-perforation", "jsc64399-fig42-detached-spall"],
    "risk.debris_face_factor, wing_debris_factor": ["closed-form-ram-factor", "closed-form-wing-factor"],
    "risk.body_risk, thickness_for_pnp, p_impact_debris (EOSAT-1, D3 inputs)":
        ["eosat1-d3-pnp-1p5", "eosat1-d3-pnp-1p88", "eosat1-d3-pnp-2p5", "eosat1-d3-t-pnp99", "eosat1-d3-p-ge1mm"],
    "debris.nasa90_flux (NASA-90 screening model)": [],
    "importers.read_ordem_sizeflux, read_ordem_bfly (ORDEM 3.1 output)": [],
    "meteoroid.ecss_table_factors (Table J-6 interpolation, K factor)": [],
}

#: (quantity, test file) of each independent-route check; the text is in the i18n catalogues
#: (mmod.route.<n>.q / mmod.route.<n>.r).
ROUTES = [(1, "test_mmod_meteoroid.py"), (2, "test_mmod_meteoroid.py"), (3, "test_mmod_meteoroid.py"),
          (4, "test_mmod_debris.py"), (5, "test_mmod_debris.py"), (6, "test_mmod_debris.py"),
          (7, "test_mmod_ble.py"), (8, "test_mmod_book.py"), (9, "test_mmod_risk.py"), (10, "test_mmod_risk.py"),
          (11, "test_mmod_import.py"), (12, "test_mmod_cases_cli.py"), (13, "test_mmod_cases_cli.py")]
#: number of findings (mmod.finding.<n> in the catalogues)
N_FINDINGS = 10


def _fmt_cell(v) -> str:
    return f"{v:.4g}" if isinstance(v, float) else str(v)


def render_md(res: CaseResult, lang: str | None = None) -> str:
    out = [f"# {res.title}", ""]
    for name, head, rows in res.tables:
        out += [f"## {name}", "", "| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
        for r in rows:
            out.append("| " + " | ".join(_fmt_cell(c).replace("|", "\\|") for c in r) + " |")
        out.append("")
    if res.notes:
        out += [f"## {i18n.t('mmod.notes', lang)}", ""] + [f"- {n}" for n in res.notes] + [""]
    if res.checks:
        out += [f"## {i18n.t('mmod.checks', lang)}", ""]
        for c in res.checks:
            mark = i18n.t("mmod.pass" if c.passed else "mmod.fail", lang)
            out.append(f"- **{mark}** {c.name}: {c.detail}")
        out.append("")
    out += [f"## {i18n.t('mmod.result', lang)}", "", "```yaml",
            yaml.safe_dump(json.loads(json.dumps(res.data, default=str)), sort_keys=False,
                           allow_unicode=True).rstrip(), "```", ""]
    return "\n".join(out)


def _dump(res: CaseResult, fmt: str, lang) -> str:
    if fmt == "json":
        return json.dumps(res.as_dict(), indent=2, default=str)
    if fmt == "yaml":
        return yaml.safe_dump(json.loads(json.dumps(res.as_dict(), default=str)), sort_keys=False, allow_unicode=True)
    return render_md(res, lang)


def _plot(res: CaseResult, out_dir: Path, lang) -> Path | None:
    from c2o_core import plotting
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plotting.apply_style()
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    if res.kind == "flux":
        d = [r["d_mm"] for r in res.data["sizes"]]
        ax.loglog(d, [r["debris_stream_normal_per_m2_yr"] for r in res.data["sizes"]], "o-",
                  label=i18n.t("mmod.legend.debris", lang))
        ax.loglog(d, [r["met_corrected_per_m2_yr"] for r in res.data["sizes"]], "s--",
                  label=i18n.t("mmod.legend.met", lang))
        ax.set_xlabel(i18n.t("mmod.axis.diameter", lang))
        ax.set_ylabel(i18n.t("mmod.axis.flux", lang))
        ax.legend()
    elif res.kind == "risk":
        t = [float(k) for k in res.data["by_thickness"]]
        p = [v["PNP"] for v in res.data["by_thickness"].values()]
        ax.plot(t, p, "o-")
        ax.set_xlabel(i18n.t("mmod.axis.thickness", lang))
        ax.set_ylabel(i18n.t("mmod.axis.pnp", lang))
    else:
        plt.close(fig)
        return None
    return plotting.save(fig, f"mmod_{res.kind}", out_dir, lang, strict=False)


def validation_md(results, lang=None) -> str:
    by_id = {r.case.id: r for r in results}
    np_v = np.__version__
    lines = [f"# {i18n.t('mmod.validate.title', lang)}", "",
             i18n.t("mmod.validate.generated", lang, version=__version__, date=date.today().isoformat(),
                    py=platform.python_version(), np=np_v), "",
             i18n.t("mmod.validate.status_legend", lang), "",
             f"## 1. {i18n.t('mmod.validate.benchmarks', lang)}", "", bench.report(results, "md").rstrip(), "",
             f"## 2. {i18n.t('mmod.validate.methods', lang)}", "",
             f"| {i18n.t('mmod.validate.method', lang)} | {i18n.t('mmod.validate.cases', lang)} | "
             f"{i18n.t('mmod.validate.status', lang)} |", "|---|---|---|"]
    for m, ids in METHODS.items():
        ok = ids and all(i in by_id and by_id[i].passed for i in ids)
        if ok and all(by_id[i].case.status == "consistency" for i in ids):
            st = i18n.t("mmod.status.consistency", lang)
        elif ok:
            st = i18n.t("mmod.status.validated", lang, ids=", ".join(ids))
        else:
            st = i18n.t("mmod.status.estimate", lang)
        lines.append(f"| {m} | {', '.join(ids) or '-'} | {st} |")
    lines += ["", f"## 3. {i18n.t('mmod.validate.routes', lang)}", "",
              f"| {i18n.t('mmod.validate.quantity', lang)} | {i18n.t('mmod.validate.second_route', lang)} | "
              f"{i18n.t('mmod.validate.test', lang)} |", "|---|---|---|"]
    lines += [f"| {i18n.t(f'mmod.route.{n}.q', lang)} | {i18n.t(f'mmod.route.{n}.r', lang)} | `tests/{c}` |"
              for n, c in ROUTES]
    lines += ["", f"## 4. {i18n.t('mmod.validate.findings', lang)}", ""]
    lines += [f"{k}. {i18n.t(f'mmod.finding.{k}', lang)}" for k in range(1, N_FINDINGS + 1)]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="c2o-mmod", description="Meteoroid and debris flux and impact risk (C2O T12)")
    p.add_argument("--version", action="version", version=f"c2o-mmod {__version__}")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=("md", "json", "yaml"), default="md")
    common.add_argument("--lang", choices=("en", "fr"), default=None)
    common.add_argument("--eosat1", default=None, help="EOSAT-1 config root (default sim/configs/eosat1)")
    common.add_argument("--out", default=None, help="directory for the result file and NUMBERS.md rows")
    common.add_argument("--plot", action="store_true")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("flux", "ble", "risk", "run"):
        sp = sub.add_parser(name, parents=[common], help=f"{name} case file")
        sp.add_argument("--input", required=True)
    sd = sub.add_parser("dcrit", parents=[common], help="critical diameter of a single wall")
    sd.add_argument("--thickness", required=True)
    sd.add_argument("--speed", required=True)
    sd.add_argument("--density", required=True)
    sd.add_argument("--angle", default="0 deg")
    sd.add_argument("--material", default="al6061-t6")
    sd.add_argument("--mode", default="perforation", choices=("perforation", "detached_spall", "incipient_spall"))
    sn = sub.add_parser("nasa90", parents=[common], help="NASA-90 debris flux at one size")
    sn.add_argument("--d", required=True)
    sn.add_argument("--altitude", required=True)
    sn.add_argument("--inclination", required=True)
    sn.add_argument("--year", type=float, required=True)
    sn.add_argument("--sfu", type=float, required=True, help="13-month mean F10.7 of the previous year")
    sg = sub.add_parser("grun", parents=[common], help="Grün meteoroid flux at one size or mass")
    sg.add_argument("--d", default=None)
    sg.add_argument("--mass", default=None)
    sg.add_argument("--density", default="spenvis_piecewise")
    sg.add_argument("--altitude", default=None)
    si = sub.add_parser("import", parents=[common], help="read and summarise a model output file")
    si.add_argument("--file", required=True)
    si.add_argument("--kind", choices=("ordem_sizeflux", "ordem_bfly", "table"), required=True)
    sa = sub.add_parser("altitude", parents=[common], help="mean WGS-84 altitude along the EOSAT-1 TLE track")
    sa.add_argument("--hours", type=float, default=24.0)
    sa.add_argument("--step", type=float, default=30.0)
    sdt = sub.add_parser("data", parents=[common], help="verify the shipped model tables")
    sdt.add_argument("action", nargs="?", default="verify", choices=("verify",))
    sv = sub.add_parser("validate", parents=[common], help="run the benchmark cases")
    sv.add_argument("--report", choices=("md", "json", "yaml"), default="md")
    sv.add_argument("--dir", default=str(BENCH_DIR))
    sv.add_argument("--write", nargs="?", const=str(TOOLDIR / "VALIDATION.md"), default=None,
                    help="write the Markdown report (default tools/mmod/VALIDATION.md)")

    a = p.parse_args(argv)
    lang = a.lang

    if a.cmd in ("flux", "ble", "risk", "run"):
        fn = {"flux": run_flux, "ble": run_ble, "risk": run_risk, "run": run_case}[a.cmd]
        res = fn(a.input, a.eosat1, lang)
        print(_dump(res, a.format, lang), end="" if a.format != "md" else "\n")
        if a.out:
            out = Path(a.out)
            out.mkdir(parents=True, exist_ok=True)
            (out / f"{res.kind}_result.{a.format}").write_text(_dump(res, a.format, lang), encoding="utf-8")
            path = numbers.write_numbers_md(res.rows, out / "NUMBERS.md", append=True)
            print(i18n.t("mmod.numbers_written", lang, path=path), file=sys.stderr)
            if a.plot:
                fig = _plot(res, out, lang)
                if fig:
                    print(i18n.t("mmod.figure_written", lang, path=fig), file=sys.stderr)
        return 0 if res.passed else 1

    def emit(d: dict) -> None:
        print(json.dumps(d, indent=2) if a.format == "json" else yaml.safe_dump(d, sort_keys=False), end="")

    if a.cmd == "dcrit":
        w = ble.Wall.of(a.material, units.parse(a.thickness, "length"))
        v = units.parse(a.speed, "velocity")
        rho = parse_density(a.density)
        ang = units.parse(a.angle, "angle")
        dc = ble.critical_diameter(w, rho, v, math.cos(ang), a.mode)
        notes = [i18n.t("mmod.note.speed", lang, v=f"{v / 1e3:g}")] if ble.validity_notes(v) else []
        if math.degrees(ang) > 45.0:
            notes.append(i18n.t("mmod.note.angle", lang))
        emit({"material": a.material, "thickness_mm": w.thickness_m * 1e3, "mode": a.mode,
              "critical_diameter_mm": dc * 1e3, "notes": notes})
        return 0

    if a.cmd == "nasa90":
        d = units.parse(a.d, "length")
        f = debris.nasa90_flux(d, units.parse(a.altitude, "length"), units.parse(a.inclination, "angle"),
                               a.year, a.sfu)
        emit({"d_mm": d * 1e3, "tumbling_per_m2_yr": f * YEAR_S, "stream_normal_per_m2_yr": 4 * f * YEAR_S,
              "note": i18n.t("mmod.note.screening", lang)})
        return 0

    if a.cmd == "grun":
        dens = a.density
        if "/" in dens:
            dens = parse_density(dens)
        if a.mass:
            m = units.parse(a.mass, "mass")
        elif a.d:
            m = meteoroid.mass_from_diameter(units.parse(a.d, "length"), dens)
        else:
            p.error("grun needs --d or --mass")
        out = {"mass_g": m * 1e3, "plate_1au_per_m2_yr": meteoroid.grun_flux(m) * YEAR_S}
        if a.altitude:
            h = units.parse(a.altitude, "length")
            out.update(G=meteoroid.focusing_factor(h), xi_mean=meteoroid.shielding_mean(h),
                       corrected_per_m2_yr=out["plate_1au_per_m2_yr"] * meteoroid.focusing_factor(h)
                       * meteoroid.shielding_mean(h))
        emit(out)
        return 0

    if a.cmd == "import":
        f = Path(a.file)
        if a.kind == "ordem_sizeflux":
            t = importers.read_ordem_sizeflux(f)
            print(i18n.t("mmod.import.summary", lang, source=t.source, n=len(t.d_m), d0=t.d_m[0], d1=t.d_m[-1]))
            emit({"d_m": t.d_m.tolist(), "stream_normal_per_m2_yr": (t.flux * YEAR_S).tolist()})
        elif a.kind == "ordem_bfly":
            t = importers.read_ordem_bfly(f)
            print(i18n.t("mmod.import.summary", lang, source=t.source, n=len(t.az_lo_rad),
                         d0=t.thresholds_m[0], d1=t.thresholds_m[-1]))
            emit({"thresholds_m": t.thresholds_m.tolist(), "total_per_m2_yr": (t.total() * YEAR_S).tolist()})
        else:
            t = importers.read_table(f)
            print(i18n.t("mmod.import.summary", lang, source=t.source, n=len(t.d_m), d0=t.d_m[0], d1=t.d_m[-1]))
        return 0

    if a.cmd == "altitude":
        from c2o_core import eosat1
        from .altitude import track_altitudes
        cfg = eosat1.load(a.eosat1) if a.eosat1 else eosat1.load()
        h = track_altitudes(cfg.orbit.tle1, cfg.orbit.tle2, hours=a.hours, step_s=a.step)
        emit({"min_km": float(h.min() / 1e3), "mean_km": float(h.mean() / 1e3), "max_km": float(h.max() / 1e3),
              "samples": int(len(h))})
        return 0

    if a.cmd == "data":
        ok = models.verify_all()
        for k, v in ok.items():
            print(i18n.t("mmod.data.ok" if v else "mmod.data.bad", lang, name=k))
        return 0 if all(ok.values()) else 1

    if a.cmd == "validate":
        results = bench.run(bench.load_dir(a.dir))
        if a.write:
            Path(a.write).write_text(validation_md(results, lang), encoding="utf-8")
        if a.report == "md":
            print(validation_md(results, lang), end="")
        else:
            print(bench.report(results, a.report), end="")
        return 0 if all(r.passed for r in results) else 1
    return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
